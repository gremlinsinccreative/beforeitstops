"""Before It Stops #9 compositor: rendered frames (fr/) -> 1080x1920 text, gauge, rewind. python3 comp9.py [sheet]"""
import cv2, numpy as np, sys, os, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920; FP = 24
P = '/usr/share/fonts/opentype/inter/'
def F(n, s): return ImageFont.truetype(P + n, s)
BK, BD, SB = 'InterDisplay-Black.otf', 'Inter-Bold.otf', 'Inter-SemiBold.otf'
ORANGE = (255, 150, 40); GREEN = (110, 235, 140); YEL = (255, 214, 90); BLUE = (140, 200, 255)
DEEP, SHIN, RISE = 1.06, .30, .12
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def depth(f):  # same curve as scene9.py, metres (positive = under the surface)
    if f < 40: return 0
    if f <= 60: return SHIN * ease((f - 40) / 18)
    if f <= 175: return SHIN + (DEEP - SHIN) * (1 - (1 - (f - 60) / 115) ** 2.2)
    if f <= 255: return DEEP
    if f <= 270: return SHIN
    if f <= 400: return SHIN - (SHIN - RISE) * ease((f - 270) / 130)
    return RISE
# timeline: comp frame -> render frame
MAP = list(range(0, 231))
REW = [int(round(230 - k * 170 / 19)) for k in range(20)]; MAP += REW
C2 = len(MAP); MAP += list(range(260, 470))
END = len(MAP); MAP += [469] * 36
N = len(MAP)
def eo(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def txt(d, xy, s, f, fill=(255, 255, 255), a=255, anchor='mm'):
    d.text((xy[0], xy[1] + 4), s, font=f, fill=(0, 0, 0, int(a * .55)), anchor=anchor, stroke_width=8, stroke_fill=(0, 0, 0, int(a * .35)))
    d.text(xy, s, font=f, fill=(*fill, a), anchor=anchor)
def panel(d, box, a, r=56): d.rounded_rectangle(box, r, fill=(10, 10, 20, int(190 * a)))
def pill(d, cx, cy, s, f, a, fill=(255, 255, 255), bg=(10, 10, 20), h=46, pad=40):
    w = d.textlength(s, font=f); d.rounded_rectangle((cx - w / 2 - pad, cy - h, cx + w / 2 + pad, cy + h), h, fill=(*bg, int(200 * a))); txt(d, (cx, cy), s, f, fill, int(255 * a))
def fade(c, c0, c1, ramp=6): return eo((c - c0) / ramp) * (1 - eo((c - c1 + ramp) / ramp)) if c0 <= c < c1 else 0
def car(d, cx, cy, s, a):
    col = (255, 214, 90, int(255 * a))
    d.rounded_rectangle((cx - 90 * s, cy - 20 * s, cx + 90 * s, cy + 28 * s), int(16 * s), fill=col)
    d.rounded_rectangle((cx - 50 * s, cy - 58 * s, cx + 45 * s, cy - 10 * s), int(18 * s), fill=col)
    for x in (-52, 52): d.ellipse((cx + (x - 22) * s, cy + 8 * s, cx + (x + 22) * s, cy + 52 * s), fill=(20, 20, 30, int(255 * a)), outline=col, width=int(6 * s))
def gauge(d, c, r, a, numbers=True):
    x0, y0, y1 = 70, 640, 1240; dep = depth(r)
    d.rounded_rectangle((x0 - 28, y0 - 70, x0 + 150, y1 + 40), 30, fill=(10, 10, 20, int(170 * a)))
    txt(d, (x0 + 60, y0 - 34), 'DEPTH', F(BD, 30), a=int(255 * a))
    d.rounded_rectangle((x0, y0, x0 + 36, y1), 18, fill=(255, 255, 255, int(40 * a)))
    hgt = (y1 - y0) * dep / 1.75
    if hgt > 2: d.rounded_rectangle((x0, y0, x0 + 36, y0 + hgt), 18, fill=(*ORANGE, int(230 * a)))
    yw = y0 + (y1 - y0) * DEEP / 1.75; d.line((x0 - 6, yw, x0 + 46, yw), fill=(255, 255, 255, int(200 * a)), width=3)
    txt(d, (x0 + 98, yw), 'waist', F(SB, 24), a=int(220 * a))
    if numbers: txt(d, (x0 + 60, y1 + 0), f'{dep * 100:.0f} cm', F(BK, 40), YEL, int(255 * a), 'mb')
def overlay(c):
    r = MAP[c]; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # series label, physics label (always)
    pill(d, W / 2, 96, '#9  ·  Physics simulation', F(BD, 30), .9, h=34, pad=28)
    # hook
    a = fade(c, 0, 62, 5) if c >= 3 else 1
    if c < 62:
        panel(d, (90, 170, 990, 600), a); txt(d, (W / 2, 236), 'You step into quicksand.', F(BD, 46), a=int(255 * a))
        txt(d, (W / 2, 350), 'STRUGGLE', F(BK, 120), ORANGE, int(255 * a)); txt(d, (W / 2, 474), 'or STAY STILL?', F(BK, 96), a=int(255 * a))
        txt(d, (W / 2, 560), 'Pick one before it stops.', F(SB, 36), YEL, int(255 * a))
    # round 1
    if 60 <= c < 231:
        pill(d, W / 2, 240, 'ROUND 1  ·  STRUGGLE', F(BK, 50), fade(c, 60, 231, 6), ORANGE)
        gauge(d, c, r, fade(c, 60, 208, 6))
        a = fade(c, 96, 172, 6)
        if a: panel(d, (130, 1300, 950, 1460), a, 40); txt(d, (W / 2, 1352), 'Every kick turns the sand', F(BD, 46), a=int(255 * a)); txt(d, (W / 2, 1412), 'to liquid. You sink faster.', F(BD, 46), a=int(255 * a))
        a = fade(c, 176, 231, 5)
        if a and c < 204:
            panel(d, (110, 1260, 970, 1480), a, 40); txt(d, (W / 2, 1320), 'IT STOPS AT YOUR WAIST', F(BK, 62), YEL, int(255 * a))
            txt(d, (W / 2, 1400), 'You ≈ 1 g/ml. Quicksand ≈ 2 g/ml.', F(BD, 40), a=int(255 * a)); txt(d, (W / 2, 1450), 'Half of you stays out.', F(SB, 36), a=int(220 * a))
        a = fade(c, 204, 231, 4)
        if a:
            panel(d, (110, 1220, 970, 1490), a, 40); txt(d, (W / 2, 1270), 'But now it packs around your legs.', F(BD, 40), a=int(255 * a))
            txt(d, (W / 2, 1340), 'Pulling one foot out =', F(BD, 46), a=int(255 * a)); car(d, 300, 1425, .8, a); txt(d, (590, 1430), 'lifting a car', F(BK, 60), YEL, int(255 * a))
    # rewind
    if 231 <= c < C2:
        k = c - 231; pill(d, W / 2, 1300, '◀◀  REWIND', F(BK, 70), 1, BLUE)
    # round 2
    if C2 <= c < END:
        j = c - C2
        pill(d, W / 2, 240, 'ROUND 2  ·  STAY STILL', F(BK, 50), fade(j, 0, 152, 6), GREEN)
        gauge(d, c, r, fade(j, 0, 152, 8), numbers=False)
        if 30 <= j < 140:
            a = fade(j, 30, 140, 6); w = d.textlength('TIME-LAPSE', font=F(BD, 30))
            d.rounded_rectangle((W / 2 - w / 2 - 26, 320, W / 2 + w / 2 + 26, 370), 25, fill=(255, 255, 255, int(220 * a))); d.text((W / 2, 345), 'TIME-LAPSE', font=F(BD, 30), fill=(20, 20, 30, int(255 * a)), anchor='mm')
        a = fade(j, 12, 76, 6)
        if a: panel(d, (130, 1300, 950, 1460), a, 40); txt(d, (W / 2, 1352), 'Slow leg wiggles let', F(BD, 46), a=int(255 * a)); txt(d, (W / 2, 1412), 'water back in. Sand loosens.', F(BD, 46), a=int(255 * a))
        a = fade(j, 76, 165, 6)
        if a: panel(d, (130, 1300, 950, 1460), a, 40); txt(d, (W / 2, 1352), 'Wait, and the sand settles.', F(BD, 46), a=int(255 * a)); txt(d, (W / 2, 1412), 'You float back up.', F(BK, 52), GREEN, int(255 * a))
        a = fade(j, 165, 999, 7) if j >= 165 else 0
        if a:
            panel(d, (90, 300, 990, 680), a); txt(d, (W / 2, 390), 'STAY STILL', F(BK, 120), GREEN, int(255 * a)); txt(d, (W / 2, 500), 'wins.', F(BK, 80), a=int(255 * a))
            txt(d, (W / 2, 610), 'Quicksand can’t pull you under.', F(BD, 42), a=int(255 * a))
        a = fade(j, 182, 999, 7) if j >= 182 else 0
        if a: panel(d, (130, 720, 950, 860), a, 40); txt(d, (W / 2, 765), 'The real danger is the tide.', F(BD, 44), YEL, int(255 * a)); txt(d, (W / 2, 820), 'Never cross tidal flats alone.', F(SB, 38), a=int(255 * a))
    if c >= END:
        a = eo((c - END) / 6); panel(d, (90, 300, 990, 680), 1); txt(d, (W / 2, 390), 'STAY STILL', F(BK, 120), GREEN); txt(d, (W / 2, 500), 'wins.', F(BK, 80))
        txt(d, (W / 2, 610), 'Quicksand can’t pull you under.', F(BD, 42))
        panel(d, (110, 720, 970, 940), a, 40); txt(d, (W / 2, 790), 'Which did you pick?', F(BK, 70), a=int(255 * a)); txt(d, (W / 2, 880), 'Comment STRUGGLE or STILL', F(BD, 42), YEL, int(255 * a))
    return lay
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vg = 1 - .28 * np.clip((np.hypot((xx - W / 2) / W * 1.05, (yy - H / 2) / H * 1.1) - .33) / .45, 0, 1) ** 2; vg3 = cv2.merge([vg] * 3)
def frame(c):
    r = MAP[c]; im = cv2.imread(f'fr/f{r:05d}.jpg')
    if im is None and os.environ.get('TEST'):
        import glob; fs = sorted(glob.glob('sb/f*.jpg')); im = cv2.imread(min(fs, key=lambda p: abs(int(p[-9:-4]) - r)))
    u = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    b = cv2.GaussianBlur(u, (0, 0), 1.6); u = cv2.addWeighted(u, 1.35, b, -.35, 0)
    u = (u.astype(np.float32) * vg3)
    if 231 <= c < C2:  # rewind look: cool tint + scanlines
        u = u * [1.15, .95, .8]; u[::4] *= .75
    u = np.clip(u, 0, 255).astype(np.uint8)
    rgb = Image.fromarray(cv2.cvtColor(u, cv2.COLOR_BGR2RGB)).convert('RGBA'); rgb.alpha_composite(overlay(c)); return np.asarray(rgb.convert('RGB'))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        cs = [int(x) for x in sys.argv[2].split(',')]; ims = [Image.fromarray(frame(c)).resize((270, 480)) for c in cs]
        S = Image.new('RGB', (270 * min(6, len(ims)), 480 * ((len(ims) + 5) // 6)))
        for i, im in enumerate(ims): S.paste(im, ((i % 6) * 270, (i // 6) * 480))
        S.save(sys.argv[3]); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FP), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'silent9.mp4'], stdin=subprocess.PIPE)
    for c in range(N): p.stdin.write(frame(c).tobytes())
    p.stdin.close(); p.wait(); print('frames', N, 'seconds', N / FP, 'C2', C2, 'END', END)
