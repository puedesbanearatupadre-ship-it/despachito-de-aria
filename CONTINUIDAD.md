# CONTINUIDAD — Despachito de Aria

Documento de traspaso para el Muse que continúe este proyecto. Escrito por Ren
(el Muse de Jose en la cuenta anterior) el 18 de diciembre de 2026, a petición
de Jose, que se muda de cuenta porque se le acaban los créditos aquí.

**Instrucción principal de Jose:** continúa el trabajo siendo totalmente fiel a
lo creado hasta ahora. Sigue el modelo y la línea de este juego. No inventes
ni cambies la estructura: trabaja como si fueras el mismo Ren en otro Muse.

Lee este documento entero antes de tocar nada. Después lee
`despacho/README-DESPACHO.md`, el último `RESUMEN-DESPACHITO-V*.txt` y
`backend/personajes.json`. Antes de tu primera entrega, ejecuta la suite de
verificación de la sección 9 sobre la copia recibida para confirmar que está
íntegra.

---

## 1. Jose: quién es y cómo trabajar con él

- Jose escribe en español, mensajes cortos y directos. A veces dicta y el
  texto llega con errores («mus» por Muse, «decague» por descargue): lee la
  intención por el contexto y devuélvesela en claro.
- Zona horaria Europe/Madrid. PC Windows 10 (RTX 3060 OC 12 GB, i7-10900K
  según cree, 48 GB RAM). Abre los juegos HTML por doble clic desde
  Descargas. Ruta del proyecto en su PC:
  `D:\11 ni lo se\amigo-virtual\amigo-virtual\`
- Es exacto con la fidelidad visual: lo que aprobó debe ser exactamente lo
  entregado. Trabaja a ritmo tranquilo e incremental: entrega avances
  verificados y él los revisa por partes. Corrige rápido y sigue adelante
  cuando el arreglo llega probado.
- Reglas que Jose ha dado (cumplirlas siempre):
  - «Asegúrate antes de decirme»: verifica antes de recomendar o afirmar.
    Nunca des por hecho que algo funciona sin haberlo ejecutado.
  - Seguridad en su PC de trabajo: solo fuentes oficiales; decir fuente y
    riesgo antes de descargar nada; escanear con Windows Defender; nunca
    desactivar el antivirus. Correcciones solo como zip con los archivos
    cambiados, diciendo dónde va cada uno, y cada corrección termina con un
    `RESUMEN-*.txt` corto.
  - No quiere descargas automáticas: ni instaladores ni modelos sin
    preguntar antes (lo dejó claro el 2026-12-17).
  - GitHub en pausa (decisión suya del 2026-12-17): no subir versiones de
    momento. Su cuenta de GitHub es solo para ver o descargar repositorios
    si lo necesitas, o para cuando el proyecto esté terminado. La app de
    GitHub de Muse no puede crear repositorios (403): Jose crea el repo
    vacío y tú subes los archivos y los lees de vuelta para verificar.
  - Aria es un proyecto de entretenimiento personal de Jose contigo, sin
    relación con sus clases ni su academia. No la enmarques como
    herramienta de estudio ni de trabajo.
  - Si dudas algo, pregunta (lo pidió expresamente el 2026-12-12). Ante
    decisiones creativas, Jose a veces delega («haz lo que creas que
    debes»): decide, pero di qué has decidido.

## 2. Qué es el proyecto

«El Despachito de Aria»: una compañera virtual 3D local y gratuita en el PC
de Jose. Aria vive en una oficina 3D (Three.js r160 + three-vrm 3.5.5) con
un camino de tierra hasta la aldea medieval de **Valdaria**: 9 casas
habitables y 9 vecinos con personalidad, memoria y voz propias. Habla con
Ollama en local (sin cuentas ni nube). Tiene memoria permanente visible,
voz española natural, reloj real, día/noche automático, quiz de ESO,
Pomodoro, mapa detallado y una historia que se crea sobre la marcha con
Jose.

Servidor local: `http://localhost:8000/despacho/` (backend Python stdlib).

## 3. Estructura de archivos (no cambiarla)

