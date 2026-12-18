# Seguridad — antes de descargar nada
Regla de Jose, 13-nov-2026: antes de descargar nada, comprobar que está
libre de virus. No liarla, sobre todo porque es el PC de trabajo.
Nadie puede garantizar al 100% que algo está libre de virus, pero a partir
de ahora solo se descarga de fuentes oficiales, se revisa antes de ejecutar
y se escanea con Windows Defender antes de arrancar.

## Qué está descargando ahora mismo INSTALAR_CARA.bat — auditado 13-nov
| Qué | Fuente | Riesgo |
|---|---|---|
| pip / paquetes Python | pypi.org (oficial) | Bajo — repositorio oficial de Python |
| PyTorch 2.0.1 CUDA 11.8 | download.pytorch.org (oficial) | Bajo — web oficial de PyTorch |
| MMLab: mmengine, mmcv, mmdet, mmpose | openmim / MMLab oficial | Bajo — proyecto oficial |
| Modelos MuseTalk 1.5 (~3 GB) | huggingface.co/TMElyralab/MuseTalk | Bajo — repo oficial de Tencent en HuggingFace |
| Ollama | ollama.com (oficial) | Bajo |
| Voz Piper es_ES | huggingface.co/rhasspy/piper-voices | Bajo |
| FFmpeg | github.com/BtbN/FFmpeg-Builds/releases | Bajo — builds oficiales de FFmpeg para Windows |
| AI-Avatar-Chat | github.com/nwclasantha/AI-Avatar-Chat | **MEDIO — punto débil, ver abajo** |

## El punto que te tengo que decir con claridad
AI-Avatar-Chat es un proyecto pequeño: 1 estrella, 11 commits, no es oficial.
Lo elegí porque ya une Ollama + MuseTalk en un solo programa, pero no está
tan revisado por la comunidad como el MuseTalk oficial de Tencent
(github.com/TMElyralab/MuseTalk, MIT, miles de estrellas).
No es un .exe raro ni una web de cracks, es código abierto en GitHub que se
puede leer, pero yo no te lo puedo vender como «revisado por miles de personas».

Por eso, de ahora en adelante:
1. **Antes de descargar algo nuevo, te digo la fuente exacta y el riesgo.**
   Si no es oficial o no está muy usado, te lo digo y decides tú.
2. **Nada de .exe de webs raras, cracks, ni «packs todo en uno».**
   Solo web oficial del proyecto, PyPI, HuggingFace oficial o GitHub oficial.
3. **Antes de arrancar la cara, escaneo con Defender.**
   Ejecuta `cara\scripts\COMPROBAR_SEGURIDAD.bat`. Escanea solo la carpeta
   `D:\11 ni lo se\amigo-virtual` y te dice si encuentra algo.
4. **Si algo te pide desactivar el antivirus, parar. No se hace.**
   Eso es señal de peligro, me lo dices y lo revisamos.

## Si quieres la opción más segura ahora
Puedes parar la instalación actual con Ctrl+C en el cmd y usar
`cara\scripts\INSTALAR_CARA_SEGURA.bat`, que usa solo el MuseTalk oficial
de Tencent y no el repo pequeño. Es un poco más trabajo manual, pero es la
vía con más revisión detrás. Si prefieres seguir con la actual, termina la
descarga y haz el escaneo antes de arrancar — no arranques sin escanear.
