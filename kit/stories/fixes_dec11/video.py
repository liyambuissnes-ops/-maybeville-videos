"""Dec 11 bug-guard fixes: one shot per fixed move (each shot passes the bug scan first)."""
VIDEO = dict(
    shots=['test_walk', 'fix_high_five', 'fix_hand_on_shoulder', 'fix_pat_head', 'test_kiss', 'fix_lean_on_shoulder',
           'fix_lift_overhead', ('fix_jump', 1, 60), 'fix_phone_only'],
    text=dict(captions=[
        dict(text='walk: smooth turns + arm swing', start=1, end=96),
        dict(text='high five', start=97, end=155),
        dict(text='hand on shoulder', start=156, end=226),
        dict(text='pat head', start=227, end=291),
        dict(text='forehead kiss', start=292, end=373),
        dict(text='lean on shoulder', start=374, end=455),
        dict(text='airplane lift', start=456, end=557),
        dict(text='happy jump', start=558, end=617),
        dict(text='phone call', start=618, end=757),
    ], brand='MAYBEVILLE'),
)
