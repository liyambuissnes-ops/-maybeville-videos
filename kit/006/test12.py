# Video 006: 12 s voice test vs captions-only test, built from approved test stills.
# Usage: python3 test12.py STILLS_DIR VO_DIR MUSIC_WAV OUT_DIR
#   STILLS_DIR has f_0020.png (hook), f_0409.png (kitchen), f_0649.png (porch)
#   VO_DIR has narr.wav, walt.wav, sam.wav (ElevenLabs takes)
# Writes OUT_DIR/006-test-voice.mp4 and OUT_DIR/006-test-captions.mp4 (+ a safe-zone check sheet)
import sys, os, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

STILLS, VO, MUSIC, OUT = sys.argv[1:5]
W, H, FPS, DUR = 1080, 1920, 24, 12.0
CX = 540; MAXW = 760; CAP_Y = 468
SERIF = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio[wght].ttf"
SERIF_I = "/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
WHITE = (255, 255, 255, 255); GOLD = (255, 205, 70, 255); THOUGHT = (255, 236, 160, 255); SAMC = (255, 196, 120, 255)
os.makedirs(OUT, exist_ok=True)

def font(p, s, bold=False):
    f = ImageFont.truetype(p, s)
    if bold:
        try: f.set_variation_by_name("Bold")
        except Exception: pass
    return f
def ease(k): k = max(0, min(1, k)); return k * k * (3 - 2 * k)
def fade(t, a, b, r=0.22): return min(ease((t - a) / r), ease((b - t) / r))

# ---------------------------------------------------------------- shots
SHOTS = [(0.0, 3.4, "f_0020.png", (1.0, 1.10), 0.55),      # hook: ECU, gold hand on shoulder
         (3.4, 7.6, "f_0409.png", (1.0, 1.08), 0.45),      # Walt alone, evening kitchen
         (7.6, 12.0, "f_0649.png", (1.0, 1.10), 0.40)]     # Sam on the porch feels the tap
IMG = {}
def base(name):
    if name not in IMG:
        im = Image.open(os.path.join(STILLS, name)).convert("RGB").resize((W, H), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m = ((r > 0.6) & (g > r * 0.72) & (b < r * 0.4)).astype(np.float32)   # yellow-gold only (skin/cardigan have more blue); final build uses a Blender object-index mask   # gold-hand pixels
        mi = Image.fromarray((m * 255).astype(np.uint8))
        glow = (np.asarray(mi.filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255 * 1.6
                + np.asarray(mi.filter(ImageFilter.GaussianBlur(70))).astype(np.float32) / 255 * 1.2)
        IMG[name] = (a, np.clip(glow, 0, 1)[..., None])
    return IMG[name]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.32 * np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1)[..., None]
RNG = np.random.default_rng(6)

def frame_base(t):
    for a, b, name, (z0, z1), cy in SHOTS:
        if a <= t < b or (b == DUR and t >= a):
            k = (t - a) / (b - a); z = z0 + (z1 - z0) * ease(k)
            img, glow = base(name)
            pulse = 0.75 + 0.25 * np.sin(t * 5.0)
            col = np.clip(img + glow * np.array([1.0, 0.72, 0.25]) * 0.55 * pulse, 0, 1)
            col = col * VIG
            col = col + RNG.normal(0, 0.012, (1, 1, 1))  # cheap flicker-free grain stand-in
            im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
            w2, h2 = W / z, H / z; x0 = (W - w2) / 2; y0 = (H - h2) * cy
            im = im.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.BILINEAR)
            # white flash on the cuts + warm edge pulse in the hook
            fl = max(0.0, 1 - abs(t - 3.4) / 0.12, 1 - abs(t - 7.6) / 0.12, 1 - t / 0.15)
            if fl > 0: im = Image.blend(im, Image.new("RGB", (W, H), (255, 244, 220)), 0.6 * fl)
            return im.convert("RGBA")

def txt(img, xy, text, f, fill, anchor="la", blur=6, alpha=170, stroke=2):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 4), text, font=f, fill=(0, 0, 0, alpha), anchor=anchor, stroke_width=stroke + 2, stroke_fill=(0, 0, 0, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(35, 22, 12, 255))

