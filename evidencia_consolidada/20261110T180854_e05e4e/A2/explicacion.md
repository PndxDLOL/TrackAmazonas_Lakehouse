# A2: Agregación temprana y cuantiles en lista

Consulta original M3: Q8; tipo de comparación: acumulado.
Mediana antes: 184.777 ms. Operador mayor del perfil: HASH_GROUP_BY (158.034 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 3 | 0.200 | {'Order By': ['round(((100.0 * sum(f.late_sample)) / count_star()), 3) DESC', 'rt.route_id ASC']} |
| before | HASH_GROUP_BY | 3 | 158.034 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '515963'} |
| before | HASH_JOIN | 496989 | 34.916 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 35.745 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 69.496 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 3 | 0.433 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| before | READ_PARQUET | 3 | 0.451 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 3 | 0.128 | {'Order By': ['round(((100.0 * a.late) / a.muestras), 3) DESC', 'rt.route_id ASC']} |
| after | HASH_JOIN | 3 | 0.139 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_JOIN | 3 | 0.190 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515963'} |
| after | HASH_GROUP_BY | 3 | 75.938 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)'], 'Estimated Cardinality': '515963'} |
| after | READ_PARQUET | 496989 | 44.200 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| after | READ_PARQUET | 3 | 0.349 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| after | READ_PARQUET | 3 | 0.342 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 1.710; mejora observada. Igualdad PASS en todas las muestras.
