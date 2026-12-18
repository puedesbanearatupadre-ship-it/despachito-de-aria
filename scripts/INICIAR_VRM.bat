@echo off
REM Arranca el amigo virtual para usarlo TAMBIEN desde el movil (misma Wi-Fi).
REM El servidor escucha en 0.0.0.0 (toda la red local) en vez de solo este PC.
REM Luego abre en el movil: http://IP-DEL-PC:8000/vrm/  (la IP sale abajo con ipconfig)
cd /d "%~dp0.."
echo Comprobando Ollama...
ollama list >nul 2>&1
if errorlevel 1 (
  echo No veo Ollama. Instalalo desde https://ollama.com/download y luego haz: ollama pull edtorre/qwen3.5-hermes:latest
  pause
  exit /b
)
echo.
echo Tu IP en la red local (busca "Direccion IPv4"):
ipconfig | findstr /C:"IPv4"
echo.
echo Abriendo la demo 3D en http://localhost:8000/vrm/
echo Desde el movil: http://TU-IP:8000/vrm/
start http://localhost:8000/vrm/
python backend\app.py --host 0.0.0.0
pause
