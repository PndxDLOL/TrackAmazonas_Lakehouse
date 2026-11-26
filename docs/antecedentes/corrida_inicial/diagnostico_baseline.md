# Diagnóstico baseline M4

Fuente: SQL originales del M3, sin desactivar el optimizador.

## Q1: Muestras, anomalías y velocidad por río/mes

Motor DuckDB 1.5.6. Mediana baseline 386.249 ms.
Mayor tiempo de operador del perfil: READ_PARQUET, 140.107 ms; produce 496989 filas.
El operador mayor del perfil es de una ejecución instrumentada y puede diferir de la mediana sin instrumentación.

Indicador 1 como punto de entrada: lectura completa de hechos y alta cardinalidad previa a JOIN. El scan completo es necesario para estos resúmenes globales; nueve o tres filas finales no prueban lectura inútil. La oportunidad es agregación tardía: las dimensiones reciben un flujo con tantos eventos como el hecho. Se ensaya reducir ese flujo antes de unir, sin alegar un algoritmo incorrecto.

No se diagnostica estadística obsoleta solo por un error de estimación. EXPLAIN estimado y EXPLAIN ANALYZE real se guardan separados; ANALYZE no se aplica a archivos Parquet como reparación universal.

## Q5: Historia SCD2 de TA-001

Motor DuckDB 1.5.6. Mediana baseline 205.440 ms.
Mayor tiempo de operador del perfil: READ_PARQUET, 170.932 ms; produce 621 filas.
El operador mayor del perfil es de una ejecución instrumentada y puede diferir de la mediana sin instrumentación.

Indicador 4: oportunidad de data skipping. El filtro de dimensión TA-001 genera dos claves SCD y un filtro dinámico sobre vessel_sk. En el orden por fecha, los min/max de vessel_sk se solapan ampliamente. El scan produce 621 coincidencias en el fixture de 500k, no significa que solo examinó 621 filas. El LEFT JOIN se ejecuta como RIGHT HASH_JOIN preservando las filas de la dimensión; no es un error.

No se diagnostica estadística obsoleta solo por un error de estimación. EXPLAIN estimado y EXPLAIN ANALYZE real se guardan separados; ANALYZE no se aplica a archivos Parquet como reparación universal.

## Q8: Retrasos exactos por ruta

Motor DuckDB 1.5.6. Mediana baseline 286.239 ms.
Mayor tiempo de operador del perfil: HASH_GROUP_BY, 254.973 ms; produce 3 filas.
El operador mayor del perfil es de una ejecución instrumentada y puede diferir de la mediana sin instrumentación.

Indicador 1 como punto de entrada: lectura completa de hechos y alta cardinalidad previa a JOIN. El scan completo es necesario para estos resúmenes globales; nueve o tres filas finales no prueban lectura inútil. La oportunidad es agregación tardía: las dimensiones reciben un flujo con tantos eventos como el hecho. Se ensaya reducir ese flujo antes de unir, sin alegar un algoritmo incorrecto.

No se diagnostica estadística obsoleta solo por un error de estimación. EXPLAIN estimado y EXPLAIN ANALYZE real se guardan separados; ANALYZE no se aplica a archivos Parquet como reparación universal.

