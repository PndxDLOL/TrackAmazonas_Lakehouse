# Pitch de exposición: cinco integrantes

TrackAmazonas. Taller 4, Equipo 4. Guion para las quince diapositivas. Duración objetivo: 9 minutos 30 segundos, con margen hasta diez minutos. La demo de cinco minutos se prepara en la guía de laboratorio y se realiza por separado.

| Integrante | Diapositivas | Ventana sugerida |
|---|---|---|
| Integrante 1 | 1–3. Contexto y continuidad | 0:00–1:50 |
| Integrante 2 | 4–6. Aportes, método y diagnóstico | 1:50–3:45 |
| Integrante 3 | 7–9. Q1 y acceso Q5 | 3:45–5:40 |
| Integrante 4 | 10–12. Q8 y resultados | 5:40–7:35 |
| Integrante 5 | 13–15. Demo, pruebas y decisión | 7:35–9:30 |

## Uso del guion

Ensayen los cambios de voz y usen la gráfica como apoyo. Los textos siguientes son lo que se puede decir; no hace falta leer todos los números de las tablas. Reserven los detalles de planes e intervalos para preguntas. La evidencia corresponde a la corrida 20261110T180854_e05e4e.

Los tiempos son una pauta para el ensayo. Hablen a ritmo natural, con una pausa breve al cambiar de diapositiva. Si superan diez minutos, recorten ejemplos verbales antes de suprimir la explicación del resultado negativo.

# Integrante 1

Diapositivas 1 a 3. Ventana aproximada: 1 minuto 50 segundos a 1 minuto 55 segundos.

## 1. Portada

Presentamos la optimización de TrackAmazonas, el sistema de seguimiento fluvial que hemos desarrollado durante los módulos anteriores. En este taller estudiamos cómo mejorar consultas analíticas conservando su respuesta y la arquitectura del lakehouse. La exposición recorre el problema, las mediciones y las decisiones. Después mostraremos consultas reales en la demo.

## 2. Problema y contexto

TrackAmazonas trabaja con embarcaciones que pueden perder conectividad y enviar después sus eventos. Para analizar ese historial necesitamos responder preguntas diferentes. Q1 resume muestras y anomalías por río y mes. Q5 consulta la historia de una embarcación y del operador vigente. Q8 calcula la distribución de retrasos por ruta. Aunque todas usan el mismo hecho, sus patrones de acceso son distintos.

## 3. Continuidad y datos

Atendimos la recomendación del docente de mantener una ruta de arquitectura clara. La fuente operacional sigue siendo MongoDB de la V3, con una captura real de dos mil cuatrocientos cuarenta eventos validada en octubre. Python lleva esos datos a las capas Parquet y DuckDB los consulta. Para rendimiento usamos además un fixture académico de casi quinientos mil hechos válidos y ochocientas embarcaciones. Ese fixture permite probar historia SCD2 controlada. La captura real y el fixture tienen evidencia separada; no atribuimos cambios sintéticos al motor operacional.

## Punto de preparación

Diferenciar captura real V3 y fixture de rendimiento.

# Integrante 2

Diapositivas 4 a 6. Ventana aproximada: 1 minuto 50 segundos a 1 minuto 55 segundos.

## 4. Comparación de aportes

Los aportes ampliaron las hipótesis. De Cristian incorporamos la separación entre ordenar y reducir grupos, los controles sobre consultas globales y el uso del mart mensual. De Fabian incorporamos la eliminación del join temporal cuando es redundante. Ambos apoyan calcular los cuantiles en una lista. Revisamos también sus límites: conservamos las claves históricas y distinguimos candidatos de grupos realmente leídos. Las cifras que mostraremos son de una corrida nueva en este equipo.

## 5. Protocolo

En cada caso calentamos las dos variantes tres veces y medimos veinticinco parejas, alternando cuál se ejecuta primero. Usamos un hilo, caché caliente y el mismo snapshot. Verificamos que ambas respuestas coincidan después de cada muestra. Los planes y la preparación se capturan aparte del tiempo de consulta. El factor divide la mediana anterior por la posterior. Si supera uno, la mediana posterior fue menor. Los intervalos son exploratorios y no certifican un rendimiento productivo.

## 6. Diagnóstico

El plan de Q1 combina casi quinientas mil filas con dimensiones antes de producir nueve grupos. Q5 selecciona apenas seiscientos veintiún eventos, pero el orden por tiempo deja rangos de barco muy amplios. Q8 procesa todo el detalle y solicita tres cuantiles de la misma medida. El motor ya usa hash join: el problema no era un nested loop que debíamos reemplazar. Cada intervención responde a una evidencia concreta del plan.

## Punto de preparación

Explicar HASH_JOIN, cardinalidad y el factor antes/después.

# Integrante 3

Diapositivas 7 a 9. Ventana aproximada: 1 minuto 50 segundos a 1 minuto 55 segundos.

