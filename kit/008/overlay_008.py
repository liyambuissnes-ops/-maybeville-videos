#!/usr/bin/env python3
"""Usage: overlay_008.py START END  -> out/ov/f_NNNN.png (540x960). Frames read from frames/ or out/s1_dec/."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 540, 960, 24
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
AMBER = (255, 176, 46)
WHITE = (255, 255, 255)
F = lambda p, s: ImageFont.truetype(p, s)

# (t0, t1, lines of [(word, accent?)...], font size)   *word* marks accent
CAPS = [
 (0.0, 2.2, ["WHAT IF you saw why he drove the", "*LONG* way?"], 23),
 (2.2, 5, ["You fell *asleep.*"], 32),
 (5, 10, ["He missed the *exit…*"], 32),
 (10, 15, ["ON *PURPOSE.*"], 34),
 (15, 20, ["You were *faking.*"], 32),
 (20, 25, ["He *KNEW.*"], 34),
 (25, 30, ["Now you *know.*"], 32),
]
# (t_start, t_end, age, v0, v1)
TABLE = [(0,1,13,3600,3600),(1,5,3,0,12),(5,10,7,12,1100),(10,15,10,1100,2400),
         (15,20,13,2400,3600),(20,25,13,3600,3600)]

def counter_state(t):
    if t >= 30 or t < 1: return None
    if t >= 25:
        return ("YOU", "1" if t >= 28 else "0", "AGE 35")
    for a,b,age,v0,v1 in TABLE:
        if a <= t < b:
            v = v0 + (v1-v0)*(t-a)/(b-a)
            s = f"{round(v):,}"
            if a == 20: s += "  = 60 HOURS"
            return ("EXTRA MINUTES HE DROVE", s, f"AGE {age}")
    return None

def parse(line):
    out = []
    for tok in line.split(" "):
        acc = tok.startswith("*")
        out.append((tok.strip("*"), acc))
    return out

def line_layer(lines, size, maxw):
    """returns RGBA layer WxH with text drawn at y=0 top, centred by alpha-bbox on W/2."""
    while True:
        font = F(SERIF_I, size)
        d0 = ImageDraw.Draw(Image.new("RGBA", (W, H)))
        sp = d0.textlength(" ", font=font)
        ok = all(sum(d0.textlength(w, font=font) for w, _ in parse(l)) + sp*(len(parse(l))-1) <= maxw for l in lines)
        if ok or size <= 14: break
        size -= 1
    return font, sp

def draw_text_block(lines, size, ytop, alpha):
    maxw = 0.70 * W
    font, sp = line_layer(lines, size, maxw)
    txt = Image.new("RGBA", (W, H), (0,0,0,0)); sh = Image.new("RGBA", (W, H), (0,0,0,0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh)
    lh = int(size*1.32)
    for i, l in enumerate(lines):
        words = parse(l)
        tot = sum(dt.textlength(w, font=font) for w,_ in words) + sp*(len(words)-1)
        x = W/2 - tot/2; y = ytop + i*lh
        for w, acc in words:
            col = AMBER if acc else WHITE
            ds.text((x, y), w, font=font, fill=(0,0,0,235), stroke_width=4)
            dt.text((x, y), w, font=font, fill=col, stroke_width=1, stroke_fill=(20,12,4,255))
            x += dt.textlength(w, font=font) + sp
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    sh.putalpha(sh.getchannel("A").point(lambda v: int(v*0.85)))
    comp = Image.alpha_composite(sh, txt)
    # exact centring by ink bbox of the white/amber text layer
    bb = txt.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    cx = (bb[0] + bb[2]) / 2
    dx = round(W/2 - cx)
    comp = Image.fromarray(__import__("numpy").roll(__import__("numpy").array(comp), dx, axis=1)) if dx else comp
    if alpha < 1:
        comp.putalpha(comp.getchannel("A").point(lambda v: int(v*alpha)))
    return comp

def smooth(x): return x*x*(3-2*x)

def label_tl(img, st, alpha=1.0, pop=1.0):
    import math
    l1, l2, l3 = st
    x, y = 32, 132
    SC = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"
    lay = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(lay)
    d.text((x, y), l1, font=F(SC, 16), fill=(235,235,235,255), stroke_width=2, stroke_fill=(0,0,0,170))
    d.text((x, y+22), l2, font=F(SERIF, 30), fill=AMBER+(255,), stroke_width=2, stroke_fill=(0,0,0,190))
    # age line: amber, soft dark shadow, optional pop about its left-centre
    al = Image.new("RGBA", (W, H), (0,0,0,0))
    sh = Image.new("RGBA", (W, H), (0,0,0,0)); ImageDraw.Draw(sh).text((x+1, y+63), l3, font=F(SERIF, 28), fill=(0,0,0,255), stroke_width=5)
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    ImageDraw.Draw(al).text((x, y+62), l3, font=F(SERIF, 28), fill=AMBER+(255,), stroke_width=2, stroke_fill=(0,0,0,220))
    al = Image.alpha_composite(sh, al)
    if pop != 1.0:
        box = (0, y+40, 260, y+110)
        c = al.crop(box); c2 = c.resize((round(c.width*pop), round(c.height*pop)), Image.LANCZOS)
        al = Image.new("RGBA", (W, H), (0,0,0,0))
        al.paste(c2, (box[0], box[1] + round((c.height - c2.height)/2)))
    lay = Image.alpha_composite(lay, al)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*alpha)))
    return Image.alpha_composite(img, lay)

def maybeville(img, y, alpha=1.0, size=12, right=True, cx=None):
    lay = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(lay)
    f = F(SERIF, size)
    txt = "M A Y B E V I L L E"
    if right: d.text((W-34, y), txt, font=f, fill=(255,255,255,255), anchor="ra", stroke_width=2, stroke_fill=(0,0,0,170))
    else: d.text((W/2, y), txt, font=f, fill=AMBER+(255,), anchor="ma", stroke_width=2, stroke_fill=(0,0,0,170))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*alpha)))
    return Image.alpha_composite(img, lay)

def load(n):
    for p in (f"{BASE}/frames/f_{n:04d}.png", f"{BASE}/out/s1_dec/f_{n:04d}.png"):
        if os.path.exists(p): return Image.open(p).convert("RGBA")
    raise FileNotFoundError(n)

def render(n):
    t = (n-1)/FPS
    img = load(n)
    if t >= 30:
        k = min(1, (n - 721)/12)
        dark = Image.new("RGBA", img.size, (0,0,0,int(255*0.70*smooth(k))))
        img = Image.alpha_composite(img, dark)
        a = smooth(min(1, (n-721)/6))
        img = Image.alpha_composite(img, draw_text_block(["Send this to your *DAD.*"], 34, 430, a))
        img = maybeville(img, 500, a, size=16, right=False)
        return img.convert("RGB")
    st = counter_state(t)
    pop = 1.0
    for T in (5, 10, 15, 25):
        k = (n-1) - T*FPS
        if 0 <= k < 8: pop = 1 + 0.25*__import__("math").sin(__import__("math").pi*k/8)
    if st: img = label_tl(img, st, 1.0, pop)
    if t < 3:
        img = maybeville(img, 124, 1.0 if t < 2.5 else 1 - (t-2.5)/0.5)
    for a, b, lines, sz in CAPS:
        if a <= t < b:
            k = (n-1 - round(a*FPS))/6
            al = smooth(min(1, max(0, k)))
            blk = draw_text_block(lines, sz, 628 + round((1-al)*8), al)
            img = Image.alpha_composite(img, blk)
            break
    return img.convert("RGB")

if __name__ == "__main__":
    s, e = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs(f"{BASE}/out/ov", exist_ok=True)
    for n in range(s, e+1):
        render(n).save(f"{BASE}/out/ov/f_{n:04d}.png")
