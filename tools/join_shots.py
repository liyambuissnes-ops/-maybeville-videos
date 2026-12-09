"""Collect the frames of several story folders (one per shot, in order) into ONE frame sequence for finish_clip.py.
Called by tools/join_shots.ps1 (Blender only for its Python):  blender -b --factory-startup -P tools/join_shots.py -- VIDEO_DIR

VIDEO_DIR/video.py:
    VIDEO = dict(
        shots=['myvid_s1', ('myvid_s2', 1, 60), dict(story='myvid_s3', start=10, end=96)],   # kit/stories/<name>, in order
        text=dict(captions=[dict(text='...', start=1, end=70)], label=dict(...), brand='MAYBEVILLE'),  # frames = whole video
    )
  (no video.py -> every folder kit/stories/<video>_* in name order, all frames, text from VIDEO_DIR/text.json)
Writes VIDEO_DIR/frames/f_0001.png ... (hard links, no copies), VIDEO_DIR/text.json, VIDEO_DIR/shots.txt, and prints
'RANGE 1 N' + 'PICKS a,b,c' (first + last frame of every shot + an even spread) for the contact sheet."""
import sys, os, json, glob, runpy, shutil

a = sys.argv[sys.argv.index('--') + 1:]
VD = os.path.abspath(a[0]); name = os.path.basename(VD); STORIES = os.path.dirname(VD)
V = runpy.run_path(os.path.join(VD, 'video.py'))['VIDEO'] if os.path.exists(os.path.join(VD, 'video.py')) else {}
shots = V.get('shots') or sorted(os.path.basename(p) for p in glob.glob(os.path.join(STORIES, name + '_*')) if os.path.isdir(p))
if not shots:
    print('ERROR no shots: write %s/video.py or make folders %s_s1, %s_s2 ...' % (VD, name, name)); sys.exit(1)

out = os.path.join(VD, 'frames'); os.makedirs(out, exist_ok=True)
for f in glob.glob(os.path.join(out, 'f_*.png')):
    os.remove(f)
n = 0; picks = []; rows = []
for sh in shots:
    if isinstance(sh, dict):
        st, s0, s1 = sh['story'], sh.get('start'), sh.get('end')
    elif isinstance(sh, (list, tuple)):
        st, s0, s1 = sh[0], sh[1], sh[2]
    else:
        st, s0, s1 = sh, None, None
    fr = os.path.join(STORIES, st, 'frames')
    have = sorted(int(os.path.basename(p)[2:6]) for p in glob.glob(os.path.join(fr, 'f_*.png')))
    if not have:
        print('ERROR shot %s has no frames (render it: tools\\make_video.ps1 -Story kit\\stories\\%s\\story.py)' % (st, st)); sys.exit(1)
    s0 = s0 or have[0]; s1 = s1 or have[-1]
    miss = [f for f in range(s0, s1 + 1) if f not in set(have)]
    if miss:
        print('ERROR shot %s is missing frames %s...' % (st, miss[:5])); sys.exit(1)
    first = n + 1
    for f in range(s0, s1 + 1):
        n += 1
        src = os.path.join(fr, 'f_%04d.png' % f); dst = os.path.join(out, 'f_%04d.png' % n)
        try:
            os.link(src, dst)
        except OSError:
            shutil.copyfile(src, dst)
    rows.append('%s  frames %d-%d -> video %d-%d' % (st, s0, s1, first, n))
    picks += [first, n]
if V.get('text'):
    json.dump(V['text'], open(os.path.join(VD, 'text.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
open(os.path.join(VD, 'shots.txt'), 'w').write('\n'.join(rows) + '\n')
spread = [1 + round(i * (n - 1) / 9) for i in range(10)]          # 10 even + the cut frames
picks = sorted(set(picks + spread))
print('\n'.join(rows))
print('RANGE 1 %d' % n)
print('PICKS ' + ','.join(str(p) for p in picks))
