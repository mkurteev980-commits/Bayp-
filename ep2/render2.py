import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Episode 2: 'Снеговик' in the Storozhka art style. usage: render2.py still t.. | scene i"""
import sys, os, math, random, subprocess
sys.path.insert(0, REPO + '/tools')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import render as R          # subtitle / timer / snow / vignette helpers from the pelmen remake
import chars as C

W, H, FPS = 720, 1280, 30
ROOT = REPO + '/ep2'
clamp, ease, seg, lerp = R.clamp, R.ease, R.seg, R.lerp
Wt, Rd, P, B = R.Wt, R.R, R.P, R.B
TOP, MID, LOW, FIN = 372, 888, 998, 1080

BG = {k: cv2.imread(f'{ROOT}/{k}.png') for k in ('ext_lit', 'ext_dark', 'bed_room')}
BGS = 2160 / 540  # bg pixels per bg unit


def cam_img(key, cx, cy, z, blur=0):
    """crop of a 540x960-unit background, centred on (cx,cy) with zoom z (z=1 -> full frame)."""
    k = (W / 540) * z           # screen px per bg unit
    s = k / BGS                  # screen px per bg pixel
    M = np.float32([[s, 0, W / 2 - cx * BGS * s], [0, s, H / 2 - cy * BGS * s]])
    img = cv2.warpAffine(BG[key], M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_REPLICATE)
    if blur:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    return img, k


_bgc = {}
def bg_cached(key, cx, cy, z, blur=0):
    kk = (key, cx, cy, z, blur)
    if kk not in _bgc:
        _bgc[kk] = cam_img(key, cx, cy, z, blur)
    img, k = _bgc[kk]
    return img.copy(), k


def place(img, svg, vb_w, vb_h, fx, fy, h_units, k, cam, anchor_y=1.0):
    """put an svg whose viewBox is vb_w x vb_h so that its bottom-centre is at bg point (fx,fy),
    total viewBox height h_units bg units."""
    cx, cy = cam
    hpx = h_units * k
    wpx = hpx * vb_w / vb_h
    wq = max(8, int(round(wpx / 4) * 4))
    spr = C.raster(svg, wq)
    sx = (fx - cx) * k + W / 2
    sy = (fy - cy) * k + H / 2
    C.blit(img, spr, sx - spr.shape[1] / 2, sy - spr.shape[0] * anchor_y)


def put_screen(img, svg, width, cx, top):
    spr = C.raster(svg, int(width))
    C.blit(img, spr, cx - spr.shape[1] / 2, top)


def talk(t, on=True, speed=13):
    if not on: return 0.0
    v = 0.5 + 0.5 * math.sin(t * speed) * math.sin(t * speed * .37 + 1)
    return clamp(v * 1.3)

def blink(t, seed=0):
    return 1 if (t + seed * 1.37) % 3.1 < 0.12 else 0

def speaking(t, spans):
    return any(a <= t < b for a, b in spans)


# ------------------------------------------------------------------ script
SUBS = [
    (0.0, [Wt('БАБКА ЛЕПИТ')], MID),
    (1.18, [Wt('ИЗ МЕНЯ '), Rd('СНЕГОВИКА.')], MID),
    (2.69, [Wt('СНЕГ — ПО ПОЯС.')], MID),
    (4.15, [Wt('ПО ГРУДЬ.')], MID),
    (5.11, [Wt('МОРКОВКУ — В '), Rd('ЗУБЫ.')], MID),
    (6.63, [Wt('ВЕДРО — ПРЯМО НА ШАПКУ.')], MID),
    (8.58, [Wt('ПУГОВКИ — УГОЛЬКИ.')], MID),
    (10.1, [P('СТОЙ, МИШЕНЬКА.')], MID),
    (11.86, [P('ДО РАССВЕТА')], MID),
    (12.95, [P('ТЫ — '), Rd('СНЕГОВИК.')], MID),
    (14.6, [Wt('ВО ДВОРЕ — ДВА СНЕГОВИКА.')], LOW),
    (16.9, [Rd('ТРЕТИЙ'), Wt(' — Я.')], LOW),
    (18.31, [Wt('НА СВЯТКИ ПО ЛЕСУ')], MID),
    (19.96, [Wt('ХОДИТ '), Rd('СТУЖА.')], MID),
    (21.28, [Wt('ВЫСОКАЯ. ИЗ ИНЕЯ.')], MID),
    (23.31, [Wt('ПАЛЬЦЫ — '), Rd('СОСУЛЬКИ.')], MID),
    (24.92, [Wt('ЗАБИРАЕТ '), Rd('ТЁПЛЫХ.')], MID),
    (26.44, [Wt('СНЕГОВИКОВ НЕ ТРОГАЕТ.')], MID),
    (28.01, [Wt('ОНИ — '), Rd('ХОЛОДНЫЕ.')], MID),
    (29.49, [Wt('А Я ПОКА —')], LOW),
    (30.32, [Rd('ТЁПЛЫЙ.')], LOW),
    (31.17, [P('НЕ ДЫШИ ПАРОМ.')], MID),
    (32.41, [P('НЕ '), Rd('МОРГАЙ.')], MID),
    (33.47, [P('ПОЗОВУ В ДОМ —')], MID),
    (34.48, [P('НЕ '), Rd('ИДИ.')], MID),
    (35.3, [P('Я ДО УТРА НЕ ВЫЙДУ.')], MID),
    (36.8, [Wt('БАБКА — В ИЗБУ.')], MID),
    (38.79, [Wt('СВЕТ '), Rd('ГАСНЕТ.')], MID),
    (40.06, [Wt('НОЧЬ. МОРОЗ.')], LOW),
    (41.94, [Wt('Я '), Rd('НЕ ДЫШУ.')], LOW),
    (42.96, [Wt('СНЕГОВИК СЛЕВА…')], MID),
    (44.47, [Rd('МОРГНУЛ.')], MID),
    (45.35, [Wt('СКРИП СНЕГА.')], MID),
    (46.59, [Wt('У ЗАБОРА — '), Rd('ВЫСОКАЯ.')], MID),
    (48.27, [Wt('НЮХАЕТ СНЕГОВИКОВ.')], MID),
    (49.73, [Wt('ЛЕВОГО — '), Rd('УНОСИТ.')], MID),
    (51.33, [Wt('СКРИПИТ ДВЕРЬ.')], MID),
    (52.57, [Wt('НА КРЫЛЬЦЕ — '), Rd('БАБКА.')], MID),
    (54.2, [P('МИШЕНЬКА… ИДИ В ДОМ.')], MID),
    (56.41, [Rd('ЗАМЁРЗНЕШЬ.')], MID),
    (57.67, [Wt('А В ИЗБЕ — ХРАП.')], LOW),
    (59.31, [Wt('БАБКА '), Rd('СПИТ.')], LOW),
    (60.56, [Wt('ПОЙТИ В '), Rd('ДОМ?')], FIN),
    (61.47, [Wt('ИЛИ СТОЯТЬ')], FIN),
    (62.06, [Rd('СНЕГОВИКОМ?')], FIN),
    (62.95, [Rd('РЕШАЙ.')], FIN),
]
DUR = 65.4
R.SUBS = SUBS

def timer_text(t):
    if t >= 39.98: return '03:00:%02d' % min(59, int(t - 39.98))
    return '23:46' if t < 14.6 else '23:47' if t < 26.44 else '23:48' if t < 36.8 else '23:49'
R.timer_text = timer_text


def draw_sub_fit(img, t):
    cur = None
    for st, parts, y in SUBS:
        if t >= st: cur = (st, parts, y)
    if not cur: return
    st, parts, y = cur
    pil = R.text_img(parts, 56 if y != FIN else 50)
    fit = min(1.0, 670 / max(1, pil.width - 40))
    sc = (0.88 + 0.12 * ease((t - st) / 0.1)) * fit
    R.paste(img, pil, W / 2, y, sc)
R.draw_sub = draw_sub_fit

BABKA_TALK = [(8.2, 11.4), (30.0, 36.9)]
CREEPY_TALK = [(58.0, 61.4)]

TEMA = dict(x=300, y=880, h=300)       # snowman Tema (viewBox 320x600)
BABKA = dict(x=185, y=875, h=290)      # grandma full figure (viewBox 400x680)
SNOWMEN = [(420, 664, 88, 2)]
NEIGH = dict(x=92, y=872, h=150)


def yard(img, k, cam, t, tema=None, babka=None, stuzha=None, snowmen=True, creepy_porch=False, neigh={}):
    if snowmen:
        for (x, y, h, sd) in sorted(SNOWMEN, key=lambda a: a[1]):
            place(img, C.snowman_svg(sd), 220, 340, x, y, h, k, cam)
    if neigh is not None:
        place(img, C.snowman_svg(1, **neigh), 220, 340, NEIGH['x'], NEIGH['y'], NEIGH['h'], k, cam)
    if creepy_porch:
        place(img, C.zina_svg(smile=True), 400, 680, 300, 640, 120, k, cam)
    items = []
    if babka: items.append((babka.get('y', BABKA['y']), 'b', babka))
    if tema: items.append((TEMA['y'], 't', tema))
    if stuzha: items.append((stuzha['y'], 's', stuzha))
    for _, kind, d in sorted(items, key=lambda a: a[0]):
        if kind == 'b':
            svg = C.zina_svg(arm_r=d.get('arm_r', 0), arm_l=d.get('arm_l', 0), mouth=d.get('mouth', 0),
                              blink=d.get('blink', 0), look=d.get('look', 0), ln_l=d.get('ln_l', 150), crop=(-100, -200, 600, 880))
            place(img, svg, 600, 880, d.get('x', BABKA['x']), d.get('y', BABKA['y']) + math.sin(t * 2.1) * 1.2, d.get('h', BABKA['h']) * 880 / 680 * (1 + .006 * math.sin(t * 2.1)), k, cam)
        elif kind == 't':
            svg = C.misha_snowman_svg(**d)
            place(img, svg, 320, 640, TEMA['x'], TEMA['y'], TEMA['h'], k, cam)
        else:
            svg = C.stuzha_svg(jaw=d.get('jaw', 0), reach=d.get('reach', 0), tilt=d.get('tilt', 0), lean=d.get('lean', 0), blink=d.get('blink', 0))
            place(img, svg, 460, 1020, d['x'], d['y'], d['h'], k, cam)


# ------------------------------------------------------------------ scenes
# geometry helpers for the hook (world units)
def zina_pt(px, py, bk=BABKA):
    u = bk['h'] / 680
    return bk['x'] - 200 * u + px * u, bk['y'] - 680 * u + py * u

def misha_pt(px, py):
    su = (TEMA['h'] / 2) / 320
    hh = 600 * su
    return TEMA['x'] - 160 * su + px * su, TEMA['y'] - hh + (py + 40) * su

SHOULDER = zina_pt(295, 280)
REST = (SHOULDER[0] + 4, SHOULDER[1] + 150 * BABKA['h'] / 680)
APRON = zina_pt(230, 430)

def reach_to(pt):
    """arm_l angle (deg) and svg length so that the hand lands on world point pt."""
    u = BABKA['h'] / 680
    dx, dy = pt[0] - SHOULDER[0], pt[1] - SHOULDER[1]
    ang = math.degrees(math.atan2(dx, dy))
    ln = max(60, math.hypot(dx, dy) / u - 8)
    return ang, ln

def lerp2(a, b, k): return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))

def path_hand(t, keys):
    """keys: list of (time, point); piecewise eased."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
        if t <= t1: return lerp2(p0, p1, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]

