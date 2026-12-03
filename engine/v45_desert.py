"""v6 FACT 045 Which is the biggest desert on Earth? 13 s, no teaser (teaser A/B test closed after #043, Analytics 2 Dec).
"Tempting wrong answer" arm (most people say the Sahara).
Sources: Guinness World Records "Largest desert (cold)": a desert is an area with no or very little rainfall; the
Antarctic ice sheet covers ~98% of Antarctica, which is 14 million km2; the Sahara is 9.1 million km2 (same page).
Australia 7,688,287 km2 (Geoscience Australia, "Australia's size compared").
Checks: 14.0 > 9.1 (Antarctica 1.54x the Sahara); 7,688,287 km2 -> 7.7 million.
Hero: an ice continent that grows with the counter (radius ~ sqrt(area)); rings mark Australia's and the Sahara's size."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
N, SAH, AUS = 14.0, 9.1, round(7688287 / 1e6, 1)
assert AUS == 7.7 and N > SAH and round(N / SAH, 2) == 1.54

KEYS = [(0, 0.3), (1.4, 2.0), (3.1, 7.6), (4.0, 7.8), (5.9, 9.0), (6.9, 9.25), (8.7, 13.4), (9.6, N)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def count(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if count(md) >= v else (md, hi)
    return hi


MILESTONES = [(AUS, t_at(AUS), ['7.7 million km²', 'all of Australia']),
              (SAH, t_at(SAH), ['9.1 million km²', 'the whole Sahara'])]
BR = Brand2(45, ['Which is the', 'biggest desert', 'on Earth?'], 'Which is the biggest desert on Earth?',
            [('A', 'Antarctica'), ('B', 'Sahara'), ('C', 'Gobi')],
            [('Antarctica: 14 million km²', BLACK, 70, GOLD), ('desert = almost no rain or snow (Guinness WR)', BOLD, 30, WHITE)],
            [('The biggest desert is', BOLD, 48, WHITE), ('98% covered in ice', BLACK, 68, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the ice to stop', cta='Comment your letter', q_size=90)
RESULT = {'A': 'win', 'B': 'out', 'C': 'out'}

CX, CY, K = 540, 985, 330 / math.sqrt(N)        # radius in px = K * sqrt(area)


def shape(area, n=180):
    r0 = K * math.sqrt(max(area, 0.01))
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        f = 1 + 0.10 * math.sin(2 * a + 0.5) + 0.06 * math.sin(3 * a + 1.3) + 0.035 * math.sin(7 * a + 0.2)
        pen = 0.42 * math.exp(-((math.atan2(math.sin(a - 2.55), math.cos(a - 2.55))) / 0.11) ** 2)   # peninsula
        pts.append((CX + r0 * (f + pen) * math.cos(a), CY + r0 * (f + pen) * 0.86 * math.sin(a)))
    return pts


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((6, 14, 32)), np.array((14, 46, 78))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    c = Canvas()
    for i in range(1, 7):
        c.circle(CX, CY, 120 + 70 * i, outline=(60, 110, 160, 26), width=2)
    img.alpha_composite(c.down())
    return img


BG_IMG = background()


def frame_core(t):
    n = count(t)
    shown = N if t >= T_STOP else n
    img = BG_IMG.copy()
    hc = Canvas()
    hc.polygon(shape(shown), fill=(236, 244, 252, 255))
    hc.polygon(shape(shown * 0.55), fill=(214, 230, 246, 255))
    hc.polygon(shape(shown * 0.18), fill=(196, 218, 240, 255))
    comp(img, glow(hc.down(), radius=16, strength=0.8), 1 - 0.6 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    rc = Canvas()
    for vv, tp, txt in MILESTONES:              # rings left behind as the ice passes them
        k = ease_io(ramp(t, tp - 0.2, tp + 0.2)) * (1 - 0.5 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
        if k > 0.02:
            col = (230, 180, 100) if vv == SAH else (120, 190, 130)
            pts = shape(vv)
            for i in range(0, len(pts), 6):
                rc.line([pts[i], pts[(i + 3) % len(pts)]], fill=col + (int(230 * k),), width=5)
    img.alpha_composite(rc.down())
    dr = ImageDraw.Draw(img)
    for vv, tp, txt in MILESTONES:
        k = ease_io(ramp(t, tp + 0.3, tp + 0.7)) * (1 - ease_io(ramp(t, T_STOP - 0.2, T_STOP)))
        if k > 0.02:
            x, y = max(shape(vv), key=lambda p: p[0])
            col = (230, 180, 100) if vv == SAH else (120, 190, 130)
            lbl = 'Sahara' if vv == SAH else 'Australia'
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((x - 14, y + (26 if vv == SAH else -26)), lbl, font=font(XB, 34), fill=col, anchor='rm',
                                     stroke_width=3, stroke_fill=(10, 20, 40))
            comp(img, lay, k)
    for vv, tp, txt in MILESTONES:
        al = ease_io(ramp(t, tp - 0.2, tp + 0.05)) * (1 - ease_io(ramp(t, tp + 0.9, tp + 1.15)))
        if al > 0.02 and t < T_STOP:
            lb, _ = big_text([(txt[0], XB, 50, WHITE), (txt[1], BOLD, 40, GOLD)], 0)
            sub = lb.crop(lb.getbbox())
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            x0, y0 = (W - sub.width) // 2, 470
            dl.rounded_rectangle([x0 - 18, y0 - 12, x0 + sub.width + 18, y0 + sub.height + 12], radius=22, fill=(8, 8, 18, 200))
            lay.alpha_composite(sub, (x0, y0))
            comp(img, lay, al)
    ca = 1 - ramp(t, T_TWIST - 0.1, T_TWIST + 0.2)
    if ca > 0:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(lay)
        val = f'{shown:.1f} million km²'
        dd.rounded_rectangle([170, 1330, 910, 1440], radius=40, fill=(4, 6, 18, 225))
        dd.text((W / 2 + 4, 1389), val, font=font(BLACK, 66), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1385), val, font=font(BLACK, 66), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: count(tt) / N
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=45)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=96, bpm1=150, key=-2, roll=1.4)
    for i, (vv, tp, _) in enumerate(MILESTONES):
        ding(mu, tp, key=-2, vol=0.15, pan=0.4 if i == 0 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=-2)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=46)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
