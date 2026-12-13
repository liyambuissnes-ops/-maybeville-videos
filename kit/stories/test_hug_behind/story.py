"""hug_from_behind test (from audit living_pair2).
Room living; moves: group_hug, hand_on_shoulder, hug_from_behind."""
STORY = dict(
    frames=72,
    samples=8,
    room='living',
    variant='day',
    props=[
    ],
    cast=[
        {'id': 'm3', 'kind': 'man', 'hair': 'short', 'outfit': 'sweater', 'skin': 'tan', 'hair_col': 'brown', 'colors': {'top': '#3f6a8a', 'bottom': '#4a4038'}, 'at': [0.404, -1.04], 'yaw': -1.6},
        {'id': 'w4', 'kind': 'woman', 'hair': 'bun', 'outfit': 'cardigan', 'skin': 'light', 'hair_col': 'dark_brown', 'colors': {'top': '#b8573a', 'bottom': '#4d5d73', 'accent': '#efe4cf'}, 'at': [0.396, -1.36], 'yaw': -1.6},
    ],
    beats=[
        {'f': 4, 'who': ['m3', 'w4'], 'do': 'hug_from_behind'},
    ],
)


