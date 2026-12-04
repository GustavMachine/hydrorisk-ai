# F01 — Análisis exploratorio reproducible

Fuente: `data/inei_hydro_monthly.csv`, 102 meses de generación hidráulica de servicio público, INEI/MINEM, enero 2016–junio 2024. Se conserva la transcripción de F00; no se cotejaron nuevamente las fuentes primarias. No se utilizan datos sintéticos.

## Hallazgos y narrativa

1. Estacionalidad: marzo promedia 2.949,44 GWh frente a septiembre 1.798,91 GWh (39,01% menos). Ocho observaciones por mes (2016–2023); excluir 2024 evita muestras desbalanceadas.
2. La producción anual subió 20,53% entre 2016 y 2023, pero cayó 8,90% entre 2021 y 2023. No extrapolar crecimiento lineal.
3. Primer semestre 2024: 17.764,2 GWh frente a 16.010,3 en 2023 (+10,95%). No comparar un año parcial con un año completo.
4. Autocorrelación Pearson a 12 meses: 0,785; a 1 mes: 0,772. Justifica evaluar rezagos y métodos estacionales, no prueba capacidad de pronóstico fuera de muestra.
5. Coeficiente de variación móvil de 12 meses: mínimo 15,43%, máximo 28,60% (abril 2024). Incluye estacionalidad y cambios de nivel; no equivale a incertidumbre predictiva ni demuestra tendencia creciente.
6. Normalizando cada mes por la media de su propio año completo, marzo alcanza 122,26% y septiembre 74,85%; la estacionalidad permanece visible al controlar el nivel anual. No implica causalidad hidrológica.

## Reproducción

Desde raíz: `python v2/eda.py`, después `python -m unittest discover -s tests -v`. CSV y SQLite en `v2/f01/`. Consultas SQL en `queries.sql`. El análisis es retrospectivo descriptivo, no se debe usar el perfil calculado con todo el historial como variable de entrenamiento sin recalcularlo únicamente con datos disponibles en cada fecha.

## Siguiente fase

F02 definirá umbrales de riesgo, episodios consecutivos y severidad. F03 evaluará valor predictivo incremental fuera de muestra. Las visualizaciones finales y Power BI se reservan para F05/F06. El motor V1 no se modifica.
