# Cortina original estilo rock nacional: 128 bpm, Mi mayor, E5-B5-C#5-A5
import numpy as np, json, os
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 44100; BPM = 128; BEAT = 60 / BPM; BAR = 4 * BEAT
TL = json.load(open('timeline.json')); TOTAL = TL['total']
N = int((TOTAL + 2) * SR)
rng = np.random.default_rng(7)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def env(n, a=0.003, d=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def saw(f, n, ph=0):
    t = np.arange(n) / SR; return 2 * ((t * f + ph) % 1) - 1
def add(buf, x, at):
    i = int(at * SR); j = min(len(buf), i + len(x));
    if j > i: buf[i:j] += x[:j - i]
note = lambda m: 440 * 2 ** ((m - 69) / 12)
ROOTS = [40, 47, 37, 45]  # E2 B2 C#2 A2 (midi)

kick = (lambda n: np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-np.arange(n) / SR / 0.04)) / SR) * env(n, 0.001, 0.18))(int(0.4 * SR))
snare = (lambda n: (bp(rng.standard_normal(n), 1500, 7000) * 0.9 + 0.5 * np.sin(2 * np.pi * 190 * np.arange(n) / SR)) * env(n, 0.001, 0.12))(int(0.35 * SR))
hat = (lambda n: hp(rng.standard_normal(n), 7000) * env(n, 0.001, 0.025))(int(0.08 * SR))
crash = (lambda n: hp(rng.standard_normal(n), 5000) * env(n, 0.002, 0.9))(int(2.5 * SR))

def chord(m, dur, mute):
    n = int(dur * SR); x = np.zeros(n)
    for k, iv in enumerate([0, 7, 12]):
        f = note(m + 12 + iv)
        x += saw(f * 1.003, n, 0.1 * k) + saw(f * 0.997, n, 0.3 * k)
    x = np.tanh(x * (5 if mute else 7)) * env(n, 0.002, 0.07 if mute else 1.2)
    x = lp(x, 1600 if mute else 3800, 4); x = hp(x, 110)
    return x * (0.55 if mute else 0.6)
def bass(m, dur):
    n = int(dur * SR); x = np.tanh(2 * (saw(note(m), n) + 0.5 * np.sin(2 * np.pi * note(m) * np.arange(n) / SR)))
    return lp(x, 700, 4) * env(n, 0.003, 0.25) * 0.6

gtr = np.zeros(N); bas = np.zeros(N); drm = np.zeros(N)
nbars = int(TOTAL / BAR) + 2
from guion import INTRO
intro_bars = max(1, round(INTRO / BAR)); from guion import OUTRO
outro_start = TOTAL - OUTRO
import sys; sys.path.insert(0, '.')
for b in range(nbars):
    t0 = b * BAR; m = ROOTS[b % 4]
    big = b < intro_bars or t0 >= outro_start - 0.01
    if big:
        add(gtr, chord(m, BAR * 0.95, False), t0)
        add(gtr, chord(m, BEAT * 1.5, False) * 0.7, t0 + 2.5 * BEAT)
        if b % 2 == 0: add(drm, crash * 0.5, t0)
    else:
        for e in range(8):
            add(gtr, chord(m, BEAT * 0.45, True) * (1 if e % 2 == 0 else 0.8), t0 + e * BEAT / 2)
    for e in range(8): add(bas, bass(m, BEAT * 0.48), t0 + e * BEAT / 2)
    for k in (0, 2, 2.5): add(drm, kick, t0 + k * BEAT)
    for k in (1, 3): add(drm, snare * 0.7, t0 + k * BEAT)
    for e in range(8): add(drm, hat * (0.35 if e % 2 else 0.5), t0 + e * BEAT / 2)
# final: acorde de Mi que suena
add(gtr, chord(40, 3.0, False) * 1.1, outro_start + 2 * BAR if outro_start + 2 * BAR < TOTAL else TOTAL - 1.5)
add(drm, crash * 0.6, TOTAL - 1.5)
mix = 0.9 * gtr + 0.8 * bas + 0.9 * drm
end = int(TOTAL * SR); mix = mix[:end + int(0.5 * SR)]
fade = int(1.2 * SR); mix[end - fade:end] *= np.linspace(1, 0, fade); mix[end:] = 0
mix = mix / np.max(np.abs(mix)) * 0.9
st = np.stack([mix, np.roll(mix, int(0.012 * SR)) * 0.95], 1)
wavfile.write('musica.wav', SR, (st * 32767).astype(np.int16))

# whoosh para transiciones
n = int(0.45 * SR); t = np.arange(n) / SR
w = rng.standard_normal(n); out = np.zeros(n)
for k in range(0, n, 512):  # barrido de filtro
    f = 400 + 6000 * (k / n) ** 1.5
    seg = bp(w[max(0, k - 2048):k + 512], f * 0.7, min(f * 1.4, 20000))[-512:]
    out[k:k + 512] = seg[:len(out[k:k + 512])]
out *= np.sin(np.pi * t / t[-1]) ** 2; out /= np.abs(out).max()
wavfile.write('whoosh.wav', SR, (np.stack([out, out], 1) * 0.8 * 32767).astype(np.int16))
print('ok', TOTAL)
