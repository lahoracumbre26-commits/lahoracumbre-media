#!/usr/bin/env python3
"""Claude Code Wrapped: lee tu historial local de Claude Code y saca 4 tarjetas 1080x1920.

Uso:
  python3 wrapped.py                    # año actual, guarda en el Escritorio/Mi Claude Wrapped
  python3 wrapped.py --anio 2026 --salida /otra/carpeta --no-abrir

Todo pasa en tu ordenador: no se envía nada a ningún sitio y no se imprime
el contenido de ningún mensaje. Solo Python 3 (sin instalar nada).
"""
import argparse
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from string import Template

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"
SAL = "#F0A58C"
MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
               "septiembre", "octubre", "noviembre", "diciembre"]

CATEGORIAS = [
    ("Contenido", r"reel|guion|guión|youtube|v[íi]deo|instagram|tiktok|edici|subt[íi]tulo|miniatura|post|carrusel|contenido"),
    ("Trabajo", r"client|venta|propuesta|llamada|lead|crm|factur|n8n|supabase|agente|landing|presupuesto|reuni[óo]n|negocio|email|correo"),
    ("Gimnasio", r"gimnasio|\bgym\b|entren|rutina|dieta|prote[íi]na|calor[íi]as|m[úu]sculo|ejercicio"),
    ("Estudios", r"examen|apuntes|asignatura|estudi|universidad|clase|temario"),
    ("Personal", r"viaje|piso|familia|m[ée]dico|banco|invers|coche|vacaciones|casa|regalo"),
]
CAT_RE = [(n, re.compile(p, re.I)) for n, p in CATEGORIAS]

SKILLS_FUERA = {"update-config", "keybindings-help", "init", "fewer-permission-prompts", "statusline-setup",
                "loop", "schedule", "simplify", "code-review", "security-review"}

# Conexiones conocidas: nombre bonito, color, logo (si hay svg en assets/logos)
MARCAS = {
    "supabase": ("Supabase", "#3ECF8E", "supabase"), "n8n": ("n8n", "#EA4B71", "n8n"),
    "telegram": ("Telegram", "#29A9EB", "telegram"), "gmail": ("Gmail", "#EA4335", "gmail"),
    "metapilot": ("Metapilot", "#1877F2", None), "playwright": ("Playwright", "#2EAD33", None),
    "notion": ("Notion", "#3B3B3B", None), "github": ("GitHub", "#24292F", None),
    "figma": ("Figma", "#A259FF", None), "slack": ("Slack", "#4A154B", None),
    "canva": ("Canva", "#00C4CC", None), "miro": ("Miro", "#E8B800", None),
    "stripe": ("Stripe", "#635BFF", None), "vercel": ("Vercel", "#111111", None),
    "linear": ("Linear", "#5E6AD2", None), "zapier": ("Zapier", "#FF4F00", None),
    "airtable": ("Airtable", "#18BFFF", None), "hubspot": ("HubSpot", "#FF7A59", None),
    "google": ("Google", "#4285F4", None), "drive": ("Drive", "#1FA463", None),
    "calendar": ("Calendar", "#4285F4", None), "fal": ("fal", "#7C3AED", None),
    "lovable": ("Lovable", "#FF4D8D", None), "context7": ("Context7", "#0EA5E9", None),
    "zernio": ("Zernio", "#7C5CFF", None), "vidiq": ("vidIQ", "#E8384F", None),
    "claude": ("Chrome", "#4285F4", None),  # claude-in-chrome
}
PALETA = ["#3A86FF", "#FF006E", "#2EC4B6", "#8338EC", "#FB5607", "#06D6A0", "#EF476F", "#118AB2"]

HERRAMIENTAS = {
    "Bash": "Terminal", "Read": "Leer archivos", "Edit": "Editar archivos", "Write": "Crear archivos",
    "Grep": "Buscar en archivos", "Glob": "Buscar archivos", "WebSearch": "Buscar en la web",
    "WebFetch": "Leer webs", "Task": "Agentes", "Agent": "Agentes", "TodoWrite": "Listas de tareas",
    "Skill": "Skills", "NotebookEdit": "Notebooks", "MultiEdit": "Editar archivos",
}


def corta(t, n=18):
    return t if len(t) <= n else t[:n - 1] + "…"


