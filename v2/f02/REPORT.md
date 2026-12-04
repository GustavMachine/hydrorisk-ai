# F02 — Diagnóstico histórico de riesgos

Datos: misma serie mensual INEI/MINEM de F00/F01; sin nueva transcripción. Referencia: mediana expansiva de observaciones del mismo mes calendario estrictamente anteriores, mínimo tres años. Alerta: generación < 85% de referencia. Umbral exploratorio elegido para ilustrar severidad, no estándar oficial ni optimizado para predicción. Brecha = max(0, referencia − generación); los episodios agrupan alertas consecutivas. Los primeros 36 meses no son evaluables. Los datos pueden haber sido revisados; no se conoce su disponibilidad original en tiempo real.

## Resultados
- 66 meses evaluables, 6 alertas (9,09%), 4 episodios, máximo 2 meses consecutivos.
- Brecha acumulada únicamente en alertas: 2.698,40 GWh. No equivale a pérdida económica o demanda no atendida.
- Noviembre 2020: peor razón generación/referencia (75,62%).
- Noviembre–diciembre 2022: mayor brecha de episodio (1.084,55 GWh).
- 2023: 3/12 meses críticos; 2024 parcial: 0/6.
- Sensibilidad: umbrales 75%, 80%, 85%, 90% dan 0, 3, 6, 7 alertas respectivamente. No elegir retrospectivamente el mejor umbral para evaluar ML.

## Puente hacia F03
La regla describe alertas una vez conocida la generación; no pronostica. Evaluar predicciones de alerta a un mes con referencia disponible antes del objetivo, mismo umbral y mismo conjunto temporal para todos los modelos; informar precisión, recall, falsas alarmas y tamaño muestral. No inferir causas hidrológicas sin variables externas. Mantener test intacto y reconocer que el análisis retrospectivo de todo el conjunto limita afirmaciones confirmatorias futuras.

## Reproducibilidad
Desde raíz: `python -m v2.risk` y `python -m unittest discover -s tests -v`. CSV, SQLite y SQL acompañan este informe.
