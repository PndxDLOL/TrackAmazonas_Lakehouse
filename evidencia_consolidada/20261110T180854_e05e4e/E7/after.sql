-- Serving existente en Gold M3. No atribuir costo cero a su preparación previa.
SELECT r.river_name AS rio,a.year::INTEGER AS anio,a.month::INTEGER AS mes,
 sum(a.event_count) AS muestras,sum(a.anomaly_samples) AS muestras_anomalas,
 round(100.0*sum(a.anomaly_samples)/sum(a.event_count),3) AS tasa_anomalia_pct,
 round(sum(a.speed_sum)/nullif(sum(a.speed_count),0),3) AS velocidad_media_kmh
FROM agg_rio_mes a JOIN dim_rio r USING(river_sk)
GROUP BY r.river_name,a.year,a.month ORDER BY anio,mes,rio;
