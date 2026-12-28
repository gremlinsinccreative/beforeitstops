# True-story 3D shorts (format chosen 28 Dec 2026, EUR 0)
Model: @loudhistorytv (true story, one person, high stakes, 58 s, big text, music + sound effects).
- `kit.py` materials, lights, camera, Human (MakeHuman CC0). `story.py` = three finished sets for the Halifax 1917 sample: harbour (burning ship), train (steam train in snow), office (telegraph desk). Reuse and extend these sets.
- `python3 story.py 360 640 10 test harbour 0,60` = test frames. LOOK at them. `python3 story.py 540 960 8 fr harbour` = full shot, resumable, 5-8 s a frame on 2 cores.
- `python3 comp.py` = upscale, glow, grain, text (Anton), synthesised sound, -14 LUFS.
Lessons: emission above 1.5 burns to white, and fire/pulse materials need a black base colour. Sky = teal to orange ramp. Bump on wood at most .05. Text in the sky area, never over the subject. Keep faces at medium shot or wider.
