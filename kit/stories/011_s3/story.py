"""Video 011, section 3 (age 10). He sleeps (he stopped asking). She stands by the bed, looks at him, leans down and
kisses his forehead. VFX: the moonlight slides slowly over the wall (a cloud passing the window)."""
MOM = dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='tan', hair_col='auburn',
           colors=dict(top='#b5533c', bottom='#39424f', accent='#efe3c8', print='none', shoe='#efe3c8'))
KID = dict(id='kid', kind='kid', hair='short', outfit='pajamas', skin='tan', hair_col='dark_brown',
           colors=dict(pj1='#cfd9e6', pj2='#3f5f8a'))

STORY = dict(
    frames=120, samples=12, room='grow_bedroom', variant='age10', drop=['pillow_seam*'],
    props=[],
    cast=[dict(MOM, at=(-0.53, 0.74), yaw=-112), dict(KID, at=(-1.3, 0.55), yaw=0)],
    beats=[
        dict(f=-4, who='kid', do='lie_asleep', until=126, bed_top_world=(-1.3, -0.1, 0.70), yaw=0),
        dict(f=-4, who='kid', do='expr', name='asleep'),
        dict(f=1, who='mom', do='look_at', target_world='^kid', dur=12),
        dict(f=1, who='mom', do='expr', name='soft'),
        dict(f=36, who=['mom', 'kid'], do='kiss_forehead', dur=16, hold=26),
        dict(f=98, who='mom', do='expr', name='smile'),
    ],
    light=dict(view_k=4.0),
)


def extra(ctx):
    import bpy, math
    mk = bpy.data.objects['moon_key']                    # the moonlight drifts across the wall
    for f, dx, e in ((1, -0.5, 1.0), (60, 0.0, 0.55), (120, 0.5, 1.0)):
        mk.location.x = -0.5 + dx; mk.data.energy = 9.0 * e * 1.6
        mk.keyframe_insert('location', index=0, frame=f); mk.data.keyframe_insert('energy', frame=f)


def per_frame(ctx, f):
    if f == 1:
        import bedtime as BT
        BT.tuck_in(ctx, 'kid', ctx['MT'].weave('#4f7fa8', 120.0, bump=0.1))
