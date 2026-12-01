"""v6 FACT 038 All Earth's water: how much is fresh? 13 s, no teaser (even number).
"Tempting wrong answer" fact (most people guess far more). Committed by #037's teaser.
Source: USGS Water Science School, "How Much Water is There on Earth?" (table "One estimate of global water distribution",
from Shiklomanov in Gleick (ed.), Water in Crisis, 1993): all water 1,386,000,000 km3; oceans, seas & bays
1,338,000,000 km3 = 96.54%; saline groundwater 12,870,000 km3 = 0.93%; saline lakes 85,400 km3 (USGS FAQ "How much natural
water is there?"). Fresh = 1,386,000,000 - 1,350,955,400 = 35,044,600 km3 = 2.53% -> "about 2.5%".
USGS: "Of total freshwater, over 68 percent is locked up in ice and glaciers" (table: 68.7%).
Hero: all Earth's water poured into 100 glasses; glasses turn salty one by one until 2.5 fresh glasses are left.
Milestones: 50 glasses left, 10 glasses left."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from lib import *
from lib2 import big_text
from brand2 import *

DUR, T_STOP, T_TWIST = 13.0, 9.6, 11.0
TOTAL = 1_386_000_000
SALINE = 1_338_000_000 + 12_870_000 + 85_400
FRESH_PCT = (TOTAL - SALINE) / TOTAL * 100
assert TOTAL - SALINE == 35_044_600 and round(FRESH_PCT, 2) == 2.53 and round(FRESH_PCT, 1) == 2.5
assert round(1_338_000_000 / TOTAL * 100, 2) == 96.54
F = 2.5                                   # shown value (rounded as on screen)

# the counter: fresh glasses left, 100 -> 2.5
KEYS = [(0, 100.0), (1.4, 88.0), (3.2, 52.0), (4.1, 48.0), (5.8, 11.0), (6.8, 9.0), (8.7, 4.0), (9.6, F)]
_P = PchipInterpolator([k[0] for k in KEYS], [k[1] for k in KEYS])


def fresh(t):
    return float(_P(min(max(t, 0.0), T_STOP)))


def t_at(v):
    lo, hi = 0.0, T_STOP
    for _ in range(40):
        md = (lo + hi) / 2
        lo, hi = (lo, md) if fresh(md) <= v else (md, hi)
    return hi


MILESTONES = [(50, t_at(50), ['50 glasses left', 'half is already salty']),
              (10, t_at(10), ['10 glasses left', 'still too many'])]
BR = Brand2(38, ["All Earth's water:", 'how much is fresh?'], "All Earth's water: how much is fresh?",
            [('A', '2.5%'), ('B', '10%'), ('C', '25%')],
            [('About 2.5%', BLACK, 92, GOLD), ('96.5% is ocean, ~1% salty ground water (USGS)', BOLD, 34, WHITE)],
            [('And over two-thirds of it', BOLD, 46, WHITE), ('is frozen in ice (USGS)', BLACK, 68, GOLD)], T_STOP, T_TWIST, DUR,
            sub='Wait for the last fresh glass', cta='Comment your letter', q_size=84)
RESULT = {'A': 'win', 'B': 'out', 'C': 'out'}

COLS, ROWS = 10, 10
GW, GH, GX, GY = 62, 46, 82, 58           # glass size and pitch
X0 = (W - (COLS - 1) * GX) / 2
Y0 = 770


def background():
    ys = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((4, 12, 20)), np.array((6, 30, 44))
    arr = np.broadcast_to(top * (1 - ys) + bot * ys, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(np.ascontiguousarray(arr), 'RGB').convert('RGBA')
    return img


BG_IMG = background()
SALT, FRESHC = (40, 84, 104, 255), (150, 225, 255, 255)
_sm = font(SEMI, 26)


def glass(c, x, y, col, part=1.0):
    """Tapered glass with centre-top at (x, y); part = fill fraction (for the half glass)."""
    w0, w1 = GW / 2, GW / 2 * 0.78
    c.polygon([(x - w0, y), (x + w0, y), (x + w1, y + GH), (x - w1, y + GH)], fill=(90, 110, 130, 90))
    if part > 0:
        top = y + 6 + (GH - 8) * (1 - part)
        k = (top - y) / GH
        wt = w0 + (w1 - w0) * k
        c.polygon([(x - wt + 3, top), (x + wt - 3, top), (x + w1 - 3, y + GH - 2), (x - w1 + 3, y + GH - 2)], fill=col)


def frame_core(t):
    f = F if t >= T_STOP else fresh(t)
    img = BG_IMG.copy()
    base, hero = Canvas(), Canvas()
    for i in range(COLS * ROWS):
        r, cc = divmod(i, COLS)
        x, y = X0 + cc * GX, Y0 + r * GY
        if i + 1 <= int(f):
            glass(hero, x, y, FRESHC)
        elif i < f:
            glass(base, x, y, SALT)
            glass(hero, x, y, FRESHC, f - i)       # the last, part-fresh glass
        else:
            glass(base, x, y, SALT)
    img.alpha_composite(base.down())
    comp(img, glow(hero.down(), radius=14, strength=0.7), 1 - 0.6 * ease_io(ramp(t, T_TWIST - 0.1, T_TWIST + 0.3)))
    wa = ease_io(ramp(t, HOOK_END + 0.1, HOOK_END + 0.4)) * (1 - ease_io(ramp(t, T_STOP - 0.3, T_STOP)))
    if wa > 0.02:
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2, Y0 - 34), "each glass = 1% of all Earth's water", font=_sm, fill=(170, 200, 215), anchor='mm')
        comp(img, lay, wa)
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
        val = f'{f:.1f}% fresh'
        dd.rounded_rectangle([220, 1338, 860, 1440], radius=40, fill=(4, 12, 20, 215))
        dd.text((W / 2 + 4, 1393), val, font=font(BLACK, 80), fill=(0, 0, 0, 150), anchor='mm')
        dd.text((W / 2, 1389), val, font=font(BLACK, 80), fill=GOLD if t >= T_STOP else WHITE, anchor='mm')
        comp(img, lay, ca)
    return BR.overlay(img, t, RESULT)


render_frame = looped(frame_core, DUR, xf=0.5)


def music(mu):
    from brand import drum_track, ding, drop_hit
    lvl = lambda tt: (100 - fresh(tt)) / (100 - F)
    mu.bed(0, T_STOP, cutoff=lambda tt: 0.05 + 0.06 * lvl(tt), vol=lambda tt: (0.015 + 0.04 * lvl(tt)) * clamp(tt / 0.05), seed=38)
    drum_track(mu, T_STOP - 0.32, lvl, bpm0=96, bpm1=150, key=0, roll=1.4)
    for vv, tp, _ in MILESTONES:
        ding(mu, tp, key=0, vol=0.15, pan=0.4 if vv > 20 else -0.4)
    mu.silence(T_STOP - 0.32, T_STOP)
    drop_hit(mu, T_STOP, key=0)
    mu.bed(T_STOP + 0.4, DUR, cutoff=lambda tt: 0.02, vol=lambda tt: 0.01, seed=27)
    mu.bell(T_TWIST, 659.25, 0.16, -0.3); mu.bell(T_TWIST + 0.1, 987.77, 0.16, 0.3)


if __name__ == '__main__':
    main(render_frame, DUR, music, sys.argv)
