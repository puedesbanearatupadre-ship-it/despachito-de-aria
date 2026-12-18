@echo off
REM COMPROBAR_SEGURIDAD — escanea SOLO la carpeta del amigo virtual con Windows Defender.
REM No desactiva nada, no borra nada sin preguntar, no toca a Ren.
REM Ejecutar ANTES de ARRANCAR_CARA.bat, y siempre despues de una descarga nueva.
set CARPETA=%~dp0..\..
echo Escaneando con Windows Defender:
echo %CARPETA%
"%ProgramFiles%\Windows Defender\MpCmdRun.exe" -Scan -ScanType 3 -File "%CARPETA%"
if errorlevel 1 (
  echo.
  echo Defender ha encontrado algo o el escaneo ha fallado. NO arranques la cara.
  echo Copiame el mensaje exacto y lo revisamos juntos.
) else (
  echo.
  echo Escaneo terminado sin amenazas detectadas en esa carpeta.
  echo Ya puedes arrancar la cara con ARRANCAR_CARA.bat
)
pause
