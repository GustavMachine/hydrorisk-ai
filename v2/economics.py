"""F04: hypothetical asymmetric planning costs on observed retrospective test data."""
from pathlib import Path
import json, sqlite3
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

def evaluate(p, share=.01, reference=2200., shortage_price=180., excess_price=60.):
    if not all(np.isfinite([share,reference,shortage_price,excess_price])) or not 0<share<=1 or min(reference,shortage_price,excess_price)<0: raise ValueError('invalid assumptions')
    t=p[p.split.eq('test')].copy()
    if t.empty or t.duplicated(['date','model']).any(): raise ValueError('invalid test rows')
    if not np.isfinite(t[['actual_gwh','prediction_gwh']].to_numpy()).all(): raise ValueError('invalid forecast')
    if (t[['actual_gwh','prediction_gwh']]<0).any().any(): raise ValueError('negative generation')
    counts=t.groupby('model').date.nunique()
    if not (counts==t.date.nunique()).all() or (t.groupby('date').actual_gwh.nunique()!=1).any(): raise ValueError('unaligned models')
    base=t[t.model.eq('ridge')].copy()
    if base.empty or not np.isfinite(base.lower_gwh).all(): raise ValueError('missing ridge interval')
    t['policy']=t.model
    extra=[]
    for name,forecast in [('ridge_lower',base.lower_gwh),('no_reserve',reference),('full_reserve',0.)]:
        b=base.copy(); b['policy']=name; b['prediction_gwh']=forecast; extra.append(b)
    t=pd.concat([t,*extra],ignore_index=True)
    t['required_mwh']=(reference-t.actual_gwh).clip(lower=0)*1000*share
    t['planned_mwh']=(reference-t.prediction_gwh).clip(lower=0)*1000*share
    t['unplanned_mwh']=(t.required_mwh-t.planned_mwh).clip(lower=0)
    t['excess_mwh']=(t.planned_mwh-t.required_mwh).clip(lower=0)
    t['penalty_pen']=t.unplanned_mwh*shortage_price+t.excess_mwh*excess_price
    summary=t.groupby('policy',as_index=False).agg(n=('date','size'),required_mwh=('required_mwh','sum'),planned_mwh=('planned_mwh','sum'),unplanned_mwh=('unplanned_mwh','sum'),excess_mwh=('excess_mwh','sum'),penalty_pen=('penalty_pen','sum')).sort_values('penalty_pen')
    return t[['date','policy','actual_gwh','prediction_gwh','required_mwh','planned_mwh','unplanned_mwh','excess_mwh','penalty_pen']],summary

def main():
    p=pd.read_csv(ROOT/'v2/f03/alert_monthly.csv'); out=ROOT/'v2/f04'; out.mkdir(exist_ok=True)
    detail,scores=evaluate(p); grid=[]
    for ref in [1800,2200,2600]:
        for excess in [30,60,120,180]:
            _,s=evaluate(p,reference=ref,excess_price=excess); grid.append(s.assign(reference_gwh=ref,shortage_price=180,excess_price=excess,share=.01))
    sensitivity=pd.concat(grid,ignore_index=True)
    for name,frame in [('economic_monthly',detail),('economic_policies',scores),('economic_sensitivity',sensitivity)]: frame.to_csv(out/f'{name}.csv',index=False)
    with sqlite3.connect(out/'economics.sqlite') as db:
        for name,frame in [('economic_monthly',detail),('economic_policies',scores),('economic_sensitivity',sensitivity)]: frame.to_sql(name,db,index=False,if_exists='replace')
    (out/'assumptions.json').write_text(json.dumps(dict(reference_gwh=2200,share=.01,shortage_pen_per_mwh=180,excess_pen_per_mwh=60,scope='hypothetical incremental mismatch penalties; not observed costs or savings'),indent=2))
    print(scores.to_string(index=False)); print(sensitivity.loc[sensitivity.groupby(['reference_gwh','excess_price']).penalty_pen.idxmin(),['reference_gwh','excess_price','policy','penalty_pen']].to_string(index=False))
if __name__=='__main__': main()
