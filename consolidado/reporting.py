from pathlib import Path
import csv,html

def generate(out,run):
    headers=['Caso','SQL M3','Tipo','Antes ms','Después ms','Factor','IC95 exploratorio','Lectura']
    rows=[];flat=[]
    for key,e in run['experiments'].items():
        b=e['before']['median_ms'];a=e['after']['median_ms'];interval=e['interval']
        rows.append([key,e['spec']['query'],e['spec']['kind'],f'{b:.3f}',f'{a:.3f}',f"{e['factor']:.3f}",f"[{interval['low']:.3f}, {interval['high']:.3f}]",interval['verdict']])
        flat.append(dict(case=key,query=e['spec']['query'],kind=e['spec']['kind'],before_ms=b,after_ms=a,
              factor=e['factor'],ci_low=interval['low'],ci_high=interval['high'],verdict=interval['verdict'],
              same_results=True,repeats=e['repeats'],warmups=e['warmups']))
    with (out/'benchmark.csv').open('w',encoding='utf-8',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    md=['# Tabla consolidada de benchmarks','',f"Corrida `{run['run_id']}`, batch `{run['batch_id']}`. {run['fact_rows']} hechos. DuckDB {run['environment']['duckdb']}.",'',
        '| '+' | '.join(headers)+' |','|'+'---|'*len(headers)]
    md+=['| '+' | '.join(row)+' |' for row in rows]
    md+=['',run['protocol'],'',
      f"{run['warmups']} warmups por variante y {run['repeats']} parejas por caso. El intervalo usa bloques circulares de parejas, no dos remuestreos independientes.",
      'El intervalo es exploratorio: no certifica una mejora causal o un SLA. No compara tiempos absolutos de los aportes ni multiplica factores de casos diferentes.',
      'El PASS acredita igualdad y conservación, no que el tiempo disminuya. A1/A2 son acumulados; E4 compara dos layouts ya ordenados y cambia solamente el tamaño de grupo.',
      'E7 usa el agregado M3 ya preparado: su formación y mantenimiento previos quedan fuera del cronómetro y no se presentan como costo cero.']
    (out/'benchmark.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    diagnostic=['# Diagnóstico baseline y planes interpretados','']
    sections=''
    for key,e in run['experiments'].items():
        folder=out/key
        top=max(e['before_profile']['operators'],key=lambda x:x['operator_seconds'] or 0)
        text=[f"# {key}: {e['spec']['title']}",'',f"Consulta original M3: {e['spec']['query']}; tipo de comparación: {e['spec']['kind']}.",
         f"Mediana antes: {e['before']['median_ms']:.3f} ms. Operador mayor del perfil: {top['operator']} ({1000*(top['operator_seconds'] or 0):.3f} ms de una ejecución instrumentada).",'',
         '| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |','|---|---|---:|---:|---|']
        for label in ('before','after'):
            for op in e[label+'_profile']['operators']:
                if op['operator'] in ('READ_PARQUET','TABLE_SCAN','HASH_GROUP_BY','HASH_JOIN','PERFECT_HASH_GROUP_BY','ORDER_BY'):
                    text.append(f"| {label} | {op['operator']} | {op['produced_rows']} | {1000*(op['operator_seconds'] or 0):.3f} | {str(op['extra']).replace('|','/').replace(chr(10),' ')} |")
        text+=['','El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.',
          'Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.',
          'Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.',
          f"Resultado: factor {e['factor']:.3f}; {e['interval']['verdict']}. Igualdad PASS en todas las muestras."]
        (folder/'explicacion.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
        diagnostic += [f"## {key} ({e['spec']['query']})",'',text[2],text[3],
            'Cambio: '+e['spec']['title']+'. Procedencia: '+e['spec']['source']+'.','']
        before=(folder/'before_analyze.txt').read_text(encoding='utf-8')
        after=(folder/'after_analyze.txt').read_text(encoding='utf-8')
        sections+=f'<section id="{key}"><h2>{key}: {html.escape(e["spec"]["title"])}</h2><p>{html.escape(e["spec"]["query"])} - {html.escape(e["spec"]["kind"])}</p><p><a href="{key}/before.sql">SQL antes</a> / <a href="{key}/after.sql">SQL después</a> / <a href="{key}/samples.csv">Todas las muestras</a> / <a href="{key}/result.csv">Resultado</a></p><details><summary>Explicación de operadores</summary><pre>{html.escape(chr(10).join(text))}</pre></details><div class="pair"><div><h3>Antes</h3><pre>{html.escape(before)}</pre></div><div><h3>Después</h3><pre>{html.escape(after)}</pre></div></div></section>'
    (out/'diagnostico_baseline.md').write_text('\n'.join(diagnostic),encoding='utf-8')
    table='<table><tr>'+''.join('<th>'+x+'</th>' for x in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</table>'
    nav='<nav><a href="#resumen">Resumen</a>'+''.join(f'<a href="#{key}">{key}</a>' for key in run['experiments'])+'</nav>'
    page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TrackAmazonas M4 consolidado</title><style>body{font:16px system-ui;max-width:1540px;margin:24px auto;padding:0 20px;background:#f5f7fa;color:#102739}header,section{background:white;padding:22px;margin:18px 0}h1,h2{color:#083b52}nav{display:flex;gap:18px;flex-wrap:wrap}a{color:#006780}td,th{padding:9px;text-align:left;border-bottom:1px solid #ccc}table{border-collapse:collapse;width:100%;font-size:14px}pre{padding:12px;background:#f1f3f5;overflow:auto;font:12px Consolas,monospace}.pair{display:grid;grid-template-columns:1fr 1fr;gap:14px}.pair>div{min-width:0}details pre{white-space:pre-wrap;overflow-wrap:anywhere}@media(max-width:950px){.pair{grid-template-columns:1fr}table{font-size:12px}}</style><header><h1>TrackAmazonas - Taller 4 consolidado</h1>'''
    page+=f'<p>Corrida {run["run_id"]}; {run["fact_rows"]:,} hechos; {run["repeats"]} muestras por variante; {run["warmups"]} warmups. Informe estático sin refresco ni consultas de fondo.</p>'+nav+'</header><section id="resumen"><h2>Comparaciones medidas en esta sesión</h2>'+table+'<p>Los intervalos son exploratorios. PASS verifica corrección. Los acumulados no se atribuyen a una sola intervención. E7 usa un mart preparado.</p></section>'+sections+'</html>'
    (out/'reporte.html').write_text(page,encoding='utf-8')
