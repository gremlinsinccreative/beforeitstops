"""v6 FACT 043 Which summit is farthest from Earth's centre? 13 s, + next-up teaser (odd number; last teaser video:
Analytics 2 Dec item 4 closes the teaser alternation after #043).
"Tempting wrong answer" arm (most people say Everest).
Sources: Chimborazo summit 6,384,400 m from Earth's centre (Guinness World Records, "Farthest mountain peak from
Earth's centre", record data 6384400 m). NOAA Ocean Service ("What is the highest point on Earth as measured from
Earth's center?"): Chimborazo's summit is 2,072 m farther from Earth's centre than Everest's; Chimborazo 6,268 m and
Everest 8,848 m above sea level. Equatorial radius 6,378.137 km (WGS 84 / NASA NSSDC Earth Fact Sheet).
Everest summit = 6,384.4 - 2.072 = 6,382.328 -> 6,382.3 km. Consistency: Chimborazo base at sea level 6,384.4 - 6.268
= 6,378.13 km = the equatorial radius (it sits on the bulge). Everest sea level radius 6,382.328 - 8.848 = 6,373.48 km.
Counter starts at Earth's mean radius 6,371 km (NASA).
Hero: a glowing 'distance from the centre' level line that rises past Everest's summit to Chimborazo's."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
N = 6384.4
DIFF = 2.072
EV = N - DIFF
EQ = 6378.137
assert round(EV, 1) == 6382.3 and round(N - 6.268, 1) == round(EQ, 1) and round(EV - 8.848, 2) == 6373.48
assert 8848 > 6268 and DIFF > 2

KEYS = [(0, 6371.0), (1.4, 6373.6), (3.1, 6377.95), (4.0, 6378.25), (5.9, 6382.15), (6.9, 6382.45), (8.7, 6384.05), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(EQ, t_at(EQ), ['Sea level at the equator', 'Earth bulges out here']),
              (EV, t_at(EV), ["Everest's summit", '...and it keeps going'])]
BR = Brand2(43, ['Which summit is', 'farthest from', "Earth's centre?"], "Which summit is farthest from Earth's centre?",
            [('A', 'Everest'), ('B', 'Chimborazo'), ('C', 'K2')],
            [('Chimborazo: 6,384.4 km', BLACK, 76, GOLD), ('2 km+ farther than Everest (Guinness WR, NOAA)', BOLD, 30, WHITE)],
            [('Everest still wins above the sea:', BOLD, 42, WHITE), ('8,848 m vs 6,268 m', BLACK, 66, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the line to stop', cta='Comment your letter', q_size=86,
            next_line='Next: FACT 044 · Arctic tern: how far in one year?')
RESULT = {'A': 'out', 'B': 'win', 'C': 'out'}

Y0, PX = 1270, 40.3            # y of 6,371 km, pixels per km


def ky(v):
    return Y0 - (v - 6371.0) * PX


EVX, CHX = 300, 790
GL, GR = 6373.48, 6378.137     # sea level under Everest (left) and Chimborazo (right)


def ground_y(x):
    k = (x - EVX) / (CHX - EVX)
    k = min(max(k, -0.3), 1.3)
    s = 0.5 - 0.5 * math.cos(math.pi * min(max(k, 0), 1))
    v = GL + (GR - GL) * s + (0 if 0 <= k <= 1 else (GR - GL) * 0.15 * (k - 1 if k > 1 else k))
    return ky(v)


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((6, 8, 26)), np.array((40, 56, 104))
    k = np.clip((ys - 0.05) / 0.6, 0, 1)
    arr = np.broadcast_to(top * (1 - k) + bot * k, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    c = Canvas()
    rng = np.random.default_rng(43)
    for _ in range(90):
        c.circle(rng.uniform(0, W), rng.uniform(0, 700), rng.uniform(1, 2.6), fill=(255, 255, 255, int(rng.uniform(40, 150))))
    gpts = [(x, ground_y(x)) for x in range(-20, W + 41, 20)]
    c.polygon(gpts + [(W + 40, H), (-20, H)], fill=(52, 70, 60, 255))
    for i in range(1, 5):
        c.line([(x, y + 60 * i) for x, y in gpts], fill=(40, 56, 50, 255), width=3)
    # mountains on the ground
    for mx, base, peak, w, col in ((EVX, GL, EV, 230, (96, 92, 104)), (CHX, GR, N, 190, (110, 98, 92))):
        by, py = ky(base), ky(peak)
        c.polygon([(mx - w, by + 30), (mx, py), (mx + w, by + 30)], fill=col + (255,))
        sn = 0.28
        c.polygon([(mx - w * sn, py + (by - py) * sn), (mx, py), (mx + w * sn, py + (by - py) * sn),
                   (mx + w * 0.1, py + (by - py) * 0.22), (mx - w * 0.08, py + (by - py) * 0.25)], fill=(240, 244, 250, 255))
    # sea-level ticks on the left ruler
    img.alpha_composite(c.down())
    d = ImageDraw.Draw(img)
    d.text((EVX, ky(GL) - 40), 'EVEREST', font=font(XB, 34), fill=(235, 238, 245), anchor='mm')
    d.text((EVX, ky(GL) - 4), '8,848 m', font=font(BOLD, 28), fill=(200, 206, 220), anchor='mm')
    d.text((CHX, ky(GR) - 40), 'CHIMBORAZO', font=font(XB, 34), fill=(235, 238, 245), anchor='mm')
    d.text((CHX, ky(GR) - 4), '6,268 m', font=font(BOLD, 28), fill=(200, 206, 220), anchor='mm')
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    y = ky(shown)
    hc.line([(40, y), (W - 40, y)], fill=(255, 226, 150, 235), width=5)
    for x in range(60, W - 40, 60):
        hc.line([(x, y - 9), (x, y + 9)], fill=(255, 236, 180, 160), width=2)
    hc.circle(CHX if shown > EV + 0.4 else EVX, y, 13, fill=(255, 250, 225, 255))
    comp(img, glow(hc.down(), radius=14, strength=0.9), 1 - 0.7 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 46, WHITE), (txt[1], BOLD, 38, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            x0, y0 = ((W - sub.width - 60, int(ky(vv) + 50)) if vv < 6380 else ((W - sub.width) // 2, int(ky(vv) - sub.height - 110)))
            dl.rounded_rectangle([x0 - 18, y0 - 12, x0 + sub.width + 18, y0 + sub.height + 12], radius=22, fill=(8, 8, 18, 205))
            lay.alpha_composite(sub, (x0, y0))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{shown:,.1f} km'
        dd.rounded_rectangle([210, 1300, 870, 1440], radius=40, fill=(4, 6, 18, 225))
        dd.text((W / 2 + 4, 1358), val, font=font(BLACK, 78), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1354), val, font=font(BLACK, 78), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        dd.text((W / 2, 1414), 'from the centre of the Earth', font=font(BOLD, 28), fill=(205, 212, 228), anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: (count(tt) - 6371.0) / (N - 6371.0)
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=43)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=98, bpm1=152, key=0, roll=1.4)
    for i, (vv, tp, _) in enumerate(MILESTONES):
        ding(mu, tp, key=0, vol=0.15, pan=0.4 if i == 0 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=0)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=44)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
