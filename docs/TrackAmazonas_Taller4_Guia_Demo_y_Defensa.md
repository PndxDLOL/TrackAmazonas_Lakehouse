# Guía de laboratorio, demo y defensa

TrackAmazonas. Taller 4, Equipo 4. Esta guía explica la ejecución real, la evidencia y las respuestas para defender la solución consolidada. La presentación del equipo dura hasta diez minutos; la demostración de un integrante dispone de cinco minutos adicionales.

## Preparación y primer uso

Descomprima el proyecto en una carpeta propia. Conserve Proyecto completo: el manifest, Silver/Gold y las variantes medidas están incluidos. No copie únicamente los archivos .py. Requiere Python 3.12 o posterior compatible con las versiones fijadas; la entrega se comprobó con 3.12.14. La primera instalación requiere conexión para descargar las dependencias.

```
cd "C:/ruta/TrackAmazonas/Proyecto"
py -3 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe demo_consolidado.py
```

También puede abrir Preparar_Entorno.cmd y después Iniciar_Demo.cmd. Los lanzadores .cmd evitan la asociación de archivos .ps1 que antes pedía seleccionar una aplicación. Si Python no aparece, revise su instalación o use la ruta de un Python compatible. No hace falta activar el entorno ni cambiar una política de PowerShell.

## Qué abrir antes de exponer

Abra Ver_Evidencia.cmd, que selecciona reporte.html de latest_full.json. Ese HTML es estático: permite recorrer resultados, desplegar explicaciones y comparar planes sin refrescos automáticos. Mantenga otra ventana de terminal para ejecutar SQL real con demo_consolidado.py. El HTML muestra una corrida registrada; la consola vuelve a consultar los Parquet.

No necesita Docker para repetir las mediciones sobre el Gold incluido. La evidencia histórica MongoDB se consulta en docs/continuidad_v3_validada.json; validar de nuevo la fuente real exige el motor V3 y sus dependencias.

# 1. Comandos y efecto de cada ejecución

```
./.venv/Scripts/python.exe -m consolidado.selftest
```

Descubre las pruebas M3, M4 inicial y consolidación. El resultado esperado del código entregado es 22 aprobadas y una omitida por la extensión opcional Delta, sin fallos. Escribe docs/pruebas_consolidadas.json/txt. No equivale a consultar MongoDB ni habilita una afirmación sobre Delta.

```
./.venv/Scripts/python.exe demo_consolidado.py --experimento E1
./.venv/Scripts/python.exe demo_consolidado.py --experimento E3
./.venv/Scripts/python.exe demo_consolidado.py --experimento E5 --plan
```

Ejecuta las variantes del caso elegido, muestra SQL, filas y equivalencia. --plan añade EXPLAIN ANALYZE de esa ejecución. La demo revisa hashes del snapshot y del layout, y no publica una nueva corrida ni reemplaza la tabla histórica de tiempos.

```
./.venv/Scripts/python.exe main_consolidado.py
./.venv/Scripts/python.exe main_consolidado.py --experimento E5
./.venv/Scripts/python.exe main_consolidado.py --repeats 5 --warmups 2
```

El primer comando reproduce los doce casos con 25 parejas y tres calentamientos. El segundo solo E5. El tercero cumple el mínimo de muestras, pero tiene menor capacidad de análisis y debe quedar identificado como ensayo breve. Cada ejecución crea una carpeta nueva con fecha y sufijo. latest_full.json cambia solo tras una corrida completa PASS; una demo parcial no sustituye la referencia del informe.

## Una ejecución interrumpida

El lock impide dos escritores de benchmarks. Una excepción deja failure.json y conserva la evidencia anterior. Si se cierra el proceso a la fuerza puede quedar .lock: confirme que ya no hay otro benchmark activo antes de retirar únicamente ese archivo. No borre Gold, current.json o una carpeta de evidencia para resolver un error.

# 2. Archivos y responsabilidades

