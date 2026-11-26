import unittest,tempfile
from pathlib import Path
import duckdb
from consolidado.stats import block_interval
from consolidado.queries import sql
from consolidado.runner import validate_rules
from scripts.common import literal
from taller4.lab import equivalent,validate_reorder

class ConsolidadoTests(unittest.TestCase):
    def setUp(self):
        self.c=duckdb.connect();self.c.execute('SET threads=1')
        self.c.execute("CREATE TABLE dim_tiempo AS SELECT 1::INTEGER date_sk,2026::INTEGER anio,1::INTEGER mes")
        self.c.execute("CREATE TABLE dim_rio AS SELECT 1::INTEGER river_sk,'Amazonas' river_name")
        self.c.execute("CREATE TABLE dim_ruta AS SELECT 1::INTEGER route_sk,'Ruta A' route_id")
        self.c.execute("CREATE TABLE dim_embarcacion AS SELECT 1::BIGINT vessel_sk,'TA-001' vessel_id")
        self.c.execute('''CREATE TABLE fact_telemetria AS
          SELECT 1::INTEGER date_sk,1::INTEGER river_sk,1::INTEGER route_sk,
                 2026::INTEGER AS year,1::INTEGER AS month,1::INTEGER anomaly_sample,
                 20.0::DOUBLE speed_kmh,0::INTEGER late_sample,2.0::DOUBLE ingestion_delay_s
          UNION ALL SELECT 1,1,1,2026,1,0,10,0,1
          UNION ALL SELECT 1,1,1,2026,1,0,40,1,3600
          UNION ALL SELECT 1,1,1,2026,1,0,NULL,1,7200
          UNION ALL SELECT 1,1,1,2026,1,0,NULL,0,3''')
    def tearDown(self):self.c.close()
    def test_hive_join_elimination_same_result(self):
        self.assertTrue(validate_rules(self.c,'Q1_hive'))
        self.assertTrue(equivalent(self.c.execute(sql('Q1')).fetchall(),self.c.execute(sql('Q1_hive')).fetchall()))
    def test_hive_drift_is_rejected(self):
        self.c.execute('UPDATE fact_telemetria SET month=2')
        with self.assertRaises(ValueError):validate_rules(self.c,'Q1_hive')
    def test_quantile_list_and_combined_exact(self):
        before=self.c.execute(sql('Q8')).fetchall()
        for name in ('Q8_list','Q8_combined'):
            self.assertTrue(validate_rules(self.c,name))
            self.assertTrue(equivalent(before,self.c.execute(sql(name)).fetchall()))
    def test_quantile_list_handles_nulls(self):
        self.c.execute('UPDATE fact_telemetria SET ingestion_delay_s=NULL')
        self.assertTrue(equivalent(self.c.execute(sql('Q8')).fetchall(),self.c.execute(sql('Q8_list')).fetchall()))
    def test_mart_preserves_denominator(self):
        self.c.execute('''CREATE TABLE agg_rio_mes AS SELECT year,month,river_sk,count(*) event_count,
            sum(anomaly_sample) anomaly_samples,sum(speed_kmh) speed_sum,count(speed_kmh) speed_count
            FROM fact_telemetria GROUP BY ALL''')
        self.assertTrue(equivalent(self.c.execute(sql('Q1')).fetchall(),self.c.execute(sql('Q1_mart')).fetchall()))
    def test_bootstrap_retains_identical_pairs(self):
        sample=[10,12,11,40,41]*5
        ci=block_interval(sample,sample,rounds=64)
        self.assertEqual(ci['low'],1);self.assertEqual(ci['high'],1)
        self.assertEqual(ci['block_pairs'],5)
    def test_bootstrap_detects_clear_paired_gain(self):
        values=[100,102,104,90,110]*5
        ci=block_interval(values,[v/2 for v in values],rounds=64)
        self.assertGreater(ci['low'],1)
        with self.assertRaises(ValueError):block_interval([0,1,2],[1,2,3])
    def test_multiset_check_detects_equal_totals_but_changed_events(self):
        c=duckdb.connect()
        try:
            c.execute('CREATE TABLE fact_telemetria AS SELECT * FROM (VALUES (1,10,2026,1),(2,20,2026,1)) t(event_id,value,year,month)')
            with tempfile.TemporaryDirectory() as directory:
                folder=Path(directory)/'bad';folder.mkdir()
                c.execute('COPY (SELECT event_id,30-value AS value,year,month FROM fact_telemetria) TO '+literal(folder/'b.parquet')+' (FORMAT PARQUET)')
                with self.assertRaises(ValueError):validate_reorder(c,folder)
        finally:c.close()

if __name__=='__main__':unittest.main()
