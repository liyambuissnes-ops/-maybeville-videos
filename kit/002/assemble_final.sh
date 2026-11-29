#!/bin/bash
cd /home/claude/v2
OUT=${1:-final.mp4}
rm -rf frames_all; mkdir frames_all
for f in ohook/h_*.png; do n=$((10#$(basename $f .png | cut -c3-))); ln -sf "$(pwd)/$f" frames_all/f_$(printf %04d $n).png; done
for d in o1 o2 o3 o4 o5 o6 o7 oend; do
  for f in $d/o_*.png; do n=$((10#$(basename $f .png | cut -c3-) + 24)); ln -sf "$(pwd)/$f" frames_all/f_$(printf %04d $n).png; done
done
ffmpeg -y -loglevel error -framerate 24 -start_number 1 -i frames_all/f_%04d.png -i ${AUDIO:-sfx_days.wav} \
  -c:v libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $OUT.tmp.mp4 && mv $OUT.tmp.mp4 $OUT
ls -la $OUT; ls frames_all | wc -l
