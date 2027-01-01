#!/bin/bash
cd /home/claude/well
S=w01,w02,w03,w04,w05,w06,w07,w08,w09,w10,w11
STEP=2 OFF=0 python3 well.py 540 960 8 full $S > r0.log 2>&1 &
STEP=2 OFF=1 python3 well.py 540 960 8 full $S > r1.log 2>&1 &
wait
