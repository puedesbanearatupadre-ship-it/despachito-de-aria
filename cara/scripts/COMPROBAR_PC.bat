@echo off
REM COMPROBAR_PC — solo comprueba, no instala nada, no toca a Ren.
echo === GPU ===
nvidia-smi || echo NO VEO LA NVIDIA - actualiza el driver a 522 o mas
echo.
echo === Python (tiene que ser 3.10 o 3.11) ===
python --version || echo NO VEO PYTHON - instalalo desde python.org, marca ADD TO PATH
echo.
echo === FFmpeg ===
ffmpeg -version || echo NO VEO FFMPEG - descargalo de github.com/BtbN/FFmpeg-Builds y anade bin al PATH
echo.
echo === Espacio en D: ===
dir D:\ | find "bytes libres"
echo.
echo Si todo lo de arriba sale bien, ejecuta INSTALAR_CARA.bat
pause
