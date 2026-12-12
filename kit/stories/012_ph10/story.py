"""012 old birthday photo, age 10: the whole family around her at the cake (Dad, Grandma, little brother) and Mom's
teal thumb in the top-right corner: Mom is the one missing, she is taking it (still, -Still)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
CAM = PHOTO_CAM; AIM = PHOTO_AIM
STORY = dict(
    frames=1, samples=int(os.environ.get('SAMPLES', 32)), room='living', variant='day', drop=DROP,
    props=room_props(10),
    cast=family(7, KID10),
    beats=family_beats() + [dict(f=-4, who='kid', do='expr', name='grin')],
    camera=dict(start=CAM, aim=AIM, lens=24, fstop=11, focus=(0.3, 0.72, 1.0)),
)


def extra(ctx):
    import bpy
    party(ctx['G'], ctx['MT']); cam_thumb(ctx['G'], ctx['MT'], CAM, AIM)
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 1160, 100
