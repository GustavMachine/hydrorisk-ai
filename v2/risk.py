"""Historical risk diagnostic; references fitted only on preceding same-month observations."""
from pathlib import Path
import pandas as pd
import sqlite3
import json
ROOT=Path(__file__).resolve().parents[1]

def analyze(df, threshold=.15, min_history=3):
    if not 0 < threshold < 1 or min_history < 1: raise ValueError('invalid parameters')
    d=df.copy(); d['date']=pd.to_datetime(d.date); d=d.sort_values('date').reset_index(drop=True)
    if d.date.duplicated().any() or not d.date.equals(pd.Series(pd.date_range(d.date.iloc[0],periods=len(d),freq='MS'))): raise ValueError('noncontinuous months')
    if d.generation_gwh.isna().any() or (d.generation_gwh<=0).any(): raise ValueError('invalid generation')
    d['month']=d.date.dt.month
    d['reference_gwh']=d.groupby('month').generation_gwh.transform(lambda s:s.shift().expanding(min_periods=min_history).median())
    d['deviation_pct']=100*(d.generation_gwh/d.reference_gwh-1)
    d['gap_gwh']=(d.reference_gwh-d.generation_gwh).clip(lower=0)
    d['critical']=d.deviation_pct.le(-100*threshold).where(d.reference_gwh.notna()).astype('boolean')
    d['mom_pct']=d.generation_gwh.pct_change()*100
    d['yoy_pct']=d.generation_gwh.pct_change(12)*100
    flags=d.critical.fillna(False); d['episode_id']=flags.ne(flags.shift(fill_value=False)).cumsum().where(flags)
    e=d[d.critical].groupby('episode_id').agg(start=('date','min'),end=('date','max'),months=('date','size'),gap_gwh=('gap_gwh','sum'),worst_pct=('deviation_pct','min')).reset_index()
    return d,e

def main():
    root=Path(__file__).resolve().parents[1]; out=root/'v2/f02'; out.mkdir(exist_ok=True)
    df=pd.read_csv(root/'data/inei_hydro_monthly.csv'); d,e=analyze(df)
    sensitivity=[]
    for t in [.10,.15,.20,.25]:
        a,b=analyze(df,t); sensitivity.append(dict(threshold_pct=t*100,eligible=int(a.reference_gwh.notna().sum()),critical_months=int(a.critical.sum()),episodes=len(b),gap_gwh=float(a.loc[a.critical,'gap_gwh'].sum())))
    s=pd.DataFrame(sensitivity)
    for name,table in [('risk_monthly',d),('risk_episodes',e),('risk_sensitivity',s)]: table.to_csv(out/(name+'.csv'),index=False)
    with sqlite3.connect(out/'risk.sqlite') as db:
        for name,table in [('risk_monthly',d),('risk_episodes',e),('risk_sensitivity',s)]: table.to_sql(name,db,index=False,if_exists='replace')
    eligible=d.reference_gwh.notna(); summary=dict(eligible=int(eligible.sum()),critical=int(d.critical.sum()),episodes=len(e),worst=d.loc[d.deviation_pct.idxmin(),['date','generation_gwh','reference_gwh','deviation_pct']].to_dict(),largest_mom=d.loc[d.mom_pct.idxmin(),['date','mom_pct']].to_dict(),max_episode=int(e.months.max()) if len(e) else 0)
    (out/'summary.json').write_text(json.dumps(summary,default=str,indent=2)); print(summary); print(e.to_string(index=False)); print(s.to_string(index=False))
if __name__=='__main__': main()
