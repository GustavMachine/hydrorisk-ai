import argparse,json,sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from src.forecast import *
ROOT=Path(__file__).resolve().parent

def run(data,output):
    output.mkdir(parents=True,exist_ok=True)
    d=load_data(data); p=backtest(d); m=metrics(p)
    sel=m[m.split=='selection']; winner=str(sel.iloc[0].model); baseline=str(sel[sel.model.isin(BASELINES)].iloc[0].model)
    cal=p[(p.split=='calibration')&(p.model==winner)]; radius=interval_radius(cal.actual_gwh-cal.prediction_gwh)
    t=p[(p.split=='test')&(p.model==winner)].copy(); t['lower_gwh']=(t.prediction_gwh-radius).clip(lower=0); t['upper_gwh']=t.prediction_gwh+radius
    coverage=float(((t.actual_gwh>=t.lower_gwh)&(t.actual_gwh<=t.upper_gwh)).mean())
    nxt=d.date.iloc[-1]+pd.offsets.MonthBegin(); pred=estimate(winner,d.generation_gwh,list(d.date),nxt)
    test=m[m.split=='test'].set_index('model'); a=float(test.loc[winner,'mae_gwh']); b=float(test.loc[baseline,'mae_gwh'])
    s=dict(winner=winner,baseline=baseline,observations=len(d),start=str(d.date.iloc[0].date()),end=str(d.date.iloc[-1].date()),next_date=str(nxt.date()),prediction_gwh=pred,lower_gwh=max(0,pred-radius),upper_gwh=pred+radius,interval_nominal=.8,interval_radius_gwh=radius,test_coverage=coverage,test_mae_gwh=a,baseline_mae_gwh=b,mae_improvement_pct=(1-a/b)*100 if b else None,selection_start=str(p[p.split=='selection'].date.min().date()),selection_end=str(p[p.split=='selection'].date.max().date()),calibration_start=str(cal.date.min().date()),calibration_end=str(cal.date.max().date()),test_start=str(t.date.min().date()),test_end=str(t.date.max().date()),test_n=len(t))
    for name,df in [('history',d),('backtest',p),('metrics',m),('test_intervals',t)]: df.to_csv(output/f'{name}.csv',index=False,date_format='%Y-%m-%d')
    pd.DataFrame([s]).to_csv(output/'forecast.csv',index=False)
    (output/'summary.json').write_text(json.dumps(s,indent=2),encoding='utf-8')
    with sqlite3.connect(output/'hydrorisk.sqlite') as con:
        for name,df in [('history',d),('backtest',p),('metrics',m),('test_intervals',t),('forecast',pd.DataFrame([s]))]: df.to_sql(name,con,if_exists='replace',index=False)
    payload={'summary':s,'history':json.loads(d.to_json(orient='records',date_format='iso')),'test':json.loads(t.to_json(orient='records',date_format='iso')),'metrics':json.loads(m.to_json(orient='records'))}
    template=(ROOT/'docs/template.html').read_text(encoding='utf-8'); (output/'index.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload,ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')
    print(json.dumps(s,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--data',type=Path,default=ROOT/'data/inei_hydro_monthly.csv'); ap.add_argument('--output',type=Path,default=ROOT/'outputs'); args=ap.parse_args(); run(args.data,args.output)
