"""Layered foley for Before It Stops #9 (quicksand). Timings from comp9's frame map. -> v9.wav"""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
import comp9 as C
SR = 48000; FP = 24; N = int((C.N / FP + .3) * SR); rng = np.random.default_rng(9); L = np.zeros(N); RV = np.zeros(N)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, min(b, 23000)], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-t / d)
def noise(d): return rng.standard_normal(int(d * SR))
def add(s, t, g=1., rv=.15):
    i = int(t * SR); s = s[:max(0, N - i)]; L[i:i + len(s)] += g * s; RV[i:i + len(s)] += g * rv * s
def tc(c): return c / FP
def norm(x): return x / (np.abs(x).max() + 1e-9)
def squelch(d=.22, f0=900, f1=250, g=1.):
    t = T(d); x = noise(d); out = np.zeros_like(x); seg = 6
    for k in range(seg):
        a, b = int(k * len(x) / seg), int((k + 1) * len(x) / seg); f = f0 + (f1 - f0) * k / seg
        out[a:b] = bp(x, f * .7, f * 1.4)[a:b]
    bub = sum(np.sin(2 * np.pi * (f0 * .6 + 300 * rng.random()) * t * (1 + .8 * t)) * env(t - o, .002, .02) * (t > o) for o in rng.uniform(0, d * .7, 4))
    return g * norm(out * env(t, .01, d * .45) + .35 * bub)
def whoosh(d=.35, f=900, g=1.):
    t = T(d); x = bp(noise(d), f * .5, f * 2); return g * norm(x * np.sin(np.pi * t / d) ** 2)
def thud(f=55, d=.35):
    t = T(d * 4); return norm(np.sin(2 * np.pi * f * t * (1 - .25 * t)) * env(t, .003, d) + .3 * lp(noise(d * 4), 300) * env(t, .002, .05))
def bell(fs, d=1.6):
    t = T(d); return norm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t / (d * .35 * (440 / f) ** .3)) * (1 / (i + 1)) for i, f in enumerate(fs)) * np.minimum(t / .004, 1))
def tick(f=3200): t = T(.05); return norm(np.sin(2 * np.pi * f * t) * env(t, .0005, .006) + .5 * hp(noise(.05), 3000) * env(t, .0003, .004))
def pop(): t = T(.08); return norm(np.sin(2 * np.pi * (700 + 900 * t / .08) * t) * env(t, .002, .02))
D = C.N / FP + .3
# ambience: wind + far surf
t = T(D); wind = lp(noise(D), 500) * (.6 + .4 * np.sin(2 * np.pi * t / 5.3) ** 2); surf = bp(noise(D), 200, 1600) * (.3 + .7 * np.sin(2 * np.pi * t / 7.1) ** 4)
amb = norm(wind) * .07 + norm(surf) * .05; L[:len(amb)] += amb[:N]
# hook: wet footsteps, step-in suck
for c in (5, 16, 27, 38): add(squelch(.16, 700, 400), tc(c), .32)
add(squelch(.55, 800, 140), tc(42), .55); add(thud(70, .2), tc(42), .25)
# struggle: slurps, arm whooshes, tension drone
c = 62
while c < 205:
    add(squelch(rng.uniform(.18, .32), rng.uniform(600, 1100), rng.uniform(160, 300)), tc(c), rng.uniform(.35, .55)); c += int(rng.integers(6, 11))
for c in range(61, 200, 10): add(whoosh(.28, rng.uniform(600, 1300)), tc(c), .18)
t = T(5.8); drone = norm(np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.4 * t)) * np.minimum(t / 3, 1) * np.exp(-np.maximum(t - 5.2, 0) / .2)
add(drone, tc(61), .12)
add(thud(48, .5), tc(176), .42); add(pop(), tc(176), .2); add(pop(), tc(204), .2)
t = T(1.0); creak = norm(bp(noise(1.0), 120, 400) * (1 + np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t)); add(creak, tc(206), .3)
add(thud(40, .6), tc(214), .5)
# rewind: tape chirps
t = T(.85); f = 1500 + 2500 * (t / .85); rew = norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 18 * t))) + .5 * hp(noise(.85), 2500)) * np.sin(np.pi * t / .85)
add(rew, tc(231), .35, 0)
# round 2: calm wiggles, accelerating clock in the time-lapse, verdict bell, tide swell
c2 = C.C2; add(pop(), tc(c2), .2)
for k in range(0, 76, 14): add(squelch(.25, 500, 300), tc(c2 + 12 + k), .38)
c = c2 + 30; step = 8.
while c < c2 + 140: add(tick(3000 if int(c) % 2 else 2400), tc(c), .62, .05); c += step; step = max(2.2, step * .9)
t = T(3.0); swell = norm(np.sin(2 * np.pi * 220 * t) + np.sin(2 * np.pi * 277.2 * t) + np.sin(2 * np.pi * 329.6 * t)) * np.minimum(t / 2.5, 1) * np.exp(-np.maximum(t - 2.6, 0) / .1)
add(swell, tc(c2 + 90), .16)
add(bell([523.3, 659.3, 784, 1046.5]), tc(c2 + 165), .38); add(thud(60, .25), tc(c2 + 165), .3)
t = T(2.5); tide = norm(bp(noise(2.5), 150, 2500) * np.sin(np.pi * t / 2.5) ** 2); add(tide, tc(c2 + 182), .28)
add(pop(), tc(C.END), .25); add(bell([392, 587.3], 1.2), tc(C.END + 2), .18)
# small room/space reverb
ir = rng.standard_normal(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR / .25); from scipy.signal import fftconvolve
mix = L + .25 * fftconvolve(RV, ir)[:N] / 40
mix = mix / np.abs(mix).max() * .8
sf.write('v9.wav', np.c_[mix, mix].astype('float32'), SR); print('sound', len(mix) / SR)
