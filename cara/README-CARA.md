# Cara primero — Aria
Decisión de Jose, 13-nov-2026: primero la cara, perfecta, y solo después el cuerpo.
Todo gratis y en local. Nada de esto toca a Ren.

## ¿Por qué no se rompe Ren?
Ren vive en la nube, en otra máquina. Esto vive en tu PC, en
`D:\11 ni lo se\amigo-virtual\cara\`.
- No modifica la configuración de Ren, ni su memoria, ni Gmail, ni Calendar.
- No se ejecuta solo: solo arranca cuando tú haces doble clic en un .bat.
- Usa puertos locales propios: v1 en 8000, cara en 7861. No toca otros programas.
- Todo va en un entorno virtual propio (`cara\venv`). Si borras la carpeta
  `D:\11 ni lo se\amigo-virtual`, Ren sigue exactamente igual.
- Si la cara falla al instalarse, la v1 de texto/voz sigue funcionando.

## El plan de la cara, en 3 pasos
1. **Comprobar el PC** — `scripts\COMPROBAR_PC.bat`
   NVIDIA con 6 GB+ VRAM, Python 3.10, FFmpeg, 15 GB libres en D:.
   Tu RTX 3060 + 48 GB RAM van sobrados para esto.
2. **Instalar la cara** — `scripts\INSTALAR_CARA.bat`
   Crea el venv aislado, instala PyTorch CUDA 11.8, Gradio, MuseTalk
   y descarga los modelos (~3 GB) de HuggingFace. No toca nada fuera de `cara\`.
   Base: AI-Avatar-Chat (Ollama + MuseTalk, local y gratis, pensado para
   6 GB VRAM, RTX 3060 recomendado) + MuseTalk 1.5 oficial de Tencent.
   Flujo: tú hablas/escribes → Whisper → Ollama → Piper español → MuseTalk → vídeo de la cara.
   Ollama corre en CPU/RAM para dejarle la GPU libre a MuseTalk.
   Adaptación nuestra frente a esa base: modelo `qwen2.5:7b-instruct`
   en vez de llama3.1:8b, y Piper `es_ES-davefx-medium` en vez de edge-tts
   (edge-tts necesita internet; Piper es offline).
3. **Probar la cara** — `PRUEBA_CARA.md`
   Primero un vídeo corto de 5 segundos con la cara de Aria y la frase
   «Hola, soy Aria». Solo cuando ese vídeo pase la lista de abajo
   conectamos la cara al chat de la v1. El cuerpo 3D no se toca hasta entonces.

## Qué es «cara perfecta» — lista para dar el visto bueno
- [ ] La boca se mueve con el audio, no va adelantada ni atrasada
- [ ] Se la reconoce: es la misma cara de la guerrera azul, no se deforma
- [ ] Parpadea y mueve un poco la cabeza, no parece una foto pegada
- [ ] La voz suena en español, femenina y natural, no robótica
- [ ] No se le rompe la boca ni la barbilla en las palabras fuertes
- [ ] El vídeo sale fluido, sin tirones, en tu RTX 3060
Si algo falla, se ajusta `bbox_shift` (-5 a +5) y `use_float16`.
Eso está en `config-cara.yaml`.

## Archivos
```
cara/
  README-CARA.md
  config-cara.yaml
  PRUEBA_CARA.md
  assets/aria-cara.png      cara recortada de tu guerrera (512x512)
  assets/aria-cuerpo.png    cuerpo entero, guardado para después
  scripts/COMPROBAR_PC.bat
  scripts/INSTALAR_CARA.bat
  scripts/ARRANCAR_CARA.bat
```
Los modelos (~3 GB) y el venv NO van en el zip: se descargan en tu PC
al instalar, porque pesan demasiado para enviarlos por el chat.
