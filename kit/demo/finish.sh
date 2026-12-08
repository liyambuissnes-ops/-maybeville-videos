#!/bin/bash
# usage: finish.sh   (expects out/final/f_0001..0072.png)
cd /home/claude/work008/kit/demo
ffmpeg -y -loglevel error -framerate 24 -i out/final/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 out/demo.mp4
python3 - <<'E'
from PIL import Image
fr=[1,10,19,28,37,46,55,70]
ims=[Image.open('out/final/f_%04d.png'%f).resize((270,480)) for f in fr]
s=Image.new('RGB',(270*4,480*2))
for i,im in enumerate(ims): s.paste(im,((i%4)*270,(i//4)*480))
s.save('out/demo_contact.png')
E
ls -la out/demo.mp4 out/demo_contact.png
