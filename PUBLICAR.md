# Publicar en GitHub

1. Crear un repositorio vacío llamado `hydrorisk-ai` en https://github.com/new, con la visibilidad elegida por el propietario. Para el portafolio público, elegir Public. No inicializar README, licencia ni .gitignore, pues ya hay archivos en este proyecto. La licencia de código queda a decisión del propietario; los datos conservan su atribución y permiso de reproducción INEI.
2. Descomprimir el paquete. Desde una terminal en la carpeta `hydrorisk-ai`, ejecutar:

```bash
git init
git add .
git commit -m "HydroRisk AI: reproducible energy forecasting portfolio"
git branch -M main
git remote add origin https://github.com/GustavMachine/hydrorisk-ai.git
git push -u origin main
```

Si GitHub solicita autenticación, utilizar el navegador o el gestor de credenciales de Git, no copiar tokens al repositorio. Si el repositorio ya existe con contenido, no usar force push; revisar su historial primero.

3. En GitHub: Settings > Pages > Deploy from a branch > main > /docs > Save. Abrir la URL que GitHub muestre y comprobar el dashboard complementario `powerbi-preview.html`, el informe y el video. Confirmar desde una ventana privada.
4. Después de validar el enlace del repositorio, añadirlo al CV LaTeX. No publicar el CV con teléfono/correo en este repositorio.
5. Validar Power BI Desktop y Excel con `docs/VALIDATION_DESKTOP.md`; no afirmar que el informe nativo funciona antes de ello.

Fuente de los datos: Instituto Nacional de Estadística e Informática (INEI), información primaria del Ministerio de Energía y Minas. Permiso en las páginas de créditos de los informes originales, enlazados en `data/SOURCES.md`.
