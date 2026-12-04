"""F03: retrospective forecast and alert evaluation, no test tuning."""
from pathlib import Path
import json, sqlite3
import numpy as np
import pandas as pd
from src.forecast import load_data, backtest, metrics, interval_radius, BASELINES
from v2.risk import analyze
ROOT=Path(__file__).resolve().parents[1]

def evaluate(history, predictions, threshold=.15):
    if not 0 < threshold < 1: raise ValueError('invalid threshold')
    risk,_=analyze(history,threshold)
    p=predictions.merge(risk[['date','reference_gwh','generation_gwh']],on='date',validate='many_to_one')
    if len(p)!=len(predictions) or not np.allclose(p.actual_gwh,p.generation_gwh) or p.reference_gwh.isna().any(): raise ValueError('misaligned data')
    p['critical_limit_gwh']=p.reference_gwh*(1-threshold)
    p['observed_critical']=p.actual_gwh<=p.critical_limit_gwh
    p['point_alert']=p.prediction_gwh<=p.critical_limit_gwh
    scores=metrics(p); sel=scores[scores.split=='selection']; winner=sel.iloc[0].model; baseline=sel[sel.model.isin(BASELINES)].iloc[0].model
    cal=p[(p.model==winner)&(p.split=='calibration')]
    radius=interval_radius(cal.actual_gwh-cal.prediction_gwh)
    p['lower_gwh']=np.where((p.model==winner)&(p.split=='test'),(p.prediction_gwh-radius).clip(lower=0),np.nan)
    p['interval_alert']=(p.lower_gwh<=p.critical_limit_gwh).where(p.lower_gwh.notna()).astype('boolean')
    records=[]
    def count(g, flag, method):
        a=g[flag].astype(bool); y=g.observed_critical
        tp=int((a&y).sum()); fp=int((a&~y).sum()); fn=int((~a&y).sum()); tn=int((~a&~y).sum())
        return dict(split=g.split.iloc[0],model=g.model.iloc[0],method=method,n=len(g),tp=tp,fp=fp,fn=fn,tn=tn,recall=tp/(tp+fn) if tp+fn else None,precision=tp/(tp+fp) if tp+fp else None,false_positive_rate=fp/(fp+tn) if fp+tn else None,alert_rate=(tp+fp)/len(g))
    for _,g in p.groupby(['split','model']): records.append(count(g,'point_alert','point'))
    records.append(count(p[(p.model==winner)&(p.split=='test')],'interval_alert','lower_bound'))
    return p,pd.DataFrame(records),scores,dict(winner=winner,baseline=baseline,threshold=threshold,radius_gwh=radius)

def main():
    out=ROOT/'v2/f03'; out.mkdir(parents=True,exist_ok=True)
    h=load_data(ROOT/'data/inei_hydro_monthly.csv'); p=backtest(h)
    d,a,m,s=evaluate(h,p)
    for name,t in [('alert_monthly',d),('alert_metrics',a),('forecast_metrics',m)]: t.to_csv(out/f'{name}.csv',index=False,date_format='%Y-%m-%d')
    with sqlite3.connect(out/'predictive_risk.sqlite') as db:
        for name,t in [('alert_monthly',d),('alert_metrics',a),('forecast_metrics',m)]: t.to_sql(name,db,index=False,if_exists='replace')
    (out/'summary.json').write_text(json.dumps(s,indent=2)); print(s); print(a[a.split=='test'].to_string(index=False))
if __name__=='__main__': main()
