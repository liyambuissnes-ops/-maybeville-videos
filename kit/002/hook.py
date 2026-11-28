import os
from PIL import Image, ImageDraw, ImageFilter
os.makedirs('ohook', exist_ok=True)
W, H = 1080, 1920
for j in range(24):
    src = Image.open('o7/o_%04d.png' % (800 + j)).convert('RGB')
    z = 1.6 + 0.25 * (j / 23)
    cw, ch = W / z, H / z; cx, cy = 540, 880
    im = src.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.LANCZOS)
    # red edge pulse
    v = Image.new('L', (W, H), 0); d = ImageDraw.Draw(v); d.rectangle((70, 70, W - 70, H - 70), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(90))
    red = Image.new('RGB', (W, H), (190, 20, 25))
    a = 0.35 * (0.6 + 0.4 * (j % 6 < 3))
    im = Image.composite(im, Image.blend(im, red, a), v)
    if j >= 22:  # white flash into the story
        im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), 0.55 if j == 22 else 0.9)
    im.save('ohook/h_%04d.png' % (j + 1))
print('hook ok')
