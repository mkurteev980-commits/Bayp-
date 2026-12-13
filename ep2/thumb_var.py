import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import chars as C, render2 as r

W, H = 1080, 1920
import sys
V = sys.argv[1]
if V == 'a':   # Stuzha breathes on Misha
    QUOTE = '«Бабка — тёплая...»'
    bg, _ = r.cam_img('ext_dark', 300, 520, 2.0, 7)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
    st = C.raster(C.stuzha_svg(jaw=.75, tilt=-6, crop=(90, -60, 280, 520)), 1080)
    C.blit(bg, st, 0, -360)
    ms = C.raster(C.misha_snowman_svg(snow=1, look=(-1, -.6), mouth='wobble', frost=1), 560)
    C.blit(bg, ms, 560 - 50, 1000)
elif V == 'b':  # red mitten + footprints into the forest
    QUOTE = '«Там, где стоял левый...»'
    bg, k = r.cam_img('ext_dark', 110, 800, 3.0)
    N = r.NEIGH; cam = (110, 800)
    for i in range(9):
        x = N['x'] - 20 - i * 22; y = N['y'] - 30 - i * 9
        cv2.ellipse(bg, (int((x - cam[0]) * k + 360), int((y - cam[1]) * k + 640)), (int(7 * k), int(4 * k)), -20, 0, 360, (150, 118, 108), -1, cv2.LINE_AA)
    r.place(bg, C.mitten_svg(), 140, 120, N['x'] + 4, N['y'] + 2, 30, k, cam)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
    st = C.raster(C.stuzha_svg(jaw=.2, tilt=8), 520)
    C.blit(bg, st, -120, -40, 0.55)
else:           # Stuzha turns to the house, Misha in front
    QUOTE = '«Только не чихнуть...»'
    bg, k = r.cam_img('ext_dark', 300, 640, 1.5, 3)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
    st = C.raster(C.stuzha_svg(jaw=.35, tilt=16, lean=4), 760)
    C.blit(bg, st, 520, -60)
    ms = C.raster(C.misha_snowman_svg(snow=1, look=(1, -.4), mouth='puff', cheeks=True, frost=1), 1000)
    C.blit(bg, ms, -260, -10)
img = bg.astype(np.float32)
# burgundy / purple night grade like the reference covers
img = img * 0.62
img[:, :, 2] = img[:, :, 2] * 1.08 + 14   # R
img[:, :, 1] = img[:, :, 1] * 0.82        # G
img[:, :, 0] = img[:, :, 0] * 0.95 + 10   # B
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H * .45) / (H * .6)) ** 2)
img *= np.clip(1.15 - d * 0.75, 0.25, 1.0)[:, :, None]
img = np.clip(img, 0, 255).astype(np.uint8)
pil = Image.fromarray(img[:, :, ::-1]).convert('RGBA')
# snow specks
rng = np.random.default_rng(4); dr0 = ImageDraw.Draw(pil)
for _ in range(90):
    x, y, rr = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6)
    dr0.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 245, 250, int(rng.uniform(120, 230))))

FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'

def layer_text(txt, size, fill, cy, stroke=0, stroke_fill=None, shadow=10, track=-4):
    f = ImageFont.truetype(FB, size)
    w = int(sum(f.getlength(c) + track for c in txt)) + 2 * stroke
    lay = Image.new('RGBA', (W, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = (W - w) / 2 + stroke
    for c in txt:
        d.text((x, size * .35), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += f.getlength(c) + track
    if shadow:
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.putalpha(lay.split()[3].point(lambda p: p * .85))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow))
        pil.alpha_composite(sh, (0, int(cy - size + 8)))
    pil.alpha_composite(lay, (0, int(cy - size)))

# title: red with darker red edge (as on the covers)
layer_text('СНЕГОВИК', 188, (232, 58, 46, 255), 860, stroke=7, stroke_fill=(120, 18, 22, 255), shadow=14, track=-7)
layer_text(QUOTE, 48, (255, 238, 240, 255), 975, shadow=6, track=-1)
# part pill
d = ImageDraw.Draw(pil); f = ImageFont.truetype(FB, 40)
tw = f.getlength('ЧАСТЬ 2'); x0 = W / 2 - tw / 2 - 26; x1 = W / 2 + tw / 2 + 26
d.rounded_rectangle((x0, 1035, x1, 1101), 10, fill=(214, 46, 46), outline=(130, 20, 24), width=3)
d.text((W / 2, 1068), 'ЧАСТЬ 2', font=f, fill=(255, 255, 255), anchor='mm')
pil.convert('RGB').save(f'out2/Snegovik prevyu chast 2 {V}.png')
