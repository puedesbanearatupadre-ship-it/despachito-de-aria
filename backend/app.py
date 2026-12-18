#!/usr/bin/env python3
# Amigo virtual v1 — servidor local, solo librería estándar + Ollama
# Arranca con: python backend/app.py  (o scripts/INICIAR.bat en Windows)
# Sirve web/ en http://localhost:8000 y habla con Ollama en localhost:11434
# v3 (despachito): memoria visible (/api/historial, resumen a largo plazo,
# /api/memoria/borrar) y voz natural con edge-tts (/api/voz, con caché).
# v4 (despachito): cabeceras CORS en todas las respuestas y GET /api/estado,
# para que el despachito funcione también abierto como archivo (file://)
# y pueda avisar si el servidor no está en marcha.
# v5 (despachito): errores de Ollama distinguidos (modelo sin descargar
# frente a Ollama sin responder), /api/estado informa también de Ollama
# y del modelo, y /favicon.ico propio (adiós al 404 en la consola). El
# arranque de un clic vive en scripts/ARRANCAR_ARIA.bat.
# v5.1 (despachito): el modelo se llama edtorre/qwen3.5-hermes (con dos
# erres; la configuración decía «edtore» y Ollama nunca lo encontraba:
# ese era el 404). Las llamadas a Ollama van con think desactivado
# (respuestas rápidas, sin razonamiento previo) y num_ctx 8192 (la
# ventana por defecto de Ollama, 4096, podía truncar charlas largas).
# v6 (despachito): la aldea de Valdaria. Los turnos de error de Ollama
# ya no entran en el contexto del modelo (Aria los imitaba) y su prompt
# le prohíbe hablar de Ollama o de errores técnicos. La pizarra se
# guarda en memoria/pizarra.txt (POST/GET /api/pizarra) y Aria sabe qué
# pone en ella. Nueve personajes con chat propio (/api/npc/*, tabla
# npc_charla, datos en backend/personajes.json) y /api/voz acepta
# ?voz= con lista blanca (Elvira y Álvaro) para dar voz a cada uno.
import argparse, base64, hashlib, json, os, posixpath, re, sqlite3, threading, urllib.error, urllib.parse, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
WEB = BASE / "web"
VRM = BASE / "vrm"
DESPACHO = BASE / "despacho"
MEMORIA = BASE / "memoria"
MEMORIA.mkdir(exist_ok=True)
DB = MEMORIA / "memoria.db"

# Voz natural (edge-tts). Si no está instalado o falla la síntesis
# (necesita internet), /api/voz devuelve un error JSON y el despachito
# usa la voz del navegador, como en la v2.
VOZ_NOMBRE = "es-ES-ElviraNeural"
# v6: voces permitidas para /api/voz?voz= (Aria y las aldeanas usan
# Elvira; los aldeanos, Álvaro). Cualquier otra cosa cae a Elvira.
VOCES_PERMITIDAS = {"es-ES-ElviraNeural", "es-ES-AlvaroNeural"}
VOZ_CACHE = MEMORIA / "voz-cache"
VOZ_MAX_CHARS = 600
VOZ_ETIQUETAS = re.compile(r"\[(guiño|sonríe|enfado|triste|sorpresa)\]", re.IGNORECASE)

# Resumen a largo plazo: se regenera cuando hay al menos estos turnos
# nuevos desde la última vez que se actualizó.
RESUMEN_UMBRAL_TURNOS = 16
RESUMEN_MAX_TURNOS = 80  # turnos que se le pasan al modelo al resumir

# Icono de la pestaña (v5): PNG diminuto (una casita azul) incrustado,
# para que el navegador no pida un favicon.ico inexistente y la consola
# deje de mostrar el 404 de siempre.
FAVICON_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAeklEQVR42mPgFlL4P5CYYdQBow6gRPPXedxgPCAOgFlOqSMYqGE5JY5goJbl5DqCgZqWk+MIBmpbTqojGGhhOSmOYKCV5cQ6Aq8DrJu+UQWPOoBiB/x91gXHhCzDpnbUATRJA8gWEXLYqANGHTDqgKHrgNF+wagD6IEBtejoH5iLurAAAAAASUVORK5CYII="
)

