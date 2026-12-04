# HydroRisk AI | Predictive Energy Intelligence

**Proyecto personal de ingeniería aplicada · Perú · P01**

¿Puede un modelo de aprendizaje automático mejorar el pronóstico mensual de generación hidroeléctrica y convertir su incertidumbre en escenarios de exposición económica? Este prototipo reproducible estudia esa pregunta con datos oficiales de INEI/MINEM. No representa una herramienta interna de ninguna empresa.

## Resultados verificados

- **102 meses reales** (enero 2016–junio 2024).
- **6 modelos** comparados con validación cronológica de ventana expansiva.
- Modelo elegido antes del test: regresión Ridge con rezagos y calendario.
- MAE de test: **191.11 GWh**, frente a **312.84 GWh** del mejor baseline en selección (estacional ingenuo): **38.91% de reducción**.
- Intervalo empírico nominal del 80%: 16/18 observaciones de test cubiertas (88.89%). Muestra pequeña, sin garantía probabilística para el futuro.

![Resultados de evaluación](docs/backtest.png)

## Demostración

[Video demostrativo (MP4, sin locución)](docs/HydroRisk_Demo.mp4) · [Vista interactiva](docs/powerbi-preview.html).


Abre `docs/index.html` localmente. La demo autocontenida visualiza el test real, compara modelos y permite modificar la referencia de generación, participación y precio hipotéticos. Al publicar en GitHub, habilita Pages desde `main` y `/docs` para obtener un enlace sin instalación. No hay servidor ni credenciales.

## Arquitectura

```mermaid
flowchart LR
    A[INEI / MINEM] --> B[CSV trazable]
    B --> C[Validación de serie mensual]
    C --> D[Ventana expansiva y modelos]
    D --> E[Selección y calibración]
    E --> F[Test temporal]
    F --> G[CSV / SQLite]
    G --> H[Demo web y escenarios económicos]
    G --> I[Consumo en Power BI / Excel]
```

## Ejecutar localmente

