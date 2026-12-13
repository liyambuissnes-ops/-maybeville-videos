"""013 s3 BACKPACK (video f169-264): mom packs the red backpack: crayons in, the folded little jacket in, then she ZIPS it shut
(zip visible on top), then writes his name on the tag. Sound cues: cues.txt. HIDDEN: the shape in the doorway again, a little closer (peeking)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
kitchen_door()
BAG = (-0.92, -0.42, 0.75)
ZIP0 = (BAG[0] - 0.05, BAG[1], BAG[2] + 0.36)       # zip along the top, her right end -> left end
ZIP1 = (BAG[0] + 0.05, BAG[1], BAG[2] + 0.36)
ZIPC = (BAG[0], BAG[1], BAG[2] + 0.36)           # her fingers on the pull, it runs 10 cm under them
ZF = (46, 58)                                    # zip start, zip end
STORY = dict(
    frames=96, samples=12, room='kitchen_night', variant='night', drop=KDROP + ['chair1*'], scan_ignore=('zip_',),   # her fingers hold the zip pull: meant to touch
    props=[dict(fn='P3.backpack', name='bag', at=BAG, rot=0, col='#d9453a')],
    cast=[dict(MOM, at=(-0.48, 0.02), yaw=0), dict(BOY, at=HIDE_3, yaw=90)],
    beats=[dict(f=-8, who='mom', do='look_at', target_world=(BAG[0], BAG[1] - 0.3, BAG[2] + 0.45), dur=8),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=4, who='mom', do='reach_grab', side='r', target_world=(BAG[0] + 0.02, BAG[1], BAG[2] + 0.36), dur=12, hold=4, release=True),
           dict(f=32, who='mom', do='reach_grab', side='r', target_world=ZIPC, dur=14, hold=14, release=True),
           dict(f=74, who='mom', do='reach_grab', side='r', target_world=(BAG[0] + 0.26, BAG[1] - 0.02, BAG[2] + 0.16), dur=14, hold=4, release=True),
           dict(f=-4, who='boy', do='expr', name='soft'),
           dict(f=8, who='boy', do='peek', side='r', dur=14, hold=60)],
    camera=KCAM,
)


def extra(ctx):
    G, MT = ctx['G'], ctx['MT']
    kitchen_light(); raise_pendant()
    lunchbox(ctx, at=(-0.5, -0.6, 0.75), lid_deg=0)               # packed + closed from s2
    cr = G.box(None, 'crayons', (0.11, 0.06, 0.02), MT.matte('#f2c94c', 0.8), (-0.95, -0.55, 0.76), bevel=0.003)
    for i, c in enumerate(('#c4322a', '#2f6b9a', '#3f8f4a', '#e8873a')):
        G.box(cr, 'crayon', (0.012, 0.012, 0.05), MT.matte(c, 0.7), (-0.035 + i * 0.022, 0.0, 0.03), bevel=0.002)
    vis(cr, None, 16)
    jk = G.box(None, 'jacket', (0.2, 0.15, 0.05), MT.matte('#3f6b9a', 0.9), (-0.68, -0.74, 0.775), bevel=0.012)
    G.box(jk, 'jacket_collar', (0.2, 0.03, 0.012), MT.matte('#f2c94c', 0.9), (0, 0.055, 0.03), bevel=0.004)
    vis(jk, None, 18)
    name_tag_flat(ctx, (BAG[0] + 0.26, BAG[1] - 0.02, 0.75), (BAG[0], BAG[1], BAG[2] + 0.33), letters_at=[89, 91, 93])
    slot = G.box(None, 'zip_open', (1.0, 0.018, 0.006), MT.matte('#1a1412', 0.9), (0, 0, 0))   # the open mouth of the zip
    tab = G.box(None, 'zip_pull', (0.014, 0.03, 0.02), MT.matte('#c9a45a', 0.5), (0, 0, 0), bevel=0.003)
    G.box(None, 'zip_teeth', (0.11, 0.008, 0.004), MT.matte('#2a2420', 0.7), (BAG[0], BAG[1], BAG[2] + 0.325))
    ctx['objs']['zip_open'] = slot; ctx['objs']['zip_pull'] = tab


def per_frame(ctx, f):
    t = min(1.0, max(0.0, (f - ZF[0]) / float(ZF[1] - ZF[0]))); t = t * t * (3 - 2 * t)
    x = ZIP0[0] + (ZIP1[0] - ZIP0[0]) * t; z = BAG[2] + 0.326
    tab = ctx['objs']['zip_pull']; tab.location = (x, BAG[1] - 0.012, z + 0.006); tab.keyframe_insert('location', frame=f)
    slot = ctx['objs']['zip_open']; ln = max(0.0005, ZIP1[0] - x)
    slot.location = (x + ln / 2, BAG[1], z + 0.002); slot.scale = (ln, 0.018, 0.006)   # G.box without bevel = unit cube scaled to size
    slot.keyframe_insert('location', frame=f); slot.keyframe_insert('scale', frame=f)
    if f == 96:
        write_cues(ctx, '013_s3', 169, [('crayons into bag', 16), ('jacket into bag', 18), ('zip start', ZF[0]), ('zip end', ZF[1]),
                                        ('tag: L', 89), ('tag: E', 91), ('tag: O', 93)])
