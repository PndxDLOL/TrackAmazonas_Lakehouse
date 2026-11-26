"""Diagnóstico, una intervención aislada por consulta y medición verificable."""
from pathlib import Path
import argparse,csv,hashlib,json,math,platform,statistics,sys,time,uuid,os
from datetime import datetime,timezone
import duckdb,pyarrow,pandas
from scripts.common import open_gold,parquet_view,literal,file_hash,dump_json,atomic_json

ROOT=Path(__file__).resolve().parents[1]
SPECS={
 'Q1':dict(number=1,title='Muestras, anomalías y velocidad por río/mes',intervention='I-5 adaptada: agregación antes de equi-JOIN'),
 'Q5':dict(number=5,title='Historia SCD2 de TA-001',intervention='I-3: orden por vessel_sk en el mismo Parquet particionado'),
 'Q8':dict(number=8,title='Retrasos exactos por ruta',intervention='I-5 adaptada: agregación antes de equi-JOIN'),
}

def equivalent(left,right):
    if len(left)!=len(right):return False
    for a,b in zip(left,right):
        if len(a)!=len(b):return False
        for x,y in zip(a,b):
            if isinstance(x,int) and isinstance(y,int):
                if x!=y:return False
            elif isinstance(x,(int,float)) and isinstance(y,(int,float)):
                if not math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-6):return False
            elif x!=y:return False
    return True

