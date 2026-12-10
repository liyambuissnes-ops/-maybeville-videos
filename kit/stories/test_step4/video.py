"""Step-4 check (Dec 10): acting (E) + everyday handling (A), one shot each, joined by tools/join_shots.ps1 -Video test_step4."""
SH = ['test_wait_window', 'test_doze', 'test_tears', 'test_laugh_fidget', 'test_mug', 'test_write_draw', 'test_tablet_remote',
      'test_gift', 'test_hat', 'test_care2', 'test_plates', 'test_chores', 'test_slide', 'test_sled']
LEN = [120, 110, 96, 96, 120, 110, 96, 96, 84, 150, 150, 110, 72, 120]
NAMES = ['wait_by_window + check_watch', 'fall_asleep_sitting', 'silent_cry + hold_back_tears', 'laugh_together + nervous_fidget',
         'hold_warm + blow_on_drink', 'write_note + kid_draw', 'tablet_tap + point_remote', 'give_gift', 'put_hat_on',
         'zip_jacket + fix_collar', 'carry / set down / slide plate', 'sweep + water_plant', 'slide_down', 'sled_pull']
_caps, _s = [], 1
for n, l in zip(NAMES, LEN):
    _caps.append(dict(text=n, start=_s, end=_s + l - 1)); _s += l
VIDEO = dict(shots=SH, text=dict(captions=_caps, label=dict(title='TEST: ACTING + HANDLING', counts=[[1, '4']], sub='DEC 10'),
                                 brand='MAYBEVILLE'))
