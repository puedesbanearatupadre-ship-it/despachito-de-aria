# Amigo virtual — La guerrera azul
Carpeta de juego en `D:\11 ni lo se\amigo-virtual`
Todo gratis y en local. Nada sale de tu PC salvo lo que tú decidas.

## Qué es la v1 (lista para probar)
- Web local en http://localhost:8000 — abres el navegador y hablas con ella
- Texto y voz: escribes, o pulsas el micro y hablas. Ella responde por escrito y hablando
- Cerebro: Ollama en local (modelo recomendado `qwen2.5:7b-instruct`, español bueno, va bien en RTX 3060)
- Memoria: SQLite en `memoria/memoria.db` + `memoria/perfil.md`. Guarda lo que habláis y un resumen que se le inyecta al modelo en cada charla
- Avatar v1: tu imagen `guerrera.png` con respiración, parpadeo, asentimiento, inclinación de cabeza y boca sincronizada de forma aproximada con la voz (por amplitud de audio). Es el paso rápido para probar la conversación
- Voz v1: voz del navegador (Web Speech, gratis, sin instalar nada). Voz española femenina si está disponible en Windows

## Qué es la v2 (realista de verdad, siguiente paso)
La foto sola no se convierte en un personaje Unreal que mueva los brazos de forma natural. Para eso hay 2 caminos reales, ambos gratis:
1. **Cara realista que habla (recomendado primero): LiveTalking + MuseTalk 1.5**
   LiveTalking es un proyecto open-source que une LLM + TTS + MuseTalk y emite el avatar en tiempo real por WebRTC. MuseTalk 1.5 es MIT, hace lip-sync a 30 fps en una V100 y corre en tu RTX 3060. Cara, labios, parpadeo y cabeza muy naturales a partir de tu foto.
2. **Cuerpo entero 3D que gesticula: TalkingHead (Three.js) + modelo GLB**
   Clase JS open-source que habla con lip-sync en tiempo real, cuerpo entero GLB y animaciones Mixamo (saludar, asentir, señalar, pensar...). Necesita un modelo 3D riggeado con blendshapes ARKit. Se puede crear desde foto con Avaturn (gratis no comercial) o modelarlo en VRoid/Blender. Ready Player Me ya no vale: cerró el 31-ene-2026.
3. **MetaHuman / Unreal Engine 5**: el más realista, pero descarga enorme, proyecto Unreal y mucho trabajo. Solo si quieres ir a por el top después de la v1+v2.

## Instalación en tu PC (Windows 10, una vez)
1. Copia esta carpeta a `D:\11 ni lo se\amigo-virtual`
2. Instala Ollama desde https://ollama.com/download (si no lo tienes)
3. En PowerShell:
   ```
   ollama pull qwen2.5:7b-instruct
   ```
4. Doble clic en `scripts\INICIAR.bat` — abre http://localhost:8000
5. Habla por texto o por voz. Para voz local 100% offline (fase 2): faster-whisper para oír + Piper `es_ES-davefx-medium` para hablar. Está en `scripts\INSTALAR_VOZ_LOCAL.bat` (lo instala, no es obligatorio para la v1).

## Estructura
```
amigo-virtual/
  web/index.html          interfaz, avatar, chat voz/texto
  web/assets/guerrera.png tu imagen base
  backend/app.py          servidor local, llama a Ollama, guarda memoria
  backend/personality.json nombre, personalidad, memoria, modelo
  memoria/                base de datos y perfil (solo en tu PC)
  modelos/                aquí van los modelos de voz/avatar de la v2
  scripts/INICIAR.bat     arranca todo
```

## Cambiar su nombre / personalidad
Edita `backend/personality.json`. No hace falta tocar código.
