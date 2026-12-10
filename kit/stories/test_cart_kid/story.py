"""Handling test (Dec 10, step 3): kid_in_cart. Mom pushes the cart down the aisle, the toddler rides in the seat."""
STORY = dict(
    frames=96, samples=12, room='supermarket', variant='store',
    props=[dict(fn='P.shopping_cart', name='cart', at=(0.4, -2.0, 0), rot=-90)],
    cast=[dict(id='mom', kind='woman', hair='bob', outfit='sweater', skin='tan', hair_col='black',
               colors=dict(top='#7a3a4a', bottom='#3a4a5a'), at=(0.4, -1.2), yaw=180),
          dict(id='tot', kind='toddler', hair='curly', outfit='overalls', skin='tan', hair_col='black',
               colors=dict(top='#e9c46a', bottom='#2f6b9a'), at=(0.4, -2.0), yaw=0)],
    beats=[dict(f=1, who=['mom', 'tot'], do='kid_in_cart', until=92, cart='@cart', path=[(0.4, -1.2), (0.4, -4.6)])],
    camera=dict(start=(0.9, -8.2, 1.5), aim=(0.4, -3.2, 1.0), lens=30),
)
