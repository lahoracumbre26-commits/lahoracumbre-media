---
name: claude-wrapped
description: Saca tu «Claude Code Wrapped», el resumen de tu año con Claude al estilo Spotify Wrapped, en 4 tarjetas verticales (1080x1920) listas para subir a historias. Lee solo el historial de Claude Code que hay en este ordenador. Úsala cuando escriban «WRAPPED», «mi wrapped de Claude», «saca mi wrapped», «mi Claude Wrapped» o pidan un resumen de su año con Claude Code.
---

# Claude Code Wrapped

Cuatro tarjetas con tu año en Claude Code, sacadas de tu propio historial:

1. **Portada**: tus 4 usos principales con sus horas, mensajes enviados, horas en total y tus skills más usadas.
2. **Mi top de conexiones**: las 5 conexiones (MCP) que más has usado. Si no usas ninguna, sale tu top de herramientas.
3. **Mi <año>**: el día que más hablaste con Claude.
4. **Datos**: mensajes tuyos frente a respuestas de Claude, y cuántos libros ha leído para ayudarte (aproximado).

## Cómo hacerlo

1. Dile en una frase qué vas a hacer y que todo se queda en su ordenador.
2. Ejecuta el script (solo Python 3, sin instalar nada):

   ```bash
   python3 "<carpeta de esta skill>/scripts/wrapped.py"
   ```

   - En Windows, si `python3` no existe, usa `python` o `py`.
   - Opcional: `--anio 2025` para otro año, `--salida <carpeta>` para guardar en otro sitio.
   - Tarda de segundos a un par de minutos según cuánto historial haya. Avisa si va para largo.
3. Guarda las tarjetas en **Escritorio/Mi Claude Wrapped/** (PNG) y abre la carpeta.
4. Contesta con el resumen que imprime el script (solo números) en una tabla corta y dile que ya las puede subir.

## Lo que imprime el script y qué hacer

- `SIN_CHROME`: no hay Chrome/Edge/Chromium para sacar las imágenes. Las tarjetas están en `html/`: dile que las abra
  en el navegador, ponga la ventana en vertical y haga captura (o que instale Google Chrome y vuelva a pedirlo).
- `SIN_DATOS`: no hay mensajes suyos este año en este ordenador. Explícale que el Wrapped sale del historial de
  Claude Code (terminal o pestaña Code de la app), no de los chats de claude.ai.
- `NO_HAY_HISTORIAL`: no existe la carpeta `.claude/projects`; lo mismo que arriba.
- `AVISO_POCOS_DATOS`: funciona, pero los números serán pequeños. Díselo con naturalidad.
- Si el año acaba de empezar y no hay datos, el script usa el año anterior y lo dice.

## Reglas

- **Privado**: todo se calcula en su ordenador; no subas, envíes ni muestres el contenido de ningún mensaje.
  No abras los archivos del historial para leerlos tú: el script ya lo hace y solo devuelve números.
- **Sin inventar**: solo los números que da el script. Los libros son una aproximación (100.000 tokens por libro) y
  la tarjeta ya lo dice.
- **Ojo con el alcance**: Claude Code solo guarda el historial de las últimas semanas en cada ordenador (por defecto,
  unos 30 días). Es «tu Wrapped del historial de este ordenador», no de todo el año si has borrado o cambiado de equipo.
- Si quiere cambiar algo (un texto, quitar una tarjeta, otro año), edita el HTML de `html/` o vuelve a ejecutar
  con la opción que toque. No cambies los números a mano.

## Cómo se calcula (por si pregunta)

- **Mensajes enviados**: lo que escribiste tú (no cuenta avisos del sistema ni resultados de herramientas).
- **Respuestas**: cada bloque de respuesta de Claude en el historial.
- **Horas**: tiempo entre mensajes de cada conversación, sumando solo los huecos de menos de 30 minutos.
- **Usos**: cada conversación va a la categoría con más palabras clave (Contenido, Trabajo, Gimnasio, Estudios,
  Personal); se enseñan las 4 con más horas.
- **Día récord**: el día con más mensajes tuyos, en tu hora local.

Ejemplo de resultado: `references/ejemplo.md`.
