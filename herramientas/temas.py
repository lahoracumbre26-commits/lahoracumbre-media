"""Colores por tipo de noticia (pedido del dueño, 28/11): cada noticia cambia el color del fondo, las transiciones y los acentos.
Usar en el guion el campo "tema" en cada escena de noticia (o en la raíz del guion / portada.json).
Si no hay "tema", se deduce del "tag".
"""
import colorsys
import numpy as np
from PIL import Image

TEMAS = {
    'lacumbre':  '#FF2E7E',  # rosa de marca: La Cumbre, comunidad, municipio
    'clima':     '#FFB000',  # amarillo: tiempo en La Cumbre
    'alerta':    '#FF5A00',  # naranja: alertas (amarilla/naranja/roja), incendios, emergencias
    'policial':  '#E0182D',  # rojo: policiales, accidentes, seguridad
    'politica':  '#2F6BFF',  # azul: política, Concejo, Provincia, Nación
    'economia':  '#10B26C',  # verde: precios, impuestos, tarifas, trabajo
    'servicios': '#00A8D8',  # celeste: cortes de luz/agua, rutas, transporte, obras
    'cultura':   '#8B3DFF',  # violeta: cultura, turismo, eventos, deportes
    'luto':      '#55556A',  # gris: fallecimientos
}
_CLAVES = [('luto', ['MURIÓ', 'FALLEC', 'LUTO', 'DESPEDIDA']),
           ('alerta', ['ALERTA', 'INCENDIO', 'EMERGENCIA', 'TORMENTA']),
           ('clima', ['CLIMA', 'TIEMPO', 'PRONÓSTICO', 'CALOR', 'FRÍO']),
           ('policial', ['POLICIAL', 'SEGURIDAD', 'ACCIDENTE', 'CHOQUE', 'NARCO']),
           ('servicios', ['SERVICIO', 'EPEC', 'AGUA', 'RUTA', 'TRÁNSITO', 'OBRA', 'CORTE']),
           ('economia', ['ECONOM', 'PRECIO', 'IMPUEST', 'TARIFA', 'TRABAJO']),
           ('politica', ['POLÍTICA', 'NACIÓN', 'CÓRDOBA', 'CONCEJO', 'GOBIERNO', 'MUNICIP']),
           ('cultura', ['CULTURA', 'TURISMO', 'AGENDA', 'DEPORTE', 'FIESTA', 'FESTIVAL'])]

def tema_de(s):
    t = (s.get('tema') or '').lower()
    if t in TEMAS: return t
    tag = (s.get('tag') or s.get('etiqueta') or '').upper()
    for k, palabras in _CLAVES:
        if any(p in tag for p in palabras): return k
    return 'lacumbre'

def hex_rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def color(t): return TEMAS.get(t, TEMAS['lacumbre'])
def css(css_txt, t): return css_txt.replace('#FF2E7E', color(t)).replace('#ff2e7e', color(t))

def recolor(im, t):
    """Pasa el rosa del fondo al color del tema, manteniendo rayos, luces y montañas negras."""
    if t == 'lacumbre': return im.convert('RGB')
    r, g, b = [c / 255 for c in hex_rgb(color(t))]
    h2, s2, v2 = colorsys.rgb_to_hsv(r, g, b)
    hsv = np.array(im.convert('RGB').convert('HSV')).astype(np.float32)
    rosa_s = 0.82 * 255
    hsv[..., 0] = h2 * 255
    hsv[..., 1] = np.clip(hsv[..., 1] * (s2 * 255 / rosa_s), 0, 255)
    hsv[..., 2] = hsv[..., 2] * v2
    return Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGB')
