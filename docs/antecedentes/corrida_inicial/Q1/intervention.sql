-- I-5 adaptada: reducir el lado de hechos antes de los mismos equi-JOIN.
-- No se materializa una tabla nueva ni se cambia el algoritmo a la fuerza.
WITH a AS (
 SELECT date_sk,river_sk,count(*) AS n,sum(anomaly_sample) AS an,
        sum(speed_kmh) AS ss,count(speed_kmh) AS sc
 FROM fact_telemetria GROUP BY date_sk,river_sk
)
SELECT r.river_name AS rio,t.anio,t.mes,
 sum(a.n) AS muestras,sum(a.an) AS muestras_anomalas,
 round(100.0*sum(a.an)/sum(a.n),3) AS tasa_anomalia_pct,
 round(sum(a.ss)/nullif(sum(a.sc),0),3) AS velocidad_media_kmh
FROM a JOIN dim_tiempo t USING(date_sk)
JOIN dim_rio r USING(river_sk)
GROUP BY r.river_name,t.anio,t.mes
ORDER BY t.anio,t.mes,r.river_name;