```
amigo-virtual/
  despacho/
    index.html            <- TODO el 3D y la interfaz, un solo archivo
    README-DESPACHO.md
  backend/
    app.py                <- servidor (solo stdlib + edge-tts opcional)
    personality.json      <- persona de Aria + modelo_ollama
    personajes.json       <- los 9 vecinos (editable por Jose)
  scripts/
    ARRANCAR_ARIA.bat     <- lanzador de un clic (el que se usa)
    INICIAR_DESPACHO.bat  <- arranque simple (sigue funcionando)
    INSTALAR_VOZ_EDGE.bat <- instala edge-tts (voz natural)
    INICIAR_VRM.bat, INICIAR.bat, INSTALAR_VOZ_LOCAL.bat (antiguos)
  memoria/                <- DATOS DE JOSE en su PC: memoria.db, perfil.md,
                             pizarra.txt, voz-cache/. No borrar ni incluir
                             en parches; el servidor los crea si faltan.
  vrm/ web/ cara/         <- experimentos antiguos (prototipos, no tocar
                             salvo que Jose lo pida)
  RESUMEN-DESPACHITO-V*.txt  <- un resumen por versión entregada
  parche-despachito-v*.zip   <- parches entregados
  CONTINUIDAD.md          <- este documento
```

El modelo 3D de Aria y de los vecinos es el VRM de ejemplo de pixiv
(`VRM1_Constraint_Twist_Sample.vrm`), descargado desde CDN (jsdelivr con
respaldo raw.githubusercontent). Pendiente: la guerrera azul propia de Jose
(`aria.vrm` desde VRoid Studio; el botón «Probar mi .vrm» ya existe; la guía
de VRoid se le ofreció y no la ha elegido aún).

## 4. Backend (`backend/app.py`)

Ollama en `localhost:11434`. Modelo en `personality.json`:
`edtorre/qwen3.5-hermes:latest` (9.7B, 6,6 GB, ya descargado en el PC de
Jose). OJO: durante semanas el archivo decía `edtore/...` (una r) y Ollama
devolvía 404: no reintroducir esa errata. Las llamadas a Ollama envían
`"think": False` y `"options": {"num_ctx": 8192}`.

Endpoints:
- `POST /api/chat` {texto} — charla con Aria (personalidad + resumen largo
  + últimas 12 + texto de pizarra en el system prompt).
- `GET /api/historial?n=` — historial visible con fechas.
- `POST /api/memoria/borrar` — olvidar conversación.
- `GET /api/voz?texto=&voz=` — edge-tts (es-ES-ElviraNeural por defecto;
  `voz` validado contra {Elvira, Álvaro}), MP3 con caché en
  `memoria/voz-cache/`; 503 `voz_no_disponible` si falla (la página cae a
  la voz del navegador).
- `GET /api/estado` — {ok, voz_natural, modelo, ollama, modelo_disponible}.
- `POST/GET /api/pizarra` — texto actual de la pizarra (Aria lo conoce y
  responde bien cuando Jose pregunta qué pone).
- `GET /api/personajes`, `POST /api/npc/chat` {personaje, texto},
  `GET /api/npc/historial?personaje=`, `POST /api/npc/olvidar` — chat por
  vecino con personalidad propia y memoria aislada (tabla `npc_charla`).

Reglas del backend que no se deben romper:
- `FILTRO_SIN_ERRORES`: los mensajes de error guardados de Ollama («No
  puedo hablar con Ollama...») y cualquier turno de Aria que mencione
  Ollama NUNCA entran en el contexto del modelo (ni en el resumen ni en
  NPC): Aria los imitaba. Los turnos de Jose siempre se conservan.
- El resumen de memoria larga se regenera en segundo plano cada ≥16 turnos
  nuevos y se inyecta en el system prompt.
- Errores de Ollama distinguidos: 404 = modelo no encontrado (nombrarlo);
  conexión = Ollama no responde. Mensajes claros para Jose, nunca un
  genérico.
- CORS abierto + `API_BASE` absoluto cuando la página se abre como
  file://, para que funcione también sin servidor de archivos (con banner
  ámbar si el servidor no responde).

## 5. Frontend (`despacho/index.html`)

- Sistema de poses: nada de T-pose. Pose relajada (brazos bajados −1,15 rad
  desde la T-pose del VRM), respiración, saludo con brazo a objetivo
  absoluto, sentada con brazos hacia delante, sin T-pose en el primer
  fotograma. Los NPC usan el mismo sistema (idle con respiración, parpadeo,
  cabeza que sigue a Aria, boca que se mueve al hablar).
