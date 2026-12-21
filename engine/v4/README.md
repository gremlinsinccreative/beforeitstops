# Before It Stops v4 engine (EUR 0, no credits)
Video 1 = flip.c + v4.py + film.py + comp.py + sound.py + mux.sh. Video 2 = flip2.c (ball density = 10th arg) + v5.py + film5.py + comp5.py + sound5.py + mux5.sh (imports mesh5.py).
Setup: `pip install --break-system-packages bpy==5.3.1 scikit-image soundfile opencv-python-headless scipy`; fonts: Inter (apt fonts-inter, /usr/share/fonts/opentype/inter/); `gcc -O3 -march=native -ffast-math -fopenmp flip2.c -o flip2 -lm`; `mkdir out`.
Sims (~2 min each, 2 cores): `./flip2 NAME 56 165 8 RHO NU 1.05 24 PIC BALLDENSITY` (water: 64 160 12 1.0 0 1.05 24 0.04; honey: 52 100 6 1.42 1.1 1.05 24 0.9; mercury: 13.6 0 ... 0.05).
Storyboard first: `python3 film5.py 0 999 22 324 576 8 an5`, look at it. Full: `python3 film5.py 0 999 1 540 960 8 fr5` (~8 s/frame, 45 min). Then sound5.py, comp5.py full, bash mux5.sh. Target -14 LUFS, TP < -1 dBTP, 15-17 s.
Posted files live in v/ on this branch (v4-media); Metricool takes the raw.githubusercontent.com link.
