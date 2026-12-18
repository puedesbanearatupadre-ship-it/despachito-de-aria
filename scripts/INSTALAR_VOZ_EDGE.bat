@echo off
REM Voz natural de Aria para el despachito: instala edge-tts.
REM Fuente: paquete oficial "edge-tts" de PyPI (https://pypi.org/project/edge-tts/).
REM La sintesis usa el servicio de voz en linea de Microsoft: necesita internet
REM la primera vez que Aria dice cada frase (luego queda guardada en memoria\voz-cache).
REM Sin esto, el despachito sigue funcionando con la voz del navegador, como en la v2.
cd /d "%~dp0.."
echo Instalando edge-tts desde PyPI (paquete oficial)...
python -m pip install --upgrade edge-tts
if errorlevel 1 (
  echo.
  echo No se pudo instalar edge-tts.
  echo Comprueba que Python y pip funcionan y que tienes internet.
  echo El despachito seguira usando la voz del navegador.
  pause
  exit /b
)
echo.
echo Listo. La voz natural queda instalada (es-ES-ElviraNeural).
echo Arranca el despachito con scripts\INICIAR_DESPACHO.bat y Aria hablara con la voz natural.
pause
