# F03 — Valor incremental y límites predictivos

## Diseño
Se conserva el motor V1 y se reejecuta el backtest expansivo. Selección 2019–2021, calibración 2022, prueba 2023–junio 2024. Para cada mes, la referencia es la mediana de los mismos meses previos (mínimo tres). Evento crítico: generación <= 85% de la referencia. No se optimizan umbrales con el test. El intervalo de Ridge se fija con residuos absolutos de 2022, radio 558.6747 GWh. No representa una probabilidad de déficit.

## Resultados
Ridge MAE 191.11 GWh frente al baseline seleccionado 312.84 GWh (38.91% menor); frente a media estacional 215.16 GWh (11.18% menor). La media estacional tiene menor RMSE (258.46 frente a 265.08). Los seis pronósticos puntuales omiten los tres meses críticos del test (junio, julio y septiembre 2023). Ridge puntual: TP=0, FP=0, FN=3, TN=15; precisión indefinida porque no emite alertas. Ridge con límite inferior: TP=3, FP=13, FN=0, TN=2; recall=100%, precisión=18.75%, tasa de falsas alarmas=86.67%. Emite 16 alertas en 18 meses. Alertar siempre obtiene 100% recall y 16.67% precisión: el intervalo apenas mejora esta referencia trivial.

## Decisión
Conservar Ridge para pronóstico general. El límite inferior sirve como señal de incertidumbre para revisión exploratoria, no como alarma operativa validada. No entrenar un clasificador supervisado con solo seis meses críticos en los 66 evaluables (uno en selección, dos en calibración, tres en test). Incorporar más historial, variables hidrológicas y datos con fecha real de disponibilidad; validar en nuevos periodos antes de decidir política de alertas. El test ya se inspeccionó durante F03; cualquier mejora posterior requiere otro conjunto independiente. Sin evidencia de ahorros ni de capacidad operativa en tiempo real.

## Reproducibilidad
Desde la raíz: `python -m v2.predictive_risk` y `python -m unittest discover -s tests -v`. Tres tablas CSV y SQLite; 33 pruebas acumuladas aprobadas. Las fechas de publicación originales no se conocen. Dashboard web y Power BI siguen siendo V1.
