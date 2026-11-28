import os, sys, json, math, subprocess, html, shutil, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
from guion import ESCENAS, FECHA, FECHA_CORTA, ETIQUETA
import temas
VERT = os.environ.get('VERT') == '1'
W, H, FPS = (1080, 1920, 30) if VERT else (1920, 1080, 30)
SUF = '_v' if VERT else ''
TL = json.load(open('timeline.json')); TOTAL = TL['total']
LD = 'L' + SUF; CD = 'clips2' + SUF
os.makedirs(LD, exist_ok=True); os.makedirs(CD, exist_ok=True)
shutil.copy('fondo' + SUF + '.png', LD + '/fondo.png'); shutil.copy('logo.png', LD + '/logo.png')
e = html.escape
_GUION = json.load(open('guion.json'))

# ---------- tema (color) de cada escena ----------
def _tema_escena(i):
    s = ESCENAS[i]
    if 'titular' in s: return temas.tema_de(s)
    if _GUION.get('tema'): return temas.tema_de({'tema': _GUION['tema']})
    news = [x for x in ESCENAS if 'titular' in x]
    if not news: return 'lacumbre'
    return temas.tema_de(news[0] if s.get('tipo') == 'intro' else news[-1])
TEMA = [_tema_escena(i) for i in range(len(ESCENAS))]
RGB = {t: temas.hex_rgb(temas.color(t)) for t in set(TEMA)}

CSS0 = open('anim' + SUF + '.css').read()
CSS0 += """
.gch{position:absolute;left:60px;right:60px;top:0;bottom:0;display:flex;flex-wrap:wrap;align-content:center;justify-content:center;gap:10px 26px;padding-bottom:%dpx}
.gw{font-size:%dpx;line-height:1.04;color:#fff;-webkit-text-stroke:7px #111;paint-order:stroke fill;text-shadow:10px 10px 0 #111;text-transform:uppercase}
.gw.hl{color:#111;background:#fff;-webkit-text-stroke:0;text-shadow:none;padding:2px 22px;border-radius:18px;border:8px solid #111;box-shadow:12px 12px 0 #111}
.mini{position:absolute;left:50%%;top:%dpx;height:%dpx;transform:translateX(-50%%) rotate(-4deg)}
""" % ((300, 118, 150, 170) if VERT else (80, 96, 40, 150))