MOUTH = misha_pt(165, 205)
HEADTOP = misha_pt(160, 70)
ABOVE = misha_pt(160, -70)
BTN = [misha_pt(160, y) for y in (300, 340, 440, 490)]


def s1(t):  # hook: grandma builds the snowman with her hands
    cam = (250, 735)
    img, k = bg_cached('ext_lit', *cam, 2.1)
    snow = seg(t, 0.2, 2.6) * 0.55 + seg(t, 2.6, 4.0) * 0.45
    held = None
    nb = 0
    if t < 4.1:   # shovelling snow onto him
        sw = math.sin(t * 9)
        hand = (REST[0] + 40 + sw * 25, REST[1] - 40 - abs(sw) * 30)
    elif t < 5.4:  # carrot from the apron pocket into his teeth
        hand = path_hand(t, [(4.1, REST), (4.4, APRON), (4.95, MOUTH), (5.15, MOUTH), (5.4, REST)])
        if 4.4 <= t < 5.0: held = 'carrot'
    elif t < 6.9:  # bucket: lift high, lower onto head
        hand = path_hand(t, [(5.4, REST), (5.7, (ABOVE[0] - 40, ABOVE[1] - 20)), (6.15, ABOVE), (6.4, HEADTOP), (6.6, HEADTOP), (6.9, REST)])
        if 5.55 <= t < 6.4: held = 'bucket'
    elif t < 8.2:  # press four coal buttons one by one
        keys = [(6.9, REST)]
        for i, bp in enumerate(BTN):
            t0 = 7.0 + i * 0.27
            keys += [(t0, (bp[0] - 18, bp[1] - 6)), (t0 + 0.12, bp)]
        keys += [(8.2, REST)]
        hand = path_hand(t, keys)
        for i in range(4):
            if t >= 7.12 + i * 0.27: nb = i + 1
        if t < 8.0 and nb < 4: held = 'coal'
    else:
        hand = REST
    arm_l, ln = reach_to(hand)
    tema = dict(snow=snow, bucket=t >= 6.4, carrot=t >= 4.97, buttons=nb, arms_up=(1 - seg(t, 0, 1.5)) * .6,
                blink=blink(t, 1), look=(-0.6, 0) if 4.1 < t < 8 else (0.6, 0), mouth='o' if t < 1.2 else 'flat')
    if t >= 7.0 and t < 8.2 and snow >= 1:
        tema['buttons'] = nb
    bk = dict(arm_r=-30 + math.sin(t * 9) * 20 if t < 4.1 else 8 + math.sin(t * 3) * 6, arm_l=arm_l, ln_l=ln,
              blink=blink(t), look=1)
    yard(img, k, cam, t, tema=tema, babka=bk)
    # held object follows the hand
    if held:
        hx, hy = hand
        if held == 'carrot':
            place(img, C.carrot_svg(), 88, 28, hx + 14, hy + 6, 9, k, cam)
        elif held == 'bucket':
            place(img, C.bucket_svg(), 160, 120, hx + 4, hy + 22, 50, k, cam)
        else:
            place(img, C.coal_svg(), 28, 28, hx, hy + 5, 9, k, cam)
    # flying snow lumps
    for i in range(6):
        st0 = 0.3 + i * 0.6; age = t - st0
        if 0 < age < 0.5 and t < 4.0:
            x = lerp(300, 420, age / .5); y = 640 - math.sin(age / .5 * math.pi) * 160 + age * 300
            cv2.circle(img, (int(x), int(y)), 14, (252, 248, 244), -1, cv2.LINE_AA)
            cv2.circle(img, (int(x), int(y)), 14, (32, 36, 43), 3, cv2.LINE_AA)
    return img, 0.95


