# Análisis de riesgos en la generación hidroeléctrica

Quise entender cómo cambia la generación hidroeléctrica en el Perú a lo largo del año y si los datos históricos permiten anticipar periodos de baja producción. Analicé 102 meses de información y comparé seis modelos de pronóstico. Preparé reportes en Excel y Power BI para facilitar la interpretación de los resultados.

**[Ver demostración interactiva](https://gustavmachine.github.io/hydrorisk-ai/)** · [English / original technical documentation](README.en.md)

## Resultados y alcance

El modelo Ridge redujo el error absoluto medio un 38,91% frente a la referencia seleccionada. Sin embargo, su pronóstico puntual no anticipó los tres eventos críticos evaluados. Los escenarios económicos son hipotéticos.

## Herramientas utilizadas

Python, SQL, Excel, Power BI.

## Documentación técnica

A continuación se conserva la documentación original, con sus instrucciones, resultados y limitaciones.

## HydroRisk AI — From Historical Analytics to Predictive Risk Intelligence

Proyecto personal de ingeniería aplicada | Perú | P01 | V2

**Pregunta:** ¿qué podemos descubrir sobre la variabilidad hidroeléctrica con estadística y cuánto valor adicional aporta el aprendizaje automático para la planificación?

[Dashboard interactivo](docs/index.html) · [Excel V2](docs/HydroRisk_V2_Excel.xlsx) · [Proyecto Power BI](bi/HydroRisk.pbip) · [PBIX de escritorio (snapshot)](bi/HydroRisk_Desktop_snapshot.pbix)

## Resultados principales

| Etapa | Descubrimiento |
|---|---|
| Análisis descriptivo | Septiembre genera en promedio 39,01% menos que marzo (2016–2023). |
| Diagnóstico | 6 meses críticos de 66 evaluables; brecha histórica acumulada 2.698,4 GWh. |
| Pronóstico | Ridge MAE 191,11 GWh frente a 312,84 GWh del baseline seleccionado: reducción 38,91%. |
| Alertas | Ridge puntual anticipa 0/3 eventos críticos; límite inferior anticipa 3/3, pero con 13 falsas alertas. |
| Economía | Ridge reduce penalidades hipotéticas 25,16% frente al baseline estacional; persistencia obtiene menor costo en el escenario base. |

![Dashboard: patrones históricos](v2/f05/patterns.png)

## Doce hallazgos y su evidencia

1. Marzo y septiembre presentan máximos y mínimos medios estacionales.
2. Generación anual +20,53% entre 2016–2023, pero −8,90% entre 2021–2023.
3. Primer semestre 2024 +10,95% frente al mismo periodo de 2023.
4. Autocorrelación a 12 meses 0,785 y a un mes 0,772.
5. Variación móvil de 12 meses: 15,43%–28,60%.
6. Estacionalidad persiste normalizando por media anual.
7. Cinco de seis alertas históricas se concentran en 2022–2023.
8. Noviembre 2020 tiene la mayor caída relativa a su referencia previa (24,38%).
9. Noviembre–diciembre 2022 acumula la mayor brecha de episodio (1.084,55 GWh).
10. Ridge reduce penalidades hipotéticas frente al baseline estacional.
11. La reserva conservadora reduce déficit no planificado a costa de mayor exceso.
12. La política de menor costo retrospectivo depende de los supuestos económicos.

Evidencia: [F01](v2/f01/REPORT.md), [F02](v2/f02/REPORT.md), [F03](v2/f03/REPORT.md), [F04](v2/f04/REPORT.md). Los resultados de alertas limitan el uso operativo del modelo; no se infiere causalidad ni ahorro real.

## Arquitectura

```mermaid
flowchart LR
 A[INEI / MINEM] --> B[CSV trazable]
 B --> C[EDA y SQL]
 C --> D[Diagnóstico causal en el tiempo]
 D --> E[Backtest de seis modelos]
 E --> F[Alertas y escenarios económicos]
 F --> G[HTML / Excel / Power BI]
```

## Reproducción

Python 3.12 recomendado, desde la raíz:

```bash
python -m venv .venv
pip install -r requirements.txt
python run.py
python v2/eda.py
python -m v2.risk
python -m v2.predictive_risk
python -m v2.economics
python -m unittest discover -s tests -v
```

Activar antes el entorno virtual según el sistema operativo. El dashboard V2 publicado es `docs/index.html`; no sustituirlo por la demo V1 de `outputs/index.html`.

## Power BI y estado de verificación

Abrir `bi/HydroRisk.pbip` en Power BI Desktop y actualizar. Este proyecto editable incorpora las correcciones locales y la restauración estructural de cinco visuales de la página 08. El PBIX de escritorio es el archivo recibido, **anterior a esta última reparación estructural**. No son versiones sincronizadas: volver a guardar el PBIX desde el PBIP después de comprobar las páginas 07–09. Ver [auditoría F07](docs/F07_AUDIT.md). No ejecutar `bi/build_powerbi.py` sobre este directorio: es el generador histórico y puede sobrescribir las reparaciones manuales.

## Datos y límites

102 meses (enero 2016–junio 2024), generación hidroeléctrica del servicio público, sin autoproductores. Fuente: INEI, información primaria MINEM; [procedencia y atribución](data/SOURCES.md). Selección temporal 2019–2021, calibración 2022, test 2023–junio 2024. La fecha original de disponibilidad no está documentada; cifras posiblemente revisadas. Julio 2024 es un ejemplo retrospectivo, no un pronóstico vigente. Precios y participación son hipotéticos; no son contratos, tarifas ni costos reales. No representa una herramienta interna de una empresa.

## Publicación

Crear un repositorio y habilitar GitHub Pages desde `main` / `docs`. Revisar derechos de distribución, privacidad del PBIX y validación nativa antes de hacerlo público. No se ha publicado este repositorio automáticamente.