def miles(n):
    return f"{int(round(n)):,}".replace(",", ".")


def a_local(ts):
    try:
        d = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone()
    except Exception:
        return None


def texto_usuario(msg):
    c = (msg or {}).get("content")
    if isinstance(c, str):
        s = c.strip()
        return None if (not s or s.startswith("<")) else s
    return None


def servidor_mcp(nombre):
    partes = nombre.split("__")
    if len(partes) < 3:
        return None
    s = partes[1]
    for pre in ("plugin_", "claude_ai_"):
        if s.startswith(pre):
            s = s[len(pre):]
    s = re.split(r"[-_]", s)[0]
    return s.lower() or None


def bonito_skill(s):
    s = s.split(":")[-1]
    siglas = {"api": "API", "ia": "IA", "ai": "AI", "dl": "DL", "pdf": "PDF", "seo": "SEO", "mcp": "MCP",
              "ui": "UI", "ux": "UX", "yt": "YT", "cli": "CLI", "docx": "DOCX", "pptx": "PPTX", "xlsx": "XLSX"}
    pal = [siglas.get(p.lower(), p[:1].upper() + p[1:]) for p in re.split(r"[-_ ]+", s) if p]
    pal = ["YouTube" if p.lower() == "youtube" else p for p in pal]
    # «Downloader» -> lo dejamos tal cual; recorta nombres muy largos
    t = " ".join(pal)
    return t if len(t) <= 22 else t[:21] + "…"


def carpeta_proyectos():
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    cands = [Path(env) / "projects"] if env else []
    cands.append(Path.home() / ".claude" / "projects")
    for c in cands:
        if c.is_dir():
            return c
    return None


