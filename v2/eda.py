"""F01: descriptive analysis only; no predictive fitting. Run from any directory."""
from pathlib import Path
import json, sqlite3
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

def analyze(df):
    d=df.copy(); d['date']=pd.to_datetime(d.date); d=d.sort_values('date').reset_index(drop=True)
    assert d.date.is_unique and d.date.tolist()==list(pd.date_range(d.date.min(),d.date.max(),freq='MS'))
    assert np.isfinite(d.generation_gwh).all() and (d.generation_gwh>0).all()
    d['year']=d.date.dt.year; d['month']=d.date.dt.month
    d['yoy_pct']=d.generation_gwh.pct_change(12)*100
    d['rolling_mean_12']=d.generation_gwh.rolling(12).mean()
    d['rolling_sd_12']=d.generation_gwh.rolling(12).std(ddof=1)
    d['rolling_cv_12_pct']=100*d.rolling_sd_12/d.rolling_mean_12
    annual=d.groupby('year').generation_gwh.agg(months='count',total_gwh='sum',mean_gwh='mean').reset_index()
    annual['complete']=annual.months.eq(12)
    annual['yoy_pct']=annual.total_gwh.pct_change()*100
    annual.loc[~annual.complete,'yoy_pct']=np.nan
    full=d[d.year.isin(annual.loc[annual.complete,'year'])]
    seasonal=full.groupby('month').generation_gwh.agg(n='count',mean_gwh='mean',median_gwh='median',sd_gwh='std',min_gwh='min',max_gwh='max').reset_index()
    seasonal['cv_pct']=100*seasonal.sd_gwh/seasonal.mean_gwh
    paired=d[d.month<=6].groupby('year').generation_gwh.sum().reset_index(name='h1_gwh'); paired['yoy_pct']=paired.h1_gwh.pct_change()*100
    acf=pd.DataFrame({'lag':range(1,25),'correlation':[d.generation_gwh.autocorr(i) for i in range(1,25)]})
    # Within-year normalization removes each complete year's level, not every trend.
    f=full.copy(); f['index_pct']=100*f.generation_gwh/f.groupby('year').generation_gwh.transform('mean')
    profile=f.groupby('month').index_pct.agg(mean_index='mean',sd_index='std').reset_index()
    seasonal=seasonal.merge(profile,on='month')
    return {'monthly':d,'annual':annual,'seasonality':seasonal,'h1':paired,'acf':acf}

def main():
    tables=analyze(pd.read_csv(ROOT/'data/inei_hydro_monthly.csv')); out=ROOT/'v2/f01'; out.mkdir(exist_ok=True)
    for name,t in tables.items(): t.to_csv(out/f'{name}.csv',index=False)
    with sqlite3.connect(out/'eda.sqlite') as con:
        for name,t in tables.items(): t.to_sql(name,con,index=False,if_exists='replace')
    d=tables['monthly']; s=tables['seasonality']; a=tables['annual']; h=tables['h1']; ac=tables['acf']; lo=s.loc[s.mean_gwh.idxmin()]; hi=s.loc[s.mean_gwh.idxmax()]
    summary={'n':len(d),'mean':d.generation_gwh.mean(),'low_month':int(lo.month),'low_mean':lo.mean_gwh,'high_month':int(hi.month),'high_mean':hi.mean_gwh,'seasonal_gap_pct':100*(1-lo.mean_gwh/hi.mean_gwh),'acf12':float(ac.loc[ac.lag==12,'correlation'].iloc[0]),'acf1':float(ac.loc[ac.lag==1,'correlation'].iloc[0]),'h1_2024_yoy':float(h.iloc[-1].yoy_pct),'annual_2016_2023_pct':100*(a.loc[a.year==2023,'total_gwh'].iloc[0]/a.loc[a.year==2016,'total_gwh'].iloc[0]-1),'max_rolling_cv':float(d.rolling_cv_12_pct.max()),'max_rolling_cv_date':str(d.loc[d.rolling_cv_12_pct.idxmax(),'date'].date()),'min_rolling_cv':float(d.rolling_cv_12_pct.min())}
    (out/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
