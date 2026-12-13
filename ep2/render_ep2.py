import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Snegovik, part 2 ('Вы выбрали — стоять'). usage: render_ep2.py still t.. | scene i"""
import sys, os, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import render2 as r2
import render as R
import chars as C

W, H, FPS = 720, 1280, 30
ROOT = REPO + '/ep2'
clamp, ease, seg, lerp = R.clamp, R.ease, R.seg, R.lerp
Wt, Rd, P = R.Wt, R.R, R.P
TOP, MID, LOW, FIN = 372, 888, 998, 1080
place, put_screen, cam_img, bg_cached = r2.place, r2.put_screen, r2.cam_img, r2.bg_cached
TEMA, NEIGH, blink = r2.TEMA, r2.NEIGH, r2.blink

SUBS = [
    (0.16, [Wt('ВЫ ВЫБРАЛИ —')], LOW),
    (1.55, [Rd('СТОЯТЬ.')], LOW),
    (2.48, [Wt('Я СТОЮ.')], LOW),
    (3.76, [Wt('БАБКА НА КРЫЛЬЦЕ')], MID),
    (4.88, [Rd('УЛЫБАЕТСЯ.')], MID),
    (6.16, [P('МИШЕНЬКА…')], MID),
    (7.44, [P('Я ПИРОЖКОВ НАПЕКЛА.')], MID),
    (9.2, [P('С КАПУСТОЙ.')], MID),
    (10.56, [Wt('ПАХНЕТ,')], LOW),
    (11.04, [Wt('КАК У НАСТОЯЩЕЙ.')], LOW),
    (12.8, [Wt('Я НЕ '), Rd('МОРГАЮ.')], LOW),
    (14.08, [P('НУ СТОЙ.')], MID),
    (15.28, [Rd('СТОЙ.')], MID),
    (16.16, [Wt('ДВЕРЬ ХЛОПАЕТ.')], MID),
    (17.52, [Wt('ТИШИНА.')], MID),
    (18.56, [Wt('ТАМ, ГДЕ СТОЯЛ ЛЕВЫЙ —')], TOP),
    (20.64, [Wt('ТОЛЬКО '), Rd('ВАРЕЖКА.')], TOP),
    (22.0, [Wt('ИЗ ЛЕСА ВЫХОДИТ')], MID),
    (23.12, [Rd('СТУЖА.')], MID),
    (24.0, [Wt('ОДНА.')], MID),
    (24.96, [Wt('ВСТАЁТ НАПРОТИВ.')], MID),
    (26.48, [Rd('ДЫШИТ'), Wt(' НА МЕНЯ.')], MID),
    (27.92, [Wt('ИНЕЙ ПО ЩЕКАМ.')], LOW),
    (29.41, [Wt('НОС ЧЕШЕТСЯ.')], LOW),
    (30.56, [Wt('ТОЛЬКО НЕ '), Rd('ЧИХНУТЬ.')], LOW),
    (31.84, [Wt('ИЗ ИЗБЫ — '), Rd('ХРАП.')], LOW),
    (33.84, [Wt('СТУЖА ПОВОРАЧИВАЕТСЯ.')], MID),
    (35.33, [Wt('К '), Rd('ИЗБЕ.')], MID),
    (36.39, [Wt('БАБКА СПИТ.')], LOW),
    (37.6, [Wt('БАБКА — '), Rd('ТЁПЛАЯ.')], LOW),
    (39.2, [Wt('КРИКНУТЬ '), Rd('БАБКЕ?')], FIN),
    (40.32, [Wt('ИЛИ '), Rd('МОЛЧАТЬ?')], FIN),
    (41.52, [Rd('РЕШАЙ.')], FIN),
]
DUR = 45.5
r2.SUBS = SUBS


def timer_text(t):
    sec = 23 + int(t)
    return '03:%02d:%02d' % (sec // 60, sec % 60)
R.timer_text = timer_text


def _env():
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/voice_ep2.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 16000 // FPS; n = len(a) // hop
    rr = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1))
    return np.clip(rr / (np.percentile(rr, 95) + 1e-6), 0, 1)
ENV = _env()

def vm(t, quiet=True):
    i = int(t * FPS); v = ENV[i] if i < len(ENV) else 0
    return clamp((v - 0.06) * 3.5) if quiet else clamp((v - 0.2) * 1.7)


# ------------------------------------------------------------------ scenes
def a_intro(t):  # "Вы выбрали — стоять"
    def bg():
        g = np.linspace(0, 1, H)[:, None]
        top = np.array([70, 40, 18]); mid = np.array([48, 24, 10]); bot = np.array([26, 12, 6])
        colr = np.where(g < .5, top + (mid - top) * (g / .5), mid + (bot - mid) * ((g - .5) / .5))
        return np.repeat(colr[:, None, :], W, 1).astype(np.uint8)
    img = R.cached('fin2', bg)
    pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA'); dr = ImageDraw.Draw(pil)
    fsm = ImageFont.truetype(R.FONT, 22)
    pick = ease((t - 0.9) / 0.35)
    for n, x, lab in [(1, 66, 'ПОЙТИ\nВ ДОМ'), (2, 382, 'СТОЯТЬ\nСНЕГОВИКОМ')]:
        c = r2.card(n).copy()
        if n == 1:
            c = (c * (1 - 0.6 * pick)).astype(np.uint8)
        y = 430 - (14 * pick if n == 2 else 0)
        ci = Image.fromarray(c[:, :, ::-1]).convert('RGBA')
        m = Image.new('L', ci.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ci.width - 1, ci.height - 1), 16, fill=255)
        pil.paste(ci, (x, int(y)), m)
        if n == 2:
            for k in range(3):
                dr.rounded_rectangle((x - 4 - k * 3, y - 4 - k * 3, x + 276 + k * 3, y + 344 + k * 3), 18,
                                     outline=(255, 210, 80, int(255 * pick * (1 - k * .3))), width=3)
        else:
            dr.rounded_rectangle((x, y, x + 272, y + 340), 16, outline=(120, 140, 190, 255), width=2)
        bc = (47, 108, 224) if n == 1 else (240, 138, 36)
        dr.ellipse((x - 22, y - 22, x + 22, y + 22), fill=bc, outline=(255, 255, 255), width=3)
        dr.text((x, y), str(n), font=ImageFont.truetype(R.FONT, 26), fill=(255, 255, 255), anchor='mm')
        col = (255, 255, 255) if n == 2 else (150, 150, 170)
        dr.multiline_text((x + 136, y + 395), lab, font=fsm, fill=col, anchor='mm', align='center', spacing=4)
    if pick > 0:
        cx, cy = 382 + 272 - 6, 430 - 14 + 6
        dr.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(60, 170, 90), outline=(255, 255, 255), width=4)
        dr.line([(cx - 13, cy + 1), (cx - 3, cy + 12), (cx + 15, cy - 12)], fill=(255, 255, 255), width=7)
    dr.text((W / 2, 360), 'ВЫ ВЫБРАЛИ:', font=ImageFont.truetype(R.FONT, 40), fill=(255, 255, 255), anchor='mm')
    return np.array(pil)[:, :, 2::-1].copy(), None


def porch(img, k, cam, t, grandma=True, light=1.0, plate=True, wave=False):
    if light > 0:
        ov = img.copy()
        x0 = int((320 - cam[0]) * k + W / 2); x1 = int((378 - cam[0]) * k + W / 2)
        y0 = int((520 - cam[1]) * k + H / 2); y1 = int((628 - cam[1]) * k + H / 2)
        cv2.rectangle(ov, (x0, y0), (x1, y1), (120, 200, 255), -1)
        img[:] = cv2.addWeighted(ov, 0.8 * light, img, 1 - 0.8 * light, 0)
    if grandma:
        place(img, C.zina_svg(smile=True, arm_l=70, arm_r=-70, blink=0), 400, 680, 349, 646, 128, k, cam)
        if plate:
            place(img, C.pies_svg(t), 280, 230, 349, 600, 40, k, cam)


def b_porch(t):  # "Я стою. Бабка на крыльце улыбается."
    lt = t - 2.4
    cam = (320, 660)
    img, k = cam_img('ext_dark', *cam, 1.55 + lt * .06)
    porch(img, k, cam, t)
    r2.yard(img, k, cam, t, tema=dict(snow=1, look=(0, -1), mouth='puff', cheeks=True, frost=1, blink=0), snowmen=False, neigh=None)
    return img, 0.8


def zina_pies(t, cold=False):
    img, _ = bg_cached('ext_dark', 300, 560, 2.2, 8)
    sway = 0 if cold else math.sin(t * 2.2) * 5
    svg = C.zina_svg(crop=(60, 40, 280, 500), mouth=vm(t), blink=0, look=0, smile=not cold and vm(t) < .15)
    put_screen(img, svg, 700, W / 2 + sway, 250)
    if not cold:
        put_screen(img, C.pies_svg(t), 560, W / 2 + sway, 730)
    else:
        put_screen(img, C.pies_svg(t), 560, W / 2, 900)
    return img


def c_pies(t): return zina_pies(t), 0.85


def misha_close(t, frost=1.0, mouth='puff', cheeks=True, look=(0, 0), blink_on=False, sniff=False, wiggle=0.0, tear=False):
    img, _ = bg_cached('ext_dark', 300, 640, 2.4, 9)
    sh = math.sin(t * 40) * 3 * frost
    svg = C.misha_snowman_svg(snow=1, blink=blink(t, 3) if blink_on else 0, look=look, mouth=mouth, frost=frost,
                              cheeks=cheeks, crop=(10, -50, 300, 520))
    put_screen(img, svg, 740, W / 2 + sh, 120)
    if sniff:  # smell lines drifting in from the left
        for i in range(3):
            ph = (t * .9 + i / 3) % 1
            x = 40 + ph * 260; y = 560 + i * 26
            pts = np.array([[x + j * 12, y + math.sin(j + t * 6 + i) * 8] for j in range(8)], np.int32)
            cv2.polylines(img, [pts], False, (230, 240, 250), 4, cv2.LINE_AA)
    if tear:
        y = int(500 + ((t * 60) % 120))
        cv2.ellipse(img, (290, y), (7, 11), 0, 0, 360, (255, 230, 190), -1, cv2.LINE_AA)
        cv2.ellipse(img, (290, y), (7, 11), 0, 0, 360, (40, 30, 30), 2, cv2.LINE_AA)
    return img


def d_smell(t):
    return misha_close(t, frost=.7, mouth='flat', cheeks=False, look=(-.4, -.2), sniff=True, tear=t > 12.6), 0.8


def e_cold(t):
    img = zina_pies(t, cold=True)
    return img, 0.8


def f_slam(t):
    lt = t - 16.05
    cam = (320, 660)
    img, k = cam_img('ext_dark', *cam, 1.55)
    on = lt < 0.35
    porch(img, k, cam, t, grandma=on, light=1.0 if on else 0.0, plate=on)
    r2.yard(img, k, cam, t, tema=dict(snow=1, look=(0, -1), mouth='puff', cheeks=True, frost=1, blink=0), snowmen=False, neigh=None)
    if 0.35 < lt < 0.75:
        a = (0.75 - lt) / .4 * 14
        M = np.float32([[1, 0, math.sin(lt * 90) * a], [0, 1, math.cos(lt * 70) * a]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return img, 0.72


def g_mitten(t):
    lt = t - 18.45
    cam = (110, 815)
    img, k = cam_img('ext_dark', *cam, 3.4 + lt * .06)
    # drag furrow + big footprints heading into the forest (to the left)
    for i in range(9):
        x = NEIGH['x'] - 20 - i * 22; y = NEIGH['y'] - 30 - i * 9
        sx, sy = int((x - cam[0]) * k + W / 2), int((y - cam[1]) * k + H / 2)
        cv2.ellipse(img, (sx, sy), (int(7 * k), int(4 * k)), -20, 0, 360, (150, 118, 108), -1, cv2.LINE_AA)
    pts = np.array([[int((NEIGH['x'] - i * 20 - cam[0]) * k + W / 2), int((NEIGH['y'] - 8 - i * 9 - cam[1]) * k + H / 2)] for i in range(10)], np.int32)
    cv2.polylines(img, [pts], False, (170, 140, 130), int(3 * k), cv2.LINE_AA)
    place(img, C.mitten_svg(), 140, 120, NEIGH['x'] + 4, NEIGH['y'] + 2, 26, k, cam)
    return img, 0.75


def h_comes(t):
    lt = t - 21.9
    cam = (250, 640)
    img, k = cam_img('ext_dark', *cam, 1.3 + lt * .03)
    x = lerp(15, 220, clamp(lt / 2.9)); ph = lt * 3.2
    r2.yard(img, k, cam, t, tema=dict(snow=1, look=(-.8, 0), mouth='puff', cheeks=True, frost=1, blink=0),
            stuzha=dict(x=x, y=760 - abs(math.sin(ph)) * 7, h=360, jaw=.15, lean=math.sin(ph) * 3, tilt=math.sin(ph * .5) * 5,
                        reach=.08 + .08 * math.sin(ph)), neigh=None)
    return img, 0.72


_breath = np.random.default_rng(9).uniform(0, 1, (60, 4))
def i_breath(t):
    lt = t - 24.85
    img, _ = bg_cached('ext_dark', 300, 520, 2.0, 9)
    lean = seg(lt, 0, 1.2)
    jaw = .2 + (.6 * seg(lt, 1.5, 1.8) if lt > 1.5 else 0)
    svg = C.stuzha_svg(jaw=jaw, tilt=-6 * lean, crop=(90, -60, 280, 520))
    wpx = 700 + 120 * lean
    put_screen(img, svg, wpx, W / 2, 80 - 40 * lean)
    if lt > 1.6:  # frosty breath blown towards the camera
        ov = img.copy()
        for (a, b, c_, d) in _breath:
            ph = ((lt - 1.6) * 0.9 + a) % 1
            x = W / 2 + (b - .5) * 80 + (b - .5) * 700 * ph
            y = 470 + (c_ - .5) * 40 + 600 * ph
            rr = int(10 + 70 * ph * d)
            cv2.circle(ov, (int(x), int(y)), rr, (255, 245, 235), -1, cv2.LINE_AA)
        img = cv2.addWeighted(ov, 0.5, img, 0.5, 0)
    return img, 0.8


def j_sneeze(t):
    lt = t - 27.8
    fr = 1.0 + .0
    twitch = math.sin(t * 30) * 2 if lt > 1.6 else 0
    look = (math.sin(t * 9) * .2, -.6) if lt > 1.6 else (0, 0)
    img = misha_close(t, frost=1.0, mouth='puff' if lt > 2.7 else 'wobble', cheeks=lt > 2.7, look=look)
    # thicker frost crust creeping over the cheeks
    a = clamp(lt / 2.0)
    ov = img.copy(); cv2.ellipse(ov, (W // 2, 520), (230, 200), 0, 0, 360, (255, 240, 225), -1, cv2.LINE_AA)
    img = cv2.addWeighted(ov, 0.12 * a, img, 1 - 0.12 * a, 0)
    if twitch:
        M = np.float32([[1, 0, 0], [0, 1, twitch]])
        img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return img, 0.78


def k_snore(t):
    img, k = cam_img('bed_room', 270, 560, 1.0 + (t - 31.8) * .03)
    snore = abs(math.sin(t * 2.4))
    put_screen(img, C.zina_sleep_svg(snore), 720, W / 2 + 10, 690 - snore * 3)
    pil = Image.fromarray(img[:, :, ::-1]); dr = ImageDraw.Draw(pil); f = ImageFont.truetype(R.FONT, 34)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        dr.text((250 + i * 30 + ph * 40, 700 - ph * 120 - i * 10), 'Р', font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(43, 36, 32))
    return np.array(pil)[:, :, ::-1].copy(), 0.85


def l_turns(t):
    lt = t - 33.8
    cam = (290, 700)
    img, k = cam_img('ext_dark', *cam, 1.5)
    turn = seg(lt, 0, .8)
    walk = seg(lt, 1.2, 2.55)
    x = lerp(220, 330, walk); y = lerp(860, 690, walk); h = lerp(400, 230, walk)
    ph = lt * 3.4
    place(img, C.stuzha_svg(jaw=.3, tilt=18 * turn, lean=4 * turn + (math.sin(ph) * 3 if walk > 0 else 0), reach=.15),
          460, 1020, x, y - (abs(math.sin(ph)) * 6 if walk > 0 else 0), h, k, cam)
    place(img, C.misha_snowman_svg(snow=1, look=(1, -.3), mouth='puff', cheeks=True, frost=1, blink=0),
          320, 640, 420, 900, 300, k, cam)
    return img, 0.72


def m_warm(t):
    return misha_close(t, frost=1.0, mouth='wobble', cheeks=False, look=(.9, -.5)), 0.78


_cards = {}
def card(n):
    if n not in _cards:
        if n == 1:
            im, _ = cam_img('ext_dark', 300, 640, 2.4, 6)
            put_screen(im, C.misha_snowman_svg(snow=1, mouth='o', look=(1, -.6), frost=1, crop=(10, -50, 300, 520)), 740, W / 2, 120)
        else:
            im, k = cam_img('ext_dark', 320, 620, 1.6)
            place(im, C.stuzha_svg(jaw=.3, tilt=10), 460, 1020, 349, 650, 230, k, (320, 620))
        im = R.grade(im, 0.8)
        _cards[n] = cv2.resize(im[100:1180], (272, 340), interpolation=cv2.INTER_AREA)
    return _cards[n]


def n_choice(t):
    def bg():
        g = np.linspace(0, 1, H)[:, None]
        top = np.array([70, 40, 18]); mid = np.array([48, 24, 10]); bot = np.array([26, 12, 6])
        colr = np.where(g < .5, top + (mid - top) * (g / .5), mid + (bot - mid) * ((g - .5) / .5))
        return np.repeat(colr[:, None, :], W, 1).astype(np.uint8)
    img = R.cached('fin_ep2', bg)
    pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA'); dr = ImageDraw.Draw(pil)
    fsm = ImageFont.truetype(R.FONT, 22)
    for n, x, st0, lab, sub in [(1, 66, 39.15, 'КРИКНУТЬ\nБАБКЕ', 'нарушить правило'), (2, 382, 39.15, 'МОЛЧАТЬ', 'бабка — тёплая')]:
        if t < st0: continue
        a = 1.0; y = 430
        ci = Image.fromarray(card(n)[:, :, ::-1]).convert('RGBA')
        m = Image.new('L', ci.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ci.width - 1, ci.height - 1), 16, fill=int(255 * a))
        pil.paste(ci, (x, int(y)), m)
        dr.rounded_rectangle((x, y, x + 272, y + 340), 16, outline=(120, 140, 190, int(255 * a)), width=2)
        bc = (47, 108, 224) if n == 1 else (240, 138, 36)
        dr.ellipse((x - 22, y - 22, x + 22, y + 22), fill=bc, outline=(255, 255, 255), width=3)
        dr.text((x, y), str(n), font=ImageFont.truetype(R.FONT, 26), fill=(255, 255, 255), anchor='mm')
        dr.multiline_text((x + 136, y + 395), lab, font=fsm, fill=(255, 255, 255), anchor='mm', align='center', spacing=4)
        dr.text((x + 136, y + 436), sub, font=ImageFont.truetype(R.FONT, 15), fill=(170, 180, 200), anchor='mm')
    dr.text((W / 2, 360), 'ЧТО МНЕ ДЕЛАТЬ?', font=ImageFont.truetype(R.FONT, 38), fill=(255, 255, 255), anchor='mm')
    if t >= 39.15:
        dr.rounded_rectangle((W / 2 - 160, 932, W / 2 + 160, 972), 10, fill=(214, 64, 54))
        dr.text((W / 2, 952), 'Голосуй в комментариях', font=ImageFont.truetype(R.FONT, 20), fill=(255, 255, 255), anchor='mm')
    return np.array(pil)[:, :, 2::-1].copy(), None


def a_open(t):  # straight into the story: Misha standing as a snowman
    return misha_close(t, frost=.8, mouth='puff', cheeks=True, look=(.3 * math.sin(t * 2), -.2)), 0.78


SCENES = [(0.0, a_open), (2.4, b_porch), (6.05, c_pies), (10.45, d_smell), (13.95, e_cold), (16.05, f_slam),
          (18.45, g_mitten), (21.9, h_comes), (24.85, i_breath), (27.8, j_sneeze), (31.8, k_snore), (33.8, l_turns),
          (36.35, m_warm), (39.15, n_choice)]
STARTS = [s for s, _ in SCENES] + [DUR]


def push_in(img, t):
    i = max(j for j, st in enumerate(STARTS[:-1]) if t >= st)
    p = (t - STARTS[i]) / (STARTS[i + 1] - STARTS[i])
    M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, 1 + 0.04 * p)
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REPLICATE)


def frame(t):
    fn = [f for st, f in SCENES if t >= st][-1]
    img, dark = fn(t)
    if dark is not None:
        img = push_in(img, t)
        img = R.grade(img, dark)
        R.snow(img, t)
        img = cv2.multiply(img, R.VIG, scale=1 / 255)
        R.draw_timer(img, t)
    else:
        R.draw_timer(img, t, final=True)
    r2.draw_sub_fit(img, t)
    return img


if __name__ == '__main__':
    os.makedirs(f'{ROOT}/out2', exist_ok=True)
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            cv2.imwrite(f'{ROOT}/fr/e2_{a}.jpg', frame(float(a)), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        i = int(sys.argv[2]); st, en = STARTS[i], STARTS[i + 1]
        out = f'{ROOT}/out2/sc{i:02d}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out],
                             stdin=subprocess.PIPE)
        for fi in range(round(st * FPS), round(en * FPS)):
            p.stdin.write(frame(fi / FPS).tobytes())
        p.stdin.close(); p.wait()
        if p.returncode == 0:
            os.replace(out, f'{ROOT}/out2/sc{i:02d}.mp4')
