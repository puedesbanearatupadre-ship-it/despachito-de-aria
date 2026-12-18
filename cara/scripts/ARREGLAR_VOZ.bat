@echo off
REM ARREGLAR_VOZ — instala edge-tts en el venv de la cara.
REM La pagina dice "edge-tts: No instalado". Sin esto, el avatar no tiene voz.
REM edge-tts es de Microsoft, gratis, necesita internet para generar la voz.
REM Despues de instalarlo, cierra ARRANCAR_CARA.bat y vuelve a arrancarlo.
cd /d "%~dp0.."
call venv\Scripts\activate.bat
pip install edge-tts
python -c "import edge_tts; print('edge-tts OK')"
echo.
echo Si pone "edge-tts OK", cierra esto, cierra el servidor de la cara y vuelve a ejecutar ARRANCAR_CARA.bat
pause
