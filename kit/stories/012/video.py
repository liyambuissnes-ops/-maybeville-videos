"""012 "What if someone was missing from every birthday photo?": 5 shots, 528 frames (22 s) at 24 fps. Loops: the
swipe that starts at f516 continues across the cut into frame 1. Frames below count over the whole video."""
VIDEO = dict(
    shots=['012_s1', '012_s2', '012_s3', '012_s4', ('012_s5', 1, 51), ('012_s5b', 52, 96)],
    text=dict(captions=[
        dict(text='Whose thumb is in every birthday photo?', start=1, end=84),
        dict(text='Seven candles. Ten candles. Same thumb.', start=85, end=216),
        dict(text='This year, I looked past the cake.', start=217, end=368),
        dict(text='It was Mom. She took every one.', start=369, end=432),
        dict(text='Get in the picture, Mom.', start=433, end=515, gold=True)],
        brand='MAYBEVILLE'),
)
