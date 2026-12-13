import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import chars as C, render2 as r

W, H = 1080, 1920
bg, _ = r.cam_img('ext_dark', 300, 640, 1.5, 5)
bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
# Stuzha looming behind, upper right
st = C.raster(C.stuzha_svg(jaw=.55, tilt=-8, reach=.5), 1000)
C.blit(bg, st, 330, -230, 1.0)
# Misha snowman close-up, scared, eyes open
ms = C.raster(C.misha_snowman_svg(snow=1, look=(1, -.3), mouth='o', frost=.6), 820)
C.blit(bg, ms, 430 - 410, 40)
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
layer_text('«До рассвета ты — снеговик...»', 50, (255, 238, 240, 255), 975, shadow=6, track=-1)
# part pill
d = ImageDraw.Draw(pil); f = ImageFont.truetype(FB, 40)
tw = f.getlength('ЧАСТЬ 1'); x0 = W / 2 - tw / 2 - 26; x1 = W / 2 + tw / 2 + 26
d.rounded_rectangle((x0, 1035, x1, 1101), 10, fill=(214, 46, 46), outline=(130, 20, 24), width=3)
d.text((W / 2, 1068), 'ЧАСТЬ 1', font=f, fill=(255, 255, 255), anchor='mm')
pil.convert('RGB').save('out/Snegovik prevyu chast 1.png')
