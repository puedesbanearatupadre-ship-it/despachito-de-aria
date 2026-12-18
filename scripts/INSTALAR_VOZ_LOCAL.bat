@echo off
REM Voz 100% local y gratis: faster-whisper (oír) + Piper (hablar, voz española)
REM Opcional para la v1 — la v1 ya funciona con la voz del navegador.
REM Requiere Python 3.10+ y pip. Descarga la voz es_ES-davefx-medium.
cd /d "%~dp0.."
python -m pip install -q faster-whisper piper-tts
mkdir modelos 2>nul
echo Descargando voz Piper es_ES-davefx-medium...
curl -L -o modelos\es_ES-davefx-medium.onnx https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx
curl -L -o modelos\es_ES-davefx-medium.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx.json
echo Listo. La voz local queda en modelos\. La v2 (LiveTalking + MuseTalk) la conectaremos encima de esta base.
pause
