-- I-5 adaptada: mantener las distribuciones por (route_sk,river_sk)
-- y unir los resultados a las dimensiones después de agregarlas.
-- Los tres percentiles siguen siendo exactos, sobre todos los eventos.
WITH a AS (
 SELECT route_sk,river_sk,count(*) AS muestras,sum(late_sample) AS late,
  quantile_cont(ingestion_delay_s,.5) AS p50,
  quantile_cont(ingestion_delay_s,.95) AS p95,
  quantile_cont(ingestion_delay_s,.99) AS p99
 FROM fact_telemetria GROUP BY route_sk,river_sk
)
SELECT rt.route_id,r.river_name AS rio,a.muestras,
 round(100.0*a.late/a.muestras,3) AS tardias_pct,
 round(a.p50,3) AS retraso_mediana_s,
 round(a.p95,3) AS retraso_p95_s,
 round(a.p99,3) AS retraso_p99_s
FROM a JOIN dim_ruta rt USING(route_sk)
JOIN dim_rio r USING(river_sk)
ORDER BY tardias_pct DESC,rt.route_id;
