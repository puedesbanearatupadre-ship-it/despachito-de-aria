# Prueba de la cara — 5 segundos, antes de conectar el chat
1. Arranca Ollama en otra ventana (`ollama serve`) y arranca la cara con `scripts\ARRANCAR_CARA.bat` y abre http://127.0.0.1:7861
2. Cierra DevTools con F12 si te tapa la pantalla. Los errores 404 de manifest.json y las fuentes son solo cosméticos, se ignoran.
3. En «1. Configurar avatar»:
   - Sube `assets\aria-cara.png` en «Tu foto (de frente, sin desviaciones)»
   - En «¿Quién eres?» pega el texto de `cara\personalidad-aria.txt` (Aria, guerrera azul, español natural)
   - Idioma: cambia `en` por `es`
   - Modelo Ollama: deja el que tienes seleccionado (`edtore/qwen3.5-hermes:latest`) para la primera prueba; si habla mal en español, prueba otro de tus 16 modelos
   - Motor de voz: edge-tts. Si pone «No instalado», primero ejecuta `scripts\ARREGLAR_VOZ.bat`, cierra el servidor y vuelve a arrancar.
   - Deja el desplazamiento facial en 0 y el margen en 10 para la primera prueba.
   - Pulsa «Crear avatar» y espera.
4. Ve a la pestaña «2. Chat» y escribe: «Hola, soy Aria» — en realidad escríbele tú a ella, por ejemplo «Hola Aria, ¿qué tal?»
4. Genera el vídeo y míralo entero. Marca lo que veas:

- [ ] Boca sincronizada con el audio
- [ ] Cara reconocible, sin deformar
- [ ] Parpadeo / cabeza natural
- [ ] Voz española, femenina, natural
- [ ] Sin roturas en boca/barbilla
- [ ] Fluido, sin tirones

Si la boca va muy abierta o muy cerrada, cambia `bbox_shift` en
`config-cara.yaml` (-5 a +5) y repite. Si va con tirones, comprueba
que no tienes otro programa usando la GPU y que arrancas con
`--use_float16`.

Solo cuando digas «perfecta» pasamos al cuerpo. El cuerpo no se
instala ni se toca en esta fase.
