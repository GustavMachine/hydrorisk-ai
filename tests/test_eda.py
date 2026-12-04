import unittest, sqlite3
from pathlib import Path
import pandas as pd
import numpy as np
from v2.eda import analyze, ROOT
class TestEDA(unittest.TestCase):
    def setUp(self):
        self.raw=pd.read_csv(ROOT/'data/inei_hydro_monthly.csv'); self.t=analyze(self.raw)
    def test_count(self): self.assertEqual(len(self.t['monthly']),102)
    def test_annual_reconciliation(self): self.assertAlmostEqual(self.t['annual'].total_gwh.sum(),self.raw.generation_gwh.sum())
    def test_partial_year(self):
        a=self.t['annual'].iloc[-1]; self.assertEqual(a.months,6); self.assertFalse(a.complete); self.assertTrue(np.isnan(a.yoy_pct))
    def test_balanced_seasonality(self): self.assertTrue((self.t['seasonality'].n==8).all())
    def test_normalized_profile(self): self.assertAlmostEqual(self.t['seasonality'].mean_index.mean(),100)
    def test_rolling_window(self): self.assertAlmostEqual(self.t['monthly'].rolling_mean_12.iloc[11],self.raw.generation_gwh.iloc[:12].mean())
    def test_h1(self): self.assertAlmostEqual(self.t['h1'].iloc[-1].h1_gwh,self.raw.generation_gwh.iloc[-6:].sum())
    def test_gap_rejected(self):
        with self.assertRaises(AssertionError): analyze(self.raw.drop(index=4))
    def test_sql_parity(self):
        with sqlite3.connect(ROOT/'v2/f01/eda.sqlite') as c:
            n,total=c.execute('select count(*),sum(generation_gwh) from monthly').fetchone()
        self.assertEqual(n,102); self.assertAlmostEqual(total,self.raw.generation_gwh.sum())
