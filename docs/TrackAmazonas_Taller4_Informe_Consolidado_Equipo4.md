# TrackAmazonas: optimización y rendimiento

Informe técnico consolidado del Taller 4. Equipo 4

Tópicos Avanzados en Bases de Datos. Institución Universitaria ITM. Periodo 2026-2S. Fecha de consolidación: 10 de noviembre de 2026.

Integrantes: Cristian Valdes Díaz, Miguel Rendón Barrios, Johan Galeano Pulgarín, Fabian Diaz Hurtado y Juan Rodríguez Leguizamón.

## Resumen ejecutivo

El laboratorio optimiza tres consultas existentes del Mini Lakehouse de TrackAmazonas: el resumen mensual por río (Q1), la historia de una embarcación (Q5) y los retrasos por ruta (Q8). Conserva Python, DuckDB y Parquet, el modelo estrella y los 496.989 hechos válidos del Taller 3. Los aportes de Cristian y Fabian amplían las alternativas, pero cada resultado de esta entrega proviene de una medición nueva bajo un mismo protocolo.

El diagnóstico encontró trabajo repetido al unir dimensiones antes de resumir, lectura poco selectiva de un Parquet ordenado por fecha y tres agregados de cuantiles sobre la misma medida. Las intervenciones principales registraron: Q1 121,636 a 76,522 ms; 1,59x; Q5 77,218 a 46,473 ms; 1,66x; Q8 364,467 a 325,667 ms; 1,12x. Cada comparación conservó las columnas y los valores de la consulta original.

La especialización tiene un costo: el layout de grupos pequeños mejoró la búsqueda por barco, pero la Q8 original sobre ese mismo layout pasó de 242,017 a 275,889 ms; 0,88x. Se recomienda conservar el Gold general y publicar el acceso especializado de forma separada. El agregado mensual existente permite acelerar informes repetidos, con un costo previo de preparación que este benchmark no mide.

## Alcance y entregables

Se entregan el proyecto reproducible, doce experimentos con SQL y planes completos, las muestras cronometradas, el reporte HTML, este informe de diez páginas, la presentación y las guías de exposición. La evidencia de MongoDB V3 del 27 de octubre de 2026 respalda la continuidad operacional. El conjunto sintético de rendimiento y la captura real de V3 tienen perfiles y alcances separados.

Lectura del informe: método y aportes p. 2; diagnóstico pp. 3–4; intervenciones pp. 5–7; benchmarks p. 8; reflexión p. 9; continuidad, rúbrica y fuentes p. 10.

Corrida de referencia: 20261110T180854_e05e4e. Batch M3: 94be1ccb39cef7900103. PASS acredita conservación y equivalencia, no una aceleración universal.

# 1. Método y evaluación de los aportes

## Condiciones comparables

Entorno: Windows 11, Python 3.12.14, DuckDB 1.5.6, pandas 3.0.1, NumPy 2.3.5 y PyArrow 26.0.0. Procesador AMD64 Family 23 Model 24, ocho procesadores lógicos disponibles. Todas las conexiones usan un hilo y UTC. Los tiempos incluyen execute y fetchall con perf_counter, con conexiones abiertas y caché caliente. No representan arranque en frío, concurrencia productiva ni un SLA.

Cada caso ejecuta tres calentamientos por variante y 25 parejas antes/después. Alternar AB/BA reduce la ventaja de ejecutar siempre segundo. Se verifica la respuesta fuera del tiempo medido en cada muestra; no se eliminan valores extremos. EXPLAIN, EXPLAIN ANALYZE, validación y construcción de layouts quedan fuera del cronómetro de consulta.

