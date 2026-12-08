"""Pillow overlays on rendered frames, then ffmpeg encode + contact sheet.
usage: python3 overlay.py [frames_dir] [step]   (step 1 = all frames; test uses frames that exist)"""
import os, sys, glob, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 540, 960
SRC = os.path.join(HERE, 'out', 'frames')
DST = os.path.join(HERE, 'out', 'final')
os.makedirs(DST, exist_ok=True)


def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


SERIF_I = ['/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf',
           '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf']
SANS_B = ['/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',
          '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
f_sub = font(SERIF_I, 24)
f_lab = font(SANS_B, 11)
f_num = font(SANS_B, 22)
f_brand = font(SANS_B, 12)
ACCENT = (255, 196, 92)
WHITE = (250, 244, 236)
LINES = [[("she tucked", WHITE)], [("it in ", WHITE), ("twice.", ACCENT)]]


def fit_font():
    """subtitle width must stay within 38% of the frame"""
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    size = 26
    while size > 12:
        f = ImageFont.truetype(SERIF_I[0], size) if os.path.exists(SERIF_I[0]) else f_sub
        wmax = max(d.textlength(''.join(t for t, _ in ln), font=f) for ln in LINES)
        if wmax <= 0.38 * W:
            return f
        size -= 1
    return f


f_sub = fit_font()


def draw_frame(img, n):
    img = img.convert('RGBA')
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # subtitle: two short lines centred on x = W/2, block centre y ~ 627
    asc = f_sub.size
    lh = int(asc * 1.25)
    y0 = 627 - lh // 2 - (len(LINES) - 1) * lh // 2 + lh // 2
    alpha = min(1.0, max(0.0, (n - 6) / 6.0))  # fade in over frames 6-12
    for i, ln in enumerate(LINES):
        full = ''.join(t for t, _ in ln)
        tw = d.textlength(full, font=f_sub)
        x = W / 2 - tw / 2
        y = y0 + i * lh
        # soft dark shadow
        for dx, dy in ((1, 1), (2, 2), (0, 2), (2, 0)):
            d.text((x + dx, y + dy), full, font=f_sub, fill=(0, 0, 0, int(150 * alpha)))
        for t, col in ln:
            d.text((x, y), t, font=f_sub, fill=(*col, int(255 * alpha)))
            x += d.textlength(t, font=f_sub)
    # top-left label: x=30, y=130
    sh = (0, 0, 0, 140)
    for dx, dy in ((1, 1),):
        d.text((30 + dx, 130 + dy), "NIGHTS SHE CHECKED", font=f_lab, fill=sh)
        d.text((30 + dx, 144 + dy), "3", font=f_num, fill=sh)
        d.text((30 + dx, 172 + dy), "YOU'RE 9", font=f_lab, fill=sh)
    d.text((30, 130), "NIGHTS SHE CHECKED", font=f_lab, fill=(245, 240, 232, 235))
    d.text((30, 144), "3", font=f_num, fill=ACCENT + (255,))
    d.text((30, 172), "YOU'RE 9", font=f_lab, fill=(245, 240, 232, 235))
    # MAYBEVILLE label: top right, below the safe zone (y >= 115), left of the button column (x <= 455)
    tw = d.textlength("MAYBEVILLE", font=f_brand)
    d.text((452 - tw + 1, 121), "MAYBEVILLE", font=f_brand, fill=(0, 0, 0, 120))
    d.text((452 - tw, 120), "MAYBEVILLE", font=f_brand, fill=(245, 240, 232, 220))
    return Image.alpha_composite(img, ov).convert('RGB')


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(SRC, 'f_*.png')))
    for p in files:
        n = int(os.path.basename(p)[2:6])
        draw_frame(Image.open(p), n).save(os.path.join(DST, os.path.basename(p)))
    print('overlaid', len(files))
