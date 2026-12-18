@echo off
REM ARREGLAR_TOTAL_MEM — arregla el error de ARRANCAR_CARA.bat:
REM AttributeError: 'torch._C._CudaDeviceProperties' object has no attribute 'total_mem'
REM Causa: avatar_chat.py linea 633 usa .total_mem, pero en PyTorch el atributo es .total_memory.
REM Solo edita esa linea en ai-avatar-chat\avatar_chat.py, con copia de seguridad.
cd /d "%~dp0.."
set ARCHIVO=ai-avatar-chat\avatar_chat.py
if not exist "%ARCHIVO%" (
  echo No veo %ARCHIVO% en %CD%
  echo Copia este .bat en cara\scripts\ de la carpeta que estas usando.
  pause
  exit /b
)
if not exist "%ARCHIVO%.bak" copy "%ARCHIVO%" "%ARCHIVO%.bak"
echo Corrigiendo total_mem por total_memory ...
powershell -NoProfile -Command "(Get-Content -Raw '%ARCHIVO%') -replace 'total_mem', 'total_memory' | Set-Content -NoNewline '%ARCHIVO%'"
echo Comprobando ...
findstr /n "total_memory" "%ARCHIVO%"
echo.
echo Si arriba sale la linea 633 con total_memory, ya puedes cerrar esto y ejecutar ARRANCAR_CARA.bat
pause
