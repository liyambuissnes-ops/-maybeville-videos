#!/bin/sh
# code check of every motion clip (no render): sink/float/slide per person -> out/motion_checks.txt
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
: > out/motion_checks.txt
for n in ${@:-idle look_turn walk hand_in_hand talk reach sit lean carry hug asleep kneel wave point jump turn cry laugh tuck kiss pat photo pickup controller drink crouch crawl run crossleg rock give highfive shrug clap stretch peek}; do
  MCHECK=1 "$B" -b --factory-startup -P checks/motion_clip.py -- $n 0 > out/chk_$n.log 2>&1
  grep -E "^CHECK" out/chk_$n.log >> out/motion_checks.txt || echo "CHECK $n FAILED $(grep -E 'Error' out/chk_$n.log | head -1)" >> out/motion_checks.txt
done
echo done
