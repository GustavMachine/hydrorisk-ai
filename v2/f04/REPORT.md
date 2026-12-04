# F04 — Economía de la planificación retrospectiva

Se comparan nueve políticas fijas sobre enero 2023–junio 2024. Datos de generación reales, supuestos económicos ilustrativos: referencia nacional 2.200 GWh/mes, participación 1%, penalidad incremental por déficit no planificado S/180/MWh y exceso de reserva S/60/MWh. No son tarifas ni costos observados. No se incluye el costo común de cubrir el déficit efectivo ni se modelan contratos, restricciones de despacho o demanda.

Reserva requerida = max(0, referencia − generación real) × 1000 × participación. Reserva planificada: misma fórmula con pronóstico. Penalidad = déficit no cubierto por reserva × 180 + exceso de reserva × 60. Se comparan seis pronósticos centrales, límite inferior Ridge calibrado previamente, reserva cero y reserva completa. Ninguna política se optimiza en test. Los rankings son retrospectivos y no constituyen selección validada para producción.

Resultados: Ridge central S/2.172.986 frente a S/2.903.700 del baseline estacional ingenuo (aprox. 25,16% menos penalidad hipotética). Persistencia S/1.753.800, prácticamente empatada con Ridge inferior S/1.753.826. El límite inferior reduce el déficit no planificado de Ridge de 11.651,08 a 10,60 MWh pero aumenta la reserva excedente de 1.263,19 a 29.198,64 MWh. No confundir con ahorro efectivo. El ranking depende de la referencia y penalidades, como muestra la cuadrícula de 12 escenarios. Los supuestos se eligieron para ilustrar sensibilidad, no representan preferencias empresariales verificadas.

Ejecutar `python -m v2.economics` después de `python -m v2.predictive_risk`. Consultar CSV y SQLite. Los dashboards de V1 permanecen sin cambios hasta F05/F06.
