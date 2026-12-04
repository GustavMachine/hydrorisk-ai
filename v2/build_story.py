from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
FILES={'monthly':'v2/f01/monthly.csv','annual':'v2/f01/annual.csv','h1':'v2/f01/h1.csv','seasonality':'v2/f01/seasonality.csv','risk':'v2/f02/risk_monthly.csv','riskSensitivity':'v2/f02/risk_sensitivity.csv','metrics':'v2/f03/forecast_metrics.csv','backtest':'outputs/backtest.csv','alertMetrics':'v2/f03/alert_metrics.csv','alertMonthly':'v2/f03/alert_monthly.csv','econMonthly':'v2/f04/economic_monthly.csv','econPolicies':'v2/f04/economic_policies.csv'}
def build():
    d={k:json.loads(pd.read_csv(ROOT/v).to_json(orient='records',double_precision=15)) for k,v in FILES.items()}
    d['eda']=json.loads((ROOT/'v2/f01/summary.json').read_text())
    data=json.dumps(d,ensure_ascii=False,allow_nan=False).replace('<','\\u003c')
    html=(ROOT/'v2/f05/template.html').read_text().replace('__DATA__',data)
    (ROOT/'docs/index.html').write_text(html)
    (ROOT/'outputs/story.html').write_text(html)
if __name__=='__main__': build()
