# La Hora Cumbre — instrucciones de producción

Medio digital de noticias de La Cumbre y el valle de Punilla (Córdoba). Dueño: Damián Lepore.
Este repo es el hosting público de los archivos que se publican y guarda las herramientas de producción.

## Cuentas (conector Windsor.ai for Social Media)
- Instagram @lahoracumbre — connector `instagram`, account `17841455880232411`
- TikTok @.lahoracumbre — se publica por el conector **Buffer** (organización "My organization" `6b0a47bc43223ca0e296da41`, canal TikTok `6b0a480e8541f09ecbcce1f1`). No usar Windsor para TikTok: rechaza los links de GitHub.
- YouTube "La Hora Cumbre" — connector `youtube`, account `130384`
- Links públicos: `https://lahoracumbre26-commits.github.io/lahoracumbre-media/<ruta>` (GitHub Pages tarda 1–2 min en publicar después del push).

## Identidad de marca
Rosa #FF2E7E, blanco y negro; fondo rosa con rayos y montañas negras; logo sticker (`herramientas/logo.png`, grande en `logo_grande.png`); tipografías Archivo Black + Poppins Bold. Las herramientas ya aplican todo esto.

## Línea editorial (pedida por el dueño)
- Los HECHOS van exactos y con fuente: nunca inventar ni deformar hechos, cifras, votos o citas. Cada noticia sale de al menos una fuente verificada en la web el mismo día. Reescribir con palabras propias (no copiar párrafos de otros medios), sin fotos ni videos de terceros.
- La POSTURA va solo en la franja "La mirada de La Hora Cumbre" (campos `opinion` / `voz_op`), presentada como opinión del medio: apoyo a las medidas del Gobierno nacional; crítica a la gestión del Gobierno de Córdoba y a intendentes o medidas progresistas que no se alinean con el liberalismo. Críticas a políticas y gestiones, nunca ataques personales ni acusaciones sin fuente.
- No todas las noticias necesitan opinión (policiales, agenda, cultura van sin).

## Qué noticias elegir (pedido del dueño, 28/11)
- SOLO noticias relevantes para La Cumbre y la zona: primero La Cumbre, después Punilla. Córdoba o Nación únicamente si tienen impacto directo y concreto en los vecinos de La Cumbre/Punilla (tarifas, impuestos que pagan, rutas, servicios, seguridad, medidas que los afectan). Nada de política nacional "de color" (reuniones, internas, declaraciones) ni noticias de otras zonas.
- Clima: SOLO el de La Cumbre, y siempre: una pieza diaria del tiempo en La Cumbre (temperatura, pronóstico; fuente SMN / Meteored / windguru o similar, citada) y toda alerta (amarilla, naranja, roja, viento, tormentas, incendios, calor extremo) que alcance a La Cumbre, cuando salga. Nada de clima de Carlos Paz, Córdoba capital u otras localidades.
- Si no hay nada relevante de la zona, no publicar.

## Fuentes para revisar
El Diario de Carlos Paz, Carlos Paz Vivo, CDM Noticias, El Doce, La Voz, Cadena 3, Hoy Día Córdoba, prensa.cba.gov.ar, municipalidades de Punilla, La Nación, Infobae, NA, TN. Priorizar La Cumbre y Punilla; Córdoba y Nación solo con impacto directo en la zona (ver arriba).

Fuentes locales de La Cumbre pedidas por el dueño (usar solo sus noticias RELEVANTES: hechos con impacto para la comunidad, no saludos, publicidad ni agenda menor):
- **Canal 11 La Cumbre** (Sergio Cepeda, programa "La Actualidad"): web https://www.canal11lacumbre.com.ar/ (sección blog, se actualiza poco), Instagram @canal11lacumbre (más al día: comunicados de EPEC, municipios, Concejos, etc.).
- **Jota FM Sierras de Córdoba** (94.1 / 95.3 / 90.3, Capilla del Monte): web https://www.jotafm.com/noticias, Instagram @radiojotafm, Facebook "Jota fm".
- **FM ConTacto 102.9 La Cumbre**: web https://www.fmcontacto.com.ar/ (es solo radio en vivo y programación, sin sección de noticias), Instagram @fmcontacto102.9 (https://www.instagram.com/fmcontacto102.9/), Facebook https://www.facebook.com/fmcontacto102.9/. Las noticias están en Instagram y Facebook.
Revisar primero la web; si no hay notas del día, mirar sus perfiles públicos de Instagram y Facebook (WebFetch o el navegador, si la sesión tiene uno). Si Instagram pide iniciar sesión, no insistir y seguir con las otras fuentes. Lo que salga de estas cuentas se reescribe con palabras propias, se cita como "Fuente: Canal 11 La Cumbre" / "Fuente: Jota FM" / "Fuente: FM ConTacto", se confirma con otra fuente cuando sea posible y nunca se usan sus fotos ni videos.