| Archivo o carpeta | Función y qué revisar |
|---|---|
| main_consolidado.py | Entrada del Taller 4 consolidado. Llama al runner. |
| consolidado/queries.py y sql/ | Catálogo C0/E1–E7/A1–A2/C1–C2 y SQL nuevos. Baselines provienen de queries/. |
| consolidado/runner.py | Verifica snapshot, abre DuckDB, prepara layouts, captura planes, mide y publica evidencia. |
| consolidado/stats.py | Mediana, MAD, IQR y remuestreo por bloques de parejas. |
| consolidado/reporting.py | Genera benchmark CSV/MD, diagnóstico, explicaciones y HTML. |
| demo_consolidado.py | Menú de SQL real y comparador antes/después; usa la última corrida completa. |
| consolidado/selftest.py; tests/ | Ejecución y pruebas de semántica, fallos, SCD y metodología. |
| scripts/common.py | Conexiones con un hilo, UTC, hashes y vistas sobre snapshot. |
| queries/ | Ocho consultas canónicas del Taller 3, sin renumerar. |
| lakehouse/current.json; silver/; gold/ | Referencia y archivos del snapshot de rendimiento. |
| evidencia_consolidada/ | Corridas y variantes. latest_full.json selecciona la referencia completa. |
| docs/; continuidad_v3/ | Procedencia, comparación, rúbrica, pruebas y captura histórica MongoDB. |

## Código heredado que se conserva

main.py y scripts/ mantienen el pipeline M3 y su importación V3. main_taller4.py y taller4/ conservan la solución inicial y sus funciones de integridad, perfiles y precondiciones, reutilizadas por la consolidación. Para este taller use main_consolidado.py. Los antecedentes no se mezclan con la corrida nueva.

El snapshot distribuido prioriza Silver/Gold. La fuente SQLite grande y el Bronze completo se pueden regenerar con main.py en otra raíz; no son necesarios para ejecutar las consultas del M4. El manifest conserva su procedencia y sus rutas originales.

# 3. Experimentos y recorrido del reporte

| Caso | Pregunta y comparación |
|---|---|
| C0 / Q5 | ¿ANALYZE altera estadísticas útiles de estas vistas externas? Mismo SQL/layout. |
| E1 / Q1 | ¿Resumir por fecha/río reduce las filas de entrada a JOIN? Base contra agregación previa. |
| E2 / Q1 | ¿Puede eliminarse solo la dimensión temporal? Exige comprobar Hive contra DIM_TIEMPO. |
| E3 / Q5 | ¿Mejora ordenar los hechos por barco? Base contra S64, mismo SQL y tamaño objetivo. |
| E4 / Q5 | ¿Aporta reducir el grupo? S64 contra S16, ambos ya ordenados. |
| E5 / Q8 | ¿Una lista de cuantiles reduce trabajo del agregado? Mismos JOIN y grupos. |
| E6 / Q8 | ¿Agregar antes de unir mejora la ruta? Mantiene tres cuantiles. |
| E7 / Q1 | ¿Conviene un mart mensual ya preparado? Incluye una advertencia sobre el costo previo. |
| A1 / A2 | ¿Qué pasa al acumular cambios? Q5 base contra S16; Q8 previo más lista. |
| C1 / C2 | ¿La especialización perjudica las consultas globales originales? Base contra S16. |

En el HTML, empiece por Resumen. Seleccione E1, E3 y E5. Abra la explicación y compare los planes. El enlace samples.csv conserva cada medición y su orden. result.csv contiene el resultado esperado. Los planes y perfiles son completos, de modo que el informe puede usar extractos sin perder la evidencia original.

## Regla de lectura

Compare siempre dentro de un caso. E4 no usa la base general como antes. A1 y A2 no aíslan una sola modificación. E7 depende de AGG_RIO_MES, que ya estaba creado. C2 mide la Q8 original, no la Q8 optimizada. Estas distinciones evitan explicar una mejora con la causa equivocada.

# 4. Lectura de Q1, Q5 y Q8

## Q1: nueve grupos finales

Muestre que READ_PARQUET sigue entregando 496.989 hechos. En el antes, los JOIN procesan esas filas; en E1, el agrupamiento por fecha/río entrega 15 filas antes de unir. El resultado continúa en nueve. Explique que SUM(speed_kmh)/COUNT(speed_kmh) preserva la media con NULL y que COUNT(*) es el denominador de tasas sobre todos los eventos.

## Q5: dos versiones históricas

La consulta conserva el LEFT JOIN y devuelve TA-001 con dos operadores, 373 y 248 muestras. S64 y S16 no modifican vessel_sk ni las vigencias. Sus grupos candidatos son 6/10 y 6/33; seis grupos más pequeños contienen menos filas candidatas. El total de archivos leídos permanece en tres: eso no contradice una posible poda dentro de los archivos.