| Aporte | Integración crítica |
|---|---|
| Cristian: ablación y controles | E3 separa orden; E4 cambia solo grupos; A1/A2 acumulan; C1/C2 observan efectos globales. |
| Fabian: JOIN temporal y cuantiles | E2 elimina DIM_TIEMPO tras comprobar las particiones; E5 usa una lista de percentiles exactos. |
| Ambos: ANALYZE y regresión | C0 comprueba el alcance sobre vistas Parquet. Ocho SQL originales conservan sus respuestas. |
| Ajustes metodológicos | Parejas conservadas al remuestrear, enteros exactos, igualdad por EXCEPT ALL y bytes físicos separados de chunks. |
| Decisiones descartadas | No se renumeran Q1/Q5/Q8 ni se cambian claves sustitutas sin remapear dimensiones. No se copian tiempos de otros equipos. |

## Incertidumbre y trazabilidad

Se informa mediana, MAD e IQR. El intervalo exploratorio del factor usa 4.000 remuestreos circulares de bloques de cinco parejas, semilla 42. Mantiene el emparejamiento y parte de la dependencia temporal, pero no elimina deriva prolongada ni corrige comparaciones múltiples. Los baselines variaron entre casos; solo se comparan las dos variantes del mismo caso. No se multiplican factores de experimentos distintos.

La auditoría de ZIP y las decisiones de aceptación se encuentran en docs/ANALISIS_APORTES.md y procedencia_aportes.json. La corrida previa permanece en docs/antecedentes/corrida_inicial.

# 2. Diagnóstico de las consultas originales

| SQL y necesidad | Plan observado y problema |
|---|---|
| Q1: río y mes | READ_PARQUET emite 496.989 hechos. Dos HASH_JOIN transmiten ese volumen antes de HASH_GROUP_BY, que entrega nueve filas. |
| Q5: historia de TA-001 | Filtro en DIM_EMBARCACION entrega dos versiones; HASH_JOIN RIGHT mantiene semántica del LEFT JOIN. La lectura de hechos emite 621 filas, pero sus min/max permiten los diez grupos. |
| Q8: demora por ruta | Dos HASH_JOIN procesan 496.989 filas antes de HASH_GROUP_BY. Tres quantile_cont calculan 0,50, 0,95 y 0,99 sobre ingestion_delay_s. |

## Q1: agregar después de ampliar el contexto

La consulta pide nueve combinaciones de río y mes. El plan original une fechas y ríos a cada hecho para después resumir. No existe un Nested Loop que reemplazar: el motor ya usa HASH_JOIN. La I-5 se adapta como una reescritura relacional que reduce las filas de entrada a los joins. El escaneo completo sigue siendo necesario porque la consulta solicita todo el periodo.

## Q5: selectividad lógica y organización física

TA-001 aporta 621 de 496.989 eventos, cerca de 0,125 %. Sus 373 y 248 muestras corresponden a dos vigencias SCD2. El hecho general se ordenó por tiempo; las claves hash de barco se dispersan entre grupos, lo que ensancha min/max. Un filtro dinámico y 621 filas emitidas no demuestran que el motor haya leído solo 621 filas desde disco.

## Q8: el agregado exacto concentra trabajo

En el perfil original de E5, HASH_GROUP_BY consume 142,049 ms de tiempo de operador instrumentado. READ_PARQUET consume 50,713 ms. Son cifras de una ejecución perfilada, diferentes de la mediana sin perfilado de 364,467 ms. La hipótesis es reducir trabajo de agregación manteniendo el mismo grupo y los mismos percentiles exactos.

Planes íntegros y explicaciones: evidencia_consolidada/20261110T180854_e05e4e/E1, E3 y E5. Cada carpeta contiene before/after_estimated.txt, before/after_analyze.txt, JSON del perfil, SQL, result.csv, samples.csv y explicacion.md.

# 3. Interpretación de planes y estadísticas

| Indicador | Lectura comprobable |
|---|---|
| Q1: cardinalidad estimada | HASH_GROUP_BY estima 515.964 grupos y produce nueve. Es una sobreestimación visible; el taller no prueba que ANALYZE la resuelva. |
| Q5: filtro dinámico | READ_PARQUET muestra restricciones opcionales sobre las dos vessel_sk. El resultado del scan emite 621 filas en ambos layouts. |
| Q5: Total Files Read | El perfil informa tres archivos en ambas variantes. Este contador no describe los grupos descartados dentro de cada archivo. |
| Q8: número de agregados | El plan de E5 cambia de tres expresiones quantile_cont a una. Ese cambio sí está visible dentro de HASH_GROUP_BY. |