def leer(anio):
    base = carpeta_proyectos()
    if not base:
        return None
    archivos = sorted(base.glob("*/*.jsonl"))
    st = dict(mensajes=0, respuestas=0, sesiones=set(), horas=0.0, por_dia=Counter(),
              mcp=Counter(), herramientas=Counter(), skills=Counter(), tokens=0, archivos=len(archivos))
    texto_sesion = defaultdict(Counter)   # sesion -> conteo de categorías
    horas_sesion = defaultdict(float)
    vistos = set()
    for f in archivos:
        marcas = []   # (datetime, sesion)
        try:
            fh = open(f, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for linea in fh:
                if '"user"' not in linea and '"assistant"' not in linea:
                    continue
                try:
                    r = json.loads(linea)
                except Exception:
                    continue
                tipo = r.get("type")
                if tipo not in ("user", "assistant"):
                    continue
                d = a_local(r.get("timestamp") or "")
                if not d or d.year != anio:
                    continue
                sid = r.get("sessionId") or f.stem
                marcas.append((d, sid))
                st["sesiones"].add(sid)
                msg = r.get("message") or {}
                if tipo == "user":
                    t = texto_usuario(msg)
                    if t:
                        st["mensajes"] += 1
                        st["por_dia"][d.date()] += 1
                        for n, rx in CAT_RE:
                            k = len(rx.findall(t))
                            if k:
                                texto_sesion[sid][n] += k
                else:
                    st["respuestas"] += 1
                    mid = msg.get("id")
                    u = msg.get("usage") or {}
                    if mid not in vistos:
                        if mid:
                            vistos.add(mid)
                        st["tokens"] += (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
                    for b in msg.get("content") or []:
                        if not isinstance(b, dict) or b.get("type") != "tool_use":
                            continue
                        nom = b.get("name") or ""
                        if nom.startswith("mcp__"):
                            s = servidor_mcp(nom)
                            if s:
                                st["mcp"][s] += 1
                        else:
                            st["herramientas"][nom] += 1
                        if nom == "Skill":
                            sk = str((b.get("input") or {}).get("skill") or "").strip()
                            if sk and sk.split(":")[-1] not in SKILLS_FUERA:
                                st["skills"][sk.split(":")[-1]] += 1
        marcas.sort(key=lambda x: x[0])
        for (a, _), (b, sid) in zip(marcas, marcas[1:]):
            g = (b - a).total_seconds()
            if 0 < g < 1800:
                horas_sesion[sid] += g / 3600
    st["horas"] = sum(horas_sesion.values())
    cats = Counter()
    for sid, h in horas_sesion.items():
        c = texto_sesion.get(sid)
        cats[c.most_common(1)[0][0] if c else "Otros"] += h
    st["categorias"] = cats
    return st


# ---------- dibujo ----------
def svg_path():
    return re.search(r'<path d="([^"]+)"', (ASSETS / "claude-logo.svg").read_text(encoding="utf-8")).group(1)


def logo_claude(size, color):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24"><path d="{svg_path()}" fill="{color}"/></svg>'


def logo_marca(nombre, size, color):
    s = (ASSETS / "logos" / f"{nombre}.svg").read_text(encoding="utf-8")
    p = "".join(re.findall(r'<path[^>]*d="[^"]+"[^>]*/?>', s))
    p = re.sub(r'fill="[^"]*"', "", p).replace("<path", f'<path fill="{color}"')
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    return f'<svg width="{size}" height="{size}" viewBox="{vb}">{p}</svg>'


def ajusta(texto, ancho, maximo, k=0.62):
    """Tamaño de letra para que `texto` quepa en `ancho` px (Inter negrita ≈ k·tamaño por carácter)."""
    return int(min(maximo, ancho / max(1, len(texto) * k)))


POS = {  # x, y, lado, giro, capa (calco del top de álbumes)
    5: [(120, 260, 400, -3, 5), (480, 300, 340, 4, 4), (180, 600, 300, -6, 6), (460, 610, 320, 3, 7), (740, 560, 270, 7, 3)],
    4: [(150, 270, 400, -3, 5), (520, 300, 360, 4, 4), (210, 610, 320, -6, 6), (520, 620, 330, 3, 7)],
    3: [(140, 290, 420, -4, 5), (560, 320, 380, 5, 4), (350, 600, 340, -3, 6)],
    2: [(170, 330, 440, -4, 5), (520, 400, 400, 5, 6)],
    1: [(310, 300, 460, -3, 5)],
}


def tile(item, pos, i):
    nombre, _, logo, color = item
    x, y, s, rot, z = pos
    if logo and (ASSETS / "logos" / f"{logo}.svg").exists():
        dentro = logo_marca(logo, int(s * .5), "#fff")
    else:
        fs = ajusta(nombre, s * .82, s * .17, .6)
        dentro = f'<span style="font-size:{fs}px">{html.escape(nombre)}</span>'
    return (f'<div class="tile" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px;background:{color};'
            f'transform:rotate({rot}deg);z-index:{z}">{dentro}</div>')


def pagina(nombre, valores):
    base = Template((ASSETS / "plantillas" / "base.css").read_text(encoding="utf-8")).safe_substitute(
        fonts=(ASSETS / "fonts").resolve().as_uri())
    t = Template((ASSETS / "plantillas" / nombre).read_text(encoding="utf-8"))
    return t.safe_substitute(base=base, **valores)


def construir(st, anio):
    comunes = dict(anio=anio, logo_pie=logo_claude(64, SAL))
    paginas = []

    # 1 · portada
    cats = [(n, h) for n, h in st["categorias"].most_common() if n != "Otros" and h >= 1][:4]
    if not cats:
        cats = [(n, h) for n, h in st["categorias"].most_common(4)]
    usos = "".join(f'<div class="it"><span>{i}</span>{html.escape(n)}</div>' for i, (n, _) in enumerate(cats, 1))
    horas = "".join(f'<div class="it">{miles(h) if h >= 1 else "&lt;1"} h</div>' for _, h in cats)
    if not cats:
        usos = '<div class="it" style="font-size:44px">Aún sin datos</div>'
    sk = [bonito_skill(s) for s, _ in st["skills"].most_common(5)]
    skills = ""
    if sk:
        linea = "Skills top"
        for s in sk:
            if len(linea) + len(s) + 3 > 72:
                break
            linea += " · " + s
        skills = f'<div class="sk">{html.escape(linea)}</div>'
    m, ht = miles(st["mensajes"]), miles(st["horas"]) if st["horas"] >= 1 else "<1"
    paginas.append(("1-portada", pagina("1-portada.html", dict(
        comunes, logo_grande=logo_claude(470, "#D97757"), usos=usos, horas=horas,
        cols_top=f"{1010 + (4 - max(len(cats), 1)) * 39}px",
        mensajes=m, fs_mensajes=f"{ajusta(m, 500, 84, .6)}px",
        horas_total=html.escape(ht), fs_horas=f"{ajusta(ht, 370, 84, .6)}px", skills=skills))))

    # 2 · top de conexiones (o de herramientas si no usa conexiones)
    if st["mcp"]:
        titulo, cont = "Mi top de conexiones", st["mcp"].most_common(5)
        items = []
        for k, (srv, n) in enumerate(cont):
            nom, col, lg = MARCAS.get(srv, (srv[:1].upper() + srv[1:], PALETA[k % len(PALETA)], None))
            items.append((corta(nom), n, lg, col))
    else:
        titulo = "Mi top de herramientas"
        junt = Counter()
        for h, n in st["herramientas"].items():
            junt[HERRAMIENTAS.get(h, h)] += n
        items = [(corta(nom), n, None, PALETA[k % len(PALETA)]) for k, (nom, n) in enumerate(junt.most_common(5))]
    if items:
        pos = POS[len(items)]
        collage = "".join(tile(it, pos[i], i) for i, it in enumerate(items))
        lista = "".join(
            f'<div class="r"><span class="n">{i}</span><div><div class="t" style="font-size:{ajusta(n, 850, 58, .62)}px">'
            f'{html.escape(n)}</div><div class="s">{miles(c)} {"vez" if c == 1 else "veces"}</div></div></div>'
            for i, (n, c, _, _) in enumerate(items, 1))
        paginas.append(("2-conexiones", pagina("2-conexiones.html", dict(comunes, titulo=titulo, collage=collage, lista=lista))))

    # 3 · día récord
    if st["por_dia"]:
        dia, n = st["por_dia"].most_common(1)[0]
        fecha = f"{dia.day} de {MESES_LARGO[dia.month - 1]}"
        frase = (f"Nunca había hablado tanto con Claude como el <b>{fecha}</b>. "
                 f"<b>{miles(n)} {'mensaje' if n == 1 else 'mensajes'}</b> en un día.")
        paginas.append(("3-record", pagina("3-record.html", dict(comunes, mes=MESES[dia.month - 1], dia=dia.day, frase=frase))))

    # 4 · datos
    r = st["respuestas"]
    if r > st["mensajes"] * 1.2:
        remate = "Claramente habla más que yo."
    elif r < st["mensajes"]:
        remate = "Esta vez he hablado más yo."
    else:
        remate = "Vamos a la par."
    libros = st["tokens"] / 100000
    if libros >= 1:
        lib, uni = miles(libros), ("libro." if round(libros) == 1 else "libros.")
    else:
        pags = max(1, round(st["tokens"] / 330))
        lib, uni = miles(pags), ("página." if pags == 1 else "páginas.")
    rs = miles(r)
    paginas.append(("4-datos", pagina("4-datos.html", dict(
        comunes, logo_medio=logo_claude(90, "#D97757"), mensajes=miles(st["mensajes"]),
        respuestas=rs, fs_respuestas=f"{ajusta(rs, 900, 150, .62)}px", remate=remate,
        libros=lib, fs_libros=f"{ajusta(lib, 900, 150, .62)}px", unidad=uni))))
    return paginas


def buscar_chrome():
    sistema = platform.system()
    cands = []
    if sistema == "Darwin":
        for app in ("Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser"):
            cands.append(f"/Applications/{app}.app/Contents/MacOS/{app}")
            cands.append(str(Path.home() / f"Applications/{app}.app/Contents/MacOS/{app}"))
    elif sistema == "Windows":
        for raiz in (os.environ.get("PROGRAMFILES", r"C:\Program Files"),
                     os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                     os.environ.get("LOCALAPPDATA", "")):
            if raiz:
                cands += [os.path.join(raiz, r"Google\Chrome\Application\chrome.exe"),
                          os.path.join(raiz, r"Microsoft\Edge\Application\msedge.exe"),
                          os.path.join(raiz, r"BraveSoftware\Brave-Browser\Application\brave.exe")]
    for c in cands:
        if os.path.isfile(c):
            return c
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "msedge", "chrome"):
        w = shutil.which(n)
        if w:
            return w
    return None


def render(chrome, html_path, png_path):
    cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
           "--window-size=1080,1920", "--virtual-time-budget=3000", "--allow-file-access-from-files",
           f"--screenshot={png_path}", html_path.resolve().as_uri()]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    except Exception:
        return False
    return png_path.exists() and png_path.stat().st_size > 10000