def digest(value):
    return hashlib.sha256(json.dumps(value,default=str,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def verify_snapshot(root,manifest):
    failures=[]
    for relative,expected in manifest['files'].items():
        # Manifiestos M3 de Windows también son legibles en Linux/macOS.
        p=root/relative.replace('\\','/')
        if not p.is_file() or file_hash(p)!=expected:failures.append(relative)
    if failures:raise ValueError('Snapshot M3 alterado o incompleto: '+', '.join(failures))
    return len(manifest['files'])

def sql_pair(root,key):
    spec=SPECS[key]
    before=next((ROOT/'queries').glob(f"{spec['number']:02d}*.sql")).read_text(encoding='utf-8')
    after=before if key=='Q5' else (ROOT/'taller4/sql'/f'{key.lower()}_after.sql').read_text(encoding='utf-8')
    return before.strip().rstrip(';'),after.strip().rstrip(';')

def operators(profile):
    out=[]
    def visit(node,depth=0):
        if 'operator_name' in node:
            out.append(dict(operator=node['operator_name'].strip(),depth=depth,
                produced_rows=node.get('operator_cardinality'),
                rows_scanned_counter=node.get('operator_rows_scanned'),
                operator_seconds=node.get('operator_timing'),
                extra=node.get('extra_info',{})))
        for child in node.get('children',[]):visit(child,depth+1)
    visit(profile)
    return out

def capture(con,sql,folder,label):
    for prefix,name in [('EXPLAIN ','estimated'),('EXPLAIN ANALYZE ','analyze')]:
        plan='\n'.join(str(row[-1]) for row in con.execute(prefix+sql).fetchall())
        (folder/f'{label}_{name}.txt').write_text(plan,encoding='utf-8')
    path=folder/f'{label}_profile.json'
    con.execute("PRAGMA enable_profiling='json'")
    con.execute("PRAGMA profiling_output="+literal(path))
    con.execute(sql).fetchall()
    con.execute('PRAGMA disable_profiling')
    profile=json.loads(path.read_text(encoding='utf-8'))
    return dict(latency_s=profile.get('latency'),cpu_s=profile.get('cpu_time'),
                peak_buffer_memory=profile.get('system_peak_buffer_memory'),
                operators=operators(profile))

def measure(before_con,after_con,before,after,folder,repeats=9,warmups=3):
    ref=before_con.execute(before).fetchall()
    cols=[x[0] for x in before_con.description]
    result=after_con.execute(after).fetchall()
    if cols!=[x[0] for x in after_con.description] or not equivalent(ref,result):
        raise ValueError('Las consultas no son semánticamente equivalentes')
    with (folder/'resultado.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(cols);writer.writerows(ref)
    for _ in range(warmups):before_con.execute(before).fetchall();after_con.execute(after).fetchall()
    samples=[];times={'before':[],'after':[]}
    for iteration in range(repeats):
        pair=[('before',before_con,before),('after',after_con,after)]
        if iteration%2:pair.reverse()
        for position,(label,con,sql) in enumerate(pair,1):
            start=time.perf_counter();actual=con.execute(sql).fetchall()
            elapsed=(time.perf_counter()-start)*1000
            if not equivalent(ref,actual):raise ValueError('Cambió el resultado durante el benchmark')
            times[label].append(elapsed)
            samples.append(dict(iteration=iteration+1,position=position,variant=label,ms=elapsed))
    b=statistics.median(times['before']);a=statistics.median(times['after'])
    with (folder/'muestras.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(samples[0]));writer.writeheader();writer.writerows(samples)
    return dict(before_ms=times['before'],after_ms=times['after'],
        before_median_ms=b,after_median_ms=a,factor=b/a,change_pct=100*(b-a)/b,
        before_min_ms=min(times['before']),before_max_ms=max(times['before']),
        after_min_ms=min(times['after']),after_max_ms=max(times['after']),
        before_mad_ms=statistics.median(abs(x-b) for x in times['before']),
        after_mad_ms=statistics.median(abs(x-a) for x in times['after']),
        equal_results=True,result_rows=len(ref),result_sha256=digest(ref),repeats=repeats,warmups=warmups)

def reorder(con,destination):
    destination.parent.mkdir(parents=True,exist_ok=True)
    sql=f"COPY (SELECT * FROM fact_telemetria ORDER BY vessel_sk,event_time,event_id) TO {literal(destination)} (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 65536, PARTITION_BY(year,month))"
    start=time.perf_counter();con.execute(sql)
    return sql,(time.perf_counter()-start)*1000

def preconditions(con,key):
    for table,column in [('dim_tiempo','date_sk'),('dim_rio','river_sk'),('dim_ruta','route_sk'),('dim_embarcacion','vessel_sk')]:
        if con.execute(f'SELECT count(*) FROM (SELECT {column} FROM {table} GROUP BY 1 HAVING count(*)>1)').fetchone()[0]:
            raise ValueError('Clave de dimensión no única: '+table)
    if key=='Q8':
        n=con.execute('''SELECT count(*) FROM (SELECT rt.route_id,r.river_name
            FROM (SELECT DISTINCT route_sk,river_sk FROM fact_telemetria) f
            JOIN dim_ruta rt USING(route_sk) JOIN dim_rio r USING(river_sk)
            GROUP BY rt.route_id,r.river_name HAVING count(*)>1)''').fetchone()[0]
        if n:raise ValueError('Q8 adaptada requiere un grupo de claves por nombre de ruta/río; no se mezclarán percentiles parciales.')
    return True

def metadata(con,path,keys):
    rows=con.execute('SELECT file_name,row_group_id,row_group_num_rows,stats_min,stats_max FROM parquet_metadata('+literal(path)+") WHERE path_in_schema='vessel_sk' ORDER BY file_name,row_group_id").fetchall()
    groups=[]
    for filename,group,n,lo,hi in rows:
        possible=lo is None or hi is None or any(int(lo)<=key<=int(hi) for key in keys)
        groups.append(dict(file=Path(filename).name,partition=str(Path(filename).parent).replace('\\','/').split('year=')[-1],
             row_group=group,rows=n,min=lo,max=hi,candidate_by_minmax=possible))
    return dict(total_groups=len(groups),candidate_groups=sum(x['candidate_by_minmax'] for x in groups),
                candidate_rows=sum(x['rows'] for x in groups if x['candidate_by_minmax']),groups=groups,
                note='Candidatos por metadatos, NO medición directa de grupos físicamente leídos ni de bytes de disco.')

def validate_reorder(con,destination):
    parquet_view(con,'fact_sorted_check',destination,True)
    # Igualdad del multiconjunto completo, no solo un COUNT.
    cols=[r[0] for r in con.execute('DESCRIBE fact_telemetria').fetchall()]
    projected=','.join('"'+x+'"' for x in cols)
    for a,b in [('fact_telemetria','fact_sorted_check'),('fact_sorted_check','fact_telemetria')]:
        n=con.execute(f'SELECT count(*) FROM ((SELECT {projected} FROM {a}) EXCEPT ALL (SELECT {projected} FROM {b}))').fetchone()[0]
        if n:raise ValueError('El ordenamiento cambió los hechos')
    return True

def execute(root,repeats=9,warmups=3,queries=None):
    root=Path(root).resolve();queries=queries or list(SPECS)
    manifest_path=root/'lakehouse/current.json'
    original_manifest=file_hash(manifest_path)
    manifest=json.loads(manifest_path.read_text(encoding='utf-8'))
    checked=verify_snapshot(root,manifest)
    # open_gold de M3 usa rutas Windows: normalizar la copia en memoria, nunca el original.
    normalized=dict(manifest)
    for field in ('gold','silver','bronze','source'):normalized[field]=manifest[field].replace('\\','/')
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]
    out=root/'evidence_m4'/run_id;out.mkdir(parents=True)
    result=dict(run_id=run_id,created_at=datetime.now(timezone.utc).isoformat(),status='RUNNING',
        m3_batch=manifest['batch_id'],profile=manifest['source_metadata'],
        fact_rows=manifest['validation']['fact_rows'],snapshot_checked_files=checked,
        environment=dict(os=platform.platform(),python=platform.python_version(),duckdb=duckdb.__version__,
                         cpu=platform.processor(),logical_cpus=os.cpu_count(),
                         pandas=pandas.__version__,pyarrow=pyarrow.__version__,threads=1,timezone='UTC'),
        method=f'{warmups} warmups por variante; {repeats} repeticiones; orden AB/BA alternado; perf_counter + fetchall; conexiones abiertas; caché caliente; sin perfilado en las muestras; tiempo de preparación separado.',
        code_sha256={str(p.relative_to(ROOT)).replace('\\','/'):file_hash(p)
                     for folder in ('taller4','queries') for p in (ROOT/folder).rglob('*')
                     if p.is_file() and p.suffix in ('.py','.sql')},
        experiments={})
    try:
        for key in queries:
            folder=out/key;folder.mkdir()
            before,after=sql_pair(root,key)
            (folder/'before.sql').write_text(before+';\n',encoding='utf-8')
            (folder/'after.sql').write_text(after+';\n',encoding='utf-8')
            left,gold,_=open_gold(root,normalized)
            right,_,_=open_gold(root,normalized)
            try:
                preconditions(left,key)
                before_plan=capture(left,before,folder,'before')
                prep={}
                if key=='Q5':
                    destination=out/'variants/q5_by_vessel'
                    intervention,prep_ms=reorder(left,destination)
                    (folder/'intervention.sql').write_text(intervention+';\n',encoding='utf-8')
                    validate_reorder(left,destination)
                    keys=[x[0] for x in left.execute("SELECT vessel_sk FROM dim_embarcacion WHERE vessel_id='TA-001'").fetchall()]
                    if not keys:raise ValueError('Q5 de M3 necesita TA-001; usar el fixture académico, no inventar esa entidad en un perfil V3.')
                    prep=dict(milliseconds=prep_ms,bytes=sum(p.stat().st_size for p in destination.rglob('*.parquet')),
                        multiset_equal=True,sql_unchanged=before==after,
                        metadata_before=metadata(left,gold/'fact_telemetria/**/*.parquet',keys),
                        metadata_after=metadata(left,destination/'**/*.parquet',keys))
                    parquet_view(right,'fact_telemetria',destination,True)
                else:
                    (folder/'intervention.sql').write_text(after+';\n',encoding='utf-8')
                after_plan=capture(right,after,folder,'after')
                measured=measure(left,right,before,after,folder,repeats,warmups)
                result['experiments'][key]=dict(**SPECS[key],**measured,
                    before_profile=before_plan,after_profile=after_plan,preparation=prep,relational_preconditions=True)
                print(f"{key}: {measured['before_median_ms']:.3f} -> {measured['after_median_ms']:.3f} ms | {measured['factor']:.2f}x | igualdad PASS",flush=True)
            finally:left.close();right.close()
        verify_snapshot(root,manifest)
        if file_hash(manifest_path)!=original_manifest:raise ValueError('Cambió current durante el ensayo')
        result.update(status='PASS',original_snapshot_unchanged=True)
        dump_json(out/'resultados.json',result)
        from taller4.reporting import write_outputs
        write_outputs(out,result)
        atomic_json(root/'evidence_m4/latest.json',dict(run_id=run_id,path=out.relative_to(root).as_posix(),status='PASS'))
        print('Evidencia:',out,flush=True)
        return result,out
    except Exception as exc:
        result.update(status='FAIL',error=str(exc));dump_json(out/'failure.json',result);raise

def main():
    parser=argparse.ArgumentParser(description='TrackAmazonas Taller 4: planes y benchmarks sobre Gold M3')
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('--repeats',type=int,default=9)
    parser.add_argument('--warmups',type=int,default=3)
    parser.add_argument('--query',choices=list(SPECS),action='append')
    args=parser.parse_args()
    if args.repeats<5 or args.warmups<2:parser.error('La guía exige al menos 5 mediciones y 2 warmups.')
    try:execute(args.root,args.repeats,args.warmups,args.query)
    except Exception as exc:print('ERROR:',exc,file=sys.stderr);return 1
    return 0
