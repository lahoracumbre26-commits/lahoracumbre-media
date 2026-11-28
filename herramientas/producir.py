"""Produce un video de La Hora Cumbre a partir de un guion.json.
Uso: python3 herramientas/producir.py guion.json salida_base [--formatos horizontal,vertical]
Genera salida_base_horizontal.mp4 (16:9, YouTube) y/o salida_base_vertical.mp4 (9:16, Reels/TikTok/Shorts).
Requiere: pip install --break-system-packages piper-tts numpy scipy pillow ; google-chrome ; ffmpeg con rubberband.
"""
import os, sys, shutil, subprocess, glob, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
guion, base = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
formatos = sys.argv[sys.argv.index('--formatos') + 1].split(',') if '--formatos' in sys.argv else ['horizontal', 'vertical']
work = tempfile.mkdtemp(prefix='lhc_')
for f in glob.glob(os.path.join(HERE, '*')):
    if os.path.isfile(f): shutil.copy(f, work)
shutil.copy(guion, os.path.join(work, 'guion.json'))
run = lambda *a, **k: subprocess.run(['python3', *a], cwd=work, check=True, **k)
run('voz.py'); run('timeline.py'); run('musica.py'); run('mezcla.py')
for fmt in formatos:
    env = dict(os.environ, VERT='1' if fmt == 'vertical' else '0')
    run('anim.py', env=env)
    cd = os.path.join(work, 'clips2_v' if fmt == 'vertical' else 'clips2')
    clips = sorted(c for c in glob.glob(cd + '/*.mp4') if not c.endswith('.tmp.mp4'))
    open(cd + '/list.txt', 'w').write(''.join(f"file '{os.path.basename(c)}'\n" for c in clips))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', cd + '/list.txt', '-c', 'copy', cd + '/mudo.mp4'], check=True)
    out = f'{base}_{fmt}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', cd + '/mudo.mp4', '-i', os.path.join(work, 'mezcla.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    os.rename(out + '.tmp.mp4', out); print('listo', out)
