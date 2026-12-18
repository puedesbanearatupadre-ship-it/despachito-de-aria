@echo off
REM INSTALAR_CARA_SEGURA — solo fuentes oficiales, sin el repo pequeno AI-Avatar-Chat.
REM Usa el MuseTalk oficial de Tencent (TMElyralab/MuseTalk, MIT).
REM Mas manual que INSTALAR_CARA.bat, pero con mas revision detras.
REM Requiere: Python 3.10, Git, FFmpeg, NVIDIA 522+, ~15 GB libres en D:.
REM Si ya tienes la instalacion normal en curso, parala con Ctrl+C antes de usar esta.
cd /d "%~dp0.."
echo 1/4 Creando entorno aislado cara\venv-oficial ...
python -m venv venv-oficial
call venv-oficial\Scripts\activate.bat
python -m pip install --upgrade pip
echo 2/4 PyTorch oficial CUDA 11.7 ...
pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu117
echo 3/4 Clonando MuseTalk OFICIAL ...
if not exist musetalk-oficial git clone https://github.com/TMElyralab/MuseTalk.git musetalk-oficial
cd musetalk-oficial
pip install -r requirements.txt
pip install --no-cache-dir -U openmim
mim install mmengine
mim install "mmcv==2.0.1"
mim install "mmdet==3.1.0"
mim install "mmpose==1.1.0"
echo 4/4 Descargando pesos oficiales desde HuggingFace ...
huggingface-cli download TMElyralab/MuseTalk --local-dir models/
cd ..
echo.
echo LISTO. Antes de arrancar, ejecuta COMPROBAR_SEGURIDAD.bat
echo La demo original se arranca con: python app.py --use_float16
echo La conexion con Ollama y la voz Piper se hace en el siguiente paso, contigo.
pause
