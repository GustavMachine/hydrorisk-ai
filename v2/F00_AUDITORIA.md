# HydroRisk AI V2 — F00: auditoría de base

Base: HydroRisk_AI_Entrega_Final.zip. Se conserva V1 sin alterar su motor, datos ni resultados. La segunda copia PowerBI se recuperó pero no se usa como base porque la entrega final contiene el proyecto BI y los documentos adicionales.

## Verificación ejecutada
- Python unittest: 9/9 aprobadas.
- Reejecución completa `python run.py --output <directorio separado>` con numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0: summary.json idéntico al original (igualdad de objetos JSON).
- Dataset: 102 meses consecutivos de 2016-01 a 2024-06, fechas únicas, sin nulos, generación positiva. 36 registros marcados provisionales, 66 sin esa marca. Tres fuentes documentadas en data/SOURCES.md.
- SHA256 del CSV: c9bee37b57b0f938ebb4854caa6fc01948609bed2803d670a579fdc9af2d7ed8.
- Ridge: MAE 191.1135366090578 GWh; baseline estacional ingenuo 312.83888888888885 GWh; reducción 38.9099170861281%. Test 18 meses.

## Límites
No se cotejaron de nuevo las 102 cifras con los PDF originales. No se ejecutó Power BI Desktop, ni se verificaron nuevamente Excel y HTML. La serie agregada no identifica causas hidrológicas, costos efectivos ni riesgos de una central específica. La disponibilidad histórica de publicaciones no se conoce.

## Fases restantes
F01 análisis descriptivo: totales de años completos, comparación semestral homogénea, estacionalidad, dispersión, autocorrelación y tendencias; resultados CSV, narrativa y pruebas. F02 riesgos: umbrales explícitos, episodios, severidad y sensibilidad. F03 valor incremental: comparación temporal, análisis de errores y detección de eventos contra baselines sin retocar el test. F04 escenarios económicos: supuestos y límites. F05 storytelling web. F06 BI/Excel y validación nativa. F07 auditoría y publicación.

Criterio de avance: preservar datos originales, calcular hallazgos reproducibles, distinguir hechos e hipótesis y no confundir pronóstico retrospectivo con operación real. F00 completa para integridad interna y reproducibilidad del motor; validación externa y de BI pendientes.