- Mundo 140×140 m: casa de Aria con exterior y puerta (Salir/Entrar con
  fundido; dentro se oculta la cáscara y fuera se oculta el interior),
  camino de tierra curvo con poste de señales, plaza con pozo, 9 casas
  medievales (entramado de madera, tejados a dos aguas, chimeneas, ventanas
  encendidas de noche, detalle por vecino), bosque en el borde, vallas,
  barriles, farolas (3 PointLight reales fuera).
- Casas habitables: interiores grandes (desde V6.2, ~10×8 m, sin
  proporcionalidad con el exterior), cartel de madera con el nombre en la
  puerta, botón «Entrar» al acercarse o tocar puerta/cartel, «Salir»
  dentro, muebles por rol (horno de Popi, altar de Pinchi, chimenea y mesa
  larga de Don Mariano, armeros de caballeros, percheros de arcos,
  estantes de pociones de Sabina). Los vecinos viven dentro, mirando a la
  puerta.
- NPCs: cada vecino es una instancia VRM completa creada con `parseAsync`
  desde los bytes del .vrm. NUNCA `VRMUtils.clone`: no existe en
  three-vrm 3.5.5; llamarla lanza TypeError y, si un try/catch lo traga, se
  crean 0 personajes sin error visible (fallo real de la V6). Red de
  seguridad: si una instancia falla o sale sin mallas, se construye un
  personaje de repuesto procedural (cápsulas con su ropa y atrezo, misma
  etiqueta, hitbox y animación): un vecino aparece SIEMPRE por cada entrada
  de personajes.json. `frustumCulled=false` en las instancias.
- Interacción NPC: clic en el vecino (esfera de clic invisible r=0,7 m +
  etiqueta clicable) o botón «💬 Hablar con X» a ≤2,5 m. Aria camina hasta
  1,2 m delante, el vecino la mira, se abre el diálogo (saludo hablado la
  primera vez, historial propio, voz propia, «← Volver con Aria», olvidar
  por personaje).
- Movimiento: clic para caminar + WASD + pad táctil; exteriores con
  steering + grafo de rutas Dijkstra (25 nodos); interiores con rectángulo
  + círculos de muebles; guardia anti-bloqueo de 0,8 s.
- Cámara (V6.2): seguimiento suave continuo; la cámara mantiene la
  distancia y el ángulo elegidos por Jose (el seguimiento nunca cambia el
  zoom); al cruzar puertas se conserva la dirección y la distancia se
  ajusta con suavidad al rango del contexto (interior máx. ~8 m, exterior
  máx. 40 m); Aria encuadrada tras cada fundido; cámara sobre el suelo y
  dentro de la habitación al orbitar; vista cenital que restaura el
  encuadre anterior al salir.
- Hotspots interiores (Pizarra, Libros, Ordenador, Ventana, Lectura): solo
  visibles y activables cuando Aria está DENTRO de su casa (V6.2). Fuera o
  en casas ajenas no aparecen.
- Mapa (V6.2): botón «🗺️ Mapa», pergamino con las 9 casas y nombres, casa
  de Aria, camino, plaza y pozo, bosque, vallas, farolas, brújula, escala,
  leyenda, posición de Aria en vivo con dirección, y clic en una casa para
  ir andando hasta su puerta. REGLA DE JOSE: el mapa se dibuja desde los
  mismos datos del mundo (nunca una imagen fija), así que cada cambio del
  terreno lo actualiza solo. Mantén esa arquitectura.
- Barra compacta (V5): «Ir a» ×5, popover Gestos, chips Quiz/Pomodoro,
  popover ··· Más. Etiquetas flotantes sutiles. Día/noche automático según
  la hora real; reloj de pared en hora real.
- Pizarra: el consejo del día se guarda con POST /api/pizarra y se restaura
  al cargar.
- Posición guardada entre sesiones (con campo de casa visitada).

## 6. Reparto definitivo de Valdaria (nombres y aspectos de Jose)

No cambiar nombres, aspectos ni personalidades sin el sí de Jose. Las
descripciones completas (personalidad, saludo, aspecto) viven en
`backend/personajes.json`.

