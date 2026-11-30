import sys
from PIL import Image, ImageDraw, ImageFont
rows = eval(sys.argv[2]); out = sys.argv[1]
fw, fh, lab = 360, 640, 50
F = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", 26)
g = Image.new("RGB", (fw * 4 + 30, (fh + lab) * len(rows)), (24, 24, 28)); d = ImageDraw.Draw(g)
for r, (title, frames) in enumerate(rows):
    y = r * (fh + lab)
    d.text((10, y + 10), title, font=F, fill=(255, 220, 150))
    for c, f in enumerate(frames):
        im = Image.open("tgo/o_%04d.png" % f).convert("RGB").resize((fw, fh))
        g.paste(im, (c * (fw + 10), y + lab))
        d.text((c * (fw + 10) + 8, y + lab + 6), "%.1fs" % ((f - 1) / 24), font=F, fill="white")
g.save(out, quality=90); print(out, g.size)
