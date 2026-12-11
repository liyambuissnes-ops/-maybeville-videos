"""010 "What if AI disappeared from Earth?": 7 shots of one locked downtown camera, 5 s each (840 frames, 35 s).
Frames below count over the whole video."""
VIDEO = dict(
    shots=['010_s1', '010_s2', '010_s3', '010_s4', '010_s5', '010_s6', '010_s7'],
    text=dict(captions=[
        dict(text='at 8:02 AM, every AI on Earth went dark.', start=1, end=120),
        dict(text='nobody knew how to get anywhere.', start=121, end=240),
        dict(text='so we did it the old way.', start=241, end=360),
        dict(text='the city sounded different.', start=361, end=480),
        dict(text='people started looking up.', start=481, end=600),
        dict(text='and every evening, everyone came home.', start=601, end=720),
        dict(text='AI came back...', start=721, end=770),
        dict(text='would you go back?', start=771, end=814, gold=True),
        dict(text='comment YES or NO.', start=815, end=840, gold=True)],
        label=dict(title='DAYS WITHOUT AI', counts=[[1, '0'], [121, '1'], [241, '3'], [361, '7'], [481, '14'], [601, '30'], [721, '31']]),
        brand='MAYBEVILLE'),
)
