-- Acumulado de E5 y E6. Las dos contribuciones se miden por separado primero.
WITH a AS (
 SELECT route_sk,river_sk,count(*) AS muestras,sum(late_sample) AS late,
  quantile_cont(ingestion_delay_s,[.5,.95,.99]) AS q
 FROM fact_telemetria GROUP BY route_sk,river_sk
)
SELECT rt.route_id,r.river_name AS rio,a.muestras,
 round(100.0*a.late/a.muestras,3) AS tardias_pct,
 round(a.q[1],3) AS retraso_mediana_s,round(a.q[2],3) AS retraso_p95_s,
 round(a.q[3],3) AS retraso_p99_s
FROM a JOIN dim_ruta rt USING(route_sk) JOIN dim_rio r USING(river_sk)
ORDER BY tardias_pct DESC,rt.route_id;
