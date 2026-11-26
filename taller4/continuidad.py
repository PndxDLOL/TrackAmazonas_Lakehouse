"""Lectura real de V3, importación M3 y cotejo completo. Nunca escribe en Mongo/Edge."""
import argparse,json,subprocess,sys,uuid,math
from pathlib import Path
from datetime import datetime,timezone
from bson.json_util import dumps,loads,CANONICAL_JSON_OPTIONS
from scripts.common import dump_json,file_hash,open_gold,literal
from taller4.lab import equivalent,digest,ROOT

REMOTE=r'''
import os,sqlite3,json
from pymongo import MongoClient
from bson.json_util import dumps
from verify import verify_snapshot
edge=sqlite3.connect('file:'+os.environ['EDGE_DB']+'?mode=ro',uri=True)
edge.execute('BEGIN')
row=edge.execute("SELECT v FROM meta WHERE k='run'").fetchone()
if not row:raise RuntimeError('No existe corrida V3')
run=json.loads(row[0])
if not run.get('closed'):raise RuntimeError('La corrida debe estar cerrada; no se detiene desde este validador')
expected=[json.loads(x[0]) for x in edge.execute('SELECT payload FROM events WHERE run=? ORDER BY seq,vessel',(run['id'],))]
pending=edge.execute('SELECT count(*) FROM deliveries WHERE run=? AND done=0',(run['id'],)).fetchone()[0]
c=MongoClient(os.environ['MONGO_URI'],tz_aware=True,serverSelectionTimeoutMS=8000)
db=c['trackamazonas_v3_'+run['id']]
with c.start_session(snapshot=True) as s:
    events=list(db.position_events.find({},session=s).sort('_id',1))
    states=list(db.vessel_state.find({},session=s))
    alerts=list(db.anomaly_alerts.find({},session=s))
    quarantine=db.quarantine.count_documents({},session=s)
check=verify_snapshot(run,expected,events,states,alerts,pending,quarantine)
if check['result']!='PASS':raise RuntimeError('V3 sin PASS: '+json.dumps(check,default=str))
print(json.dumps(dict(run=run,verification=check,mongo_version=c.server_info()['version'],documents=[dumps(x) for x in events])))
c.close();edge.close()
'''

def canonical(doc):
    return dumps(doc,json_options=CANONICAL_JSON_OPTIONS,sort_keys=True,separators=(',',':'))

def bson_utc_naive(value):
    # BSON Extended JSON decodifica por defecto datetime naive en UTC, NO hora local.
    if value.tzinfo is None:return value
    return value.astimezone(timezone.utc).replace(tzinfo=None)

def check_gold(output,status,finished):
    export=output/'v3.jsonl';runroot=output/'lake'
    if file_hash(export)!=status['export_sha256']:raise ValueError('Exportación modificada')
    current=json.loads((runroot/'lakehouse/current.json').read_text(encoding='utf-8'))
    if current['source_metadata'].get('export_hash')!=status['export_sha256']:
        raise ValueError('Gold no pertenece a esta captura Mongo')
    from taller4.lab import verify_snapshot
    verify_snapshot(runroot,current)
    con,_,_=open_gold(runroot,current)
    try:
        docs=[loads(line) for line in export.read_text(encoding='utf-8').splitlines() if line.strip()]
        raw=con.execute('SELECT raw_extended_json FROM read_parquet('+literal(runroot/current['bronze']/'position_events.parquet')+')').fetchall()
        if sorted(canonical(loads(x[0])) for x in raw)!=sorted(canonical(d) for d in docs):
            raise ValueError('Bronze no preserva todos los documentos Mongo')
        expected=[]
        for d in docs:
            when=bson_utc_naive(d['event_time']);ing=bson_utc_naive(d['ingestion_time'])
            lat=d['location']['coordinates'][1];lon=d['location']['coordinates'][0]
            expected.append((d.get('event_id',d['_id']),d['vessel_id'],d['river'],d['route_id'],when,ing,
                 float(lon),float(lat),float(d['speed_kmh']) if d.get('speed_kmh') is not None else None,
                 (ing-when).total_seconds(),int(abs(lat-d['route_reference_lat'])*111320>500)))
        actual=con.execute('''SELECT f.event_id,v.vessel_id,r.river_name,rt.route_id,f.event_time,f.ingestion_time,
                 f.longitude,f.latitude,f.speed_kmh,f.ingestion_delay_s,f.anomaly_sample
                 FROM fact_telemetria f JOIN dim_embarcacion v USING(vessel_sk)
                 JOIN dim_rio r USING(river_sk) JOIN dim_ruta rt USING(route_sk) ORDER BY f.event_id''').fetchall()
        expected.sort(key=lambda x:x[0])
        if not equivalent(expected,actual):raise ValueError('Gold difiere de los documentos Mongo en identidad o contenido')
        if current['quality']['discarded_rows']!=0:raise ValueError('Se esperó una corrida V3 limpia, pero hubo descartes')
        if any(x[0]!='NO_DOCUMENTADO' for x in con.execute('SELECT DISTINCT operator_name FROM dim_embarcacion').fetchall()):
            raise ValueError('Se inventó un operador no suministrado por la V3')
        status.pop('error',None)
        status.update(status='PASS',validated_at=datetime.now(timezone.utc).isoformat(),
                      bronze_documents_equal=True,gold_identity_and_payload_equal=True,
                      fact_rows=len(actual),m3_execution_id=finished['execution_id'],m3_batch=finished['batch_id'],
                      scd_business_history='NO_DOCUMENTADO; V3 no contiene catálogo histórico',
                      export_document_sha256=digest(sorted(canonical(d) for d in docs)))
        dump_json(output/'continuidad_v3.json',status)
        print(json.dumps(status,ensure_ascii=False,indent=2))
    finally:con.close()