Aclare que los min/max solo muestran grupos posibles. La consola ejecuta el SQL real y la tabla de metadatos describe el layout. Evite afirmar que el sistema midió exactamente seis grupos leídos desde disco. Los bytes físicos incluyen metadatos y difieren de la suma de tamaños comprimidos de los chunks de columnas.

## Q8: demora de llegada y percentiles

ingestion_delay_s expresa la demora de llegada del evento; p95 es el valor bajo el cual queda el 95 % de las observaciones del grupo. Un p95 de demora GPS no es la latencia p95 de una consulta DuckDB. E5 conserva la definición y calcula tres fracciones mediante una lista. El perfil cambia de tres agregados a uno; no cambia las tres filas finales.

## Estimado frente a real

EXPLAIN muestra decisiones y cardinalidad estimada sin medir la consulta. EXPLAIN ANALYZE la ejecuta y añade métricas. El tiempo de un operador pertenece a ese perfil, no a las 25 parejas. No sume tiempos y porcentajes de perfiles distintos para justificar el factor de benchmark.

# 5. Orden de demo de cinco minutos

| Tiempo | Acción y evidencia |
|---|---|
| 0:00–0:35 | Abrir HTML y señalar corrida, batch y tamaño. Mostrar que es evidencia guardada. |
| 0:35–1:25 | Ejecutar E1 en consola; volver al plan HTML y señalar 496.989 frente a 15 filas en JOIN. |
| 1:25–2:20 | Ejecutar E3; mostrar historia SCD de dos filas y tabla de grupos/bytes. |
| 2:20–3:15 | Ejecutar E5 --plan; señalar tres expresiones de cuantiles frente a una lista. |
| 3:15–4:05 | Mostrar C0 y C2 en HTML. Explicar ANALYZE sin cambio y costo del layout selectivo. |
| 4:05–5:00 | Mostrar pruebas aprobadas y evidencia V3 fechada; cerrar con la decisión de arquitectura. |

## Preparación previa

Instale dependencias, compruebe los comandos y abra los archivos antes de clase. No reconstruya los doce benchmarks durante los cinco minutos: su duración depende del equipo. En vivo se ejecutan las consultas y se explica la corrida completa ya disponible. Si se solicita recalcular tiempos, lance un caso identificado y espere su resultado sin atribuirle la tabla histórica.

## Texto de apertura y transiciones

“Esta pantalla muestra la corrida de referencia. Ahora voy a ejecutar consultas reales sobre el mismo snapshot para comprobar que la optimización conserva el resultado. Empezamos con Q1: el plan lee el detalle, pero ahora resume antes de unir las dimensiones. Por eso los JOIN reciben quince filas. En Q5 conservamos las dos versiones del operador y cambiamos la organización física de los archivos. En Q8 mantenemos percentiles exactos y pedimos sus tres fracciones en una lista.”

“El control negativo completa la decisión. ANALYZE no cambia el plan de estas vistas externas, y usar el layout selectivo para Q8 empeora su tiempo. Conservamos Gold y reservamos la variante por embarcación. Las pruebas verifican equivalencia, vigencias e integridad. La captura MongoDB acredita la continuidad V3 y tiene fecha propia. Así distinguimos una consulta más rápida de una solución correcta y mantenible.”

# 6. Defensa: decisiones y planes

## ¿Qué problema resolvió cada intervención principal?

E1 reduce las filas que los JOIN procesan en Q1. E3 organiza Parquet para el filtro selectivo de Q5. E5 reduce expresiones repetidas del agregado exacto de Q8. Cada caso conserva su baseline y cambia un aspecto definido.

## ¿Por qué no usaron un índice ART?

La tabla de hechos se consulta como una vista de archivos Parquet externos. Las opciones de acceso aplicables son proyección, filtros, particiones y rangos min/max. Un índice de una tabla nativa de DuckDB exigiría otro diseño y otro costo de materialización.

## ¿Dónde se ve la mejora de Q5 si el plan mantiene HASH_JOIN?

El algoritmo de combinación se mantiene. El cambio es físico: el orden reduce el solapamiento de rangos. La medición mejora y los metadatos reducen candidatos. No se interpreta un mismo nombre de operador como prueba de que no cambió el acceso.

## ¿ANALYZE debería corregir la cardinalidad?

El control de estas vistas externas no lo demostró. El plan estimado quedó igual y el intervalo incluye 1. La sobreestimación de grupos existe, pero no justifica inventar un cambio de algoritmo o estadísticas que el motor no mostró.

## ¿Por qué no ordenar siempre por barco y usar grupos menores?

