-- Un solo cambio: sustituir la traducción temporal por year/month ya derivados.
-- El runner comprueba antes que coinciden con DIM_TIEMPO para cada hecho.
SELECT r.river_name AS rio,f.year::INTEGER AS anio,f.month::INTEGER AS mes,
 count(*) AS muestras,sum(f.anomaly_sample) AS muestras_anomalas,
 round(100.0*sum(f.anomaly_sample)/count(*),3) AS tasa_anomalia_pct,
 round(avg(f.speed_kmh),3) AS velocidad_media_kmh
FROM fact_telemetria f JOIN dim_rio r USING(river_sk)
GROUP BY r.river_name,f.year,f.month ORDER BY anio,mes,rio;
