#!/bin/sh
# Dec 6: pop check (JT 0.12) + twist-bone check of every clip after the twist-bone rig change -> out/twist_checks.txt
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
CL=${@:-idle look_turn walk walkside walkfront hand_in_hand talk reach sit lean carry hug asleep kneel wave point jump turn cry laugh tuck kiss pat photo pickup controller drink crouch crawl run crossleg rock give highfive shrug clap stretch peek cart door climb liefloor toss piggy swing}
: > out/twist_checks.txt
for n in $CL; do
  JCHECK=1 JT=0.12 "$B" -b --factory-startup -P checks/motion_clip.py -- $n 0 > out/tw_$n.log 2>&1
  grep -E "^(POPS|TWPOPS|TWPOP)" out/tw_$n.log >> out/twist_checks.txt || echo "FAIL $n $(grep -E 'Error' out/tw_$n.log | head -1)" >> out/twist_checks.txt
done
echo done >> out/twist_checks.txt