MARGINS = []
def centred(img, y, text, f, fill):
    bb = ImageDraw.Draw(img).textbbox((CX, y), text, font=f, anchor="ma")
    MARGINS.append((text, bb[0], W - bb[2]))
    assert abs(bb[0] - (W - bb[2])) <= 4, (text, bb)
    assert bb[2] - bb[0] <= MAXW + 2, (text, bb[2] - bb[0])
    txt(img, (CX, y), text, f, fill, anchor="ma", blur=8, alpha=210)

def fit(path, text, size, bold=True):
    while font(path, size, bold).getlength(text) > MAXW and size > 30: size -= 2
    return font(path, size, bold)

def caption(img, t, a, b, text, fill=WHITE, italic=False):
    al = fade(t, a, b)
    if al <= 0: return
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lines = text.split("|"); path = SERIF_I if italic else SERIF
    f = min((fit(path, ln, 84) for ln in lines), key=lambda f: f.size)
    for i, ln in enumerate(lines): centred(l, CAP_Y + int(i * f.size * 1.12), ln, f, fill)
    a_ = np.asarray(l).copy(); a_[..., 3] = (a_[..., 3] * al).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a_))

def title(img, t):
    al = fade(t, -1, 2.9, 0.3)
    if al <= 0: return
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rows = [("What if you felt a tap", None), ("every time someone", None), ("thought about you?", None)]
    f = fit(SERIF, "What if you felt a tap", 88)
    y = 250
    for i, (row, _) in enumerate(rows):
        if i == 0:   # key phrase "a tap" in gold, the whole line still centred on x = 540
            full = row; wfull = f.getlength(full); x0 = CX - wfull / 2
            pre = "What if you felt "; MARGINS.append((full, x0, W - (x0 + wfull)))
            txt(l, (x0, y), pre, f, WHITE, blur=8, alpha=210)
            txt(l, (x0 + f.getlength(pre), y), "a tap", f, GOLD, blur=8, alpha=210)
        else:
            centred(l, y, row, f, WHITE)
        y += int(f.size * 1.15)
    a_ = np.asarray(l).copy(); a_[..., 3] = (a_[..., 3] * al).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a_))

def hud(img, t):
    if t < 2.9: return
    al = ease((t - 2.9) / 0.3)
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt(l, (64, 244), "[MAYBEVILLE]", font(SANS, 26), (255, 205, 70, 245), blur=4)
    if t < 7.6:
        txt(l, (64, 280), "WALT · TAPS TODAY", font(SANS, 26), (255, 255, 255, 235), blur=4)
        txt(l, (60, 308), "0", font(SERIF, 76, True), (255, 255, 255, 255), blur=6)
        txt(l, (64, 398), "11 YEARS · NOT ONE", font(SANS, 30), (255, 230, 170, 235), blur=4)
    else:
        v = int(round(4015 * ease((t - 8.0) / 2.6)))
        txt(l, (64, 280), "SAM · TAPS AT 7 PM", font(SANS, 26), (255, 255, 255, 235), blur=4)
        txt(l, (60, 308), "{:,}".format(v), font(SERIF, 76, True), GOLD, blur=6)
        txt(l, (64, 398), "EVERY NIGHT · SINCE 2015", font(SANS, 30), (255, 230, 170, 235), blur=4)
    a_ = np.asarray(l).copy(); a_[..., 3] = (a_[..., 3] * al).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a_))

def hook_pop(img, t):
    """'+1' bursting off the gold hand in the hook (inside x 120-880)"""
    if not (0.25 < t < 2.6): return
    k = ease((t - 0.25) / 0.35); al = fade(t, 0.25, 2.6)
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = font(SANS, int(64 + 24 * (1 - k)))
    txt(l, (790, int(1040 - 60 * k)), "+1", f, GOLD, anchor="mm", blur=8, alpha=200)
    a_ = np.asarray(l).copy(); a_[..., 3] = (a_[..., 3] * al).astype(np.uint8)
    img.alpha_composite(Image.fromarray(a_))

