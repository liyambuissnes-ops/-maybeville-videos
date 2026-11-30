# Generates made-up billboard ads (no real brands) into ./ads/*.png
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "ads"); os.makedirs(OUT, exist_ok=True)
G = "/usr/share/fonts/truetype/google-fonts/"
ANTON = G + "ofl/anton/Anton-Regular.ttf"; ARCH = G + "ofl/archivoblack/ArchivoBlack-Regular.ttf"
POP = G + "Poppins-Bold.ttf"; POPI = G + "Poppins-BoldItalic.ttf"; SERIF = G + "ofl/gelasio/Gelasio[wght].ttf"
def F(p, s): return ImageFont.truetype(p, int(s))
def fit(p, text, size, maxw):
    while F(p, size).getlength(text) > maxw and size > 10: size -= 2
    return F(p, size)
def grad(w, h, c1, c2, vertical=True):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    n = h if vertical else w
    for i in range(n):
        k = i / max(1, n - 1); c = tuple(int(a + (b - a) * k) for a, b in zip(c1, c2))
        d.line([(0, i), (w, i)] if vertical else [(i, 0), (i, h)], fill=c)
    return im
def ctext(d, w, y, text, font, fill, stroke=0, sf=(0, 0, 0)):
    d.text((w / 2, y), text, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)
def save(im, name): im.save(os.path.join(OUT, name + ".png"))

WIDE, TALL, SQ = (1024, 512), (512, 1024), (768, 768)

def news(name, headline, sub):
    w, h = WIDE; im = grad(w, h, (12, 22, 60), (20, 40, 110)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 120), fill=(210, 30, 40)); ctext(d, w, 62, "MAYBEVILLE NEWS", F(ARCH, 70), "white")
    lines = headline.split("|")
    for i, ln in enumerate(lines):
        ctext(d, w, 215 + i * 92, ln, fit(ANTON, ln, 96, w - 60), (255, 236, 120))
    d.rectangle((0, h - 70, w, h), fill=(255, 255, 255)); d.text((20, h - 35), "LIVE  •  " + sub, font=F(POP, 34), fill=(20, 20, 30), anchor="lm")
    save(im, name)
news("news_now", "RUSH HOUR:|1.4 BILLION CARS ON THE ROAD", "TRAFFIC JAMS IN EVERY CITY ON EARTH")
news("news_hour", "BREAKING:|EVERY CAR HAS VANISHED", "NO INJURIES REPORTED  •  STAY CALM")
news("news_week", "DAY 7:|BIKE SHOPS SOLD OUT", "CITY CLOSES STREETS FOR PEOPLE")
news("news_year", "ONE YEAR CAR-FREE", "CLEANEST AIR IN 100 YEARS")
news("news_ten", "TRAM LINE 9|OPENS TODAY", "10 YEARS WITHOUT A SINGLE CAR")

def counter(name, value, red=False):
    w, h = WIDE; im = Image.new("RGB", (w, h), (5, 5, 8)); d = ImageDraw.Draw(im)
    for x in range(0, w, 8):
        for y in range(0, h, 8): d.point((x, y), fill=(22, 22, 26))
    ctext(d, w, 95, "CARS ON EARTH", F(ARCH, 70), (255, 255, 255))
    col = (255, 70, 60) if red else (255, 196, 40)
    big = fit(ANTON, value, 260, w - 60)
    glow = Image.new("RGB", (w, h)); ImageDraw.Draw(glow).text((w / 2, 300), value, font=big, fill=col, anchor="mm")
    im = Image.composite(glow.filter(ImageFilter.GaussianBlur(18)), im, glow.convert("L").filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im); ctext(d, w, 300, value, big, col)
    ctext(d, w, 465, "LIVE GLOBAL COUNT", F(POP, 34), (160, 160, 170))
    save(im, name)
counter("count_now", "1,475,000,000"); counter("count_zero", "0", red=True)

def brand(name, size, bg1, bg2, title, tag, tcol="white", font=ANTON, deco=None):
    w, h = size; im = grad(w, h, bg1, bg2); d = ImageDraw.Draw(im)
    if deco: deco(d, w, h)
    tall = h > w
    if tall:
        words = title.split(" ")
        fs = fit(font, max(words, key=len), 230, w - 50)
        for i, wd in enumerate(words): ctext(d, w, h * 0.32 + i * fs.size * 1.05, wd, fs, tcol, 4, (0, 0, 0))
        ctext(d, w, h * 0.86, tag, fit(POPI, tag, 54, w - 40), tcol)
    else:
        ctext(d, w, h * 0.42, title, fit(font, title, 250, w - 80), tcol, 5, (0, 0, 0))
        ctext(d, w, h * 0.8, tag, fit(POPI, tag, 60, w - 80), tcol)
    save(im, name)
def bubbles(d, w, h):
    r = random.Random(2)
    for _ in range(40):
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(8, 40); d.ellipse((x - s, y - s, x + s, y + s), outline=(255, 210, 210), width=4)
def phone(d, w, h):
    d.rounded_rectangle((w * 0.62, h * 0.12, w * 0.9, h * 0.92), 30, fill=(20, 20, 30), outline=(220, 220, 255), width=6)
    d.rounded_rectangle((w * 0.64, h * 0.16, w * 0.88, h * 0.88), 20, fill=(120, 90, 255))
