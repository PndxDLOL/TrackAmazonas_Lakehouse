# TrackAmazonas - Taller 4 - Equipo 4

Laboratorio de optimización sobre el lakehouse del Taller 3. La solución conserva su modelo estrella, las zonas, los controles de calidad y las ocho consultas. No sustituye el proyecto por otra base de datos.

## Qué se entrega

- Informe técnico institucional en PDF, de 9 páginas: diagnóstico, intervenciones, resultados y reflexión.
- Guía de laboratorio y defensa en PDF: ejecución, archivos, interpretación de planes, recorrido de demo y preguntas.
- Código M3 conservado, extensión `taller4/`, SQL antes/después, pruebas y snapshot Silver/Gold de 496.989 hechos.
- Planes completos `EXPLAIN` y `EXPLAIN ANALYZE`, perfiles JSON, resultados CSV y todas las muestras de tiempo por experimento.
- `diagnostico_baseline.md`, tabla de benchmarks y reporte HTML estático generado por cada corrida.
- Validador de continuidad V3 real, separado del benchmark sintético. Su resultado no se confunde con un test local.

No se adjuntan entornos virtuales, credenciales ni volúmenes Docker. Bronze y la fuente académica se regeneran con el código M3; el snapshot Silver/Gold incluido permite ejecutar M4 directamente. El informe usa una corrida identificada, no cifras de ejemplo de la guía.

## Arquitectura final y recomendación del docente

La fuente operacional final sigue siendo MongoDB V3. La analítica se ejecuta sobre un snapshot exportado y conservado en Bronze; Silver valida y deduplica; Gold contiene hechos/dimensiones y DuckDB ejecuta las consultas. SQLite se mantiene como materialización intermedia del importador M3, no como sustituto de MongoDB ni como motor usado para acreditar tiempos de Mongo.

![Arquitectura final M4 y continuidad entre módulos](docs/arquitectura_final_m4.svg)

Los PNG heredados corresponden al diseño M3 y se conservan como referencia histórica. El SVG anterior explicita la arquitectura final defendida y el propósito separado del fixture.

Hay dos conjuntos, con propósitos distintos:

| Conjunto | Finalidad | No acredita |
|---|---|---|
| Fixture académico M3, 500.000 originales y 496.989 hechos | Volumen, SCD2 con cambios conocidos y benchmark de tres consultas reales M3 | Datos de una flota productiva o rendimiento Mongo |
| Snapshot de una corrida cerrada V3 leída del replica set | Continuidad Mongo -> Bronze -> Silver -> Gold, identidad y contenido | Historia de operador que V3 no contiene ni un benchmark de escala igual al fixture |

`taller4.continuidad` consulta la corrida del Edge con SQLite en modo lectura, obtiene PASS del verificador V3, lee Mongo con sesión snapshot y compara todos los documentos de Bronze y los campos de negocio de todos los hechos. No crea escenarios ni modifica Mongo. Solo `continuidad_v3.json` con `status=PASS` acredita esa integración. Si no existe, está pendiente. La evidencia histórica de Taller 2 no reemplaza este cotejo.

Validación del 27 de octubre de 2026: corrida guiada V3 `dd65debf86d3`, MongoDB 8.0.32, 2.440 documentos y 2.440 hechos. Se completó la lectura real desde la PowerShell del usuario y se revalidó localmente su captura guardada después de corregir la interpretación UTC del validador. El pipeline no tenía un desfase: el decodificador BSON entregaba fechas naive UTC que el primer cotejo interpretaba como hora local. La evidencia PASS, la exportación original, el primer fallo y su revisión se conservan en `continuidad_v3/27fbfd57c2/`. No se afirma una segunda lectura del motor durante la revisión local.

## Instalación y ejecución (PowerShell)

