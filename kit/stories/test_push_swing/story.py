"""Handling test (Dec 9, step 3): push_swing. A girl swings in the park, dad stands behind and pushes her."""
STORY = dict(
    frames=120, samples=12, room='park', variant='sun',
    cast=[dict(id='girl', kind='kid', hair='pigtails', outfit='dress', skin='light', hair_col='auburn',
               colors=dict(top='#e9c46a', bottom='#e9c46a'), at=(-1.45, 3.4), yaw=0),
          dict(id='dad', kind='man', hair='short', outfit='tartan_shirt', skin='light', hair_col='brown',
               colors=dict(top='#2f6b9a', bottom='#3a4a5a'), at=(-1.45, 4.6), yaw=180)],
    beats=[],
    camera=dict(start=(-0.7, 0.4, 1.7), aim=(-1.45, 4.0, 0.9), lens=34),   # near-front between the frame legs
)


def extra(ctx):
    import riding as RI
    import bpy
    RI.push_swing(ctx['cast']['dad'], ctx['cast']['girl'], 1, 120, bpy.data.objects['swings'], seat=0)
