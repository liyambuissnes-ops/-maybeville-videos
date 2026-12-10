"""Handling test (Dec 9): bottle_feed. Mom cradles the baby across her arms, bottle teat in the baby's mouth."""
STORY = dict(
    frames=48, samples=12, room='nursery', variant='day',
    props=[dict(fn='P3.baby_bottle', name='bottle', at='#pair_a')],
    cast=[dict(id='mom', kind='woman', hair='ponytail', outfit='sweater', skin='olive', hair_col='dark_brown',
               colors=dict(top='#9fc4d8', bottom='#4d5d73'), at='#pair_a'),
          dict(id='baby', kind='baby', hair='baby', outfit='onesie', skin='olive', hair_col='dark_brown',
               colors=dict(top='#f2ead8'), at='#pair_a')],
    beats=[dict(f=1, who=['mom', 'baby'], do='bottle_feed', until=48, bottle='@bottle')],
    camera=dict(shots=[dict(f=1, on='mom', size='medium')]),
)