RULE_T = [30.0, 31.7, 33.2]

def babka_bust(t, fingers=0, creepy=False, point=False):
    img, _ = bg_cached('ext_dark' if creepy else 'ext_lit', 300, 560, 2.2, 8)
    sway = math.sin(t * 2.2) * 5
    on = speaking(t, CREEPY_TALK if creepy else BABKA_TALK)
    hdy, hrot = 0, 0
    if fingers:
        t0 = max([r for r in RULE_T if r <= t] or [t - 1]) if not point else 8.2
        pop = ease((t - t0) / 0.18)
        hdy = (1 - pop) * 160 + math.sin((t - t0) * 30) * 6 * math.exp(-(t - t0) * 6)
        hrot = math.sin(t * 9) * 9 * (1 if on else 0.3)
    svg = C.zina_svg(crop=(60, 40, 280, 500), mouth=voice_mouth(creepy) if on else 0, blink=0 if creepy else blink(t, 2),
                      look=0 if creepy else math.sin(t * .7) * .5, smile=not on, creepy=False,
                      jaw=talk(t, on, 9) if creepy else 0, fingers=fingers,
                      hand_dy=hdy, hand_rot=hrot)
    put_screen(img, svg, 700, W / 2 + sway, 250)
    return img


def s2(t): return babka_bust(t, fingers=1 if t < 9.4 else 0, point=True), 0.95


