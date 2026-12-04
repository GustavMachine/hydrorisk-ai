from pathlib import Path
import json,csv
from plotly.offline import get_plotlyjs
root=Path(__file__).resolve().parents[1]; o=root/'outputs'
def read(n):return list(csv.DictReader((o/(n+'.csv')).open()))
data={k:read(k) for k in ['history','backtest','test_intervals']};data['summary']=json.loads((o/'summary.json').read_text())
t=(root/'bi/preview.template.html').read_text();t=t.replace('__PLOTLY__',get_plotlyjs().replace('</script','<\\/script')).replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('</','<\\/'));(root/'docs/powerbi-preview.html').write_text(t,encoding='utf8')
