# Evidencia de entrega por rúbrica

Corrida completa 20261110T180854_e05e4e; batch 94be1ccb39cef7900103.

| Criterio | Peso | Evidencia |
|---|---:|---|
| Diagnóstico preciso y baseline | 7 | Informe pp. 3–4 y 8; E1/E3/E5, planes completos, perfiles y explicación |
| Intervención justificada y comprobada | 8 | Informe pp. 5–7; SQL antes/después; muestras, resultados y precondiciones |
| Informe, benchmarks y reflexión | 5 | Informe 10 páginas; p. 8, 12 casos honestos; p. 9, decisión arquitectural |

Entregables formales: informe PDF de 6–10 páginas (se entregan 10), EXPLAIN ANALYZE con explicación de cada consulta. Se agregan solución ejecutable, presentación, pitch, demo y defensa como apoyos habituales del equipo.

La recomendación docente de continuidad se aborda en la p. 10 y en docs/continuidad_v3_validada.json. Se conserva MongoDB V3 como fuente final y se diferencia la captura real del fixture sintético. La evidencia real está fechada el 27 de octubre, no el 10 de noviembre.

Invariantes: 16 hashes del snapshot; mismo current.json; 496.989 hechos en ambos layouts; EXCEPT ALL bidireccional; resultados equivalentes de las 8 consultas originales. Las pruebas incluyen 22 aprobadas y una Delta opcional omitida. Los negativos C0/C1/C2 permanecen en el reporte.

Antes de subir al repositorio: revisar que los documentos se refieran al mismo run_id y que se incluyan los planes, muestras y SQL. No confundir una carpeta de ensayo parcial con latest_full. No publicar secretos, entornos virtuales ni datos operacionales sensibles. Esta sesión no hizo commit ni push.
