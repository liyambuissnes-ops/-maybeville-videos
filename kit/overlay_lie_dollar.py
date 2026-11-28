import sys, os, glob, json, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
FPS = 24
os.makedirs(DST, exist_ok=True)
W, H = 1080, 1920
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"

_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def txt(img, xy, text, f, fill, anchor="la", blur=6, alpha=160):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), text, font=f, fill=(0, 0, 0, alpha), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor)

def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def with_alpha(l, a):
    l.putalpha(l.getchannel("A").point(lambda v: int(v * max(0, min(1, a))))); return l
def fade(t, a, b, r=0.22):
    if t < a or t > b: return 0
    return min(1, (t - a) / r, (b - t) / r)
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)

LIES = [3.9, 7.8, 11.6]
CAPS = [
    (2.7, 5.0, "“Yeah, I’m fine,” you tell your mom."),
    (5.2, 6.7, "Your morning coffee."),
    (6.8, 7.45, "It\u2019s burnt."),
    (7.5, 9.5, "\u201cBest coffee in town!\u201d"),
    (9.7, 11.2, "Your best friend’s new haircut."),
    (11.3, 14.0, "“Bro… it looks great.”"),
    (14.2, 16.4, "“On my way.” “Love it.” “No worries.”"),
    (16.6, 17.9, "Wait\u2026 how many was that?"),
    (18.0, 19.0, "By 6 PM: $43."),
    (19.2, 21.4, "6:48 PM. A text from Mom."),
    (24.8, 26.8, "For once, you tell the truth."),
    (26.9, 28.6, "“No, Mom. I’m not okay.”"),
    (28.7, 30.2, "Balance: still $43."),
]

def balance(t):
    if t < LIES[0]: return 100
    if t < LIES[1]: return 99
    if t < LIES[2]: return 98
    if t < 14.4: return 97
    if t < 17.9: return int(round(97 - (97 - 43) * ease((t - 14.4) / 3.5)))
    return 43

def clock(t):
    if t < 5: return "MONDAY  ·  7:02 AM"
    if t < 9.5: return "MONDAY  ·  8:15 AM"
    if t < 14: return "MONDAY  ·  12:30 PM"
    if t < 19:
        m = int(60 + 300 * min(1, (t - 14) / 4.6)); h = 12 + m // 60; mm = m % 60
        return "MONDAY  ·  %d:%02d PM" % (h - 12 if h > 12 else h, mm)
    return "MONDAY  ·  6:48 PM"

random.seed(5)
CELLS = [(x, y) for x in (170, 400, 680, 910) for y in (560, 760, 960, 1160, 1330)]
POPS = []
order = CELLS[:]
for k in range(40):
    if k % len(order) == 0: random.shuffle(order)
    cx, cy = order[k % len(order)]
    POPS.append((14.4 + k * 0.1, cx + random.uniform(-40, 40), cy + random.uniform(-30, 30)))

def phone_ui(t):
    l = layer(); d = ImageDraw.Draw(l)
    k = ease((t - 21.6) / 0.35)
    y0 = 1960 - int(1200 * k)
    x0, x1 = 230, 850
    sh = layer(); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 12, x1 + 6, y0 + 1300), 70, fill=(0, 0, 0, 170))
    l.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d.rounded_rectangle((x0, y0, x1, y0 + 1300), 70, fill=(14, 15, 18, 255))
    d.rounded_rectangle((x0 + 18, y0 + 18, x1 - 18, y0 + 1282), 56, fill=(26, 28, 34, 255))
    cx = (x0 + x1) // 2
    d.ellipse((cx - 50, y0 + 80, cx + 50, y0 + 180), fill=(232, 120, 90, 255))
    d.text((cx, y0 + 130), "M", font=font(SANS, 48), fill=(255, 255, 255), anchor="mm")
    d.text((cx, y0 + 215), "Mom", font=font(SANS, 34), fill=(255, 255, 255), anchor="ma")
    d.rounded_rectangle((x0 + 50, y0 + 300, x1 - 120, y0 + 390), 40, fill=(58, 60, 68, 255))
    d.text((x0 + 80, y0 + 330), "you sounded off this morning", font=font(SANS, 25), fill=(235, 235, 235), anchor="la")
    if t > 22.4:
        d.rounded_rectangle((x0 + 50, y0 + 410, x0 + 330, y0 + 500), 40, fill=(58, 60, 68, 255))
        d.text((x0 + 80, y0 + 440), "are you okay?", font=font(SANS, 25), fill=(235, 235, 235), anchor="la")
    if t > 23.2:
        dots = "•" * (1 + int(t * 4) % 3)
        d.rounded_rectangle((x1 - 190, y0 + 540, x1 - 50, y0 + 620), 40, fill=(52, 120, 246, 255))
        d.text((x1 - 120, y0 + 578), dots, font=font(SANS, 34), fill=(255, 255, 255), anchor="mm")
    return l

