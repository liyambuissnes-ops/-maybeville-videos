"""013 "What your mom did after she turned off the light" (plan v2): 7 shots, 6 beats, 528 frames (22 s) at 24 fps.
Loop: s6b ends on mom's hand at the lamp = s1 frame 1. Frames below count over the whole video."""
VIDEO = dict(
    shots=['013_s1', '013_s2', '013_s3', '013_s4', '013_s5', '013_s6a', '013_s6b'],
    text=dict(
        title=dict(lines=['What your mom did', 'after she turned', 'off the *light*'], start=1, end=72, size=66, y=340),
        captions=[
            dict(text='The night before my first day of school\u2026', start=1, end=72),
            dict(text='She made my lunch. Crusts off.', start=73, end=168),
            dict(text='Packed my bag. Wrote my name on everything.', start=169, end=264),
            dict(text='And she wrote me a note\u2026 because I couldn\u2019t read yet.', start=265, end=384),
            dict(text='She never knew\u2026', start=385, end=456),
            dict(text='\u2026I was watching the whole time.', start=457, end=528, gold=True)],
        brand='MAYBEVILLE'),
)
