# Sintetiza la locución de cada escena (voz es_AR Daniela, más ágil y brillante)
import subprocess, json, wave, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
from guion import ESCENAS
V = os.path.expanduser('~/voces/es_AR-daniela-high.onnx')
if not os.path.exists(V):
    os.makedirs(os.path.dirname(V), exist_ok=True)
    for f in ['es_AR-daniela-high.onnx.json', 'es_AR-daniela-high.onnx']:
        subprocess.run(['curl', '-sSL', '-o', os.path.join(os.path.dirname(V), f), f'https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_AR/daniela/high/{f}'], check=True)
os.makedirs('audio2', exist_ok=True); segs = []
for i, s in enumerate(ESCENAS):
    n = f's{i:02d}'
    items = [(n + ('a' if 'titular' in s else ''), s['voz'])]
    if s.get('voz_op'): items.append((n + 'b', s['voz_op']))
    for name, txt in items:
        raw = f'audio2/{name}.raw.wav'; out = f'audio2/{name}.wav'
        subprocess.run(['python3', '-m', 'piper', '-m', V, '-f', raw, '--length-scale', '0.84', '--noise-scale', '0.75', '--noise-w-scale', '0.9', '--sentence-silence', '0.12'], input=txt.encode(), check=True, stderr=subprocess.DEVNULL)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', 'rubberband=pitch=1.07:formant=preserved,highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=4,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ar', '44100', '-ac', '2', out], check=True)
        with wave.open(out) as w: segs.append((name, round(w.getnframes() / w.getframerate(), 3)))
json.dump(segs, open('segs2.json', 'w'))