def tema_close(t, night=False, frost=0.0, mouth='flat', cheeks=False, look=None):
    img, _ = bg_cached('ext_dark' if night else 'ext_lit', 300, 640, 2.4, 9)
    lk = look or (math.sin(t * 1.4) * .6, 0)
    shiver = math.sin(t * 40) * 3 * frost
    svg = C.misha_snowman_svg(snow=1, blink=blink(t, 3), look=lk, mouth=mouth, frost=frost, cheeks=cheeks,
                             crop=(10, -50, 300, 520))
    put_screen(img, svg, 740, W / 2 + shiver, 120)
    return img


def s3(t): return tema_close(t), 1.0


def s4(t):  # wide establishing: night yard
    z = lerp(1.0, 1.06, (t - 14.6) / 3.4)
    cam = (270, 480 + (1 - z) * 0)
    img, k = cam_img('ext_lit', 270, 480, z)
    yard(img, k, cam, t, tema=dict(snow=1, blink=blink(t, 1)), babka=None)
    # distant silhouette of Stuzha at the forest edge
    a = seg(t, 16.0, 16.8)
    if a > 0:
        place(img, C.stuzha_svg(), 460, 1020, 470, 560, 120, k, cam)
    return img, 0.8


def s5(t):  # Stuzha close-up, slow tilt down to the icicle fingers
    img, _ = bg_cached('ext_dark', 120, 520, 2.0, 9)
    k = seg(t, 19.4, 20.3) * (1 - seg(t, 21.2, 21.9))
    jaw = 0.15 + 0.5 * abs(math.sin(t * 3)) if t > 21.4 else 0.15
    svg = C.stuzha_svg(jaw=jaw, blink=blink(t, 5), tilt=math.sin(t * .8) * 4, reach=.2)
    put_screen(img, svg, 860, W / 2, 90 - k * 520)
    return img, 0.9


