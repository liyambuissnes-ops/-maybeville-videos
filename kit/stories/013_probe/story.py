import os
WHICH = os.environ['PROBE_SHOT']
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/%s/story.py' % WHICH).read())
_pf = globals().get('per_frame')
_D = {}
def per_frame(ctx, f):
    if _pf: _pf(ctx, f)
    if WHICH == '013_s4':
        p = ctx['objs']['pen']; n = ctx['objs']['note']
        tip = p.matrix_world.translation; _D[f] = tip.z - n.matrix_world.translation.z
        if f == ctx['NF'] if 'NF' in ctx else f == 120:
            print('PROBE pen', ' '.join('%d:%.3f' % (k, v) for k, v in sorted(_D.items()) if k <= 60))
    if WHICH == '013_s6a':
        a = ctx['cast']['boy'].arm
        _D[f] = tuple(round((a.matrix_world @ a.pose.bones[b].head).z, 3) for b in ('foot_l', 'foot_r'))
        if f == 29:
            print('PROBE feet', ' '.join('%d:%s' % (k, v) for k, v in sorted(_D.items())))
