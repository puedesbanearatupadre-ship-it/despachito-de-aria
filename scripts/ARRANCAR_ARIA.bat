@echo off
REM ============================================================
REM  ARRANCAR ARIA - todo de un clic (v5)
REM  1) Ollama en marcha   2) modelo descargado (solo la 1a vez)
REM  3) servidor de Aria   4) navegador   5) acceso directo
REM  Este es el .bat que hay que usar ahora; INICIAR_DESPACHO.bat
REM  sigue funcionando, pero no descarga el modelo ni crea acceso.
REM ============================================================
cd /d "%~dp0.."
set "RAIZ=%CD%"
echo ============================================
echo   Arrancando el despachito de Aria...
echo ============================================
echo.

REM ---------- Modelo (desde backend\personality.json) ----------
set "MODELO=edtorre/qwen3.5-hermes:latest"
for /f "usebackq delims=" %%M in (`powershell -NoProfile -Command "try { (Get-Content -Raw 'backend\personality.json' | ConvertFrom-Json).modelo_ollama } catch { '' }"`) do set "MODELO=%%M"
if "%MODELO%"=="" set "MODELO=edtorre/qwen3.5-hermes:latest"
echo Modelo de Aria: %MODELO%
echo.

REM ---------- 1. Ollama ----------
where ollama >nul 2>&1
if errorlevel 1 goto :sin_ollama

call :ollama_responde
if "%OLLAMA_OK%"=="1" goto :ollama_listo
echo Ollama no responde todavia: lo arranco...
start /min "Ollama" ollama serve
echo Esperando a que Ollama responda...
set /a INTENTOS=0
:espera_ollama
timeout /t 2 /nobreak >nul
<nul set /p "=."
set /a INTENTOS+=1
call :ollama_responde
if "%OLLAMA_OK%"=="1" goto :ollama_listo
if %INTENTOS% lss 15 goto :espera_ollama
echo.
goto :ollama_no_arranca

:ollama_listo
echo.
echo Ollama en marcha.
echo.

REM ---------- 2. Modelo descargado ----------
call :modelo_presente
if "%MODELO_OK%"=="1" goto :modelo_listo
echo El modelo %MODELO% aun no esta descargado.
echo.
echo   FUENTE: registro oficial de modelos de Ollama (ollama.com),
echo   descargado con el propio Ollama (ollama pull). No se instala
echo   ningun programa mas.
echo   TAMANO: varios GB. Solo se descarga esta primera vez y puede
echo   tardar segun tu conexion. Las proximas veces arrancara al
echo   momento.
echo.
echo Descargando el modelo (veras el progreso)...
ollama pull "%MODELO%"
if errorlevel 1 goto :pull_fallo
call :modelo_presente
if "%MODELO_OK%"=="0" goto :pull_fallo

:modelo_listo
echo Modelo listo: %MODELO%
echo.

REM ---------- 3. Servidor de Aria ----------
set "PY="
python --version 2>nul | findstr /b /c:"Python 3" >nul
if not errorlevel 1 set "PY=python"
if defined PY goto :python_listo
py --version 2>nul | findstr /b /c:"Python 3" >nul
if not errorlevel 1 set "PY=py"
if not defined PY goto :sin_python
:python_listo

call :servidor_responde
if "%SERVIDOR_OK%"=="1" goto :servidor_ya
echo Arrancando el servidor de Aria en su propia ventana...
start "Servidor de Aria" %PY% backend\app.py
echo Esperando a que el servidor este listo...
set /a INTENTOS=0
:espera_servidor
timeout /t 2 /nobreak >nul
<nul set /p "=."
set /a INTENTOS+=1
call :servidor_responde
if "%SERVIDOR_OK%"=="1" goto :servidor_listo
if %INTENTOS% lss 10 goto :espera_servidor
echo.
goto :servidor_no_arranca

:servidor_ya
echo El servidor de Aria ya estaba en marcha.
goto :abrir

:servidor_listo
echo.
echo Servidor de Aria en marcha.
echo.

:abrir
REM ---------- 4. Navegador ----------
echo Abriendo el despachito en el navegador...
start http://localhost:8000/despacho/
echo.

