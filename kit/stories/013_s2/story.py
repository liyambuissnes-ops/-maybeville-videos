"""013 s2 LUNCH (video f73-168): night kitchen under the warm pendant. Mom cuts the crusts off the sandwich on a board
(4 knife cuts), puts it in the lunchbox, adds apple slices, closes the lid and pats a star sticker on top.
HIDDEN: a small dark shape in the doorway behind her. Sound cues: cues.txt (written by this story)."""
exec(open('C:/Users/sisso/maybeville-videos/kit/stories/013/common013.py').read())
kitchen_door()
L = (-0.5, -0.6, 0.75)                     # lunchbox (her left of centre)
BOARD = (-0.86, -0.4, 0.75)                # cutting board on her right
CUTS = [9, 14, 19, 24]                     # knife touches the board
STORY = dict(
    frames=96, samples=12, room='kitchen_night', variant='night', drop=KDROP + ['chair1*'],
    cast=[dict(MOM, at=SPOT_MOM_K, yaw=0), dict(BOY, at=HIDE_2, yaw=90)],
    beats=[dict(f=-8, who='mom', do='look_at', target_world=(BOARD[0] + 0.1, BOARD[1] - 0.1, 1.0), dur=8),
           dict(f=-4, who='mom', do='expr', name='soft'),
           dict(f=-8, who='mom', do='reach_grab', side='r', target_world=(BOARD[0], BOARD[1], BOARD[2] + 0.14), dur=12, hold=24, release=True),
           dict(f=34, who='mom', do='reach_grab', side='r', target_world=(L[0] - 0.04, L[1], L[2] + 0.12), dur=14, hold=2, release=True),
           dict(f=60, who='mom', do='reach_grab', side='l', target_world=(L[0] + 0.05, L[1] + 0.02, L[2] + 0.13), dur=14, hold=18, release=True),
           dict(f=-4, who='boy', do='expr', name='soft')],
    camera=KCAM,
)


def extra(ctx):
    G, MT = ctx['G'], ctx['MT']
    kitchen_light(); raise_pendant()
    lb = lunchbox(ctx, at=L)
    vis(lb['sandwich'], 46); vis(lb['apples'], 74); vis(lb['star'], 88)
    h = lb['hinge']                                              # she closes the lid f78-84
    h.keyframe_insert('rotation_euler', index=0, frame=78)
    h.rotation_euler.x = 0.0; h.keyframe_insert('rotation_euler', index=0, frame=84)
    G.box(None, 'board', (0.26, 0.18, 0.018), MT.matte('#c99a62', 0.85), (BOARD[0], BOARD[1], BOARD[2] + 0.009), bevel=0.004)
    sw = G.box(None, 'board_sandwich', (0.12, 0.12, 0.04), MT.matte('#f4e6c4', 0.95), (BOARD[0] + 0.03, BOARD[1], BOARD[2] + 0.038), bevel=0.006)
    G.box(sw, 'board_fill', (0.124, 0.124, 0.008), MT.matte('#c9844a', 0.9), (0, 0, 0), bevel=0.002)
    vis(sw, None, 46)                                            # it moves into the lunchbox when her hand gets there
    for i, f in enumerate(CUTS):                                 # a crust strip falls off at each cut
        s = G.box(None, 'crust%d' % i, (0.12, 0.012, 0.012) if i % 2 == 0 else (0.012, 0.12, 0.012), MT.matte('#b9844f', 0.9),
                  (BOARD[0] + 0.03 + (0, 0.1, 0, -0.1)[i] * 0.8, BOARD[1] + (0.09, 0, -0.09, 0)[i], BOARD[2] + 0.024), bevel=0.003)
        vis(s, f)
    k = G.box(None, 'knife', (0.012, 0.16, 0.022), MT.matte('#c9ccd0', 0.5), (0, 0, 0), bevel=0.002)
    G.box(k, 'knife_handle', (0.016, 0.08, 0.02), MT.matte('#2a2420', 0.8), (0, 0.11, 0.002), bevel=0.004)
    ctx['objs']['knife'] = k; vis(k, None, 32)
    kd = G.box(None, 'knife_down', (0.012, 0.16, 0.004), MT.matte('#c9ccd0', 0.5), (BOARD[0] - 0.1, BOARD[1] - 0.12, BOARD[2] + 0.02), bevel=0.001)
    G.box(kd, 'knife_down_handle', (0.016, 0.08, 0.012), MT.matte('#2a2420', 0.8), (0, 0.11, 0.002), bevel=0.003)
    vis(kd, 32)


def per_frame(ctx, f):
    """the knife rides her right hand; 4 quick chops (down to the board at CUTS)"""
    if f <= 32:
        a = ctx['cast']['mom'].arm; k = ctx['objs']['knife']
        hp = a.matrix_world @ a.pose.bones['hand_r'].tail
        d = min(abs(f - c) for c in CUTS)
        chop = 0.05 * min(1.0, d / 2.5) if f >= CUTS[0] - 3 else 0.06
        k.location = (hp.x + 0.02, hp.y - 0.1, max(BOARD[2] + 0.03 + chop, hp.z - 0.04) if f < CUTS[0] - 3 else BOARD[2] + 0.03 + chop)
        k.rotation_euler = (0, 0, 0); k.keyframe_insert('location', frame=f); k.keyframe_insert('rotation_euler', frame=f)
    if f == 96:
        write_cues(ctx, '013_s2', 73, [('knife cut', c) for c in CUTS] + [('sandwich into lunchbox', 46), ('apple slices in', 74), ('lid closes', 84),
                                                                          ('sticker pat', 88)])
