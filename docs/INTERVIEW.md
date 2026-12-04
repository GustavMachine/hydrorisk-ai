# Defensa técnica — HydroRisk AI

## Pitch de 60–90 segundos
La generación hidroeléctrica cambia mes a mes y puede afectar la planificación energética. Estudié si un modelo de pronóstico mensual puede superar una referencia estacional usando cifras oficiales peruanas. La serie de INEI/MINEM tiene 102 meses. Comparé seis modelos con ventana expansiva, separando selección, calibración y prueba. Ridge alcanzó un MAE de 191,11 GWh frente a 312,84 GWh del baseline elegido antes del test. La reducción es del 38,91% en 18 meses de prueba retrospectiva. El sistema exporta indicadores a Excel y Power BI y permite evaluar escenarios económicos hipotéticos; no estima costos reales de una minera. El siguiente paso sería incorporar datos por central y precios reales con sus fechas de disponibilidad.

## Prueba de dominio (responder sin ayuda)
1. ¿Por qué no dividir aleatoriamente los datos? Explicar fuga temporal y ventana expansiva.
2. ¿Cómo se calculan MAE, RMSE, WAPE y sesgo? Reproducir un ejemplo manual.
3. ¿Por qué Ridge puede superar modelos de árboles? Discutir tamaño muestral, regularización y sesgo-varianza; no afirmar causalidad demostrada.
4. ¿Cuál es el baseline seleccionado y cuándo se eligió? Distinguir selección de test.
5. ¿Por qué 38,91% no significa reducción de costos? Distinguir error estadístico de beneficio económico.
6. ¿Cómo se obtuvo el intervalo? Explicar residuos de calibración, cobertura 16/18 y dependencia temporal.
7. ¿Por qué un pronóstico de julio 2024 no es vigente? Explicar corte, revisión y disponibilidad de observaciones.
8. ¿Cómo se calcula la exposición? Demostrar GWh a MWh, participación y precio; identificar supuestos.
9. En Excel, cambiar modelo y partición; reproducir MAE con SUMIFS y COUNTIFS. Cambiar escenario y explicar la matriz de sensibilidad.
10. En Power BI, explicar las relaciones, una transformación M y una medida DAX; verificar resultados en Desktop.

## Demostración reproducible
- Abrir docs/powerbi-preview.html. Comparar modelos en test y navegar al riesgo económico.
- Cambiar la selección de precio y escenario. Explicar por qué son supuestos.
- Abrir docs/HydroRisk_Excel.xlsx; cambiar modelo a seasonal_naive y comprobar MAE 312,84 GWh.
- Ejecutar `python -m unittest discover -s tests -v` y explicar una prueba.
- Mostrar data/SOURCES.md y explicar alcance de la serie.

## Criterio de aprobación
Responder al menos 8/10 preguntas con precisión, reproducir dos cálculos, realizar la demo sin errores y explicar las limitaciones. Verificar Power BI en Desktop antes de declararlo validado. El texto del pitch es una guía: adaptar a lo que personalmente se haya estudiado, verificado y desarrollado con asistencia de IA.
