# F06 — Excel y Power BI V2
- Excel: 11 hojas, datos originales F01–F04, tres gráficos y simulador con cuatro entradas y 162 filas de cálculo mensual. Fórmulas inspeccionadas sin errores detectados; los nueve costos coinciden con el CSV económico al escenario base (redondeo numérico).
- Power BI: 9 páginas, 73 visuales, 18 tablas, 49 medidas, 8 relaciones. QA estructural en bi/qa.json. No se ejecutó Power BI Desktop, DAX ni Microsoft schema validation.
- 42 pruebas Python acumuladas aprobadas.
- Regenerar con `python v2/build_excel.py` (requiere artifact_tool) y `python bi/build_powerbi.py`.
- El Excel V1 se conserva; usar docs/HydroRisk_V2_Excel.xlsx para V2. Los datos y pronósticos siguen siendo retrospectivos; no se verificaron nuevamente contra INEI.
