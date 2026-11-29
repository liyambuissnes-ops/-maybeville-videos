import sys, os, glob, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
os.makedirs(DST, exist_ok=True)
W, H = 1080, 1920
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
PROJ = json.load(open(os.path.join(HERE, "headproj.json")))

_fc = {}
def font(p, s):
    s = max(8, int(s))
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
def pop(k):  # overshoot scale-in
    k = max(0, min(1, k)); return 1 + 0.25 * math.sin(k * math.pi) if k < 1 else 1.0

SAFE_CX = 540
CAP_W = 820
def wrap(text, f, maxw):
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8))); words = text.split(); lines = [""]
    for w_ in words:
        tryl = (lines[-1] + " " + w_).strip()
        if d.textlength(tryl, font=f) <= maxw or not lines[-1]: lines[-1] = tryl
        else: lines.append(w_)
    return lines
def caption(l, text, size, cy=1255):
    f = font(SERIF_I, size); lines = [ln for part in text.split('|') for ln in wrap(part.strip(), f, 740)]; lh = size * 1.22
    d = ImageDraw.Draw(l); wmax = max(d.textlength(x_, font=f) for x_ in lines)
    h = lh * len(lines); top = cy - h / 2
    bk = layer(); ImageDraw.Draw(bk).rounded_rectangle((SAFE_CX - wmax / 2 - 24, top - 20, SAFE_CX + wmax / 2 + 24, top + h + 16), 34, fill=(0, 0, 0, 120))
    l.alpha_composite(bk.filter(ImageFilter.GaussianBlur(14)))
    for i, x_ in enumerate(lines):
        txt(l, (SAFE_CX, top + i * lh), x_, f, WHITE, anchor="ma", blur=5)
def title_block(l, a_size=92, top=262):
    f = font(SERIF, a_size); fi = font(SERIF_I, a_size)
    rows = [[("What if you could see", WHITE, f)], [("how many ", WHITE, f), ("days", GOLD, fi)], [("everyone had left?", WHITE, f)]]
    d = ImageDraw.Draw(l); y = top
    for row in rows:
        wtot = sum(d.textlength(s_, font=ff) for s_, c_, ff in row); x = SAFE_CX - wtot / 2
        for s_, c_, ff in row:
            txt(l, (x, y), s_, ff, c_, blur=7, alpha=190); x += d.textlength(s_, font=ff)
        y += a_size * 1.12
WHITE = (255, 255, 255, 255); RED = (255, 88, 78, 255); GOLD = (240, 200, 95, 255)

# (key, label, colour, t_in, t_out)
TAGS = [
    ("pa", "27,413", WHITE, 0.4, 5.0), ("pc", "31,207", WHITE, 0.8, 5.0), ("pd", "9,860", WHITE, 1.2, 5.0),
    ("pb", "22,605", WHITE, 1.6, 5.0),
    ("bar", "18,000", WHITE, 5.25, 10.0),
    ("fr", "2", RED, 11.55, 20.0), ("fr", "1", RED, 20.0, 25.0), ("fr", "1", RED, 25.0, 29.8),
    ("mirror", "2", RED, 32.85, 35.0),
]
SECTION_STARTS = [0, 5, 10, 15, 20, 25, 30]

def tag(over, t, f, key, label, col, t0, t1):
    if not (t0 <= t < t1): return
    x, y, z = PROJ[f - 1][key]
    if z < 0.4 or not (-0.05 < x < 1.05 and 0.02 < y < 1.0): return
    first = t0 not in SECTION_STARTS or t0 == 0.4 or key == "bar"
    k = (t - t0) / 0.35 if first else 1.0
    a = ease(k) * min(1, (880 - x * W) / 60, (x * W - 120) / 60, (y * H - 300) / 60, (1360 - y * H) / 60)
    if a <= 0: return
    if key == "fr" and t0 == 25.0: a *= 1 - ease((t - 28.6) / 1.2)
    s = pop(k) * max(0.6, min(1.5, 12.0 / z))
    px = x * W; py = y * H - 14 * s + 5 * math.sin(t * 2.4 + x * 9)
    if t >= 12.1 and py < 560: px = max(px, 290)   # keep clear of the HUD counter
    l = layer(); d = ImageDraw.Draw(l)
    fnum = font(SERIF, 66 * s); fsm = font(SANS, 17 * s)
    gl = layer(); ImageDraw.Draw(gl).text((px, py), label, font=fnum, fill=col[:3] + (200,), anchor="ms")
    l.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10 * s)))
    txt(l, (px, py), label, fnum, col, anchor="ms", blur=4)
    txt(l, (px, py + 4 * s), "DAYS", fsm, (255, 255, 255, 220), anchor="ma", blur=3)
    over.alpha_composite(with_alpha(l, a))

