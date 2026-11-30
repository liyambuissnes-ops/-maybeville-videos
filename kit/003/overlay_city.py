# Overlay + grade for video 003 v2 (city, 50 s). Usage: python3 overlay_city.py SRC DST [f1,f2,...]
# SRC holds f_NNNN.png renders (frames 49..1128). Hook frames 1..48 reuse renders 985..1032 (+100 years),
# end card frames 1129..1200 reuse render 1128.
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
ONLY = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
FPS, W, H = 24, 1080, 1920
TOTAL = 1200
LAST, HOOKN, HOOKSRC = 1128, 48, 985
os.makedirs(DST, exist_ok=True)
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
CX = 540                      # skill rule: every centred text sits exactly on x = 540
MAXW = 680                    # keeps centred text inside x 200-880 (clear of the right-side buttons)
CAP_Y = 468                   # captions: upper third, just under the HUD
T_NOW, T_VANISH = 2.0, 11.0
ERAS = [(14.0, "+1 HOUR"), (20.0, "+1 WEEK"), (26.0, "+1 YEAR"), (32.0, "+10 YEARS"), (40.0, "+100 YEARS")]
CUTS = [14.0, 20.0, 26.0, 32.0, 40.0]
CAPS = [   # 2-4 word beats, each up 2-3 s
    (2.3, 4.9, "Rush hour."),
    (5.1, 7.6, "Taxis honk…"),
    (7.8, 10.6, "Everyone hurries."),
    (11.3, 13.85, "Then… every car vanishes."),
    (14.3, 16.9, "People pour out."),
    (17.1, 19.85, "Some just sit."),
    (20.3, 22.9, "Bikes everywhere."),
    (23.1, 25.85, "Street food stalls."),
    (26.3, 28.9, "Weeds push through."),
    (29.1, 31.85, "Soccer on the avenue."),
    (32.3, 34.9, "Trams return."),
    (35.1, 37.4, "Trees in the lanes."),
    (37.6, 39.85, "Cafés replace traffic."),
    (40.3, 42.9, "The screens go dark."),
    (43.1, 44.9, "Vines climb…"),
    (45.1, 46.85, "Life moves back in."),
]
WHITE = (255, 255, 255, 255); GOLD = (244, 205, 98, 255); RED = (255, 84, 72, 255)
_fc = {}
def font(p, s, bold=False):
    s = max(8, int(s))
    if (p, s, bold) not in _fc:
        f = ImageFont.truetype(p, s)
        if bold:
            try: f.set_variation_by_name("Bold")
            except Exception: pass
        _fc[(p, s, bold)] = f
    return _fc[(p, s, bold)]
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def fade(t, a, b, r=0.22):
    if t < a or t > b: return 0
    return min(1, (t - a) / r, (b - t) / r)
def with_alpha(l, a):
    l.putalpha(l.getchannel("A").point(lambda v: int(v * max(0, min(1, a))))); return l
def txt(img, xy, text, f, fill, anchor="la", blur=6, alpha=170, stroke=0):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=f, fill=(0, 0, 0, alpha), anchor=anchor, stroke_width=stroke)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(30, 20, 10, 255) if stroke else None)
def fit(path, text, size, maxw, bold=False):
    while font(path, size, bold).getlength(text) > maxw and size > 20: size -= 2
    return font(path, size, bold)
def centred(img, y, text, f, fill, anchor="ma", blur=8, alpha=210):
    """draw text centred on x = 540 and verify equal left/right margins (skill rule, 4 px)"""
    bb = ImageDraw.Draw(img).textbbox((CX, y), text, font=f, anchor=anchor)
    if abs(bb[0] - (W - bb[2])) > 4:
        raise SystemExit("caption off-centre: %r margins %d vs %d" % (text, bb[0], W - bb[2]))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((CX, y + 3), text, font=f, fill=(0, 0, 0, 150), anchor=anchor)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    txt(img, (CX, y), text, f, fill, anchor=anchor, blur=blur, alpha=alpha)

