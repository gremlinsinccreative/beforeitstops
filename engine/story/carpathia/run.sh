#!/bin/bash
cd /home/claude/carp
for s in $1; do python3 carp.py 540 960 6 full $s >> r_$2.log 2>&1; done; echo ALLDONE >> r_$2.log
