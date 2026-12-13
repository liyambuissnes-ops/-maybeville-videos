"""013 s1 HOOK (video f1-72): kid's bedroom at night. Frame 1: mom's hand already at the bedside lamp (moving); click at
f8 -> blue dark. Then she tucks the blanket and kisses his forehead. He looks asleep. Same camera as s6b (loop seam)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
STORY = dict(
    frames=72, samples=12, room='boy_bedroom', variant='night', drop=BED_DROP, scan_ignore=('blanket',),
    props=[dict(fn='P2.nightstand2', name='stand', at=STAND, rot=0, on=True, power=25)],
    cast=[dict(BOY, at=BED_TOP[:2], yaw=0), dict(MOM, at=SPOT_MOM_BED, yaw=-90)],
    beats=[dict(f=-20, who='boy', do='lie_asleep', until=90, bed_top_world=BED_TOP, yaw=0),
           dict(f=-12, who='mom', do='reach_grab', side='r', target_world=LAMP, dur=14, hold=8, release=True),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=10, who='mom', do='tuck_blanket', blanket=None, bed_top_world=(-0.95, 0.56, 0.78), dur=20),
           dict(f=46, who='mom', do='rest', bones=['clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r']),
           dict(f=48, who=['mom', 'boy'], do='kiss_forehead', dur=18, hold=8)],
    camera=dict(shots=[dict(f=1, **LAMP_CAM), dict(f=12, **BED_CAM)]),
)


def extra(ctx):
    t = teddy(ctx); t.location = (-1.5, 1.12, 0.6); t.rotation_euler = (0, 0, math.radians(-20))
    lamp(ctx, f_click=8); moon(ctx, f_click=8)


def per_frame(ctx, f):
    if f == 1:                                             # the quilt bends around him (shaped on his lying pose)
        drape_blanket(ctx)
