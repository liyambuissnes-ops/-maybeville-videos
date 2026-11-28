import os, sys, math, json
sys.argv = ["x", "x", "x"]
sys.path.insert(0, "/home/claude/v2")
import overlay_days as O
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1920
os.makedirs("ohook", exist_ok=True)
for j in range(24):
    f = 800 + j
    raw = Image.open("s7/f_%04d.png" % f).convert("RGB").resize((W, H), Image.LANCZOS)
    z = 1.6 + 0.25 * (j / 23); cw, ch = W / z, H / z; cx, cy = 540, 860
    x0, y0 = cx - cw / 2, cy - ch / 2
    im = raw.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).rectangle((70, 70, W - 70, H - 70), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(im, Image.blend(im, Image.new("RGB", (W, H), (190, 20, 25)), 0.35 * (0.6 + 0.4 * (j % 6 < 3))), v)
    base = im.convert("RGBA"); over = O.layer()
    # red number above the reflected head, mapped through the crop
    mx, my, mz = O.PROJ[f - 1]["mirror"]
    px = (mx * W - x0) * z; py = (my * H - y0) * z
    px = max(160, min(840, px)); py = max(700, py)
    l = O.layer(); fn = O.font(O.SERIF, 170)
    gl = O.layer(); ImageDraw.Draw(gl).text((px, py), "2", font=fn, fill=(255, 88, 78, 210), anchor="ms")
    l.alpha_composite(gl.filter(ImageFilter.GaussianBlur(22)))
    O.txt(l, (px, py), "2", fn, O.RED, anchor="ms", blur=6)
    O.txt(l, (px, py + 10), "DAYS", O.font(O.SANS, 40), (255, 255, 255, 230), anchor="ma", blur=4)
    over.alpha_composite(l)
    t_ = O.layer(); O.title_block(t_); over.alpha_composite(t_)
    out = Image.alpha_composite(base, over).convert("RGB")
    if j >= 22:
        out = Image.blend(out, Image.new("RGB", (W, H), (255, 255, 255)), 0.45 if j == 22 else 0.8)
    out.save("ohook/h_%04d.png" % (j + 1))
print("hook ok")
