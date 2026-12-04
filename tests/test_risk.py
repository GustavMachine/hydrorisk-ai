import unittest
import pandas as pd
from v2.risk import analyze
class RiskTests(unittest.TestCase):
    def setUp(self):
        self.df=pd.read_csv('data/inei_hydro_monthly.csv')
    def test_eligible(self):
        d,e=analyze(self.df); self.assertEqual(d.reference_gwh.notna().sum(),66)
    def test_no_leakage(self):
        d,e=analyze(self.df); changed=self.df.copy(); changed.loc[60:,'generation_gwh']*=2; a,b=analyze(changed); pd.testing.assert_series_equal(d.reference_gwh.iloc[:61],a.reference_gwh.iloc[:61])
    def test_episodes(self):
        d,e=analyze(self.df); self.assertEqual(e.months.sum(),d.critical.sum()); self.assertEqual(len(e),4)
    def test_gap(self):
        d,e=analyze(self.df); self.assertAlmostEqual(e.gap_gwh.sum(),2698.4)
    def test_threshold_monotonic(self):
        counts=[analyze(self.df,t)[0].critical.sum() for t in [.1,.15,.2,.25]]; self.assertEqual(counts,sorted(counts,reverse=True))
    def test_missing_month(self):
        with self.assertRaises(ValueError): analyze(self.df.drop(5))
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): analyze(self.df,0)
    def test_invalid_value(self):
        d=self.df.copy(); d.loc[0,'generation_gwh']=0
        with self.assertRaises(ValueError): analyze(d)
