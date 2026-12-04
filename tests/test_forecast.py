import unittest
from pathlib import Path
import tempfile
import numpy as np
import pandas as pd
from src.forecast import load_data, features, estimate, exposure, interval_radius, metrics
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def test_real_dataset(self):
        d=load_data(ROOT/'data/inei_hydro_monthly.csv')
        self.assertEqual(len(d),102); self.assertEqual(d.generation_gwh.iloc[0],2234.2); self.assertEqual(d.generation_gwh.iloc[-1],2119.9)
    def test_gap_rejected(self):
        d=load_data(ROOT/'data/inei_hydro_monthly.csv').drop(index=20)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data.csv'; d.to_csv(p,index=False)
            with self.assertRaises(ValueError): load_data(p)
    def test_duplicates_rejected(self):
        d=load_data(ROOT/'data/inei_hydro_monthly.csv'); d.loc[1,'date']=d.loc[0,'date']
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data.csv'; d.to_csv(p,index=False)
            with self.assertRaises(ValueError): load_data(p)
    def test_lags(self):
        self.assertEqual(features(np.arange(1,13),1)[:5],[12,11,10,7,1])
    def test_seasonal(self):
        h=np.arange(1,25); self.assertEqual(estimate('seasonal_naive',h,[],pd.Timestamp('2024-01-01')),13)
        self.assertEqual(estimate('seasonal_mean',h,[],pd.Timestamp('2024-01-01')),7)
    def test_interval(self):
        self.assertEqual(interval_radius(range(1,13)),11)
    def test_exposure(self):
        self.assertEqual(exposure(100,90,10,180),(1000,180000)); self.assertEqual(exposure(90,100,10,180),(0,0))
        with self.assertRaises(ValueError): exposure(100,90,101,180)
    def test_metrics(self):
        p=pd.DataFrame({'split':['test']*2,'model':['x']*2,'actual_gwh':[100,200],'prediction_gwh':[90,220]}); r=metrics(p).iloc[0]; self.assertAlmostEqual(r.mae_gwh,15); self.assertAlmostEqual(r.wape_pct,10)
    def test_temporal_split_and_outputs(self):
        p=pd.read_csv(ROOT/'outputs/backtest.csv'); s=pd.read_json(ROOT/'outputs/summary.json',typ='series'); self.assertLess(p[p.split=='selection'].date.max(),p[p.split=='calibration'].date.min()); self.assertLess(p[p.split=='calibration'].date.max(),p[p.split=='test'].date.min()); self.assertEqual(s.test_n,18)
if __name__=='__main__': unittest.main()
