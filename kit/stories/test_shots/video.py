"""Step-0 test (Dec 9): two story folders joined into one MP4 by tools/join_shots.ps1 -Video test_shots.
Each shot also has a camera cut inside it, so the video has 4 camera set-ups. Frames below count over the whole video."""
VIDEO = dict(
    shots=['test_shots_s1', 'test_shots_s2'],
    text=dict(captions=[dict(text='he always saved you the good seat.', start=1, end=48),
                        dict(text='she always had time for you.', start=49, end=108, gold=True)],
              label=dict(title='TEST: JOINED SHOTS', counts=[[1, '1'], [49, '2']], sub='DEC 9'), brand='MAYBEVILLE'),
)
