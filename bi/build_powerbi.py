"""Build portable Power BI source project from HydroRisk exported CSVs. No Power BI installation required for generation."""
from pathlib import Path
import json, csv, uuid, math, collections, sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'; P=ROOT/'bi'; NAME='HydroRisk'; R=P/(NAME+'.Report'); S=P/(NAME+'.SemanticModel'); D=R/'definition'
BASE='https://developer.microsoft.com/json-schemas/fabric/'
def schema(p):return BASE+p+'/schema.json'
def dump(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read(n):return list(csv.DictReader((OUT/(n+'.csv')).open(encoding='utf-8')))
sumry=json.loads((OUT/'summary.json').read_text()); hist=read('history'); back=read('backtest'); ints=read('test_intervals')
models={'ridge':'Ridge','seasonal_mean':'Media estacional','random_forest':'Random Forest','gradient_boosting':'Gradient Boosting','seasonal_naive':'Ingenuo estacional','persistence':'Persistencia'}
splits={'selection':'01 Selección','calibration':'02 Calibración','test':'03 Prueba'}
months=['01 Ene','02 Feb','03 Mar','04 Abr','05 May','06 Jun','07 Jul','08 Ago','09 Sep','10 Oct','11 Nov','12 Dic']
T=[]; F={}; M=[]
def mstr(s):return '"'+str(s).replace('"','""')+'"'
def mval(v):
 if v is None:return 'null'
 if isinstance(v,str):return mstr(v)
 if isinstance(v,bool):return str(v).lower()
 return repr(v)
def table(n,cols,rows,measures=()):
 # columns: (name,type,optional format), typed M and semantic model metadata
 F[n]={}; c=[]; mts={'string':'text','double':'number','int64':'Int64.Type','boolean':'logical'}
 for col in cols:
  k,t=col[:2]; F[n][k]='Column'; x={'name':k,'dataType':t,'sourceColumn':k,'summarizeBy':'none'}
  if len(col)>2:x['formatString']=col[2]
  c.append(x)
 type_spec='type table ['+', '.join('#'+mstr(k)+' = '+('nullable '+mts[t] if t!='int64' else 'nullable number') for k,t,*_ in cols)+']'
 expr=['let','    Source = #table('+type_spec+', {']
 expr+=['        {'+', '.join(map(mval,row))+'}'+(',' if i<len(rows)-1 else '') for i,row in enumerate(rows)]
 expr+=['    }),','    Typed = Table.TransformColumnTypes(Source, {'+', '.join('{'+mstr(k)+', '+mts[t]+'}' for k,t,*_ in cols)+'}, "en-US")','in','    Typed']
 t={'name':n,'columns':c,'partitions':[{'name':n,'mode':'import','source':{'type':'m','expression':expr}}]}
 if measures:
  t['measures']=[]
  for name,dax,fmt in measures:
   assert name.casefold() not in {k.casefold() for k in F[n]}, (n,name,'duplicate column/measure name')
   F[n][name]='Measure'; M.append((n,name,dax,fmt)); t['measures'].append({'name':name,'expression':dax,'formatString':fmt})
 T.append(t)
num='double'; st='string'; integer='int64'; fmt='#,0.0'; pct='0.0%'; money='"S/ "#,0'; count='#,0'
lookup={r['date'][:7]:float(r['generation_gwh']) for r in hist}
def prior(d):return str(int(d[:4])-1)+d[4:]
cal=[(r['date'][:7],int(r['date'][:4]),months[int(r['date'][5:7])-1],int(r['date'][5:7])) for r in hist]
table('Calendario',[('Periodo',st),('Año',integer),('Mes',st),('Mes número',integer)],cal)
table('Historial',[('Periodo',st),('GWh',num,fmt),('GWh año previo',num,fmt),('Fuente',st),('Estado',st)],[(r['date'][:7],float(r['generation_gwh']),lookup.get(prior(r['date'][:7])),r['source_id'],'Provisional' if r['status']=='provisional' else 'Sin marca provisional') for r in hist],[('Generación GWh','SUM(Historial[GWh])',fmt),('Promedio mensual GWh','AVERAGE(Historial[GWh])',fmt),('Meses observados','COUNTROWS(Historial)',count),('Variación interanual','VAR P = SUM(Historial[GWh año previo]) VAR A = SUMX(FILTER(Historial, NOT ISBLANK(Historial[GWh año previo])), Historial[GWh]) RETURN DIVIDE(A-P,P)',pct),('Generación año previo GWh','SUM(Historial[GWh año previo])',fmt),('Meses provisionales','COALESCE(CALCULATE(COUNTROWS(Historial), Historial[Estado] = "Provisional"),0)',count)])
table('Modelo',[('Nombre',st),('Familia',st)],[(v,'Baseline' if k in ['seasonal_mean','seasonal_naive','persistence'] else 'ML') for k,v in models.items()])
table('Fase',[('Fase',st)],[(v,) for v in splits.values()])
# Only benchmark measures aggregate across dates, never across different models.
# Default metric context is test; when phase slicer is selected it respects the phase.
# For comparisons all models remain visible; single-model forecast card uses Ridge by default.
measures=[('MAE GWh','IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error absoluto]), CALCULATE(AVERAGE(Benchmark[Error absoluto]), Fase[Fase] = "03 Prueba")))',fmt),('RMSE GWh','IF(HASONEVALUE(Modelo[Nombre]), SQRT(IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error cuadrado]), CALCULATE(AVERAGE(Benchmark[Error cuadrado]), Fase[Fase] = "03 Prueba"))))',fmt),('WAPE','IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), DIVIDE(SUM(Benchmark[Error absoluto]), SUM(Benchmark[Real GWh])), CALCULATE(DIVIDE(SUM(Benchmark[Error absoluto]), SUM(Benchmark[Real GWh])), Fase[Fase] = "03 Prueba")))',pct),('Sesgo GWh','IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error]), CALCULATE(AVERAGE(Benchmark[Error]), Fase[Fase] = "03 Prueba")))',fmt),('MAE Ridge GWh','CALCULATE([MAE GWh], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ridge")',fmt),('MAE baseline GWh','CALCULATE([MAE GWh], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ingenuo estacional")',fmt),('Mejora Ridge','VAR B = [MAE baseline GWh] VAR R = [MAE Ridge GWh] RETURN IF(NOT ISBLANK(B) && B > 0 && NOT ISBLANK(R), 1-DIVIDE(R,B))',pct),('Real GWh seleccionado','IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Real GWh]), CALCULATE(AVERAGE(Benchmark[Real GWh]), Fase[Fase] = "03 Prueba"))',fmt),('Pronóstico GWh seleccionado','VAR N = SELECTEDVALUE(Modelo[Nombre], "Ridge") RETURN IF(ISFILTERED(Fase[Fase]), CALCULATE(AVERAGE(Benchmark[Pronóstico GWh]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N), CALCULATE(AVERAGE(Benchmark[Pronóstico GWh]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N, Fase[Fase] = "03 Prueba"))',fmt),('Error GWh seleccionado','VAR N = SELECTEDVALUE(Modelo[Nombre], "Ridge") RETURN IF(ISFILTERED(Fase[Fase]), CALCULATE(AVERAGE(Benchmark[Error]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N), CALCULATE(AVERAGE(Benchmark[Error]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N, Fase[Fase] = "03 Prueba"))',fmt),('WAPE Ridge','CALCULATE([WAPE], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ridge")',pct)]
rows=[]
for r in back:
 a,p=float(r['actual_gwh']),float(r['prediction_gwh']);e=p-a
 rows.append((r['date'][:7],models[r['model']],splits[r['split']],a,p,e,abs(e),e*e))
table('Benchmark',[('Periodo',st),('Modelo',st),('Fase',st),('Real GWh',num,fmt),('Pronóstico GWh',num,fmt),('Error',num,fmt),('Error absoluto',num,fmt),('Error cuadrado',num,fmt)],rows,measures)
rs=[]
for r in ints:
 a,p,l,u=map(float,[r['actual_gwh'],r['prediction_gwh'],r['lower_gwh'],r['upper_gwh']]);rs.append((r['date'][:7],a,p,l,u,1 if l<=a<=u else 0))
table('Intervalos',[('Periodo',st),('Real',num,fmt),('Predicción',num,fmt),('Límite inferior',num,fmt),('Límite superior',num,fmt),('Cubierto',integer)],rs,[('Cobertura observada','AVERAGE(Intervalos[Cubierto])',pct),('Observaciones test','COUNTROWS(Intervalos)',count),('Fuera del intervalo','COUNTROWS(Intervalos)-SUM(Intervalos[Cubierto])',count),('Real test GWh','AVERAGE(Intervalos[Real])',fmt),('Predicción test GWh','AVERAGE(Intervalos[Predicción])',fmt),('Inferior test GWh','AVERAGE(Intervalos[Límite inferior])',fmt),('Superior test GWh','AVERAGE(Intervalos[Límite superior])',fmt)])
# Independent scenario parameters: discrete native slicers; defaults are explicit in DAX.
table('Referencia',[('Referencia GWh',integer)],[(v,) for v in range(1000,4001,100)])
table('Precio',[('Precio PEN por MWh',integer)],[(v,) for v in range(20,501,20)])
table('Participación',[('Participación %',num,pct)],[(v/100,) for v in range(1,21)])
table('Escenario',[('Escenario',st)],[(v,) for v in ['Inferior','Central','Superior']])
table('Pronostico',[('Periodo',st),('Central',num,fmt),('Inferior',num,fmt),('Superior',num,fmt)],[(sumry['next_date'][:7],sumry['prediction_gwh'],sumry['lower_gwh'],sumry['upper_gwh'])],[('Pronóstico central GWh','MAX(Pronostico[Central])',fmt),('Pronóstico inferior GWh','MAX(Pronostico[Inferior])',fmt),('Pronóstico superior GWh','MAX(Pronostico[Superior])',fmt),('Referencia aplicada GWh','SELECTEDVALUE(Referencia[Referencia GWh],2500)',fmt),('Precio aplicado PEN MWh','SELECTEDVALUE(Precio[Precio PEN por MWh],180)',money),('Participación aplicada','SELECTEDVALUE(Participación[Participación %],0.05)',pct),('Generación escenario GWh','SWITCH(SELECTEDVALUE(Escenario[Escenario],"Central"),"Inferior",[Pronóstico inferior GWh],"Superior",[Pronóstico superior GWh],[Pronóstico central GWh])',fmt),('Déficit escenario MWh','MAX(0,[Referencia aplicada GWh]-[Generación escenario GWh])*1000*[Participación aplicada]',fmt),('Exposición escenario PEN','[Déficit escenario MWh]*[Precio aplicado PEN MWh]',money),('Exposición extremo inferior PEN','MAX(0,[Referencia aplicada GWh]-[Pronóstico inferior GWh])*1000*[Participación aplicada]*[Precio aplicado PEN MWh]',money),('Exposición extremo superior PEN','MAX(0,[Referencia aplicada GWh]-[Pronóstico superior GWh])*1000*[Participación aplicada]*[Precio aplicado PEN MWh]',money)])
table('Fuentes',[('ID',st),('Periodo',st),('Fuente primaria',st),('URL',st)],[('INEI1767','2016–2017','INEI / MINEM','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1767/libro.pdf#page=124'),('INEI1883','2018–2021','INEI / MINEM','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1883/libro.pdf#page=126'),('INEI2023','2022–2024-06','INEI / MINEM','https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib2023/libro.pdf#page=124')])
# use actual tabular column metadata for sorting and web URLs
for t in T:
 for c in t['columns']:
  if t['name']=='Calendario' and c['name']=='Mes':c['sortByColumn']='Mes número'
  if t['name']=='Fuentes' and c['name']=='URL':c['dataCategory']='WebUrl'
  if c['dataType']=='double' and c['name'] in ['Error cuadrado']:c['isHidden']=True
# V2 analytical tables, typed from the audited phase outputs.
def phase_csv(phase,name):
 return list(csv.DictReader((ROOT/'v2'/phase/(name+'.csv')).open(encoding='utf-8')))
def f(v):return float(v) if v not in ('',None) else None
season=phase_csv('f01','seasonality')
table('Patrones',[('Mes',st),('Media GWh',num),('Indice',num),('CV pct',num)],[(months[int(r['month'])-1],f(r['mean_gwh']),f(r['mean_index']),f(r['cv_pct'])) for r in season],[('Media estacional GWh','AVERAGE(Patrones[Media GWh])',fmt),('Indice estacional','AVERAGE(Patrones[Indice])',fmt),('CV estacional','AVERAGE(Patrones[CV pct])',fmt)])
risk=phase_csv('f02','risk_monthly')
table('Riesgos',[('Periodo',st),('Real',num),('Referencia',num),('Desviacion pct',num)],[(r['date'][:7],f(r['generation_gwh']),f(r['reference_gwh']),f(r['deviation_pct'])) for r in risk],[('Meses evaluables','COUNT(Riesgos[Referencia])',count),('Meses críticos','COUNTROWS(FILTER(Riesgos, NOT ISBLANK(Riesgos[Referencia]) && Riesgos[Desviacion pct] < -SELECTEDVALUE(Umbral[Porcentaje],15)))+0',count),('Brecha crítica GWh','SUMX(FILTER(Riesgos, NOT ISBLANK(Riesgos[Referencia]) && Riesgos[Desviacion pct] < -SELECTEDVALUE(Umbral[Porcentaje],15)), Riesgos[Referencia]-Riesgos[Real])+0',fmt),('Desviacion media pct','AVERAGE(Riesgos[Desviacion pct])',fmt)])
table('Umbral',[('Porcentaje',integer)],[(x,) for x in [10,15,20,25]])
a=phase_csv('f03','alert_metrics')
table('Alertas',[('Modelo',st),('Metodo',st),('TP',integer),('FP',integer),('FN',integer),('TN',integer)],[(r['model'],r['method'],int(r['tp']),int(r['fp']),int(r['fn']),int(r['tn'])) for r in a if r['split']=='test'],[('Total '+k,'SUM(Alertas['+k+'])',count) for k in ['TP','FP','FN','TN']]+[('Recall alerta','DIVIDE([Total TP],[Total TP]+[Total FN])',pct),('Precision alerta','DIVIDE([Total TP],[Total TP]+[Total FP])',pct)])
e=phase_csv('f04','economic_monthly')
table('Politicas',[('Politica',st),('Periodo',st),('Real',num),('Pronostico',num)],[(r['policy'],r['date'][:7],f(r['actual_gwh']),f(r['prediction_gwh'])) for r in e],[('Costo hipotetico PEN', 'VAR R=SELECTEDVALUE(Referencia[Referencia GWh],2200) VAR S=SELECTEDVALUE(Participación[Participación %],0.01) VAR D=SELECTEDVALUE(Precio[Precio PEN por MWh],180) VAR E=SELECTEDVALUE(Exceso[Precio exceso],60) RETURN IF(HASONEVALUE(Politicas[Politica]),SUMX(Politicas, VAR N=MAX(0,R-Politicas[Real]) VAR P=SWITCH(Politicas[Politica],"no_reserve",0,"full_reserve",R,MAX(0,R-Politicas[Pronostico])) RETURN (MAX(0,N-P)*D+MAX(0,P-N)*E)*1000*S))',money)])
table('Exceso',[('Precio exceso',integer)],[(x,) for x in range(10,251,10)])

rels=[]
for a,ac,b,bc in [('Historial','Periodo','Calendario','Periodo'),('Benchmark','Periodo','Calendario','Periodo'),('Benchmark','Modelo','Modelo','Nombre'),('Benchmark','Fase','Fase','Fase'),('Intervalos','Periodo','Calendario','Periodo'),('Historial','Fuente','Fuentes','ID'),('Riesgos','Periodo','Calendario','Periodo'),('Politicas','Periodo','Calendario','Periodo')]:
 rels.append({'name':str(uuid.uuid5(uuid.NAMESPACE_URL,f'hydrorisk/{a}/{b}')),'fromTable':a,'fromColumn':ac,'toTable':b,'toColumn':bc,'crossFilteringBehavior':'oneDirection'})
model={'name':'HydroRisk','compatibilityLevel':1567,'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':T,'relationships':rels,'annotations':[{'name':'PBI_QueryOrder','value':json.dumps([t['name'] for t in T],ensure_ascii=False)},{'name':'PBI_TimeIntelligenceEnabled','value':'0'}]}}
dump(S/'model.bim',model);dump(S/'definition.pbism',{'$schema':schema('item/semanticModel/definitionProperties/1.0.0'),'version':'4.0','settings':{}})
dump(P/(NAME+'.pbip'),{'$schema':schema('pbip/pbipProperties/1.0.0'),'version':'1.0','artifacts':[{'report':{'path':NAME+'.Report'}}],'settings':{'enableAutoRecovery':True}})
dump(R/'definition.pbir',{'$schema':schema('item/report/definitionProperties/2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../'+NAME+'.SemanticModel'}}})
for path,typ in [(S,'SemanticModel'),(R,'Report')]:dump(path/'.platform',{'$schema':schema('gitIntegration/platformProperties/2.0.0'),'metadata':{'type':typ,'displayName':NAME},'config':{'version':'2.0','logicalId':str(uuid.uuid5(uuid.NAMESPACE_URL,'hydrorisk/'+typ))}})
dump(D/'version.json',{'$schema':schema('item/report/definition/versionMetadata/1.0.0'),'version':'2.0.0'})
# Custom theme can also be imported manually if the native build's theme version differs.
theme={'name':'HydroRisk | Slate & Teal','dataColors':['#087F8C','#163B5B','#D68C35','#617B94','#976DB6','#A5AFB7'],'background':'#F3F6FA','foreground':'#172B43','tableAccent':'#087F8C','good':'#087F8C','neutral':'#D68C35','bad':'#B44549','textClasses':{'callout':{'fontSize':29,'fontFace':'Segoe UI Semibold','color':'#12334F'},'title':{'fontSize':13,'fontFace':'Segoe UI Semibold','color':'#12334F'},'label':{'fontSize':10,'fontFace':'Segoe UI','color':'#526A7D'}}}
dump(P/'HydroRisk.theme.json',theme)
# base theme name is a Desktop built-in; custom theme file supplied independently.
dump(D/'report.json',{'$schema':schema('item/report/definition/report/1.0.0'),'themeCollection':{'baseTheme':{'name':'CY24SU06','reportVersionAtImport':'5.55','type':'SharedResources'}},'settings':{'defaultDrillFilterOtherVisuals':True}})
# Query helpers
V=[]; pages=[]; names=set()
def proj(t,k):
 typ=F[t][k];return {'field':{typ:{'Expression':{'SourceRef':{'Entity':t}},'Property':k}},'queryRef':t+'.'+k,'nativeQueryRef':k,'active':True}
