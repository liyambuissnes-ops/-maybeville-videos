# Video 006 overlay: grade, gold bloom, title, HUD, captions, +1 pops, flashes, end card.
# Usage: python3 overlay_tap.py RAW_DIR OUT_DIR START END      (global frame numbers, 1-based, 24 fps)
#   RAW_DIR holds scene renders f_%04d.png (any size, 9:16). Hook frames (1..38) are cropped from section-7 frames.
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

RAW, OUT = sys.argv[1], sys.argv[2]
START, END = int(sys.argv[3]), int(sys.argv[4])
W, H, FPS = 1080, 1920, 24
CX, MAXW, CAP_Y = 540, 760, 468
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
WHITE = (255, 255, 255, 255); GOLD = (255, 205, 70, 255); RED = (240, 70, 60, 255)
os.makedirs(OUT, exist_ok=True)
HOOK_END = 1.6
HOOK_SRC = (805, 843)          # section-7 raw frames the hook is cropped from (the final push-in)

CAPS = [(3.0, 4.9, "Everyone feels them."), (5.2, 7.2, "Some feel hundreds…"), (7.4, 9.8, "Walt feels none."),
        (10.3, 12.2, "Every bump…"), (12.4, 14.7, "…he hopes."), (15.4, 17.4, "His son, Sam."),
        (17.6, 19.8, "11 years. No call."), (20.3, 22.4, "7 PM. Like every night."), (22.7, 24.8, "Across town…"),
        (25.3, 27.4, "Sam feels one tap."), (27.6, 29.8, "Every night. From Dad."), (30.3, 32.4, "Then his phone rang."),
        (33.0, 35.0, "His first tap.")]
# '+1' pops over strangers at the bus stop: (time, x, y) in 1080x1920 screen space
# taps.json (from export_taps.py): every frame a gold hand makes contact -> screen point of the hand
import json as _json
_TJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taps.json")
POPS = [((int(fr) - 1) / 24.0, x, y) for fr, pts in (_json.load(open(_TJ)).items() if os.path.exists(_TJ) else []) for x, y in pts]

def font(p, s, bold=False):
    f = ImageFont.truetype(p, s)
    if bold:
        try: f.set_variation_by_name("Bold")
        except Exception: pass
    return f
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def fade(t, a, b, r=0.22): return min(ease((t - a) / r), ease((b - t) / r))

def txt(img, xy, text, f, fill, anchor="la", blur=6, alpha=170, stroke=2):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=f, fill=(0, 0, 0, alpha), anchor=anchor, stroke_width=stroke + 2, stroke_fill=(0, 0, 0, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(35, 22, 12, 255))

def centred(img, y, text, f, fill):
    bb = ImageDraw.Draw(img).textbbox((CX, y), text, font=f, anchor="ma")
    assert abs(bb[0] - (W - bb[2])) <= 4 and bb[2] - bb[0] <= MAXW + 2, (text, bb)
    txt(img, (CX, y), text, f, fill, anchor="ma", blur=8, alpha=210)

def fit(path, text, size):
    while font(path, size, True).getlength(text) > MAXW and size > 30: size -= 2
    return font(path, size, True)

def with_alpha(l, al):
    a = np.asarray(l).copy(); a[..., 3] = (a[..., 3] * al).astype(np.uint8); return Image.fromarray(a)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1))[..., None]

def load(fr, zoom=1.0, cy=0.5):
    im = Image.open(os.path.join(RAW, "f_%04d.png" % fr)).convert("RGB").resize((W, H), Image.LANCZOS)
    if zoom != 1.0:
        w2, h2 = W / zoom, H / zoom; x0 = (W - w2) / 2; y0 = (H - h2) * cy
        im = im.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.BICUBIC)
    return im

def grade(im, t):
    a = np.asarray(im).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((r > 0.6) & (g > r * 0.72) & (b < r * 0.4)).astype(np.float32)        # gold tap hands
    mi = Image.fromarray((m * 255).astype(np.uint8))
    glow = (np.asarray(mi.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255 * 1.6
            + np.asarray(mi.filter(ImageFilter.GaussianBlur(64))).astype(np.float32) / 255 * 1.1)
    pulse = 0.8 + 0.2 * np.sin(t * 5)
    a = np.clip(a + np.clip(glow, 0, 1)[..., None] * np.array([1.0, 0.72, 0.25]) * 0.55 * pulse, 0, 1) * VIG
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def base(f):
    t = (f - 1) / FPS
    if f <= 2:  # frames 1-2: thumbnail design A carries the Shorts default thumbnail
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thumbs", "006-thumb.png")
        if os.path.exists(p): return Image.open(p).convert("RGBA").resize((W, H)), t, True
    if t < HOOK_END:
        k = t / HOOK_END
        src = int(HOOK_SRC[0] + (HOOK_SRC[1] - HOOK_SRC[0]) * k)
        src_path = os.path.join(RAW, "f_%04d.png" % src)
        im = load(src, 1.0 + 0.10 * ease(k), 0.55) if os.path.exists(src_path) else Image.new("RGB", (W, H), (20, 18, 30))
    else:
        im = load(f)
    im = grade(im, t)
    fl = max(0.0, 1 - abs(t - HOOK_END) / 0.12, 1 - t / 0.15, 1 - abs(t - 22.5) / 0.1)
    if fl > 0: im = Image.blend(im, Image.new("RGBA", (W, H), (255, 244, 220, 255)), 0.55 * fl)
    return im, t, False

def title(img, t):
    al = fade(t, -1, 2.9, 0.3)
    if al <= 0: return
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); f = fit(SERIF, "What if you felt a tap", 88); y = 250
    full = "What if you felt a tap"; x0 = CX - f.getlength(full) / 2; pre = "What if you felt "
    txt(l, (x0, y), pre, f, WHITE, blur=8, alpha=210); txt(l, (x0 + f.getlength(pre), y), "a tap", f, GOLD, blur=8, alpha=210)
    for row in ("every time someone", "thought about you?"):
        y += int(f.size * 1.15); centred(l, y, row, f, WHITE)
    img.alpha_composite(with_alpha(l, al))

