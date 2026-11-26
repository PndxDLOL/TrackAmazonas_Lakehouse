"""Experimentos aislados, acumulados y controles sobre un snapshot M3 inmutable."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,csv,json,os,platform,time,uuid,sys
import duckdb,numpy,pyarrow,pandas
from scripts.common import open_gold,parquet_view,literal,file_hash,dump_json,atomic_json
from taller4.lab import equivalent,preconditions,verify_snapshot,validate_reorder,metadata,operators
from consolidado.queries import ROOT,EXPERIMENTS,sql
from consolidado.stats import describe,block_interval

def validate_rules(con,name):
    key='Q8' if name.startswith('Q8') else 'Q1' if name.startswith('Q1') else 'Q5'
    preconditions(con,key)
    if name=='Q1_hive':
        mismatch=con.execute('''SELECT count(*) FROM fact_telemetria f
            LEFT JOIN dim_tiempo t USING(date_sk)
            WHERE t.date_sk IS NULL OR f.year IS DISTINCT FROM t.anio
               OR f.month IS DISTINCT FROM t.mes''').fetchone()[0]
        if mismatch:raise ValueError('Las particiones Hive no coinciden con DIM_TIEMPO')
    return True

def capture(con,query,folder,label):
    folder.mkdir(parents=True,exist_ok=True)
    estimated=con.execute('EXPLAIN '+query).fetchall()[0][-1]
    actual=con.execute('EXPLAIN ANALYZE '+query).fetchall()[0][-1]
    (folder/(label+'_estimated.txt')).write_text(estimated,encoding='utf-8')
    (folder/(label+'_analyze.txt')).write_text(actual,encoding='utf-8')
    raw=json.loads(con.execute('EXPLAIN (ANALYZE, FORMAT JSON) '+query).fetchall()[0][-1])
    dump_json(folder/(label+'_profile.json'),raw)
    return dict(operators=operators(raw),estimated_text=estimated,
                latency_s=raw.get('latency'),cpu_s=raw.get('cpu_time'),
                peak_buffer_memory=raw.get('system_peak_buffer_memory'))

def measure(left,right,before,after,folder,repeats,warmups):
    reference=left.execute(before).fetchall();columns=[x[0] for x in left.description]
    second=right.execute(after).fetchall()
    if columns!=[x[0] for x in right.description] or not equivalent(reference,second):
        raise ValueError('La alternativa cambia columnas o valores del resultado')
    with (folder/'result.csv').open('w',encoding='utf-8',newline='') as stream:
        w=csv.writer(stream);w.writerow(columns);w.writerows(reference)
    for _ in range(warmups):left.execute(before).fetchall();right.execute(after).fetchall()
    values={'before':[],'after':[]};samples=[]
    for iteration in range(repeats):
        sequence=[('before',left,before),('after',right,after)]
        if iteration%2:sequence.reverse()
        for position,(variant,con,query) in enumerate(sequence,1):
            started=time.perf_counter();out=con.execute(query).fetchall()
            elapsed=(time.perf_counter()-started)*1000
            if not equivalent(reference,out):raise ValueError('Cambió el resultado durante la medición')
            values[variant].append(elapsed)
            samples.append(dict(pair=iteration+1,order=position,variant=variant,ms=elapsed))
    with (folder/'samples.csv').open('w',encoding='utf-8',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(samples[0]));w.writeheader();w.writerows(samples)
    b=describe(values['before']);a=describe(values['after'])
    return dict(before=b,after=a,factor=b['median_ms']/a['median_ms'],
          reduction_pct=100*(b['median_ms']-a['median_ms'])/b['median_ms'],
          interval=block_interval(values['before'],values['after']),
          equal_results=True,result_rows=len(reference),columns=columns,repeats=repeats,warmups=warmups)

def layout_info(con,folder,keys):
    info=metadata(con,folder/'**/*.parquet',keys)
    info['file_hashes']={p.relative_to(folder).as_posix():file_hash(p) for p in folder.rglob('*.parquet')}
    info['physical_file_bytes']=sum(p.stat().st_size for p in folder.rglob('*.parquet'))
    info['column_chunks_compressed_bytes']=con.execute('SELECT sum(total_compressed_size) FROM parquet_metadata('+literal(folder/'**/*.parquet')+')').fetchone()[0]
    info['files']=len(list(folder.rglob('*.parquet')))
    info['all_keys_distinct']=con.execute('SELECT count(DISTINCT vessel_sk) FROM read_parquet('+literal(folder/'**/*.parquet')+',hive_partitioning=true)').fetchone()[0]
    return info

def connection(root,manifest,layouts,name):
    con,_,_=open_gold(root,manifest)
    if name!='base':parquet_view(con,'fact_telemetria',layouts[name],True)
    return con

def build_layout(root,manifest,layouts,out,name,size,source):
    destination=out/'layouts'/name;destination.parent.mkdir(parents=True,exist_ok=True)
    con=connection(root,manifest,layouts,source)
    query=f"COPY (SELECT * FROM fact_telemetria ORDER BY year,month,vessel_sk,event_time,event_id) TO {literal(destination)} (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE {size}, PARTITION_BY(year,month))"
    started=time.perf_counter();con.execute(query);elapsed=(time.perf_counter()-started)*1000
    con.close()
    original=connection(root,manifest,layouts,'base')
    try:validate_reorder(original,destination)
    finally:original.close()
    layouts[name]=destination
    (out/(name+'_build.sql')).write_text(query+';\n',encoding='utf-8')
    return dict(row_group_size=size,source_layout=source,preparation_ms=elapsed,multiset_equal=True,
                physical_file_bytes=sum(p.stat().st_size for p in destination.rglob('*.parquet')))

def all_query_regression(root,manifest,layouts):
    result={}
    for file in sorted((ROOT/'queries').glob('*.sql')):
        a=connection(root,manifest,layouts,'base');b=connection(root,manifest,layouts,'S16')
        try:
            query=file.read_text(encoding='utf-8')
            left=a.execute(query).fetchall();right=b.execute(query).fetchall()
            if not equivalent(left,right):raise ValueError('Regresión semántica: '+file.name)
            result[file.name]=dict(equal_results=True,rows=len(left))
        finally:a.close();b.close()
    return result

def execute(root=ROOT,repeats=25,warmups=3,selected=None):
    root=Path(root).resolve();m_path=root/'lakehouse/current.json';initial_hash=file_hash(m_path)
    manifest=json.loads(m_path.read_text(encoding='utf-8'));verify_snapshot(root,manifest)
    for name in ('gold','silver','bronze','source'):manifest[name]=manifest[name].replace('\\','/')
    specs=[x for x in EXPERIMENTS if not selected or x['id'] in selected]
    need_layout=any(v['layout']!='base' for e in specs for v in (e['before'],e['after']))
    evidence=root/'evidencia_consolidada';evidence.mkdir(exist_ok=True)
    lock=evidence/'.lock';fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.close(fd)
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:6]
    out=evidence/run_id;out.mkdir()
    result=dict(run_id=run_id,created_at=datetime.now(timezone.utc).isoformat(),status='RUNNING',
       batch_id=manifest['batch_id'],fact_rows=manifest['validation']['fact_rows'],
       profile=manifest['source_metadata'],repeats=repeats,warmups=warmups,full=len(specs)==len(EXPERIMENTS),
       environment=dict(os=platform.platform(),python=platform.python_version(),duckdb=duckdb.__version__,
          numpy=numpy.__version__,pyarrow=pyarrow.__version__,pandas=pandas.__version__,
          cpu=platform.processor(),logical_cpus=os.cpu_count(),threads=1,timezone='UTC'),
       protocol='Conexiones abiertas, caché caliente, AB/BA alternado, perf_counter y fetchall. Sin EXPLAIN ni validación en el tiempo. Igualdad en cada muestra. Sin descartar valores extremos.',
       snapshot_hashes=manifest['files'],source_sha256={p.relative_to(ROOT).as_posix():file_hash(p)
           for folder in ('consolidado','queries') for p in (ROOT/folder).rglob('*')
           if p.is_file() and p.suffix in ('.py','.sql')},
       preparation={},layouts={},experiments={},all_query_regression={})
    try:
        base,gold,_=open_gold(root,manifest);layouts={'base':gold/'fact_telemetria'}
        keys=[x[0] for x in base.execute("SELECT vessel_sk FROM dim_embarcacion WHERE vessel_id='TA-001'").fetchall()]
        result['layouts']['base']=layout_info(base,layouts['base'],keys);base.close()
        # El control ANALYZE se mide primero, antes de construir o comparar layouts.
        for spec in specs:
            key=spec['id'];folder=out/key;folder.mkdir()
            needed={spec['before']['layout'],spec['after']['layout']}
            if needed&{'S64','S16'} and 'S64' not in layouts:
                result['preparation']['S64']=build_layout(root,manifest,layouts,out,'S64',65536,'base')
            if 'S16' in needed and 'S16' not in layouts:
                result['preparation']['S16']=build_layout(root,manifest,layouts,out,'S16',16384,'S64')
            before=sql(spec['before']['sql']);after=sql(spec['after']['sql'])
            left=connection(root,manifest,layouts,spec['before']['layout'])
            right=connection(root,manifest,layouts,spec['after']['layout'])
            try:
                validate_rules(left,spec['before']['sql']);validate_rules(right,spec['after']['sql'])
                before_profile=capture(left,before,folder,'before')
                if spec['after']['setup']:right.execute(spec['after']['setup'])
                after_profile=capture(right,after,folder,'after')
                (folder/'before.sql').write_text(before+';\n',encoding='utf-8')
                (folder/'after.sql').write_text(after+';\n',encoding='utf-8')
                measurements=measure(left,right,before,after,folder,repeats,warmups)
                result['experiments'][key]=dict(spec=spec,**measurements,before_profile=before_profile,
                    after_profile=after_profile,estimated_plan_equal=before_profile['estimated_text']==after_profile['estimated_text'])
                item=result['experiments'][key]
                print(f"{key} {spec['query']}: {item['before']['median_ms']:.3f} -> {item['after']['median_ms']:.3f} ms | {item['factor']:.2f}x | {item['interval']['verdict']} | igualdad PASS",flush=True)
            finally:left.close();right.close()
        for name in layouts:
            con=connection(root,manifest,layouts,name)
            result['layouts'][name]=layout_info(con,layouts[name],keys);con.close()
        if result['full']:
            result['all_query_regression']=all_query_regression(root,manifest,layouts)
        verify_snapshot(root,manifest)
        if file_hash(m_path)!=initial_hash:raise ValueError('Cambió el snapshot publicado durante el ensayo')
        result.update(status='PASS',snapshot_unchanged=True)
        dump_json(out/'run.json',result)
        from consolidado.reporting import generate
        generate(out,result)
        pointer=dict(path=out.relative_to(root).as_posix(),run_id=run_id,status='PASS',full=result['full'])
        atomic_json(evidence/'latest.json',pointer)
        if result['full']:atomic_json(evidence/'latest_full.json',pointer)
        print('Evidencia:',out,flush=True)
        return result,out
    except Exception as exc:
        result.update(status='FAIL',error=str(exc));dump_json(out/'failure.json',result);raise
    finally:lock.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description='TrackAmazonas M4 consolidado: experimento controlado y evidencia')
    p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--repeats',type=int,default=25)
    p.add_argument('--warmups',type=int,default=3)
    p.add_argument('--experimento',action='append',choices=[x['id'] for x in EXPERIMENTS])
    a=p.parse_args()
    if a.repeats<5 or a.warmups<2:p.error('Se necesitan al menos 5 muestras por variante y 2 calentamientos.')
    try:execute(a.root,a.repeats,a.warmups,a.experimento)
    except Exception as exc:print('ERROR:',exc,file=sys.stderr);return 1
    return 0
