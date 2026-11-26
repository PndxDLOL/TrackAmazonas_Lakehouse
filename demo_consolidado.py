"""Demo de lectura: ejecuta SQL real, sin reconstruir datos ni refrescar el panel."""
from pathlib import Path
import argparse,json
from scripts.common import file_hash
from taller4.lab import verify_snapshot,equivalent
from consolidado.queries import ROOT,EXPERIMENTS,sql
from consolidado.runner import connection,validate_rules

def show(case,plan=False):
    pointer=json.loads((ROOT/'evidencia_consolidada/latest_full.json').read_text(encoding='utf-8'))
    runpath=ROOT/pointer['path'];record=json.loads((runpath/'run.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'lakehouse/current.json').read_text(encoding='utf-8'))
    verify_snapshot(ROOT,manifest)
    if record['batch_id']!=manifest['batch_id']:raise ValueError('El snapshot cambió desde la corrida completa')
    for name in ('gold','silver','bronze','source'):manifest[name]=manifest[name].replace('\\','/')
    layouts={'base':ROOT/manifest['gold']/'fact_telemetria','S64':runpath/'layouts/S64','S16':runpath/'layouts/S16'}
    spec=next(x for x in EXPERIMENTS if x['id']==case)
    conns=[];results=[]
    print('\nDEMO REAL',case,spec['title'],'| batch',manifest['batch_id'])
    print('La tabla histórica del HTML pertenece a',pointer['run_id'],'; esta demo vuelve a ejecutar el SQL.')
    try:
        for label in ('before','after'):
            variant=spec[label]
            for name,sha in record['layouts'][variant['layout']]['file_hashes'].items():
                if file_hash(layouts[variant['layout']]/name)!=sha:raise ValueError('Layout alterado')
            c=connection(ROOT,manifest,layouts,variant['layout']);conns.append(c)
            query=sql(variant['sql']);validate_rules(c,variant['sql'])
            if variant['setup']:c.execute(variant['setup'])
            print('\n'+label.upper()+'\n'+query)
            rows=c.execute(query).fetchall();results.append(rows)
            print('Filas:',len(rows));print(*rows[:10],sep='\n')
            if plan:print(c.execute('EXPLAIN ANALYZE '+query).fetchall()[0][-1])
        if not equivalent(*results):raise ValueError('Las respuestas no coinciden')
        print('\nIGUALDAD PASS. No se publicó otra corrida ni se midió un nuevo benchmark.')
    finally:
        for c in conns:c.close()

def main():
    p=argparse.ArgumentParser();p.add_argument('--experimento',choices=[x['id'] for x in EXPERIMENTS])
    p.add_argument('--plan',action='store_true');a=p.parse_args()
    if a.experimento:show(a.experimento,a.plan);return
    while True:
        chosen=input('\nCaso E1 (Q1), E3/E4 (Q5), E5 (Q8), A2 o salir: ').strip().upper()
        if chosen in ('SALIR','EXIT','Q'):break
        if chosen not in [x['id'] for x in EXPERIMENTS]:print('Caso desconocido');continue
        show(chosen,a.plan)
if __name__=='__main__':main()
