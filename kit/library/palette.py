"""ONE shared colour palette for the Maybeville library (hex sRGB). Use these names in story files.
  from palette import SKIN, HAIR, CLOTH
  build_person(..., skin=SKIN['tan'], hair_col=HAIR['brown'], colors=dict(top=CLOTH['warm_red']))"""

SKIN = {                      # 6 skin tones, warm and natural (flat matte)
    'fair': '#efc4a0',
    'light': '#e3ab82',
    'tan': '#d48850',
    'olive': '#c08a5c',
    'brown': '#9a6440',
    'deep': '#6e4428',
}

HAIR = {
    'black': '#1c1410',
    'dark_brown': '#2e1c12',
    'brown': '#4a2a18',
    'auburn': '#6e2e18',
    'blonde': '#c99a52',
    'gray': '#8c877e',
    'white': '#e2ded6',
}

CLOTH = {
    'warm_red': '#c8261e',
    'mustard': '#d9a52a',
    'forest_green': '#3f6b45',
    'navy': '#2a3550',
    'sky_blue': '#6fa3d6',
    'purple': '#5a2f9a',
    'cream': '#efe3c8',
    'gray': '#8a8f96',
    # extras seen in the reels
    'lilac': '#8a4fb0',
    'denim': '#3f5a86',
    'tartan_green': '#1f4a2c',
    'white': '#f2efe8',
    'brown': '#6b4a2e',
}

SHOE = {'white': '#f2efe8', 'dark': '#2b2522', 'brown': '#5b3b28', 'yellow': '#e8b23a', 'red': '#c8261e'}
