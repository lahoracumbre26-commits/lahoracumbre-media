# Voz + cortina con ducking + whooshes -> mezcla.wav (-14 LUFS)
import json, os, subprocess, numpy as np
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open('timeline.json')); SR = 44100; N = int((TL['total'] + 1) * SR)
voz = np.zeros((N, 2)); sfx = np.zeros((N, 2))
for sc in TL['scenes']:
    for name, at in sc['voice']:
        _, a = wavfile.read(f'audio2/{name}.wav'); a = a.astype(float) / 32768
        i = int(at * SR); voz[i:i + len(a)] += a[:N - i]
_, wh = wavfile.read('whoosh.wav'); wh = wh.astype(float) / 32768
for sc in TL['scenes'][1:]:
    i = int((sc['start'] - 0.25) * SR); sfx[i:i + len(wh)] += wh[:N - i] * 0.6
wavfile.write('voz_full.wav', SR, (np.clip(voz, -1, 1) * 32767).astype(np.int16))
wavfile.write('sfx_full.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voz_full.wav', '-i', 'musica.wav', '-i', 'sfx_full.wav', '-filter_complex',
  '[0:a]volume=1.6,asplit=2[v][vk];[1:a]volume=0.55[m];[m][vk]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450:makeup=1[md];'
  '[v][md][2:a]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1:LRA=9[out]', '-map', '[out]', '-ar', '44100', 'mezcla.wav'], check=True)
