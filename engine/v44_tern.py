"""v6 FACT 044 An Arctic tern: how far does it fly in one year? 13 s, no teaser (even number; teaser test closed after #043).
Committed by #043's teaser. "Tempting wrong answer" arm (most people guess thousands of km, not tens of thousands).
Source: Egevang et al. (2010) "Tracking of Arctic terns Sterna paradisaea reveals longest animal migration", PNAS 107(5):
2078-2081: mean annual round-trip migration 70,900 km (range 59,500-81,600 km), birds < 125 g.
Earth's equatorial circumference 40,075 km (WGS 84 equatorial radius 6,378.137 km x 2 pi = 40,075.0 km).
70,900 / 40,075 = 1.769 -> "1.8 laps of the equator". Milestone 20,000 km = 0.499 laps -> "half a lap".
Hero: a stylised globe with the tern's glowing path spiralling around it; the bird at the tip."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
N = 70900.0
LAP = 2 * math.pi * 6378.137
assert round(LAP) == 40075 and round(N / LAP, 1) == 1.8 and round(20000 / LAP, 1) == 0.5
assert 59500 < N < 81600

KEYS = [(0, 0.0), (1.4, 5200.0), (3.1, 19600.0), (4.0, 20400.0), (5.9, 39700.0), (6.9, 40450.0), (8.7, 64000.0), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(20000, t_at(20000), ['20,000 km', 'half a lap of the Earth']),
              (LAP, t_at(LAP), ['40,075 km', 'one full lap of the equator'])]
BR = Brand2(44, ['An Arctic tern:', 'how far does it fly', 'in one year?'], 'Arctic tern: how far does it fly in one year?',
            [('A', '7,000 km'), ('B', '70,000 km'), ('C', '700,000 km')],
            [('About 70,900 km', BLACK, 86, GOLD), ('average yearly round trip, tracked birds (PNAS 2010)', BOLD, 30, WHITE)],
            [('And the bird weighs', BOLD, 48, WHITE), ('under 125 grams', BLACK, 68, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the bird to land', cta='Comment your letter', q_size=84)
RESULT = {'A': 'out', 'B': 'win', 'C': 'out'}

GX, GY, GR = 540, 960, 225
R0, DR = 285, 30          # path radius at the start, growth per lap


def path_pt(laps):
    a = 2 * math.pi * laps
    r = R0 + DR * laps
    return GX + r * math.cos(a), GY + r * math.sin(a)


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((6, 10, 30)), np.array((20, 40, 74))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    c = Canvas()
    rng = np.random.default_rng(44)
    for _ in range(110):
        c.circle(rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.uniform(1, 2.4), fill=(255, 255, 255, int(rng.uniform(30, 130))))
    c.circle(GX, GY, GR + 10, fill=(60, 120, 200, 50))
    c.circle(GX, GY, GR, fill=(30, 86, 150, 255))
    for blob in ((-70, -60, 95, 70), (60, 40, 80, 110), (-40, 110, 60, 40), (110, -110, 55, 45)):
        x, y, rx, ry = blob
        c.ellipse([GX + x - rx, GY + y - ry, GX + x + rx, GY + y + ry], fill=(70, 140, 96, 255))
    c.ellipse([GX - 120, GY - GR - 6, GX + 120, GY - GR + 60], fill=(240, 246, 252, 255))     # Arctic
    c.ellipse([GX - 150, GY + GR - 70, GX + 150, GY + GR + 6], fill=(240, 246, 252, 255))     # Antarctic
    img.alpha_composite(c.down())
    m = Image.new('L', (W, H), 0)                    # clip land and ice to the globe disc
    ImageDraw.Draw(m).ellipse([GX - GR, GY - GR, GX + GR, GY + GR], fill=255)
    base = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    out = base.copy()
    halo = Canvas()
    halo.circle(GX, GY, GR + 10, fill=(60, 120, 200, 50))
    out.alpha_composite(halo.down())
    stars = Canvas()
    rng = np.random.default_rng(44)
    for _ in range(110):
        stars.circle(rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.uniform(1, 2.4), fill=(255, 255, 255, int(rng.uniform(30, 130))))
    out.alpha_composite(stars.down())
    out.paste(img, (0, 0), m)
    rim = Canvas()
    rim.circle(GX, GY, GR, outline=(170, 210, 250, 200), width=3)
    out.alpha_composite(rim.down())
    return out


BG_IMG = background()


def bird(c, x, y, ang, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def P(px, py):
        return x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s
    c.polygon([P(18, 0), P(-6, -26), P(-2, 0), P(-6, 26)], fill=(255, 255, 255, 255))
    c.polygon([P(-2, -4), P(-20, -10), P(-14, 0), P(-20, 10), P(-2, 4)], fill=(255, 255, 255, 255))
    c.circle(*P(16, 0), 3, fill=(230, 60, 40, 255))


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    laps = shown / LAP
    steps = max(2, int(laps * 160))
    pts = [path_pt(laps * i / steps) for i in range(steps + 1)]
    for i in range(steps):
        al = int(70 + 170 * (i / steps) ** 1.5)
        hc.line([pts[i], pts[i + 1]], fill=(255, 222, 140, al), width=6)
    x, y = pts[-1]
    x2, y2 = path_pt(laps + 0.002)
    bird(hc, x, y, math.atan2(y2 - y, x2 - x), 1.3)
    comp(img, glow(hc.down(), radius=14, strength=0.9), 1 - 0.7 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 50, WHITE), (txt[1], BOLD, 40, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            x0, y0 = (W - sub.width) // 2, 470
            dl.rounded_rectangle([x0 - 18, y0 - 12, x0 + sub.width + 18, y0 + sub.height + 12], radius=22, fill=(8, 8, 18, 190))
            lay.alpha_composite(sub, (x0, y0))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{shown:,.0f} km'
        dd.rounded_rectangle([230, 1330, 850, 1440], radius=40, fill=(4, 6, 18, 225))
        dd.text((W / 2 + 4, 1389), val, font=font(BLACK, 84), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1385), val, font=font(BLACK, 84), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=44)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=100, bpm1=154, key=2, roll=1.4)
    for i, (vv, tp, _) in enumerate(MILESTONES):
        ding(mu, tp, key=2, vol=0.15, pan=0.4 if i == 0 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=2)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=45)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
