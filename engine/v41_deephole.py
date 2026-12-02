"""v6 FACT 041 Deepest hole ever drilled: how far to Earth's centre? 13 s, + next-up teaser (odd number).
"Tempting wrong answer" arm (most people picture a real dent in the planet).
Sources: Kola Superdeep Borehole, 12,261-12,262 m (Guinness World Records "Deepest penetration into the Earth's crust":
12,261 m; most references 12,262 m (1989)) -> both round to 12.26 km, the figure used on screen.
Earth's volumetric mean radius 6,371.000 km (NASA NSSDC Earth Fact Sheet).
12.26 / 6,371 = 0.192% -> "0.19%". Centre is 6,371 / 12.26 = 519.7 -> "520x deeper".
Milestones: 5 km, 10 km (continental crust is ~30-50 km thick, so 10 km is still crust; USGS).
Hero: a drill shaft sinking through rock strata with a glowing bit and a depth ruler."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
N = 12.26
R_EARTH = 6371.0
assert round(N / R_EARTH * 100, 2) == 0.19 and round(R_EARTH / N) == 520
assert round(12.261, 2) == N and round(12.262, 2) == N

KEYS = [(0, 0.0), (1.4, 1.6), (3.1, 4.9), (4.0, 5.1), (5.9, 9.9), (6.9, 10.1), (8.7, 11.7), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(5, t_at(5), ['5 km down', 'rock all the way']),
              (10, t_at(10), ['10 km down', 'still only the crust'])]
BR = Brand2(41, ['Deepest hole ever', 'drilled: how far to', "Earth's centre?"], "Deepest hole ever: how far to Earth's centre?",
            [('A', '0.2%'), ('B', '2%'), ('C', '20%')],
            [('Only 0.19% of the way', BLACK, 80, GOLD), ('12.26 km of 6,371 km (Guinness WR, NASA)', BOLD, 32, WHITE)],
            [("Earth's centre is", BOLD, 48, WHITE), ('520 times deeper', BLACK, 66, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the drill to stop', cta='Comment your letter', q_size=82,
            next_line='Next: FACT 042 · How far away is the horizon?')
RESULT = {'A': 'win', 'B': 'out', 'C': 'out'}

SURF, PXKM, SX = 870, 35, 560      # ground line y, pixels per km, shaft x
STRATA = [(0, (92, 70, 52)), (1.5, (110, 84, 60)), (3.5, (84, 66, 58)), (6.0, (96, 74, 70)), (8.5, (70, 58, 62)), (11.0, (82, 60, 56))]


def ky(km):
    return SURF + km * PXKM


def background():
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    ys = np.linspace(0, 1, SURF)[:, None, None]
    top, bot = np.array((8, 10, 24)), np.array((30, 36, 64))
    sky = np.broadcast_to(top * (1 - ys) + bot * ys, (SURF, W, 3)).astype(np.uint8)
    img.paste(Image.fromarray(np.ascontiguousarray(sky), 'RGB'), (0, 0))
    c = Canvas()
    rng = np.random.default_rng(41)
    for i, (k0, col) in enumerate(STRATA):
        k1 = STRATA[i + 1][0] if i + 1 < len(STRATA) else 40
        pts = [(x, ky(k0) + (0 if k0 == 0 else 10 * math.sin(x / 140 + i))) for x in range(0, W + 41, 40)]
        pts2 = [(x, ky(k1) + 10 * math.sin(x / 140 + i + 1)) for x in range(W + 40, -41, -40)]
        c.polygon(pts + pts2, fill=col + (255,))
    for _ in range(260):                         # rock grains
        x, y = rng.uniform(0, W), rng.uniform(SURF + 8, H)
        c.circle(x, y, rng.uniform(1.5, 4), fill=(140, 120, 100, int(rng.uniform(30, 90))))
    c.rect([0, SURF - 6, W, SURF + 4], fill=(70, 110, 60, 255))
    # derrick
    c.polygon([(SX - 46, SURF - 4), (SX - 8, SURF - 125), (SX + 8, SURF - 125), (SX + 46, SURF - 4)], fill=(0, 0, 0, 0))
    for a, b in (((SX - 46, SURF - 4), (SX - 6, SURF - 125)), ((SX + 46, SURF - 4), (SX + 6, SURF - 125)),
                 ((SX - 34, SURF - 40), (SX + 34, SURF - 40)), ((SX - 22, SURF - 82), (SX + 22, SURF - 82)),
                 ((SX - 34, SURF - 40), (SX + 22, SURF - 82)), ((SX + 34, SURF - 40), (SX - 22, SURF - 82))):
        c.line([a, b], fill=(190, 196, 215, 255), width=5)
    # depth ruler on the left
    for km in range(0, 14, 2):
        c.line([(150, ky(km)), (190, ky(km))], fill=(235, 228, 215, 200), width=3)
    c.line([(170, SURF), (170, ky(13))], fill=(235, 228, 215, 120), width=2)
    img.alpha_composite(c.down())
    d = ImageDraw.Draw(img)
    for km in range(2, 14, 2):
        d.text((138, ky(km)), f'{km} km', font=font(BOLD, 30), fill=(235, 228, 215), anchor='rm')
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    yb = ky(shown)
    hc.rect([SX - 9, SURF - 2, SX + 9, yb], fill=(20, 14, 12, 255))
    hc.line([(SX, SURF), (SX, yb)], fill=(255, 205, 120, 200), width=3)
    hc.polygon([(SX - 16, yb - 14), (SX + 16, yb - 14), (SX, yb + 14)], fill=(255, 236, 170, 255))
    comp(img, glow(hc.down(), radius=14, strength=0.9), 1 - 0.7 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 48, WHITE), (txt[1], BOLD, 38, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            x0, y0 = SX + 50, int(ky(vv) - sub.height / 2)
            dl.rounded_rectangle([x0 - 16, y0 - 12, x0 + sub.width + 16, y0 + sub.height + 12], radius=22, fill=(8, 8, 18, 200))
            lay.alpha_composite(sub, (x0, y0))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{shown:.2f} km' if t >= T_STOP else f'{n:.1f} km'
        dd.rounded_rectangle([250, 1322, 830, 1440], radius=40, fill=(4, 6, 18, 225))
        dd.text((W / 2 + 4, 1385), val, font=font(BLACK, 84), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1381), val, font=font(BLACK, 84), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=41)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=96, bpm1=150, key=-3, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=-3, vol=0.15, pan=0.4 if vv < 7 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=-3)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=42)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
