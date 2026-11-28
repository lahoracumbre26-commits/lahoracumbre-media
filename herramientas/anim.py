import os, sys, json, math, subprocess, html, shutil
import numpy as np
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
from guion import ESCENAS, FECHA, FECHA_CORTA, ETIQUETA
VERT = os.environ.get('VERT') == '1'
W, H, FPS = (1080, 1920, 30) if VERT else (1920, 1080, 30)
SUF = '_v' if VERT else ''
TL = json.load(open('timeline.json'))
LD = 'L' + SUF; CD = 'clips2' + SUF
os.makedirs(LD, exist_ok=True); os.makedirs(CD, exist_ok=True)
shutil.copy('fondo' + SUF + '.png', LD + '/fondo.png'); shutil.copy('logo.png', LD + '/logo.png')
e = html.escape

CSS = open('anim' + SUF + '.css').read()
def shoot(name, body, hide_all_but=None):
    css = CSS
    if hide_all_but is not None:
        css += ".ly{visibility:hidden}" + f"#{hide_all_but},#{hide_all_but} *{{visibility:visible}}"
    p = f'{LD}/{name}.html'
    open(p, 'w').write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{body}</body></html>")
    out = f'{LD}/{name}.png'
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--default-background-color=00000000', f'--window-size={W},{H}', f'--screenshot={os.getcwd()}/{out}', f'file://{os.getcwd()}/{p}'],
                   stderr=subprocess.DEVNULL, check=True)
    im = Image.open(out).convert('RGBA'); bb = im.getbbox()
    return (im.crop(bb), bb[0], bb[1]) if bb else None

# ---------- capas globales ----------
bg = Image.open('fondo' + SUF + '.png').convert('RGB').resize((W + 120, H + 68), Image.LANCZOS)
header = shoot('header', f"<img class='logo ly' id='h1' src='logo.png'><div class='fecha ly' id='h2'><div class='a'>{ETIQUETA}</div><div class='b'>{FECHA_CORTA}</div></div>")
titulares = [s['titular'] for s in ESCENAS if 'titular' in s]
tick_txt = '  ●  '.join(titulares) + '  ●  '
from PIL import ImageFont
_f = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 34)
TICK_Y = (H - 58) if not VERT else (H - 330 - 58)
_dd = ImageDraw.Draw(Image.new('RGB', (1, 1)))
_gap = 70; _w = int(sum(_dd.textlength(t, font=_f) + _gap for t in titulares))
_im = Image.new('RGBA', (_w, 50), (0, 0, 0, 0)); _d = ImageDraw.Draw(_im); _x = 0
for t in titulares:
    _d.text((_x, 0), t, font=_f, fill=(255, 255, 255, 255)); _x += _dd.textlength(t, font=_f)
    _c = _x + _gap / 2; _d.ellipse((_c - 9, 16, _c + 9, 34), fill=(255, 46, 126, 255)); _x += _gap
ticker_strip = (_im, 0, TICK_Y)

layers = []
for s in ESCENAS:
    i = len(layers); L = {}
    if s.get('tipo') in ('intro', 'outro'):
        big = ETIQUETA if s['tipo'] == 'intro' else '@lahoracumbre'
        sub = FECHA.upper() if s['tipo'] == 'intro' else 'INSTAGRAM · TIKTOK · YOUTUBE'
        body = f"<div class='center'><img class='ly' id='c1' src='logo.png'><div class='big ly' id='c2'>{big}</div><div class='sub ly' id='c3'>{sub}</div></div>"
        for k in ('c1', 'c2', 'c3'): L[k] = shoot(f'{i}_{k}', body, k)
    else:
        chips = ''.join(f"<div class='dato ly' id='d{k}'>{e(d)}</div>" for k, d in enumerate(s['datos']))
        body = (f"<div class='main'><div class='tag ly' id='tag'>{e(s['tag'])}</div><div class='tit ly' id='tit'>{e(s['titular'])}</div><div class='datos'>{chips}</div></div>"
                f"<div class='fuente ly' id='fte'>{e(s['fuente'])}</div>")
        if s.get('opinion'):
            body += f"<div class='op ly' id='op'><div class='l'>{"LA MIRADA DE LA HORA CUMBRE" if VERT else "LA MIRADA DE<br>LA HORA CUMBRE"}</div><div class='t'>{e(s['opinion'])}</div></div>"
        for k in ['tag', 'tit', 'fte'] + [f'd{k}' for k in range(len(s['datos']))] + (['op'] if s.get('opinion') else []):
            L[k] = shoot(f'{i}_{k}', body, k)
    layers.append(L)
