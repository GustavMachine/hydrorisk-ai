-- Comparación fuera de muestra
SELECT model, mae_gwh, rmse_gwh, wape_pct FROM forecast_metrics WHERE split='test' ORDER BY mae_gwh;
-- Matriz de confusión por método
SELECT model, method, tp, fp, fn, tn, recall, precision, false_positive_rate FROM alert_metrics WHERE split='test';
-- Meses críticos observados y pronóstico Ridge
SELECT date, actual_gwh, prediction_gwh, critical_limit_gwh, lower_gwh, point_alert, interval_alert FROM alert_monthly WHERE split='test' AND model='ridge' AND observed_critical=1 ORDER BY date;
