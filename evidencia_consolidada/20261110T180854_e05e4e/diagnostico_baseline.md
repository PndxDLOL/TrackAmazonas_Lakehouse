# Diagnóstico baseline y planes interpretados

## C0 (Q5)

Consulta original M3: Q5; tipo de comparación: control.
Mediana antes: 68.942 ms. Operador mayor del perfil: READ_PARQUET (45.424 ms de una ejecución instrumentada).
Cambio: ANALYZE sobre vistas externas. Procedencia: Ambos aportes; control de alcance I-2.

## E1 (Q1)

Consulta original M3: Q1; tipo de comparación: aislado.
Mediana antes: 121.636 ms. Operador mayor del perfil: READ_PARQUET (45.313 ms de una ejecución instrumentada).
Cambio: Agregar antes de unir dimensiones. Procedencia: Solución inicial y Cristian; I-5 adaptada.

## E2 (Q1)

Consulta original M3: Q1; tipo de comparación: aislado.
Mediana antes: 108.658 ms. Operador mayor del perfil: READ_PARQUET (69.774 ms de una ejecución instrumentada).
Cambio: Eliminar solo el JOIN temporal redundante. Procedencia: Fabian; I-5 adaptada.

## E3 (Q5)

Consulta original M3: Q5; tipo de comparación: aislado.
Mediana antes: 77.218 ms. Operador mayor del perfil: READ_PARQUET (81.875 ms de una ejecución instrumentada).
Cambio: Ordenar por vessel_sk con grupos 65536. Procedencia: Solución inicial y ambos aportes; I-3.

## E4 (Q5)

Consulta original M3: Q5; tipo de comparación: aislado escalonado.
Mediana antes: 54.149 ms. Operador mayor del perfil: READ_PARQUET (30.931 ms de una ejecución instrumentada).
Cambio: Cambiar solo el grupo de 65536 a 16384. Procedencia: Cristian; refinamiento I-3b.

## E5 (Q8)

Consulta original M3: Q8; tipo de comparación: aislado.
Mediana antes: 364.467 ms. Operador mayor del perfil: HASH_GROUP_BY (142.049 ms de una ejecución instrumentada).
Cambio: Una llamada de cuantiles con lista. Procedencia: Ambos aportes; optimización de agregado exacto.

## E6 (Q8)

Consulta original M3: Q8; tipo de comparación: aislado.
Mediana antes: 493.010 ms. Operador mayor del perfil: HASH_GROUP_BY (149.537 ms de una ejecución instrumentada).
Cambio: Agregar antes de unir, tres cuantiles. Procedencia: Solución inicial y Cristian; I-5 adaptada.

## E7 (Q1)

Consulta original M3: Q1; tipo de comparación: serving preparado.
Mediana antes: 377.983 ms. Operador mayor del perfil: READ_PARQUET (98.277 ms de una ejecución instrumentada).
Cambio: Consultar AGG_RIO_MES existente. Procedencia: Cristian; preagregación M3, costo previo no aislado.

## A1 (Q5)

Consulta original M3: Q5; tipo de comparación: acumulado.
Mediana antes: 157.675 ms. Operador mayor del perfil: READ_PARQUET (218.450 ms de una ejecución instrumentada).
Cambio: Orden por barco más grupos 16384. Procedencia: Cristian; acumulado, no se atribuye a un solo cambio.

## A2 (Q8)

Consulta original M3: Q8; tipo de comparación: acumulado.
Mediana antes: 184.777 ms. Operador mayor del perfil: HASH_GROUP_BY (158.034 ms de una ejecución instrumentada).
Cambio: Agregación temprana y cuantiles en lista. Procedencia: Cristian; acumulado de E5 y E6.

## C1 (Q1)

Consulta original M3: Q1; tipo de comparación: control colateral.
Mediana antes: 101.171 ms. Operador mayor del perfil: READ_PARQUET (35.070 ms de una ejecución instrumentada).
Cambio: Q1 original sobre layout especializado. Procedencia: Cristian y regresión global de Fabian.

## C2 (Q8)

Consulta original M3: Q8; tipo de comparación: control colateral.
Mediana antes: 242.017 ms. Operador mayor del perfil: HASH_GROUP_BY (84.211 ms de una ejecución instrumentada).
Cambio: Q8 original sobre layout especializado. Procedencia: Cristian y regresión global de Fabian.
