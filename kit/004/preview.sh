#!/bin/bash
# usage: preview.sh N   -> overlays /home/claude/work/sN, encodes previewN.mp4 (+music slice) and a contact sheet
set -e
N=$1; K=/home/claude/-maybeville-videos/kit/004; W=/home/claude/work
rm -rf $W/o$N; python3 $K/overlay_thoughts.py $W/s$N $W/o$N $( [ "$N" = 7 ] && echo endcard )
FIRST=$(ls $W/o$N | head -1 | sed 's/o_0*//; s/.png//')
SS=$(python3 -c "print(($FIRST-1)/24)")
ffmpeg -y -v error -framerate 24 -start_number $FIRST -i $W/o$N/o_%04d.png -ss $SS -i $K/music_thoughts.wav \
  -vf "vignette=PI/5" -c:v libx264 -preset medium -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $W/preview$N.mp4
python3 - <<E
from PIL import Image; import glob
fs = sorted(glob.glob('$W/o$N/o_*.png')); pick = [fs[int(i * (len(fs) - 1) / 7)] for i in range(8)]
ims = [Image.open(f).resize((270, 480)) for f in pick]
S = Image.new('RGB', (270 * 4, 480 * 2))
for i, im in enumerate(ims): S.paste(im, ((i % 4) * 270, (i // 4) * 480))
S.save('$W/sheet$N.png')
E
ls -la $W/preview$N.mp4