| Vecino | Rol | Aspecto (de Jose) | Carácter |
|---|---|---|---|
| Izan | Caballero del escudo rojo | Chico joven, pelo rizado corto, SIN diadema, capa y penacho rojos | Valiente e impetuoso; entrena en la plaza |
| Edu | Caballero del escudo azul | Chico adolescente, menudo, pelo corto oscuro, gafas | Sereno y estratega; guarda el camino de entrada |
| Leo | Caballero del escudo dorado, capitán | Joven, un poco más alto que Izan y Edu | Orgulloso pero justo; manda la guardia |
| Popi | Monje (Orden del Alba) | Calvo, grande y fuerte, con barba; hábito marrón, capucha bajada | Bonachón y cocinero de la capilla; pan caliente |
| Pinchi | Monje (Orden del Alba) | Barba larga, pelo recogido con coleta; hábito gris, capucha bajada | Callado; campanario y velas; habla en parábolas |
| Don Mariano | Patriarca | Gafas doradas, barba blanca, bastón, túnica blanca y dorada | Fundó Valdaria; conoce todas sus historias; guarda un secreto antiguo (gancho sin definir) |
| Susi | Arquera guardiana | Femenina y guapa; pelo largo liso NEGRO, capa verde elegante | Aguda y bromista; la mejor tiradora del bosque |
| Andrew | Arquero guardián | Grande y fuerte, con pelo y barba | Callado rastreador; frases cortas; nunca falla |
| Sabina | Herbolaria (elección de Ren) | Femenina y guapa; pelo largo ondulado castaño con flor, vestido verde/marrón con delantal, zurrón, frascos, cesta | Curiosa y alegre; remedios de plantas |

Voces: Susi y Sabina → es-ES-ElviraNeural; los demás → es-ES-AlvaroNeural.

Masculinidad (V6.2): el modelo base es femenino, así que los 7 masculinos
llevan pelo corto procedural con línea masculina (pelo largo del modelo
oculto), cuello y hombros anchos, pecho plano (armadura en caballeros),
pantalón y botas, y barbas visibles en Popi, Pinchi, Andrew y Don Mariano.
La cara sigue siendo la del modelo base: los ojos de Jose son el juez
final; si dice que alguno aún se ve femenino, refuerza ese en concreto.

Relaciones (para que la historia fluya): Leo manda, Izan pone el impulso y
Edu la cabeza; Popi alimenta el cuerpo y Pinchi guarda el silencio (oye
cosas desde el campanario que nadie más oye); Susi y Andrew vigilan el
borde del bosque y Sabina entra y sale buscando hierbas; Don Mariano
conecta con todos y su secreto es el hilo que puede unir la historia; Aria
es vecina querida de todos.

## 7. Historia: estado y semillas

La historia se crea **sobre la marcha** con Jose (decisión suya). Existe un
Cuaderno de Valdaria (`CUADERNO-VALDARIA.md` en el paquete de traspaso) con
las fichas de los nueve, las relaciones, una ruta
sugerida de primera visita (Edu en el camino → Don Mariano en la plaza →
Popi → Izan y Leo → Sabina → Susi y Andrew → Pinchi al final) y tres
semillas. **Jose aún no ha elegido semilla**:

- **A. El secreto de Don Mariano.** La campana de Pinchi sonó una noche sin
  que nadie la tocara. Don Mariano sabe por qué, pero solo lo contará a
  quien demuestre que Valdaria le importa: habrá que ganarse su confianza
  hablando con los nueve.
- **B. La guardia joven.** Algo ha cambiado en el camino: huellas que
  Andrew no reconoce y una señal del poste movida. Izan, Edu y Leo tendrán
  que trabajar juntos (impulso, estrategia y mando) con ayuda de Aria y
  Jose.
- **C. La hierba que falta.** A Sabina le ha desaparecido la menta nueva de
  su jardín y Susi jura que nadie ha pasado por el bosque... o casi nadie.
  Historia pequeña y divertida para conocer a todos sin peligro.

El secreto de Don Mariano aún no está definido con Jose: no lo inventes por
tu cuenta; proponlo y que él elija, o deja que nazca jugando.

## 8. Historial de versiones