def literal(v):
 if isinstance(v,bool):s=str(v).lower()
 elif isinstance(v,(int,float)):s=str(v)+'D'
 else:s="'"+v.replace("'","''")+"'"
 return {'expr':{'Literal':{'Value':s}}}
def color(c):return {'solid':{'color':literal(c)}}
def page(id,title):
 pages.append(id);dump(D/'pages'/id/'page.json',{'$schema':schema('item/report/definition/page/1.0.0'),'name':id,'displayName':title,'displayOption':'FitToPage','height':800,'width':1440})
 return id
def visual(pg,id,kind,title,x,y,w,h,roles,sort=None,subtitle=None):
 assert x>=0 and y>=0 and x+w<=1440 and y+h<=800
 assert (pg,id) not in names;names.add((pg,id));i=len(V);V.append((pg,id,kind,title,x,y,w,h,roles))
 q={'queryState':{role:{'projections':[proj(*f) for f in fields]} for role,fields in roles.items()}}
 if sort:
  t,k,direction=sort;q['sortDefinition']={'sort':[{'field':proj(t,k)['field'],'direction':direction}]}
 title_props={'show':literal(True),'text':literal(title),'fontColor':color('#173B58'),'fontSize':literal(13),'alignment':literal('left')}
 v={'visualType':kind,'query':q,'visualContainerObjects':{'title':[{'properties':title_props}]},'drillFilterOtherVisuals':True}
 dump(D/'pages'/pg/'visuals'/id/'visual.json',{'$schema':schema('item/report/definition/visualContainer/2.0.0'),'name':id,'position':{'x':x,'y':y,'z':i,'height':h,'width':w,'tabOrder':i},'visual':v})