def hud(img, t):
    if t < 2.9 or t >= 35: return
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt(l, (64, 244), "[MAYBEVILLE]", font(SANS, 26), (255, 205, 70, 245), blur=4)
    if 22.5 <= t < 30:
        v = 1 if t < 25.3 else int(round(1 + 4014 * ease((t - 25.3) / 3.2)))
        txt(l, (64, 280), "SAM · TAPS AT 7 PM", font(SANS, 26), (255, 255, 255, 235), blur=4)
        txt(l, (60, 308), "{:,}".format(v), font(SERIF, 76, True), GOLD, blur=6)
        txt(l, (64, 398), "EVERY NIGHT · SINCE 2015", font(SANS, 30), (255, 230, 170, 235), blur=4)
    else:
        one = t >= 33.25
        sc = 1 + 0.35 * max(0, 1 - abs(t - 33.3) / 0.25)
        txt(l, (64, 280), "WALT · TAPS TODAY", font(SANS, 26), (255, 255, 255, 235), blur=4)
        txt(l, (60, 308), "1" if one else "0", font(SERIF, int(76 * sc), True), GOLD if one else WHITE, blur=6)
        txt(l, (64, 398), "FIRST IN 11 YEARS" if one else "11 YEARS · NOT ONE", font(SANS, 30), (255, 230, 170, 235), blur=4)
    img.alpha_composite(with_alpha(l, ease((t - 2.9) / 0.3)))

def pops(img, t):
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); any_ = False
    for (t0, x, y) in POPS + [(0.25, 790, 1080), (33.25, 760, 1100)]:
        if t0 <= t < t0 + 1.2 and not any(t0 < c <= t for c in (1.6, 5.0, 7.5, 10.0, 15.0, 22.5, 30.0, 35.0)):
            k = (t - t0) / 1.2; any_ = True
            f = font(SANS, int(54 + 20 * (1 - ease(k * 3))))
            txt(l, (x, max(CAP_Y + 140, int(y - 110 - 90 * ease(k)))), "+1", f, GOLD, anchor="mm", blur=8, alpha=200)
            # ripple ring drawn in 2D
            r = int(30 + 110 * ease(k)); ImageDraw.Draw(l).ellipse([x - r, y - r // 3, x + r, y + r // 3], outline=(255, 210, 90, int(200 * (1 - k))), width=5)
    if any_: img.alpha_composite(l)

def captions(img, t):
    for a, b, s in CAPS:
        al = fade(t, a, b)
        if al <= 0: continue
        l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); f = fit(SERIF, s, 84); centred(l, CAP_Y, s, f, WHITE)
        img.alpha_composite(with_alpha(l, al))

def end_card(img, t):
    if t < 35: return img
    k = ease((t - 35) / 0.4)
    bl = img.filter(ImageFilter.GaussianBlur(18 * k)); dark = Image.new("RGBA", (W, H), (10, 8, 14, int(150 * k)))
    bl.alpha_composite(dark)
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = fit(SERIF, "Who tapped you today?", 92); centred(l, 760, "Who tapped you today?", f, WHITE)
    centred(l, 900, "Say their name below.", font(SERIF_I, 52), (255, 230, 170, 255))
    bl.alpha_composite(with_alpha(l, k))
    if t > 36.6:   # crossfade back to the hook frame for the loop
        j = ease((t - 36.6) / 0.4); hook, _, _ = base(3)
        bl = Image.blend(bl, hook, j)
    return bl

for f in range(START, END + 1):
    img, t, is_thumb = base(f)
    if not is_thumb:
        title(img, t); hud(img, t); pops(img, t); captions(img, t); img = end_card(img, t)
    img.convert("RGB").save(os.path.join(OUT, "o_%04d.png" % f))
print("overlay done", START, END)
