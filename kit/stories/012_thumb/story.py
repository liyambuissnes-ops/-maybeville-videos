"""012 thumbnail poster (NOT in the video): Mom and her daughter cheek-to-cheek behind the cake, laughing, the family
behind them, and a huge teal-nailed thumb in the top-right corner. 1080x1920 (frame 1 only)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
CAM = (0.47, -0.8, 1.38); AIM = (0.47, 0.75, 1.22)
STORY = dict(
    frames=1, samples=int(os.environ.get('SAMPLES', 32)), room='living', variant='day', drop=DROP,
    props=room_props(17),
    cast=family(14) + [dict(TEEN, at=(0.3, 0.74), yaw=6), dict(MOM, at=(0.64, 0.76), yaw=-10)],
    beats=family_beats() + [dict(f=-30, who='teen', do='lean_over', amount=0.35, hold=80, hands=False),
                            dict(f=-30, who='mom', do='lean_over', amount=0.35, hold=80, hands=False),
                            dict(f=-4, who='teen', do='expr', name='laugh_closed'), dict(f=-4, who='mom', do='expr', name='joy')],
    camera=dict(start=CAM, aim=AIM, lens=28, fstop=5.6, focus=(0.47, 0.75, 1.4)),
)


def extra(ctx):
    import bpy
    party(ctx['G'], ctx['MT']); cam_thumb(ctx['G'], ctx['MT'], CAM, AIM)
    bpy.context.scene.render.resolution_percentage = 200