## Control C0: alcance de ANALYZE

ANALYZE recompone estadísticas de tablas de DuckDB; aquí los datos se exponen como vistas de Parquet externo. El control usa el mismo SQL y el mismo layout antes y después de ANALYZE. Resultado: 68,942 a 69,904 ms; 0,99x. El plan estimado permanece igual y el intervalo del factor contiene 1. No hay evidencia de una mejora por esta intervención.

## Qué se mide y qué se infiere

Los planes muestran operadores, estimaciones y cardinalidades producidas. Los metadatos muestran grupos cuyo rango min/max admite alguna de las dos claves de TA-001. La reducción de candidatos es compatible con una poda más eficaz, pero no equivale a un contador directo de grupos físicamente leídos. Tampoco operator_rows_scanned certifica bytes de disco o aciertos de caché.

La firma de plan puede mantener los mismos operadores mientras cambia el acceso efectivo a un archivo ordenado. Por eso el análisis de Q5 combina el SQL sin cambios, el layout verificado, los metadatos y la medición. Para afirmar I/O físico en producción harían falta métricas adicionales de almacenamiento o del sistema operativo.

## Vocabulario del módulo aplicado

Acceso columnar, proyección, selectividad, min/max, poda por grupos, filtros dinámicos, cardinalidad estimada/real, HASH_JOIN y HASH_GROUP_BY describen lo observado. No se informa un índice ART sobre la vista externa, un cambio ficticio de JOIN ni un partition pruning que las consultas globales no solicitan.

# 4. Intervención Q1: resumir antes de unir

Intervención principal E1, I-5 adaptada. Se agrupa el hecho por date_sk y river_sk, se calculan estadísticas suficientes y después se unen las dimensiones. Las claves de dimensión deben ser únicas. Un segundo agrupamiento combina los días de un mismo mes.

```
WITH base AS (
  SELECT date_sk, river_sk, count(*) AS n,
    sum(anomaly_sample) AS anomalias,
    sum(speed_kmh) AS suma_velocidad,
    count(speed_kmh) AS n_velocidad
  FROM fact_telemetria GROUP BY 1,2
)
-- Unir base a DIM_TIEMPO y DIM_RIO y agrupar por mes.
-- Media = SUM(suma_velocidad) / NULLIF(SUM(n_velocidad),0).
```

Este fragmento explica la operación. El SQL ejecutable completo y sus alias originales se entregan en E1/after.sql. Mantiene las 1.493 velocidades ausentes como NULL y evita promediar promedios. La tasa de anomalías mantiene como denominador todos los eventos del grupo.

| Indicador E1 | Antes | Después |
|---|---|---|
| Filas del hecho | 496.989 | 496.989 |
| Filas que llegan al JOIN | 496.989 | 15 |
| Filas finales | 9 | 9 |
| Mediana (ms) | 121,636 | 76,522 |

Resultado: 1,59x. El escaneo permanece, pero reduce el trabajo de combinación y agrupación de atributos. El plan posterior muestra un HASH_GROUP_BY previo y HASH_JOIN de 15 filas. La sobreestimación del número de grupos persiste; mejorar un plan no exige que todas sus estimaciones queden corregidas.

## Alternativas de los aportes

E2 elimina únicamente el JOIN a DIM_TIEMPO y usa year/month de Hive: 108,658 a 88,055 ms; 1,23x. Se rechaza si esas particiones difieren de los atributos de la dimensión. E7 consulta AGG_RIO_MES del M3: 377,983 a 29,641 ms; 12,75x. Conserva numeradores y denominadores, pero su preparación histórica y su mantenimiento quedan fuera de este ensayo. No se trata como una reescritura gratuita del detalle.

# 5. Intervención Q5: orden y grupos Parquet

