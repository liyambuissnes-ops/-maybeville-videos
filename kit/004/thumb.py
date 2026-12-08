# Shorts thumbnails for 004 (1080x1920). C = giant thought bubble holding the title; D = bus stranger circled.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1080, 1920; OUT = "/home/claude/-maybeville-videos/thumbs/"
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
INK = (20, 20, 28); RED = (230, 40, 40); GOLD = (255, 210, 60); WHITE = (255, 255, 255)
def F(p, s):
    f = ImageFont.truetype(p, int(s))
    if p == SERIF:
        try: f.set_variation_by_axes([800])
        except Exception: pass
    return f
def pop(im): return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.45)).enhance(1.12)
def shifted(path, dy):
    src = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    can = src.crop((0, 0, W, H - dy)); top = src.crop((0, 0, W, 8)).resize((W, dy))
    out = Image.new("RGB", (W, H)); out.paste(top, (0, 0)); out.paste(can, (0, dy)); return pop(out)
def fit(d, t, p, s, mw):
    while d.textlength(t, font=F(p, s)) > mw: s -= 2
    return F(p, s)
# ---- C: the title IS the thought ----
im = shifted("/home/claude/work/s1/f_0005.png", 330).convert("RGBA")
sh = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sh)
bx0, by0, bx1, by1 = 70, 330, 1010, 1010
for cx, cy, r in ((260, 450, 190), (540, 400, 220), (820, 450, 190), (190, 700, 200), (890, 700, 200), (380, 880, 170), (700, 880, 170), (540, 650, 330)):
    sd.ellipse((cx - r + 10, cy - r + 16, cx + r + 10, cy + r + 16), fill=(0, 0, 0, 110))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
d = ImageDraw.Draw(im)
for cx, cy, r in ((260, 450, 190), (540, 400, 220), (820, 450, 190), (190, 700, 200), (890, 700, 200), (380, 880, 170), (700, 880, 170), (540, 650, 330)):
    d.ellipse((cx - r - 9, cy - r - 9, cx + r + 9, cy + r + 9), fill=INK)
for cx, cy, r in ((260, 450, 190), (540, 400, 220), (820, 450, 190), (190, 700, 200), (890, 700, 200), (380, 880, 170), (700, 880, 170), (540, 650, 330)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
for (x, y), r in (((600, 1100), 44), ((640, 1190), 30), ((665, 1255), 18)):
    d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=INK); d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE)
rows = [("WHAT IF PEOPLE", INK, 96, 470), ("COULD HEAR", RED, 140, 610), ("YOUR THOUGHTS", INK, 104, 750), ("FOR A DAY?", INK, 96, 875)]
for t, c, s, y in rows: d.text((540, y), t, font=fit(d, t, SERIF, s, 800), fill=c, anchor="mm")
im.convert("RGB").save(OUT + "004-thumb-C.png")
# ---- D: bus stranger hears you ----
im = shifted("/home/claude/work/s2/f_0200.png", 1).convert("RGBA"); d = ImageDraw.Draw(im)
dk = Image.new("RGBA", (W, H)); ImageDraw.Draw(dk).rectangle((0, 0, W, 900), fill=(0, 0, 0, 0))
g = Image.new("L", (W, H)); gd = ImageDraw.Draw(g)
for y in range(H): gd.line((0, y, W, y), fill=int(170 * max(0, min(1, (900 - y) / 500))))
im = Image.composite(Image.new("RGBA", (W, H), (10, 10, 18, 255)), im, g); d = ImageDraw.Draw(im)
rows = [("WHAT IF PEOPLE", WHITE, 110, 330), ("COULD HEAR", GOLD, 150, 480), ("YOUR THOUGHTS", GOLD, 120, 625), ("FOR A DAY?", WHITE, 110, 760)]
for t, c, s, y in rows:
    f = fit(d, t, SERIF, s, 960); d.text((540, y), t, font=f, fill=c, anchor="mm", stroke_width=12, stroke_fill=INK)
d.ellipse((610, 860, 1050, 1250), outline=RED, width=16)       # circle the old man
d.text((830, 1330), "HE HEARD", font=F(SANS, 62), fill=RED, anchor="mm", stroke_width=8, stroke_fill=WHITE)
im.convert("RGB").save(OUT + "004-thumb-D.png")
