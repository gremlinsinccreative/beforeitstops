"""v6 FACT 037 Light in one second: how many laps of Earth? 13 s, + next-up teaser (odd number).
"Tempting wrong answer" arm (most people guess 1 or dozens).
Sources (defining constants, no estimate): speed of light c = 299,792,458 m/s exactly (SI definition of the metre, BIPM);
Earth's equatorial radius a = 6,378,137 m (WGS 84, defining parameter; NASA Earth Fact Sheet 6378.137 km).
Equator = 2 pi a = 40,075.017 km. Laps in 1 s = 299,792.458 / 40,075.017 = 7.4808 -> "about 7.5".
Milestones: 1 lap = 0.134 s; 5 laps = 0.668 s.
Twist: the Moon is 1.3 light-seconds away (NASA, 384,400 km average: 384,400 / 299,792.458 = 1.282 s).
Hero: Earth disc with a glowing light pulse racing round the equator, leaving a fading trail."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
C_KM = 299_792.458
EQ = 2 * math.pi * 6_378.137
N = C_KM / EQ
assert round(EQ, 3) == 40_075.017 and round(N, 4) == 7.4808 and round(N, 1) == 7.5
assert round(1 / N, 3) == 0.134 and round(5 / N, 2) == 0.67
assert round(384_400 / C_KM, 3) == 1.282

KEYS = [(0, 0.0), (1.4, 0.45), (3.2, 0.95), (4.1, 1.05), (5.8, 4.9), (6.8, 5.1), (8.7, 6.8), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(1, t_at(1), ['1 lap', '0.13 seconds']),
              (5, t_at(5), ['5 laps', '0.67 seconds, still going'])]
BR = Brand2(37, ['Light in 1 second:', 'how many laps', 'of Earth?'], 'Light in 1 second: how many laps of Earth?',
            [('A', '1'), ('B', '7.5'), ('C', '50')],
            [('About 7.5 laps', BLACK, 92, GOLD), ('299,792 km/s ÷ 40,075 km equator (SI, WGS 84)', BOLD, 32, WHITE)],
            [('The Moon is only', BOLD, 48, WHITE), ('1.3 light-seconds away', BLACK, 68, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the light to stop', cta='Comment your letter', q_size=84,
            next_line='Next: FACT 038 · All Earth\'s water: how much is fresh?')
RESULT = {'A': 'out', 'B': 'win', 'C': 'out'}

EX, EY, ER = 540, 1010, 200
ORB = ER + 34


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((3, 4, 14)), np.array((10, 12, 34))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    rng = np.random.default_rng(37)
    c = Canvas()
    for _ in range(160):
        x, y = rng.uniform(0, W), rng.uniform(300, 1420)
        if math.hypot(x - EX, y - EY) < ORB + 30:
            continue
        a = int(rng.uniform(60, 170))
        c.circle(x, y, rng.uniform(0.8, 2.0), fill=(220, 225, 255, a))
    c.circle(EX, EY, ER, fill=(28, 80, 160, 255))
    for (dx, dy, rx, ry) in ((-90, -60, 70, 46), (40, -110, 60, 34), (70, 40, 80, 60), (-60, 90, 50, 40), (-140, 20, 36, 60)):
        c.ellipse([EX + dx - rx, EY + dy - ry, EX + dx + rx, EY + dy + ry], fill=(50, 130, 80, 255))
    c.ellipse([EX - ER, EY - 10, EX + ER, EY + 10], outline=(150, 190, 255, 120), width=2)
    c.circle(EX, EY, ORB, outline=(120, 140, 200, 70), width=2)
    img.alpha_composite(c.down())
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    head = -math.pi / 2 + 2 * math.pi * shown
    trail = min(1.6, 0.25 + shown) * math.pi
    steps = 60
    for i in range(steps):
        a0 = head - trail * (i + 1) / steps
        a1 = head - trail * i / steps
        al = int(230 * (1 - i / steps) ** 1.5)
        hc.line([(EX + ORB * math.cos(a0), EY + ORB * math.sin(a0)), (EX + ORB * math.cos(a1), EY + ORB * math.sin(a1))],
                fill=(255, 226, 140, al), width=7 * (1 - i / steps) + 2)
    hx, hy = EX + ORB * math.cos(head), EY + ORB * math.sin(head)
    hc.circle(hx, hy, 13, fill=(255, 250, 225, 255))
    comp(img, glow(hc.down(), radius=16, strength=0.9), 1 - 0.7 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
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
        val = f'{N:.1f} laps' if t >= T_STOP else f'{n:.1f} laps'
        dd.rounded_rectangle([250, 1322, 830, 1440], radius=40, fill=(4, 6, 18, 215))
        dd.text((W / 2 + 4, 1385), val, font=font(BLACK, 84), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1381), val, font=font(BLACK, 84), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=37)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=98, bpm1=152, key=2, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=2, vol=0.15, pan=0.4 if vv < 3 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=2)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=31)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
