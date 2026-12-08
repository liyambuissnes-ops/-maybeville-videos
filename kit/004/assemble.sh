#!/bin/bash
# usage: assemble.sh THUMB  -> /home/claude/work/final_004.mp4 (o1..o7 frames, thumbnail on frames 1-3, final_mix audio)
set -e
W=/home/claude/work; T=${1:-/home/claude/-maybeville-videos/thumbs/004-thumb-C.png}
rm -rf $W/all && mkdir $W/all
for n in 1 2 3 4 5 6 7; do ln -s $W/o$n/o_*.png $W/all/; done
for f in 1 2 3; do rm -f $W/all/o_000$f.png; cp $T $W/all/o_000$f.png; done
echo frames $(ls $W/all | wc -l)
ffmpeg -y -v error -framerate 24 -i $W/all/o_%04d.png -i $W/vo2/final_mix.wav -vf "vignette=PI/5" \
  -c:v libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $W/final_004.mp4
ls -la $W/final_004.mp4
