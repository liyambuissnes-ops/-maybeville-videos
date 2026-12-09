"""Handling test (Dec 9): real photos of kit people in the set (screens.portrait): two polaroids on the fridge and a
family photo standing on the counter. No people in the shot, a slow push."""
KID = dict(kind='kid', hair='pigtails', outfit='tshirt', skin='light', hair_col='auburn', colors=dict(top='mustard', print='none', bottom='navy'))
DAD = dict(kind='man', hair='short', outfit='sweater', skin='tan', hair_col='brown', colors=dict(top='#3f5f62', bottom='#4d4a44'))
MOM = dict(kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='dark_brown', colors=dict(top='#b8573a', bottom='#4d5d73'))

STORY = dict(
    frames=24, samples=12, room='kitchen_day', variant='day',
    props=[dict(fn='SC.polaroid', name='pola1', at=(-1.68, 0.672, 1.38), person=KID, tilt=-6, expr='grin'),
           dict(fn='SC.polaroid', name='pola2', at=(-1.45, 0.672, 1.30), person=[DAD, KID], tilt=5, bg='#e9c46a', magnet='#2f6b9a'),
           dict(fn='SC.framed_photo', name='family', at=(-0.62, 1.2, 1.06), rot=-12, person=[DAD, KID, MOM], w=0.24, h=0.2,
                stand=True, expr='grin', bg='#9fc4d8')],
    camera=dict(start=(-0.55, -0.55, 1.32), end=(-0.65, -0.35, 1.3), aim=(-1.25, 0.8, 1.18), lens=28, fstop=3.0),
)
