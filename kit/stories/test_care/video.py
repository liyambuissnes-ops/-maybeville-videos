"""Step-2 check (Dec 9): kid + baby care moves, one shot each, joined by tools/join_shots.ps1 -Video test_care."""
SH = ['test_pickup_hip', 'test_lap_tickle', 'test_airplane', 'test_bottle', 'test_burp', 'test_wipe_face', 'test_brush_hair',
      'test_tie_shoes', 'test_bedtime']
LEN = [84, 84, 96, 48, 48, 96, 84, 110, 72]
NAMES = ['pick_up_crying_kid + carry_on_hip', 'sit_on_lap + tickle', 'lift_overhead', 'bottle_feed', 'burp_on_shoulder',
         'wipe_tears + hold_face', 'brush_hair', 'tie_shoes', 'read_bedtime_story']
_caps, _s = [], 1
for n, l in zip(NAMES, LEN):
    _caps.append(dict(text=n, start=_s, end=_s + l - 1)); _s += l
VIDEO = dict(shots=SH, text=dict(captions=_caps, label=dict(title='TEST: KID + BABY CARE', counts=[[1, '2']], sub='DEC 9'),
                                 brand='MAYBEVILLE'))