def s6(t):  # Stuzha sniffs a snowman, turns away
    cam = (200, 640)
    img, k = bg_cached('ext_dark', *cam, 1.8)
    lt = t - 23.0
    x = lerp(60, 140, seg(lt, 0, 2.0))
    lean = -10 * seg(lt, 1.2, 2.0) * (1 - seg(lt, 3.0, 3.6))
    place(img, C.snowman_svg(3), 220, 340, 175, 740, 120, k, cam)
    place(img, C.stuzha_svg(jaw=.2, lean=lean, tilt=lean), 460, 1020, x, 770, 380, k, cam)
    return img, 0.8


def s7(t): return tema_close(t, cheeks=False, mouth='wobble' if t > 28.2 else 'flat'), 1.0


def s8(t):
    f = 1 if t < 31.7 else 2 if t < 33.2 else 3
    return babka_bust(t, fingers=f), 0.95


def s9(t):  # grandma goes into the house, light goes out
    lt = t - 37.0
    cam = (270, 620)
    img, k = cam_img('ext_lit' if t < 38.8 else 'ext_dark', *cam, 1.25)
    kk = seg(lt, 0, 1.6)
    bk = dict(x=lerp(185, 349, kk), y=lerp(875, 646, kk) - abs(math.sin(t * 8)) * 3, h=lerp(290, 120, kk), blink=0, look=0,
              arm_r=math.sin(t * 8) * 14, arm_l=-math.sin(t * 8) * 14)
    yard(img, k, cam, t, tema=dict(snow=1, blink=blink(t, 1), look=(-.3, -.4)), babka=bk if lt < 1.65 else None)
    return img, 0.85


def s10(t):
    fr = seg(t, 40.5, 41.5)
    return tema_close(t, night=True, frost=fr, mouth='puff' if t > 42 else 'wobble', cheeks=t > 42,
                      look=(math.sin(t * 7) * .3, 0)), 0.8