# ---------- grade + haze (precomputed masks)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
HAZE = np.clip((0.40 - yy / H) / 0.30, 0, 1) ** 1.3 * 0.30
HAZE = HAZE[..., None]; HAZE_COL = np.array([0.80, 0.52, 0.55], np.float32)
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = np.clip(1 - 0.35 * np.clip(d - 0.6, 0, None) ** 1.5, 0.6, 1)[..., None]
rng = np.random.default_rng(1)
def grade(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32) / 255
    a = np.clip((a - 0.45) * 1.16 + 0.45, 0, 1)                    # contrast
    g = a.mean(axis=2, keepdims=True); a = np.clip(g + (a - g) * 1.15, 0, 1)   # saturation
    a[..., 0] *= 1.02; a[..., 2] *= 0.98                            # dusk
    a = a * (1 - HAZE) + HAZE_COL * HAZE                            # aerial haze for depth
    a *= VIG
    a += rng.normal(0, 0.012, (H, W, 1)).astype(np.float32)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def zoom(img, s, cy=0.45):
    if abs(s - 1) < 1e-4: return img
    w2, h2 = W / s, H / s; x0 = (W - w2) / 2; y0 = (H - h2) * cy
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w2, y0 + h2))

def base_for(f):
    if f <= HOOKN: src = HOOKSRC - 1 + f
    elif f <= LAST: src = f
    else: src = LAST
    return Image.open(os.path.join(SRC, "f_%04d.png" % src)).convert("RGB").resize((W, H), Image.LANCZOS)

def counter_value(t):
    if t < T_VANISH: return 1475000000 + int(round(t * FPS)) * 3      # ticks every frame (new cars rolling out)
    k = ease((t - T_VANISH) / 0.55) ** 0.7
    return int(round(1475000000 * (1 - k) / 1000)) * 1000 if k < 1 else 0

def title(l, a, y0=330):
    lines = [("What if every car", WHITE), ("on Earth", WHITE), ("disappeared?", GOLD)]
    f = fit(SERIF, "What if every car", 112, MAXW, bold=True)
    for i, (s, c) in enumerate(lines):
        centred(l, y0 + i * int(f.size * 1.14), s, f if i < 2 else fit(SERIF, s, int(f.size * 1.08), MAXW, bold=True), c)

