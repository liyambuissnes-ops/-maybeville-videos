"""Kit audit report (Dec 10, 2026): reads kit/stories/audit/*/scan.txt + audit.json -> plans/AUDIT.md.
Each scan line is given to the move whose frame window (audit.json) holds it for that person.
Score (to rank worst first): CLIP / ROOM = depth in cm, POSE = degrees over / 3, POP = jerk / limit * 3.
  python tools/audit/report.py            (Blender's python works: "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe")"""
import ast, glob, json, os, re, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
AUD = os.path.join(ROOT, 'kit', 'stories', 'audit')
HELPERS = {'ss', 'expr', 'gaze', 'blinks', 'face_at', 'install_face_handler', 'leg_len', 'rest', 'body_life', 'ground_lock',
           'arm_life', 'secondary', 'feet_on_floor', 'bake_faces_for_save', 'stair_tread', 'climb_plan', 'leg_info',
           'flat_foot', 'clip_check', 'place', 'grab', 'release', 'per_by_name'}
RX = re.compile(r'^(POP|CLIP|ROOM|POSE) f(\d+)(?:-(\d+))? (\S+) (.*)$')


def public_moves():
    out = {}
    for mod in ('motions', 'handling'):
        src = open(os.path.join(ROOT, 'kit', 'library', mod + '.py'), encoding='utf-8').read()
        for n in ast.parse(src).body:
            if isinstance(n, ast.FunctionDef) and not n.name.startswith('_') and n.name not in HELPERS:
                out.setdefault(n.name, []).append(mod)
    return out


def parse(line):
    m = RX.match(line.strip())
    if not m:
        return None
    tag, a, b, who, rest = m.groups(); a = int(a); b = int(b or a)
    if tag == 'POP':                                    # POP f12 w1 hand_r jerk 0.051 (limit 0.035)
        j = re.search(r'(\S+) jerk ([\d.]+) \(limit ([\d.]+)\)', rest)
        return dict(tag=tag, f0=a, f1=b, who=who, what='%s pop (jerk %s, limit %s)' % (j.group(1), j.group(2), j.group(3)),
                    score=float(j.group(2)) / float(j.group(3)) * 3, depth='%.1fx limit' % (float(j.group(2)) / float(j.group(3))), other=None)
    if tag == 'POSE':                                   # POSE f10-20 w1 neck turn: 12 deg over
        j = re.search(r'^(.*): ([\d.]+) deg over', rest)
        return dict(tag=tag, f0=a, f1=b, who=who, what=j.group(1), score=float(j.group(2)) / 3, depth='%s deg' % j.group(2), other=None)
    j = re.search(r'^(.*?) deepest ([\d.]+) m', rest)   # CLIP / ROOM ... deepest 0.052 m (3 checks)
    what = j.group(1); d = float(j.group(2))
    o = re.search(r'(?:inside|touches) (\S+)', what)
    return dict(tag=tag, f0=a, f1=b, who=who, what=what, score=d * 100, depth='%.1f cm' % (d * 100), other=o.group(1) if (o and tag == 'CLIP') else None)


def attribute(hit, wins):
    best, ov = None, -1
    for w in wins:
        if hit['who'] not in w['who']:
            continue
        o = min(hit['f1'], w['f1']) - max(hit['f0'], w['f0'])
        if o > ov:
            best, ov = w, o
    if best is not None and ov < 0:                     # in a gap / before the first move: the window that ended last
        prev = [w for w in wins if hit['who'] in w['who'] and w['f0'] <= hit['f0']]
        best = max(prev, key=lambda w: w['f0']) if prev else best
    return best


