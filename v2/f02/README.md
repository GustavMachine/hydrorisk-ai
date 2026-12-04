# F02 — Diagnóstico histórico de riesgo

Ejecutar desde raíz: `python v2/risk.py`, luego `python -m unittest discover -s tests -v`.

Referencia: mediana expansiva de observaciones anteriores del mismo mes, mínimo tres. No usa observación actual ni futura. Los 36 meses iniciales son calentamiento; 66 elegibles. Umbral exploratorio: desviación <= -15%; no es normativo, ni una alerta predictiva. Episodio: meses críticos consecutivos. Déficit: max(0, referencia - observado); suma solo en meses críticos para episodios.

Resultados: 6 meses críticos, 4 episodios, 2698.4 GWh de brecha hipotética frente a referencia. Mayor episodio nov–dic 2022 (1084.55 GWh); mayor desviación nov 2020 (-24.38%); mayor caída mensual jun 2023 (-27.74%). Sensibilidad: umbrales 10/15/20/25% producen 7/6/3/0 meses críticos. No hay evidencia causal ni déficit de suministro comprobado. La fecha original de publicación no se conoce; análisis retrospectivo, no operativo.

F03 deberá comparar predicción de eventos con reglas basadas exclusivamente en información disponible antes del mes objetivo. No reutilizar el test final para elegir umbrales o hiperparámetros. El motor predictivo original no se modifica. Dashboard, Excel y Power BI quedan para fases posteriores.