def s11(t):  # the snowman on the left blinks
    lt = t - 44.0
    cam = (130, 790)
    img, k = cam_img('ext_dark', *cam, 2.9 + lt * 0.1)
    look = -1 if lt < 1.5 else 1
    bl = 1 if 1.6 < lt < 1.78 or 2.6 < lt < 2.72 else 0
    alive = lt > 1.45
    yard(img, k, cam, t, tema=dict(snow=1, look=(-1, 0), mouth='puff', cheeks=True, frost=1), snowmen=False,
         neigh=dict(alive=alive, blink=bl, look=look))
    return img, 0.72


def s12(t):  # Stuzha walks along the fence
    lt = t - 47.5
    cam = (250, 640)
    img, k = cam_img('ext_dark', *cam, 1.3 + lt * 0.02)
    x = lerp(-60, 170, clamp(lt / 3.4))
    ph = lt * 3.2
    yard(img, k, cam, t, tema=dict(snow=1, look=(-.8, 0), mouth='puff', cheeks=True, frost=1),
         stuzha=dict(x=x, y=700 - abs(math.sin(ph)) * 7, h=330, jaw=.15, lean=math.sin(ph) * 3, tilt=math.sin(ph * .5) * 5,
                     reach=.08 + .08 * math.sin(ph)), neigh=dict(alive=True, look=1, blink=blink(t, 4)))
    return img, 0.72


def s13(t):  # sniffs Misha, then grabs the left snowman and drags it away
    lt = t - 51.0
    cam = (200, 735)
    img, k = cam_img('ext_dark', *cam, 1.6)
    ph = lt * 3.4
    if lt < 1.6:
        x = lerp(330, 300, lt / 1.6); reach = .45 * seg(lt, 0, .8); tilt = 14 * seg(lt, 0, .8); lean = -6
    elif lt < 2.4:
        x = lerp(300, 175, ease((lt - 1.6) / .8)); reach = .3; tilt = 6; lean = math.sin(ph) * 3
    elif lt < 2.7:
        x = 175; reach = lerp(.3, .9, (lt - 2.4) / .3); tilt = -8; lean = -4
    else:
        x = lerp(175, -170, clamp((lt - 2.7) / 1.8)); reach = .9; tilt = -6; lean = math.sin(ph) * 4
    grabbed = lt >= 2.6
    nx = (x - 75) if grabbed else NEIGH['x']
    if grabbed:
        nx = min(NEIGH['x'], x - 90)
    # neighbour snowman (scared eyes), dragged when grabbed
    place(img, C.snowman_svg(1, alive=True, look=1 if lt < 1.6 else -1, tilt=(-12 if grabbed else 0)), 220, 340,
          nx, NEIGH['y'] - (14 if grabbed else 0), NEIGH['h'], k, cam)
    sy = 870 - abs(math.sin(ph)) * 6
    items_back = []
    stz = C.stuzha_svg(jaw=.25 + .2 * abs(math.sin(lt * 5)), reach=reach, tilt=tilt, lean=lean)
    place(img, stz, 460, 1020, x, sy, 390, k, cam)
    place(img, C.misha_snowman_svg(snow=1, look=(-1, 0) if lt > 1.6 else (0, -1), mouth='puff', cheeks=True, frost=1,
                                   blink=0), 320, 640, TEMA['x'], TEMA['y'], TEMA['h'], k, cam)
    if 2.4 < lt < 3.0:  # puff of snow at the grab
        a = 1 - abs(lt - 2.7) / .3
        for i in range(10):
            ang = i * .63
            px = (NEIGH['x'] - cam[0]) * k + W / 2 + math.cos(ang) * 60 * a
            py = (NEIGH['y'] - 120 - cam[1]) * k + H / 2 + math.sin(ang) * 40 * a
            cv2.circle(img, (int(px), int(py)), int(8 * a) + 2, (250, 245, 240), -1, cv2.LINE_AA)
    return img, 0.72


