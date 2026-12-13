#!/bin/bash
cd /tmp/claude-0/s/453254569960/scratchpad/r3d
O=/tmp/claude-0/s/453254569960/scratchpad/r3d/final
python3 shots.py $O 2400 1350 48 ext_hero ext_aerial floor_B4 floor_B3 floor_B2 floor_B1 floor_G floor_F1 floor_F2 floor_F3 floor_F4 floor_R 2>&1 | grep --line-buffered "rendered\|Error\|Traceback"
python3 shots.py $O 1920 1080 32 stack_B4 stack_B3 stack_B2 stack_B1 stack_G stack_F1 stack_F2 stack_F3 stack_F4 stack_R 2>&1 | grep --line-buffered "rendered\|Error\|Traceback"
echo ALLDONE
