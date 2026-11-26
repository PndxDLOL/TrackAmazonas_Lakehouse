# Lectura de planes Q1

Indicador 1 como punto de entrada: lectura completa de hechos y alta cardinalidad previa a JOIN. El scan completo es necesario para estos resúmenes globales; nueve o tres filas finales no prueban lectura inútil. La oportunidad es agregación tardía: las dimensiones reciben un flujo con tantos eventos como el hecho. Se ensaya reducir ese flujo antes de unir, sin alegar un algoritmo incorrecto.

Leer de abajo hacia arriba: TABLE_SCAN/READ_PARQUET -> HASH_JOIN y HASH_GROUP_BY -> proyección/orden. ORDER_BY con 2, 3 o 9 resultados no es lo mismo que ordenar el hecho completo.

| Variante | Operador | Filas producidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 9 | 0.355 | {'Order By': ['t.anio ASC', 't.mes ASC', 'r.river_name ASC']} |
| before | HASH_GROUP_BY | 9 | 79.180 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['count_star()', 'sum(#3)', 'avg(#4)'], 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 62.198 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 19.493 | {'Join Type': 'INNER', 'Conditions': 'date_sk = date_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 140.107 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'river_sk', 'speed_kmh', 'anomaly_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: date_sk>=20260101 AND optional: date_sk<=20260331', 'optional: river_sk>=1 AND optional: river_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 90 | 1.525 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'anio', 'mes'], 'Estimated Cardinality': '90', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_tiempo.parquet'} |
| before | READ_PARQUET | 3 | 0.503 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 9 | 0.399 | {'Order By': ['t.anio ASC', 't.mes ASC', 'r.river_name ASC']} |
| after | HASH_GROUP_BY | 9 | 2.262 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['sum(#3)', 'sum(#4)', 'sum(#5)', 'sum(#6)'], 'Estimated Cardinality': '515963'} |
| after | HASH_JOIN | 15 | 2.847 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_JOIN | 15 | 1.316 | {'Join Type': 'INNER', 'Conditions': 'date_sk = date_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_GROUP_BY | 15 | 66.428 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'sum(#3)', 'count(#4)'], 'Estimated Cardinality': '515963'} |
| after | READ_PARQUET | 496989 | 130.880 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'river_sk', 'speed_kmh', 'anomaly_sample'], 'Estimated Cardinality': '515964', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| after | READ_PARQUET | 90 | 1.215 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'anio', 'mes'], 'Estimated Cardinality': '90', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_tiempo.parquet'} |
| after | READ_PARQUET | 3 | 0.477 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

Estos tiempos son del perfil, no de la tabla de benchmarks. Leer los planes completos en before_analyze.txt y after_analyze.txt.
Los JSON guardan el contador rows_scanned_counter con su nombre original: no tratarlo automáticamente como I/O físico.
