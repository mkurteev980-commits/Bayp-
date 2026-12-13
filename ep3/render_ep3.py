import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""ВАРЕНЬЕ, часть 1. usage: render_ep3.py still t.. | scene i"""
import sys, os, math, subprocess
sys.path.insert(0, REPO + '/ep2'); sys.path.insert(0, REPO + '/tools'); sys.path.insert(0, REPO + '/ep3')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import render2 as r2
import render as R
import chars as C
import art3 as A
import cast3 as K

W, H, FPS = 720, 1280, 30
ROOT = REPO + '/ep3'
clamp, ease, seg, lerp = R.clamp, R.ease, R.seg, R.lerp
Wt, Rd, P, B = R.Wt, R.R, R.P, R.B
TOP, MID, LOW, FIN = 372, 888, 998, 1080
place, put_screen = r2.place, r2.put_screen
for k in ('cellar_lit', 'cellar_dark', 'kitchen'):
    r2.BG[k] = cv2.imread(f'{ROOT}/{k}.png')
cam_img = r2.cam_img

SUBS = [
    (0.32, [Wt('БАБКА ЗАКАТЫВАЕТ')], MID), (1.44, [Wt('МЕНЯ В '), Rd('БАНКУ.')], MID), (2.64, [Wt('С МАЛИНОЙ.')], MID),
    (3.67, [Wt('КРЫШКУ —')], MID), (4.48, [Wt('ПРЯМО НА '), Rd('ГОЛОВУ.')], MID),
    (5.84, [P('СИДИ, МИШЕНЬКА.')], MID), (7.36, [P('ТЕПЕРЬ ТЫ —')], MID), (8.53, [Rd('ВАРЕНЬЕ.')], MID),
    (9.6, [Wt('СТАВИТ В ПОГРЕБ.')], MID), (11.04, [Wt('НА ПОЛКУ, К ОСТАЛЬНЫМ.')], MID), (12.88, [Wt('ОГУРЦЫ.')], MID),
    (13.84, [Wt('ГРИБЫ.')], MID), (14.64, [Wt('КОМПОТ.')], MID), (15.68, [Wt('И '), Rd('Я.')], MID),
    (16.64, [Wt('НА СВЯТКИ В ПОГРЕБ')], MID), (18.0, [Wt('СПУСКАЕТСЯ '), Rd('ПОГРЕБНИЦА.')], MID),
    (20.08, [Wt('СЧИТАЕТ БАНКИ.')], MID), (21.6, [Wt('КТО ТЁПЛЫЙ —')], MID), (22.56, [Wt('ТОГО '), Rd('ОТКРЫВАЕТ.')], MID),
    (23.88, [P('ПО СТЕКЛУ НЕ СТУЧИ.')], MID), (25.44, [P('НЕ ДЫШИ — ЗАПОТЕЕШЬ.')], MID), (27.44, [P('ПОЗОВУ — НЕ '), Rd('ОТВЕЧАЙ.')], MID),
    (29.44, [Wt('ЛЮК ЗАКРЫВАЕТСЯ.')], MID), (30.8, [Rd('ТЕМНО.')], MID),
    (31.76, [Wt('НОЧЬ.')], MID), (32.56, [Wt('СКРИП СТУПЕНЕЙ.')], MID),
    (34.05, [B('РАЗ…')], MID), (35.04, [B('ДВА…')], MID), (35.92, [B('ТРИ…')], MID),
    (36.8, [Rd('ОСТАНОВИЛАСЬ.')], LOW), (37.92, [Wt('У МОЕЙ БАНКИ.')], LOW), (39.2, [Wt('НЮХАЕТ КРЫШКУ.')], LOW),
    (40.66, [B('ТЁПЛЕНЬКИЙ…')], LOW),
    (42.58, [Wt('ОНА ПОДНИМАЕТСЯ ПО ЛЕСТНИЦЕ.')], MID), (44.9, [Wt('ЛЮК '), Rd('СКРИПИТ.')], MID),
    (46.31, [P('НУ ЧТО, МАРФА?')], MID), (47.86, [P('ОБОИХ?')], MID),
    (49.1, [B('СТАРЫЙ СКИС.')], MID), (50.5, [B('МОЛОДОЙ — '), Rd('ЗАВТРА.')], MID),
    (52.5, [Rd('СТУК.')], MID), (53.3, [Wt('ИЗ СОСЕДНЕЙ БАНКИ.')], MID),
    (54.89, [Wt('В КОМПОТЕ — '), Rd('ЛИЦО.')], LOW), (56.9, [Wt('БОРОДА.')], LOW), (57.78, [Wt('ОЧКИ.')], LOW), (58.98, [Rd('ДЕД.')], LOW),
    (59.97, [B('Я Ж ТЕБЕ ГОВОРИЛ —')], LOW), (61.38, [B('НЕ СЛУШАЙ БАБКУ.')], LOW),
    (63.06, [Rd('РАЗБИТЬ БАНКУ?')], FIN), (64.15, [Wt('ИЛИ ЖДАТЬ '), Rd('ДО УТРА?')], FIN), (65.46, [Rd('РЕШАЙ.')], FIN),
]
DUR = 69.5
r2.SUBS = SUBS
NIGHT = 31.76

def timer_text(t):
    if t >= NIGHT:
        sec = int(t - NIGHT); return '03:%02d:%02d' % (sec // 60, sec % 60)
    return '23:57' if t < 16.6 else '23:58' if t < 29.4 else '23:59'
R.timer_text = timer_text


def _env():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/voice7.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // FPS; n = len(a) // hop
    rr = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    return np.clip(rr / (np.percentile(rr, 95) + 1e-6), 0, 1)
ENV = _env()
def vm(t, q=False):
    i = int(t * FPS); v = ENV[i] if i < len(ENV) else 0
    return clamp((v - 0.06) * 3.5) if q else clamp((v - 0.15) * 2.0)
def blink(t, s=0): return 1 if (t + s * 1.37) % 3.1 < 0.12 else 0


# ---- grandma reach helper (world units of a 540x960 background)
def zina_place(img, k, cam, x, y, h, arm_l=0, ln_l=150, arm_r=0, **kw):
    svg = K.nura_svg(arm_l=arm_l, ln_l=ln_l, arm_r=arm_r, crop=(-100, -200, 600, 880), **kw)
    place(img, svg, 600, 880, x, y, h * 880 / 680, k, cam)

def reach(x, y, h, target):
    u = h / 680
    sx, sy = x - 200 * u + 295 * u, y - 680 * u + 280 * u
    dx, dy = target[0] - sx, target[1] - sy
    return math.degrees(math.atan2(dx, dy)), max(60, math.hypot(dx, dy) / u - 8)

def path(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t <= t1:
            k = ease((t - t0) / (t1 - t0)); return (lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k))
    return keys[-1][1]


# ---- S1 hook: kitchen table
JX, JY, JH = 340, 720, 250         # Misha jar bottom-centre & height (kitchen units)
GX, GY, GH = 150, 1010, 560        # grandma
def s1(t):
    cam = (270, 600)
    img, k = cam_img('kitchen', *cam, 1.45)
    jam = seg(t, 0.4, 3.4)
    lid_on = t >= 4.75
    jw = JH * 220 / 320
    top = (JX, JY - JH * 0.96)
    rest = (GX + 60, GY - GH * 0.5)
    ladle_pt = (JX - 30, JY - JH * 1.05)
    if t < 3.5:
        hand = path(t, [(0, rest), (0.35, ladle_pt), (3.3, ladle_pt), (3.5, rest)])
        held = 'ladle' if t < 3.4 else None
    elif t < 5.4:
        hand = path(t, [(3.5, rest), (3.8, (JX - 10, JY - JH * 1.6)), (4.5, (top[0], top[1] - 30)), (4.75, top), (5.0, top), (5.4, rest)])
        held = 'lid' if t < 4.75 else None
    else:
        hand, held = rest, None
    al, ln = reach(GX, GY, GH, hand)
    zina_place(img, k, cam, GX, GY + math.sin(t * 2) * 2, GH, arm_l=al, ln_l=ln, look=1, blink=blink(t))
    look = (0, -1) if 3.6 < t < 5.6 else (-.6, -.3)
    mouth = 'o' if 3.6 < t < 5.0 else 'flat'
    place(img, A.misha_in_jar(look=look, mouth=mouth, jam=jam * 0.85, lid=lid_on, blink=blink(t, 2)), 220, 320, JX, JY, JH, k, cam)
    hx, hy = hand
    if held == 'ladle':
        place(img, A.ladle_svg(), 200, 80, hx + 40, hy + 18, 50, k, cam)
        if 0.4 < t < 3.3:  # jam stream
            sx = int((hx + 60 - cam[0]) * k + W / 2); sy = int((hy + 14 - cam[1]) * k + H / 2)
            ey = int((JY - JH * (0.1 + jam * 0.7) - cam[1]) * k + H / 2)
            cv2.line(img, (sx, sy), (sx + 6, ey), (40, 20, 150), 14, cv2.LINE_AA)
    elif held == 'lid':
        place(img, A.lid_svg(), 160, 40, hx, hy + 10, 30, k, cam)
    return img, 0.95


def zina_bust(t, bgkey, fingers=0, rule_t=None, smile=True):
    img, _ = r2.bg_cached(bgkey, 300, 520, 2.2, 3)
    on = vm(t) > 0.05
    hdy = hrot = 0
    if fingers:
        t0 = max([x for x in rule_t if x <= t] or [t - 1])
        pop = ease((t - t0) / 0.18)
        hdy = (1 - pop) * 160 + math.sin((t - t0) * 30) * 6 * math.exp(-(t - t0) * 6)
        hrot = math.sin(t * 9) * 9
    svg = K.nura_svg(crop=(60, 40, 280, 500), mouth=vm(t), blink=blink(t, 2), look=math.sin(t * .7) * .4,
                     smile=smile and vm(t) < .15, fingers=fingers, hand_dy=hdy, hand_rot=hrot)
    put_screen(img, svg, 700, W / 2 + math.sin(t * 2.2) * 5, 250)
    return img


def s2(t): return zina_bust(t, 'kitchen'), 0.95


# ---- S3 cellar: jar goes on the shelf, camera tours the jars
MJ = (300, 520, 120)   # Misha jar on the middle shelf: x, bottom y, height (cellar units)
CJ = (420, 520, 120)   # compote jar
def jars(img, k, cam, t, misha=None, comp=None):
    place(img, A.compote_jar(**(comp or {})), 220, 320, CJ[0], CJ[1], CJ[2], k, cam)
    if misha is not False:
        place(img, A.misha_in_jar(**(misha or {})), 220, 320, MJ[0], MJ[1], MJ[2], k, cam)

def s3(t):
    keys = [(9.5, (300, 520, 1.15)), (12.6, (300, 520, 1.15)), (12.9, (300, 330, 2.6)), (13.8, (420, 700, 2.6)),
            (14.6, (420, 470, 2.6)), (15.6, (300, 470, 2.6)), (16.6, (300, 470, 2.7))]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            kk = ease((t - t0) / (t1 - t0)); cx, cy, z = (lerp(a[i], b[i], kk) for i in range(3)); break
    else:
        cx, cy, z = keys[-1][1]
    img, k = cam_img('cellar_lit', cx, cy, z)
    placed = t >= 11.2
    jars(img, k, (cx, cy), t, misha=dict(look=(.6, 0), blink=blink(t, 1)) if placed else False)
    if t < 12.6:  # grandma on the left, hand bringing the jar to the shelf
        gx, gy, gh = 180, 960, 470
        tgt = (MJ[0] - 10, MJ[1] - MJ[2] * .5)
        hand = path(t, [(9.5, (150, 650)), (10.6, (tgt[0] - 20, tgt[1] + 20)), (11.2, tgt), (11.6, tgt), (12.4, (150, 650))])
        al, ln = reach(gx, gy, gh, hand)
        zina_place(img, k, (cx, cy), gx, gy, gh, arm_l=al, ln_l=ln, look=1)
        if not placed:
            place(img, A.misha_in_jar(look=(0, -1), mouth='o'), 220, 320, hand[0] + 10, hand[1] + MJ[2] * .5, MJ[2], k, (cx, cy))
    return img, 0.9


# ---- S4 Pogrebnitsa introduction (portrait with candle)
def s4(t):
    img, _ = r2.bg_cached('cellar_dark', 330, 480, 1.6, 3)
    lt = t - 16.55
    point = seg(t, 20.0, 20.4) * (0.6 + 0.4 * math.sin(t * 8)) if t > 20 else 0
    jaw = .7 * seg(t, 22.5, 22.8) if t > 22.4 else .15
    svg = A.pogrebnitsa_svg(jaw=jaw, blink=blink(t, 6), tilt=math.sin(t * .8) * 5 + 6, point=point, crop=(60, 60, 330, 640))
    put_screen(img, svg, 740 + lt * 12, W / 2, 140 - lt * 6)
    # candle glow
    ov = img.copy(); cv2.circle(ov, (170, 1000), 320, (90, 190, 255), -1, cv2.LINE_AA)
    img = cv2.addWeighted(ov, 0.12, img, 0.88, 0)
    return img, 0.75


def s5(t): return zina_bust(t, 'cellar_lit', fingers=1 if t < 25.44 else 2 if t < 27.44 else 3,
                             rule_t=[23.88, 25.44, 27.44], smile=False), 0.9


def s6(t):  # hatch closes, darkness
    lt = t - 29.3
    a = seg(t, 29.9, 30.5)
    lit, k = cam_img('cellar_lit', 200, 380, 1.5)
    dark, _ = cam_img('cellar_dark', 200, 380, 1.5)
    img = cv2.addWeighted(dark, a, lit, 1 - a, 0)
    jars(img, k, (200, 380), t, misha=dict(look=(-.8, -1)))
    d = 0.95 - 0.35 * seg(t, 30.5, 31.5)
    return img, d


def s7(t):  # night: she comes down and counts
    lt = t - 31.65
    cam = (270, 520)
    img, k = cam_img('cellar_dark', *cam, 1.25)
    jars(img, k, cam, t, misha=dict(look=(-1, 0), blink=0), comp=dict())
    if lt < 2.3:    # descending the ladder (from the top)
        x, y, h = 115, lerp(260, 840, ease(lt / 2.3)), 560
    else:            # walking along the shelves, counting
        x, y, h = lerp(115, 250, ease((lt - 2.3) / 2.6)), 860, 560
    cnt = [34.05, 35.04, 35.92]
    point = max([math.exp(-(t - c) * 3) for c in cnt if t >= c] or [0])
    place(img, A.pogrebnitsa_svg(jaw=.2, point=point, tilt=8), 420, 900, x, y - abs(math.sin(lt * 4)) * 5, h, k, cam)
    ov = img.copy()
    cx = int((x - 90 - cam[0]) * k + W / 2); cy = int((y - h * .4 - cam[1]) * k + H / 2)
    cv2.circle(ov, (cx, cy), 260, (90, 190, 255), -1, cv2.LINE_AA)
    img = cv2.addWeighted(ov, 0.14, img, 0.86, 0)
    return img, 0.72


def s8(t):  # she sniffs my lid
    lt = t - 36.75
    img, _ = r2.bg_cached('cellar_dark', 300, 470, 2.6, 3)
    put_screen(img, A.misha_in_jar(look=(0, -1), mouth='puff', cheeks=True, blink=0, fog=.15 * seg(t, 39.6, 40.4)), 560, W / 2, 560)
    sn = abs(math.sin(lt * 7)) if t > 39.1 else 0
    put_screen(img, A.pogrebnitsa_svg(jaw=.25 + (.55 * vm(t, True) if t > 40.6 else 0), sniff=sn, tilt=-18 + lt * 2, crop=(120, 80, 200, 220), candle=False), 760, W / 2 + 20, -160 + 30 * ease(lt / 1.2))
    ov = img.copy(); cv2.circle(ov, (100, 300), 380, (90, 190, 255), -1, cv2.LINE_AA)
    img = cv2.addWeighted(ov, 0.12, img, 0.88, 0)
    return img, 0.75


def s9(t):  # she climbs the ladder; the hatch opens above
    lt = t - 42.45
    cam = (190, 430)
    lit = seg(t, 44.8, 45.4)
    d, k = cam_img('cellar_dark', *cam, 1.3)
    if lit > 0:
        l, _ = cam_img('cellar_lit', *cam, 1.3)
        d = cv2.addWeighted(l, lit, d, 1 - lit, 0)
    img = d
    jars(img, k, cam, t, misha=dict(look=(-1, -1), blink=0, mouth='puff', cheeks=True))
    y = lerp(860, 420, ease(min(lt, 2.6) / 2.6))
    place(img, A.pogrebnitsa_svg(jaw=.1, tilt=4 - 10 * lit), 420, 900, 115, y - abs(math.sin(lt * 4)) * 4, 560, k, cam)
    return img, 0.7 + 0.15 * lit


def s9b(t):  # grandma looks down through the hatch
    img, _ = r2.bg_cached('cellar_lit', 115, 120, 2.0, 3)
    svg = K.nura_svg(crop=(60, 40, 280, 500), mouth=vm(t), blink=0, look=0, smile=False)
    put_screen(img, svg, 640, W / 2, 330)
    ov = img.copy(); cv2.rectangle(ov, (0, 0), (W, 380), (120, 200, 255), -1)
    img = cv2.addWeighted(ov, 0.18, img, 0.82, 0)
    return img, 0.85


def s9c(t):  # "Старый скис. Молодой — завтра"
    img, _ = r2.bg_cached('cellar_lit', 200, 380, 1.8, 3)
    point = seg(t, 49.0, 49.4) * (1 - seg(t, 50.2, 50.5)) + seg(t, 50.5, 50.9) * .5
    tilt = 14 if t < 50.4 else -6
    svg = A.pogrebnitsa_svg(jaw=.15 + .5 * vm(t, True), blink=0, tilt=tilt, point=point, crop=(60, 60, 330, 640))
    put_screen(img, svg, 760, W / 2, 110)
    return img, 0.8


def s10(t):  # knock from the neighbour jar
    cam = (365, 470)
    img, k = cam_img('cellar_dark', *cam, 2.7)
    shake = math.sin(t * 50) * 4 if 52.45 < t < 53.1 else 0
    jars(img, k, cam, t, misha=dict(look=(1, 0), blink=0, mouth='puff', cheeks=True), comp=dict(shake=shake))
    return img, 0.72


def s11(t):  # face in the compote, grandpa whispers
    lt = t - 54.8
    img, _ = r2.bg_cached('cellar_dark', 420, 470, 3.0, 3)
    rev = seg(t, 54.9, 56.7)
    press = seg(t, 56.7, 57.5)
    talk = 'talk' if 59.97 <= t < 62.2 and vm(t, True) > .2 else ('o' if 58.9 < t < 59.9 else 'flat')
    put_screen(img, A.compote_jar(reveal=rev, press=press, mouth=talk, look=(-.8, 0), blink=0), 640 + lt * 8, W / 2, 200 - lt * 3)
    return img, 0.78


_cards = {}
def card(n):
    if n not in _cards:
        im, _ = cam_img('cellar_dark', 400, 470, 2.2, 2)
        if n == 1:
            put_screen(im, A.compote_jar(reveal=1, press=1, mouth='o', look=(-.8, 0)), 900, W / 2, 140)
        else:
            put_screen(im, A.misha_in_jar(look=(1, 0), mouth='puff', cheeks=True, fog=.25), 900, W / 2, 140)
        im = R.grade(im, 0.8)
        _cards[n] = cv2.resize(im[100:1180], (272, 340), interpolation=cv2.INTER_AREA)
    return _cards[n]


def s12(t):
    def bg():
        g = np.linspace(0, 1, H)[:, None]
        top = np.array([72, 26, 44]); mid = np.array([48, 14, 28]); bot = np.array([24, 6, 12])
        colr = np.where(g < .5, top + (mid - top) * (g / .5), mid + (bot - mid) * ((g - .5) / .5))
        return np.repeat(colr[:, None, :], W, 1).astype(np.uint8)
    img = R.cached('fin_ep3', bg)
    pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA'); dr = ImageDraw.Draw(pil)
    fsm = ImageFont.truetype(R.FONT, 22)
    for n, x, lab, sub in [(1, 66, 'РАЗБИТЬ\nБАНКУ', 'нарушить правило'), (2, 382, 'ЖДАТЬ\nДО УТРА', 'слушать бабку')]:
        y = 430
        ci = Image.fromarray(card(n)[:, :, ::-1]).convert('RGBA')
        m = Image.new('L', ci.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ci.width - 1, ci.height - 1), 16, fill=255)
        pil.paste(ci, (x, y), m)
        dr.rounded_rectangle((x, y, x + 272, y + 340), 16, outline=(160, 120, 190), width=2)
        bc = (47, 108, 224) if n == 1 else (240, 138, 36)
        dr.ellipse((x - 22, y - 22, x + 22, y + 22), fill=bc, outline=(255, 255, 255), width=3)
        dr.text((x, y), str(n), font=ImageFont.truetype(R.FONT, 26), fill=(255, 255, 255), anchor='mm')
        dr.multiline_text((x + 136, y + 397), lab, font=fsm, fill=(255, 255, 255), anchor='mm', align='center', spacing=4)
        dr.text((x + 136, y + 440), sub, font=ImageFont.truetype(R.FONT, 15), fill=(190, 170, 210), anchor='mm')
    dr.text((W / 2, 360), 'ЧТО МНЕ ДЕЛАТЬ?', font=ImageFont.truetype(R.FONT, 38), fill=(255, 255, 255), anchor='mm')
    dr.rounded_rectangle((W / 2 - 160, 932, W / 2 + 160, 972), 10, fill=(214, 64, 54))
    dr.text((W / 2, 952), 'Голосуй в комментариях', font=ImageFont.truetype(R.FONT, 20), fill=(255, 255, 255), anchor='mm')
    return np.array(pil)[:, :, 2::-1].copy(), None


SCENES = [(0.0, s1), (5.75, s2), (9.5, s3), (16.55, s4), (23.7, s5), (29.3, s6), (31.65, s7), (36.75, s8),
          (42.45, s9), (46.2, s9b), (48.95, s9c), (52.4, s10), (54.8, s11), (62.9, s12)]
STARTS = [s for s, _ in SCENES] + [DUR]


def push_in(img, t):
    i = max(j for j, st in enumerate(STARTS[:-1]) if t >= st)
    p = (t - STARTS[i]) / (STARTS[i + 1] - STARTS[i])
    M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, 1 + 0.035 * p)
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)


def frame(t):
    fn = [f for st, f in SCENES if t >= st][-1]
    img, dark = fn(t)
    if dark is not None:
        img = push_in(img, t)
        img = R.grade(img, dark)
        if fn in (s1, s2):
            pass
        else:
            R.snow(img, t, 0.25)    # dust motes in the cellar
        img = cv2.multiply(img, R.VIG, scale=1 / 255)
        R.draw_timer(img, t)
    else:
        R.draw_timer(img, t, final=True)
    r2.draw_sub_fit(img, t)
    return img


if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out', exist_ok=True); os.makedirs(f'{ROOT}/fr', exist_ok=True)
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            cv2.imwrite(f'{ROOT}/fr/v_{a}.jpg', frame(float(a)), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        i = int(sys.argv[2]); st, en = STARTS[i], STARTS[i + 1]
        out = f'{ROOT}/out/sc{i:02d}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                             stdin=subprocess.PIPE)
        for fi in range(round(st * FPS), round(en * FPS)):
            p.stdin.write(frame(fi / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0:
            os.replace(out, f'{ROOT}/out/sc{i:02d}.mp4')
