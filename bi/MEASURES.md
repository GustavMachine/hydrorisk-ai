# DAX measures

## Historial — Generación GWh

```dax
Generación GWh = SUM(Historial[GWh])
```

## Historial — Promedio mensual GWh

```dax
Promedio mensual GWh = AVERAGE(Historial[GWh])
```

## Historial — Meses observados

```dax
Meses observados = COUNTROWS(Historial)
```

## Historial — Variación interanual

```dax
Variación interanual = VAR P = SUM(Historial[GWh año previo]) VAR A = SUMX(FILTER(Historial, NOT ISBLANK(Historial[GWh año previo])), Historial[GWh]) RETURN DIVIDE(A-P,P)
```

## Historial — Generación año previo GWh

```dax
Generación año previo GWh = SUM(Historial[GWh año previo])
```

## Historial — Meses provisionales

```dax
Meses provisionales = COALESCE(CALCULATE(COUNTROWS(Historial), Historial[Estado] = "Provisional"),0)
```

## Benchmark — MAE GWh

```dax
MAE GWh = IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error absoluto]), CALCULATE(AVERAGE(Benchmark[Error absoluto]), Fase[Fase] = "03 Prueba")))
```

## Benchmark — RMSE GWh

```dax
RMSE GWh = IF(HASONEVALUE(Modelo[Nombre]), SQRT(IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error cuadrado]), CALCULATE(AVERAGE(Benchmark[Error cuadrado]), Fase[Fase] = "03 Prueba"))))
```

## Benchmark — WAPE

```dax
WAPE = IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), DIVIDE(SUM(Benchmark[Error absoluto]), SUM(Benchmark[Real GWh])), CALCULATE(DIVIDE(SUM(Benchmark[Error absoluto]), SUM(Benchmark[Real GWh])), Fase[Fase] = "03 Prueba")))
```

## Benchmark — Sesgo GWh

```dax
Sesgo GWh = IF(HASONEVALUE(Modelo[Nombre]), IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Error]), CALCULATE(AVERAGE(Benchmark[Error]), Fase[Fase] = "03 Prueba")))
```

## Benchmark — MAE Ridge GWh

```dax
MAE Ridge GWh = CALCULATE([MAE GWh], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ridge")
```

## Benchmark — MAE baseline GWh

```dax
MAE baseline GWh = CALCULATE([MAE GWh], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ingenuo estacional")
```

## Benchmark — Mejora Ridge

```dax
Mejora Ridge = VAR B = [MAE baseline GWh] VAR R = [MAE Ridge GWh] RETURN IF(NOT ISBLANK(B) && B > 0 && NOT ISBLANK(R), 1-DIVIDE(R,B))
```

## Benchmark — Real GWh seleccionado

```dax
Real GWh seleccionado = IF(ISFILTERED(Fase[Fase]), AVERAGE(Benchmark[Real GWh]), CALCULATE(AVERAGE(Benchmark[Real GWh]), Fase[Fase] = "03 Prueba"))
```

## Benchmark — Pronóstico GWh seleccionado

```dax
Pronóstico GWh seleccionado = VAR N = SELECTEDVALUE(Modelo[Nombre], "Ridge") RETURN IF(ISFILTERED(Fase[Fase]), CALCULATE(AVERAGE(Benchmark[Pronóstico GWh]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N), CALCULATE(AVERAGE(Benchmark[Pronóstico GWh]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N, Fase[Fase] = "03 Prueba"))
```

## Benchmark — Error GWh seleccionado

```dax
Error GWh seleccionado = VAR N = SELECTEDVALUE(Modelo[Nombre], "Ridge") RETURN IF(ISFILTERED(Fase[Fase]), CALCULATE(AVERAGE(Benchmark[Error]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N), CALCULATE(AVERAGE(Benchmark[Error]), REMOVEFILTERS(Modelo), Modelo[Nombre] = N, Fase[Fase] = "03 Prueba"))
```

## Benchmark — WAPE Ridge

```dax
WAPE Ridge = CALCULATE([WAPE], REMOVEFILTERS(Modelo), Modelo[Nombre] = "Ridge")
```

## Intervalos — Cobertura observada

```dax
Cobertura observada = AVERAGE(Intervalos[Cubierto])
```

## Intervalos — Observaciones test

```dax
Observaciones test = COUNTROWS(Intervalos)
```

## Intervalos — Fuera del intervalo

```dax
Fuera del intervalo = COUNTROWS(Intervalos)-SUM(Intervalos[Cubierto])
```

## Intervalos — Real test GWh

```dax
Real test GWh = AVERAGE(Intervalos[Real])
```

## Intervalos — Predicción test GWh

```dax
Predicción test GWh = AVERAGE(Intervalos[Predicción])
```

## Intervalos — Inferior test GWh

```dax
Inferior test GWh = AVERAGE(Intervalos[Límite inferior])
```

