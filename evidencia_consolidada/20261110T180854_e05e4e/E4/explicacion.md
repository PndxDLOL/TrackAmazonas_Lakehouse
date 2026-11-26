# E4: Cambiar solo el grupo de 65536 a 16384

Consulta original M3: Q5; tipo de comparación: aislado escalonado.
Mediana antes: 54.149 ms. Operador mayor del perfil: READ_PARQUET (30.931 ms de una ejecución instrumentada).

| Variante | Operador | Filas emitidas | Tiempo perfil ms | Extra |
|---|---|---:|---:|---|
| before | ORDER_BY | 2 | 0.078 | {'Order By': 'v.valid_from ASC'} |
| before | HASH_GROUP_BY | 2 | 1.286 | {'Groups': ['#0', '#1', '#2', '#3', '#4'], 'Aggregates': ['count(#5)', 'avg(#6)'], 'Estimated Cardinality': '513935'} |
| before | HASH_JOIN | 621 | 0.286 | {'Join Type': 'RIGHT', 'Conditions': 'vessel_sk = vessel_sk', 'Estimated Cardinality': '513936'} |
| before | READ_PARQUET | 621 | 30.931 | {'Function': 'READ_PARQUET', 'Projections': ['event_id', 'vessel_sk', 'speed_kmh'], 'Estimated Cardinality': '513936', 'Dynamic Filters': 'optional: vessel_sk IN (172639912135211149, 1126220987821938738) AND optional: vessel_sk>=172639912135211149 AND optional: vessel_sk<=1126220987821938738 AND optional: vessel_sk IN BF(vessel_sk)', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/evidencia_consolidada/20261110T180854_e05e4e/layouts/S64/**/*.parquet'} |
| before | READ_PARQUET | 2 | 1.104 | {'Function': 'READ_PARQUET', 'Projections': ['vessel_sk', 'vessel_id', 'operator_name', 'service_class', 'valid_from', 'valid_to'], 'Filters': "vessel_id='TA-001'", 'Estimated Cardinality': '176', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_embarcacion.parquet'} |
| after | ORDER_BY | 2 | 0.054 | {'Order By': 'v.valid_from ASC'} |
| after | HASH_GROUP_BY | 2 | 0.841 | {'Groups': ['#0', '#1', '#2', '#3', '#4'], 'Aggregates': ['count(#5)', 'avg(#6)'], 'Estimated Cardinality': '505445'} |
| after | HASH_JOIN | 621 | 0.339 | {'Join Type': 'RIGHT', 'Conditions': 'vessel_sk = vessel_sk', 'Estimated Cardinality': '505446'} |
| after | READ_PARQUET | 621 | 13.693 | {'Function': 'READ_PARQUET', 'Projections': ['event_id', 'vessel_sk', 'speed_kmh'], 'Estimated Cardinality': '505446', 'Dynamic Filters': 'optional: vessel_sk IN (172639912135211149, 1126220987821938738) AND optional: vessel_sk>=172639912135211149 AND optional: vessel_sk<=1126220987821938738 AND optional: vessel_sk IN BF(vessel_sk)', 'Total Files Read': '3', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/evidencia_consolidada/20261110T180854_e05e4e/layouts/S16/**/*.parquet'} |
| after | READ_PARQUET | 2 | 0.960 | {'Function': 'READ_PARQUET', 'Projections': ['vessel_sk', 'vessel_id', 'operator_name', 'service_class', 'valid_from', 'valid_to'], 'Filters': "vessel_id='TA-001'", 'Estimated Cardinality': '176', 'Total Files Read': '1', 'Filename(s)': 'C:/Users/Juan David/Documents/Codex/TrackAmazonas_T4_Consolidado_20261110/Proyecto/lakehouse/gold/94be1ccb39cef7900103_c2d122009fa6/dim_embarcacion.parquet'} |

El tiempo del perfil y la mediana sin instrumentación son observaciones diferentes.
Las filas emitidas tras un filtro no son filas físicas examinadas. Los candidatos min/max no son un contador de row groups leídos.
Leer los planes íntegros before_estimated.txt, before_analyze.txt, after_estimated.txt y after_analyze.txt.
Resultado: factor 1.354; mejora observada. Igualdad PASS en todas las muestras.