def shoot(name, body, hide_all_but=None, tema='lacumbre'):
    css = temas.css(CSS0, tema)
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
_bg0 = Image.open('fondo' + SUF + '.png').convert('RGB').resize((W + 120, H + 68), Image.LANCZOS)
BG = {t: temas.recolor(_bg0, t) for t in set(TEMA)}
header = shoot('header', f"<img class='logo ly' id='h1' src='logo.png'><div class='fecha ly' id='h2'><div class='a'>{ETIQUETA}</div><div class='b'>{FECHA_CORTA}</div></div>")
titulares = [s['titular'] for s in ESCENAS if 'titular' in s]
_f = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 34)
TICK_Y = (H - 58) if not VERT else (H - 330 - 58)
_dd = ImageDraw.Draw(Image.new('RGB', (1, 1)))
def ticker_for(t):
    gap = 70; w = int(sum(_dd.textlength(x, font=_f) + gap for x in titulares)) or 10
    im = Image.new('RGBA', (w, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0
    for tt in titulares:
        d.text((x, 0), tt, font=_f, fill=(255, 255, 255, 255)); x += _dd.textlength(tt, font=_f)
        c = x + gap / 2; d.ellipse((c - 9, 16, c + 9, 34), fill=RGB[t] + (255,)); x += gap
    return (im, 0, TICK_Y)
TICK = {t: ticker_for(t) for t in set(TEMA)}
TLBL = {t: shoot(f'tlabel_{t}', "<div class='tlabel'>LA HORA CUMBRE</div>", tema=t) for t in set(TEMA)}
TBAR = {t: shoot(f'tickbar_{t}', "<div class='tickbar'></div>", tema=t) for t in set(TEMA)}

layers = []
for i, s in enumerate(ESCENAS):
    L = {}; tm = TEMA[i]
    if s.get('tipo') == 'intro' and s.get('gancho'):
        # GANCHO: frase fuerte al arranque, palabra por palabra; [palabra] resaltada
        words = re.findall(r'\[[^\]]+\]|\S+', s['gancho'])
        spans = ''.join(f"<div class='gw ly{' hl' if w.startswith('[') else ''}' id='w{k}'>{e(w.strip('[]'))}</div>" for k, w in enumerate(words))
        body = f"<img class='mini ly' id='mini' src='logo.png'><div class='gch'>{spans}</div>"
        L['mini'] = shoot(f'{i}_mini', body, 'mini', tm)
        L['words'] = [shoot(f'{i}_w{k}', body, f'w{k}', tm) for k in range(len(words))]
        L['hl'] = [w.startswith('[') for w in words]
    elif s.get('tipo') in ('intro', 'outro'):
        big = ETIQUETA if s['tipo'] == 'intro' else '@lahoracumbre'
        sub = FECHA.upper() if s['tipo'] == 'intro' else 'SEGUINOS · INSTAGRAM · TIKTOK · YOUTUBE'
        body = f"<div class='center'><img class='ly' id='c1' src='logo.png'><div class='big ly' id='c2'>{big}</div><div class='sub ly' id='c3'>{sub}</div></div>"
        for k in ('c1', 'c2', 'c3'): L[k] = shoot(f'{i}_{k}', body, k, tm)
    else:
        chips = ''.join(f"<div class='dato ly' id='d{k}'>{e(d)}</div>" for k, d in enumerate(s['datos']))
        body = (f"<div class='main'><div class='tag ly' id='tag'>{e(s['tag'])}</div><div class='tit ly' id='tit'>{e(s['titular'])}</div><div class='datos'>{chips}</div></div>"
                f"<div class='fuente ly' id='fte'>{e(s['fuente'])}</div>")
        if s.get('opinion'):
            body += f"<div class='op ly' id='op'><div class='l'>{'LA MIRADA DE LA HORA CUMBRE' if VERT else 'LA MIRADA DE<br>LA HORA CUMBRE'}</div><div class='t'>{e(s['opinion'])}</div></div>"
        for k in ['tag', 'tit', 'fte'] + [f'd{k}' for k in range(len(s['datos']))] + (['op'] if s.get('opinion') else []):
            L[k] = shoot(f'{i}_{k}', body, k, tm)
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

def wipe(fr, p, col):
    d = ImageDraw.Draw(fr); sk = 300
    off = p * (W + 2 * sk + 400)
    for c, w0, w1 in [((17, 17, 17), -200, W + sk + 200), (col, -40, W + sk + 40)]:
        x0 = -sk + w0 - off; x1 = w1 - off
        d.polygon([(x0 + sk, 0), (x1 + sk, 0), (x1, H), (x0, H)], fill=c)

def shake(t, t0, amp=18, dur=0.28):
    if t < t0 or t > t0 + dur: return 0, 0
    k = 1 - (t - t0) / dur
    return amp * k * math.sin(t * 95), amp * k * math.cos(t * 77)

def progress(fr, T, col):
    d = ImageDraw.Draw(fr); y = 0 if not VERT else 40; h = 14
    d.rectangle((0, y, W, y + h), fill=(17, 17, 17))
    d.rectangle((0, y, int(W * min(1, T / TOTAL)), y + h - 4), fill=col)

def background(tm, T, punch):
    ox = 60 + 50 * math.sin(T * 0.25); oy = 34 + 20 * math.cos(T * 0.2)
    z = 1.0 + 0.035 * (0.5 + 0.5 * math.sin(T * 0.9)) + 0.05 * punch
    cw, ch = int(W / z), int(H / z)
    cx, cy = int(ox + (W - cw) / 2), int(oy + (H - ch) / 2)
    fr = BG[tm].crop((cx, cy, cx + cw, cy + ch))
    return fr.resize((W, H), Image.BILINEAR) if z != 1.0 else fr

def render_scene(idx):
    sc = TL['scenes'][idx]; s = ESCENAS[idx]; L = layers[idx]; dur = sc['dur']; tm = TEMA[idx]; col = RGB[tm]
    n = int(round(dur * FPS)); out = f'{CD}/{idx:02d}.mp4'; tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    hook = 'words' in L
    special = s.get('tipo') in ('intro', 'outro')
    if hook:
        nw = len(L['words']); v0 = sc['voice'][0][1] - sc['start'] if sc['voice'] else 0.1
        vdur = max(0.8, dur - v0 - 0.45); wstep = min(0.42, vdur * 0.8 / max(1, nw))
        wt = [max(0.05, v0 - 0.05) + k * wstep for k in range(nw)]
    nd = len(s.get('datos', []))
    if not special:
        step = min(1.6, max(0.5, sc['facts_dur'] * 0.55 / max(1, nd)))
        dt = [0.95 + k * step for k in range(nd)]
    for f in range(n):
        t = f / FPS; T = sc['start'] + t
        if hook:
            punch = max([max(0, 1 - (t - x) / 0.25) for x, h in zip(wt, L['hl']) if h and t >= x] or [0])
            sx, sy = (0, 0)
            for x, h in zip(wt, L['hl']):
                if h: a, b = shake(t, x, 26, 0.35); sx += a; sy += b
            fr = background(tm, T, punch)
            put(fr, L['mini'], a=ease(t / 0.25))
            for k, lay in enumerate(L['words']):
                tk = wt[k]
                if t < tk: continue
                sc_ = back((t - tk) / 0.22) if t < tk + 0.22 else 1 + (0.03 * math.sin((t - tk) * 6) if L['hl'][k] else 0)
                put(fr, lay, dx=sx, dy=sy, scale=max(0.05, sc_))
            for x, h in zip(wt, L['hl']):
                if h and x <= t < x + 0.1: fr = Image.blend(fr, Image.new('RGB', (W, H), (255, 255, 255)), 0.55)
        elif special:
            fr = background(tm, T, 0)
            st = 0.15 if idx == 0 else 0.35
            put(fr, L['c1'], scale=max(0.05, back((t - st) / 0.6)) if t < st + 0.6 else 1 + 0.015 * math.sin((t - st) * 4.2), a=1 if t >= st else 0)
            put(fr, L['c2'], dy=60 * (1 - ease((t - st - 0.5) / 0.4)), a=ease((t - st - 0.5) / 0.3))
            put(fr, L['c3'], dy=60 * (1 - ease((t - st - 0.75) / 0.4)), a=ease((t - st - 0.75) / 0.3))
        else:
            punch = max([max(0, 1 - (t - x) / 0.3) for x in [0.3] + dt if t >= x] or [0])
            fr = background(tm, T, punch * 0.6)
            sx, sy = shake(t, 0.3 + 0.38, 16, 0.25)
            put(fr, header)
            put(fr, L['tag'], dx=-700 * (1 - back((t - 0.2) / 0.4)), a=1 if t > 0.2 else 0)
            tsc = 0.55 + 0.45 * back((t - 0.3) / 0.38) if t < 0.68 else 1 + 0.012 * math.sin((t - 0.68) * 2.6)
            put(fr, L['tit'], dx=sx, dy=sy, a=1 if t > 0.3 else 0, scale=max(0.05, tsc))
            act = max([k for k in range(nd) if t >= dt[k]] or [-1])
            for k in range(nd):
                tk0 = dt[k]; side = -1 if k % 2 == 0 else 1
                if t < tk0: continue
                put(fr, L[f'd{k}'], dx=side * 900 * (1 - back((t - tk0) / 0.38)),
                    scale=(1 + 0.025 * math.sin((t - tk0) * 7)) if k == act and t < tk0 + 1.6 else 1)
            put(fr, L['fte'], a=ease((t - 1.0) / 0.5))
            if 'op' in L:
                ta = sc['op_at']; ox_, oy_ = shake(t, ta + 0.4, 14, 0.25)
                put(fr, L['op'], dx=ox_, dy=260 * (1 - back((t - ta) / 0.45)) + oy_, a=1 if t > ta else 0)
            put(fr, TBAR[tm])
            im, x, y = TICK[tm]; sw = im.size[0]; tx = (330 if not VERT else 300) - ((T * 140) % sw)
            for rep in range(3): fr.paste(im, (int(tx + rep * sw), y), im)
            lab = TLBL[tm]; fr.paste(lab[0], (lab[1], lab[2]), lab[0])
        progress(fr, T, col)
        # transiciones con el color de la noticia que entra / sale
        if idx > 0 and t < 0.35: wipe(fr, ease(t / 0.35), col)
        if idx < len(ESCENAS) - 1 and t > dur - 0.35: wipe(fr, -1 + ease((t - (dur - 0.35)) / 0.35), RGB[TEMA[idx + 1]])
        if idx == len(ESCENAS) - 1 and t > dur - 1.0:
            fr = Image.blend(fr, Image.new('RGB', (W, H)), min(1, (t - (dur - 1.0)) / 1.0))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.rename(tmp, out)

if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(len(ESCENAS))
    for idx in which:
        render_scene(idx); print('escena', idx, flush=True)
