# Tabla consolidada de benchmarks

Corrida `20261110T180827_1c39fd`, batch `94be1ccb39cef7900103`. 496989 hechos. DuckDB 1.5.6.

| Caso | SQL M3 | Tipo | Antes ms | Después ms | Factor | IC95 exploratorio | Lectura |
|---|---|---|---|---|---|---|---|
| E5 | Q8 | aislado | 219.014 | 189.321 | 1.157 | [0.822, 1.389] | sin diferencia concluyente |

Conexiones abiertas, caché caliente, AB/BA alternado, perf_counter y fetchall. Sin EXPLAIN ni validación en el tiempo. Igualdad en cada muestra. Sin descartar valores extremos.

3 warmups por variante y 5 parejas por caso. El intervalo usa bloques circulares de parejas, no dos remuestreos independientes.
El intervalo es exploratorio: no certifica una mejora causal o un SLA. No compara tiempos absolutos de los aportes ni multiplica factores de casos diferentes.
El PASS acredita igualdad y conservación, no que el tiempo disminuya. A1/A2 son acumulados; E4 compara dos layouts ya ordenados y cambia solamente el tamaño de grupo.
E7 usa el agregado M3 ya preparado: su formación y mantenimiento previos quedan fuera del cronómetro y no se presentan como costo cero.