def main():
    moves = public_moves()
    rows = collections.defaultdict(lambda: dict(hits=[], status=None, stories=set(), na=None))
    cross, crashed, missing = [], [], []
    for d in sorted(glob.glob(os.path.join(AUD, '*', 'audit.json'))):
        sd = os.path.dirname(d); name = os.path.basename(sd); A = json.load(open(d)); room = A['room']
        wins = [w for w in A['windows'] if w.get('who')]
        for w in A['windows']:
            r = rows[(w['move'], room)]; r['stories'].add(name)
            if w.get('na') and not w.get('who'):
                r['na'] = w['na']
        scan = os.path.join(sd, 'scan.txt')
        if not os.path.exists(scan):
            missing.append(name); continue
        lines = [x.strip().lstrip('\ufeff') for x in open(scan, encoding='utf-8-sig', errors='replace')]
        summ = [x for x in lines if x.startswith('SCAN ')]
        if not summ:
            crashed.append((name, next((x for x in lines if 'Error' in x), 'no SCAN line')))
            for w in wins:
                rows[(w['move'], room)]['status'] = 'CRASH'
            continue
        for w in wins:
            r = rows[(w['move'], room)]
            r['status'] = r['status'] or 'OK'
        for x in lines:
            h = parse(x)
            if not h:
                continue
            w = attribute(h, wins)
            if w is None:
                cross.append((name, x)); continue
            if h['other'] and h['other'] not in w['who']:
                cross.append((name, x)); continue          # two different actors touching: a setup problem, not a move bug
            h['story'] = name
            r = rows[(w['move'], room)]; r['hits'].append(h)
            if r['status'] != 'CRASH':
                r['status'] = 'BUGS'
    # ------------------------------------------------------------- write
    T = []
    for (mv, room), r in rows.items():
        hs = sorted(r['hits'], key=lambda h: -h['score'])
        status = r['status'] or ('N/A' if r['na'] else 'NOT RUN')
        T.append(dict(move=mv, room=room, status=status, n=len(hs), worst=hs[0] if hs else None,
                      score=hs[0]['score'] if hs else (-1 if status == 'OK' else -0.5), na=r['na'], stories=sorted(r['stories']),
                      kinds=collections.Counter(h['tag'] for h in hs)))
    order = {'CRASH': 0, 'BUGS': 1, 'NOT RUN': 2, 'N/A': 3, 'OK': 4}
    T.sort(key=lambda t: (order[t['status']], -t['score'], t['move'], t['room']))
    rooms = sorted(set(t['room'] for t in T))
    by_move = collections.defaultdict(dict)
    for t in T:
        by_move[t['move']][t['room']] = t
    n_ok = sum(t['status'] == 'OK' for t in T); n_bad = sum(t['status'] == 'BUGS' for t in T)
    out = ['# Kit audit (bug guard step 8)', '',
           'Made by `tools/kit_audit.ps1` on %s: every public move in `kit/library/motions.py` + `handling.py` played in '
           '5 rooms (%s), scanned with `scene_check` (`bug_check.ps1 -Step 2`), no render. Stories: `kit/stories/audit/` '
           '(generated by `tools/audit/gen_audit.py`, which also holds the move tables).' % (datetime.date.today(), ', '.join(rooms)), '',
           '**%d move x room rows: %d OK, %d BUGS, %d crashed, %d N/A, %d not run.**' % (
               len(T), n_ok, n_bad, sum(t['status'] == 'CRASH' for t in T), sum(t['status'] == 'N/A' for t in T),
               sum(t['status'] == 'NOT RUN' for t in T)), '',
           'Score ranks rows worst first: CLIP / ROOM = depth in cm, POSE = degrees over / 3, POP = (jerk / limit) x 3. '
           'Frames are story frames (see the story named in the last column).', '']
    # top 10 moves (worst room each)
    worst_move = sorted(((max((t['score'] for t in rs.values() if t['status'] == 'BUGS'), default=None), mv) for mv, rs in by_move.items()
                         if any(t['status'] == 'BUGS' for t in rs.values())), reverse=True)
    out += ['## Top 10 failing moves', '', '| # | move | rooms with bugs | worst finding |', '|---|---|---|---|']
    for i, (sc, mv) in enumerate(worst_move[:10], 1):
        rs = by_move[mv]; bad = [r for r in rooms if r in rs and rs[r]['status'] == 'BUGS']
        t = max((rs[r] for r in bad), key=lambda t: t['score']); w = t['worst']
        out.append('| %d | %s | %d/%d (%s) | %s %s %s, f%d-%d (%s) |' % (i, mv, len(bad), sum(1 for r in rooms if r in rs and rs[r]['status'] != 'N/A'),
                   ', '.join(bad), w['tag'], w['what'], w['depth'], w['f0'], w['f1'], t['room']))
    # matrix
    out += ['', '## Move x room overview', '', '| move | ' + ' | '.join(rooms) + ' |', '|---|' + '---|' * len(rooms)]
    for mv in sorted(by_move, key=lambda m: -(max([t['score'] for t in by_move[m].values()] or [0]))):
        cells = []
        for r in rooms:
            t = by_move[mv].get(r)
            cells.append('-' if not t else t['status'] if t['status'] != 'BUGS' else 'BUGS %s' % t['worst']['depth'])
        out.append('| %s | %s |' % (mv, ' | '.join(cells)))
    out += ['', '## All rows, worst first', '', '| move | room | result | hits | worst finding (type, body parts, depth, frames) | story |',
            '|---|---|---|---|---|---|']
    for t in T:
        w = t['worst']
        wf = ('%s %s: %s, f%d-%d' % (w['tag'], w['what'], w['depth'], w['f0'], w['f1'])) if w else (t['na'] or '')
        kinds = ' '.join('%s %d' % kv for kv in sorted(t['kinds'].items()))
        out.append('| %s | %s | %s | %s | %s | %s |' % (t['move'], t['room'], t['status'], kinds or '0', wf.replace('|', '/'),
                                                     (w or {}).get('story') or ', '.join(t['stories'])))
    cov = set(by_move)
    notc = sorted(m for m in moves if m not in cov)
    out += ['', '## Not covered', '']
    out += ['- `%s` (%s)' % (m, '/'.join(moves[m])) + (': shadowed by handling.phone_call (story_run tries handling first)' if m == 'phone_call' else '')
            for m in notc] or ['- none']
    out += ['- `motions.phone_call`: shadowed by `handling.phone_call` (story_run tries handling first); only the handling one is audited',
            '- moves in `riding.py`, `acting.py`, `items.py` (re-exported by handling.py) are not in this audit yet']
    if crashed or missing:
        out += ['', '## Crashed / not run', ''] + ['- %s: %s' % c for c in crashed] + ['- %s: no scan.txt' % m for m in missing]
    if cross:
        out += ['', '## Setup notes (lines between two different actors, or outside every move window; not counted)', '']
        out += ['- %s: `%s`' % c for c in cross[:60]] + (['- ... %d more' % (len(cross) - 60)] if len(cross) > 60 else [])
    p = os.path.join(ROOT, 'plans', 'AUDIT.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('wrote', p, '| rows', len(T), 'OK', n_ok, 'BUGS', n_bad)
    for i, (sc, mv) in enumerate(worst_move[:10], 1):
        print('%2d %-24s worst score %.1f' % (i, mv, sc))


if __name__ == '__main__':
    main()
