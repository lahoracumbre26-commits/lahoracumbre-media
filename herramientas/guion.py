# Carga el guion desde guion.json (en la carpeta de trabajo)
import json, os
_d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guion.json')))
ESCENAS = _d['escenas']
FECHA = _d['fecha']                 # ej: "viernes 27 de noviembre"
FECHA_CORTA = _d.get('fecha_corta', FECHA.capitalize())
ETIQUETA = _d.get('etiqueta', 'RESUMEN DEL DÍA')
INTRO = _d.get('intro_seg', 3.75)   # segundos de cortina antes de la primera voz
OUTRO = _d.get('outro_seg', 4.0)