def s14(t):  # door creaks: grandma on the porch (looks completely normal)
    lt = t - 55.5
    cam = (320, 640)
    img, k = cam_img('ext_dark', *cam, 1.7 + lt * .05)
    a = seg(lt, 0.2, 0.8)
    if a > 0:
        ov = img.copy()
        x0 = int((320 - cam[0]) * k + W / 2); x1 = int((378 - cam[0]) * k + W / 2)
        y0 = int((520 - cam[1]) * k + H / 2); y1 = int((628 - cam[1]) * k + H / 2)
        cv2.rectangle(ov, (x0, y0), (x1, y1), (120, 200, 255), -1)
        img = cv2.addWeighted(ov, 0.8 * a, img, 1 - 0.8 * a, 0)
    if lt > 1.0:
        wave = math.sin(lt * 5) * 25 if lt > 1.4 else 0
        place(img, C.zina_svg(smile=True, arm_l=60 + wave, blink=0), 400, 680, 349, 646, 128, k, cam)
    yard(img, k, cam, t, tema=dict(snow=1, look=(0, -1), mouth='puff', cheeks=True, frost=1), snowmen=False, neigh=None)
    return img, 0.8


def s15(t): return babka_bust(t, creepy=True), 0.85


def s16(t):  # real grandma asleep
    img, k = cam_img('bed_room', 270, 560, 1.0 + (t - 61.5) * .02)
    snore = abs(math.sin(t * 2.4))
    put_screen(img, C.zina_sleep_svg(snore), 720, W / 2 + 10, 690 - snore * 3)
    f = ImageFont.truetype(R.FONT, 34)
    pil = Image.fromarray(img[:, :, ::-1]); dr = ImageDraw.Draw(pil)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        dr.text((250 + i * 30 + ph * 40, 700 - ph * 120 - i * 10), 'Р', font=f, fill=(255, 255, 255),
                stroke_width=3, stroke_fill=(43, 36, 32))
    return np.array(pil)[:, :, ::-1].copy(), 0.85


_cards = {}
def card(n):
    if n not in _cards:
        if n == 1:
            im, k = cam_img('ext_dark', 320, 620, 1.6)
            place(im, C.zina_svg(smile=True, arm_l=60), 400, 680, 349, 646, 128, k, (320, 620))
        else:
            im, k = cam_img('ext_dark', 280, 700, 1.7)
            place(im, C.stuzha_svg(jaw=.4, reach=.6), 460, 1020, 200, 840, 420, k, (280, 700))
            place(im, C.misha_snowman_svg(snow=1, frost=1, mouth='puff', cheeks=True), 320, 640, 340, 840, 260, k, (280, 700))
        im = R.grade(im, 0.85)
        _cards[n] = cv2.resize(im[100:1180], (272, 340), interpolation=cv2.INTER_AREA)
    return _cards[n]


def s17(t):
    def bg():
        g = np.linspace(0, 1, H)[:, None]
        top = np.array([70, 40, 18]); mid = np.array([48, 24, 10]); bot = np.array([26, 12, 6])
        colr = np.where(g < .5, top + (mid - top) * (g / .5), mid + (bot - mid) * ((g - .5) / .5))
        return np.repeat(colr[:, None, :], W, 1).astype(np.uint8)
    img = R.cached('fin2', bg)
    pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA'); dr = ImageDraw.Draw(pil)
    fsm = ImageFont.truetype(R.FONT, 22)
    for n, x, st0, lab, sub in [(1, 66, 64.5, 'ПОЙТИ\nВ ДОМ', 'бабка зовёт'), (2, 382, 66.0, 'СТОЯТЬ\nСНЕГОВИКОМ', 'правило 3')]:
        if t < st0: continue
        a = ease((t - st0) / 0.2); y = 430 + (1 - a) * 30
        c = Image.fromarray(card(n)[:, :, ::-1]).convert('RGBA')
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 16, fill=int(255 * a))
        pil.paste(c, (x, int(y)), m)
        dr.rounded_rectangle((x, y, x + 272, y + 340), 16, outline=(120, 140, 190, int(255 * a)), width=2)
        bc = (47, 108, 224) if n == 1 else (240, 138, 36)
        dr.ellipse((x - 22, y - 22, x + 22, y + 22), fill=bc, outline=(255, 255, 255), width=3)
        dr.text((x, y), str(n), font=ImageFont.truetype(R.FONT, 26), fill=(255, 255, 255), anchor='mm')
        dr.multiline_text((x + 136, y + 395), lab, font=fsm, fill=(255, 255, 255), anchor='mm', align='center', spacing=4)
        dr.text((x + 136, y + 436), sub, font=ImageFont.truetype(R.FONT, 15), fill=(170, 180, 200), anchor='mm')
    dr.text((W / 2, 360), 'ЧТО МНЕ ДЕЛАТЬ?', font=ImageFont.truetype(R.FONT, 38), fill=(255, 255, 255), anchor='mm')
    if t > 68.0:
        dr.rounded_rectangle((W / 2 - 160, 932, W / 2 + 160, 972), 10, fill=(214, 64, 54))
        dr.text((W / 2, 952), 'Голосуй в комментариях', font=ImageFont.truetype(R.FONT, 20), fill=(255, 255, 255), anchor='mm')
    return np.array(pil)[:, :, 2::-1].copy(), None


