"""Monthly one-step-ahead forecasting, retrospective expanding-window evaluation."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODELS=('persistence','seasonal_naive','seasonal_mean','ridge','random_forest','gradient_boosting')
BASELINES=MODELS[:3]

def load_data(path):
    d=pd.read_csv(path,parse_dates=['date'])
    if not {'date','generation_gwh'}.issubset(d): raise ValueError('Missing required columns')
    if d.date.isna().any() or d.date.duplicated().any(): raise ValueError('Invalid or duplicate dates')
    d=d.sort_values('date').reset_index(drop=True)
    if len(d)<60 or not d.date.equals(pd.Series(pd.date_range(d.date.iloc[0],periods=len(d),freq='MS'),name='date')): raise ValueError('Need at least 60 uninterrupted monthly observations')
    v=pd.to_numeric(d.generation_gwh,errors='raise')
    if not np.isfinite(v).all() or (v<0).any(): raise ValueError('Generation must be finite and nonnegative')
    d['generation_gwh']=v
    return d

def features(history,month):
    h=np.asarray(history,float)
    if len(h)<12: raise ValueError('12 lags required')
    return [h[-1],h[-2],h[-3],h[-6],h[-12],h[-3:].mean(),h[-12:].mean(),np.sin(2*np.pi*month/12),np.cos(2*np.pi*month/12)]

def estimate(name,history,dates,next_date):
    h=np.asarray(history,float)
    if name=='persistence': return float(h[-1])
    if name=='seasonal_naive': return float(h[-12])
    if name=='seasonal_mean': return float(np.mean(h[-12::-12]))
    models={'ridge':lambda:make_pipeline(StandardScaler(),Ridge(alpha=10.0)), 'random_forest':lambda:RandomForestRegressor(n_estimators=100,max_depth=4,min_samples_leaf=3,random_state=42,n_jobs=1),'gradient_boosting':lambda:GradientBoostingRegressor(n_estimators=80,max_depth=2,min_samples_leaf=4,learning_rate=.04,random_state=42)}
    x=np.array([features(h[:i],dates[i].month) for i in range(12,len(h))]); y=h[12:]
    model=models[name]().fit(x,y)
    return max(0.,float(model.predict([features(h,next_date.month)])[0]))

def backtest(d):
    rows=[]; v=d.generation_gwh.to_numpy(); dates=list(d.date)
    for i in range(36,len(d)):
        split='selection' if i<len(d)-30 else 'calibration' if i<len(d)-18 else 'test'
        for name in MODELS:
            p=estimate(name,v[:i],dates[:i],dates[i])
            rows.append({'date':dates[i],'model':name,'split':split,'actual_gwh':float(v[i]),'prediction_gwh':p})
    return pd.DataFrame(rows)

def metrics(p):
    out=[]
    for (split,model),g in p.groupby(['split','model']):
        e=g.actual_gwh-g.prediction_gwh
        out.append(dict(split=split,model=model,n=len(g),mae_gwh=float(abs(e).mean()),rmse_gwh=float(np.sqrt((e**2).mean())),wape_pct=float(abs(e).sum()/g.actual_gwh.abs().sum()*100),bias_gwh=float(-e.mean())))
    return pd.DataFrame(out).sort_values(['split','mae_gwh','model'])

def interval_radius(errors,level=.8):
    a=np.sort(np.abs(np.asarray(errors,float))); k=int(np.ceil((len(a)+1)*level))
    if not 1<=k<=len(a): raise ValueError('Insufficient calibration errors')
    return float(a[k-1])

def exposure(plan_gwh,prediction_gwh,share_pct,price_pen_mwh):
    vals=np.array([plan_gwh,prediction_gwh,share_pct,price_pen_mwh],float)
    if not np.isfinite(vals).all() or (vals<0).any() or share_pct>100: raise ValueError('Invalid scenario')
    gap=max(0,plan_gwh-prediction_gwh)*1000*share_pct/100
    return gap,gap*price_pen_mwh
