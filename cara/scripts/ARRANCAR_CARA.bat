@echo off
REM ARRANCAR_CARA — solo arranca la cara, en http://127.0.0.1:7861
REM Ollama tiene que estar en marcha en otra ventana (ollama serve).
cd /d "%~dp0..\ai-avatar-chat"
if not exist "..\venv\Scripts\activate.bat" (
  echo Primero ejecuta INSTALAR_CARA.bat
  pause
  exit /b
)
call ..\venv\Scripts\activate.bat
start http://127.0.0.1:7861
python avatar_chat.py --use_float16 --port 7861
pause
