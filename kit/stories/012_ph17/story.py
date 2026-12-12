"""012 the NEW photo (age 17): the whole family at the cake and this time Mom is IN it, leaning in next to her
daughter. Shot from the phone on the sideboard, no thumb (still, -Still)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
CAM = PHOTO_CAM; AIM = PHOTO_AIM
STORY = dict(
    frames=1, samples=int(os.environ.get('SAMPLES', 32)), room='living', variant='day', drop=DROP,
    props=room_props(17),
    cast=family(14, TEEN) + [dict(MOM, at=(0.72, 0.74), yaw=-8)],
    beats=family_beats() + [dict(f=-30, who='teen', do='lean_over', amount=0.4, hold=80, hands=False),
                            dict(f=-30, who='mom', do='lean_over', amount=0.4, hold=80, hands=False),
                            dict(f=-4, who='teen', do='expr', name='laugh_closed'), dict(f=-4, who='mom', do='expr', name='joy')],
    camera=dict(start=CAM, aim=AIM, lens=24, fstop=11, focus=(0.4, 0.72, 1.3)),
)


def extra(ctx):
    import bpy
    party(ctx['G'], ctx['MT'])
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 1160, 100