Intervención principal E3, I-3. Mantiene el SQL de Q5, las claves estables y la partición year/month. Ordena físicamente los hechos por vessel_sk, event_time y event_id dentro del año/mes. Compresión ZSTD y grupos objetivo de 65.536 filas se mantienen respecto de la base. E4 parte del ordenado S64 y cambia solo el tamaño objetivo a 16.384.

```
COPY (SELECT * FROM fact_telemetria
  ORDER BY year, month, vessel_sk, event_time, event_id)
TO 'carpeta_nueva' (FORMAT PARQUET, COMPRESSION ZSTD,
  ROW_GROUP_SIZE 65536, PARTITION_BY(year,month));
```

| Métrica | Base | S64 | S16 |
|---|---|---|---|
| Grupos totales | 10 | 10 | 33 |
| Candidatos min/max | 10 | 6 | 6 |
| Filas en candidatos | 496.989 | 361.542 | 98.304 |
| Archivos | 3 | 3 | 3 |
| Bytes físicos | 13.415.083 | 14.904.223 | 16.174.300 |

E3: 77,218 a 46,473 ms; 1,66x. E4, comparando S64 contra S16: 54,149 a 39,988 ms; 1,35x. A1 compara base contra S16 y acumula ambos cambios: 157,675 a 54,121 ms; 2,91x. Se reportan como experimentos diferentes. Seis grupos candidatos representan menos filas en S16 porque cada grupo es menor.

## Costo de la especialización

Construir S64 tomó 2528,386 ms; construir S16 desde S64, 1673,220 ms. Estos tiempos cubren COPY, no las verificaciones completas posteriores. S64 aumenta el tamaño físico un 11,1 % y S16 un 20,6 % frente a la base. Ambos mantienen el mismo multiconjunto mediante EXCEPT ALL en ambas direcciones.

La reducción de Q5 convive con un costo en consultas globales: C2 cae a 0,88x. Se conserva el Gold general y se entrega S16 como variante selectiva experimental. La combinación elegida en producción deberá evaluarse con frecuencia de consulta, espacio, costo de refresco y concurrencia.

# 6. Intervención Q8: cuantiles en una lista

E5 conserva el detalle, los JOIN y los grupos route_id/river_name. Reemplaza tres llamadas escalares por una llamada de quantile_cont con lista. DuckDB admite una lista de fracciones y devuelve los valores en una lista, que se proyecta después con los alias originales.

```
-- Antes: tres expresiones sobre la misma medida
quantile_cont(ingestion_delay_s, 0.50)
quantile_cont(ingestion_delay_s, 0.95)
quantile_cont(ingestion_delay_s, 0.99)
-- Despues, dentro del mismo GROUP BY
quantile_cont(ingestion_delay_s, [0.50,0.95,0.99]) AS q
-- Proyeccion exterior: q[1], q[2], q[3]
```

| Indicador E5 | Antes | Después |
|---|---|---|
| Agregados quantile_cont | 3 | 1 con lista |
| Filas que llegan al agregado | 496.989 | 496.989 |
| Filas finales | 3 | 3 |
| Mediana (ms) | 364,467 | 325,667 |

Resultado: 1,12x. El perfil de HASH_GROUP_BY registra 142,049 ms antes y 90,197 ms después en sus ejecuciones instrumentadas. Esto apoya la hipótesis de reducir trabajo repetido, sin probar por sí solo una implementación interna concreta o un número exacto de ordenamientos. Se conservan los cuantiles continuos exactos y la política de NULL.

## Ablación y acumulado

E6 mueve la agregación antes de los JOIN y mantiene tres cuantiles: 493,010 a 320,010 ms; 1,54x. Solo admite la reescritura si cada grupo de claves corresponde a un grupo final de ruta/río; de otra forma, los percentiles parciales no serían combinables. A2 incorpora también la lista: 184,777 a 108,082 ms; 1,71x. Su mejora se atribuye a la combinación de cambios.

El antecedente inicial de Q8 alcanzó 0,986x y permanece documentado. El resultado nuevo de E6 pertenece a otra sesión y no invalida aquel. Los cuantiles exactos requieren conservar información del detalle: no se reconstruye un p95 global tomando el promedio de los p95 mensuales.

