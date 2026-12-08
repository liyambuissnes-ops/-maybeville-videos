#!/bin/sh
# render rooms one at a time: sh run.sh living:day living:night kitchen_night ...   (log -> logs/times.txt)
cd "$(dirname "$0")"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
for kv in "$@"; do
  k=${kv%%:*}; v=${kv#*:}; [ "$v" = "$kv" ] && v=""
  "$B" -b --factory-startup -P render_room.py -- $k $v > logs/${k}_${v}.log 2>&1
  r=$(grep -E "TOTAL|Traceback|Error:|rror:" logs/${k}_${v}.log | tail -3 | tr '\n' ' ')
  echo "$k $v :: $r" | tee -a logs/times.txt
done
