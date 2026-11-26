# C2: Q8 original sobre layout especializado

Consulta original M3: Q8; tipo de comparación: control colateral.
Mediana antes: 242.017 ms. Operador mayor del perfil: HASH_GROUP_BY (84.211 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 3 | 0.137 | {'Order By': ['round(((100.0 * sum(f.late_sample)) / count_star()), 3) DESC', 'rt.route_id ASC']} |
| before | HASH_GROUP_BY | 3 | 84.211 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '515963'} |
| before | HASH_JOIN | 496989 | 13.688 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 14.469 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 31.317 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 3 | 0.219 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| before | READ_PARQUET | 3 | 0.220 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 3 | 0.133 | {'Order By': ['round(((100.0 * sum(f.late_sample)) / count_star()), 3) DESC', 'rt.route_id ASC']} |
| after | HASH_GROUP_BY | 3 | 102.017 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '505445'} |
| after | HASH_JOIN | 496989 | 18.748 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '505446'} |
| after | HASH_JOIN | 496989 | 19.886 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '505446'} |
| after | READ_PARQUET | 496989 | 57.906 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '505446', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/evidencia_consolidada/20261110T180854_e05e4e/layouts/S16/**/*.parquet'} |
| after | READ_PARQUET | 3 | 0.348 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| after | READ_PARQUET | 3 | 0.332 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 0.877; regresión observada. Igualdad PASS en todas las muestras.
