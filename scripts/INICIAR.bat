@echo off
REM Arranca el amigo virtual en tu PC. Copia esta carpeta a D:\11 ni lo se\amigo-virtual antes.
cd /d "%~dp0.."
echo Comprobando Ollama...
ollama list >nul 2>&1
if errorlevel 1 (
  echo No veo Ollama. Instalalo desde https://ollama.com/download y luego haz: ollama pull qwen2.5:7b-instruct
  pause
  exit /b
)
ollama pull qwen2.5:7b-instruct
echo Abriendo Aria en http://localhost:8000
start http://localhost:8000
python backend\app.py
pause
