# TrackAmazonas · Taller 4 consolidado · Equipo 4

Solución consolidada del 10 de noviembre de 2026. Mantiene MongoDB V3 como fuente operacional y Python + Bronze/Silver/Gold Parquet + DuckDB como arquitectura analítica. El fixture académico de rendimiento y la captura operacional real se identifican por separado.

## Inicio rápido en Windows / PowerShell

Desde esta carpeta Proyecto:

```powershell
py -3 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe demo_consolidado.py
```

Requiere Python 3.12 o posterior compatible con las versiones fijadas. Validado en 3.12.14. Alternativa: abra `Preparar_Entorno.cmd`, luego `Iniciar_Demo.cmd`. `Ver_Evidencia.cmd` abre el reporte HTML de la última corrida completa. La instalación requiere conexión. No se distribuye un entorno virtual.

## Demo y comprobaciones

```powershell
./.venv/Scripts/python.exe demo_consolidado.py --experimento E1
./.venv/Scripts/python.exe demo_consolidado.py --experimento E3
./.venv/Scripts/python.exe demo_consolidado.py --experimento E5 --plan
./.venv/Scripts/python.exe -m consolidado.selftest
```

La consola vuelve a consultar los Parquet, muestra el SQL, compara respuestas y opcionalmente perfila. El HTML muestra evidencia histórica y no se refresca automáticamente. Las pruebas del código entregado: **22 aprobadas y 1 Delta opcional omitida**, de 23 descubiertas. El PASS no exige acelerar cada caso.

## Reproducir el experimento

```powershell
./.venv/Scripts/python.exe main_consolidado.py
./.venv/Scripts/python.exe main_consolidado.py --experimento E5
```

El comando completo crea una nueva carpeta con 12 casos, 25 parejas AB/BA y 3 calentamientos por variante. Puede tardar varios minutos. No lo lance durante otras tareas intensivas. El mínimo de ensayo es `--repeats 5 --warmups 2`; ese ensayo breve no sustituye una evidencia más estable. `latest_full.json` cambia solo si la ejecución completa termina PASS; `latest.json` también puede apuntar a una ejecución parcial.

## Resultado y decisión

- E1 / Q1: 121,636 a 76,522 ms; 1,59x. Agregación antes de JOIN.
- E3 / Q5: 77,218 a 46,473 ms; 1,66x. Orden por barco, grupos objetivo constantes.
- E5 / Q8: 364,467 a 325,667 ms; 1,12x. Una lista de cuantiles exactos.
- C0 / Q5: 68,942 a 69,904 ms; 0,99x. Sin diferencia concluyente por ANALYZE.
- C2 / Q8: 242,017 a 275,889 ms; 0,88x. Regresión al usar S16 para la consulta global original.

Se conserva Gold general. Se recomienda E1 para Q1 y E5 para Q8 sobre ese Gold. S16 se entrega como variante selectiva experimental; sustituir globalmente Gold con ella perjudicó Q8. E7 aprovecha un mart M3 ya preparado y excluye su costo histórico de construcción. A1/A2 acumulan cambios; no se atribuyen a uno solo. La carga productiva y su mantenimiento decidirán qué variante conservar.

Corrida de referencia `20261110T180854_e05e4e`, batch `94be1ccb39cef7900103`, **496.989 hechos**. Planes, muestras y resultados: `evidencia_consolidada/20261110T180854_e05e4e`. El informe y las diapositivas usan exclusivamente esta corrida completa. El ensayo corto de E5 se conserva como antecedente y no se usa para seleccionar números más favorables.

## Evidencia entregada

Cada caso contiene before/after.sql, EXPLAIN estimado, EXPLAIN ANALYZE, perfil JSON completo, explicación, muestras CSV y resultado esperado. run.json conserva ambiente, hashes, precondiciones, preparación e intervalos. El reporte HTML enlaza estos archivos. La copia de layouts está junto a esa corrida, y la demo verifica sus hashes antes de consultar.

Los metadatos min/max expresan candidatos, **no** un contador de row groups físicamente leídos. Los bytes físicos de archivo se separan de los chunks comprimidos. Los tiempos del perfil son ejecuciones instrumentadas diferentes del benchmark. Los baselines variaron entre casos; solo se comparan las dos variantes de cada caso. Los intervalos por bloques son exploratorios, sin garantía causal ni SLA.

## Continuidad de la V3 y del M3

`docs/continuidad_v3_validada.json` y `continuidad_v3/` conservan una captura MongoDB 8.0.32 real del **27 de octubre de 2026**: 2.440 documentos, 2.440 hechos y contenido/identidad reconciliados. Se preservan la validación inicial y la corrección de fechas BSON UTC. No se volvió a consultar Docker en noviembre. El operador histórico no documentado en V3 se representa como NO_DOCUMENTADO. Las 880 versiones SCD2 del fixture no se atribuyen a esa captura.

`lakehouse/current.json` referencia Silver/Gold del fixture del M3 y sus 16 hashes. La fuente SQLite grande y el Bronze completo no son necesarios para medir Gold. Para regenerar el M3 sin tocar este snapshot:

```powershell
./.venv/Scripts/python.exe main.py --root ensayo_m3 --rows 500000 --seed 42 --repeats 7
```

