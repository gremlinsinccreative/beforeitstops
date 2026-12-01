"""v6 FACT 039 Oxford or the Aztec capital: which is older? 13 s, + next-up teaser (odd number).
"Tempting wrong answer" fact (most people think the Aztecs are far older).
Sources: University of Oxford, "Our history" (ox.ac.uk): "There is no clear date of foundation but teaching existed at
Oxford in some form in 1096." Britannica, One Good Fact (13 May 2024): "The Aztec capital Tenochtitlán was founded about
1325". Gap: 1325 - 1096 = 229 years.
Milestone 1: 1215, Magna Carta sealed (119 years of Oxford teaching). Milestone 2: 1300 (204 years, still no Tenochtitlan).
Twist: teaching at Oxford is at least 930 years old (2026 - 1096 = 930).
Hero: a glowing timeline rising from Oxford (1096, bottom) to the founding of Tenochtitlan (1325, top)."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
Y_OX, Y_TEN = 1096, 1325
N = Y_TEN - Y_OX
assert N == 229 and 1215 - Y_OX == 119 and 1300 - Y_OX == 204 and 2026 - Y_OX == 930

KEYS = [(0, 0.0), (1.4, 30.0), (3.2, 112.0), (4.1, 124.0), (5.8, 200.0), (6.8, 208.0), (8.7, 222.0), (9.6, float(N))]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(119, t_at(119), ['Year 1215', 'Magna Carta is sealed']),
              (204, t_at(204), ['Year 1300', 'still no Aztec capital'])]
BR = Brand2(39, ['Oxford University', 'or the Aztec capital:', 'which is older?'], 'Oxford or the Aztec capital: which is older?',
            [('A', 'Aztec capital'), ('B', 'Same age'), ('C', 'Oxford')],
            [('Oxford, by 229 years', BLACK, 84, GOLD), ('Teaching by 1096 (Oxford) · Tenochtitlan c. 1325 (Britannica)', BOLD, 30, WHITE)],
            [('Teaching at Oxford is', BOLD, 48, WHITE), ('at least 930 years old', BLACK, 70, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the timeline to stop', cta='Comment your letter', q_size=80,
            next_line='Next: FACT 040 · 2026: how many seconds did you sleep?')
RESULT = {'A': 'out', 'B': 'out', 'C': 'win'}

LX = 300                       # timeline x
YB, YT = 1250, 790             # 1096 at YB, 1325 at YT


def yof(years):
    return YB - (YB - YT) * years / N


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((12, 8, 20)), np.array((30, 20, 34))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    c = Canvas()
    c.line([(LX, YB + 20), (LX, YT - 20)], fill=(90, 80, 110, 255), width=6)
    for yr in range(1100, 1326, 25):
        y = yof(yr - Y_OX)
        c.line([(LX - 14, y), (LX + 14, y)], fill=(110, 100, 130, 255), width=3)
    # Oxford: a small college tower at the bottom
    bx, by = LX + 130, YB + 30
    c.rect([bx - 50, by - 120, bx + 50, by], fill=(150, 140, 170, 255))
    c.polygon([(bx - 56, by - 120), (bx, by - 190), (bx + 56, by - 120)], fill=(150, 140, 170, 255))
    for k in (-25, 0, 25):
        c.rect([bx + k - 7, by - 95, bx + k + 7, by - 60], fill=(40, 34, 60, 255), radius=7)
    c.rect([bx - 16, by - 40, bx + 16, by], fill=(40, 34, 60, 255), radius=14)
    img.alpha_composite(c.down())
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text((bx + 90, by - 110), '1096', font=font(BLACK, 54), fill=(235, 230, 245), anchor='lm')
    d.text((bx + 90, by - 60), 'teaching at Oxford', font=font(SEMI, 32), fill=(190, 180, 210), anchor='lm')
    img.alpha_composite(lay)
    return img


BG_IMG = background()


def temple(c, x, y, a):
    """Step pyramid with a shrine (Tenochtitlan's Templo Mayor style, simplified), base centre at (x, y)."""
    col = (255, 205, 110, int(255 * a))
    for i in range(4):
        w = 120 - i * 26
        c.rect([x - w, y - (i + 1) * 30, x + w, y - i * 30 + 2], fill=col)
    c.rect([x - 30, y - 160, x + 30, y - 120], fill=col)


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    yt = yof(shown)
    hc.line([(LX, YB), (LX, yt)], fill=(255, 205, 90, 255), width=10)
    hc.circle(LX, yt, 16, fill=(255, 240, 200, 255))
    ta = ease_out(ramp(t, T_STOP - 0.05, T_STOP + 0.4))
    if ta > 0:
        temple(hc, LX + 230, YT + 40, ta)
    comp(img, glow(hc.down(), radius=14, strength=0.75), 1 - 0.6 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if t >= T_STOP:
        d.text((LX + 380, YT - 40), 'c. 1325', font=font(BLACK, 54), fill=GOLD, anchor='lm')
        d.text((LX + 380, YT + 10), 'Tenochtitlan', font=font(SEMI, 32), fill=(240, 220, 170), anchor='lm')
    comp(img, lay, 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2))
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 50, WHITE), (txt[1], BOLD, 42, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            lay.alpha_composite(sub, ((W - sub.width) // 2, 440))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{N if t >= T_STOP else int(n)} years'
        dd.rounded_rectangle([250, 1322, 830, 1440], radius=40, fill=(12, 8, 20, 215))
        dd.text((W / 2 + 4, 1385), val, font=font(BLACK, 84), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1381), val, font=font(BLACK, 84), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=39)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=94, bpm1=148, key=5, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=5, vol=0.15, pan=0.4 if vv < 150 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=5)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=33)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
