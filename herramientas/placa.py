"""Placa de Instagram 1080x1350 (estilo La Hora Cumbre).
Uso: python3 herramientas/placa.py placa.json salida.jpg
placa.json: {"foto":"(opcional) ruta a una foto propia o del dueño","tag":"PUNILLA","titular":"...","bajada":"...","datos":["...","..."],"fuente":"Fuente: ...","fecha":"Sábado 28 de noviembre","opinion":"(opcional)"}
"""
import json, sys, os, subprocess, html, shutil, tempfile, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(sys.argv[1])); out = os.path.abspath(sys.argv[2]); e = html.escape
work = tempfile.mkdtemp(prefix='placa_')
W, H = 1080, 1350
im = Image.new('RGBA', (W, H), (255, 46, 126, 255)); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
for i in range(48):
    a0 = 2 * math.pi * i / 48; a1 = a0 + math.pi / 48
    dr.polygon([(W/2, H*0.45), (W/2 + 3000*math.cos(a0), H*0.45 + 3000*math.sin(a0)), (W/2 + 3000*math.cos(a1), H*0.45 + 3000*math.sin(a1))], fill=(255, 255, 255, 18))
im.alpha_composite(ov); dr = ImageDraw.Draw(im)
dr.polygon([(0,1350),(0,1210),(150,1150),(300,1200),(470,1110),(620,1190),(780,1130),(930,1200),(1080,1150),(1080,1350)], fill=(25,15,20,255))
dr.polygon([(0,1350),(0,1270),(240,1240),(460,1280),(700,1235),(900,1275),(1080,1250),(1080,1350)], fill=(0,0,0,255))
im.convert('RGB').save(f'{work}/fondo.png'); shutil.copy(f'{HERE}/logo.png', f'{work}/logo.png')
foto = d.get('foto')
if foto:
    shutil.copy(os.path.abspath(foto) if os.path.isabs(foto) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), foto), f'{work}/foto' + os.path.splitext(foto)[1])
    fname = 'foto' + os.path.splitext(foto)[1]
datos = ''.join(f"<div class='dato'>{e(x)}</div>" for x in d.get('datos', []))
op = f"<div class='op'><div class='l'>LA MIRADA DE LA HORA CUMBRE</div><div class='t'>{e(d['opinion'])}</div></div>" if d.get('opinion') else ''
page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
html,body{{margin:0}}body{{width:1080px;height:1350px;background:url(fondo.png);position:relative;overflow:hidden;font-family:'Archivo Black'}}
.logo{{position:absolute;left:50px;top:44px;height:150px;transform:rotate(-4deg)}}
.f{{position:absolute;right:50px;top:70px;background:#111;color:#fff;font-size:26px;padding:10px 20px;border-radius:12px}}
.m{{position:absolute;left:60px;right:60px;top:250px}}
.tag{{display:inline-block;background:#111;color:#FF2E7E;font-size:34px;padding:10px 24px;border-radius:12px;letter-spacing:2px}}
.tit{{margin-top:22px;background:#fff;border:9px solid #111;border-radius:28px;box-shadow:14px 16px 0 #111;padding:28px 34px;font-size:62px;line-height:1.08;color:#111}}
.baj{{margin-top:36px;color:#fff;font-family:Poppins;font-weight:700;font-size:36px;line-height:1.25;text-shadow:3px 3px 0 #111}}
.ds{{margin-top:26px;display:flex;flex-direction:column;align-items:flex-start;gap:14px}}
.dato{{background:#111;color:#fff;font-family:Poppins;font-weight:700;font-size:32px;padding:10px 22px;border-radius:14px;border-left:10px solid #fff}}
.op{{position:absolute;left:0;right:0;bottom:150px;background:#111;padding:20px 60px;border-top:7px solid #fff}}
.op .l{{display:inline-block;background:#FF2E7E;color:#fff;font-size:22px;padding:8px 14px;border-radius:8px}}
.op .t{{margin-top:10px;color:#fff;font-family:Poppins;font-weight:700;font-size:32px;line-height:1.2}}
.fu{{position:absolute;left:60px;bottom:40px;color:#fff;font-family:Poppins;font-weight:600;font-size:24px}}
.h{{position:absolute;right:60px;bottom:40px;color:#fff;font-size:26px}}
</style></head><body><img class='logo' src='logo.png'><div class='f'>{e(d.get('fecha',''))}</div>
<div class='m'><div class='tag'>{e(d['tag'])}</div><div class='tit'>{e(d['titular'])}</div><div class='baj'>{e(d.get('bajada',''))}</div><div class='ds'>{datos}</div></div>
{op}<div class='fu'>{e(d.get('fuente',''))}</div><div class='h'>@lahoracumbre</div></body></html>"""
if foto:
    page = page.replace("<img class='logo'", f"<div class='ph' style=\"background-image:url('{fname}')\"></div><div class='phg'></div><img class='logo'")
    page = page.replace('</style>', '''.ph{position:absolute;left:0;top:0;width:1080px;height:640px;background-size:cover;background-position:center}
.phg{position:absolute;left:0;top:0;width:1080px;height:640px;background:linear-gradient(to bottom,rgba(0,0,0,.35),rgba(0,0,0,0) 30%,rgba(0,0,0,0) 70%,rgba(255,46,126,.9))}
.m{top:500px}.tit{font-size:54px;padding:22px 30px}.baj{margin-top:28px;font-size:32px}.ds{margin-top:18px}.dato{font-size:28px}
</style>''')
open(f'{work}/p.html', 'w').write(page)
subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--window-size={W},{H}', f'--screenshot={work}/p.png', f'file://{work}/p.html'], stderr=subprocess.DEVNULL, check=True)
Image.open(f'{work}/p.png').convert('RGB').save(out, quality=92); print('listo', out)
