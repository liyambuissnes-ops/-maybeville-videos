# Overlay for video 004: title, HUD (people listening + clock), centred upper-third captions,
# thought bubbles over the lead's head, end card. usage: overlay_thoughts.py SRC DST [endcard]
import sys, os, glob, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, DST = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24; W, H = 1080, 1920; CX = W // 2
os.makedirs(DST, exist_ok=True)
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
WHITE = (255, 255, 255, 255); GOLD = (255, 205, 70, 255); RED = (255, 80, 70, 255); INK = (30, 30, 36, 255)
PROJ = json.load(open(os.path.join(HERE, "headproj.json"))) if os.path.exists(os.path.join(HERE, "headproj.json")) else []

_fc = {}
def font(p, s, bold=True):
    s = max(8, int(s)); k = (p, s, bold)
    if k not in _fc:
        f = ImageFont.truetype(p, s)
        if p == SERIF and bold:
            try: f.set_variation_by_axes([700])
            except Exception: pass
        _fc[k] = f
    return _fc[k]
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def with_alpha(l, a):
    l.putalpha(l.getchannel("A").point(lambda v: int(v * max(0, min(1, a))))); return l
def fade(t, a, b, r=0.2):
    if t < a or t > b: return 0
    return min(1, (t - a) / r, (b - t) / r)
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def txt(img, xy, text, f, fill, anchor="la", blur=7, alpha=170):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=f, fill=(0, 0, 0, alpha), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor)

# ---------------- timeline ----------------
TITLE = (0.0, 2.0)
CAPS = [(2.1, 3.6, "One morning…"), (3.65, 5.0, "everyone could hear you."),
        (5.2, 7.3, "On the bus…"), (7.4, 9.9, "he heard that."),
        (10.2, 12.2, "In class…"), (12.3, 14.9, "so did everyone."),
        (15.2, 17.5, "Think of nothing…"), (17.6, 19.9, "Nothing at all."),
        (20.2, 21.6, "So you hide."), (21.6, 22.9, "No more thoughts."),
        (23.0, 25.1, "Mom: \"Hey… can I come in?\"", (120, 225, 215, 255)),
        (25.2, 27.3, "Then mom walks in…"), (27.4, 29.9, "and hears the truth."),
        (30.2, 32.4, "She doesn't say a word."), (32.5, 34.7, "She just stays.")]
BUBBLES = [(0.15, 1.6, "I didn't do it.", 1.0), (2.6, 4.9, "five more minutes…", 1.0),
           (5.9, 8.4, "ugh. those shoes.", 1.0), (10.6, 13.2, "I never did the homework.", 1.0),
           (15.6, 17.5, "think of nothing…", 1.0), (17.6, 19.9, "PIZZA", 2.3),
           (20.8, 24.7, "don't think. don't think.", 1.0), (26.6, 29.9, "I'm scared.", 1.15)]
LISTEN = [(0.0, 1.6, 28), (1.6, 5.0, 0), (5.0, 10.0, 14), (10.0, 15.0, 28), (15.0, 20.0, 9),
          (20.0, 25.0, 0), (25.0, 37.0, 1)]
CLOCK = [(1.6, 5.0, 7 * 60 + 2), (5.0, 10.0, 7 * 60 + 41), (10.0, 15.0, 9 * 60 + 14), (15.0, 20.0, 16 * 60 + 32),
         (20.0, 25.0, 22 * 60 + 47), (25.0, 30.0, 23 * 60 + 3), (30.0, 37.0, 23 * 60 + 9)]

def thoughts_heard(t):
    return sum(1 for b in BUBBLES if t >= b[0])
def listening(t):
    for a, b, n in LISTEN:
        if a <= t < b: return n
    return 1
