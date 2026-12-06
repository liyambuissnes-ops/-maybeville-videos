#!/bin/sh
# usage: sh checks/run_batch.sh A|B|C   -> out/motions_<B>/f_####.png, out/motions_<B>.mp4, out/motions_<B>_sheet.png
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
case "$1" in
  A) CLIPS="idle:60 look_turn:60 walk:72 walkside:72 walkfront:72 hand_in_hand:72 talk:60" ;;
  B) CLIPS="reach:60 sit:60 lean:60 carry:60 hug:60 asleep:60" ;;
  C) CLIPS="kneel:60 wave:60 point:60 jump:60 turn:60 cry:60 laugh:60" ;;
  D) CLIPS="tuck:60 kiss:60 pat:60 photo:60 pickup:60 controller:60 drink:60" ;;
  H) CLIPS="look_turn:60 lean:60 hug:60 kneel:60 point:60 kiss:60 crawl:72" ;;
  I) CLIPS="toss:60 piggy:60 kiss:60" ;;
  G) CLIPS="cart:60 door:60 climb:60 liefloor:60 toss:60 piggy:60 swing:60" ;;
  E) CLIPS="crouch:60 crawl:72 run:60 crossleg:60 rock:60 give:60 highfive:60 shrug:100 clap:60 stretch:60 peek:60" ;;
esac
rm -rf out/motions; OFF=0; SHEET=""
for c in $CLIPS; do
  n=${c%%:*}; nf=${c##*:}
  "$B" -b --factory-startup -P checks/motion_clip.py -- $n $OFF > out/clip_$n.log 2>&1
  echo "$n exit $? $(grep -E '^CLIP' out/clip_$n.log)"; grep -E "Error|line [0-9]+" out/clip_$n.log | head -3
  for k in 1 5 9 13; do f=$((OFF + (nf * (2*k-1)) / 32 + 1)); SHEET="$SHEET $PWD/out/motions/f_$(printf %04d $f).png"; done
  OFF=$((OFF + nf))
done
rm -rf "out/motions_$1"; mv out/motions "out/motions_$1"
SHEET=$(echo $SHEET | sed "s#/out/motions/#/out/motions_$1/#g")
"$B" -b --factory-startup -P ../../tools/make_preview.py -- "out/motions_$1" 1 $OFF "motions_$1" > out/preview_$1.log 2>&1; echo "preview exit $?"; tail -2 out/preview_$1.log
"$B" -b --factory-startup -P checks/grid.py -- "$PWD/out/motions_$1_sheet.png" 4 200 $SHEET 2>&1 | grep SAVED