## Intervalos — Superior test GWh

```dax
Superior test GWh = AVERAGE(Intervalos[Límite superior])
```

## Pronostico — Pronóstico central GWh

```dax
Pronóstico central GWh = MAX(Pronostico[Central])
```

## Pronostico — Pronóstico inferior GWh

```dax
Pronóstico inferior GWh = MAX(Pronostico[Inferior])
```

## Pronostico — Pronóstico superior GWh

```dax
Pronóstico superior GWh = MAX(Pronostico[Superior])
```

## Pronostico — Referencia aplicada GWh

```dax
Referencia aplicada GWh = SELECTEDVALUE(Referencia[Referencia GWh],2500)
```

## Pronostico — Precio aplicado PEN MWh

```dax
Precio aplicado PEN MWh = SELECTEDVALUE(Precio[Precio PEN por MWh],180)
```

## Pronostico — Participación aplicada

```dax
Participación aplicada = SELECTEDVALUE(Participación[Participación %],0.05)
```

## Pronostico — Generación escenario GWh

```dax
Generación escenario GWh = SWITCH(SELECTEDVALUE(Escenario[Escenario],"Central"),"Inferior",[Pronóstico inferior GWh],"Superior",[Pronóstico superior GWh],[Pronóstico central GWh])
```

## Pronostico — Déficit escenario MWh

```dax
Déficit escenario MWh = MAX(0,[Referencia aplicada GWh]-[Generación escenario GWh])*1000*[Participación aplicada]
```

## Pronostico — Exposición escenario PEN

```dax
Exposición escenario PEN = [Déficit escenario MWh]*[Precio aplicado PEN MWh]
```

## Pronostico — Exposición extremo inferior PEN

```dax
Exposición extremo inferior PEN = MAX(0,[Referencia aplicada GWh]-[Pronóstico inferior GWh])*1000*[Participación aplicada]*[Precio aplicado PEN MWh]
```

## Pronostico — Exposición extremo superior PEN

```dax
Exposición extremo superior PEN = MAX(0,[Referencia aplicada GWh]-[Pronóstico superior GWh])*1000*[Participación aplicada]*[Precio aplicado PEN MWh]
```

## Patrones — Media estacional GWh

```dax
Media estacional GWh = AVERAGE(Patrones[Media GWh])
```

## Patrones — Indice estacional

```dax
Indice estacional = AVERAGE(Patrones[Indice])
```

## Patrones — CV estacional

```dax
CV estacional = AVERAGE(Patrones[CV pct])
```

## Riesgos — Meses evaluables

```dax
Meses evaluables = COUNT(Riesgos[Referencia])
```

## Riesgos — Meses críticos

```dax
Meses críticos = COUNTROWS(FILTER(Riesgos, NOT ISBLANK(Riesgos[Referencia]) && Riesgos[Desviacion pct] < -SELECTEDVALUE(Umbral[Porcentaje],15)))+0
```

## Riesgos — Brecha crítica GWh

```dax
Brecha crítica GWh = SUMX(FILTER(Riesgos, NOT ISBLANK(Riesgos[Referencia]) && Riesgos[Desviacion pct] < -SELECTEDVALUE(Umbral[Porcentaje],15)), Riesgos[Referencia]-Riesgos[Real])+0
```

## Riesgos — Desviacion media pct

```dax
Desviacion media pct = AVERAGE(Riesgos[Desviacion pct])
```

## Alertas — Total TP

```dax
Total TP = SUM(Alertas[TP])
```

## Alertas — Total FP

```dax
Total FP = SUM(Alertas[FP])
```

## Alertas — Total FN

```dax
Total FN = SUM(Alertas[FN])
```

## Alertas — Total TN

```dax
Total TN = SUM(Alertas[TN])
```

## Alertas — Recall alerta

```dax
Recall alerta = DIVIDE([Total TP],[Total TP]+[Total FN])
```

## Alertas — Precision alerta

```dax
Precision alerta = DIVIDE([Total TP],[Total TP]+[Total FP])
```

## Politicas — Costo hipotetico PEN

```dax
Costo hipotetico PEN = VAR R=SELECTEDVALUE(Referencia[Referencia GWh],2200) VAR S=SELECTEDVALUE(Participación[Participación %],0.01) VAR D=SELECTEDVALUE(Precio[Precio PEN por MWh],180) VAR E=SELECTEDVALUE(Exceso[Precio exceso],60) RETURN IF(HASONEVALUE(Politicas[Politica]),SUMX(Politicas, VAR N=MAX(0,R-Politicas[Real]) VAR P=SWITCH(Politicas[Politica],"no_reserve",0,"full_reserve",R,MAX(0,R-Politicas[Pronostico])) RETURN (MAX(0,N-P)*D+MAX(0,P-N)*E)*1000*S))
```