# 7. Benchmarks consolidados

Medianas en ms. Factor = antes/después. 25 parejas, tres calentamientos por variante. Corrida 20261110T180854_e05e4e. Las doce comparaciones tienen igualdad de resultados PASS.

| Caso y problema | Intervención | Antes | Después | Factor | Plan/acceso |
|---|---|---|---|---|---|
| C0: estadísticas | ANALYZE | 68,942 | 69,904 | 0,99 | Igual |
| E1: JOIN de Q1 | Agregación previa | 121,636 | 76,522 | 1,59 | 496.989 a 15 |
| E2: JOIN temporal | Usar año/mes Hive | 108,658 | 88,055 | 1,23 | Un JOIN menos |
| E3: acceso Q5 | Orden S64 | 77,218 | 46,473 | 1,66 | Layout cambia |
| E4: grupos Q5 | S64 contra S16 | 54,149 | 39,988 | 1,35 | Grupos menores |
| E5: cuantiles Q8 | Una lista | 364,467 | 325,667 | 1,12 | 3 agregados a 1 |
| E6: JOIN de Q8 | Agregación previa | 493,010 | 320,010 | 1,54 | 496.989 a 3 |
| E7: resumen Q1 | Mart M3 preparado | 377,983 | 29,641 | 12,75 | Lee agregado |
| A1: Q5 acumulado | Orden y S16 | 157,675 | 54,121 | 2,91 | Layout cambia |
| A2: Q8 acumulado | Previo y lista | 184,777 | 108,082 | 1,71 | JOIN y agregado |
| C1: full scan Q1 | SQL igual en S16 | 101,171 | 109,276 | 0,93 | Layout cambia |
| C2: full scan Q8 | SQL igual en S16 | 242,017 | 275,889 | 0,88 | Layout cambia |

## Lectura de los resultados

C0 y C1 no presentan una diferencia concluyente: sus intervalos incluyen 1. C2 muestra regresión observada, con intervalo exploratorio [0,678, 0,922]. Los otros casos muestran mejoras dentro de esta sesión. benchmark.csv/md conserva todos los intervalos y samples.csv cada muestra, sin descartar las lentas.

A1 y A2 son acumulados. E4 usa S64 como antes. E7 utiliza una tabla preparada previamente. Las medianas baseline de Q8, por ejemplo, varían entre casos; no se comparan tiempos absolutos entre filas para clasificar alternativas. Un laboratorio con varios procesos activos conserva incertidumbre incluso con emparejamiento.

El tiempo de EXPLAIN ANALYZE es una ejecución instrumentada, no el promedio ni la mediana de esta tabla. El número de candidatos min/max es evidencia de posibilidad de poda, no de lectura física observada.

# 8. Reflexión y decisión arquitectural

La arquitectura final conserva MongoDB como fuente operacional V3, el adaptador Python y Bronze/Silver/Gold en Parquet, consultados con DuckDB. El Taller 4 cambia las decisiones de acceso y consulta sobre Gold. No sustituye la base operacional, el modelo estrella ni el grano de una fila por evento válido.

## Gold general y accesos especializados

El orden por fecha facilita la extracción y conserva buena localidad temporal, pero una pregunta selectiva por embarcación necesita otra localidad. C2 demuestra que especializar todos los hechos por barco puede perjudicar agregaciones globales. Por ello se mantiene Gold como referencia y se publica una variante selectiva identificada por snapshot, con costo de espacio y reconstrucción explícitos. En producción se conservaría solo si la frecuencia y el beneficio de Q5 amortizan ese costo.

## Consultas y agregados como contratos

Se recomienda E1 para Q1 y E5 para Q8 sobre la base general. A2 es una alternativa validada para Q8 con precondiciones adicionales. AGG_RIO_MES sirve informes mensuales repetidos cuando el grano coincide. Se guardan sumas y conteos para medidas no aditivas. Los percentiles exactos siguen dependiendo del detalle; una aproximación futura requeriría un requisito de precisión explícito y otro experimento.

