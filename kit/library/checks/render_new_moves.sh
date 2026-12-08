#!/bin/sh
# Dec 8: one preview reel of the batch-H moves (all clips into one frame folder, 3 Blender processes in parallel)
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
O="$(cd out && pwd -W)/new_moves"; rm -rf out/new_moves; mkdir -p out/new_moves
set -- phone:100 eat:108 read:110 laptop:100 brush:84 stir:96 boxcarry:84 catch:100 dance:96 cheer:78 facepalm:70 think:86 sneak:96 slip:76
off=0; A=""; Bq=""; C=""; i=0
for x in "$@"; do c=${x%%:*}; n=${x##*:}; case $((i % 3)) in 0) A="$A $c:$off";; 1) Bq="$Bq $c:$off";; 2) C="$C $c:$off";; esac; off=$((off + n)); i=$((i + 1)); done
run() { for y in $1; do MRES=${MRES:-50} SAMPLES=${SAMPLES:-10} MOUT="$O" "$B" -b --factory-startup -P checks/motion_clip.py -- ${y%%:*} ${y##*:} 2>&1 | grep "^CLIP"; done; }
run "$A" & run "$Bq" & run "$C"; wait
"$B" -b -P ../../tools/make_preview.py -- "$O" 1 $off new_moves_reel 2>&1 | tail -1
echo "TOTAL $off"
