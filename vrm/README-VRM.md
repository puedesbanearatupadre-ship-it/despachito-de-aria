# Aria 3D (VRM) — demo en tiempo real

La cara de MuseTalk tarda ~66 s por respuesta porque **genera un vídeo entero**
fotograma a fotograma, y no puede guiñar ni sonreír (solo mueve la boca sobre
una foto fija). Esta demo hace lo contrario: un **modelo 3D VRM que se mueve
en directo en el navegador** — parpadea, guiña, sonríe, saluda y mueve la boca
mientras habla. La respuesta llega en segundos: lo único lento es el modelo de
Ollama pensando, no el vídeo (que aquí no existe).

## Cómo arrancar (en el PC)

1. Copia la carpeta `amigo-virtual` a `D:\11 ni lo se\amigo-virtual` (como siempre).
2. Arranca Ollama (si no está ya en marcha).
3. Doble clic en `scripts\INICIAR.bat` (el de siempre) o en `scripts\INICIAR_VRM.bat`.
4. Abre en el navegador: **http://localhost:8000/vrm/**

La página carga el modelo 3D de ejemplo desde internet (jsDelivr/GitHub), así
que el PC necesita internet la primera vez. El cerebro (Ollama) sigue siendo
local: nada de lo que escribes sale del PC.

## Qué probar

- **Escribe un mensaje** y pulsa Enviar: Aria responde en segundos y la boca
  se mueve mientras habla (voz del navegador, femenina en español si el
  sistema la tiene).
- **🎤 Hablar**: dictado por voz en español (Chrome/Edge; si tu navegador no
  lo admite, el botón sale desactivado y se escribe a mano).
- **😉 Guiñar / 😊 Sonreír / 👋 Saludar**: botones para probar las expresiones
  con un toque. El saludo levanta el brazo derecho; si el modelo no tiene ese
  hueso, sonríe en su lugar.
- **Pídele que guiñe un ojo** en el chat: el modelo puede contestar con una
  etiqueta `[guiño]` al final y la cara la ejecuta sola. También valen
  `[sonríe]`, `[enfado]`, `[triste]` y `[sorpresa]` (como mucho una por
  respuesta, y solo a veces).
- **Girar la cámara**: arrastra con el ratón (o el dedo) sobre el escenario;
  la rueda/pellizco acerca y aleja. La mirada de Aria sigue a la cámara.

## Cambiar el modelo (poner tu Aria)

El modelo de esta demo es el ejemplo oficial de three-vrm
(`VRM1_Constraint_Twist_Sample.vrm`, VRM 1.0, licencia libre de ejemplo).
El archivo `AliciaSolid.vrm` ya no está en el repo oficial, por eso no se usa.

Hay dos formas de poner tu modelo:

**A) Sin tocar código (la fácil):** en la propia página, botón
«📁 Probar mi .vrm» y elige tu archivo `.vrm`. Sirve para probar, pero al
recargar la página vuelve el modelo de ejemplo.

**B) Para siempre:** haz tu Aria en **VRoid Studio** (gratis, de pixiv:
https://vroid.com/studio — descárgalo solo de su web oficial, es un
programa conocido y seguro; pásale el antivirus como a todo lo demás):
pelo negro largo, ropa azul, cara parecida a la guerrera. Al terminar,
exporta como **VRM** (botón Exportar → VRM) y:

1. Copia el archivo, por ejemplo `aria.vrm`, dentro de la carpeta `vrm/`
   (al lado de `index.html`).
2. Abre `vrm/index.html` con el Bloc de notas y cambia la línea del
   principio que dice `const MODEL_URL = 'https://...'` por:
   `const MODEL_URL = './aria.vrm';`
3. Guarda y recarga la página.

También vale cualquier otro archivo `.vrm` (de VRoid Hub, de un amigo, etc.):
mismo procedimiento. Ojo: cada modelo trae sus propias expresiones; si al
tuyo le falta alguna (por ejemplo, no tiene `blinkLeft`), el botón
correspondiente simplemente no hará nada, no se rompe la página. La barra de
arriba muestra qué expresiones trae el modelo cargado.

## Verla en el móvil (para enseñársela a tus amigos)

Sí, se puede: el móvil solo necesita abrir la página; el cerebro sigue en
el PC. Los dos tienen que estar en **la misma Wi-Fi**.

1. En el PC, arranca el servidor para que escuche en la red local.
   Lo fácil: doble clic en `scripts\INICIAR_VRM.bat` (arranca con
   `--host 0.0.0.0`). O en consola: `python backend\app.py --host 0.0.0.0`
2. Averigua la IP del PC: en consola, `ipconfig` y busca «Dirección IPv4»
   (algo como `192.168.1.35`).
3. En el móvil, abre el navegador y ve a `http://192.168.1.35:8000/vrm/`
   (con TU IP, no esa de ejemplo).
4. Habla o escribe: la respuesta la piensa Ollama en el PC y la ves y la
   oyes en el móvil en segundos.

Notas:
- El móvil necesita internet para descargar el modelo 3D y las librerías
  (jsDelivr/GitHub). Una vez cargado, todo lo demás es local.
- El dictado por voz (🎤) funciona en Chrome para Android; en iPhone depende
  del navegador (Safari no lo admite bien, Chrome en iOS tampoco del todo:
  si no sale el micrófono, escribe).
- La voz que oyes es la del propio móvil (speechSynthesis), no la del PC.
- El cerebro (Ollama) no hace falta exponerlo: el móvil habla con el
  servidor Python del PC (`/api/chat`) y es ese servidor el que habla con
  Ollama en `localhost`. Aun así, si algún día apuntas la página directamente
  a Ollama, ahí sí habría que arrancar Ollama con `OLLAMA_HOST=0.0.0.0`.
  Con esta demo, no.
- La página solo funciona en tu red local: fuera de casa no se puede abrir.
  Es lo seguro y lo que queremos.

## Archivos

- `vrm/index.html` — la página entera (3D + chat + voz).
- `vrm/README-VRM.md` — este archivo.
- `backend/app.py` — ahora también sirve `/vrm/` y acepta `modo: "vrm"` en
  `/api/chat` (respuestas cortas + etiquetas de expresión). El chat v1
  (`http://localhost:8000/`) sigue igual que antes.
- `scripts/INICIAR_VRM.bat` — arranca el servidor en `0.0.0.0` para el móvil.

## Versiones fijadas (para que no se rompa mañana)

- three.js **0.180.0** (jsDelivr)
- @pixiv/three-vrm **3.5.5** (jsDelivr, MIT)
- Modelo: `VRM1_Constraint_Twist_Sample.vrm` del repo oficial
  `pixiv/three-vrm` (rama `release`), 10,7 MB, con espejo en jsDelivr si
  falla el enlace principal.