def card(pg,id,title,x,y,w,h,t,k):visual(pg,id,'card',title,x,y,w,h,{'Values':[(t,k)]})
def slicer(pg,id,title,x,y,w,h,t,k):visual(pg,id,'slicer',title,x,y,w,h,{'Values':[(t,k)]})
def chart(pg,id,kind,title,x,y,w,h,cat,ys,sort=None,series=None):
 roles={'Category':[cat],'Y':ys}
 if series:roles['Series']=[series]
 visual(pg,id,kind,title,x,y,w,h,roles,sort)
def gridtable(pg,id,title,x,y,w,h,fields):visual(pg,id,'tableEx',title,x,y,w,h,{'Values':fields})
def cards(pg,items,y=115):
 for i,(title,t,k) in enumerate(items):card(pg,'kpi'+str(i),title,24+i*354,y,330,105,t,k)
# Four analytical views. Filter panel is intentionally explicit rather than forcing native bookmarks.
p=page('historico','01 | Generación histórica · Perú')
slicer(p,'year','Filtrar año',24,16,340,85,'Calendario','Año');slicer(p,'month','Filtrar mes',380,16,340,85,'Calendario','Mes');slicer(p,'status','Estado de la cifra',736,16,330,85,'Historial','Estado');slicer(p,'source','Edición de fuente',1082,16,334,85,'Fuentes','ID')
cards(p,[('Generación acumulada (GWh)','Historial','Generación GWh'),('Promedio mensual (GWh)','Historial','Promedio mensual GWh'),('Variación interanual comparable','Historial','Variación interanual'),('Observaciones mensuales','Historial','Meses observados')])
chart(p,'trend','lineChart','Generación histórica | GWh',24,236,916,300,('Calendario','Periodo'),[('Historial','Generación GWh'),('Historial','Generación año previo GWh')],('Calendario','Periodo','Ascending'))
chart(p,'season','clusteredColumnChart','Perfil estacional | promedio mensual',956,236,460,300,('Calendario','Mes'),[('Historial','Promedio mensual GWh')],('Calendario','Mes','Ascending'))
chart(p,'annual','clusteredColumnChart','Generación por año (2024 parcial)',24,552,640,224,('Calendario','Año'),[('Historial','Generación GWh')],('Calendario','Año','Ascending'))
gridtable(p,'detail','Detalle mensual y origen de datos',680,552,736,224,[('Calendario','Periodo'),('Historial','Generación GWh'),('Historial','Variación interanual'),('Historial','Fuente'),('Historial','Estado')])
p=page('benchmark','02 | Machine Learning · Benchmark')
slicer(p,'phase','Fase (sin selección = prueba)',24,16,340,85,'Fase','Fase');slicer(p,'model','Modelo (serie por defecto: Ridge)',380,16,340,85,'Modelo','Nombre');slicer(p,'year','Año de objetivo',736,16,330,85,'Calendario','Año');slicer(p,'month','Mes de objetivo',1082,16,334,85,'Calendario','Mes')
cards(p,[('MAE Ridge (GWh)','Benchmark','MAE Ridge GWh'),('MAE ingenuo estacional (GWh)','Benchmark','MAE baseline GWh'),('Mejora Ridge vs baseline','Benchmark','Mejora Ridge'),('WAPE Ridge','Benchmark','WAPE Ridge')])
chart(p,'actual','lineChart','Real vs pronóstico | modelo seleccionado',24,236,880,290,('Calendario','Periodo'),[('Benchmark','Real GWh seleccionado'),('Benchmark','Pronóstico GWh seleccionado')],('Calendario','Periodo','Ascending'))
chart(p,'rank','clusteredBarChart','MAE por modelo | menor es mejor',920,236,496,290,('Modelo','Nombre'),[('Benchmark','MAE GWh')],('Benchmark','MAE GWh','Ascending'))
chart(p,'resid','clusteredColumnChart','Residuo (pronóstico − real) | GWh',24,542,720,234,('Calendario','Periodo'),[('Benchmark','Error GWh seleccionado')],('Calendario','Periodo','Ascending'))
gridtable(p,'score','Métricas recalculadas con filtros',760,542,656,234,[('Modelo','Nombre'),('Benchmark','MAE GWh'),('Benchmark','RMSE GWh'),('Benchmark','WAPE'),('Benchmark','Sesgo GWh')])
p=page('incertidumbre','03 | Incertidumbre · Prueba final')
slicer(p,'year','Año de prueba (2023–2024)',24,16,340,85,'Calendario','Año');slicer(p,'month','Mes de prueba',380,16,340,85,'Calendario','Mes')
cards(p,[('Cobertura empírica (nominal 80%)','Intervalos','Cobertura observada'),('Observaciones en prueba','Intervalos','Observaciones test'),('Fuera del intervalo','Intervalos','Fuera del intervalo'),('Predicción media (GWh)','Intervalos','Predicción test GWh')])
chart(p,'band','lineChart','Ridge: real, predicción y límites empíricos | GWh',24,236,1392,320,('Intervalos','Periodo'),[('Intervalos','Real test GWh'),('Intervalos','Predicción test GWh'),('Intervalos','Inferior test GWh'),('Intervalos','Superior test GWh')],('Intervalos','Periodo','Ascending'))
gridtable(p,'audit','Observaciones de prueba | calibración previa 2022, sin garantía futura',24,572,1392,204,[('Intervalos','Periodo'),('Intervalos','Real'),('Intervalos','Predicción'),('Intervalos','Límite inferior'),('Intervalos','Límite superior'),('Intervalos','Cubierto')])
p=page('riesgo','04 | Escenarios económicos · Julio 2024')
slicer(p,'reference','Referencia hipotética (GWh)',24,16,340,85,'Referencia','Referencia GWh');slicer(p,'price','Precio supuesto (PEN/MWh)',380,16,340,85,'Precio','Precio PEN por MWh');slicer(p,'share','Participación hipotética (elegir una)',736,16,330,85,'Participación','Participación %');slicer(p,'case','Escenario (elegir uno)',1082,16,334,85,'Escenario','Escenario')
cards(p,[('Generación escenario (GWh)','Pronostico','Generación escenario GWh'),('Déficit atribuido (MWh)','Pronostico','Déficit escenario MWh'),('Exposición hipotética (PEN)','Pronostico','Exposición escenario PEN'),('Extremo inferior: exposición','Pronostico','Exposición extremo inferior PEN')])
chart(p,'compare','clusteredColumnChart','Exposición por escenario | PEN (no es costo contractual)',24,236,916,330,('Escenario','Escenario'),[('Pronostico','Exposición escenario PEN')])
# show actual parameters in cards to make fallbacks transparent
card(p,'refactual','Referencia aplicada (GWh)',956,236,460,100,'Pronostico','Referencia aplicada GWh');card(p,'priceactual','Precio aplicado (PEN/MWh)',956,352,460,100,'Pronostico','Precio aplicado PEN MWh');card(p,'shareactual','Participación aplicada',956,468,460,100,'Pronostico','Participación aplicada')
gridtable(p,'forecast','Pronóstico retrospectivo (julio 2024), no actual ni de Volcan',24,582,1392,194,[('Pronostico','Periodo'),('Pronostico','Pronóstico inferior GWh'),('Pronostico','Pronóstico central GWh'),('Pronostico','Pronóstico superior GWh'),('Pronostico','Exposición extremo superior PEN')])
p=page('datos','05 | Calidad y trazabilidad')
slicer(p,'source','Fuente documental',24,16,340,85,'Fuentes','ID');slicer(p,'year','Año',380,16,340,85,'Calendario','Año');slicer(p,'status','Marca de provisionalidad',736,16,330,85,'Historial','Estado')
cards(p,[('Registros de generación','Historial','Meses observados'),('Registros provisionales','Historial','Meses provisionales'),('Generación GWh','Historial','Generación GWh'),('Promedio mensual','Historial','Promedio mensual GWh')])
chart(p,'sources','clusteredColumnChart','Registros según publicación de origen',24,236,620,290,('Fuentes','ID'),[('Historial','Meses observados')])
gridtable(p,'provenance','Documentos oficiales | INEI / MINEM',660,236,756,290,[('Fuentes','ID'),('Fuentes','Periodo'),('Fuentes','Fuente primaria'),('Fuentes','URL')])
gridtable(p,'rows','Detalle auditable de la serie (no incluye autoproductores)',24,542,1392,234,[('Calendario','Periodo'),('Historial','Generación GWh'),('Historial','Fuente'),('Historial','Estado')])
p=page('patrones','02 | Patrones históricos · años completos')
chart(p,'season','clusteredColumnChart','Media mensual 2016–2023',24,24,680,340,('Patrones','Mes'),[('Patrones','Media estacional GWh')],('Patrones','Mes','Ascending'))
chart(p,'index','lineChart','Índice estacional (100 = media anual)',720,24,696,340,('Patrones','Mes'),[('Patrones','Indice estacional')],('Patrones','Mes','Ascending'))
gridtable(p,'details','Estadística descriptiva',24,384,1392,392,[('Patrones','Mes'),('Patrones','Media estacional GWh'),('Patrones','Indice estacional'),('Patrones','CV estacional')])
p=page('diagnostico','03 | Diagnóstico · referencia histórica causal')
slicer(p,'threshold','Umbral de caída (%)',24,16,340,85,'Umbral','Porcentaje');slicer(p,'year','Año',380,16,340,85,'Calendario','Año')
cards(p,[('Meses evaluables','Riesgos','Meses evaluables'),('Meses críticos','Riesgos','Meses críticos'),('Brecha crítica GWh','Riesgos','Brecha crítica GWh')])
chart(p,'dev','clusteredColumnChart','Desviación respecto al mes comparable (%)',24,236,1392,300,('Riesgos','Periodo'),[('Riesgos','Desviacion media pct')],('Riesgos','Periodo','Ascending'))
gridtable(p,'detail','Referencia y observación',24,552,1392,224,[('Riesgos','Periodo'),('Riesgos','Real'),('Riesgos','Referencia'),('Riesgos','Desviacion pct')])
p=page('alertas','06 | Alertas · test retrospectivo')
gridtable(p,'matrix','Matriz por modelo y método (15%)',24,24,1392,360,[('Alertas','Modelo'),('Alertas','Metodo'),('Alertas','Total TP'),('Alertas','Total FP'),('Alertas','Total FN'),('Alertas','Total TN'),('Alertas','Recall alerta'),('Alertas','Precision alerta')])
chart(p,'false','clusteredColumnChart','Falsas alertas por modelo y método',24,404,1392,372,('Alertas','Modelo'),[('Alertas','Total FP')],series=('Alertas','Metodo'))
p=page('politicas','07 | Políticas de planificación · costos hipotéticos')
slicer(p,'reference','Referencia GWh',24,16,340,85,'Referencia','Referencia GWh');slicer(p,'price','Penalidad déficit',380,16,340,85,'Precio','Precio PEN por MWh');slicer(p,'share','Participación',736,16,330,85,'Participación','Participación %');slicer(p,'excess','Penalidad exceso',1082,16,334,85,'Exceso','Precio exceso')
chart(p,'cost','clusteredBarChart','Costo acumulado hipotético por política',24,120,1392,400,('Politicas','Politica'),[('Politicas','Costo hipotetico PEN')],('Politicas','Costo hipotetico PEN','Ascending'))
gridtable(p,'costtable','Comparación económica',24,536,1392,240,[('Politicas','Politica'),('Politicas','Costo hipotetico PEN')])
pages[:]=['historico','patrones','diagnostico','benchmark','incertidumbre','alertas','politicas','riesgo','datos']
for pid,title in [('benchmark','04 | Pronósticos y Machine Learning'),('incertidumbre','05 | Incertidumbre predictiva'),('riesgo','08 | Escenario retrospectivo julio 2024'),('datos','09 | Calidad y trazabilidad')]:
 path=D/'pages'/pid/'page.json'; obj=json.loads(path.read_text());obj['displayName']=title;dump(path,obj)

