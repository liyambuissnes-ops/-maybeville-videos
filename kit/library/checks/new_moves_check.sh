#!/bin/sh
# Dec 8: glitch scan of the batch-H moves (JCHECK pops + twist flicker). Results: out/new_moves_check.txt
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
CL=${CLIPS:-"phone eat read laptop brush stir boxcarry catch dance cheer facepalm think sneak slip"}
: > out/new_moves_check.txt
for c in $CL; do
  JCHECK=1 JT=${JT:-0.12} "$B" -b --factory-startup -P checks/motion_clip.py -- $c 0 > out/nm_$c.log 2>&1
  if grep -q "^POPS" out/nm_$c.log; then grep -E "^(POPS|TWPOPS)" out/nm_$c.log >> out/new_moves_check.txt; echo "HANDMISS $c $(grep -c ^HANDMISS out/nm_$c.log)" >> out/new_moves_check.txt
  else echo "FAIL $c" >> out/new_moves_check.txt; grep -E "Error|line [0-9]+" out/nm_$c.log | tail -4 >> out/new_moves_check.txt; fi
done
echo DONE >> out/new_moves_check.txt