CAPS_TEXT = [(3.6, 5.5, "Walt feels none.", WHITE, False), (5.6, 7.45, "Eleven years. Zero.", WHITE, False),
             (7.8, 9.6, "His son feels one…", WHITE, False), (9.7, 11.9, "…every night at 7.", WHITE, False)]
CAPS_VOICE = [(3.6, 6.1, "Walt hasn't felt one|in eleven years.", WHITE, False), (6.2, 7.5, "Not tonight either.", THOUGHT, True),
              (7.8, 9.25, "But every night at seven…", WHITE, False), (9.3, 10.8, "…his son feels one.", WHITE, False),
              (10.9, 11.95, "…Dad?", SAMC, False)]

def render(caps, tag):
    d = os.path.join(OUT, "fr_" + tag); os.makedirs(d, exist_ok=True)
    for i in range(int(DUR * FPS)):
        t = i / FPS
        im = frame_base(t); title(im, t); hud(im, t); hook_pop(im, t)
        for a, b, s, c, it in caps: caption(im, t, a, b, s, c, it)
        im.convert("RGB").save(os.path.join(d, "o_%04d.png" % i))
    return d

# ---------------------------------------------------------------- audio
SR = 44100
def load(p):
    x, sr = sf.read(p)
    if x.ndim > 1: x = x.mean(1)
    assert sr == SR, sr
    return x
music, _ = sf.read(MUSIC); music = music[:int(DUR * SR)]
fxp = MUSIC.replace(".wav", "_fx.wav"); mp = MUSIC.replace(".wav", "_music.wav")
mus, _ = sf.read(mp); fx, _ = sf.read(fxp); mus = mus[:int(DUR * SR)]; fx = fx[:int(DUR * SR)]

def place(track, clip, at, gain_db=0.0, src=(0, None)):
    a = int(src[0] * SR); b = None if src[1] is None else int(src[1] * SR)
    c = clip[a:b] * 10 ** (gain_db / 20); i = int(at * SR)
    c = c[:len(track) - i]; track[i:i + len(c)] += c

vo = np.zeros(int(DUR * SR))
narr = load(os.path.join(VO, "narr.wav")); walt = load(os.path.join(VO, "walt.wav")); sam = load(os.path.join(VO, "sam.wav"))
place(vo, narr, 0.15 - 0.0, 0, (0.0, 3.0))            # "Someone thinks of you... you feel a tap."
place(vo, narr, 3.6, 0, (3.2, 6.1))                    # "Walt hasn't felt one in eleven years."
place(vo, walt, 6.0, -2, (0.0, None))                  # thought: "Not tonight either."  (dry, close)
place(vo, narr, 7.8, 0, (6.35, 9.66))                  # "But every night at seven... his son feels one."
place(vo, sam, 10.5, -1, (0.0, None))                  # "...Dad?"
env = np.convolve(np.abs(vo), np.ones(2205) / 2205, "same") > 0.01
duck = np.convolve(env.astype(float), np.ones(8820) / 8820, "same")
gain = 10 ** (-6 * np.clip(duck * 1.5, 0, 1) / 20)

def mix(with_voice):
    m = mus * 0.7 * (gain[:, None] if with_voice else 1) + fx * 0.35
    if with_voice: m = m + np.stack([vo, vo], 1) * 0.9
    return m

for tag, caps, wv in (("captions", CAPS_TEXT, False), ("voice", CAPS_VOICE, True)):
    raw = os.path.join(OUT, "mix_%s.wav" % tag); sf.write(raw, mix(wv), SR)
    norm = os.path.join(OUT, "mix_%s_n.wav" % tag)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100", norm], check=True)
    d = render(caps, tag)
    out = os.path.join(OUT, "006-test-%s.mp4" % tag)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(d, "o_%04d.png"), "-i", norm,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("wrote", out)
print("centring check (left, right margins):")
for s, l, r in sorted(set((m[0], round(m[1]), round(m[2])) for m in MARGINS)): print("  %-40s %4d %4d" % (s, l, r))
