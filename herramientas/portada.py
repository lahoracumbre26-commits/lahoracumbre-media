"""Portada vertical 1080x1920 para Reels/TikTok/Shorts (estilo La Hora Cumbre).
Uso: python3 herramientas/portada.py portada.json salida.jpg
portada.json: {"etiqueta":"LA CUMBRE" o "RESUMEN 28/11", "gancho":"CHAU SELLOS PARA [MAQUINARIA]", "tema":"lacumbre|clima|alerta|policial|politica|economia|servicios|cultura|luto", "foto":"(opcional) foto que mandó el dueño"}
El "tema" cambia el color del fondo (ver temas.py); usar el mismo tema que la noticia del video.
En "gancho" (3–6 palabras, en mayúsculas) la palabra entre [corchetes] va resaltada en recuadro blanco. Usar \\n para cortar línea.
El texto queda en el centro para que no lo tapen los botones de IG/TikTok y se vea en la grilla 3:4 del perfil.
"""
import json, sys, os, subprocess, html, shutil, tempfile, re
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import temas
d = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2]); work = tempfile.mkdtemp(prefix='portada_')
shutil.copy(f'{HERE}/logo.png', f'{work}/logo.png')
TM = temas.tema_de(d); R, G, B = temas.hex_rgb(temas.color(TM))
temas.recolor(Image.open(f'{HERE}/fondo_v.png'), TM).save(f'{work}/fondo_v.png')
g = html.escape(d['gancho']).replace('\\n', '<br>').replace('\n', '<br>')
g = re.sub(r'\[(.+?)\]', r'<span>\1</span>', g)
n = len(re.sub(r'<.*?>', '', g)); fs = 132 if n <= 22 else 116 if n <= 32 else 100
foto = ''
if d.get('foto'):
    src = d['foto'] if os.path.isabs(d['foto']) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), d['foto'])
    ext = os.path.splitext(src)[1]; shutil.copy(src, f'{work}/foto{ext}')
    foto = f"<div class='ph' style=\"background-image:url('foto{ext}')\"></div><div class='phg'></div>"
page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{{margin:0}}body{{width:1080px;height:1920px;background:url(fondo_v.png);position:relative;overflow:hidden;font-family:'Archivo Black'}}
.ph{{position:absolute;inset:0;background-size:cover;background-position:center}}
.phg{{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.2),rgba({R},{G},{B},.55) 45%,rgba({R},{G},{B},.92) 70%,rgba(0,0,0,.9))}}
img{{position:absolute;left:50%;top:330px;width:600px;transform:translateX(-50%) rotate(-4deg)}}
.d{{position:absolute;left:50%;top:750px;transform:translateX(-50%) rotate(2deg);background:#111;color:#fff;font-size:58px;padding:14px 34px;border-radius:20px;white-space:nowrap}}
.t{{position:absolute;left:70px;right:70px;top:910px;text-align:center;color:#fff;font-size:{fs}px;line-height:1.04;-webkit-text-stroke:7px #111;paint-order:stroke fill;text-shadow:12px 12px 0 #111}}
.t span{{display:inline-block;margin:10px 0;color:#111;background:#fff;-webkit-text-stroke:0;text-shadow:10px 10px 0 #111;padding:4px 24px;border-radius:18px;border:7px solid #111}}
</style></head><body>{foto}<img src="logo.png"><div class="d">{html.escape(d.get('etiqueta',''))}</div><div class="t">{g}</div></body></html>"""
open(f'{work}/p.html', 'w').write(page)
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', '--window-size=1080,1920', f'--screenshot={work}/p.png', f'file://{work}/p.html'], stderr=subprocess.DEVNULL, check=True)
Image.open(f'{work}/p.png').convert('RGB').save(out, quality=92); print('listo', out)