def bowl(d, w, h):
    d.pieslice((w * 0.25, h * 0.45, w * 0.75, h * 0.95), 0, 180, fill=(200, 40, 30))
    for k in range(5): d.arc((w * 0.3 + k * 20, h * 0.35, w * 0.6 + k * 20, h * 0.75), 200, 340, fill=(255, 240, 200), width=6)
def plane(d, w, h):
    d.polygon([(w * 0.1, h * 0.2), (w * 0.35, h * 0.12), (w * 0.3, h * 0.2)], fill="white")
    d.ellipse((w * 0.7, h * 0.05, w * 0.95, h * 0.3), fill=(255, 220, 120))
def burger(d, w, h):
    d.ellipse((w * 0.15, h * 0.62, w * 0.85, h * 0.95), fill=(170, 90, 30))
def car(d, w, h):
    d.rounded_rectangle((w * 0.2, h * 0.55, w * 0.8, h * 0.75), 30, fill=(230, 40, 40))
    d.polygon([(w * 0.33, h * 0.55), (w * 0.42, h * 0.43), (w * 0.62, h * 0.43), (w * 0.7, h * 0.55)], fill=(200, 30, 30))
    for x in (0.32, 0.68): d.ellipse((w * x - 40, h * 0.7, w * x + 40, h * 0.86), fill=(20, 20, 20))
def bike(d, w, h):
    for x in (0.33, 0.67): d.ellipse((w * x - 70, h * 0.55, w * x + 70, h * 0.83), outline="white", width=10)
    d.line([(w * 0.33, h * 0.69), (w * 0.5, h * 0.58), (w * 0.67, h * 0.69)], fill="white", width=10)
def leafy(d, w, h):
    r = random.Random(5)
    for _ in range(30):
        x, y, s = r.uniform(0, w), r.uniform(0, h), r.uniform(20, 60); d.ellipse((x - s, y - s / 2, x + s, y + s / 2), fill=(90, 170, 80))

random.seed(1)
brand("zappo", WIDE, (220, 30, 40), (150, 10, 20), "ZAPPO", "fizz louder", deco=bubbles)
brand("zappo_t", TALL, (220, 30, 40), (150, 10, 20), "ZAPPO SODA", "fizz louder", deco=bubbles)
brand("luma", WIDE, (60, 20, 140), (20, 120, 220), "LUMA X", "the phone that thinks", deco=phone)
brand("luma_t", TALL, (60, 20, 140), (20, 120, 220), "LUMA X", "think brighter", deco=None)
brand("noodle", WIDE, (255, 205, 40), (240, 150, 20), "NOODLE KING", "slurp responsibly", tcol=(40, 20, 10), deco=bowl)
brand("skyline", WIDE, (60, 160, 240), (180, 220, 255), "SKYLINE AIR", "fly anywhere", deco=plane)
brand("glow_t", TALL, (255, 90, 170), (140, 30, 120), "GLOW UP", "be luminous", font=ARCH)
brand("byte", WIDE, (255, 120, 30), (200, 60, 20), "BYTE BURGER", "byte me", deco=burger)
brand("speedster", WIDE, (20, 20, 30), (60, 60, 80), "SPEEDSTER 9", "the new car is here", deco=car)
brand("musical_t", TALL, (15, 10, 10), (60, 40, 10), "THE MAYBE MUSICAL", "now playing", tcol=(250, 210, 110), font=SERIF)
brand("pedal", WIDE, (20, 120, 90), (10, 70, 60), "PEDAL PALACE", "sold out. again.", deco=bike)
brand("citybike", WIDE, (40, 170, 90), (20, 110, 60), "CITY BIKES", "ride free, forever", deco=bike)
brand("tram_t", TALL, (40, 150, 200), (20, 70, 130), "TRAM LINE 9", "free rides", font=ARCH)
brand("garden", WIDE, (120, 190, 90), (60, 130, 60), "GREEN ROOF FEST", "this weekend", deco=leafy)
brand("byte_t", TALL, (255, 120, 30), (200, 60, 20), "BYTE BURGER", "byte me", font=ARCH)
brand("skyline_t", TALL, (60, 160, 240), (30, 90, 200), "SKYLINE AIR", "fly anywhere", font=ARCH)
brand("noodle_sq", SQ, (255, 205, 40), (240, 150, 20), "NOODLE KING", "slurp", tcol=(40, 20, 10), deco=bowl)
brand("zappo_sq", SQ, (220, 30, 40), (150, 10, 20), "ZAPPO", "fizz louder", deco=bubbles)
brand("glow_sq", SQ, (255, 90, 170), (140, 30, 120), "GLOW UP", "be luminous", font=ARCH)
# dead screen
im = Image.new("RGB", (64, 64), (14, 15, 16)); save(im, "dead")
print("ads:", len(os.listdir(OUT)))
