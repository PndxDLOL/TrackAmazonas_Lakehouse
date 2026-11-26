# C1: Q1 original sobre layout especializado

Consulta original M3: Q1; tipo de comparación: control colateral.
Mediana antes: 101.171 ms. Operador mayor del perfil: READ_PARQUET (35.070 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 9 | 0.072 | {'Order By': ['t.anio ASC', 't.mes ASC', 'r.river_name ASC']} |
| before | HASH_GROUP_BY | 9 | 20.582 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['count_star()', 'sum(#3)', 'avg(#4)'], 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 16.038 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '515964'} |
| before | HASH_JOIN | 496989 | 4.698 | {'Join Type': 'INNER', 'Conditions': 'date_sk = date_sk', 'Estimated Cardinality': '515964'} |
| before | READ_PARQUET | 496989 | 35.070 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'river_sk', 'speed_kmh', 'anomaly_sample'], 'Estimated Cardinality': '515964', 'Dynamic Filters': ['optional: date_sk>=20260101 AND optional: date_sk<=20260331', 'optional: river_sk>=1 AND optional: river_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/fact_telemetria/**/*.parquet'} |
| before | READ_PARQUET | 90 | 0.562 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'anio', 'mes'], 'Estimated Cardinality': '90', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_tiempo.parquet'} |
| before | READ_PARQUET | 3 | 0.221 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |
| after | ORDER_BY | 9 | 0.096 | {'Order By': ['t.anio ASC', 't.mes ASC', 'r.river_name ASC']} |
| after | HASH_GROUP_BY | 9 | 21.039 | {'Groups': ['#0', '#1', '#2'], 'Aggregates': ['count_star()', 'sum(#3)', 'avg(#4)'], 'Estimated Cardinality': '505439'} |
| after | HASH_JOIN | 496989 | 16.135 | {'Join Type': 'INNER', 'Conditions': 'river_sk = river_sk', 'Estimated Cardinality': '505446'} |
| after | HASH_JOIN | 496989 | 5.382 | {'Join Type': 'INNER', 'Conditions': 'date_sk = date_sk', 'Estimated Cardinality': '505446'} |
| after | READ_PARQUET | 496989 | 48.767 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'river_sk', 'speed_kmh', 'anomaly_sample'], 'Estimated Cardinality': '505446', 'Dynamic Filters': ['optional: date_sk>=20260101 AND optional: date_sk<=20260331', 'optional: river_sk>=1 AND optional: river_sk<=3'], 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/evidencia_consolidada/20261110T180854_e05e4e/layouts/S16/**/*.parquet'} |
| after | READ_PARQUET | 90 | 0.387 | {'Function': 'READ_PARQUET', 'Projections': ['date_sk', 'anio', 'mes'], 'Estimated Cardinality': '90', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_tiempo.parquet'} |
| after | READ_PARQUET | 3 | 0.179 | {'Function': 'READ_PARQUET', 'Projections': ['river_sk', 'river_name'], 'Estimated Cardinality': '3', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_rio.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 0.926; sin diferencia concluyente. Igualdad PASS en todas las muestras.
