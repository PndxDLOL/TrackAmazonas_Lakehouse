# E5: Una llamada de cuantiles con lista

Consulta original M3: Q8; tipo de comparación: aislado.
Mediana antes: 364.467 ms. Operador mayor del perfil: HASH_GROUP_BY (142.049 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 3 | 0.177 | {'Order By': ['round(((100.0 * sum(f.late_sample)) / count_star()), 3) DESC', 'rt.route_id ASC']} |
| before | HASH_GROUP_BY | 3 | 142.049 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)', 'quantile_cont(#4)', 'quantile_cont(#5)'], 'Estimated Cardinality': '515963'} |
| before | HASH_JOIN | 496989 | 25.319 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 25.762 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 50.713 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 3 | 0.244 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| before | READ_PARQUET | 3 | 0.312 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 3 | 0.126 | {'Order By': ['unnamed_subquery.tardias_pct DESC', 'unnamed_subquery.route_id ASC']} |
| after | HASH_GROUP_BY | 3 | 90.197 | {'Groups': ['#0', '#1'], 'Aggregates': ['count_star()', 'sum(#2)', 'quantile_cont(#3)'], 'Estimated Cardinality': '515963'} |
| after | HASH_JOIN | 496989 | 25.830 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| after | HASH_JOIN | 496989 | 26.479 | {'Join Type': 'INNER', 'Conditions': 'route_sk = route_sk', 'Estimated Cardinality': '515964'} |
| after | READ_PARQUET | 496989 | 54.352 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'route_sk', 'ingestion_delay_s', 'late_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: river_sk>=1 AND optional: river_sk<=3', 'optional: route_sk>=1 AND optional: route_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| after | READ_PARQUET | 3 | 0.285 | {'Function': 'READ_PARQUET', 'Projections': ['route_sk', 'route_id'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_ruta.parquet'} |
| after | READ_PARQUET | 3 | 0.332 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 1.119; mejora observada. Igualdad PASS en todas las muestras.
