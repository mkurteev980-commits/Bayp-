import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys; sys.path.insert(0,REPO + '/ep2'); sys.path.insert(0,REPO + '/ep3'); sys.path.insert(0,REPO + '/tools')
import chars as C, render2 as r, art3 as A
r.BG['cellar_dark'] = cv2.imread(REPO + '/ep3/cellar_dark.png')

W, H = 1080, 1920
bg, _ = r.cam_img('cellar_dark', 330, 470, 2.2, 6)
bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
pg = C.raster(A.pogrebnitsa_svg(jaw=.6, tilt=-14, crop=(120, 80, 200, 220), candle=False), 560)
C.blit(bg, pg, 470, -60, 0.95)
cj = C.raster(A.compote_jar(reveal=.8, press=1, mouth='o', look=(-.8, 0)), 560)
C.blit(bg, cj, 640, 980)
mj = C.raster(A.misha_in_jar(look=(.8, -.4), mouth='o'), 720)
C.blit(bg, mj, -60, -110)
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
layer_text('ВАРЕНЬЕ', 188, (232, 58, 46, 255), 860, stroke=7, stroke_fill=(120, 18, 22, 255), shadow=14, track=-7)
layer_text('«Теперь ты — варенье...»', 50, (255, 238, 240, 255), 975, shadow=6, track=-1)
# part pill
d = ImageDraw.Draw(pil); f = ImageFont.truetype(FB, 40)
tw = f.getlength('ЧАСТЬ 1'); x0 = W / 2 - tw / 2 - 26; x1 = W / 2 + tw / 2 + 26
d.rounded_rectangle((x0, 1035, x1, 1101), 10, fill=(214, 46, 46), outline=(130, 20, 24), width=3)
d.text((W / 2, 1068), 'ЧАСТЬ 1', font=f, fill=(255, 255, 255), anchor='mm')
pil.convert('RGB').save('out/Varenye prevyu chast 1.png')