def render_frame(f):
    t = (f - 1) / FPS
    if f > LAST: return end_card(f)
    img = base_for(f)
    s = 1.0
    if t < T_NOW: s = 1.08 - 0.06 * ease(t / 2.0)                       # hook: slow push
    for c in CUTS + [T_NOW]:                                           # whoosh punch at time jumps
        k = (t - c) / 0.2
        if 0 <= k <= 1: s = max(s, 1 + 0.04 * (1 - k) ** 2)
    img = grade(zoom(img, s))
    over = layer()
    # flashes: vanish + cuts
    fl = 0
    if 0 <= t - T_VANISH < 0.4: fl = 0.8 * (1 - (t - T_VANISH) / 0.4) ** 1.5
    for c in CUTS + [T_NOW]:
        if 0 <= t - c < 0.18: fl = max(fl, 0.35 * (1 - (t - c) / 0.18))
    if fl > 0: over.alpha_composite(Image.new("RGBA", (W, H), (255, 248, 235, int(255 * fl))))
    # title (huge from frame 1)
    a = ease((t - 0.3) / 0.25) if t < 1.7 else max(0.0, 1 - ease((t - 1.7) / 0.28))
    if a > 0:
        l = layer(); title(l, a); over.alpha_composite(with_alpha(l, a))
    # HUD (top-left, inside the safe zone): bracket tag, small-caps label, ticking counter, stats line
    if t >= T_NOW:
        ka = ease((t - T_NOW) / 0.25)
        l = layer()
        txt(l, (64, 244), "[MAYBEVILLE]", font(SANS, 26), (255, 205, 70, 245), blur=4)
        txt(l, (64, 280), "CARS ON EARTH", font(SANS, 26), (255, 255, 255, 235), blur=4)
        v = counter_value(t)
        col = RED if T_VANISH <= t else WHITE
        sc_ = 1.0 + (0.12 * max(0, 1 - (t - T_VANISH - 0.55) / 0.3) if t >= T_VANISH + 0.55 else 0)
        txt(l, (60, 308), "{:,}".format(v), font(SERIF, 76 * sc_, bold=True), col, blur=6)
        cur = None
        for (te, lab) in ERAS:
            if t >= te: cur = (te, lab)
        tag = cur[1] if cur else ("TODAY \u00b7 5:47 PM" if t < T_VANISH else "TODAY \u00b7 5:56 PM")
        ta = ease((t - cur[0] - 1.1) / 0.3) if cur else 1
        if ta > 0: txt(l, (64, 402), "8.1 BILLION PEOPLE \u00b7 " + tag, font(SANS, 24), (255, 230, 170, int(235 * ta)), blur=4)
        over.alpha_composite(with_alpha(l, ka))
    # big time-jump text (centred on x = 540)
    for (te, lab) in ERAS:
        k = t - te
        if 0 <= k < 1.45:
            a = min(1, k / 0.12) * (1 - ease((k - 1.1) / 0.35))
            pop = 1 + 0.22 * math.sin(min(1, k / 0.25) * math.pi) if k < 0.25 else 1.0
            f_ = fit(SANS, lab, int(150 * pop), MAXW)
            l = layer(); centred(l, 720, lab, f_, WHITE, anchor="mm", blur=12, alpha=210)
            over.alpha_composite(with_alpha(l, a))
    # captions: big bold upright serif, white, soft shadow, no box, upper third, centred on x = 540
    for (a0, a1, s_) in CAPS:
        a = fade(t, a0, a1)
        if a > 0:
            l = layer()
            if font(SERIF, 84, True).getlength(s_) <= MAXW:
                centred(l, CAP_Y, s_, font(SERIF, 84, True), WHITE)
            else:   # break into two centred lines instead of shrinking
                w_ = s_.split(" "); best = min(range(1, len(w_)), key=lambda k: abs(len(" ".join(w_[:k])) - len(" ".join(w_[k:]))))
                l1, l2 = " ".join(w_[:best]), " ".join(w_[best:])
                f_ = fit(SERIF, max(l1, l2, key=len), 84, MAXW, bold=True)
                centred(l, CAP_Y, l1, f_, WHITE); centred(l, CAP_Y + int(f_.size * 1.12), l2, f_, WHITE)
            over.alpha_composite(with_alpha(l, a))
    return Image.alpha_composite(img, over).convert("RGB")

_END = None
def end_card(f):
    global _END
    j = f - LAST - 1; t = j / FPS
    if _END is None:
        _END = grade(base_for(LAST)).convert("RGB")
    s = 1.0 + 0.04 * (t / 3.0)
    img = zoom(_END, s).filter(ImageFilter.GaussianBlur(2 + 10 * ease(t / 0.6))).convert("RGBA")
    dark = Image.new("RGBA", (W, H), (8, 10, 12, int(150 * ease(t / 0.6))))
    img.alpha_composite(dark)
    l = layer(); title(l, 1, y0=520)
    img.alpha_composite(with_alpha(l, ease((t - 0.1) / 0.5)))
    if t > 0.8:
        l2 = layer(); f_ = fit(SERIF, "Would you want this world?", 78, MAXW, bold=True)
        centred(l2, 1020, "Would you want this world?", f_, GOLD, anchor="mm")
        img.alpha_composite(with_alpha(l2, ease((t - 0.8) / 0.5)))
    return img.convert("RGB")

if __name__ == "__main__":
    frames = ONLY or range(1, TOTAL + 1)
    n = 0
    for f in frames:
        out = os.path.join(DST, "o_%04d.png" % f)
        try:
            render_frame(f).save(out); n += 1
        except FileNotFoundError as e:
            print("missing", f, e)
    print("done", n)