with open(BASE / "backend" / "personality.json", encoding="utf-8") as f:
    CONF = json.load(f)

# v6: personajes de la aldea (backend/personajes.json). Si el archivo
# falta o está roto, el despachito sigue funcionando sin aldeanos.
PERSONAJES = {}
ALDEA = "Valdaria"
try:
    with open(BASE / "backend" / "personajes.json", encoding="utf-8") as f:
        _datos_aldea = json.load(f)
    ALDEA = _datos_aldea.get("aldea") or ALDEA
    for _p in _datos_aldea.get("personajes", []):
        if isinstance(_p, dict) and _p.get("id"):
            PERSONAJES[_p["id"]] = _p
except Exception:
    PERSONAJES = {}

def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS charla (id INTEGER PRIMARY KEY AUTOINCREMENT, quien TEXT, texto TEXT, fecha DATETIME DEFAULT CURRENT_TIMESTAMP)")
    c.execute("CREATE TABLE IF NOT EXISTS resumen (id INTEGER PRIMARY KEY CHECK (id=1), texto TEXT)")
    # v6: charlas con los personajes de la aldea, una conversación por
    # personaje (personaje = id de personajes.json; quien = jose o el id).
    c.execute("CREATE TABLE IF NOT EXISTS npc_charla (id INTEGER PRIMARY KEY AUTOINCREMENT, personaje TEXT, quien TEXT, texto TEXT, fecha DATETIME DEFAULT CURRENT_TIMESTAMP)")
    # Migración v3: la tabla resumen gana el id del último turno resumido
    # y la fecha de actualización. Idempotente y segura en bases viejas.
    columnas = {fila[1] for fila in c.execute("PRAGMA table_info(resumen)")}
    if "ultimo_id" not in columnas:
        c.execute("ALTER TABLE resumen ADD COLUMN ultimo_id INTEGER DEFAULT 0")
    if "actualizado" not in columnas:
        c.execute("ALTER TABLE resumen ADD COLUMN actualizado DATETIME")
    c.commit()
    return c

# v6: los turnos de error de Ollama (y cualquier respuesta de Aria que
# mencione Ollama, imitaciones incluidas) no deben entrar en el
# contexto del modelo: Aria los leía como si los hubiera dicho ella y
# los imitaba («algo anda raro con el sistema...»). Los mensajes de
# Jose se conservan siempre. El historial visible ya filtraba el
# prefijo de error; esto protege también el contexto y el resumen.
FILTRO_SIN_ERRORES = (
    "(quien = 'jose' OR (texto NOT LIKE 'No puedo hablar con Ollama%' "
    "AND texto NOT LIKE '%Ollama%'))"
)

def ultimas(n=12):
    c = db()
    rows = c.execute(
        f"SELECT quien, texto FROM charla WHERE {FILTRO_SIN_ERRORES} ORDER BY id DESC LIMIT ?",
        (n,),
    ).fetchall()
    c.close()
    return list(reversed(rows))

def guardar(quien, texto):
    c = db()
    c.execute("INSERT INTO charla (quien, texto) VALUES (?, ?)", (quien, texto))
    c.commit(); c.close()

# ---------------------------------------------------------------------
# Memoria a largo plazo: resumen de las conversaciones anteriores.
# La tabla `resumen` guarda un único texto (id=1) y el id del último
# turno de `charla` que ya está incorporado en ese resumen.
# ---------------------------------------------------------------------
def resumen_actual():
    """Devuelve (texto, ultimo_id) del resumen guardado, o ('', 0)."""
    c = db()
    fila = c.execute("SELECT texto, ultimo_id FROM resumen WHERE id = 1").fetchone()
    c.close()
    if not fila:
        return "", 0
    return (fila[0] or ""), (fila[1] or 0)

