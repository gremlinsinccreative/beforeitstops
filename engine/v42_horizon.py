"""v6 FACT 042 Standing on a beach: how far away is the horizon? 13 s, no teaser (even number).
"Tempting wrong answer" arm (most people guess tens of km). Premise on screen: eyes 1.7 m above the sea.
Geometry: distance to the horizon d = sqrt(2 R h) (h << R), R = 6,371 km (NASA NSSDC Earth Fact Sheet, volumetric mean radius).
h = 1.7 m = 0.0017 km: sqrt(2 x 6371 x 0.0017) = 4.654 km -> "about 4.7 km". Air bends light slightly, so in practice ~5 km
(caption says so; on screen only the geometric value).
Milestones: 1 km (a 12-minute walk at 5 km/h), 3 km.
Twist: from an airliner at 10 km: sqrt(2 x 6371 x 10) = 356.97 km -> "357 km".
Hero: a person on an (exaggerated) curved sea; a glowing sight point runs along the surface to the tangent point."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
R = 6371.0
N = math.sqrt(2 * R * 0.0017)
PLANE = math.sqrt(2 * R * 10)
assert round(N, 3) == 4.654 and round(N, 1) == 4.7 and round(PLANE) == 357
assert 60 * 1 / 5 == 12

KEYS = [(0, 0.0), (1.4, 0.32), (3.1, 0.96), (4.0, 1.04), (5.9, 2.95), (6.9, 3.05), (8.7, 4.3), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(1, t_at(1), ['1 km', 'a 12-minute walk']),
              (3, t_at(3), ['3 km', 'the sea already bends away'])]
BR = Brand2(42, ['Standing on a beach:', 'how far away', 'is the horizon?'], 'On a beach: how far away is the horizon?',
            [('A', '50 km'), ('B', '5 km'), ('C', '500 km')],
            [('About 4.7 km', BLACK, 92, GOLD), ('eyes 1.7 m up, Earth radius 6,371 km (NASA)', BOLD, 32, WHITE)],
            [('From a plane at 10 km:', BOLD, 48, WHITE), ('357 km', BLACK, 70, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the horizon', cta='Comment your letter', q_size=86)
RESULT = {'A': 'out', 'B': 'win', 'C': 'out'}

# exaggerated geometry (screen space)
OCX, OCY, ORAD = 540, 2720, 1700        # sea circle: top at y 1020
EYE_H = 130
A_P = -0.22                              # person's angle (0 = straight up)
A_T = A_P + math.acos(ORAD / (ORAD + EYE_H))   # tangent point angle


def on_circle(a, r=ORAD):
    return OCX + r * math.sin(a), OCY - r * math.cos(a)


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((14, 20, 48)), np.array((240, 150, 110))
    k = np.clip((ys - 0.15) / 0.45, 0, 1)
    arr = np.broadcast_to(top * (1 - k) + bot * k, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    c = Canvas()
    c.circle(OCX, OCY, ORAD, fill=(18, 52, 96, 255))
    for i in range(1, 4):                      # soft wave bands following the curve
        c.circle(OCX, OCY, ORAD - 40 * i, outline=(40, 90, 150, 60), width=3)
    c.circle(OCX, OCY, ORAD, outline=(150, 200, 240, 220), width=4)
    # boat beyond the horizon: only the sail tip shows above the curve
    bx, by = on_circle(A_T + 0.11)
    c.polygon([(bx - 4, by - 20), (bx + 26, by - 20), (bx - 4, by - 70)], fill=(245, 240, 230, 255))
    img.alpha_composite(c.down())
    c2 = Canvas()                              # re-cover the hull below the sea line
    c2.circle(OCX, OCY, ORAD - 2, fill=(18, 52, 96, 255))
    for i in range(1, 4):
        c2.circle(OCX, OCY, ORAD - 40 * i, outline=(40, 90, 150, 60), width=3)
    img.alpha_composite(c2.down())
    # person
    c3 = Canvas()
    fx, fy = on_circle(A_P)
    c3.line([(fx - 11, fy), (fx - 7, fy - 62)], fill=(20, 20, 30, 255), width=14)
    c3.line([(fx + 11, fy), (fx + 7, fy - 62)], fill=(20, 20, 30, 255), width=14)
    c3.rect([fx - 23, fy - 125, fx + 23, fy - 58], fill=(20, 20, 30, 255), radius=14)
    c3.circle(fx, fy - EYE_H - 8, 22, fill=(20, 20, 30, 255))
    c3.circle(fx + 9, fy - EYE_H - 8, 4, fill=(255, 230, 190, 255))
    img.alpha_composite(c3.down())
    d = ImageDraw.Draw(img)
    d.text((fx, fy + 50), 'eyes 1.7 m up', font=font(BOLD, 32), fill=(230, 235, 250), anchor='mm')
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    a = A_P + (A_T - A_P) * shown / N
    ex, ey = on_circle(A_P, ORAD + EYE_H)
    px, py = on_circle(a)
    tx, ty = on_circle(A_T)
    steps = 40                                 # glowing trace along the sea surface
    for i in range(steps):
        a0 = A_P + (a - A_P) * i / steps
        a1 = A_P + (a - A_P) * (i + 1) / steps
        hc.line([on_circle(a0, ORAD - 3), on_circle(a1, ORAD - 3)], fill=(255, 220, 140, int(80 + 150 * i / steps)), width=6)
    hc.line([(ex, ey), (ex + (tx - ex) * shown / N, ey + (ty - ey) * shown / N)], fill=(255, 240, 200, 150), width=3)
    hc.circle(px, py - 3, 12, fill=(255, 250, 225, 255))
    comp(img, glow(hc.down(), radius=14, strength=0.9), 1 - 0.7 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 50, WHITE), (txt[1], BOLD, 42, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            lay.alpha_composite(sub, ((W - sub.width) // 2, 600))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{shown:.1f} km'
        dd.rounded_rectangle([280, 1322, 800, 1440], radius=40, fill=(4, 6, 18, 215))
        dd.text((W / 2 + 4, 1385), val, font=font(BLACK, 84), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1381), val, font=font(BLACK, 84), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=42)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=98, bpm1=152, key=3, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=3, vol=0.15, pan=0.4 if vv < 2 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=3)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=43)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
