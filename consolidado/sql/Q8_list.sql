-- Un solo cambio: tres cuantiles escalares por una llamada que devuelve una lista.
SELECT route_id,rio,muestras,tardias_pct,
 round(q[1],3) AS retraso_mediana_s,round(q[2],3) AS retraso_p95_s,
 round(q[3],3) AS retraso_p99_s
FROM (
 SELECT rt.route_id,r.river_name AS rio,count(*) AS muestras,
  round(100.0*sum(f.late_sample)/count(*),3) AS tardias_pct,
  quantile_cont(f.ingestion_delay_s,[.5,.95,.99]) AS q
 FROM fact_telemetria f JOIN dim_ruta rt USING(route_sk)
 JOIN dim_rio r USING(river_sk) GROUP BY rt.route_id,r.river_name
) ORDER BY tardias_pct DESC,route_id;