def clock_str(t):
    for a, b, m0 in CLOCK:
        if a <= t < b:
            m = m0 + int((t - a) * 0.6); s = int(((t - a) * 37) % 60)
            h = (m // 60) % 24; ap = "AM" if h < 12 else "PM"; h12 = h % 12 or 12
            return "%d:%02d:%02d %s" % (h12, m % 60, s, ap)
    return ""

def title_block(l, top=300, size=104):
    rows = [[("What if", WHITE)], [("everyone could ", WHITE), ("hear", GOLD)], [("your thoughts?", GOLD)]]
    d = ImageDraw.Draw(l)
    while max(sum(d.textlength(s_, font=font(SERIF, size)) for s_, c_ in row) for row in rows) > 800: size -= 2
    f = font(SERIF, size); y = top
    for row in rows:
        wtot = sum(d.textlength(s, font=f) for s, c in row); x = CX - wtot / 2
        for s, c in row:
            txt(l, (x, y), s, f, c, blur=8, alpha=200); x += d.textlength(s, font=f)
        y += size * 1.18

def caption(l, text, top=455, col=WHITE):
    size = 76; f = font(SERIF, size)
    d = ImageDraw.Draw(l)
    while d.textlength(text, font=f) > 760: size -= 2; f = font(SERIF, size)
    txt(l, (CX, top), text, f, col, anchor="ma", blur=8, alpha=190)
    bb = d.textbbox((CX, top), text, font=f, anchor="ma")
    assert abs(bb[0] - (W - bb[2])) <= 4, (text, bb)

def hud(l, t):
    n = listening(t)
    txt(l, (70, 250), "[MAYBEVILLE]", font(SANS, 30), GOLD, blur=4, alpha=150)
    txt(l, (70, 292), "PEOPLE LISTENING", font(SANS, 26), (235, 235, 240, 255), blur=4, alpha=150)
    col = RED if n >= 20 else WHITE
    txt(l, (68, 318), "%d" % n, font(SANS, 74), col, blur=6, alpha=190)
    txt(l, (72, 418), "%s  ·  THOUGHTS HEARD: %d" % (clock_str(t), thoughts_heard(t)), font(SANS, 22), (230, 230, 235, 255), blur=4, alpha=150)

def bubble(over, t, f):
    for a, b, text, scale in BUBBLES:
        al = fade(t, a, b, 0.15)
        if al <= 0: continue
        k = min(1, (t - a) / 0.22); pop = 1 + 0.18 * math.sin(k * math.pi) if k < 1 else 1.0
        if PROJ and f - 1 < len(PROJ) and PROJ[f - 1]:
            x, y, z = PROJ[f - 1]["lead"]
            if z < 0.3 or not (-0.1 < x < 1.1 and -0.2 < y < 1.1): x, y = 0.5, 0.42
        else:
            x, y = 0.5, 0.42
        hx, hy = x * W, y * H
        size = int(54 * scale * pop)
        fnt = font(SERIF, size); d = ImageDraw.Draw(over)
        tw = d.textlength(text, font=fnt); th = size * 1.1
        bw, bh = tw + 70, th + 46
        bx = max(150 + bw / 2, min(880 - bw / 2, hx + 40))
        if 10.0 <= t < 15.0:   # over-the-shoulder: keep the bubble off the teacher's face
            by = 1215; bx = max(150 + bw / 2, min(880 - bw / 2, 400)); hy = 980
        elif hy < 700:   # close-up: head fills the top, put the bubble low over the chest
            by = 1230; bx = max(150 + bw / 2, min(880 - bw / 2, hx + 60)); hy = 1100
        else:
            by = max(600 + bh / 2, min(1300, hy - 60 - bh / 2))
        l = layer(); dl = ImageDraw.Draw(l)
        sh = layer(); ImageDraw.Draw(sh).rounded_rectangle((bx - bw / 2 + 6, by - bh / 2 + 10, bx + bw / 2 + 6, by + bh / 2 + 10), int(bh / 2), fill=(0, 0, 0, 90))
        l.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        dl.rounded_rectangle((bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), int(bh / 2), fill=(255, 255, 255, 240))
        # trailing thought dots toward the head
        for i, r in enumerate((16, 11, 7)):
            kx = (i + 1) / 4.0
            px = bx + (hx - bx) * kx * 0.9; py = by + bh / 2 + (hy - 40 - (by + bh / 2)) * kx * 0.9
            dl.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255, 235))
        dl.text((bx, by + 2), text, font=fnt, fill=INK if text != "PIZZA" else (215, 52, 44, 255), anchor="mm")
        over.alpha_composite(with_alpha(l, al))

def render_frame(base, t, f):
    over = layer()
    # vignette + slight cool/warm handled in grade; here only text
    bubble(over, t, f)
    if t < TITLE[1]:
        l = layer(); title_block(l); over.alpha_composite(with_alpha(l, 1.0 if t < 1.7 else (2.0 - t) / 0.3))
        if t < 1.6:
            l = layer(); hud(l, t); over.alpha_composite(with_alpha(l, 0.0))
    else:
        l = layer(); hud(l, t); over.alpha_composite(with_alpha(l, ease((t - 2.0) / 0.3)))
    for cap in CAPS:
        a, b, s = cap[:3]; al = fade(t, a, b)
        if al > 0:
            l = layer(); caption(l, s, col=cap[3] if len(cap) > 3 else WHITE); over.alpha_composite(with_alpha(l, al))
    return Image.alpha_composite(base, over).convert("RGB")

def end_card(j, base):
    t = 34.7 + j / FPS
    img = base.filter(ImageFilter.GaussianBlur(14)).convert("RGBA")
    dark = Image.new("RGBA", (W, H), (8, 8, 14, int(170 * ease((t - 34.7) / 0.5)))); img.alpha_composite(dark)
    l = layer(); title_block(l, 470, 92); img.alpha_composite(with_alpha(l, ease((t - 34.8) / 0.5)))
    if t > 35.3:
        l2 = layer()
        for i, ln in enumerate(("What would you", "hide first?")):
            txt(l2, (CX, 900 + i * 92), ln, font(SERIF, 80), GOLD, anchor="ma")
        txt(l2, (CX, 1110), "tell me in the comments", font(SANS, 34), (230, 230, 235, 255), anchor="ma", blur=4)
        img.alpha_composite(with_alpha(l2, ease((t - 35.3) / 0.5)))
    return img.convert("RGB")

if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(SRC, "f_*.png")))
    for fp in files:
        f = int(os.path.basename(fp)[2:6]); t = (f - 1) / FPS
        base = Image.open(fp).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
        if len(sys.argv) > 3 and sys.argv[3] == "endcard" and t >= 34.7:
            end_card(f - 1 - int(34.7 * FPS), base).save(os.path.join(DST, "o_%04d.png" % f))
        else:
            render_frame(base, t, f).save(os.path.join(DST, "o_%04d.png" % f))
    print("done", len(files))
