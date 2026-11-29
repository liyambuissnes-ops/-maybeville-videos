import sys, glob
from PIL import Image
d, out = sys.argv[1], sys.argv[2]; h = int(sys.argv[3]) if len(sys.argv) > 3 else 480
fs = sorted(glob.glob(d + '/*.png'))
ims = [Image.open(f).convert('RGB') for f in fs]
ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
s = Image.new('RGB', (sum(i.width for i in ims) + 6 * (len(ims) - 1), h), 'white'); x = 0
for i in ims: s.paste(i, (x, 0)); x += i.width + 6
s.save(out); print(len(fs))
