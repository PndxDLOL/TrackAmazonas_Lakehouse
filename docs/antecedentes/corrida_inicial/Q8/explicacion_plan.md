# Lectura de planes Q8

Indicador 1 como punto de entrada: lectura completa de hechos y alta cardinalidad previa a JOIN. El scan completo es necesario para estos resúmenes globales; nueve o tres filas finales no prueban lectura inútil. La oportunidad es agregación tardía: las dimensiones reciben un flujo con tantos eventos como el hecho. Se ensaya reducir ese flujo antes de unir, sin alegar un algoritmo incorrecto.

Leer de abajo hacia arriba: TABLE_SCAN/READ_PARQUET -> HASH_JOIN y HASH_GROUP_BY -> proyección/orden. ORDER_BY con 2, 3 o 9 resultados no es lo mismo que ordenar el hecho completo.

| Variante | Operador | Filas producidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 3 | 0.250 | {'Order By': ['round(((100.0 * sum(f.late_sample)) / count_star()), 3) DESC', 'rt.route_id ASC']} |
| before | HASH_GROUP_BY | 3 | 254.973 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '515963'} |
| before | HASH_JOIN | 496989 | 56.276 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 57.428 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 126.320 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 3 | 0.525 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| before | READ_PARQUET | 3 | 1.041 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 3 | 0.287 | {'Order By': ['round(((100.0 * a.late) / a.muestras), 3) DESC', 'rt.route_id ASC']} |
| after | HASH_JOIN | 3 | 0.510 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_JOIN | 3 | 0.577 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_GROUP_BY | 3 | 165.389 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '515963'} |
| after | READ_PARQUET | 496989 | 64.940 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| after | READ_PARQUET | 3 | 0.442 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| after | READ_PARQUET | 3 | 0.416 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

Estos tiempos son del perfil, no de la tabla de benchmarks. Leer los planes completos en before_analyze.txt y after_analyze.txt.
Los JSON guardan el contador rows_scanned_counter con su nombre original: no tratarlo automáticamente como I/O físico.
