# Si algo falla en la cara — qué hacer
Todo esto es solo en tu PC, en `cara\`. Nada toca a Ren.

- Error `numpy.core.multiarray failed to import` / `_ARRAY_API not found` / «A module that was compiled using NumPy 1.x cannot be run in NumPy 2.4.6» → ejecuta `cara\scripts\ARREGLAR_NUMPY.bat`. Baja NumPy a 1.26.4 en el venv. Después vuelve a ejecutar `ARRANCAR_CARA.bat`. El navegador no encontraba la página porque el programa se caía antes de arrancar el servidor.
- El navegador no encuentra http://127.0.0.1:7861 → es síntoma, no la causa: mira el cmd, si se cerró con un error, ese error es el que hay que arreglar. No recargues la página sin mirar el cmd.
- Error `AttributeError: 'torch._C._CudaDeviceProperties' object has no attribute 'total_mem'. Did you mean: 'total_memory'?` en `avatar_chat.py` línea 633 (`check_dependencies`) → ejecuta `cara\scripts\ARREGLAR_TOTAL_MEM.bat`. Cambia `total_mem` por `total_memory` en esa línea, con copia `.bak`. Después vuelve a ejecutar `ARRANCAR_CARA.bat`.
- Error `[FAIL] Face detection: No module named 'musetalk.models'` al pulsar Crear avatar → la carpeta `ai-avatar-chat\musetalk\` no trae la subcarpeta `models\` (en el repo AI-Avatar-Chat solo trae data, loss, utils, whisper). Arreglo: copiar `models\` desde el MuseTalk oficial TMElyralab/MuseTalk. Parche solo con 2 archivos: `ARREGLAR_MUSETALK.bat` + `COMPROBAR_MUSETALK.bat` en `cara\scripts\`.
- Error `[FAIL] Face detection: Failed to import diffusers... huggingface-hub>=0.19.3,<1.0 is required, but found huggingface-hub==2.4.0` → la versión correcta es huggingface-hub==0.30.2 (la de requirements.txt; contenta a transformers <1.0 y a gradio >=0.28.1). NO 0.27.1 (demasiado baja para gradio). Parche `ARREGLAR_MODELOS.bat` lo pone en 0.30.2 con transformers 4.39.2 y diffusers 0.30.2. Causa raíz: download_weights.bat hace `pip install -U huggingface_hub[hf_xet]` y sube el hub a 2.4.0.
- Error `[FAIL] Face detection: Error no file named config.json found in directory models\sd-vae` → falta config.json (547 bytes) y/o diffusion_pytorch_model.bin (335 MB) en models\sd-vae; la descarga con el espejo hf-mirror.com vino incompleta. Arreglo: `COMPROBAR_MODELOS.bat` (lista con tamaños todos los archivos que carga Crear avatar) y `ARREGLAR_MODELOS.bat` (re-descarga solo lo que falta desde huggingface.co oficial, sin subir el hub, sin syncnet). Archivos que carga Crear avatar, en orden: VAE models/sd-vae, UNet models/musetalkV15/unet.pth (3,4 GB) + musetalk.json, Whisper models/whisper (config.json + pytorch_model.bin 151 MB + preprocessor_config.json), FaceParsing models/face-parse-bisent (79999_iter.pth 53 MB + resnet18-5c106cde.pth 47 MB), DWPose models/dwpose/dw-ll_ucoco_384.pth (407 MB).

- `nvidia-smi` no encontrado → instala/actualiza el driver NVIDIA a 522 o más.
- `CUDA out of memory` → arranca con `--use_float16` y cierra otros programas que usen la GPU.
- Error de conexión con Ollama → abre otra ventana y ejecuta `ollama serve`.
- `FFmpeg not found` → descarga FFmpeg de github.com/BtbN/FFmpeg-Builds y añade su carpeta `bin` al PATH. Comprueba con `ffmpeg -version`.
- Cara no detectada → usa una foto frontal, clara, con buena luz. La nuestra, `assets\aria-cara.png`, ya está recortada así.
- Boca rara / muy abierta / muy cerrada → ajusta `bbox_shift` en `config-cara.yaml` (-5 a +5) y repite la prueba de 5 segundos.
- Sin audio → comprueba FFmpeg y que la voz Piper se descargó en `modelos\`.
- Falta espacio → hacen falta ~15 GB libres en D: para modelos y dependencias.

Si te sale un error, cópialo tal cual y me lo pegas aquí. No borres nada
antes de enseñármelo: con el texto del error sé exactamente qué paso falló.

- Voz de hombre (es-ES-AlvaroNeural) en vez de mujer -> en `ai-avatar-chat\avatar_chat.py` el mapa `EDGE_VOICE_MAP` pone `"es": "es-ES-AlvaroNeural"`. Arreglo: `ARREGLAR_VOZ_FEMENINA.bat` (parche `parche-voz-femenina.zip`) lo cambia por `es-ES-ElviraNeural`, con copia `.bak-voz`; hay que cerrar el servidor y volver a arrancar. Ejecutar solo cuando la cara ya funcione.
