"""v6 FACT 040 2026: how many seconds did you sleep? 13 s, no teaser (even number).
Human-scale arm; committed by #039's teaser (1 Dec) and research-scan 26 Nov (year-recap season). No Spotify name or look.
Premise on screen: 8 hours a night (stated, not claimed as everyone's sleep).
Arithmetic only: 2026 is not a leap year: 365 x 86,400 = 31,536,000 s. Asleep 8/24 of that: 365 x 8 x 3,600 = 10,512,000 s.
Milestones: 1 million s after 1,000,000 / 28,800 = 34.7 nights (by 4 Feb); 5 million after 173.6 nights (by 23 Jun).
Twist: 10,512,000 / 86,400 = 121.7 days = about 4 months of 2026 asleep.
Hero: a year ring of 365 day ticks around a crescent moon; each night lights its tick in moon-blue."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
YEAR_S = 365 * 86_400
NIGHT = 8 * 3_600
N = 365 * NIGHT
assert YEAR_S == 31_536_000 and N == 10_512_000 and N * 3 == YEAR_S
assert round(1_000_000 / NIGHT, 1) == 34.7 and round(5_000_000 / NIGHT, 1) == 173.6
assert 31 + 4 == 35 and 31 + 28 + 31 + 30 + 31 + 23 == 174
assert round(N / 86_400, 1) == 121.7

KEYS = [(0, 0.0), (1.4, 0.3e6), (3.0, 0.95e6), (3.9, 1.05e6), (5.6, 4.9e6), (6.6, 5.1e6), (8.6, 9.0e6), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(1, t_at(1e6), ['1 million seconds', 'by early February']),
              (5, t_at(5e6), ['5 million', 'by late June'])]
BR = Brand2(40, ['2026: how many', 'seconds did', 'you sleep?'], '2026: how many seconds did you sleep?',
            [('A', '10.5 million'), ('B', '1 million'), ('C', '31.5 million')],
            [('About 10.5 million', BLACK, 88, GOLD), ('8 h × 365 nights = 10,512,000 s', BOLD, 34, WHITE)],
            [('That is 122 days:', BOLD, 48, WHITE), ('4 months of 2026 asleep', BLACK, 58, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the year to end', cta='Comment your letter', q_size=88)
RESULT = {'A': 'win', 'B': 'out', 'C': 'out'}

CX, CY, R0, R1 = 540, 1030, 185, 255     # year ring: ticks from R0 to R1


def tick_pts(i, r_in, r_out):
    a = -math.pi / 2 + 2 * math.pi * (i + 0.5) / 365
    return [(CX + r_in * math.cos(a), CY + r_in * math.sin(a)), (CX + r_out * math.cos(a), CY + r_out * math.sin(a))]


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((6, 6, 20)), np.array((16, 14, 40))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    rng = np.random.default_rng(40)
    c = Canvas()
    for _ in range(120):
        x, y = rng.uniform(0, W), rng.uniform(300, 1420)
        if math.hypot(x - CX, y - CY) < R1 + 40:
            continue
        c.circle(x, y, rng.uniform(0.8, 1.8), fill=(220, 225, 255, int(rng.uniform(50, 150))))
    for i in range(365):                      # unlit day ticks
        c.line(tick_pts(i, R0, R1), fill=(70, 74, 110, 255), width=2.2)
    for m in range(12):                       # month gaps marks
        a = -math.pi / 2 + 2 * math.pi * sum([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][:m]) / 365
        c.line([(CX + (R1 + 8) * math.cos(a), CY + (R1 + 8) * math.sin(a)),
                (CX + (R1 + 24) * math.cos(a), CY + (R1 + 24) * math.sin(a))], fill=(150, 155, 190, 200), width=3)
    # crescent moon
    c.circle(CX, CY - 36, 66, fill=(250, 236, 190, 255))
    c.circle(CX + 29, CY - 55, 59, fill=tuple(int(v) for v in (top * 0.35 + bot * 0.65)) + (255,))
    img.alpha_composite(c.down())
    d = ImageDraw.Draw(img)
    d.text((CX, CY + 82), 'at 8 hours a night', font=font(BOLD, 34), fill=(190, 196, 230), anchor='mm')
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    nights = shown / NIGHT
    img = BG_IMG.copy()
    hc = Canvas()
    full = int(nights)
    for i in range(min(full, 365)):
        hc.line(tick_pts(i, R0, R1), fill=(150, 190, 255, 255), width=3)
    if full < 365:
        fr = nights - full
        if fr > 0.02:
            hc.line(tick_pts(full, R0, R0 + (R1 - R0) * fr), fill=(220, 235, 255, 255), width=3.4)
    comp(img, glow(hc.down(), radius=12, strength=0.8), 1 - 0.6 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((CX, CY + 126), f'night {min(365, max(1, math.ceil(nights)))}',
                             font=font(BOLD, 34), fill=(150, 190, 255), anchor='mm')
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
        val = f'{shown / 1e6:.1f} million s'
        dd.rounded_rectangle([170, 1322, 910, 1440], radius=40, fill=(4, 6, 18, 215))
        dd.text((W / 2 + 4, 1385), val, font=font(BLACK, 80), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1381), val, font=font(BLACK, 80), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=40)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=96, bpm1=150, key=0, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=0, vol=0.15, pan=0.4 if vv < 3 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=0)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=41)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
