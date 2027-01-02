#!/bin/bash
cd /home/claude/bis/engine/story/petrov
S=p01,p02,p03,p04,p05,p06,p07,p08,p09,p10
STEP=2 OFF=0 python3 petrov.py 540 960 8 full $S > r0.log 2>&1 &
STEP=2 OFF=1 python3 petrov.py 540 960 8 full $S > r1.log 2>&1 &
wait
