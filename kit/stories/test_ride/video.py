"""Step-3 check (Dec 10): riding, pushing, driving, one shot each, joined by tools/join_shots.ps1 -Video test_ride."""
SH = ['test_ride_bike', 'test_push_stroller', 'test_push_swing', 'test_drive']
LEN = [120, 120, 120, 96]
NAMES = ['ride_bike', 'push_stroller', 'push_swing', 'drive']
_caps, _s = [], 1
for n, l in zip(NAMES, LEN):
    _caps.append(dict(text=n, start=_s, end=_s + l - 1)); _s += l
VIDEO = dict(shots=SH, text=dict(captions=_caps, label=dict(title='TEST: RIDING + DRIVING', counts=[[1, '3']], sub='DEC 10'),
                                 brand='MAYBEVILLE'))
