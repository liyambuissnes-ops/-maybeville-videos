#!/bin/bash
cd /home/claude/v2
for n in 1 2 3 4 5 6 7; do rm -rf o$n; python3 overlay_days.py s$n o$n & done; wait
rm -rf oend; python3 overlay_days.py x oend endcard
rm -rf ohook; python3 hook.py
python3 sfx_days.py
./assemble_final.sh 002-days-left.mp4
echo ALLDONE
