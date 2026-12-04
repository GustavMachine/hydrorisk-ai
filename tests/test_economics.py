import unittest
import pandas as pd
import numpy as np
from v2.economics import evaluate, ROOT
class EconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=pd.read_csv(ROOT/'v2/f03/alert_monthly.csv'); cls.d,cls.s=evaluate(cls.p)
    def test_balance(self):
        d=self.d; np.testing.assert_allclose(d.required_mwh-d.planned_mwh,d.unplanned_mwh-d.excess_mwh)
    def test_penalty(self):
        d=self.d; np.testing.assert_allclose(d.penalty_pen,180*d.unplanned_mwh+60*d.excess_mwh)
    def test_no_reserve(self):
        d=self.d.query("policy=='no_reserve'"); self.assertEqual(d.planned_mwh.sum(),0); self.assertAlmostEqual(d.penalty_pen.sum(),4040100)
    def test_full_reserve(self): self.assertEqual(self.d.query("policy=='full_reserve'").unplanned_mwh.sum(),0)
    def test_scale(self):
        _,s=evaluate(self.p,share=.02); np.testing.assert_allclose(s.penalty_pen,self.s.penalty_pen*2)
    def test_invalid(self):
        with self.assertRaises(ValueError): evaluate(self.p,share=-1)
    def test_temporal_scope(self):
        self.assertEqual(len(self.d),162); self.assertEqual(self.d.date.min(),'2023-01-01'); self.assertEqual(self.d.date.max(),'2024-06-01')
    def test_no_test_tuning(self):
        p=self.p.copy(); p.loc[p.split!='test','prediction_gwh']=0; _,s=evaluate(p); pd.testing.assert_frame_equal(s,self.s)
    def test_unaligned(self):
        with self.assertRaises(ValueError): evaluate(self.p.drop(self.p.query("split=='test'").index[0]))
