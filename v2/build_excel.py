from pathlib import Path
import csv, math
from artifact_tool import Workbook, SpreadsheetFile
ROOT=Path(__file__).resolve().parents[1]
w=Workbook.create()
def style(s,rows,cols):
 s.get_range_by_indexes(0,0,1,cols).format={'fill':'#173B58','font':{'bold':True,'color':'#FFFFFF'},'row_height':25,'wrap_text':True}
 s.get_range_by_indexes(0,0,rows,cols).format.column_width=19
 if rows>1:s.get_range_by_indexes(1,0,rows-1,cols).set_number_format('#,##0.00')
 s.freeze_panes.freeze_rows(1)
def load(phase,file):
 with (ROOT/'v2'/phase/(file+'.csv')).open() as f:return list(csv.reader(f))
def val(x):
 if x=='':return None
 try:return float(x)
 except ValueError:return x
s=w.worksheets.add('Inicio');s.get_range('A1:D1').merge();s.get_range('A1').values=[['HYDRORISK AI V2 | Inteligencia energética']];s.get_range('A1:D1').format={'fill':'#173B58','font':{'bold':True,'color':'#FFFFFF','size':16},'row_height':32};s.get_range('A3:B12').values=[['Capítulo','Pregunta'],['Historia','¿Cómo cambia la generación?'],['Patrones','¿Qué meses son vulnerables?'],['Riesgos','¿Qué caídas exceden la referencia?'],['Modelos','¿Cuánto mejora el pronóstico?'],['Alertas','¿Se anticipan eventos extremos?'],['Economia','¿Qué política reduce penalidades?'],['DetalleEco','Cálculo mensual reproducible'],['Fuentes','INEI/MINEM; datos 2016–2024'],['Alcance','Retrospectivo; precios hipotéticos']];s.get_range('A3:B3').format={'fill':'#0D9488','font':{'bold':True,'color':'#FFFFFF'}};s.get_range('A:A').format.column_width=24;s.get_range('B:B').format.column_width=57
for name,phase,file in [('Historia','f01','monthly'),('Patrones','f01','seasonality'),('Anual','f01','annual'),('Riesgos','f02','risk_monthly'),('Umbrales','f02','risk_sensitivity'),('Modelos','f03','forecast_metrics'),('Alertas','f03','alert_metrics')]:
 a=load(phase,file); sh=w.worksheets.add(name);sh.get_range_by_indexes(0,0,len(a),len(a[0])).values=[a[0]]+[[val(x) for x in r] for r in a[1:]];style(sh,len(a),len(a[0]));sh.tables.add(sh.get_range_by_indexes(0,0,len(a),len(a[0])),True,'T'+name)
 if name=='Patrones':
  ch=sh.charts.add('bar',{'title':'Generación mensual promedio (GWh)','has_legend':False});ch.bar_options.direction='column';sr=ch.series.add('GWh');sr.category_formula="'Patrones'!$A$2:$A$13";sr.formula="'Patrones'!$C$2:$C$13";ch.set_position('K2','S18')
 if name=='Historia':
  ch=sh.charts.add('line',sh.get_range('A1:B103'));ch.title_text='Generación mensual (GWh)';ch.set_position('L2','V20')
# economic assumptions and dynamic monthly calculation
s=w.worksheets.add('Economia');s.get_range('A1:B5').values=[['Parámetro','Valor'],['Referencia GWh',2200],['Participación',.01],['Penalidad déficit',180],['Penalidad exceso',60]];style(s,5,2);s.get_range('B2:B5').format.fill='#DCEEF9';s.get_range('B3').set_number_format('0.0%');s.get_range('A:A').format.column_width=27;s.get_range('D1:G1').values=[['Política','Déficit MWh','Exceso MWh','Penalidad PEN']];s.get_range('D1:G1').format={'fill':'#173B58','font':{'bold':True,'color':'#FFFFFF'},'row_height':25};s.get_range('D:G').format.column_width=23
raw=load('f04','economic_monthly');d=w.worksheets.add('DetalleEco');d.get_range('A1:I1').values=[['Fecha','Política','Real GWh','Pronóstico GWh','Necesario MWh','Plan MWh','Déficit MWh','Exceso MWh','Penalidad PEN']];n=len(raw);d.get_range(f'A2:D{n}').values=[[val(x) for x in r[:4]] for r in raw[1:]];style(d,n,9)
form=[]
for i in range(2,n+1):
 form.append([f'=MAX(0,Economia!$B$2-C{i})*1000*Economia!$B$3',f'=IF(B{i}="no_reserve",0,IF(B{i}="full_reserve",Economia!$B$2,MAX(0,Economia!$B$2-D{i})))*1000*Economia!$B$3',f'=MAX(0,E{i}-F{i})',f'=MAX(0,F{i}-E{i})',f'=G{i}*Economia!$B$4+H{i}*Economia!$B$5'])
d.get_range(f'E2:I{n}').formulas=form
pol=sorted(set(r[1] for r in raw[1:]));s.get_range(f'D2:D{len(pol)+1}').values=[[x] for x in pol];s.get_range(f'E2:G{len(pol)+1}').formulas=[[f'=SUMIF(DetalleEco!$B$2:$B${n},D{i},DetalleEco!${c}$2:${c}${n})' for c in 'GHI'] for i in range(2,len(pol)+2)];s.get_range('E2:G10').set_number_format('#,##0.00');s.get_range('A7:B8').values=[['Alcance','Penalidades hipotéticas'],['Periodo','Ene 2023–Jun 2024']];ch=s.charts.add('bar',{'title':'Penalidad por política (PEN)','has_legend':False});sr=ch.series.add('PEN');sr.category_formula="'Economia'!$D$2:$D$10";sr.formula="'Economia'!$G$2:$G$10";ch.set_position('D13','L30')
f=w.worksheets.add('Fuentes');f.get_range('A1:B4').values=[['Fuente','URL'],['INEI1767','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1767/libro.pdf#page=124'],['INEI1883','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1883/libro.pdf#page=126'],['INEI2023','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib2023/libro.pdf#page=124']];style(f,4,2);f.get_range('B:B').format.column_width=95
print(w.inspect({'kind':'table','range':'Economia!D1:G10','include':'values,formulas','table_max_rows':10,'table_max_cols':4}).ndjson)
print(w.inspect({'kind':'match','search_term':'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A','options':{'use_regex':True,'max_results':20}}).ndjson)
SpreadsheetFile.export_xlsx(w).save(str(ROOT/'docs/HydroRisk_V2_Excel.xlsx'))
try:w.render({'sheet_name':'Economia','range':'A1:L30','scale':1}).save(str(ROOT/'v2/f06/excel_preview.png'))
except Exception as ex:print('Preview error',ex)