Python 3.12 recomendado. Desde la raíz:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
python -m unittest discover -s tests -v
```

Abrir `outputs/index.html` después de reentrenar. Para actualizar la demo publicada, copiar `outputs/index.html` a `docs/index.html`. Puede usarse `python run.py --data ruta.csv --output outputs` con una serie mensual continua en el mismo esquema (al menos 60 meses). No combinar series de distinta población o unidad.

## Metodología

Predicción de un mes posterior a la última observación disponible. Rezagos 1, 2, 3, 6, 12, promedios previos 3/12 y seno/coseno del mes objetivo. Comparación: persistencia, ingenuo estacional, media estacional, Ridge, Random Forest y Gradient Boosting. Hiperparámetros fijos. En cada origen se reentrena únicamente con observaciones anteriores al objetivo. Selección por MAE en 2019–2021; calibración del radio empírico con errores de 2022; test final enero 2023–junio 2024 (18 meses). El mejor baseline también se elige en selección. El test no interviene en la elección, aunque se muestran todos sus modelos para transparencia. La predicción de julio 2024 se calcula al final como ejemplo histórico, no como pronóstico vigente.

El radio del intervalo usa el estadístico de orden ceil((n+1)*0.8) de los residuos absolutos de calibración. Dependencia temporal y cambios estructurales impiden asumir una garantía formal de cobertura. Las métricas son MAE, RMSE, WAPE y sesgo (predicción menos real). La evaluación es retrospectiva, con cifras posiblemente revisadas y sin fecha de publicación por dato: no equivale a un backtest en tiempo real.

## Escenario económico

`déficit MWh = max(0, referencia GWh - pronóstico GWh) × 1000 × participación hipotética / 100`.

`exposición PEN = déficit MWh × precio supuesto PEN/MWh`.

El modelo estima generación agregada, no producción ni compras de una minera. La participación, referencia y precio son entradas hipotéticas; no representan contratos, costos marginales reales, ahorros demostrados ni pagos liquidados. El escenario de generación baja emplea el extremo inferior del intervalo, no un VaR financiero.

## Evidencias y estructura

| Ruta | Contenido |
|---|---|
| `data/inei_hydro_monthly.csv` | Serie oficial transcrita y fuentes por fila |
| `data/SOURCES.md` | Referencias originales y limitaciones |
| `src/forecast.py`, `run.py` | Validación, modelamiento, exportación |
| `outputs/` | Historial, benchmark, intervalos, pronóstico, SQLite y demo |
| `docs/` | Demo estática, gráfico y guía de presentación |
| `tests/` | Pruebas automatizadas |
| `.github/workflows/ci.yml` | Reentrenamiento y pruebas en GitHub Actions |

Para Power BI/Excel importar `outputs/history.csv`, `outputs/backtest.csv`, `outputs/metrics.csv`, `outputs/test_intervals.csv` y `outputs/forecast.csv` (UTF-8, separador coma, decimal punto). La carpeta `bi/` incluye ahora el proyecto Power BI editable PBIP/PBIR, modelo semántico, medidas DAX y Power Query M autocontenido. Abrir y actualizar en Desktop para verificar y guardar como PBIX.

## Límites y siguiente fase

Sin datos diarios, por central, hidrología, precios reales ni contratos; no puede estimar el déficit contractual de Volcan. Fase posterior: integrar medidores del COES o EGEMSA, caudal y precios por barra, pronósticos 24h/7d y validación con fecha de publicación. No incorporar esos módulos al CV hasta implementarlos. Los permisos de reproducción con atribución se verificaron en los créditos de los tres informes. Revisar y aprender el código antes de presentarlo como proyecto propio; desarrollo asistido por IA.

## Business Intelligence — Power BI

[Guía de apertura y validación](bi/README.md) · [Vista complementaria interactiva](docs/powerbi-preview.html) · [Catálogo DAX](bi/MEASURES.md). Cinco páginas, 55 visuales y 35 medidas. El proyecto PBIP no ha sido probado en Desktop. La vista complementaria fue probada en Chromium; las capturas corresponden a ella.

![Benchmark de modelos — vista complementaria](docs/preview-models.png)

![Escenarios económicos — vista complementaria](docs/preview-risk.png)

## Entrega de portafolio

- [Libro Excel interactivo](docs/HydroRisk_Excel.xlsx): seis hojas; métricas recalculadas por modelo/partición, escenarios y sensibilidad. No contiene tablas dinámicas ni Power Query nativo de Excel.
- [Informe técnico](docs/HydroRisk_Informe.pdf): problema, metodología, resultados y límites.
- [Guía de defensa técnica](docs/INTERVIEW.md) y [lista de publicación](docs/PUBLICATION.md).
- Validación del motor: 9/9 pruebas aprobadas. Excel: fórmulas comprobadas en el entorno de generación; apertura en Microsoft Excel pendiente. Power BI Desktop pendiente de prueba.

## Procedencia y reutilización

Fuente: Instituto Nacional de Estadística e Informática (INEI), con datos del Ministerio de Energía y Minas (MINEM). Las páginas de créditos de las tres publicaciones permiten la reproducción con atribución. Véase [SOURCES.md](data/SOURCES.md). Proyecto de portafolio con asistencia de IA; no afiliado a Volcan, INEI o MINEM. Power BI nativo pendiente de validación en Windows.

### Validación final

[Checklist reproducible para Power BI Desktop y Excel](docs/VALIDATION_DESKTOP.md). Las pruebas Python se ejecutaron nuevamente: 9/9 aprobadas. La demo en MP4 dura 70 segundos, no tiene locución y muestra capturas del prototipo complementario, no del informe nativo.

## V2 — F02: diagnóstico histórico
Ejecutar `python -m v2.risk` y consultar `v2/f02/REPORT.md`, CSV, SQLite y consultas SQL. No modifica el motor predictivo. La regla de alerta usa una mediana del mismo mes basada solo en observaciones previas; umbral exploratorio de 15% de caída. Las brechas no representan pérdidas reales.

## V2 — F03: valor incremental y alertas
Ejecutar `python -m v2.predictive_risk`. Véase [informe F03](v2/f03/REPORT.md). El pronóstico Ridge mejora el MAE, pero no anticipa eventos críticos con el valor puntual. La regla conservadora por límite inferior presenta numerosas falsas alarmas. No es un sistema de alertas validado para producción. 33 pruebas acumuladas aprobadas.

## V2 F04 — Economía de planificación

`python -m v2.economics` genera escenarios retrospectivos de penalidades hipotéticas, CSV y SQLite. Ver [informe F04](v2/f04/REPORT.md). No constituye evidencia de ahorro real.

## V2 F05 — Storytelling interactivo

Abrir `docs/index.html` (HTML autocontenido, sin servidor ni dependencias web). Siete capítulos: panorama, patrones, riesgo, métodos tradicionales, ML, economía y decisiones. Los parámetros económicos se recalculan por mes y política, no se interpolan resultados. Para regenerar después de F01–F04: `python v2/build_story.py`. `run.py` sigue generando el dashboard original en `outputs/index.html`; el nuevo está en `outputs/story.html` y `docs/index.html`. No copiar el HTML antiguo sobre `docs/index.html`.

Prueba de navegador: `python v2/f05/check_browser.py` (requiere Playwright y Chromium en `/usr/bin/chromium`). El informe Power BI y Excel todavía corresponden a V1; su actualización corresponde a F06.
