# Presentación del proyecto

**Pregunta:** ¿Es posible mejorar el pronóstico de generación hidroeléctrica con ML frente a un método estacional y traducir la incertidumbre a escenarios económicos?

**Demostración de 60 segundos:** explicar problema; mostrar procedencia de datos; señalar separación temporal; comparar MAE de Ridge frente al baseline estacional; modificar el precio supuesto y participación en la demo; aclarar que se trata de un caso nacional retrospectivo, no de Volcan.

**Texto de CV, después de revisar y defender el proyecto:** HydroRisk AI — Prototipo de predicción mensual de generación hidroeléctrica con datos públicos del INEI/MINEM (102 meses). Comparación de seis modelos mediante validación temporal; Ridge redujo el MAE un 38,9% frente al baseline estacional en 18 meses de prueba. Implementación de exportación SQL/CSV y demo interactiva de escenarios económicos.

**Preguntas de entrevista:** ¿Por qué no separar al azar? ¿Por qué Ridge puede superar árboles con pocos datos? ¿Qué significa MAE en GWh? ¿Por qué no es un pronóstico actual? ¿Cómo se calcula el escenario en soles? ¿Qué datos necesitarías para inferir compras reales? ¿Qué implica una cobertura de 16/18 y qué limitaciones tiene?
