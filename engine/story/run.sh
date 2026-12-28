cd /home/claude/story/engine/v7
for s in s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19; do python3 film.py 540 960 8 /home/claude/story/hx/fr $s >> /home/claude/story/hx/r.log 2>&1; done; echo ALLDONE >> /home/claude/story/hx/r.log
