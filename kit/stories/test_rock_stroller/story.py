"""Handling test (Dec 10, step 3): rock_stroller. Mom rocks the stroller on the porch, the baby is asleep."""
STORY = dict(
    frames=96, samples=12, room='street', variant='sun',
    props=[dict(fn='RI.stroller3', name='stroller', at=(0.6, 1.66, 0.12), col='#7a9a6a', canopy=1.0)],
    cast=[dict(id='mom', kind='woman', hair='bun', outfit='cardigan', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#4d5d73'), at=(-0.25, 1.66), yaw=90)],
    beats=[dict(f=1, who='mom', do='rock_stroller', until=92, stroller='@stroller')],
    camera=dict(start=(1.3, -1.6, 1.2), aim=(0.3, 1.66, 0.75), lens=30),
)


def extra(ctx):
    ctx['cast']['mom'].arm.location.z = 0.12