Extraer la carpeta en una ruta propia, preferiblemente corta, y abrir PowerShell **dentro** de ella. No abrir los archivos `.py` con doble clic.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main_taller4.py
```

Probado localmente con Python 3.12.14 y DuckDB 1.5.6. El entorno M3 del equipo usa Python 3.13.14; el validador real conserva su propia evidencia. Se recomiendan 1 GB de espacio libre y 4 GB de RAM para el ensayo de 500k. No hay servicios nuevos para M4 ni descargas durante el benchmark. En Linux/macOS usar `.venv/bin/python`.

Cada corrida escribe una carpeta nueva en `evidence_m4/`. No sobrescribe Gold ni `lakehouse/current.json`. El puntero `evidence_m4/latest.json` se actualiza solo tras PASS. No medir mientras se ejecutan tests, ETL u otras cargas pesadas.

```powershell
.\.venv\Scripts\python.exe main_taller4.py --query Q5
.\.venv\Scripts\python.exe main_taller4.py --repeats 9 --warmups 3
.\.venv\Scripts\python.exe -m taller4.selftest
```

El laboratorio rechaza menos de cinco muestras o menos de dos calentamientos por variante. Las variantes son independientes: Q1 y Q8 nunca usan el archivo reordenado de Q5.

## Abrir y entender los resultados

```powershell
$corridaM4 = Get-Content evidence_m4\latest.json -Raw | ConvertFrom-Json
$carpetaM4 = Join-Path (Get-Location) $corridaM4.path
Start-Process (Join-Path $carpetaM4 'reporte_m4.html')
Get-Content (Join-Path $carpetaM4 'diagnostico_baseline.md')
Import-Csv (Join-Path $carpetaM4 'benchmark.csv') | Format-Table
```

El HTML tiene un resumen y secciones Q1/Q5/Q8 con planes comparables y enlaces a SQL, resultados y muestras. No refresca, no mide en segundo plano y no requiere Streamlit. Un enlace CSV puede abrirse o descargarse según el navegador; también se encuentra en la carpeta de la consulta. `before_analyze.txt` y `after_analyze.txt` son los planes íntegros; `explicacion_plan.md` los interpreta. Los perfiles pueden usar `READ_PARQUET` donde la guía muestra `TABLE_SCAN/PARQUET_SCAN`: es el scan externo real de esta versión.

## Experimentos sin cambiar la pregunta

| SQL M3 | Oportunidad | Única intervención | Control |
|---|---|---|---|
| Q1 muestras/anomalías/velocidad por río/mes | Unir cada evento a dimensiones antes de resumir | I-5 adaptada: agregar por fecha/río antes de los equi-JOIN | `sum(speed)/count(speed)`, excluyendo NULL; mismo Gold |
| Q5 historia SCD2 de TA-001 | Filtro muy selectivo con claves dispersas por orden temporal | I-3: ordenar una copia por vessel_sk; mismos año/mes, ZSTD y row groups de 65.536 | SQL idéntico; multiconjunto completo idéntico con EXCEPT ALL |
| Q8 retrasos por ruta | Dimensiones reciben todos los eventos antes de la agregación | I-5 adaptada: agrupar por claves de ruta/río antes de los equi-JOIN | Mismos tres quantile_cont exactos; no promediar percentiles |

I-5 se adapta para reducir trabajo de JOIN, no porque el plan haya elegido un Nested Loop incorrecto. Los HASH_JOIN ya eran razonables. Esta ampliación está explícita; no se inventa un problema para encajar literalmente los ejemplos. El scan global en Q1 y Q8 sigue siendo necesario.

La reescritura Q8 comprueba previamente que los nombres no fusionen varios grupos de claves: de ocurrir, se rechaza el ensayo, porque los percentiles no se pueden sumar. El modelo estrella original se conserva.

## Método y límites

Tres calentamientos por variante y nueve muestras por defecto, orden AB/BA alternado, un hilo, UTC, `perf_counter` y `fetchall`. La igualdad se valida antes y durante la medición. El cronómetro no incluye preparación, EXPLAIN ni perfil JSON. La tabla publica mediana, mínimos, máximos, MAD, muestras y factor antes/después. El factor menor que uno es regresión, no se descarta.

Los planes instrumentados sirven para explicar operadores; sus tiempos no son la mediana. Las filas producidas no son bytes físicos leídos. Los min/max de Parquet indican candidatos a data skipping, no certifican cuántos grupos leyó físicamente el motor. No vaciamos caché del sistema: es un ensayo de caché caliente, sin concurrencia controlada ni intervalo de confianza. No se atribuye toda la mejora de Q5 exclusivamente a skipping: el orden también cambia la compresión.

No crear un ART sobre una vista Parquet ni asumir que `ANALYZE` reescribe sus estadísticas. Una conversión de literal puede resolverse una vez; no demuestra por sí sola una conversión por fila. Un scan completo con agregación global tampoco implica que falte un índice.

## Continuidad con V3 (Docker ya activo)

Completar en V3 el escenario guiado y verificar PASS, cierre y pendientes cero. Después:

```powershell
.\.venv\Scripts\python.exe -m taller4.continuidad --compose-dir 'D:\ITM\20262\TAeBD\Taller 2\TrackAmazonas_Demo_V3'
```

Alternativamente, `Validar_Continuidad_V3.ps1` permite indicar `-PythonExe` y `-ComposeDir`. No es necesario cambiar la política de ejecución: se puede ejecutar el módulo Python directamente como arriba.

El resultado se guarda en `continuidad_v3/<id>/continuidad_v3.json`, y el pipeline importado, en su subcarpeta `lake/`. Es un root separado: nunca mueve el snapshot usado por el benchmark. `FAIL: No existe corrida V3` significa servicios activos sin escenario; `corrida debe estar cerrada` pide finalizar la demo; un permiso de Docker exige ejecutar desde la PowerShell del usuario con acceso a Docker. No eliminar volúmenes para solucionar estos estados.

## Regenerar el caso M3 y repetir M4

```powershell
.\.venv\Scripts\python.exe main.py --rows 500000 --repeats 5
.\.venv\Scripts\python.exe main_taller4.py
```

`main.py` sin argumentos crea el perfil de 50k: no usarlo si se quiere replicar la población del informe. El batch y los conteos aparecen en cada evidencia. El README anterior se conserva como `README_TALLER3_ORIGINAL.md`; sus cifras históricas no son las del M4.

## Entregables y rúbrica

Ver `docs/MATRIZ_RUBRICA_M4.md`. La guía exige PDF de 6-10 páginas y planes explicados. El repositorio se prepara con los archivos de esta carpeta; no se hizo commit, push ni publicación remota. No subir `.venv`, ubicaciones sensibles ni exports productivos. Los archivos grandes pueden regenerarse con los comandos anteriores.

## Medición de cierre conservada

Corrida `20261027T221222Z_440860`, batch `94be1ccb39cef7900103`, 496.989 hechos. Tres warmups y nueve muestras por variante, un hilo, caché caliente y orden alternado. Igualdad y conservación PASS en los tres casos; PASS no significa que mejoró el tiempo.

| SQL M3 | Antes ms | Después ms | Factor antes/después | Interpretación |
|---|---:|---:|---:|---|
| Q1 | 386.249 | 234.650 | 1.646x | Mejora observada de mediana |
| Q5 | 205.440 | 106.187 | 1.935x | Mejora observada; preparación 8.535 s y copia 14.90 MB |
| Q8 | 286.239 | 290.173 | 0.986x | Sin mejora de mediana; alta dispersión |

Q8 redujo los JOIN a tres filas, pero no obtuvo ganancia temporal en el cierre. La diferencia de 3.934 ms es pequeña frente a MAD de 78.312 y 118.729 ms, por lo que no se afirma una regresión estable ni significancia estadística. El equipo no aisló la carga del escritorio. La evidencia anterior también se conserva: no se seleccionó el mejor ratio para el informe.

Los planes y muestras pequeños se duplican en `docs/evidencia_referencia_m4/` para que puedan versionarse sin depender de carpetas ignoradas de datos. La tabla detallada está en `docs/BENCHMARK_REFERENCIA_M4.md`. El paquete excluye las copias físicas Q5 de corridas previas para no multiplicar el tamaño; incluye la variante de cierre y permite regenerar las demás.

## Equipo y fuentes

Cristian Valdes Díaz, Miguel Rendón Barrios, Johan Galeano Pulgarín, Fabian Diaz Hurtado y Juan Rodríguez Leguizamón. Institución Universitaria ITM, Tópicos Avanzados en Bases de Datos, 2026-2S.

- Guía del Taller 4, 11 páginas: diagnóstico pp. 3-5, intervenciones pp. 6-9, informe pp. 9-10 y rúbrica p. 11.
- Retroalimentación del docente sobre el Taller 3, imagen aportada por el equipo.
- [EXPLAIN ANALYZE, DuckDB 1.5](https://duckdb.org/docs/1.5/guides/meta/explain_analyze)
- [Índices y zonemaps](https://duckdb.org/docs/1.5/guides/performance/indexing)
- [Metadatos Parquet](https://duckdb.org/docs/1.5/data/parquet/metadata)
- [Particiones Hive](https://duckdb.org/docs/1.5/data/partitioning/hive_partitioning)
- [Agregados exactos](https://duckdb.org/docs/1.5/sql/functions/aggregates)
- [Optimizador de DuckDB](https://duckdb.org/2024/11/14/optimizers)