## Herramientas (`herramientas/`)
Instalar una vez por sesión: `pip install --break-system-packages piper-tts numpy scipy pillow` (google-chrome y ffmpeg ya están). La voz se descarga sola la primera vez.
- Placa 1080x1350 (ya NO se publica en IG; usarla solo si el dueño la pide para otro uso): `python3 herramientas/placa.py placa.json salida.jpg` (formato en el encabezado del script). Si el dueño manda una foto para una noticia (en el chat de la tanda, en la aprobación o antes), usarla con el campo `"foto"`: va arriba y el titular se monta encima. Usar solo fotos que mande él; nunca fotos bajadas de otros medios o redes.
- Video: `python3 herramientas/producir.py guion.json salida_base --formatos horizontal,vertical` → `salida_base_horizontal.mp4` (YouTube) y `salida_base_vertical.mp4` (Reels, TikTok, Shorts). Ejemplos: `ejemplo_resumen.json` (resumen 21 h, ~3 min) y `ejemplo_short.json` (short de una noticia).
- Guion: escena `intro`, escenas de noticia (`tag`, `titular`, `datos` 2–4 chips cortos, `fuente`, `voz`, opcional `opinion` + `voz_op`) y `outro`. Escribir números en palabras en `voz` ("cuarenta y tres"). Short de ~60 s: intro_seg 0.3 (intro con gancho), outro_seg 2.5, `voz` de 130–150 palabras. Resumen 21 h: 8–12 noticias, 3 min o más.
- Portada de cada video vertical (Reels/TikTok/Shorts), SIEMPRE: `python3 herramientas/portada.py portada.json portada.jpg` con {"etiqueta": "LA CUMBRE" / "PUNILLA" / "RESUMEN DD/MM", "gancho": "3–6 PALABRAS EN MAYÚSCULAS con una [PALABRA] resaltada", "tema": el de la noticia, "foto": opcional si el dueño mandó una}. Después `python3 herramientas/agregar_portada.py video_vertical.mp4 portada.jpg video_final.mp4`: agrega la portada como último cuadro e imprime el thumbnailOffset para TikTok. Subir al repo video_final.mp4 y portada.jpg.
- GANCHO SIEMPRE (pedido del dueño): todo reel arranca con un gancho fuerte, nada de "Esto es La Hora Cumbre". La escena `intro` lleva `"gancho"` (3–7 palabras, una entre [corchetes] se resalta; aparecen palabra por palabra con golpe y flash) y una `voz` de una sola frase que lo dice en voz alta; usar `intro_seg` 0.3. Fórmulas que funcionan para noticias (de /ig-viral, hooks.json): el dato duro ("Treinta y siete grados en La Cumbre este lunes"), la cuenta regresiva ("Desde el lunes cambia X: esto tenés que saber"), el llamado directo ("Vecinos de La Cumbre: esto los afecta"), el superlativo real ("El día más caluroso del año"), el arranque a mitad de la acción. Nunca exagerar ni inventar: el gancho dice un hecho verificado de la nota. El mismo gancho va en la portada.
- COLOR POR NOTICIA: cada escena de noticia lleva `"tema"`: lacumbre (rosa, comunidad/municipio), clima (amarillo), alerta (naranja), policial (rojo), politica (azul), economia (verde), servicios (celeste: luz, agua, rutas, obras), cultura (violeta: turismo, eventos, deportes), luto (gris). Cambia fondo, transiciones, barra de progreso y acentos; en el resumen cambia de color en cada noticia. La portada usa el mismo `"tema"`. Ver `herramientas/temas.py`.
- Animación: el video ya trae barra de progreso, zoom con golpe en cada dato, titular con rebote y sacudida, datos que entran alternados de izquierda y derecha, y transiciones del color de la noticia siguiente.
- Revisar siempre 2–3 cuadros del video con ffmpeg antes de subir (incluir uno del gancho).

## Copy de IG/TikTok (según /ig-caption)
El reel ya trae el gancho, así que el copy es "Job A": primera línea (lo que se ve antes del "más", ≤125 caracteres) con el dato más fuerte y el lugar (ej. "La Cumbre: ..."), sin saludo, sin emoji ni hashtag al principio. Cuerpo de 2–4 párrafos cortos con las palabras que la gente busca escritas normal ("La Cumbre", "Punilla", "clima en La Cumbre"). Una sola invitación al final ("Seguinos para enterarte primero de lo que pasa en La Cumbre" o "Guardalo"), no dos. Fuente. Hasta 5 hashtags específicos en la última línea (#LaCumbre #Punilla ...; nunca #viral, #fyp, #explorepage). Sin links.

## Flujo de publicación
1. Subir los archivos a `AAAA-MM-DD/` en este repo (commit + push), esperar ~90 s.
2. Pedirle aprobación al dueño mostrando la lista de piezas, textos y videos. NO publicar sin su "dale" en esa sesión.
3. Publicar: en Instagram SOLO REELS (`create_video_post` con el video vertical final, share_to_feed true y `cover_url` = link público de la portada .jpg); NO publicar placas/posts de imagen en IG (pedido del dueño, 28/11); YouTube `upload_video` (Shorts: video vertical + "#Shorts" en el título, categoría 25, made_for_kids false, public); TikTok por Buffer: `create_post` con channelId del canal TikTok, schedulingType "automatic", mode "shareNow" (o "customScheduled" con dueAt en -03:00), el copy en `text`, el video vertical final en assets [{video:{url, metadata:{thumbnailOffset: el que imprimió agregar_portada.py}}}] y metadata.tiktok.isAiGenerated true. Verificar con get_post que pase a status "sent" (tarda 1–2 min). Si falla, mandarle el video con SendUserFile para subir a mano. Si YouTube falla por límite de subidas, mandarle el archivo para subir a mano y avisar.
4. Registrar lo publicado en `publicados.json` (fecha, titular, plataformas) para no repetir noticias.
5. Limpieza: borrar carpetas de fecha con más de 7 días que ya estén publicadas.