## Qué se incorporaría al pipeline M3

Cada publicación debería guardar versión del SQL, distribución por partición, cantidad y tamaño de archivos, estadísticos y pruebas semánticas de las consultas críticas. La selección de un layout debe basarse en una carga de trabajo ponderada, no en una sola consulta. Los cambios en catálogo, vigencias y claves requieren controles de FK y SCD2 antes de publicar. Un fallo conserva current.json y la versión anterior.

## Límites antes de producción

Este ensayo usa un hilo, caché caliente y datos sintéticos. Faltan repeticiones en sesiones independientes, concurrencia, memoria pico validada, lecturas en frío, almacenamiento remoto y mantenimiento incremental. Los intervalos no sustituyen esas pruebas. El diseño local usa snapshots y publicación controlada; no acredita transacciones multiusuario de un formato de tablas como Iceberg o Delta.

La mejora pedagógica central es justificar el acceso por su pregunta, verificar la respuesta y aceptar costos medidos. El control ANALYZE sin mejora y la regresión global son razones de diseño, no resultados que deban ocultarse.

# 9. Continuidad, comprobación y fuentes

## Respuesta a la observación del docente

La V3 real se comprobó el 27 de octubre de 2026 mediante una exportación de lectura de MongoDB 8.0.32: 2.440 documentos, 2.440 hechos y conservación de identidad y contenido. Una revisión local corrigió la interpretación UTC de fechas BSON sin zona; el antecedente inicial y la corrección permanecen en continuidad_v3. Esta entrega conserva esa captura y no afirma una nueva ejecución Docker el 10 de noviembre.

El fixture de rendimiento conserva 505.500 filas Bronze, 496.989 válidas y 8.511 descartadas, con 800 barcos y 880 versiones SCD2. La captura V3 no aporta catálogo histórico de operadores y se identifica como NO_DOCUMENTADO. Se usan dos perfiles explícitos dentro de la misma arquitectura, sin atribuir la historia sintética a MongoDB.

| Rúbrica / evidencia | Ubicación verificable |
|---|---|
| Diagnóstico: 7 puntos | E1/E3/E5: planes estimados, reales, JSON y explicación de operadores. |
| Intervención: 8 puntos | SQL antes/después, igualdad, muestras, layout y precondiciones. |
| Informe/reflexión: 5 puntos | Diez páginas, tabla completa y decisión basada en beneficio y regresión. |
| Pruebas automatizadas | 23 descubiertas: 22 aprobadas y una Delta opcional omitida. docs/pruebas_consolidadas.json/txt. |
| Integridad y regresión | 16 hashes de Silver/Gold y ocho consultas originales equivalentes sobre S16. |

## Material utilizado

ITM, Taller 4: Lab de Optimización y Rendimiento, 11 páginas, apartados 1–5. Aportes Aporte_Cristian.zip y Aporte_Fabian.zip, auditados el 10 de noviembre de 2026; procedencia y decisiones en docs/ANALISIS_APORTES.md. Proyecto y evidencia del Equipo 4 de los módulos 2 y 3, conservados como antecedentes.

[Agregados y quantile_cont](https://duckdb.org/docs/1.5/sql/functions/aggregates)

[Tamaño de grupos Parquet](https://duckdb.org/docs/1.5/data/parquet/tips)

[Metadatos Parquet](https://duckdb.org/docs/1.5/data/parquet/metadata)

[Zonemaps e índices](https://duckdb.org/docs/1.5/guides/performance/indexing)

[Alcance de ANALYZE](https://duckdb.org/docs/1.5/sql/statements/analyze)

[Lectura de EXPLAIN ANALYZE](https://duckdb.org/docs/1.5/guides/meta/explain_analyze)

Los tiempos son mediciones del laboratorio, no cifras de la documentación. El repositorio del equipo debe actualizarse con estos archivos antes de entregar; esta consolidación no publica ni modifica GitHub automáticamente.