print('capas listas')

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def back(x):
    x = min(1, max(0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def put(fr, lay, dx=0, dy=0, a=1.0, scale=1.0):
    if lay is None or a <= 0.01: return
    im, x, y = lay
    if scale != 1.0:
        w, h = im.size; nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        im = im.resize((nw, nh), Image.BILINEAR); x += (w - nw) // 2; y += (h - nh) // 2
    if a < 0.99:
        al = im.getchannel('A').point(lambda v: int(v * a)); im = im.copy(); im.putalpha(al)
    fr.paste(im, (int(x + dx), int(y + dy)), im)

def wipe(fr, p):
    # p: 0 -> banda tapa todo; avanza de derecha a izquierda. p en [-1,1]: -1 entrando, 0 cubre, 1 salida
    d = ImageDraw.Draw(fr); sk = 300
    off = p * (W + 2 * sk + 400)
    for col, w0, w1 in [((17, 17, 17), -200, W + sk + 200), ((255, 46, 126), -40, W + sk + 40)]:
        x0 = -sk + w0 - off; x1 = w1 - off
        d.polygon([(x0 + sk, 0), (x1 + sk, 0), (x1, H), (x0, H)], fill=col)

def render_scene(idx):
    sc = TL['scenes'][idx]; s = ESCENAS[idx]; L = layers[idx]; dur = sc['dur']
    n = int(round(dur * FPS)); out = f'{CD}/{idx:02d}.mp4'; tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    special = s.get('tipo') in ('intro', 'outro')
    for f in range(n):
        t = f / FPS; T = sc['start'] + t
        ox = 60 + 50 * math.sin(T * 0.25); oy = 34 + 20 * math.cos(T * 0.2)
        fr = bg.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
        if special:
            st = 0.15 if idx == 0 else 0.35
            put(fr, L['c1'], scale=max(0.05, back((t - st) / 0.6)) if t < st + 0.6 else 1 + 0.015 * math.sin((t - st) * 4.2), a=1 if t >= st else 0)
            put(fr, L['c2'], dy=60 * (1 - ease((t - st - 0.5) / 0.4)), a=ease((t - st - 0.5) / 0.3))
            put(fr, L['c3'], dy=60 * (1 - ease((t - st - 0.75) / 0.4)), a=ease((t - st - 0.75) / 0.3))
        else:
            put(fr, header)
            put(fr, L['tag'], dx=-700 * (1 - ease((t - 0.2) / 0.4)), a=1 if t > 0.2 else 0)
            put(fr, L['tit'], dx=1400 * (1 - ease((t - 0.3) / 0.45)), a=1 if t > 0.3 else 0)
            nd = len(s['datos']); step = min(1.6, max(0.5, sc['facts_dur'] * 0.55 / nd))
            for k in range(nd):
                tk0 = 0.95 + k * step
                put(fr, L[f'd{k}'], dy=40 * (1 - ease((t - tk0) / 0.35)), a=ease((t - tk0) / 0.25),
                    scale=1 + 0.08 * max(0, 1 - (t - tk0) / 0.3) if t > tk0 else 1)
            put(fr, L['fte'], a=ease((t - 1.0) / 0.5))
            if 'op' in L:
                ta = sc['op_at']; put(fr, L['op'], dy=260 * (1 - ease((t - ta) / 0.4)), a=1 if t > ta else 0)
            # zócalo con ticker
            put(fr, ticker_lbl)
            im, x, y = ticker_strip; sw = im.size[0]; sx = (330 if not VERT else 300) - ((T * 140) % sw)
            for rep in range(3): fr.paste(im, (int(sx + rep * sw), y), im)
            lab = layers_lbl
            fr.paste(lab[0], (lab[1], lab[2]), lab[0])
        # transiciones
        if idx > 0 and t < 0.35: wipe(fr, ease(t / 0.35))
        if idx < len(ESCENAS) - 1 and t > dur - 0.35: wipe(fr, -1 + ease((t - (dur - 0.35)) / 0.35))
        if idx == len(ESCENAS) - 1 and t > dur - 1.0:
            fr = Image.blend(fr, Image.new('RGB', (W, H)), min(1, (t - (dur - 1.0)) / 1.0))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.rename(tmp, out)

layers_lbl = shoot('tlabel_only', "<div class='tlabel'>LA HORA CUMBRE</div>")
ticker_lbl = shoot('tickbar_only', "<div class='tickbar'></div>")
if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(len(ESCENAS))
    if sys.argv[1:2] == ['preview']:
        pass
    for idx in which:
        render_scene(idx); print('escena', idx, flush=True)
