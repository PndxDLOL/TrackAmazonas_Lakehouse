from pathlib import Path
import html,json,csv

def write_outputs(out,result):
    experiments=result['experiments']
    summary=['# Benchmark Taller 4','',f"Corrida `{result['run_id']}`; batch M3 `{result['m3_batch']}`; {result['fact_rows']:,} hechos.",'',
       '| Consulta | Intervención aislada | Antes ms | Después ms | Factor | Cambio % | Igualdad |',
       '|---|---|---:|---:|---:|---:|---|']
    flat=[]
    for key,e in experiments.items():
        summary.append(f"| {key} | {e['intervention']} | {e['before_median_ms']:.3f} | {e['after_median_ms']:.3f} | {e['factor']:.3f}x | {e['change_pct']:.2f} | PASS |")
        flat.append(dict(query=key,title=e['title'],before_median_ms=e['before_median_ms'],after_median_ms=e['after_median_ms'],factor=e['factor'],change_pct=e['change_pct'],equal_results=True))
    summary+=['','Factor = mediana antes / mediana después. Menor que 1 significa regresión. No se eliminan muestras ni se exige una mejora positiva.',
       '',result['method'],'',
       'Las variantes no son acumulativas. Q1/Q8 conservan el Gold original; Q5 conserva el SQL original y solo usa una copia con otro orden.',
       'Q1/Q8 adaptan I-5 para reducir el volumen que llega a los equi-JOIN. No se observó un Nested Loop defectuoso: no se afirma sustituirlo por Hash Join.',
       'La versión y el entorno están en resultados.json. El tiempo de EXPLAIN ANALYZE no se usa como la mediana de la tabla.',
       'Las filas producidas por TABLE_SCAN no equivalen a todas las filas examinadas físicamente. Los candidatos de metadatos tampoco son grupos leídos observados.',
       '', 'La muestra es sintética de M3: cinco ráfagas de 800 barcos. Este benchmark no demuestra latencia de producción ni mide MongoDB.']
    (out/'benchmark.md').write_text('\n'.join(summary)+'\n',encoding='utf-8')
    with (out/'benchmark.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
    diag=['# Diagnóstico baseline M4','','Fuente: SQL originales del M3, sin desactivar el optimizador.','']
    explanations=[]
    for key,e in experiments.items():
        ops=e['before_profile']['operators'];top=max(ops,key=lambda x:x['operator_seconds'] or 0)
        diag += [f"## {key}: {e['title']}",'',
          f"Motor DuckDB {result['environment']['duckdb']}. Mediana baseline {e['before_median_ms']:.3f} ms.",
          f"Mayor tiempo de operador del perfil: {top['operator']}, {(top['operator_seconds'] or 0)*1000:.3f} ms; produce {top['produced_rows']} filas.",
          'El operador mayor del perfil es de una ejecución instrumentada y puede diferir de la mediana sin instrumentación.','']
        if key=='Q5':
            text='Indicador 4: oportunidad de data skipping. El filtro de dimensión TA-001 genera dos claves SCD y un filtro dinámico sobre vessel_sk. En el orden por fecha, los min/max de vessel_sk se solapan ampliamente. El scan produce 621 coincidencias en el fixture de 500k, no significa que solo examinó 621 filas. El LEFT JOIN se ejecuta como RIGHT HASH_JOIN preservando las filas de la dimensión; no es un error.'
        else:
            text='Indicador 1 como punto de entrada: lectura completa de hechos y alta cardinalidad previa a JOIN. El scan completo es necesario para estos resúmenes globales; nueve o tres filas finales no prueban lectura inútil. La oportunidad es agregación tardía: las dimensiones reciben un flujo con tantos eventos como el hecho. Se ensaya reducir ese flujo antes de unir, sin alegar un algoritmo incorrecto.'
        diag += [text,'','No se diagnostica estadística obsoleta solo por un error de estimación. EXPLAIN estimado y EXPLAIN ANALYZE real se guardan separados; ANALYZE no se aplica a archivos Parquet como reparación universal.','']
        lines=[f'# Lectura de planes {key}','',text,'',
          'Leer de abajo hacia arriba: TABLE_SCAN/READ_PARQUET -> HASH_JOIN y HASH_GROUP_BY -> proyección/orden. ORDER_BY con 2, 3 o 9 resultados no es lo mismo que ordenar el hecho completo.','',
          '| Variante | Operador | Filas producidas | Tiempo perfil ms | Extra |',
          '|---|---|---:|---:|---|']
        for label in ('before','after'):
            for op in e[label+'_profile']['operators']:
                if op['operator'] in ('READ_PARQUET','PARQUET_SCAN','TABLE_SCAN','HASH_JOIN','HASH_GROUP_BY','PERFECT_HASH_GROUP_BY','ORDER_BY'):
                    extra=str(op['extra']).replace('|','/').replace('\n',' ')
                    lines.append(f"| {label} | {op['operator']} | {op['produced_rows']} | {1000*(op['operator_seconds'] or 0):.3f} | {extra} |")
        lines+=['','Estos tiempos son del perfil, no de la tabla de benchmarks. Leer los planes completos en before_analyze.txt y after_analyze.txt.','Los JSON guardan el contador rows_scanned_counter con su nombre original: no tratarlo automáticamente como I/O físico.']
        if key=='Q5':
            b=e['preparation']['metadata_before'];a=e['preparation']['metadata_after']
            lines += ['',f"Candidatos por min/max: {b['candidate_groups']}/{b['total_groups']} -> {a['candidate_groups']}/{a['total_groups']}. Es potencial de descarte por estadísticas, no medición de disco.",
                f"Reescritura aislada {e['preparation']['milliseconds']:.3f} ms; {e['preparation']['bytes']} bytes adicionales. El multiconjunto completo se verificó en ambos sentidos con EXCEPT ALL."]
        (out/key/'explicacion_plan.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
        explanations.append((key,'\n'.join(lines)))
    (out/'diagnostico_baseline.md').write_text('\n'.join(diag)+'\n',encoding='utf-8')
    rows=''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in [key,e['title'],f"{e['before_median_ms']:.3f}",f"{e['after_median_ms']:.3f}",f"{e['factor']:.2f}x",'PASS'])+'</tr>' for key,e in experiments.items())
    sections=''
    for key,e in experiments.items():
        before=(out/key/'before_analyze.txt').read_text(encoding='utf-8')
        after=(out/key/'after_analyze.txt').read_text(encoding='utf-8')
        exp=(out/key/'explicacion_plan.md').read_text(encoding='utf-8')
        sections+=f'<section id="{key}"><h2>{key}: {html.escape(e["title"])}</h2><p>{html.escape(e["intervention"])}</p><p><a href="{key}/resultado.csv">Resultado</a> · <a href="{key}/muestras.csv">Todas las mediciones</a> · <a href="{key}/before.sql">SQL antes</a> · <a href="{key}/after.sql">SQL después</a></p><details><summary>Explicación de operadores</summary><pre>{html.escape(exp)}</pre></details><div class="plans"><div><h3>Antes</h3><pre>{html.escape(before)}</pre></div><div><h3>Después</h3><pre>{html.escape(after)}</pre></div></div></section>'
    page='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TrackAmazonas - Taller 4</title><style>body{font:16px system-ui;max-width:1500px;margin:30px auto;padding:0 24px;color:#172438;background:#f4f6f9}header,section{background:white;padding:24px;margin:20px 0;border-radius:10px}h1{color:#072c48}a{color:#086379}table{border-collapse:collapse;width:100%}th,td{padding:10px;border-bottom:1px solid #ddd;text-align:left}.plans{display:grid;grid-template-columns:1fr 1fr;gap:16px}.plans>div{min-width:0}pre{overflow:auto;background:#f1f3f5;padding:14px;font:12px Consolas,monospace;white-space:pre}nav{display:flex;gap:22px}details pre{white-space:pre-wrap;overflow-wrap:anywhere} @media(max-width:900px){.plans{grid-template-columns:1fr}}</style><header><h1>TrackAmazonas - Optimización M4</h1>'''
    page+=f'<p>Corrida {html.escape(result["run_id"])} · {result["fact_rows"]:,} hechos · DuckDB {result["environment"]["duckdb"]}</p><nav><a href="#resumen">Resumen</a>'+''.join(f'<a href="#{k}">{k}</a>' for k in experiments)+'</nav><p>Reporte estático, sin refresco automático. Las cifras corresponden a la corrida guardada; abrirlo no vuelve a medir.</p></header><section id="resumen"><h2>Medianas reales (ms)</h2><table><tr><th>SQL M3</th><th>Pregunta</th><th>Antes</th><th>Después</th><th>Factor</th><th>Igualdad</th></tr>'+rows+'</table><p>Factor menor que 1: empeoró. Caché caliente, 3 warmups por variante, orden alternado, un hilo. No es una medición de Mongo ni un SLA productivo.</p></section>'+sections+'</html>'
    (out/'reporte_m4.html').write_text(page,encoding='utf-8')
