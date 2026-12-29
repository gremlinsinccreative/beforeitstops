# BIS #11 Carpathia 1912 (stick-figure true story, 29 Dec 2026)
First film in the straw-men look: white stick figures, hero = only amber light (lantern), text only, own music.
- Copy kit.py and sim.c next to carp.py; make sprites: `./sim 0 512 640 120 330` -> spr/fire_%03d.png, `./sim 1 288 512 120 260` -> spr/steam_%03d.png.
- `python3 carp.py 216 384 4 test s01 0/.5/1` = test frames (te/); `./run.sh "s01 s03 ..." a` = full 540x960 6 spp, resumable, ~11 s a frame a process.
- Sets: EXT (sea, Carpathia-like ship with one funnel and four masts, low-poly icebergs, lifeboats, wake, funnel smoke), BOIL (furnaces with fluid-sim fire, stokers with shovels, valve wheel), WRECK (seabed).
- `python3 comp.py` = upscale, glow, lantern bloom, particles, text, miles-to-go counter -> v.mp4. `python3 sound.py` = own drums/strings peaking at s13 + an effect per action -> s.wav. Mux with loudnorm -14 LUFS.
Lessons: the sea mirrors big area/sun lights (visible_glossy off); figures inside the superstructure vanish (keep crowds on open deck x 28-62); burnt furnace mouths are recoloured in comp.
