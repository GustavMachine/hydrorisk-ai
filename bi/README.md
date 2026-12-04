# HydroRisk AI — Power BI analytics project

## Apertura en Power BI Desktop (Windows)

1. Descarga y descomprime el ZIP completo. Conserva juntos `HydroRisk.pbip`, `HydroRisk.Report` y `HydroRisk.SemanticModel` dentro de `bi/`.
2. Abre `bi/HydroRisk.pbip` con una versión reciente de Power BI Desktop que admita proyectos PBIP y PBIR. Si es necesario, habilita las opciones correspondientes en Archivo > Opciones y configuración > Opciones > Características de vista previa y reinicia.
3. Pulsa **Inicio > Actualizar**. El modelo importa instantáneas de los CSV en tablas Power Query M autocontenidas: no necesita rutas absolutas, credenciales o conexión externa. Espera a que termine la carga.
4. En **Vista > Temas > Examinar temas**, importa `bi/HydroRisk.theme.json`. Guarda el proyecto o usa Guardar como para producir un `.pbix` desde Desktop.
5. Navega por las cinco páginas del informe. Los segmentadores admiten filtros de fechas, fuente, fase, modelo y escenarios. En escenarios selecciona un solo valor por segmentador: la ausencia de selección o selección múltiple emplea las referencias por defecto, visibles en las tarjetas.

**Estado de validación:** se generaron las definiciones PBIP/PBIR y el modelo TMSL/Power Query, pero no se ejecutaron en Power BI Desktop ni se validaron contra todos los esquemas remotos de Microsoft. `qa.json` recoge las comprobaciones locales, no una certificación de compatibilidad. La vista HTML sí fue probada con Chromium. No es una captura del informe nativo. Si Desktop informa un error de esquema o de renderizado, conservar los datos y el catálogo `MEASURES.md`, y reparar la definición indicada antes de presentar el archivo como terminado.

## Páginas

| Página | Pregunta |
|---|---|
| Generación histórica | ¿Cómo evolucionó la generación mensual y su estacionalidad? |
| Machine Learning | ¿Qué modelo comete menos error y cómo cambia según la fase/fecha? |
| Incertidumbre | ¿Cuántas observaciones quedan dentro del intervalo calibrado? |
| Escenarios económicos | ¿Cómo se transforma un déficit hipotético en exposición económica? |
| Calidad y trazabilidad | ¿De dónde provienen las cifras y cuáles llevan marca provisional? |

La selección de modelo en la página 02 controla la serie de pronóstico y los residuos. Las cuatro tarjetas comparan Ridge con el baseline estacional fijado; sus medidas no cambian por el segmentador de modelo, sí por fecha/fase. El ranking se filtra por modelo y fase; limpiar el segmentador para comparar los seis. Sin fase seleccionada se utiliza el test final. La selección múltiple de fases mezcla conjuntos: para interpretar resultados científicamente seleccionar una sola. No volver a elegir hiperparámetros utilizando el conjunto de prueba.

## Actualización reproducible

Desde la raíz del repositorio (Python 3.12 recomendado):

```bash
pip install -r requirements.txt
python run.py
python bi/build_powerbi.py
pip install plotly
python bi/build_preview.py
python -m unittest discover -s tests -v
```

Cierra Power BI antes de regenerar las definiciones. El generador sustituye los archivos que administra; no ejecutar sobre modificaciones manuales sin un commit o copia de seguridad. Las entradas son `outputs/history.csv`, `backtest.csv`, `test_intervals.csv`, `summary.json`. Al cambiar las fuentes debe revisarse también `data/SOURCES.md` y las referencias en la página de trazabilidad. `MEASURES.md` contiene las expresiones DAX generadas.

## Demostración para un reclutador

Abre `docs/powerbi-preview.html` en Chrome/Edge (vista complementaria autónoma). Permite filtros, zoom, hover, selección de modelos/escenarios, análisis de sensibilidad y descarga CSV. No requiere cuenta de Power BI ni red. Las imágenes `docs/preview-*.png` son capturas de esa vista, no de Desktop. Para un enlace público, se puede publicar `docs/` con GitHub Pages con atribución a INEI/MINEM (permiso comprobado en los créditos de las tres publicaciones). No se ha publicado nada.

## Alcance y rigor

- 102 meses reales de producción hidroeléctrica de servicio público nacional (INEI/MINEM), 2016–junio 2024; no son datos privados de Volcan ni incluyen autoproductores.
- 396 filas de predicciones históricas de 6 modelos en 66 meses; 18 meses de prueba final. La evaluación es retrospectiva y no utiliza vintages de publicación.
- Predicción de julio de 2024, no vigente. La cobertura empírica de 16/18 (88.89 %) no garantiza cobertura futura.
- El riesgo es un escenario económico, no una factura, contrato, costo efectivo o VaR. Fórmula: `max(0, referencia GWh − pronóstico GWh) × 1000 × participación × precio PEN/MWh`.
- La variación interanual compara solo meses con dato del año anterior; 2024 es parcial. No comparar acumulados de años completos y parciales sin advertirlo.
- Modelo tabular, DAX y visuales fueron generados con código; revisar cada decisión y practicar su explicación antes de incluir en el CV.

Referencias de formato: [PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [PBIR](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report), [modelo semántico](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset).

## V2 / F06
El informe incorpora nueve páginas (historia, patrones, diagnóstico, benchmark, incertidumbre, alertas, políticas económicas, escenario julio 2024 y trazabilidad). Las nuevas tablas provienen de los CSV F01–F04. Las políticas económicas recalculan las penalidades mensuales con cuatro segmentadores; seleccionar un único valor por parámetro. Valores por defecto: 2200 GWh, 1%, 180 y 60 PEN/MWh. No representan costos observados. Las alertas usan el umbral fijo del 15% en el test y no son un sistema operativo validado. Ejecutar `python bi/build_powerbi.py` para regenerar. Validación estructural local únicamente; abrir PBIP y comprobar actualización, DAX, filtros y renderizado en Desktop antes de declarar compatibilidad nativa.
