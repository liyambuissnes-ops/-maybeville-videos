"""013 s6b LOOP end (video f486-528): back in bed, he lands with a little bounce, eyes squeezed shut, smiling. Mom's
hand reaches for the lamp (lamp still on): same camera and lamp as frame 1 of s1 = the loop seam."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
STORY = dict(
    frames=43, samples=12, room='boy_bedroom', variant='night', drop=BED_DROP, scan_ignore=('blanket',),
    props=[dict(fn='P2.nightstand2', name='stand', at=STAND, rot=0, on=True, power=25)],
    cast=[dict(BOY, at=BED_TOP[:2], yaw=0), dict(MOM, at=SPOT_MOM_BED, yaw=-90)],
    beats=[dict(f=-20, who='boy', do='lie_asleep', until=60, bed_top_world=BED_TOP, yaw=0),
           dict(f=1, who='boy', do='expr', eyes='happy', mouth='smile'),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=28, who='mom', do='reach_grab', side='r', target_world=LAMP, dur=14, hold=8, release=True),
           dict(f=27, who='mom', do='look_at', target_world=(LAMP[0] - 0.25, LAMP[1] + 0.1, LAMP[2] + 0.35), dur=8)],
    camera=dict(shots=[dict(f=1, **BED_CAM), dict(f=26, **LAMP_CAM)]),
)


def extra(ctx):
    moon(ctx)
    t = teddy(ctx); t.location = (-1.5, 1.12, 0.6); t.rotation_euler = (0, 0, math.radians(-20))


def per_frame(ctx, f):                                   # the landing bounce: small, smooth, dies out by f16
    if f == 1:                                             # the quilt bends around him (shaped at rest, f30)
        drape_blanket(ctx)
    if f <= 19:
        a = ctx["cast"]["boy"].arm; b = ctx["objs"]["blanket"]
        k = 0.03 * math.exp(-f / 6.0) * (1 + math.cos(f * 2 * math.pi / 9.0)) / 2 if f <= 18 else 0.0
        if f == 1:
            ctx["z0"] = a.location.z                          # base height once (adding to the evaluated value drifted up)
        a.location.z = ctx["z0"] + k; a.keyframe_insert("location", index=2, frame=f)
        b.location.z = k; b.keyframe_insert("location", index=2, frame=f)   # the quilt rides the bounce with him
