import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Render the pelmen episode. usage: render.py [still t1 t2 ...] | [scene idx]"""
import sys, math, random, subprocess, os
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import art, world
from art import C

W, H, FPS = 720, 1280, 30
DUR = 58.2
ROOT = REPO

# ------------------------------------------------------------------ helpers

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def lerpv(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))


# audio envelope for lip flaps
def load_env():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/src/audio.m4a', '-ac', '1', '-ar', '16000',
                          '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // FPS
    n = len(a) // hop
    rms = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    rms = rms / (np.percentile(rms, 95) + 1e-6)
    return np.clip(rms, 0, 1)

ENV = load_env()
def mouth_at(t):
    i = int(t * FPS)
    v = ENV[i] if i < len(ENV) else 0
    return clamp((v - 0.25) * 1.6)


def new_surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def to_bgr(surf):
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    return a[:, :, :3].copy()


def to_bgra(surf):
    return np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()


def over(dst, bgra):
    a = bgra[:, :, 3:4].astype(np.uint16)
    dst[:] = ((bgra[:, :, :3].astype(np.uint16) * 255 + dst.astype(np.uint16) * (255 - a)) // 255).astype(np.uint8)
    return dst


# ------------------------------------------------------------------ grade, vignette, snow

def make_lut(dark):
    lift = np.array([40, 14, 20], np.float32)   # BGR
    gain = np.array([248, 236, 234], np.float32)
    x = np.arange(256, dtype=np.float32)[:, None]
    out = lift + x / 255 * (gain - lift)
    out = lift + (out - lift) * dark
    return np.clip(out, 0, 255).astype(np.uint8).reshape(256, 1, 3)

LUTS = {}
def grade(img, dark):
    k = round(dark, 2)
    if k not in LUTS:
        LUTS[k] = make_lut(k)
    return cv2.LUT(img, LUTS[k])

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2)
v = np.clip(1 - (d - 0.45) * 0.9, 0.42, 1.0)
VIG = np.dstack([v * 255, v * 235 + 0, v * 245]).clip(0, 255).astype(np.uint8)  # slight purple edges


rnd = random.Random(11)
FLAKES = [(rnd.uniform(0, W), rnd.uniform(0, H + 200), rnd.uniform(30, 90), rnd.uniform(1.6, 5.2),
           rnd.uniform(0, 6.28), rnd.uniform(.4, 1.2)) for _ in range(110)]

def snow(img, t, amount=1.0):
    for (x0, y0, sp, r, ph, f) in FLAKES[:int(len(FLAKES) * amount)]:
        y = (y0 + t * sp) % (H + 200) - 100
        x = (x0 + math.sin(t * f + ph) * 18) % W
        cv2.circle(img, (int(x * 16), int(y * 16)), int(r * 16), (255, 250, 250), -1, cv2.LINE_AA, 4)


# ------------------------------------------------------------------ text

FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
WHITE, RED, PINK, BLUE = (255, 255, 255), (238, 64, 52), (245, 168, 222), (150, 205, 255)
_tc = {}

def text_img(parts, size=46, track=-2.5):
    """parts: list of (text, rgb). returns RGBA PIL image with shadow."""
    key = (tuple(parts), size)
    if key in _tc: return _tc[key]
    f = ImageFont.truetype(FONT, size)
    widths = []
    for txt, _ in parts:
        widths.append(sum(f.getlength(ch) + track for ch in txt))
    tw = int(sum(widths)) + 40; th = size + 40
    fill = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); dr = ImageDraw.Draw(fill)
    x = 20
    for (txt, c), wpx in zip(parts, widths):
        for ch in txt:
            dr.text((x, 14), ch, font=f, fill=c + (255,)); x += f.getlength(ch) + track
    a = fill.split()[3]
    sh = Image.new('RGBA', (tw, th), (20, 10, 30, 0)); sh.putalpha(a.point(lambda p: p * 0.75))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    out = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 3)); out.alpha_composite(sh, (0, 1)); out.alpha_composite(fill)
    _tc[key] = out
    return out


def paste(img, pil, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        pil = pil.resize((max(1, int(pil.width * scale)), max(1, int(pil.height * scale))), Image.LANCZOS)
    a = np.array(pil)
    h, w = a.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys: return
    sub = a[ys - y0:ye - y0, xs - x0:xe - x0]
    al = sub[:, :, 3:4].astype(np.float32) / 255 * alpha
    roi = img[ys:ye, xs:xe].astype(np.float32)
    rgb = sub[:, :, :3][:, :, ::-1].astype(np.float32)
    img[ys:ye, xs:xe] = (rgb * al + roi * (1 - al)).astype(np.uint8)


def R(s): return (s, RED)
def Wt(s): return (s, WHITE)
def P(s): return (s, PINK)
def B(s): return (s, BLUE)

TOP, MID, LOW, FIN = 372, 888, 998, 1080
SUBS = [
    (0.0, [Wt('БАБКА НАКРЫВАЕТ')], TOP),
    (1.5, [Wt('МЕНЯ '), R('ТЕСТОМ.')], TOP),
    (2.5, [Wt('И ЗАЩИПЫВАЕТ')], TOP),
    (3.6, [Wt('КРАЯ.')], TOP),
    (4.2, [Wt('ОБСЫПАЕТ МУКОЙ.')], TOP),
    (5.3, [Wt('КЛАДЁТ НА')], TOP),
    (5.9, [Wt('МОРОЗ. К ОСТАЛЬНЫМ')], TOP),
    (7.2, [Wt('ПЕЛЬМЕНЯМ.')], TOP),
    (8.03, [P('ЛЕЖИ, ЛЁШЕНЬКА.')], MID),
    (9.0, [P('ТЕПЕРЬ ТЫ —')], MID),
    (9.6, [R('ПЕ-Е-ЕЛЬМЕ-Е-ЕНЬ.')], MID),
    (11.1, [Wt('МНЕ ДВАДЦАТЬ')], LOW),
    (12.2, [Wt('ЛЕТ. Я — '), R('ПЕЛЬМЕНЬ.')], LOW),
    (13.87, [Wt('ПОД НОВЫЙ')], MID),
    (14.8, [Wt('ГОД ПО ДВОРАМ')], MID),
    (16.0, [Wt('ХОДЯТ '), R('ХУХЛИКИ.')], MID),
    (17.5, [Wt('РОСТОМ С')], MID),
    (18.2, [Wt('ВАЛЕНОК. ЛОХМАТЫЕ.')], MID),
    (19.7, [Wt('У КАЖДОГО —')], MID),
    (20.6, [R('ЛОЖКА.')], MID),
    (21.23, [Wt('ЕДЯТ ТОЛЬКО')], MID),
    (22.0, [R('ВАРЁНОЕ.')], MID),
    (22.83, [Wt('А Я СЫРОЙ.')], LOW),
    (23.9, [Wt('ПОКА СЫРОЙ —')], LOW),
    (25.1, [R('ЖИВОЙ.')], LOW),
    (30.1, [P('НЕ ШЕВЕЛИСЬ.')], MID),
    (31.2, [P('НЕ СОПИ. ТЕСТО')], MID),
    (32.5, [P('НЕ '), R('ГРЫЗИ.')], MID),
    (33.5, [Wt('БАБКА УХОДИТ')], MID),
    (34.6, [Wt('В ИЗБУ. СВЕТ')], MID),
    (35.5, [Wt('ГАСНЕТ.')], MID),
    (36.4, [Wt('НОЧЬ. МОРОЗ.')], LOW),
    (37.5, [Wt('Я '), R('ДУБЕЮ.')], LOW),
    (38.47, [Wt('СКРИП СНЕГА.')], MID),
    (40.0, [Wt('ТОПОТ. МЕЛКИЙ.')], MID),
    (41.7, [Wt('МНОГО.')], MID),
    (42.6, [Wt('ХУХЛИКИ. ШТУК')], MID),
    (43.7, [R('ДВАДЦАТЬ. '), Wt('С')], MID),
    (44.6, [Wt('ЛОЖКАМИ.')], MID),
    (45.4, [Wt('НЮХАЮТ ПЕЛЬМЕНИ.')], MID),
    (46.7, [Wt('ОДИН ЗА ДРУГИМ.')], MID),
    (48.07, [Wt('ДОХОДЯТ ДО')], LOW),
    (48.9, [R('МЕНЯ.')], LOW),
    (49.6, [B('ЭТОТ КАКОЙ-ТО...')], MID),
    (51.1, [R('БОЛЬШОЙ.')], MID),
    (52.07, [Wt('ЗА ЗАБОРОМ')], MID),
    (52.8, [Wt('ГРЕМИТ '), R('КАСТРЮЛЯ.')], MID),
    (54.03, [Wt('УКАТИТЬСЯ В')], FIN),
    (54.5, [R('СУГРОБ?')], FIN),
    (55.5, [Wt('ИЛИ СЛИПНУТЬСЯ')], FIN),
    (56.0, [Wt('С СОСЕДНИМ')], FIN),
    (56.4, [R('ПЕЛЬМЕНЕМ?')], FIN),
    (57.4, [R('РЕШАЙ.')], FIN),
]


def draw_sub(img, t):
    cur = None
    for i, (st, parts, y) in enumerate(SUBS):
        if t >= st: cur = (st, parts, y)
    if not cur: return
    st, parts, y = cur
    age = t - st
    sc = 0.88 + 0.12 * ease(age / 0.1)
    paste(img, text_img(parts, 56 if y != FIN else 50), W / 2, y, sc)


def timer_text(t):
    if t >= 36.45:
        return '03:00:%02d' % min(59, int(t - 36.45))
    if t < 10: return '23:45'
    if t < 20: return '23:46'
    if t < 34: return '23:47'
    return '23:48'

_pill = {}
def draw_timer(img, t, final=False):
    txt = timer_text(t)
    key = (txt, final)
    if key not in _pill:
        f = ImageFont.truetype(MONO, 20 if not final else 22)
        tw = int(f.getlength(txt)); w, h = tw + 26, 36
        im = Image.new('RGBA', (w + 4, h + 4), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        if final:
            dr.rounded_rectangle((2, 2, w + 1, h + 1), 7, fill=(20, 40, 60, 200), outline=(90, 200, 220, 255), width=2)
            dr.text((15, 7), txt, font=f, fill=(120, 225, 240, 255))
        else:
            dr.rounded_rectangle((2, 2, w + 1, h + 1), 8, fill=(12, 10, 18, 235))
            dr.text((15, 8), txt, font=f, fill=(240, 240, 245, 255))
        _pill[key] = im
    paste(img, _pill[key], W / 2, 118 if not final else 275)


# ------------------------------------------------------------------ scenes

def world_frame(camera, st, dark=1.0, blur=0):
    s, ctx = new_surface()
    world.draw_world(ctx, camera, st)
    img = to_bgr(s)
    if blur:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    return img


_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key].copy()


def blink_at(t, seed=0):
    p = (t + seed * 1.37) % 3.3
    return 1.0 if p < 0.12 else 0.0


# --- S1  0.00-8.03  grandma covers Lyosha with dough, zoom out
def s1(t):
    k = seg(t, 5.4, 6.6)
    camera = lerpv((240, 610, 1.32), (365, 575, 1.12), k)
    lyo = dict(covered=clamp(t / 0.45), shirt=t < 0.45)
    bk = dict(x=lerp(480, 520, k), feet=lerp(712, 712, k), h=lerp(450, 420, k), mouth=0)
    if t < 0.45:  # sheet coming down
        y = lerp(560, 720, t / 0.45)
        bk['sheet'] = (60, y, 440, y + 110); bk['arm'] = (2.7, 100)
    elif 2.5 <= t < 3.9:  # pinching edges: long arm reaching to the board
        a = seg(t, 2.5, 2.8) * (1 - seg(t, 3.6, 3.9))
        wob = math.sin(t * 18) * 0.04
        bk['arm'] = (lerp(2.4, 2.35 + wob, a), lerp(110, 330, a))
    elif 4.1 <= t < 5.3:  # flour
        bk['arm'] = (2.5, 160)
    elif 5.3 <= t < 6.3 or 7.3 <= t < 8.1:
        bk['arm'] = (lerp(2.2, 2.95, seg(t, 5.3, 5.6)), 190)
    else:
        bk['arm'] = (2.0, 120)
    flour = []
    if 4.1 <= t < 5.6:
        r = random.Random(1)
        for i in range(70):
            st0 = r.uniform(4.1, 5.2); age = t - st0
            if 0 < age < 0.8:
                flour.append((r.uniform(150, 520), 640 + age * 260 + r.uniform(-20, 20), 0.9 * (1 - age / 0.8)))
    st = dict(lyosha=lyo, babka=bk, flour=flour, moon=(lerp(820, 600, k), lerp(-40, 70, k), 38))
    return world_frame(camera, st), 1.0


# --- S2  8.03-11.10  grandma close-up singing
def bg_night_house(key, camera, blur=7, lit=True, moon=(600, 170, 46), extra=None):
    def mk():
        st = dict(lyosha=dict(), moon=moon, lit=lit)
        if extra: st.update(extra)
        return world_frame(camera, st, blur=blur)
    return cached(key, mk)


def s2(t):
    img = bg_night_house('s2', (330, 470, 1.6), moon=(560, 160, 44))
    s, ctx = new_surface()
    sway = math.sin(t * 2.6) * 6
    art.babka_bust(ctx, 360 + sway, 585, 1.0, mouth=mouth_at(t), blink=blink_at(t), smile=t > 9.4)
    for i in range(3):
        st0 = 9.5 + i * 0.45; age = t - st0
        if 0 < age < 1.4:
            art.note(ctx, 430 + age * 70 + i * 20, 330 - age * 90, 1.0, 1 - age / 1.4)
    return over(img, to_bgra(s)), 0.95


# --- S3 / S7 / S10  Lyosha close-up
CLOSE = (132, 800, 2.55)
def s3(t):
    lyo = dict(look=0.3 * math.sin(t * 1.3), blink=blink_at(t, 1), mouth='flat')
    return world_frame(CLOSE, dict(lyosha=lyo)), 1.12

def s7(t):
    lyo = dict(look=math.sin(t * 2.0) * .6, blink=blink_at(t, 2),
               mouth='wobble' if t > 25 else 'flat', sweat=seg(t, 24.5, 25.2))
    return world_frame(CLOSE, dict(lyosha=lyo)), 1.12

def s10(t):
    lyo = dict(frozen=1.0, snot=True, mouth='wobble', blink=blink_at(t, 3),
               look=math.sin(t * 25) * 0.15)
    return world_frame(CLOSE, dict(lyosha=lyo, lit=False)), 0.9


# --- S4 13.87-17.50 yard with khukhliki at the porch
def crowd_row(n, x0, x1, y, r, seed, t=0, walk=0.0, dark=False, spoon=True):
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + walk
        out.append(dict(x=x, y=y + (i % 2) * 14 + math.sin(t * 9 + i) * 2, r=r, seed=seed + i, dark=dark,
                        step=(t * 2.2 + i * .3) if walk else 0, spoon=spoon))
    return out

def s4(t):
    camera = lerpv((365, 575, 1.15), (365, 575, 1.17), (t - 13.87) / 3.6)
    crowd = crowd_row(8, 20, 640, 618, 25, 10, t)
    return world_frame(camera, dict(lyosha=dict(), crowd=crowd)), 0.72


# --- S5 17.50-21.23 khukhlik close-up with spoon (pan up to spoon at the end)
def s5(t):
    k = seg(t, 19.55, 20.15)
    img = bg_night_house('s5', (470, 880, 2.0), blur=9, moon=None)
    if k > 0:
        M = np.float32([[1, 0, 0], [0, 1, 160 * k]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    s, ctx = new_surface()
    ctx.translate(0, 470 * k)
    ctx.translate(310, 700); ctx.scale(1 + .1 * k, 1 + .1 * k); ctx.translate(-310, -700)
    bob = math.sin(t * 5) * 6
    art.khukhlik(ctx, 300, 690 + bob, 230, seed=7, look=(0.2 * math.sin(t), 0.3), lw=5)
    return over(img, to_bgra(s)), 1.0


# --- S6 21.23-22.83 khukhlik eats boiled pelmeni
def s6(t):
    img = bg_night_house('s6', (380, 330, 1.5), blur=7, moon=(640, 30, 44))
    s, ctx = new_surface()
    chew = abs(math.sin(t * 9))
    art.khukhlik(ctx, 340, 700, 345, seed=8, mouth='open' if chew > .5 else 'o', look=(0, .4), lw=6)
    art.bowl(ctx, 352, 1050, 390, t)
    return over(img, to_bgra(s)), 0.95


# --- S8 30.10-33.50 grandma counts fingers
def s8(t):
    img = bg_night_house('s8', (300, 470, 1.6), moon=(560, 150, 44))
    s, ctx = new_surface()
    fingers = 1 if t < 31.2 else 2 if t < 32.5 else 3
    art.babka_bust(ctx, 360, 585, 1.0, mouth=mouth_at(t), blink=blink_at(t, 4), fingers=fingers)
    return over(img, to_bgra(s)), 0.95


# --- S9 33.50-36.40 grandma goes home, light goes out
def s9(t):
    lt = t - 33.5
    k = seg(lt, 0.0, 1.9)
    bk = dict(x=lerp(590, 485, k), feet=lerp(770, 590, k), h=lerp(400, 230, k), arm=None, behind=True)
    st = dict(lyosha=dict(), lit=t < 35.5, babka=bk if lt < 1.95 else None, moon=(680, 40, 40))
    return world_frame((369, 515, 1.13), st), 0.95


# --- S11 38.47-42.60 night, dark silhouettes approaching
def s11(t):
    lt = t - 38.47
    walk = lerp(-260, 40, clamp(lt / 4.0))
    crowd = crowd_row(9, 30, 300, 600, 24, 30, t, walk=walk, dark=True)
    return world_frame((228, 529, 1.39), dict(lyosha=dict(look=-0.6), lit=False, crowd=crowd)), 0.75


# --- S12 42.60-45.40 twenty khukhliki
def s12(t):
    crowd = crowd_row(7, 0, 420, 600, 25, 40, t) + crowd_row(8, 20, 700, 640, 27, 60, t) + \
        crowd_row(5, 120, 640, 680, 28, 80, t)
    front = [dict(x=110, y=930, r=36, seed=91), dict(x=330, y=975, r=36, seed=92), dict(x=560, y=940, r=36, seed=93)]
    return world_frame((334, 527, 1.1), dict(lyosha=dict(look=-0.5), lit=False, crowd=crowd, front=front)), 0.8


# --- S13 45.40-48.07 two khukhliki sniff along the board
def s13(t):
    lt = t - 45.4
    front = [dict(x=lerp(640, 470, clamp(lt / 2.6)), y=700, r=40, seed=95, step=t * 2, look=(0, .5)),
             dict(x=lerp(760, 610, clamp(lt / 2.6)), y=690, r=40, seed=96, step=t * 2 + .5, look=(-.5, .5))]
    return world_frame((431, 730, 1.45), dict(lyosha=dict(), lit=False, front=front)), 0.85


# --- S14 48.07-49.60 one reaches Lyosha
def s14(t):
    lt = t - 48.07
    x = lerp(400, 290, seg(lt, 0, 1.2))
    front = [dict(x=x, y=740, r=50, seed=97, step=t * 2.2, look=(-.6, .3))]
    return world_frame((205, 770, 2.0), dict(lyosha=dict(look=.8, blink=0), lit=False, front=front)), 0.9


# --- S15 49.60-52.07 the big one talks
def s15(t):
    img = bg_night_house('s15', (400, 300, 1.5), blur=7, lit=False, moon=(700, 20, 44))
    s, ctx = new_surface()
    art.khukhlik(ctx, 330, 780, 380, seed=9, talk=mouth_at(t), mouth='smile', look=(0, .2), lw=6)
    return over(img, to_bgra(s)), 1.05


# --- S16 52.07-54.03 pot behind the fence
def s16(t):
    return world_frame((168, 432, 1.36), dict(lyosha=dict(), lit=False, pot=t)), 0.9


# --- S17 54.03-end choice screen
_cards = {}
def card(which):
    if which not in _cards:
        if which == 1:
            img = world_frame((380, 700, 1.5), dict(lyosha=dict(), lit=True))
        else:
            img = world_frame((180, 780, 2.0), dict(lyosha=dict()))
        img = grade(img, 1.0)
        img = cv2.resize(img[100:1180], (272, 340), interpolation=cv2.INTER_AREA)
        _cards[which] = img
    return _cards[which]

def s17(t):
    def bg():
        g = np.linspace(0, 1, H)[:, None]
        top = np.array([68, 28, 36]); mid = np.array([46, 17, 24]); bot = np.array([25, 11, 13])
        colr = np.where(g < .5, top + (mid - top) * (g / .5), mid + (bot - mid) * ((g - .5) / .5))
        return np.repeat(colr[:, None, :], W, 1).astype(np.uint8)
    img = cached('fin', bg)
    pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA'); dr = ImageDraw.Draw(pil)
    shows = [(1, 66, 54.03, ' УКАТИТЬСЯ\n В СУГРОБ'), (2, 382, 55.5, 'СЛИПНУТЬСЯ\nС ПЕЛЬМЕНЕМ')]
    fsm = ImageFont.truetype(FONT, 22)
    for n, x, st0, lab in shows:
        if t < st0: continue
        a = ease((t - st0) / 0.2)
        y = 430 + (1 - a) * 30
        c = Image.fromarray(card(n)[:, :, ::-1]).convert('RGBA')
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 16, fill=int(255 * a))
        pil.paste(c, (x, int(y)), m)
        dr.rounded_rectangle((x, y, x + 272, y + 340), 16, outline=(120, 110, 170, int(255 * a)), width=2)
        bc = (47, 108, 224) if n == 1 else (240, 138, 36)
        dr.ellipse((x - 22, y - 22, x + 22, y + 22), fill=bc, outline=(255, 255, 255), width=3)
        dr.text((x, y), str(n), font=ImageFont.truetype(FONT, 26), fill=(255, 255, 255), anchor='mm')
        dr.multiline_text((x + 136, y + 397), lab, font=fsm, fill=(255, 255, 255), anchor='mm', align='center', spacing=4)
    f = ImageFont.truetype(FONT, 38)
    dr.text((W / 2, 360), 'ЧТО МНЕ ДЕЛАТЬ?', font=f, fill=(255, 255, 255), anchor='mm')
    if t > 57.45:
        dr.rounded_rectangle((W / 2 - 160, 912, W / 2 + 160, 952), 10, fill=(214, 64, 54))
        dr.text((W / 2, 932), 'Голосуй в комментариях', font=ImageFont.truetype(FONT, 20), fill=(255, 255, 255), anchor='mm')
    return np.array(pil)[:, :, 2::-1].copy(), None


SCENES = [(0.0, s1), (8.03, s2), (11.1, s3), (13.87, s4), (17.5, s5), (21.23, s6), (22.83, s7),
          (30.1, s8), (33.5, s9), (36.4, s10), (38.47, s11), (42.6, s12), (45.4, s13), (48.07, s14),
          (49.6, s15), (52.07, s16), (54.03, s17)]


def frame(t):
    fn = None
    for st, f in SCENES:
        if t >= st: fn = f
    img, dark = fn(t)
    if dark is not None:
        img = grade(img, dark)
        snow(img, t)
        img = cv2.multiply(img, VIG, scale=1 / 255)
        draw_timer(img, t)
    else:
        draw_timer(img, t, final=True)
    draw_sub(img, t)
    return img


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            cv2.imwrite(f'{ROOT}/fr/r_{a}.jpg', frame(float(a)), [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif sys.argv[1] == 'scene':
        i = int(sys.argv[2])
        st = SCENES[i][0]; en = SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR
        f0 = round(st * FPS); f1 = round(en * FPS)
        out = f'{ROOT}/out/sc{i:02d}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                              '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            p.stdin.write(frame(fi / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0:
            os.replace(out, f'{ROOT}/out/sc{i:02d}.mp4')
