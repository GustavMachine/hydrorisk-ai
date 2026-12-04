import unittest
from pathlib import Path
import pandas as pd
from v2.predictive_risk import evaluate
from src.forecast import load_data
ROOT=Path(__file__).resolve().parents[1]
class PredictiveRiskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=load_data(ROOT/'data/inei_hydro_monthly.csv'); cls.p=pd.read_csv(ROOT/'outputs/backtest.csv',parse_dates=['date']); cls.d,cls.a,cls.m,cls.s=evaluate(cls.h,cls.p)
    def test_counts(self):
        a=self.a; self.assertTrue(((a.tp+a.fp+a.fn+a.tn)==a.n).all())
    def test_point(self):
        a=self.a.query("split=='test' and method=='point'"); self.assertEqual(a.tp.sum(),0); self.assertTrue((a.fn==3).all())
    def test_interval(self):
        a=self.a.query("method=='lower_bound'").iloc[0]; self.assertEqual((a.tp,a.fp,a.fn,a.tn),(3,13,0,2))
    def test_selection(self):
        self.assertEqual(self.s['winner'],'ridge'); self.assertEqual(self.s['baseline'],'seasonal_naive')
    def test_no_test_tuning(self):
        p=self.p.copy(); p.loc[p.split=='test','prediction_gwh']+=1000
        _,_,_,s=evaluate(self.h,p); self.assertEqual(s,self.s)
    def test_mismatch(self):
        p=self.p.copy(); p.loc[0,'actual_gwh']+=1
        with self.assertRaises(ValueError): evaluate(self.h,p)
    def test_undefined_precision(self):
        self.assertTrue(pd.isna(self.a.query("split=='test' and model=='ridge' and method=='point'").iloc[0].precision))
