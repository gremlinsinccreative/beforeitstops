#!/bin/bash
cd /home/claude/gimli
S=s01,s02,s03,s04,s05,s06,s07,s08,s09,s10,s11,s12,s13
STEP=2 OFF=0 python3 gimli.py 540 960 8 full $S > r0.log 2>&1 &
STEP=2 OFF=1 python3 gimli.py 540 960 8 full $S > r1.log 2>&1 &
wait
