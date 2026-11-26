# Lectura de planes Q5

Indicador 4: oportunidad de data skipping. El filtro de dimensión TA-001 genera dos claves SCD y un filtro dinámico sobre vessel_sk. En el orden por fecha, los min/max de vessel_sk se solapan ampliamente. El scan produce 621 coincidencias en el fixture de 500k, no significa que solo examinó 621 filas. El LEFT JOIN se ejecuta como RIGHT HASH_JOIN preservando las filas de la dimensión; no es un error.

Leer de abajo hacia arriba: TABLE_SCAN/READ_PARQUET -> HASH_JOIN y HASH_GROUP_BY -> proyección/orden. ORDER_BY con 2, 3 o 9 resultados no es lo mismo que ordenar el hecho completo.

| Variante | Operador | Filas producidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 2 | 0.204 | {'Order By': 'v.valid_from ASC'} |
| before | HASH_GROUP_BY | 2 | 2.615 | {'Groups': ['#0', '#1', '#2', '#3', '#4'], 'Aggregates': ['count(#5)', 'avg(#6)'], 'Estimated Cardinality': '515963'} |
| before | HASH_JOIN | 621 | 6.545 | {'Join Type': 'RIGHT', 'Conditions': 'vessel_sk = vessel_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 621 | 170.932 | {'Function': 'READ_PARQUET', 'Projections': ['event_id', 'vessel_sk', 'speed_kmh'], 'Estimated Cardinality': '515964', 'Dynamic Filters': 'optional: vessel_sk IN (172639912135211149, 1126220987821938738) AND optional: vessel_sk>=172639912135211149 AND optional: vessel_sk<=1126220987821938738 AND optional: vessel_sk IN BF(vessel_sk)', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 2 | 2.619 | {'Function': 'READ_PARQUET', 'Projections': ['vessel_sk', 'vessel_id', 'operator_name', 'service_class', 'valid_from', 'valid_to'], 'Filters': "vessel_id='TA-001'", 'Estimated Cardinality': '176', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_embarcacion.parquet'} |
| after | ORDER_BY | 2 | 0.507 | {'Order By': 'v.valid_from ASC'} |
| after | HASH_GROUP_BY | 2 | 2.754 | {'Groups': ['#0', '#1', '#2', '#3', '#4'], 'Aggregates': ['count(#5)', 'avg(#6)'], 'Estimated Cardinality': '513935'} |
| after | HASH_JOIN | 621 | 0.536 | {'Join Type': 'RIGHT', 'Conditions': 'vessel_sk = vessel_sk', 'Estimated Cardinality': '513936'} |
| after | READ_PARQUET | 621 | 88.771 | {'Function': 'READ_PARQUET', 'Projections': ['event_id', 'vessel_sk', 'speed_kmh'], 'Estimated Cardinality': '513936', 'Dynamic Filters': 'optional: vessel_sk IN (172639912135211149, 1126220987821938738) AND optional: vessel_sk>=172639912135211149 AND optional: vessel_sk<=1126220987821938738 AND optional: vessel_sk IN BF(vessel_sk)', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/evidence_m4/20261027T221222Z_440860/variants/q5_by_vessel/**/*.parquet'} |
| after | READ_PARQUET | 2 | 2.345 | {'Function': 'READ_PARQUET', 'Projections': ['vessel_sk', 'vessel_id', 'operator_name', 'service_class', 'valid_from', 'valid_to'], 'Filters': "vessel_id='TA-001'", 'Estimated Cardinality': '176', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/.codex/visualizations/2026/09/03/01a067d3-fd1c-74b0-aaa2-6d1bb97178e3/taller4_optimizacion/entrega/TrackAmazonas_Taller4_Equipo4/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_embarcacion.parquet'} |

Estos tiempos son del perfil, no de la tabla de benchmarks. Leer los planes completos en before_analyze.txt y after_analyze.txt.
Los JSON guardan el contador rows_scanned_counter con su nombre original: no tratarlo automáticamente como I/O físico.

Candidatos por min/max: 10/10 -> 6/10. Es potencial de descarte por estadísticas, no medición de disco.
Reescritura aislada 8534.805 ms; 14904223 bytes adicionales. El multiconjunto completo se verificó en ambos sentidos con EXCEPT ALL.
