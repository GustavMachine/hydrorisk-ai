# Validación final en Power BI Desktop y Excel

Esta lista debe ejecutarse en Windows. No se ha ejecutado Power BI Desktop en el entorno de generación. No marcar como aprobado hasta comprobar cada paso.

## Power BI

1. Abrir `bi/HydroRisk.pbip`, actualizar datos y comprobar que las cinco páginas carguen sin errores.
2. Importar el tema `bi/HydroRisk.theme.json` si fuera necesario.
3. En la página de modelos, elegir prueba final 2023–junio 2024, Ridge, todos los meses. Verificar MAE 191,11 GWh, RMSE aproximadamente 265,1 GWh, WAPE 7,43 % y mejora 38,91 % frente al ingenuo estacional.
4. Cambiar el modelo a ingenuo estacional y verificar MAE 312,84 GWh en la tabla del benchmark y las predicciones correspondientes. Las tarjetas Ridge fijadas pueden permanecer sin cambio por diseño.
5. En incertidumbre, verificar 16 de 18 observaciones dentro del intervalo (88,89 %). Comprobar que el pronóstico ilustrativo corresponde a julio de 2024.
6. En riesgo, modificar precio, participación y referencia, uno a la vez. Comprobar manualmente: déficit MWh = max(0, referencia GWh − pronóstico GWh) × 1000 × participación / 100; exposición = déficit MWh × precio PEN/MWh. No son costos reales.
7. Verificar segmentadores, interacciones entre gráficos, legibilidad de etiquetas y fuente de datos. Guardar una copia como `.pbix` solo si pasa los controles.
8. Si se produce un error de apertura, registrar versión de Power BI Desktop y texto exacto. Conservar el PBIP original y reparar antes de afirmar compatibilidad.

## Excel

Abrir `docs/HydroRisk_Excel.xlsx` en Microsoft Excel. Cambiar el selector a Ridge y luego a seasonal_naive para la prueba final y comprobar los MAE anteriores. Modificar el precio de riesgo y verificar la exposición. Revisar que el gráfico y la sensibilidad se actualicen. Guardar sin sobrescribir el original hasta comprobarlo.

## Aprobación personal

Completar `INTERVIEW.md`, explicar las métricas, reproducir un cálculo de exposición y revisar el código antes de presentar el proyecto. La IA asistió el desarrollo; documentar la contribución personal real, no declarar dominio no demostrado.
