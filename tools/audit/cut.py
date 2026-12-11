"""Cut one move out of a kit audit story into a small test story (Dec 11, 2026).
  python tools/audit/cut.py <audit story name> <move> [out name]
  e.g. python tools/audit/cut.py backyard_pair5 tie_shoes   -> kit/stories/fix_tie_shoes/story.py
Keeps the people of that move's window, the beats on them, all props; camera frames the people (for a still)."""
import json, os, pprint, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src, move = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else 'fix_' + move
d = os.path.join(ROOT, 'kit', 'stories', 'audit', src)
ns = {}; exec(open(os.path.join(d, 'story.py'), encoding='utf-8').read(), ns); S = ns['STORY']
W = [w for w in json.load(open(os.path.join(d, 'audit.json')))['windows'] if w['move'] == move]
if not W:
    sys.exit('no window for %s in %s' % (move, src))
who = set(W[0]['who'])
S['cast'] = [c for c in S['cast'] if c['id'] in who]
S['beats'] = [b for b in S['beats'] if set(b['who'] if isinstance(b['who'], list) else [b['who']]) <= who]
S['frames'] = min(S['frames'], W[0]['f1'] + 12)
S['camera'] = dict(on=sorted(who), size='two' if len(who) > 1 else 'medium')
od = os.path.join(ROOT, 'kit', 'stories', out); os.makedirs(od, exist_ok=True)
open(os.path.join(od, 'story.py'), 'w', encoding='utf-8').write(
    '"""%s test (cut from audit %s by tools/audit/cut.py)."""\nSTORY = %s\n' % (move, src, pprint.pformat(S, width=140, sort_dicts=False)))
print(os.path.join('kit', 'stories', out, 'story.py'))
