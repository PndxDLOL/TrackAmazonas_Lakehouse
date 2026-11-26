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