def escritorio():
    h = Path.home()
    for c in (h / "Desktop", h / "OneDrive" / "Desktop", h / "Escritorio", h / "OneDrive" / "Escritorio"):
        if c.is_dir():
            return c
    return h


def abrir(p):
    try:
        if platform.system() == "Darwin":
            subprocess.run(["open", str(p)])
        elif platform.system() == "Windows":
            os.startfile(str(p))  # noqa
        else:
            subprocess.run(["xdg-open", str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--anio", type=int)
    ap.add_argument("--salida")
    ap.add_argument("--no-abrir", action="store_true")
    a = ap.parse_args()

    anio = a.anio or datetime.now().year
    print(f"Leyendo tu historial de Claude Code ({anio})… puede tardar un minuto si usas mucho Claude.")
    st = leer(anio)
    if st is None:
        print("NO_HAY_HISTORIAL: no encuentro la carpeta .claude/projects en este ordenador. "
              "El Wrapped sale del historial de Claude Code (la app de terminal o la pestaña Code), no del chat de claude.ai.")
        sys.exit(2)
    if st["mensajes"] == 0 and not a.anio:
        prev = leer(anio - 1)
        if prev and prev["mensajes"] > 0:
            print(f"Este año aún no hay mensajes; uso {anio - 1}.")
            st, anio = prev, anio - 1
    if st["mensajes"] == 0:
        print(f"SIN_DATOS: no hay mensajes tuyos de {anio} en el historial de este ordenador. "
              "Usa Claude Code unos días y vuelve a probar.")
        sys.exit(3)

    sal = Path(a.salida).expanduser() if a.salida else escritorio() / "Mi Claude Wrapped"
    hdir = sal / "html"
    hdir.mkdir(parents=True, exist_ok=True)
    chrome = buscar_chrome()
    hechas, solo_html = [], []
    for nombre, contenido in construir(st, anio):
        hp = hdir / f"{nombre}.html"
        hp.write_text(contenido, encoding="utf-8")
        png = sal / f"{nombre}.png"
        if png.exists():
            png.unlink()
        if chrome and render(chrome, hp, png):
            hechas.append(png.name)
        else:
            solo_html.append(hp.name)

    cats = ", ".join(f"{n} {miles(h)} h" for n, h in st["categorias"].most_common(4))
    print("\n=== RESUMEN (solo números, nada de lo que escribiste) ===")
    print(f"Año: {anio} · sesiones: {miles(len(st['sesiones']))} · mensajes tuyos: {miles(st['mensajes'])} · "
          f"respuestas de Claude: {miles(st['respuestas'])} · horas: {miles(st['horas'])}")
    print(f"Usos: {cats or '—'}")
    print(f"Conexiones: {', '.join(f'{s} {miles(n)}' for s, n in st['mcp'].most_common(5)) or 'ninguna (salen tus herramientas)'}")
    print(f"Skills: {', '.join(s for s, _ in st['skills'].most_common(5)) or 'ninguna'}")
    if st["por_dia"]:
        d, n = st["por_dia"].most_common(1)[0]
        print(f"Día récord: {d.isoformat()} con {miles(n)} mensajes")
    print(f"Libros leídos (aprox.): {miles(st['tokens'] / 100000)}")
    if st["mensajes"] < 30:
        print("AVISO_POCOS_DATOS: hay poco historial; las tarjetas saldrán con números pequeños.")
    print(f"\nCarpeta: {sal}")
    if hechas:
        print("Imágenes: " + ", ".join(hechas))
    if solo_html:
        print("SIN_CHROME: " + ("no encuentro Google Chrome (ni Edge/Chromium). " if not chrome else "Chrome no pudo sacar la imagen. ")
              + f"Abre los archivos de {hdir} en el navegador, pon la ventana a 1080x1920 y haz captura: "
              + ", ".join(solo_html))
    if not a.no_abrir:
        abrir(sal)


if __name__ == "__main__":
    main()