def guardar_resumen(texto, ultimo_id):
    c = db()
    c.execute(
        "INSERT INTO resumen (id, texto, ultimo_id, actualizado) VALUES (1, ?, ?, CURRENT_TIMESTAMP) "
        "ON CONFLICT(id) DO UPDATE SET texto = excluded.texto, ultimo_id = excluded.ultimo_id, "
        "actualizado = CURRENT_TIMESTAMP",
        (texto, ultimo_id),
    )
    c.commit(); c.close()

def quizas_actualizar_resumen():
    """Si hay turnos nuevos suficientes, pide a Ollama un resumen
    actualizado y lo guarda. Nunca lanza: si algo falla, se deja el
    resumen como estaba y se reintentará en el siguiente intercambio."""
    try:
        texto_previo, ultimo_id = resumen_actual()
        c = db()
        # Contar turnos (no restar ids): tras un «Olvidar conversación»
        # los ids siguen creciendo y la resta daría un falso positivo.
        nuevos = c.execute(
            "SELECT COUNT(*) FROM charla WHERE id > ?", (ultimo_id,)
        ).fetchone()[0]
        if nuevos < RESUMEN_UMBRAL_TURNOS:
            c.close()
            return
        filas = c.execute(
            f"SELECT id, quien, texto FROM charla WHERE id > ? AND {FILTRO_SIN_ERRORES} ORDER BY id DESC LIMIT ?",
            (ultimo_id, RESUMEN_MAX_TURNOS),
        ).fetchall()
        c.close()
        filas = list(reversed(filas))
        if not filas:
            return
        nuevo_ultimo_id = filas[-1][0]
        nombre_aria = CONF["nombre"]
        lineas = []
        for _id, quien, texto in filas:
            quien_txt = "Jose" if quien == "jose" else nombre_aria
            lineas.append(f"{quien_txt}: {texto}")
        conversacion = "\n".join(lineas)
        sistema = (
            "Eres el encargado de la memoria a largo plazo de Aria, una compañera virtual. "
            "Tu tarea es mantener un resumen breve y fiel de las conversaciones entre Jose y Aria, "
            "para que Aria recuerde lo importante en futuras charlas."
        )
        pedido = (
            "Actualiza el resumen de la conversación con los turnos nuevos.\n\n"
            f"Resumen anterior:\n{texto_previo if texto_previo else '(todavía no hay resumen)'}\n\n"
            f"Turnos nuevos de la conversación:\n{conversacion}\n\n"
            "Escribe SOLO el resumen actualizado, en español, en tercera persona, con un máximo "
            "de unas 120 palabras. Conserva los datos sobre Jose (gustos, proyectos, rutinas, "
            "cosas que te ha contado) y los temas de los que se ha hablado. No inventes nada "
            "que no aparezca en la conversación. Sin títulos ni listas: un solo párrafo."
        )
        nuevo = ollama_chat([
            {"role": "system", "content": sistema},
            {"role": "user", "content": pedido},
        ]).strip()
        if nuevo:
            guardar_resumen(nuevo, nuevo_ultimo_id)
    except Exception:
        # La memoria a largo plazo es un extra: si Ollama falla, el chat
        # sigue funcionando y el resumen se reintentará más adelante.
        pass

_resumen_lock = threading.Lock()

def actualizar_resumen_en_segundo_plano():
    """Lanza la actualización del resumen en un hilo, sin frenar el chat."""
    def _trabajo():
        if not _resumen_lock.acquire(blocking=False):
            return
        try:
            quizas_actualizar_resumen()
        finally:
            _resumen_lock.release()
    threading.Thread(target=_trabajo, daemon=True).start()

def historial(n=30):
    """Últimos turnos para mostrar en el despachito (del más viejo al
    más nuevo). Las respuestas de error de Ollama no se muestran: no
    son cosas que Aria haya dicho de verdad."""
    c = db()
    filas = c.execute(
        "SELECT quien, texto, fecha FROM charla "
        "WHERE texto NOT LIKE 'No puedo hablar con Ollama ahora mismo%' "
        "ORDER BY id DESC LIMIT ?",
        (n,),
    ).fetchall()
    total = c.execute(
        "SELECT COUNT(*) FROM charla WHERE texto NOT LIKE 'No puedo hablar con Ollama ahora mismo%'"
    ).fetchone()[0]
    c.close()
    mensajes = []
    for quien, texto, fecha in reversed(filas):
        # fecha viene de CURRENT_TIMESTAMP (UTC): se marca con Z para
        # que el navegador la pase a la hora local de Jose.
        fecha_iso = (fecha or "").replace(" ", "T") + "Z" if fecha else None
        mensajes.append({"quien": quien, "texto": texto, "fecha": fecha_iso})
    ultima_fecha = mensajes[-1]["fecha"] if mensajes else None
    return mensajes, total, ultima_fecha

