"""Acting test (Dec 10, step 4 E): silent_cry (teen) and hold_back_tears (mom), side by side."""
STORY = dict(
    frames=96, samples=12, room='living', variant='day',
    cast=[dict(id='teen', kind='teen', hair='long', outfit='hoodie', skin='tan', hair_col='black',
               colors=dict(top='#7a9a6a', bottom='#3a4a5a'), at='#pair_a'),
          dict(id='mom', kind='woman', hair='bob', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#c4532f', bottom='#3a4a5a'), at='#pair_b')],
    beats=[dict(f=1, who='teen', do='silent_cry', until=96),
           dict(f=1, who='mom', do='hold_back_tears', until=96)],
)
