@echo off
REM ARREGLAR_NUMPY — arregla el error "numpy.core.multiarray failed to import" / "_ARRAY_API not found"
REM Causa: se instalo NumPy 2.4.6, pero cv2 (OpenCV) esta compilado para NumPy 1.x.
REM Solucion oficial del propio mensaje: bajar a 'numpy<2'.
REM Solo toca el venv de la cara, nada mas. No toca a Ren.
cd /d "%~dp0.."
if not exist venv\Scripts\activate.bat (
  echo No veo venv\Scripts\activate.bat en %CD%
  echo Copia este .bat en cara\scripts\ de la carpeta que estas usando y vuelve a probar.
  pause
  exit /b
)
call venv\Scripts\activate.bat
echo Bajando NumPy a 1.26.4 ...
pip install --force-reinstall "numpy==1.26.4"
echo Comprobando cv2 ...
python -c "import cv2, numpy; print('cv2 OK', cv2.__version__, 'numpy', numpy.__version__)"
if errorlevel 1 (
  echo cv2 sigue fallando, reinstalando opencv compatible ...
  pip install --force-reinstall "opencv-python==4.8.1.78" "numpy==1.26.4"
  python -c "import cv2, numpy; print('cv2 OK', cv2.__version__, 'numpy', numpy.__version__)"
)
echo.
echo Si arriba pone "cv2 OK", ya puedes cerrar esto y ejecutar ARRANCAR_CARA.bat
pause
