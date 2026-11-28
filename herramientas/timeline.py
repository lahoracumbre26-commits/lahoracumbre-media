import json, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
from guion import ESCENAS
segs = dict(json.load(open('segs2.json')))
from guion import INTRO  # cortina antes de la primera voz
from guion import OUTRO
LEAD, GAP, TAIL = 0.5, 0.35, 0.45
t = 0.0; scenes = []
for i, s in enumerate(ESCENAS):
    n = f's{i:02d}'
    sc = dict(i=i, start=round(t, 3), voice=[])
    if s.get('tipo') == 'intro':
        sc['voice'].append((n, round(t + INTRO, 3))); end = t + INTRO + segs[n] + TAIL
    elif s.get('tipo') == 'outro':
        sc['voice'].append((n, round(t + LEAD, 3))); end = t + LEAD + segs[n] + OUTRO
    else:
        va = t + LEAD; sc['voice'].append((n + 'a', round(va, 3))); e = va + segs[n + 'a']
        if s.get('voz_op'):
            vb = e + GAP; sc['voice'].append((n + 'b', round(vb, 3))); sc['op_at'] = round(vb - 0.15 - t, 3); e = vb + segs[n + 'b']
        sc['facts_dur'] = round(segs[n + 'a'], 3)
        end = e + TAIL
    sc['dur'] = round(end - t, 3); t = end; scenes.append(sc)
json.dump(dict(total=round(t, 3), scenes=scenes), open('timeline.json', 'w'), indent=1)
print('total', round(t, 1))
