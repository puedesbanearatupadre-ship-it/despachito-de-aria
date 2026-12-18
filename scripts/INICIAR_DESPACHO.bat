@echo off
REM Arranca el despachito de Aria (oficina 3D con avatar que anda).
REM Copia esta carpeta a D:\11 ni lo se\amigo-virtual antes (como siempre).
cd /d "%~dp0.."
echo Comprobando Ollama...
ollama list >nul 2>&1
if errorlevel 1 (
  echo No veo Ollama. Instalalo desde https://ollama.com/download y luego haz: ollama pull edtorre/qwen3.5-hermes:latest
  pause
  exit /b
)
echo.
echo Arrancando el servidor de Aria en su propia ventana...
start "Servidor de Aria" python backend\app.py
echo Esperando a que el servidor este listo...
timeout /t 3 /nobreak >nul
echo Abriendo el despachito en http://localhost:8000/despacho/
start http://localhost:8000/despacho/
echo.
echo Si la pagina dice que no encuentra el servidor, puede que el puerto 8000
echo ya estuviera ocupado por un servidor anterior: cierra la ventana
echo "Servidor de Aria" que ya hubiera abierta y vuelve a ejecutar este .bat.
echo Para apagar el servidor, cierra su ventana "Servidor de Aria".
pause