dump(D/'pages'/'pages.json',{'$schema':schema('item/report/definition/pagesMetadata/1.0.0'),'pageOrder':pages,'activePageName':pages[0]})
# internal structural QA: bounds, no overlaps, all projection references, table row counts.
for i,a in enumerate(V):
 for b in V[i+1:]:
  if a[0]==b[0]:
   ax,ay,aw,ah=a[4:8];bx,by,bw,bh=b[4:8]
   assert not (ax<bx+bw and bx<ax+aw and ay<by+bh and by<ay+ah),(a[:2],b[:2])
for r in rels: assert F[r['fromTable']][r['fromColumn']]=='Column' and F[r['toTable']][r['toColumn']]=='Column'
assert len(hist)==sumry['observations'] and len(ints)==sumry['test_n']
assert len({(r['date'],r['model']) for r in back})==len(back)
assert math.isclose(sum(abs(float(r['actual_gwh'])-float(r['prediction_gwh'])) for r in ints)/len(ints),sumry['test_mae_gwh'])
qa={'pages':len(pages),'visuals':len(V),'tables':len(T),'measures':len(M),'relationships':len(rels),'history_rows':len(hist),'benchmark_rows':len(back),'test_rows':len(ints),'checks':['Unique visual IDs','Visual bounds and non-overlap','Projection table/column/measure existence','Relationship endpoints','History and test row counts','Unique benchmark month/model pairs','Test MAE reconciled with original output'],'not_verified':['Microsoft JSON schema validation (CLI unavailable offline)','Power BI Desktop open/refresh/render','DAX runtime execution','Power BI service deployment']}
dump(P/'qa.json',qa)
(P/'MEASURES.md').write_text('# DAX measures\n\n'+''.join(f'## {t} — {n}\n\n```dax\n{n} = {d}\n```\n\n' for t,n,d,_ in M),encoding='utf-8')
print(json.dumps(qa,indent=2))