def review_capture(output):
    output=Path(output).resolve()
    status=json.loads((output/'continuidad_v3.json').read_text(encoding='utf-8'))
    if status.get('verification_v3',{}).get('result')!='PASS' or not status.get('mongo_version'):
        raise ValueError('No hay una captura real V3 acreditada para revisar')
    dump_json(output/('revision_anterior_'+uuid.uuid4().hex[:6]+'.json'),status)
    runroot=output/'lake'
    finished=json.loads((runroot/'evidence/latest.json').read_text(encoding='utf-8'))
    if finished['result']!='PASS':raise ValueError('Pipeline M3 de la captura sin PASS')
    status['review_mode']='Cotejo local de la captura Mongo real ya exportada; no reconsulta el motor.'
    check_gold(output,status,finished)

def run(compose_dir,output):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    status={'status':'RUNNING','created_at':datetime.now(timezone.utc).isoformat(),
            'read_only_v3':True,'scope':'V3 real -> exportación -> Bronze -> Silver -> Gold; no benchmark Mongo vs DuckDB.'}
    try:
        process=subprocess.run(['docker','compose','exec','-T','app','python','-c',REMOTE],
             cwd=compose_dir,capture_output=True,text=True,encoding='utf-8',timeout=120)
        if process.returncode:raise RuntimeError(process.stderr[-6000:] or process.stdout[-6000:])
        data=json.loads(process.stdout)
        export=output/'v3.jsonl'
        export.write_text('\n'.join(data['documents'])+'\n',encoding='utf-8')
        status.update(run_id=data['run']['id'],verification_v3=data['verification'],mongo_version=data['mongo_version'],
                      export_sha256=file_hash(export),exported_rows=len(data['documents']))
        # Se ejecuta el pipeline existente, no un pipeline alternativo.
        runroot=output/'lake'
        from main import run_pipeline
        finished=run_pipeline(runroot,input_json=export,repeats=5)
        check_gold(output,status,finished)
    except Exception as exc:
        status.update(status='FAIL',error=str(exc));dump_json(output/'continuidad_v3.json',status);raise

def main():
    p=argparse.ArgumentParser(description='Cotejo de lectura real de V3 y pipeline M3')
    p.add_argument('--compose-dir',type=Path)
    p.add_argument('--revisar-captura',type=Path)
    p.add_argument('--output',type=Path,default=ROOT/'continuidad_v3'/uuid.uuid4().hex[:10])
    a=p.parse_args()
    if not a.revisar_captura and not a.compose_dir:p.error('Indicar --compose-dir o --revisar-captura')
    try:
        if a.revisar_captura:review_capture(a.revisar_captura)
        else:run(a.compose_dir,a.output)
    except Exception as exc:print('ERROR:',exc,file=sys.stderr);return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