def render_frame(base, t, i):
    over = layer()
    # S4 shake
    if 16.5 <= t < 19.0:
        dx, dy = random.randint(-7, 7), random.randint(-7, 7)
        base = base.transform(base.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)
    # S5 phone: dim + blur background
    if 21.6 <= t < 24.5:
        a = ease((t - 21.6) / 0.35)
        bl = base.filter(ImageFilter.GaussianBlur(10 * a))
        base = Image.blend(base, bl, 1.0)
        dim = Image.new("RGBA", (W, H), (0, 0, 0, int(90 * a))); base.alpha_composite(dim)

    # title
    a = 1 if t < 2.1 else fade(t, 0, 2.5)
    if a > 0:
        l = layer(); f = font(SERIF, 64); y = 250
        A, B = "What if you lost ", "$1"
        dd = ImageDraw.Draw(l); wa = dd.textlength(A, font=f); wb = dd.textlength(B, font=f)
        x0 = (W - wa - wb) / 2
        txt(l, (x0, y), A, f, (255, 255, 255, 255)); txt(l, (x0 + wa, y), B, f, (122, 214, 120, 255))
        txt(l, (W / 2, y + 82), "every time you lied?", f, (255, 255, 255, 255), anchor="ma")
        over.alpha_composite(with_alpha(l, a))

    # HUD
    if t >= 2.6:
        recent = any(0 <= t - L < 0.6 for L in LIES) or (14.4 <= t < 17.9)
        green = 28.7 <= t < 30.2
        col = (255, 105, 95, 255) if recent else ((130, 225, 130, 255) if green else (255, 255, 255, 255))
        txt(over, (46, 118), "YOUR BALANCE", font(SANS, 22), (255, 255, 255, 230), blur=4)
        txt(over, (40, 146), "$%d" % balance(t), font(SERIF, 100), col)
        txt(over, (46, 270), clock(t), font(SANS, 22), (255, 255, 255, 215), blur=4)

    # -$1 above head at each lie
    for L in LIES:
        if 0 <= t - L <= 1.2:
            k = (t - L) / 1.2
            px, py = {3.9: (560, 600), 7.8: (700, 520), 11.6: (900, 600)}[L]
            l = layer()
            txt(l, (px, py - 140 * k), "-$1", font(SERIF, 88), (255, 92, 82, 255), anchor="ms")
            over.alpha_composite(with_alpha(l, 1 - k * k))
    # montage pops
    for (pt, px, py) in POPS:
        if 0 <= t - pt <= 0.9:
            k = (t - pt) / 0.9
            l = layer(); txt(l, (px, py - 90 * k), "-$1", font(SERIF, 70), (255, 92, 82, 255), anchor="ms", blur=4)
            over.alpha_composite(with_alpha(l, 1 - k * k))

    if 21.6 <= t < 24.5:
        over.alpha_composite(phone_ui(t))

    for (a0, a1, s) in CAPS:
        a = fade(t, a0, a1)
        if a > 0:
            cy = 1730 if a0 >= 24.5 else 1500
            l = layer(); txt(l, (W / 2, cy), s, font(SERIF_I, 52), (255, 255, 255, 255), anchor="ma")
            over.alpha_composite(with_alpha(l, a))
    return Image.alpha_composite(base, over).convert("RGB")

files = sorted(glob.glob(os.path.join(SRC, "f_*.png")))
n = 0
for i, fp in enumerate(files):
    t = i / FPS
    base = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    render_frame(base, t, i).save(os.path.join(DST, "o_%04d.png" % (i + 1))); n += 1

# end card (3.5 s)
for j in range(int(3.5 * FPS)):
    t = j / FPS
    img = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    l = layer(); f = font(SERIF, 66)
    txt(l, (W / 2, 760), "What if you lost $1", f, (235, 235, 235, 255), anchor="ma")
    txt(l, (W / 2, 845), "every time you lied?", f, (235, 235, 235, 255), anchor="ma")
    img.alpha_composite(with_alpha(l, ease(t / 0.5)))
    if t > 0.9:
        l2 = layer(); txt(l2, (W / 2, 1180), "How much would you have left?", font(SERIF_I, 52), (232, 196, 90, 255), anchor="ma")
        img.alpha_composite(with_alpha(l2, ease((t - 0.9) / 0.5)))
    n += 1
    img.convert("RGB").save(os.path.join(DST, "o_%04d.png" % n))
print("done", n)