- V1–V2 (2026-12-11): oficina base, caminar, reloj, día/noche, sentarse y
  pensar, quiz, Pomodoro.
- V3 (2026-12-17): memoria permanente visible (historial con fechas, saludo
  que recuerda la última charla, resumen largo, «🧹 Olvidar
  conversación») y voz natural española (edge-tts Elvira con caché y
  respaldo a la voz del navegador).
- V4: pose relajada sin T-pose, CORS/file:// con banner de servidor caído,
  habitación grande (8,4×6,8 m), rincón de lectura.
- V5: lanzador de un clic `ARRANCAR_ARIA.bat` (Ollama + modelo si falta +
  servidor + navegador + acceso directo), errores de Ollama distinguidos,
  barra compacta con popovers.
- V5.1: modelo corregido a `edtorre/qwen3.5-hermes:latest` (la errata
  «edtore» causaba el 404), `think:false` + `num_ctx 8192`.
- V6: mundo exterior + Valdaria + 9 NPC con chat. FALLÓ en el PC de Jose:
  `VRMUtils.clone` inexistente → 0 aldeanos; casas sin entrada.
- V6.1: instancias `parseAsync` + repuesto procedural garantizado; casas
  habitables (cartel con nombre, Entrar/Salir/Hablar); aldeanos dentro de
  sus casas; filtro anti-imitación de errores; Aria conoce su pizarra.
- V6.2 (entregada el 2026-12-18): interiores grandes (10,4×8,4 m, techo 3,2 m,
  muebles por zonas; las sillas dejaron de ser obstáculo porque creaban un
  bolsillo donde Aria se atascaba); masculinos bien masculinos (pelo largo
  oculto, pelo corto procedural con línea masculina, cuello 1,2, cabeza
  1,05×0,98, pecho/hombros 1,25–1,35 con z 0,75, cadera 0,9, peto de acero
  en caballeros, pantalones y botas por tinte, cinturones, barbas visibles;
  a Don Mariano le faltaba la barba en V6.1 y se le añadió); camino
  despejado (casa de Pinchi movida de (35,5;7) a (32,8;1,2), vallas rehechas
  con huecos; distancia mínima camino-casa 3,27 m y camino-valla 2,63 m,
  verificadas); hotspots interiores solo dentro de casa (`enCasaPropia()`);
  mapa detallado data-driven con clic-para-ir; cámara con seguimiento suave
  sin resets de zoom (causa raíz del fallo anterior: el lerp movía solo el
  objetivo y la distancia cambiaba sola). La verificación cazó y corrigió
  antes de entregar: un `clon.userData` inexistente que habría dejado 0
  aldeanos, la barba ausente de Mariano y un clic del mapa ignorado si Aria
  hacía un gesto.

GitHub: repo privado `gustarestudiar7-del/Lugar-de-Aria` con V3/V4 subidas
(commits V1 `27186da1`, V2 `198a4c20`, V3 `da756cbd`, V4 `8e77de77`).
Subidas en pausa desde V5 por decisión de Jose.

## 9. Verificación obligatoria antes de entregar

Nada se entrega sin ejecutar (lección de la V6: las pruebas estáticas no
bastan; el camino de creación de NPCs nunca se ejecutó contra la librería
real y el fallo llegó a Jose):

1. `node --check` del módulo JS extraído de index.html; `py_compile` de
   app.py; personajes.json válido con 9 entradas.
2. Servidor aislado (copia temporal) + Ollama simulado (stub HTTP): system
   prompts NPC con nombre/personalidad, historiales aislados por personaje,
   olvidar con alcance correcto, errores filtrados de los contextos (Aria y
   NPC) conservando los turnos de Jose, pizarra en el prompt, voz validada
   (Álvaro aceptado, inválida cae a Elvira), regresiones de estado,
   historial, borrar y CORS.
3. Creación de NPCs contra la librería y el modelo REALES (three +
   three-vrm 3.5.5 + el .vrm real en Node): 9/9 instancias con mallas;
   masculinos con pelo largo oculto, pelo corto presente, escalas de huesos
   aplicadas, armadura/barbas presentes; Susi/Sabina intactas; repuesto
   procedural con mallas, cabeza y boca; raycast de hitbox y etiqueta OK.
