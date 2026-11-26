# E7: Consultar AGG_RIO_MES existente

Consulta original M3: Q1; tipo de comparación: serving preparado.
Mediana antes: 377.983 ms. Operador mayor del perfil: READ_PARQUET (98.277 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 9 | 0.244 | {'Order By': ['t.anio ASC', 't.mes ASC', 'r.river_name ASC']} |
| before | HASH_GROUP_BY | 9 | 59.718 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['count_star()', 'sum(#3)', 'avg(#4)'], 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 50.758 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 15.426 | {'Join Type': 'INNER', 'Conditions': 'date_sk = date_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 98.277 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'river_sk', 'speed_kmh', 'anomaly_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: date_sk>=20260101 AND optional: date_sk<=20260331', 'optional: river_sk>=1 AND optional: river_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 90 | 1.248 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'anio', 'mes'], 'Estimated Cardinality': '90', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_tiempo.parquet'} |
| before | READ_PARQUET | 3 | 0.491 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 9 | 0.174 | {'Order By': ['CAST(a."year" AS INTEGER) ASC', 'CAST(a."month" AS INTEGER) ASC', 'r.river_name ASC']} |
| after | HASH_GROUP_BY | 9 | 2.033 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['sum(#3)', 'sum(#4)', 'sum(#5)', 'sum(#6)'], 'Estimated Cardinality': '8'} |
| after | HASH_JOIN | 9 | 0.158 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '9'} |
| after | READ_PARQUET | 9 | 1.370 | {'Function': 'READ_PARQUET', 'Projections': ['year', 'month', 'river_sk', 'event_count', 'anomaly_samples', 'speed_sum', 'speed_count'], 'Estimated Cardinality': '9', 'Dynamic Filters': 'optional: river_sk>=1 AND optional: river_sk<=3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/agg_rio_mes.parquet'} |
| after | READ_PARQUET | 3 | 0.502 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 12.752; mejora observada. Igualdad PASS en todas las muestras.