La lectura selectiva se beneficia, pero C2 detecta regresión para Q8. S16 ocupa más bytes y tiene más grupos. La recomendación mantiene un Gold general y una variante selectiva condicionada a su carga real.

## ¿Por qué conservar claves hash grandes?

Son claves estables para identificar versiones históricas. Ordenarlas sigue agrupando cada valor aunque su número no sea secuencial. Cambiar solo el hecho rompería las FK; una migración completa requeriría remapear dimensiones y comprobar SCD y todo el historial.

# 7. Defensa: corrección y estadística

## ¿Cómo comprueban que ordenar no perdió información?

EXCEPT ALL en ambas direcciones compara todas las columnas y multiplicidades. Además, hashes preservan el snapshot publicado y las ocho queries originales conservan sus resultados en S16. COUNT y SUM por sí solos no bastan.

## ¿Por qué la media conserva dos conteos distintos?

COUNT(*) cuenta todas las muestras. COUNT(speed_kmh) cuenta solo velocidades presentes. La media global se reconstruye con suma de velocidades y su conteo válido; una media de medias daría el mismo peso a grupos de tamaños distintos.

## ¿Es válido combinar p95 por mes para obtener p95 global?

No. El percentil no es aditivo. E5 mantiene el detalle; E6/A2 solo mueven el agregado si cada grupo de claves tiene un único grupo final. Si las etiquetas fusionan grupos, el programa rechaza esa reescritura.

## ¿Qué significa un factor menor que uno?

Se divide la mediana antes entre la después. Mayor que 1 indica una mediana posterior menor; menor que 1 indica empeoramiento puntual. Si el intervalo exploratorio incluye 1, no hay diferencia concluyente en esa sesión. C2 queda por debajo de 1 con regresión observada.

## ¿Por qué no comparar E5 con A2 usando sus milisegundos?

Sus baselines se midieron en momentos distintos y variaron. Cada factor se interpreta dentro de su caso. Para escoger un ganador entre alternativas se necesitaría un ensayo directo y equilibrado entre ellas. Tampoco se multiplican factores para prometer una aceleración acumulada.

## ¿El intervalo prueba un resultado productivo?

No. El remuestreo por bloques conserva parejas y dependencia corta, pero la deriva del equipo y las comparaciones múltiples limitan la inferencia. Deben repetirse sesiones independientes y medir carga concurrente y lectura en frío.

# 8. Defensa: continuidad y entrega

## ¿Se corrigió la desconexión con los módulos anteriores?

La arquitectura final mantiene MongoDB V3, Python y Parquet/DuckDB. Se incluye la captura MongoDB de 2.440 eventos del 27 de octubre, su validación por contenido y su importación analítica. El fixture de rendimiento usa la misma capa analítica con mayor escala y cambios SCD controlados. Los dos perfiles se identifican explícitamente.

## ¿Qué representa NO_DOCUMENTADO?

La fuente V3 no ofrece catálogo histórico de operadores. Ese valor conserva la ausencia de información en lugar de inventar una historia. Las 880 versiones pertenecen al fixture académico, que sí incorpora cambios de atributos.

## ¿Por qué aparecen un FAIL histórico y un PASS posterior?

La validación inicial interpretó una fecha BSON sin zona como local. Se corrigió a UTC y se cotejó la captura ya exportada. Se preservan ambos registros para que la revisión sea trazable. El PASS corregido no se presenta como una nueva lectura Docker de noviembre.

## ¿Qué falta antes de llevarlo a producción?

Medir concurrencia, costo del refresco, memoria e I/O; ajustar tamaños con datos reales; controlar acceso a snapshots y telemetría; gestionar catálogo e incrementalidad. El laboratorio demuestra contratos y alternativas de acceso, sin prometer rendimiento a otra escala.

## Lista de cierre

El repositorio debe incluir código, requirements, queries y docs. La evidencia debe conservar los planes completos, muestras, resultados y manifest. Comprueben que latest_full apunta a la corrida del informe. Suban los documentos de entrega o sus enlaces según la plataforma. No se ha publicado ningún cambio en GitHub desde esta sesión.

## Preparación de todos los integrantes

Cada integrante debe poder explicar el grano, un operador, una precondición, un resultado negativo y la continuidad V3. Hagan una ronda: alguien elige al azar una pregunta de estas tres páginas y otra persona responde en 30–45 segundos, mostrando el archivo que respalda la respuesta.