CAPS = [
    (0.15, 2.55, "One morning, everyone | wakes up with a number | above their head."),
    (2.7, 4.9, "It's how many days | they have left."),
    (5.2, 7.35, "The barista has 18,000."),
    (7.5, 9.85, "The man walking past | has 27,000."),
    (10.3, 11.95, "Then you see | your best friend."),
    (12.1, 14.85, "Two."),
    (15.2, 18.9, "So you skip work. | You skip everything."),
    (20.2, 22.4, "You spend his last | two days together."),
    (22.5, 24.85, "\u201cSame time tomorrow?\u201d | he asks."),
    (25.2, 27.3, "You don\u2019t tell him."),
    (27.4, 29.85, "You just hug him | a little longer."),
    (30.25, 32.8, "And on the last night\u2026 | you finally look | in the mirror."),
    (32.9, 35.0, "Your number: 2."),
]

def clock(t):
    def run(day, h0, m0, h1, m1, a, b):
        k = ease((t - a) / (b - a)); m = int(lerp_(h0 * 60 + m0, h1 * 60 + m1, k)); h, mm = divmod(m, 60)
        ap = "AM" if h < 12 else "PM"; hh = h % 12 or 12
        return "%s  ·  %d:%02d %s" % (day, hh, mm, ap)
    if t < 5: return run("MONDAY", 7, 40, 7, 40, 0, 1)
    if t < 10: return run("MONDAY", 8, 15, 8, 15, 0, 1)
    if t < 15: return run("MONDAY", 12, 30, 12, 30, 0, 1)
    if t < 20: return run("MONDAY", 19, 10, 22, 55, 15.2, 19.6)
    if t < 25: return run("TUESDAY", 18, 45, 18, 52, 20, 25)
    if t < 30: return run("TUESDAY", 23, 40, 23, 47, 25, 30)
    return run("WEDNESDAY", 0, 20, 0, 22, 30, 35)
def lerp_(a, b, k): return a + (b - a) * k

def render_frame(base, t, f):
    over = layer()
    # S3 reveal: slow push handled in 3D; S7 twist: slight vignette darken
    if t >= 32.85:
        a = ease((t - 32.85) / 0.6)
        v = layer(); d = ImageDraw.Draw(v)
        for i in range(12):
            d.rectangle((0, 0, W, H), outline=(0, 0, 0, int(22 * a)), width=40 + i * 30)
        base.alpha_composite(v.filter(ImageFilter.GaussianBlur(40)))

    # title (huge, continues from the hook)
    a = 1 if t < 2.2 else fade(t, -1, 2.6)
    if a > 0:
        l = layer(); title_block(l); over.alpha_composite(with_alpha(l, a))

    # floating numbers
    for (key, label, col, t0, t1) in TAGS:
        tag(over, t, f, key, label, col, t0, t1)

    # HUD
    if t >= 2.6:
        txt(over, (60, 268), clock(t), font(SANS, 26), (255, 255, 255, 220), blur=4)
        if t >= 12.1:
            mine = t >= 32.85
            if mine or t < 30:
                lab = "YOUR DAYS LEFT" if mine else "HIS DAYS LEFT"
                val = "2" if (mine or t < 20) else "1"
                ka = ease((t - (32.85 if mine else 12.1)) / 0.3)
                dim = 1 - 0.6 * ease((t - 28.6) / 1.2) if (not mine and t >= 25) else 1.0
                l = layer()
                txt(l, (60, 308), lab, font(SANS, 26), (255, 255, 255, 230), blur=4)
                pulse = 1 + (0.06 * max(0, math.sin((t - 32.85) * 6)) if mine else 0)
                txt(l, (54, 334), val, font(SERIF, 112 * pulse), RED)
                over.alpha_composite(with_alpha(l, ka * dim))

    for (a0, a1, s) in CAPS:
        a = fade(t, a0, a1)
        if a > 0:
            big = s in ("Two.", "Your number: 2.")
            l = layer(); caption(l, s, 74 if big else 64)
            over.alpha_composite(with_alpha(l, a))
    return Image.alpha_composite(base, over).convert("RGB")

def end_card_frame(j):
    t = j / FPS
    img = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    l = layer(); title_block(l, 80, 560)
    img.alpha_composite(with_alpha(l, ease(t / 0.5)))
    if t > 0.9:
        l2 = layer()
        for i_, ln_ in enumerate(("Would you want to know", "your number?")):
            txt(l2, (SAFE_CX, 1150 + i_ * 80), ln_, font(SERIF_I, 66), (232, 196, 90, 255), anchor="ma")
        img.alpha_composite(with_alpha(l2, ease((t - 0.9) / 0.6)))
    return img.convert("RGB")

if __name__ == "__main__" and len(sys.argv) > 3 and sys.argv[3] == "endcard":
    for j in range(int(3.5 * FPS)):
        end_card_frame(j).save(os.path.join(DST, "o_%04d.png" % (841 + j)))
    print("endcard done")
    sys.exit(0)

if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(SRC, "f_*.png")))
    for fp in files:
        f = int(os.path.basename(fp)[2:6]); t = (f - 1) / FPS
        base = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
        render_frame(base, t, f).save(os.path.join(DST, "o_%04d.png" % f))
    print("done", len(files))