def ollama_chat(mensajes):
    body = json.dumps({"model": CONF["modelo_ollama"], "messages": mensajes, "stream": False, "think": False, "options": {"num_ctx": 8192}}).encode()
    req = urllib.request.Request("http://localhost:11434/api/chat", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["message"]["content"]

# ---------------------------------------------------------------------
# Errores de Ollama (v5): no es lo mismo que Ollama no responda a que
# responda pero falte el modelo (HTTP 404). Cada caso tiene su mensaje
# y su arreglo, para que Jose no tenga que adivinar. Todos los mensajes
# empiezan igual ("No puedo hablar con Ollama ahora mismo") porque el
# historial visible filtra por ese prefijo las respuestas de error.
# ---------------------------------------------------------------------
def mensaje_error_ollama(e):
    modelo = CONF["modelo_ollama"]
    if isinstance(e, urllib.error.HTTPError):
        if e.code == 404:
            return (
                "No puedo hablar con Ollama ahora mismo: el modelo "
                f"«{modelo}» no está descargado en tu Ollama. Ejecuta "
                "scripts\\ARRANCAR_ARIA.bat (lo descarga solo la primera "
                f"vez) o haz `ollama pull {modelo}` en una terminal, y "
                "vuelve a intentarlo."
            )
        return (
            f"No puedo hablar con Ollama ahora mismo (HTTP {e.code}). "
            "Ejecuta scripts\\ARRANCAR_ARIA.bat para dejarlo todo en "
            "marcha y vuelve a intentarlo."
        )
    # URLError, timeouts y errores de conexión: Ollama no contesta.
    return (
        "No puedo hablar con Ollama ahora mismo: Ollama no responde. "
        "Ejecuta scripts\\ARRANCAR_ARIA.bat (arranca Ollama, el modelo "
        "y el servidor de un clic) o arranca Ollama con `ollama serve`, "
        "y vuelve a intentarlo."
    )

def estado_ollama():
    """(ollama_responde, modelo_descargado) para /api/estado. Consulta
    la lista de modelos de Ollama con un timeout corto; cualquier
    fallo cuenta como que Ollama no responde. Nunca lanza."""
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=1.5) as r:
            datos = json.loads(r.read())
    except Exception:
        return False, False
    def normalizar(nombre):
        nombre = (nombre or "").strip()
        return nombre if ":" in nombre else nombre + ":latest"
    buscado = normalizar(CONF["modelo_ollama"])
    for m in datos.get("models", []):
        if normalizar(m.get("name", "")) == buscado:
            return True, True
    return True, False

# ---------------------------------------------------------------------
# Pizarra (v6): el texto que Aria escribe en su pizarra se guarda en
# memoria/pizarra.txt para que sobreviva a los reinicios y para que
# Aria sepa qué pone en ella cuando Jose le pregunta.
# ---------------------------------------------------------------------
PIZARRA_TXT = MEMORIA / "pizarra.txt"
PIZARRA_MAX_CHARS = 300

def pizarra_actual():
    try:
        return PIZARRA_TXT.read_text(encoding="utf-8").strip()
    except Exception:
        return ""

def guardar_pizarra(texto):
    texto = (texto or "").strip()[:PIZARRA_MAX_CHARS]
    try:
        PIZARRA_TXT.write_text(texto, encoding="utf-8")
    except Exception:
        pass
    return texto

