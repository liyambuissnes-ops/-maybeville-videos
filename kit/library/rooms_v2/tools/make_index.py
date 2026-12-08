"""Write rooms_v2/INDEX.md from registry.py + stills/ + logs/times.txt.  blender -b --factory-startup -P tools/make_index.py"""
import sys, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import registry as REG
times = {}
tp = os.path.join(HERE, 'logs', 'times.txt')
if os.path.exists(tp):
    for line in open(tp, encoding='utf-8', errors='ignore'):
        mm = re.match(r'(\S+) (\S+) :: BUILD ([\d.]+)s RENDER ([\d.]+)s TOTAL ([\d.]+)s', line)
        if mm:
            times[(mm.group(1), mm.group(2))] = (float(mm.group(4)), float(mm.group(5)))
NOTES = {}
np_ = os.path.join(HERE, 'notes.txt')
if os.path.exists(np_):
    for line in open(np_, encoding='utf-8'):
        if '|' in line:
            k, v = line.split('|', 1); NOTES[k.strip()] = v.strip()
L = ['# Rooms v2 library (kit/library/rooms_v2)', '',
     'Our own room designs in the tinyplanetlab **style and light** (not copies of their shots). Rooms only; set env `PEOPLE=1` to add two kit characters for scale.',
     'Standard: `plans/ROOM-LIGHT-GUIDE.md`. Look: AgX Medium High Contrast, exposure -0.35 (night -1.15, dawn -0.8), Cycles GPU 56 samples + OIDN, 540x960.', '',
     '## How to use', '```',
     'blender -b --factory-startup -P kit/library/rooms_v2/render_room.py -- <key> [variant] [out.png]',
     'sh kit/library/rooms_v2/run.sh living:day kitchen_night:night ...      # batch, log -> logs/times.txt', '```',
     'In your own scene script (after `sys.path` has `kit/library` and `kit/library/rooms_v2`):', '```python',
     'import light_presets as LP, rooms_home as RH, rk', 'LP.render_setup(samples=56)', "spec = RH.build_living('night')        # builds the room, returns L (light context), cam, focus",
     "LP.apply('night_lamp', spec['L'])        # or any preset: " + ', '.join(('day_warm', 'golden', 'night_lamp', 'dawn', 'store', 'garage', 'outdoor_sun', 'outdoor_golden', 'outdoor_night', 'snow')),
     "rk.camera(*spec['cam'][:2], lens=spec['cam'][2], fstop=spec['fstop'], focus=spec['focus'])", '```',
     'Files: `light_presets.py` (presets + render setup), `rk.py` (room kit: shells with real openings, windows with painted views, doors, wall decor, props), '
     '`rooms_home.py` 1-8, `rooms_bed.py` 9-16, `rooms_other.py` 17-23, `rooms_grand.py` 24-26, `rooms_out.py` 27-35, `rooms_places.py` 36-50, `registry.py`, '
     '`tools/group_sheet.py` (contact sheets in `sheets/`), `tools/make_index.py` (this file).', '']
for g in REG.GROUPS:
    L += ['## %s' % g.capitalize(), '', 'Contact sheet (refs | ours): `sheets/%s.jpg`' % g, '',
          '| # | Room | Call | Variants (still) | Render s | Notes |', '|---|---|---|---|---|---|']
    for (n, key, gg, mod, var, refs, title) in REG.ROOMS:
        if gg != g:
            continue
        vs = []
        for v in var:
            f = 'stills/%02d_%s_%s.png' % (n, key, v)
            vs.append(('[%s](%s)' % (v, f)) if os.path.exists(os.path.join(HERE, f)) else v + ' (missing)')
        secs = [times[(key, v)][0] for v in var if (key, v) in times]
        L.append('| %d | %s | `%s.build_%s(\'%s\')` | %s | %s | %s |' % (n, title, mod, key, var[0], ', '.join(vs),
                 ('%.0f' % (sum(secs) / len(secs))) if secs else '-', NOTES.get(key, '')))
    L.append('')
open(os.path.join(HERE, 'INDEX.md'), 'w', encoding='utf-8').write('\n'.join(L))
print('INDEX written')