## 7. Q1

En Q1 agrupamos por fecha y río antes de unir las dimensiones. Los joins pasan de recibir casi quinientas mil filas a recibir quince. El resultado final conserva nueve filas. Para la velocidad transportamos suma y cantidad de valores válidos, evitando el promedio de promedios. En este caso la mediana pasó de 121,6 a 76,5 milisegundos, un factor de 1,59. El escaneo continúa porque la consulta pide todo el periodo.

## 8. Q5: orden

En Q5 mantenemos exactamente el mismo SQL y cambiamos el orden de Parquet dentro del año y mes. Agrupar físicamente por vessel_sk estrecha sus rangos y ayuda al filtro por embarcación. Conservamos las dos versiones históricas de TA-001, con trescientas setenta y tres y doscientas cuarenta y ocho muestras. El primer cambio, con grupos de sesenta y cinco mil filas, alcanzó 1,66 veces. Los metadatos pasan de diez grupos candidatos a seis. Ese número expresa posibilidad de poda, no un contador de lectura física.

## 9. Q5: tamaño

Después aislamos un segundo cambio: reducir a dieciséis mil filas el grupo del archivo ya ordenado. Mantiene seis grupos candidatos, pero ahora contienen menos filas. La combinación de orden y grupos pequeños alcanzó 2,91 veces dentro de su propio caso. También aumenta el tamaño físico y exige construir otra copia. Por eso no elegimos un layout basándonos únicamente en la mejora de Q5.

## Punto de preparación

Defender la media ponderada y candidatos min/max.

# Integrante 4

Diapositivas 10 a 12. Ventana aproximada: 1 minuto 50 segundos a 1 minuto 55 segundos.

## 10. Q8: cuantiles

En Q8 reemplazamos tres expresiones de quantile_cont por una lista con las fracciones cincuenta, noventa y cinco y noventa y nueve por ciento. Luego proyectamos sus tres valores con los alias originales. Mantenemos los percentiles exactos, el detalle y las reglas de nulos. El plan cambia de tres expresiones a una y la mejora medida fue de 1,12 veces. El percentil de demora de un evento describe su llegada; es distinto de la latencia de ejecución de una consulta.

## 11. Comparaciones y controles

El ensayo también prueba las combinaciones y sus costos. ANALYZE no cambia el plan de estas vistas externas y su intervalo incluye uno. La Q8 original sobre el layout especializado empeora: su factor es 0,88. Este resultado orienta la arquitectura. Conservamos el Gold general y reservamos la copia por barco para accesos selectivos. El mart mensual acelera Q1, pero ya estaba construido; no presentamos su preparación como gratuita.

## 12. Resultados principales

La gráfica resume las tres intervenciones principales, cada una frente a su baseline del mismo caso. Q1 reduce trabajo de joins, Q5 mejora la localidad y Q8 cambia el agregado. La tabla completa incluye doce comparaciones, incluso las que no mejoraron. No comparamos los milisegundos de casos diferentes para elegir un ganador: el estado del equipo varió. Las muestras y los planes quedan disponibles para revisar cada conclusión.

## Punto de preparación

Explicar p95, acumulados y la regresión de C2.

# Integrante 5

Diapositivas 13 a 15. Ventana aproximada: 1 minuto 50 segundos a 1 minuto 55 segundos.

## 13. Funcionamiento de la demo

La demostración usa dos vistas complementarias. El HTML muestra la corrida registrada, con sus tiempos y planes. La terminal vuelve a ejecutar las consultas sobre los Parquet y comprueba la igualdad. Recorremos E1, E3 y E5, y luego el control negativo. El panel es estático y no se refresca en segundo plano, de modo que podemos detenernos a explicar cada resultado.

## 14. Pruebas y conservación

La suite descubre veintitrés pruebas: veintidós aprobaron y una extensión opcional Delta quedó omitida. Comprobamos las ocho consultas originales sobre el layout especializado y verificamos el multiconjunto completo de hechos al reordenar. Los hashes protegen el snapshot. También probamos el rechazo de una partición temporal inconsistente, los nulos, los límites SCD2 y las claves enteras grandes. El PASS significa que la alternativa conserva la respuesta; no exige que el tiempo siempre disminuya.

## 15. Decisión final

La arquitectura conserva MongoDB V3, Python y Parquet con DuckDB. Recomendamos mejorar el SQL del Gold general y mantener los accesos especializados sujetos a su carga de uso. Antes de producción mediríamos concurrencia, lectura en frío y costo de mantenimiento. El taller muestra que una optimización defendible conecta el problema del plan con un cambio concreto, verifica la respuesta y acepta los resultados negativos como parte de la decisión. Esa es la evidencia que vamos a mostrar en el laboratorio.

## Punto de preparación

Relacionar pruebas, continuidad y decisión de arquitectura.