Para importar otra captura exportada de V3, use `main.py --root ensayo_v3 --input-v3 ruta/events.jsonl`. Este comando no conecta directamente con MongoDB. Las instrucciones de extracción real dependen del entorno V3. Un nuevo perfil tiene otra identidad; no cambie current.json para hacer pasar como idéntica una captura diferente. Los planes guardados pueden contener las rutas absolutas del momento de medición; la demo resuelve rutas relativas para funcionar al trasladar el proyecto.

## Mapa de archivos

| Elemento | Responsabilidad |
|---|---|
| main_consolidado.py | Entrada de esta entrega M4 |
| consolidado/runner.py | Experimentos, planes, validación, preparación y medición |
| consolidado/queries.py y sql/ | Catálogo de casos y variantes SQL |
| consolidado/stats.py | Mediana, dispersión e intervalo por bloques de parejas |
| consolidado/reporting.py | CSV/MD/HTML sin refresco |
| consolidado/selftest.py, tests/ | Pruebas M3, M4 inicial y consolidado |
| demo_consolidado.py | Menú de consultas reales |
| scripts/ | Pipeline M3, acceso DuckDB y utilidades reutilizadas |
| queries/ | Ocho SQL canónicos M3 |
| main.py | Pipeline M3, usar otra raíz para nuevos perfiles |
| main_taller4.py y taller4/ | Solución inicial y funciones reutilizadas |
| lakehouse/ | Snapshot de referencia incluido |
| evidencia_consolidada/ | Corridas, punteros, planes y layouts |
| docs/ | Fuentes, matriz de rúbrica, pruebas e informe editable en Markdown |
| continuidad_v3/ | Captura histórica real y revisión de fidelidad |

## Revisión de los aportes

Ver `docs/ANALISIS_APORTES.md` y `docs/procedencia_aportes.json`. Se aceptaron hipótesis y se midieron de nuevo. No se ejecutaron los ZIP externos sin revisión, no se copió su .venv y no se adoptó la migración incompleta de claves. Se mantiene la numeración Q1/Q5/Q8 original. Los antecedentes y la Q8 inicial de 0,986x permanecen disponibles.

## Rúbrica y límites

La guía exige diagnóstico, intervenciones justificadas y reflexión, con pesos 7+8+5. `docs/MATRIZ_RUBRICA.md` enlaza cada evidencia. El informe institucional tiene 10 páginas. El pitch está preparado para cinco integrantes y hasta 10 minutos; la guía incluye una demo de 5 minutos y preguntas de defensa.

Este proyecto local no acredita concurrencia productiva, lecturas en frío o transacciones de formato lakehouse. No prueba la extensión opcional Delta. Los datos del benchmark son sintéticos. Antes de producción se deben repetir sesiones independientes y evaluar costos, memoria, almacenamiento y carga real.

## Tabla completa de mediciones

# Tabla consolidada de benchmarks

Corrida `20261110T180854_e05e4e`, batch `94be1ccb39cef7900103`. 496989 hechos. DuckDB 1.5.6.

| Caso | SQL M3 | Tipo | Antes ms | Después ms | Factor | IC95 exploratorio | Lectura |
|---|---|---|---|---|---|---|---|
| C0 | Q5 | control | 68.942 | 69.904 | 0.986 | [0.864, 1.117] | sin diferencia concluyente |
| E1 | Q1 | aislado | 121.636 | 76.522 | 1.590 | [1.239, 1.727] | mejora observada |
| E2 | Q1 | aislado | 108.658 | 88.055 | 1.234 | [1.074, 1.432] | mejora observada |
| E3 | Q5 | aislado | 77.218 | 46.473 | 1.662 | [1.539, 1.858] | mejora observada |
| E4 | Q5 | aislado escalonado | 54.149 | 39.988 | 1.354 | [1.276, 1.564] | mejora observada |
| E5 | Q8 | aislado | 364.467 | 325.667 | 1.119 | [1.030, 1.368] | mejora observada |
| E6 | Q8 | aislado | 493.010 | 320.010 | 1.541 | [1.406, 1.836] | mejora observada |
| E7 | Q1 | serving preparado | 377.983 | 29.641 | 12.752 | [10.788, 14.354] | mejora observada |
| A1 | Q5 | acumulado | 157.675 | 54.121 | 2.913 | [2.384, 3.079] | mejora observada |
| A2 | Q8 | acumulado | 184.777 | 108.082 | 1.710 | [1.610, 1.792] | mejora observada |
| C1 | Q1 | control colateral | 101.171 | 109.276 | 0.926 | [0.787, 1.021] | sin diferencia concluyente |
| C2 | Q8 | control colateral | 242.017 | 275.889 | 0.877 | [0.678, 0.922] | regresión observada |

Conexiones abiertas, caché caliente, AB/BA alternado, perf_counter y fetchall. Sin EXPLAIN ni validación en el tiempo. Igualdad en cada muestra. Sin descartar valores extremos.

3 warmups por variante y 25 parejas por caso. El intervalo usa bloques circulares de parejas, no dos remuestreos independientes.
El intervalo es exploratorio: no certifica una mejora causal o un SLA. No compara tiempos absolutos de los aportes ni multiplica factores de casos diferentes.
El PASS acredita igualdad y conservación, no que el tiempo disminuya. A1/A2 son acumulados; E4 compara dos layouts ya ordenados y cambia solamente el tamaño de grupo.
E7 usa el agregado M3 ya preparado: su formación y mantenimiento previos quedan fuera del cronómetro y no se presentan como costo cero.
