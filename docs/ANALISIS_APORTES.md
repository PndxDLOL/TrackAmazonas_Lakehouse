# Integración crítica de los aportes del Taller 4

## Criterio de integración

Se conservaron la arquitectura del módulo 3, las consultas canónicas Q1, Q5 y Q8, el snapshot de 496.989 hechos y las claves históricas SCD2. Los ZIP se inspeccionaron sin ejecutar sus programas. No se distribuye el entorno virtual del aporte de Cristian. Sus tiempos y los de Fabian corresponden a otras sesiones y entornos: se usan como hipótesis, nunca como medición de esta entrega.

| Aporte | Decisión aplicada | Comprobación y alcance |
|---|---|---|
| Cristian: 25 mediciones y 3 calentamientos | Adoptado | 25 parejas AB/BA por caso, con validación fuera del cronómetro |
| Ambos: cuantiles en una llamada con lista | Adoptado en E5 | Se comparan los mismos percentiles exactos, columnas, NULL y resultados |
| Cristian: separar orden y tamaño de grupo | Adoptado en E3 y E4 | E3 mantiene 65.536 filas; E4 parte del ordenado y cambia a 16.384 |
| Fabian: eliminar el JOIN temporal redundante | Adoptado en E2 | Primero exige igualdad de año/mes Hive frente a DIM_TIEMPO |
| Cristian: mart mensual ya creado en M3 | Adoptado en E7 como serving preparado | Se conservan sumas/denominadores. Su costo histórico de construcción no se midió aquí |
| Cristian: combinación y controles de full scan | Adoptado en A1, A2, C1 y C2 | No se atribuye un acumulado a un solo cambio |
| Fabian: regresión de las ocho queries | Adoptado | Las ocho consultas originales deben conservar sus resultados sobre S16 |
| Ambos: ANALYZE | Adoptado como control C0 | Vistas externas Parquet; no se fuerza un cambio de plan inexistente |
| Cristian: intervalo de incertidumbre | Corregido | Bootstrap circular de bloques de parejas; evita remuestrear antes/después independientemente |
| Cristian: candidatos min/max llamados grupos leídos | Corregido | candidate_groups describe candidatos, no acceso físico observado |
| Cristian: comparación de enteros convertidos a float | Corregido | Enteros se comparan exactamente para proteger claves mayores que 2^53 |
| Cristian: bytes comprimidos presentados como tamaño del archivo | Corregido | Se separan chunks comprimidos de bytes físicos de todos los Parquet |
| Fabian: claves sustitutas secuenciales en la tabla de hechos | No aplicado | Requiere remapear también dimensiones y validar todas las FK y SCD2. No justifica romper las claves estables |
| Fabian: nueva numeración de las queries | No aplicada | Se conserva Q1/Q5/Q8 del M3 y se nombran experimentos E1–E7 |

## Decisiones de corrección preservadas

EXCEPT ALL en ambas direcciones protege el multiconjunto completo al reescribir Parquet. Contar filas o comparar sumas por sí solos no detecta todos los cambios. Q1 usa SUM y COUNT de valores válidos, sin promediar promedios. Q8 calcula los cuantiles desde el detalle y nunca combina percentiles parciales.

Los coeficientes de la corrida inicial se preservan en docs/antecedentes/corrida_inicial: Q8 alcanzó 0,986x. Un resultado posterior distinto no borra ese antecedente. La nueva corrida tiene fecha, muestra, planes y entorno propios. Sus baselines pueden variar entre casos por el estado del equipo. Solo son comparables las dos variantes del mismo caso.

## Continuidad solicitada por el docente

La ruta final conserva MongoDB V3 como fuente operacional, Python como adaptador y DuckDB sobre Parquet como capa analítica. La captura real del 27 de octubre de 2026 demuestra 2.440 documentos/eventos con conservación de contenido e identidad. La evidencia histórica corregida de UTC se guarda completa, incluido el antecedente inicial. Hoy no se volvió a consultar Docker.

El fixture académico de 496.989 hechos se usa para rendimiento e historia SCD2 controlada. Su escala y sus cambios de operador no se atribuyen a la captura V3. NO_DOCUMENTADO identifica la historia de operador no disponible en esa fuente. Se eligió una sola arquitectura final y dos perfiles de entrada explícitos.

## Referencias verificadas

- Guía del Taller 4: diagnóstico, intervención y reflexión; rúbrica de 7 + 8 + 5 puntos.
- DuckDB 1.5, agregados: https://duckdb.org/docs/1.5/sql/functions/aggregates
- DuckDB 1.5, Parquet: https://duckdb.org/docs/1.5/data/parquet/tips
- DuckDB 1.5, metadatos: https://duckdb.org/docs/1.5/data/parquet/metadata
- DuckDB 1.5, índices y zonemaps: https://duckdb.org/docs/1.5/guides/performance/indexing
- DuckDB 1.5, ANALYZE: https://duckdb.org/docs/1.5/sql/statements/analyze
- DuckDB 1.5, EXPLAIN ANALYZE: https://duckdb.org/docs/1.5/guides/meta/explain_analyze
