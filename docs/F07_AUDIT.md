# Auditoría de integración F07

- ZIP de usuario y contenedor PBIX: CRC correcto.
- 18 tablas TMDL, 49 medidas declaradas, 9 páginas, 73 visuales.
- 42/42 pruebas Python ejecutadas; advertencia ResourceWarning por conexión SQLite no cerrada, sin fallo de prueba.
- Se excluyeron 10 entradas locales/backup/DAXQueries del ZIP del usuario. El PBIX se conserva sin alterar y puede contener metadatos locales: revisar antes de publicar.
- Cinco visuales de página 08 tenían query ausente o proyección vacía; se restauraron sus consultas desde F06 conservando configuración actual.
- Valores predeterminados en Pronostico.tmdl: 2200 GWh y 1% (el ZIP recibido todavía tenía 2500 y 5%).
- Proyecciones vacías tras reparación: 0 (control estructural, no renderizado).
- Página 07: el usuario verificó la medida económica nativamente, ocho costos visibles coincidentes; noveno no visible. Página 09: visuales con datos visibles. Página 08: renderizado de la reparación aún pendiente.
- No se ejecutó Power BI Desktop en esta auditoría. PBIX recibido es snapshot previo, no sincronizado con PBIP reparado. Reabrir PBIP, actualizar, comprobar páginas 07–09 y guardar como PBIX nuevo.
- Generador BI y documentación V1/F06 se conservan por trazabilidad, no regenerar sobre la versión reparada.
- GitHub Pages no desplegado. No se revisaron nuevamente las fuentes primarias ni se realizó auditoría exhaustiva de privacidad del binario.