# ---------------------------------------------------------------------
# Personajes de la aldea (v6): cada aldeano tiene su propia
# conversación en npc_charla, separada de la de Aria y de los demás.
# ---------------------------------------------------------------------
def npc_ultimas(personaje, n=8):
    c = db()
    rows = c.execute(
        "SELECT quien, texto FROM npc_charla WHERE personaje = ? "
        "AND (quien = 'jose' OR (texto NOT LIKE 'No puedo hablar con Ollama%' "
        "AND texto NOT LIKE '%Ollama%')) ORDER BY id DESC LIMIT ?",
        (personaje, n),
    ).fetchall()
    c.close()
    return list(reversed(rows))

def npc_guardar(personaje, quien, texto):
    c = db()
    c.execute("INSERT INTO npc_charla (personaje, quien, texto) VALUES (?, ?, ?)",
              (personaje, quien, texto))
    c.commit(); c.close()

def npc_historial(personaje, n=30):
    c = db()
    filas = c.execute(
        "SELECT quien, texto, fecha FROM npc_charla WHERE personaje = ? "
        "AND texto NOT LIKE 'No puedo hablar con Ollama ahora mismo%' "
        "ORDER BY id DESC LIMIT ?",
        (personaje, n),
    ).fetchall()
    total = c.execute(
        "SELECT COUNT(*) FROM npc_charla WHERE personaje = ? "
        "AND texto NOT LIKE 'No puedo hablar con Ollama ahora mismo%'",
        (personaje,),
    ).fetchone()[0]
    c.close()
    mensajes = []
    for quien, texto, fecha in reversed(filas):
        fecha_iso = (fecha or "").replace(" ", "T") + "Z" if fecha else None
        mensajes.append({"quien": quien, "texto": texto, "fecha": fecha_iso})
    ultima_fecha = mensajes[-1]["fecha"] if mensajes else None
    return mensajes, total, ultima_fecha

# ---------------------------------------------------------------------
# Voz natural con edge-tts (es-ES-ElviraNeural) y caché en disco.
# Cada frase se sintetiza una vez y queda guardada en memoria/voz-cache/
# con el hash de (voz + texto): las frases repetidas suenan al instante.
# ---------------------------------------------------------------------
def limpiar_texto_voz(texto):
    texto = VOZ_ETIQUETAS.sub("", texto or "")
    texto = re.sub(r"\s{2,}", " ", texto).strip()
    if len(texto) > VOZ_MAX_CHARS:
        corte = texto[:VOZ_MAX_CHARS]
        # Cortar en el último fin de frase (o espacio) antes del límite.
        pos = max(corte.rfind(". "), corte.rfind("! "), corte.rfind("? "))
        if pos < VOZ_MAX_CHARS // 2:
            pos = corte.rfind(" ")
        texto = corte[:pos + 1].strip() if pos > 0 else corte.strip()
    return texto

def ruta_cache_voz(texto, voz=VOZ_NOMBRE):
    clave = hashlib.sha256(f"{voz}\n{texto}".encode("utf-8")).hexdigest()
    return VOZ_CACHE / f"{clave}.mp3"

def sintetizar_voz(texto, voz=VOZ_NOMBRE):
    """Sintetiza `texto` con edge-tts y lo deja en la caché.
    Devuelve la ruta del MP3, o None si no se pudo (sin edge-tts,
    sin internet, etc.). Nunca lanza."""
    if voz not in VOCES_PERMITIDAS:
        voz = VOZ_NOMBRE
    destino = ruta_cache_voz(texto, voz)
    if destino.exists() and destino.stat().st_size > 0:
        return destino
    temporal = None
    try:
        import asyncio
        import edge_tts
        VOZ_CACHE.mkdir(parents=True, exist_ok=True)
        temporal = VOZ_CACHE / f"{destino.stem}.{threading.get_ident()}.tmp.mp3"

        async def _sintetizar():
            comunicador = edge_tts.Communicate(texto, voz)
            await comunicador.save(str(temporal))

        asyncio.run(_sintetizar())
        if not temporal.exists() or temporal.stat().st_size == 0:
            return None
        os.replace(temporal, destino)
        return destino
    except Exception:
        return None
    finally:
        # Sin restos: si la síntesis falló, el temporal no se queda en la caché.
        if temporal is not None:
            try:
                if temporal.exists():
                    temporal.unlink()
            except OSError:
                pass