SCENES = [(0.0, s1), (8.2, s2), (11.6, s3), (14.6, s4), (18.0, s5), (23.0, s6), (27.0, s7), (30.0, s8),
          (37.0, s9), (40.5, s10), (44.0, s11), (47.5, s12), (51.0, s13), (55.5, s14), (58.0, s15), (61.5, s16), (64.5, s17)]


OLD_ST = [st for st, _ in SCENES] + [69.6]
NEW_ST = [0.0, 10.02, 14.52, 18.23, 21.2, 26.36, 29.41, 31.09, 36.72, 39.98, 42.88, 45.27, 48.19, 51.25, 54.12, 57.59, 60.48, 65.4]

def warp(t):
    for i in range(len(NEW_ST) - 1):
        if t < NEW_ST[i + 1] or i == len(NEW_ST) - 2:
            k = (t - NEW_ST[i]) / (NEW_ST[i + 1] - NEW_ST[i])
            return OLD_ST[i] + k * (OLD_ST[i + 1] - OLD_ST[i])

def _env():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/voice_final.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // FPS; n = len(a) // hop
    r = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    return np.clip(r / (np.percentile(r, 95) + 1e-6), 0, 1)
VENV = _env()
NOW = [0.0]

def voice_mouth(quiet=False):
    i = int(NOW[0] * FPS)
    v = VENV[i] if i < len(VENV) else 0
    return clamp((v - 0.06) * 3.5) if quiet else clamp((v - 0.2) * 1.7)


def push_in(img, t):
    """slow camera push-in over each shot."""
    starts = [st for st, _ in SCENES]
    i = max(j for j, st in enumerate(starts) if t >= st)
    en = starts[i + 1] if i + 1 < len(starts) else DUR
    p = (t - starts[i]) / (en - starts[i])
    z = 1 + 0.04 * p
    M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z)
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)


def frame(t):
    NOW[0] = t
    to = warp(t)
    fn = [f for st, f in SCENES if to >= st][-1]
    img, dark = fn(to)
    if dark is not None:
        img = push_in(img, to)
        img = R.grade(img, dark)
        R.snow(img, t)
        img = cv2.multiply(img, R.VIG, scale=1 / 255)
        R.draw_timer(img, t)
    else:
        R.draw_timer(img, t, final=True)
    R.draw_sub(img, t)
    return img


if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out', exist_ok=True); os.makedirs(f'{ROOT}/fr', exist_ok=True)
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            cv2.imwrite(f'{ROOT}/fr/r_{a}.jpg', frame(float(a)), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        i = int(sys.argv[2])
        st = NEW_ST[i]; en = NEW_ST[i + 1]
        out = f'{ROOT}/out/sc{i:02d}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                              '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fi in range(round(st * FPS), round(en * FPS)):
            p.stdin.write(frame(fi / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0:
            os.replace(out, f'{ROOT}/out/sc{i:02d}.mp4')
