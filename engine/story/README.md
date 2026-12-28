# True-story 3D shorts (format chosen 28 Dec 2026, EUR 0)
Model: @loudhistorytv (true story, one person, high stakes, 58 s, big text, music + sound effects).
- `kit.py` materials, lights, camera, Human (MakeHuman CC0). `story.py` = three finished sets for the Halifax 1917 sample: harbour (burning ship), train (steam train in snow), office (telegraph desk). Reuse and extend these sets.
- `python3 story.py 360 640 10 test harbour 0,60` = test frames. LOOK at them. `python3 story.py 540 960 8 fr harbour` = full shot, resumable, 5-8 s a frame on 2 cores.
- `python3 comp.py` = upscale, glow, grain, text (Anton), synthesised sound, -14 LUFS.
Lessons: emission above 1.5 burns to white, and fire/pulse materials need a black base colour. Sky = teal to orange ramp. Bump on wood at most .05. Text in the sky area, never over the subject. Keep faces at medium shot or wider.

## Halifax film (28 Dec 2026) = quality bar
1. `sim.c`: 2D fluid solver. `gcc -O3 -march=native -ffast-math -fopenmp sim.c -o sim -lm`, then `./sim 0 512 640 200 330` (fire), `1 288 512 260 260` (steam), `2 640 640 72 0` (explosion), each piped as rgba to PNG `spr/<name>_%03d.png` with `-start_number 0`.
2. `film.py W H SPP OUT SHOT [frames]`: 19 shots on the sets of story.py. Fog in every material, billboards for fire/steam, `hands()` puts fingertips on objects, camera path logged to JSON. About 7 s a frame.
3. `voice.py`: Kokoro (kokoro-onnx; model files from its GitHub release model-files-v1.0), voice bm_george.
4. `snd.py`: own Mountain King arrangement (Grieg, 1875), effects, ducking; prints voice-over-music in dB per line, keep it above 6.
5. `fin.py [shot:frame ...]`: 3D particles from the logged camera, light rays, glow, grade, text. Without arguments it writes v.mp4.
Lessons: motion blur eats small details on fast objects; check hands in close-ups; shoes look barefoot, crop them; keep narration lines shorter than their shot. Paths are absolute (/home/claude/story), change them per workspace.