def voz_disponible():
    try:
        import edge_tts  # noqa: F401
        return True
    except Exception:
        return False

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(WEB), **k)
    def end_headers(self):
        # CORS (v4): el despachito abierto como archivo (file://) tiene
        # origen 'null' y el navegador bloquea sus fetch a /api/* si la
        # respuesta no trae estas cabeceras. Se añaden a TODAS las
        # respuestas (API, archivos y errores) desde este único sitio.
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()
    def do_OPTIONS(self):
        # Preflight CORS: el navegador pregunta antes de un POST con
        # Content-Type application/json desde otro origen (p. ej. file://).
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()
    def translate_path(self, path):
        # La demo 3D vive en amigo-virtual/vrm/ (fuera de web/): servirla
        # en /vrm/ sin tocar el resto de rutas. Igual el despachito.
        p = urllib.parse.urlsplit(path).path
        if p == "/vrm" or p.startswith("/vrm/"):
            rel = posixpath.normpath("/" + p[4:].lstrip("/")).lstrip("/")
            if rel in ("", "."):
                rel = "index.html"
            ruta = (VRM / rel).resolve()
            if str(ruta).startswith(str(VRM.resolve())):
                return str(ruta)
        if p == "/despacho" or p.startswith("/despacho/"):
            rel = posixpath.normpath("/" + p[9:].lstrip("/")).lstrip("/")
            if rel in ("", "."):
                rel = "index.html"
            ruta = (DESPACHO / rel).resolve()
            if str(ruta).startswith(str(DESPACHO.resolve())):
                return str(ruta)
        return super().translate_path(path)
    def do_GET(self):
        partes = urllib.parse.urlsplit(self.path)
        if partes.path == "/favicon.ico":
            # Icono propio (v5): sin esto el navegador pedía un
            # favicon.ico inexistente y la consola mostraba un 404.
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(FAVICON_PNG)))
            self.send_header("Cache-Control", "public, max-age=86400")
            self.end_headers()
            self.wfile.write(FAVICON_PNG)
            return
        if partes.path == "/api/estado":
            # Ping del despachito (v4): confirma que el servidor vive y
            # si la voz natural está instalada, para pintar los avisos.
            # v5: también si Ollama responde y si el modelo está
            # descargado, para el aviso de «a Aria le falta su cerebro».
            ollama_ok, modelo_ok = estado_ollama()
            return self._json({
                "ok": True,
                "voz_natural": voz_disponible(),
                "modelo": CONF["modelo_ollama"],
                "ollama": ollama_ok,
                "modelo_disponible": modelo_ok,
            })
        if partes.path == "/api/historial":
            params = urllib.parse.parse_qs(partes.query)
            try:
                n = int(params.get("n", ["30"])[0])
            except (TypeError, ValueError):
                n = 30
            n = max(1, min(200, n))
            mensajes, total, ultima_fecha = historial(n)
            resumen_texto, _ultimo_id = resumen_actual()
            return self._json({
                "mensajes": mensajes,
                "meta": {"total_mensajes": total, "ultima_fecha": ultima_fecha},
                "resumen": resumen_texto,
            })
        if partes.path == "/api/voz":
            params = urllib.parse.parse_qs(partes.query)
            texto = limpiar_texto_voz(params.get("texto", [""])[0])
            if not texto:
                return self._json({"error": "texto_vacio"}, 400)
            # v6: voz por personaje (?voz=), con lista blanca; una voz
            # no permitida cae a la de Aria en vez de dar error.
            voz = params.get("voz", [VOZ_NOMBRE])[0]
            if voz not in VOCES_PERMITIDAS:
                voz = VOZ_NOMBRE
            ruta = sintetizar_voz(texto, voz)
            if ruta is None:
                return self._json({"error": "voz_no_disponible"}, 503)
            datos = ruta.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(datos)))
            self.send_header("Cache-Control", "public, max-age=31536000")
            self.end_headers()
            self.wfile.write(datos)
            return
        if partes.path == "/api/pizarra":
            # v6: el consejo que hay escrito en la pizarra de Aria,
            # para repintarla al recargar la página.
            return self._json({"texto": pizarra_actual()})
        if partes.path == "/api/personajes":
            # v6: la aldea y sus personajes (para pintar el mundo y
            # saber con quién se puede hablar).
            return self._json({
                "aldea": ALDEA,
                "personajes": [PERSONAJES[k] for k in PERSONAJES],
            })
        if partes.path == "/api/npc/historial":
            params = urllib.parse.parse_qs(partes.query)
            personaje = params.get("personaje", [""])[0]
            if personaje not in PERSONAJES:
                return self._json({"error": "personaje no encontrado"}, 404)
            try:
                n = int(params.get("n", ["30"])[0])
            except (TypeError, ValueError):
                n = 30
            n = max(1, min(200, n))
            mensajes, total, ultima_fecha = npc_historial(personaje, n)
            return self._json({
                "mensajes": mensajes,
                "meta": {"total_mensajes": total, "ultima_fecha": ultima_fecha},
            })
        return super().do_GET()
    def do_POST(self):
        ruta = urllib.parse.urlsplit(self.path).path
        if ruta == "/api/memoria/borrar":
            n = int(self.headers.get("Content-Length", 0))
            if n > 0:
                self.rfile.read(n)
            c = db()
            c.execute("DELETE FROM charla")
            c.execute("DELETE FROM resumen")
            try:
                # Reinicia la numeración de turnos: empezar de cero de verdad.
                c.execute("DELETE FROM sqlite_sequence WHERE name = 'charla'")
            except sqlite3.OperationalError:
                pass
            c.commit(); c.close()
            return self._json({"ok": True})
        if ruta == "/api/chat":
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            texto = (data.get("texto") or "").strip()
            modo = (data.get("modo") or "").strip()
            if not texto:
                return self._json({"error": "texto vacío"}, 400)
            guardar("jose", texto)
            perfil = ""
            p = MEMORIA / "perfil.md"
            if p.exists():
                perfil = p.read_text(encoding="utf-8")
            hist = ultimas(12)
            resumen_texto, _ultimo_id = resumen_actual()
            sistema = (
                f"{CONF['personalidad']}\n"
                f"Te llamas {CONF['nombre']}. Hablas en español.\n"
                f"Lo que recuerdas de Jose: {'; '.join(CONF.get('recuerda_de_jose', []))}\n"
                f"Perfil guardado:\n{perfil}\n"
                # v6: Aria no debe hablar de su «cerebro» técnico ni
                # imitar mensajes de error antiguos.
                "Nunca hables de Ollama, servidores ni errores técnicos: "
                "eso no forma parte de tu mundo. Si no sabes algo, dilo "
                "con naturalidad.\n"
                f"Vives en tu casa al final de un camino de tierra que "
                f"lleva a la aldea de {ALDEA}, donde viven tus vecinos "
                "los aldeanos. Jose te acompaña en tus visitas."
            )
            texto_pizarra = pizarra_actual()
            if texto_pizarra:
                sistema += f"\nEn tu pizarra pone ahora mismo: «{texto_pizarra}»"
            if resumen_texto:
                sistema += (
                    "\nResumen de tus conversaciones anteriores con Jose "
                    "(tu memoria a largo plazo, úsala con naturalidad, sin "
                    f"mencionarla como un resumen):\n{resumen_texto}"
                )
            if modo == "vrm":
                # La demo 3D (vrm/index.html) habla en directo: respuestas
                # cortas y una etiqueta de expresión como mucho, al final.
                sistema += (
                    "\nResponde siempre en 1 a 3 frases cortas, en español, de forma cercana. "
                    "Si te apetece expresar algo con la cara, puedes añadir UNA etiqueta al final "
                    "de tu respuesta, como mucho una por respuesta y solo a veces: [guiño] para "
                    "guiñar un ojo, [sonríe] para sonreír, [enfado] si estás enfadada, [triste] "
                    "si estás triste, [sorpresa] si algo te sorprende. No uses más etiquetas que esas."
                )
            mensajes = [{"role": "system", "content": sistema}]
            for quien, t in hist:
                mensajes.append({"role": "user" if quien == "jose" else "assistant", "content": t})
            try:
                resp = ollama_chat(mensajes)
            except Exception as e:
                # v5: mensaje según la causa (modelo sin descargar,
                # Ollama sin responder...), no un genérico con el
                # error crudo de Python.
                resp = mensaje_error_ollama(e)
                guardar(CONF["nombre"].lower(), resp)
                return self._json({"respuesta": resp, "error": "ollama"})
            guardar(CONF["nombre"].lower(), resp)
            # Intercambio completo: si toca, se actualiza el resumen a
            # largo plazo en segundo plano (sin frenar esta respuesta).
            actualizar_resumen_en_segundo_plano()
            return self._json({"respuesta": resp})
        if ruta == "/api/pizarra":
            # v6: el despachito guarda aquí el consejo que escribe en
            # la pizarra, para que Aria sepa qué pone en ella.
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            return self._json({"ok": True, "texto": guardar_pizarra(data.get("texto") or "")})
        if ruta == "/api/npc/chat":
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            personaje_id = (data.get("personaje") or "").strip()
            texto = (data.get("texto") or "").strip()
            personaje = PERSONAJES.get(personaje_id)
            if personaje is None:
                return self._json({"error": "personaje no encontrado"}, 404)
            if not texto:
                return self._json({"error": "texto vacío"}, 400)
            npc_guardar(personaje_id, "jose", texto)
            sistema = (
                f"{personaje.get('personalidad', '')}\n"
                f"Estás en la aldea de {ALDEA}, en tu mundo. Hablas con "
                "Jose, el amigo de Aria, que la acompaña en su visita. "
                "Aria vive en la casa al final del camino de tierra. "
                "Responde en español, con frases cortas y naturales, "
                "sin salirte de tu papel. Nunca hables de Ollama, "
                "servidores ni errores técnicos: eso no forma parte "
                "de tu mundo."
            )
            mensajes = [{"role": "system", "content": sistema}]
            for quien, t in npc_ultimas(personaje_id, 8):
                mensajes.append({"role": "user" if quien == "jose" else "assistant", "content": t})
            try:
                resp = ollama_chat(mensajes)
            except Exception as e:
                resp = mensaje_error_ollama(e)
                npc_guardar(personaje_id, personaje_id, resp)
                return self._json({"respuesta": resp, "error": "ollama"})
            npc_guardar(personaje_id, personaje_id, resp)
            return self._json({"respuesta": resp})
        if ruta == "/api/npc/olvidar":
            n = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(n) or b"{}")
            personaje_id = (data.get("personaje") or "").strip()
            if personaje_id not in PERSONAJES:
                return self._json({"error": "personaje no encontrado"}, 404)
            c = db()
            c.execute("DELETE FROM npc_charla WHERE personaje = ?", (personaje_id,))
            c.commit(); c.close()
            return self._json({"ok": True})
        return self._json({"error": "no encontrado"}, 404)
    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Amigo virtual v1 — Aria")
    ap.add_argument("--host", default="127.0.0.1",
                    help="Interfaz donde escucha (127.0.0.1 solo este PC; 0.0.0.0 también el móvil en la misma Wi-Fi)")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    print("Aria lista en http://%s:%d  — modelo: %s" % (args.host, args.port, CONF["modelo_ollama"]))
    print("Demo 3D (VRM): http://%s:%d/vrm/" % (args.host, args.port))
    print("Despachito de Aria: http://%s:%d/despacho/" % (args.host, args.port))
    if voz_disponible():
        print("Voz natural (edge-tts, %s): disponible" % VOZ_NOMBRE)
    else:
        print("Voz natural: no instalada (se usará la del navegador). Para instalarla: scripts/INSTALAR_VOZ_EDGE.bat")
    ThreadingHTTPServer((args.host, args.port), H).serve_forever()
