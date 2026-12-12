"""011 "What if you saw what she did after you fell ASLEEP?": 7 shots of one locked bedroom camera, 5 s each (840 frames,
35 s). Section 1 cuts to her eyes under the bed (f14-40), section 7 cuts to the note and back to her face.
Frames below count over the whole video. Nights: from the 5th birthday, 365.25 nights a year."""
VIDEO = dict(
    shots=['011_s1', '011_s2', '011_s3', '011_s4', '011_s5', '011_s6', '011_s7'],
    text=dict(captions=[
        dict(text='you asked her to check for monsters. once.', start=1, end=120),
        dict(text='she checked every night after that.', start=121, end=240),
        dict(text='even when you stopped asking.', start=241, end=360),
        dict(text='then you told her to stop.', start=361, end=480),
        dict(text='so she waited until you were asleep.', start=481, end=600),
        dict(text='then you moved out. she checked anyway.', start=601, end=720),
        dict(text='you knew.', start=721, end=800, gold=True),
        dict(text='send this to the one who checked on you.', start=801, end=840, gold=True)],
        label=dict(title='NIGHTS SHE CHECKED', counts=[[1, '1'], [121, '730'], [241, '1,826'], [361, '3,286'], [481, '3,286'],
                                                         [601, '4,931'], [721, '4,931']],
                   subs=[[1, "YOU'RE 5"], [121, "YOU'RE 7"], [241, "YOU'RE 10"], [361, "YOU'RE 14"], [481, "YOU'RE 14"],
                         [601, "YOU'RE 18"], [721, "YOU'RE 18"]]),
        brand='MAYBEVILLE'),
)