REM ---------- 5. Acceso directo en el Escritorio ----------
set "ACCESO="
for /f "usebackq delims=" %%S in (`powershell -NoProfile -Command "$d=[Environment]::GetFolderPath('Desktop'); $p=Join-Path $d 'Aria - Despachito.lnk'; if (Test-Path $p) { 'existia' } else { $s=(New-Object -ComObject WScript.Shell).CreateShortcut($p); $s.TargetPath='%RAIZ%\scripts\ARRANCAR_ARIA.bat'; $s.WorkingDirectory='%RAIZ%'; $s.Description='Arranca el despachito de Aria: Ollama, modelo, servidor y navegador'; $s.Save(); 'creado' }"`) do set "ACCESO=%%S"
if "%ACCESO%"=="creado" echo Acceso directo creado en el Escritorio: "Aria - Despachito".
if "%ACCESO%"=="existia" echo Ya tienes el acceso directo "Aria - Despachito" en el Escritorio.

echo.
echo ============================================
echo   Todo en marcha. Escribe "hola" a Aria.
echo   Para apagar el servidor, cierra su ventana
echo   "Servidor de Aria". Ollama puede quedarse.
echo ============================================
pause
exit /b 0

REM ---------- Errores ----------
:sin_ollama
echo.
echo No encuentro Ollama en este PC.
echo Instalalo desde su web oficial: https://ollama.com/download
echo y luego vuelve a ejecutar este archivo.
pause
exit /b 1

:ollama_no_arranca
echo.
echo Ollama no ha respondido tras esperar un rato.
echo Prueba a abrir la aplicacion de Ollama (icono en la bandeja,
echo junto al reloj) y vuelve a ejecutar este archivo.
pause
exit /b 1

:pull_fallo
echo.
echo La descarga del modelo no ha terminado bien.
echo Comprueba tu conexion a internet y vuelve a ejecutar este
echo archivo, o descarga el modelo a mano con:
echo   ollama pull %MODELO%
pause
exit /b 1

:sin_python
echo.
echo No encuentro Python en este PC (hace falta para el servidor).
echo Instalalo desde su web oficial: https://www.python.org/downloads/
echo marcando la casilla "Add python.exe to PATH", y vuelve a
echo ejecutar este archivo.
pause
exit /b 1

:servidor_no_arranca
echo.
echo El servidor de Aria no ha respondido.
echo Mira la ventana "Servidor de Aria": ahi se ve el error.
echo Si dice que el puerto 8000 ya esta en uso, cierra la ventana
echo vieja del servidor y vuelve a ejecutar este archivo.
pause
exit /b 1

REM ---------- Subrutinas ----------
:ollama_responde
set "OLLAMA_OK=0"
where curl.exe >nul 2>&1
if errorlevel 1 goto :ollama_sin_curl
curl.exe -s -f -o nul --max-time 3 http://localhost:11434/api/tags
if not errorlevel 1 set "OLLAMA_OK=1"
exit /b 0
:ollama_sin_curl
ollama list >nul 2>&1
if not errorlevel 1 set "OLLAMA_OK=1"
exit /b 0

:modelo_presente
set "MODELO_OK=0"
ollama list 2>nul | findstr /i /c:"%MODELO%" >nul
if not errorlevel 1 set "MODELO_OK=1"
if "%MODELO_OK%"=="1" exit /b 0
REM Sin etiqueta en el nombre, Ollama lo guarda como :latest
echo %MODELO% | findstr /c:":" >nul
if not errorlevel 1 exit /b 0
ollama list 2>nul | findstr /i /c:"%MODELO%:latest" >nul
if not errorlevel 1 set "MODELO_OK=1"
exit /b 0

:servidor_responde
set "SERVIDOR_OK=0"
where curl.exe >nul 2>&1
if errorlevel 1 goto :servidor_sin_curl
curl.exe -s -f -o nul --max-time 3 http://localhost:8000/api/estado
if not errorlevel 1 set "SERVIDOR_OK=1"
exit /b 0
:servidor_sin_curl
set "CODIGO="
for /f "usebackq delims=" %%C in (`powershell -NoProfile -Command "try { (Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 'http://localhost:8000/api/estado').StatusCode } catch { 0 }"`) do set "CODIGO=%%C"
if "%CODIGO%"=="200" set "SERVIDOR_OK=1"
exit /b 0
