#!/bin/sh
# render every room script day + night and a contact sheet: sh checks/rooms_all.sh living kitchen bedroom
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; O="$PWD/out"; LIST=""
for r in "$@"; do
  for t in day night; do
    timeout 400 "$B" -b --factory-startup -P checks/match_$r.py -- $t > out/room_${r}_$t.log 2>&1
    echo "$r $t exit $? $(grep -E '^DONE' out/room_${r}_$t.log)"; grep -E "Error|line [0-9]+," out/room_${r}_$t.log | head -4
    [ -f "out/${r}_$t.png" ] && LIST="$LIST $O/${r}_$t.png"
  done
done
"$B" -b --factory-startup -P checks/grid.py -- "$O/rooms_sheet.png" 6 520 $LIST 2>&1 | grep SAVED
