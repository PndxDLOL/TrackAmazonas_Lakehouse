import unittest,json,tempfile
from datetime import datetime,timezone,timedelta
from pathlib import Path
import duckdb
from taller4.lab import equivalent,sql_pair,preconditions,verify_snapshot,ROOT

class M4(unittest.TestCase):
    def setUp(self):
        self.c=duckdb.connect();self.c.execute("SET threads=1")
        self.c.execute("CREATE TABLE dim_tiempo(date_sk INTEGER,anio INTEGER,mes INTEGER)")
        self.c.execute("INSERT INTO dim_tiempo VALUES(1,2026,1),(2,2026,1)")
        self.c.execute("CREATE TABLE dim_rio(river_sk INTEGER,river_name VARCHAR)")
        self.c.execute("INSERT INTO dim_rio VALUES(1,'Amazonas')")
        self.c.execute("CREATE TABLE dim_ruta(route_sk INTEGER,route_id VARCHAR)")
        self.c.execute("INSERT INTO dim_ruta VALUES(1,'Ruta A')")
        self.c.execute("CREATE TABLE dim_embarcacion(vessel_sk INTEGER,vessel_id VARCHAR)")
        self.c.execute("INSERT INTO dim_embarcacion VALUES(1,'TA-001')")
        self.c.execute('''CREATE TABLE fact_telemetria(date_sk INTEGER,river_sk INTEGER,
            route_sk INTEGER,anomaly_sample INTEGER,speed_kmh DOUBLE,
            late_sample INTEGER,ingestion_delay_s DOUBLE)''')
        self.c.execute('''INSERT INTO fact_telemetria VALUES
            (1,1,1,0,10,0,1),(1,1,1,1,20,0,2),(2,1,1,0,40,1,3600),
            (2,1,1,0,NULL,1,7200),(2,1,1,0,NULL,0,3)''')
    def tearDown(self):self.c.close()
    def test_q1_weighted_nulls(self):
        before,after=sql_pair(ROOT,'Q1')
        self.assertTrue(equivalent(self.c.execute(before).fetchall(),self.c.execute(after).fetchall()))
        row=self.c.execute(after).fetchone()
        self.assertEqual(row[3],5);self.assertEqual(row[-1],23.333)
    def test_q8_exact_percentiles(self):
        before,after=sql_pair(ROOT,'Q8')
        self.assertTrue(preconditions(self.c,'Q8'))
        self.assertTrue(equivalent(self.c.execute(before).fetchall(),self.c.execute(after).fetchall()))
        self.assertEqual(self.c.execute(after).fetchone()[-2],6480.0)
    def test_reject_merge_of_partial_percentiles(self):
        self.c.execute("INSERT INTO dim_ruta VALUES(2,'Ruta A')")
        self.c.execute("INSERT INTO fact_telemetria VALUES(1,1,2,0,10,0,1)")
        with self.assertRaises(ValueError):preconditions(self.c,'Q8')
    def test_q5_sql_unchanged(self):
        before,after=sql_pair(ROOT,'Q5');self.assertEqual(before,after)
        self.assertIn('LEFT JOIN',before)
    def test_comparison_preserves_bigint_and_null(self):
        self.assertFalse(equivalent([(2**60,)],[((2**60)+1,)]))
        self.assertTrue(equivalent([(None,1.0)],[(None,1.00000001)]))
        self.assertFalse(equivalent([(None,)],[(0,)]))
    def test_reject_mutated_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'x';p.write_bytes(b'altered')
            with self.assertRaises(ValueError):verify_snapshot(Path(folder),{'files':{'x':'not-the-hash'}})
    def test_bson_utc_not_local_timezone(self):
        from taller4.continuidad import bson_utc_naive
        self.assertEqual(bson_utc_naive(datetime(2026,10,27,22,0)),datetime(2026,10,27,22,0))
        local=datetime(2026,10,27,17,0,tzinfo=timezone(timedelta(hours=-5)))
        self.assertEqual(bson_utc_naive(local),datetime(2026,10,27,22,0))

if __name__=='__main__':unittest.main()