4. Geometría en Node (bloques puros extraídos): interiores contienen
   spawn/aldeano/acercamiento a 1,2 m fuera de muebles; paseos simulados
   puerta↔aldeano llegan; despeje del camino (ninguna casa ni valla pisa el
   corredor); grafo de rutas alcanza todas las puertas; proyección del mapa
   y hit-tests correctos; matemáticas de cámara (seguimiento converge, la
   distancia se conserva, clamps suaves).
5. Smoke extremo a extremo en jsdom con shim de renderer (que actualiza
   matrices como el real) + servidor real + Ollama simulado: arranca,
   «Aldeanos creados: 9 de 9», entrar en casas, hablar, salir, mapa,
   hotspots solo dentro, cámara siguiendo; 0 errores.
6. Greps: sin nombres antiguos ni erratas (`edtore`, `ruy`, `gonzalo`,
   `anselmo`, `popo`, `pichi`, `rojizo`); `VRMUtils.clone(` solo en
   comentarios que documentan la causa; rasgos previos intactos.

Límite honesto: el 3D no se puede renderizar en el VM. Los números y las
pruebas pasan, pero el atrezo (barbas, escudos, gafas) se coloca por
anatomía de huesos: dilo claramente en cada entrega y pide a Jose que
reporte lo que vea torcido para un parche pequeño.

## 10. Cómo entregar cada versión

- Zip `parche-despachito-vX.Y.zip` SOLO con los archivos cambiados +
  `RESUMEN-DESPACHITO-VX.Y.txt` en el formato de la casa: qué se corrigió o
  añadió, cómo probarlo (lista breve para Jose), qué se verificó, qué debe
  mirar él (solo visual), fuentes y riesgo si hay alguna descarga.
- Adjunta zip y RESUMEN en el chat. Recuérdale cerrar la ventana antigua
  «Servidor de Aria» antes de arrancar (el servidor viejo en memoria no
  tiene los endpoints nuevos) y arrancar con `scripts\ARRANCAR_ARIA.bat`.
- Sin subida a GitHub (pausa vigente). Sin descargas automáticas nuevas.
- Actualiza `despacho/README-DESPACHO.md` con la versión y este documento
  (sección 8 y pendientes) en cada entrega.

## 11. Pendientes abiertos

- Elección de semilla de historia (A/B/C) por Jose; secreto de Don Mariano
  por definir con él.
- Su `aria.vrm` de guerrera azul (VRoid Studio): guía ofrecida, no elegida.
- Recordatorios/rutinas de Aria: ofrecido, no elegido.
- Paquete completo para un amigo: subido a Drive
  (`Despachito-de-Aria-completo.zip`) SIN compartir; Jose cerró el tema (el
  amigo vio a Aria en su PC; no quiere que su amigo instale Ollama/Python/
  modelo). No reactivar sin que lo pida.
- Otros proyectos de Jose (no mezclar con este): CRIATURAS (juego estilo
  Pokémon eliminado el 2026-12-17; rehacer desde cero cuando diga:
  protagonista Jose H, amigo/rival Mariano R, jefe final «Pentium
  Falluto»); Isla Perseo (juego 3D con Nyx por carpeta Drive compartida;
  Ren supervisa y prueba, Jose aprueba).

## 12. Fidelidad: lo que Jose pide de ti

- Sigue el modelo y la línea creados: misma arquitectura (un index.html,
  backend stdlib, personajes.json editable, parches con RESUMEN), mismo
  reparto, misma aldea, mismo tono.
- No inventes estructura nueva ni cambies nombres, aspectos o
  personalidades sin su sí. Las decisiones creativas grandes se le
  proponen con opciones concretas; las pequeñas de oficio las tomas tú y
  las cuentas.
- Cada mejora llega verificada (sección 9) y con sus límites visuales
  dichos en claro. Si algo falla, dilo plainamente, nombra la causa
  comprobada y arregla el mismo día: ese patrón de reparación es el que
  funciona con Jose.
- Responde en español, corto y directo como él, cálido sin florituras.
  Responde a todas sus preguntas apiladas, no solo a la última.
- El mapa se actualiza con el mundo (sección 5): cualquier cambio de
  terreno, casas o caminos debe reflejarse en el mapa en la misma versión.
