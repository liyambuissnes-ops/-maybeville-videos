#!/bin/sh
# small-moves close-up review: follow camera pulled in on each gesture -> out/motions_close.mp4 + sheet
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
CLIPS="wave:60:sister point:60:sister clap:60:sister shrug:100:dad highfive:60:- peek:60:sister cry:60:sister laugh:60:sister talk:60:mom"
rm -rf out/motions; OFF=0; SHEET=""
for c in $CLIPS; do
  n=$(echo $c | cut -d: -f1); nf=$(echo $c | cut -d: -f2); who=$(echo $c | cut -d: -f3)
  if [ "$who" = "-" ]; then CAMFOLLOW= CAMDIST= "$B" -b --factory-startup -P checks/motion_clip.py -- $n $OFF > out/clip_$n.log 2>&1
  else CAMFOLLOW=$who CAMDIST=0.7 "$B" -b --factory-startup -P checks/motion_clip.py -- $n $OFF > out/clip_$n.log 2>&1; fi
  echo "$n exit $? $(grep -E '^CLIP' out/clip_$n.log)"; grep -E "Error" out/clip_$n.log | head -3
  for k in 1 5 9 13; do f=$((OFF + (nf * (2*k-1)) / 32 + 1)); SHEET="$SHEET $PWD/out/motions_close/f_$(printf %04d $f).png"; done
  OFF=$((OFF + nf))
done
rm -rf out/motions_close; mv out/motions out/motions_close
"$B" -b --factory-startup -P ../../tools/make_preview.py -- out/motions_close 1 $OFF motions_close > out/preview_close.log 2>&1; echo "preview exit $?"
"$B" -b --factory-startup -P checks/grid.py -- "$PWD/out/motions_close_sheet.png" 4 200 $SHEET 2>&1 | grep SAVED
