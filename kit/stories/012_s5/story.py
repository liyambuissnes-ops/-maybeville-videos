"""012 s5 (video f433-528): Mom already alongside her daughter, both lean into a photo taken by a phone propped on the
sideboard; then a cut to the opening close-up: she looks at the new photo, swipes at f84 (= video f516) and the old
thumb photo slides in across the loop seam."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/012/common012.py').read())
CUT = 52
STORY = dict(
    frames=96, samples=12, room='living', variant='day', drop=DROP,
    props=room_props(17) + [dict(fn='P2.dresser2', name='sideboard', at=(0.42, -1.1, 0), w=0.8),
                            dict(fn='P.phone', name='pphone', at=(0.42, -1.12, 0.975)),
                            dict(fn='P.phone', name='phone', at=(0.3, 0.2, 0.76))],
    cast=family(14) + [dict(TEEN, at=SPOT_TEEN, yaw=0), dict(MOM, at=(0.72, 0.74), yaw=-8), VIEWER],
    beats=family_beats() + [dict(f=-30, who='teen', do='lean_over', amount=0.45, hold=CUT - 6, hands=False),
           dict(f=-30, who='mom', do='lean_over', amount=0.45, hold=200, back=False, hands=False),
           dict(f=-4, who='teen', do='expr', name='grin'), dict(f=-4, who='mom', do='expr', name='joy'),
           dict(f=CUT - 22, who=['teen', 'viewer'], do='show_phone', phone='@phone', hold=400),
           dict(f=CUT + 30, who='teen', do='expr', eyes='worried', mouth='neutral'),
           dict(f=CUT, who='teen', do='expr', name='soft')],
    camera=dict(shots=[dict(f=1, start=(0.32, -1.85, 1.35), aim=(0.3, 0.8, 1.12), lens=26, fstop=4.0, focus='^teen'),
                       dict(f=CUT, **CLOSE_CAM)]),
)


def extra(ctx):
    import screens as SC
    party(ctx['G'], ctx['MT']); teal_nail(ctx); hide_person(ctx, 'viewer')
    SC.put_screen(ctx['objs']['pphone'], photo_png(17), f=1)
    swipe(ctx['objs']['phone'], photo_png(17), photo_png(7), 84, 106)


def per_frame(ctx, f):
    if f == CUT:                                           # Mom steps out (hidden behind the cut): the loop frame has no Mom
        for pid in ('mom',):
            hide_person(ctx, pid, CUT)
        for nm in ('sideboard', 'pphone'):                 # the propped phone + sideboard sit in front of the loop camera
            r_ = ctx['objs'][nm]
            for o in [r_] + list(r_.children_recursive):
                o.hide_render = False; o.keyframe_insert('hide_render', frame=CUT - 1)
                o.hide_render = True; o.keyframe_insert('hide_render', frame=CUT)
