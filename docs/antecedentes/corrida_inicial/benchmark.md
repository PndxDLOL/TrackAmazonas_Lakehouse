# Benchmark Taller 4

Corrida `20261027T221222Z_440860`; batch M3 `94be1ccb39cef7900103`; 496,989 hechos.

| Consulta | Intervención aislada | Antes ms | Después ms | Factor | Cambio % | Igualdad |
|---|---|---:|---:|---:|---:|---|
| Q1 | I-5 adaptada: agregación antes de equi-JOIN | 386.249 | 234.650 | 1.646x | 39.25 | PASS |
| Q5 | I-3: orden por vessel_sk en el mismo Parquet particionado | 205.440 | 106.187 | 1.935x | 48.31 | PASS |
| Q8 | I-5 adaptada: agregación antes de equi-JOIN | 286.239 | 290.173 | 0.986x | -1.37 | PASS |

Factor = mediana antes / mediana después. Menor que 1 significa regresión. No se eliminan muestras ni se exige una mejora positiva.

3 warmups por variante; 9 repeticiones; orden AB/BA alternado; perf_counter + fetchall; conexiones abiertas; caché caliente; sin perfilado en las muestras; tiempo de preparación separado.

Las variantes no son acumulativas. Q1/Q8 conservan el Gold original; Q5 conserva el SQL original y solo usa una copia con otro orden.
Q1/Q8 adaptan I-5 para reducir el volumen que llega a los equi-JOIN. No se observó un Nested Loop defectuoso: no se afirma sustituirlo por Hash Join.
La versión y el entorno están en resultados.json. El tiempo de EXPLAIN ANALYZE no se usa como la mediana de la tabla.
Las filas producidas por TABLE_SCAN no equivalen a todas las filas examinadas físicamente. Los candidatos de metadatos tampoco son grupos leídos observados.

La muestra es sintética de M3: cinco ráfagas de 800 barcos. Este benchmark no demuestra latencia de producción ni mide MongoDB.
