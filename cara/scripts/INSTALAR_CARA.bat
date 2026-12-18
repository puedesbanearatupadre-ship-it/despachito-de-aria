@echo off
REM INSTALAR_CARA — instala SOLO dentro de D:\11 ni lo se\amigo-virtual\cara
REM No toca a Ren, no toca tu Python del sistema, no toca C:\ salvo lo que tu elijas.
REM Necesita: Python 3.10/3.11, Git, FFmpeg, NVIDIA 522+, ~15 GB libres en D:.
cd /d "%~dp0.."
echo 1/4 Creando entorno aislado cara\venv ...
python -m venv venv
call venv\Scripts\activate.bat
echo 2/4 Instalando PyTorch CUDA 11.8 + dependencias ...
python -m pip install --upgrade pip
pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118
REM Fijar NumPy 1.x: cv2 de este proyecto no funciona con NumPy 2.x (_ARRAY_API not found)
pip install "numpy==1.26.4"
echo 3/4 Clonando la base AI-Avatar-Chat (Ollama + MuseTalk, local y gratis) ...
if not exist ai-avatar-chat git clone https://github.com/nwclasantha/AI-Avatar-Chat.git ai-avatar-chat
cd ai-avatar-chat
pip install -r requirements.txt
pip install --no-cache-dir -U openmim
mim install mmengine
mim install "mmcv==2.0.1"
mim install "mmdet==3.1.0"
mim install "mmpose==1.1.0"
echo 4/4 Descargando modelos MuseTalk 1.5 (~3 GB, HuggingFace) ...
call download_weights.bat
REM download_weights.bat sube huggingface-hub a 2.4.0 (rompe diffusers/transformers)
REM y usa el espejo hf-mirror.com (puede venir incompleto). Volver a la version
REM que fija requirements.txt y comprobar los modelos con COMPROBAR_MODELOS.bat.
pip install "huggingface-hub==0.30.2" "transformers==4.39.2" "diffusers==0.30.2"
cd ..
echo.
echo LISTO. Ahora arranca con scripts\ARRANCAR_CARA.bat
echo Si algo falla, dime el error exacto y lo arreglamos sin tocar la v1.
pause
