import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Vector drawing of the pelmen-cartoon world and characters (cairo)."""
import math, random
import cairocffi as cairo

OUT = (0.10, 0.09, 0.10)
LW = 2.8  # world outline width


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


C = {k: hexc(v) for k, v in dict(
    sky='#211c4d', sky2='#2f2c66', snow='#d6d5f2', snow2='#e9e8fb', snowcap='#f4f4fc',
    house='#35509a', house_l='#26397a', roof='#7c5a4c', roof_d='#5f4338', trim='#f2f0f6',
    win='#efc67a', win_n='#1b1a3e', door='#7d4a34', tree='#2f6146', tree_d='#234a35',
    birch='#efefef', board='#76503a', board_d='#5a3b2a', dough='#efe9df', dough_d='#d9d0c3',
    hat='#2f6b47', hatband='#f0f0f4', skin='#cc9674', skin_d='#9e6c50', glass='#5b4636',
    eye='#ffffff', boot='#5f5c66', boot_d='#4a4851', coat='#2f6a46', coat_d='#25553a',
    apron='#efebe6', scarf='#f1f1f6', dot_b='#3c5cd0', dot_y='#d7b24c', mouth='#7c2a2a',
    kh='#7a5236', kh_d='#4b301d', kh_l='#7d5539', spoon='#d6d6e2', spoon_d='#b8b8c8',
    log='#a07a55', log_d='#7a5a3d', pot='#9a9cae', pot_d='#7c7e92', fence='#6b4a36',
    moon='#efe2d6', red='#d34a3f', blue='#2f6ce0', orange='#f08a24').items()}


def col(ctx, c, a=1.0):
    ctx.set_source_rgba(*c, a)


def fill_stroke(ctx, c, lw=LW, a=1.0, stroke=True):
    col(ctx, c, a)
    if stroke:
        ctx.fill_preserve(); col(ctx, OUT); ctx.set_line_width(lw); ctx.stroke()
    else:
        ctx.fill()


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def ellipse(ctx, cx, cy, rx, ry, rot=0):
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def line(ctx, pts, lw=LW, c=OUT, a=1.0):
    poly(ctx, pts, False); col(ctx, c, a); ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


# ---------------------------------------------------------------- world parts

def sky(ctx, x0, y0, x1, y1):
    g = cairo.LinearGradient(0, y0, 0, 560)
    g.add_color_stop_rgb(0, *C['sky']); g.add_color_stop_rgb(1, *C['sky2'])
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()


def stars(ctx, x0, y0, x1, y1, seed=3):
    rnd = random.Random(seed)
    for _ in range(int((x1 - x0) * (560 - y0) / 2500)):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, 560)
        ellipse(ctx, x, y, 1.6, 1.6); col(ctx, (1, 1, 1), rnd.uniform(.4, .9)); ctx.fill()


def birch(ctx, x, top, bot, w=16):
    ctx.rectangle(x - w / 2, top, w, bot - top); fill_stroke(ctx, C['birch'])
    rnd = random.Random(int(x * 7))
    y = top + 10
    while y < bot - 10:
        y += rnd.uniform(14, 34)
        side = rnd.choice([-1, 1])
        line(ctx, [(x + side * w / 2, y), (x + side * (w / 2 - rnd.uniform(4, 9)), y + 2)], 2.4)


def fence(ctx, x0, x1, y, h=48):
    ctx.rectangle(x0, y - h * 0.65, x1 - x0, 6); fill_stroke(ctx, C['fence'], 2)
    x = x0
    while x < x1:
        ctx.rectangle(x, y - h, 9, h); fill_stroke(ctx, C['fence'], 2)
        ellipse(ctx, x + 4.5, y - h, 7, 3.5); col(ctx, C['snowcap']); ctx.fill()
        x += 22


def tree(ctx, cx, top, base, w=110, star=True):
    ctx.rectangle(cx - 9, base - 22, 18, 22); fill_stroke(ctx, C['door'])
    tiers = [(top + 18, top + 70, w * .45), (top + 50, top + 120, w * .7), (top + 95, base - 18, w)]
    for (a, b, ww) in tiers:
        poly(ctx, [(cx, a), (cx + ww / 2, b), (cx - ww / 2, b)]); fill_stroke(ctx, C['tree'])
        ctx.save(); poly(ctx, [(cx, a), (cx + ww / 2, b), (cx - ww / 2, b)]); ctx.clip()
        line(ctx, [(cx - ww / 2, b - 4), (cx, b - 12), (cx + ww / 2, b - 4)], 3.2, C['snowcap'])
        ctx.restore()
    rnd = random.Random(int(cx))
    for i in range(9):
        t = rnd.uniform(.25, .95); yy = top + 20 + t * (base - top - 45)
        ww = w * (0.25 + 0.75 * t) * 0.8
        xx = cx + rnd.uniform(-ww / 2, ww / 2)
        ellipse(ctx, xx, yy, 5.5, 5.5)
        fill_stroke(ctx, [C['red'], C['blue'], C['dot_y'], C['red']][i % 4], 1.6)
    if star:
        r = 15; pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * .45
            pts.append((cx + rr * math.cos(a), top + 8 + rr * math.sin(a)))
        poly(ctx, pts); fill_stroke(ctx, C['dot_y'], 1.8)


def window(ctx, x, y, w, h, lit, gable=True):
    if gable:
        poly(ctx, [(x - 14, y - 6), (x + w / 2, y - 52), (x + w + 14, y - 6)]); fill_stroke(ctx, C['trim'])
        poly(ctx, [(x - 2, y - 10), (x + w / 2, y - 40), (x + w + 2, y - 10)]); fill_stroke(ctx, C['house_l'], 2)
    rrect(ctx, x - 9, y - 6, w + 18, h + 12, 3); fill_stroke(ctx, C['trim'])
    ctx.rectangle(x, y, w, h); fill_stroke(ctx, C['win'] if lit else C['win_n'])
    line(ctx, [(x + w / 2, y), (x + w / 2, y + h)], 3.2); line(ctx, [(x, y + h * .42), (x + w, y + h * .42)], 3.2)
    for i in range(6):  # carved scallops
        ellipse(ctx, x - 4 + i * (w + 8) / 5, y + h + 14, 8, 6); fill_stroke(ctx, C['trim'], 1.8)


def house(ctx, lit=True, attic_lit=True):
    # body
    ctx.rectangle(165, 280, 470, 290); fill_stroke(ctx, C['house'])
    ctx.save(); ctx.rectangle(165, 280, 470, 290); ctx.clip()
    for y in range(292, 570, 14):
        line(ctx, [(165, y), (635, y)], 1.6, C['house_l'])
    ctx.restore()
    # roof
    poly(ctx, [(400, 112), (690, 296), (110, 296)]); fill_stroke(ctx, C['roof'])
    poly(ctx, [(400, 140), (640, 290), (160, 290)]); fill_stroke(ctx, C['roof_d'], 1.4, stroke=False)
    poly(ctx, [(400, 140), (640, 290), (160, 290)]); fill_stroke(ctx, C['roof'], 1.6)
    # snow on roof edge
    poly(ctx, [(400, 100), (705, 296), (690, 306), (400, 122), (110, 306), (95, 296)]); fill_stroke(ctx, C['snowcap'])
    # attic window
    poly(ctx, [(370, 228), (400, 196), (430, 228), (430, 272), (370, 272)]); fill_stroke(ctx, C['trim'])
    ellipse(ctx, 400, 246, 17, 19); fill_stroke(ctx, C['win'] if attic_lit else C['win_n'])
    window(ctx, 185, 395, 115, 118, lit)
    # door
    ctx.rectangle(414, 404, 136, 170); fill_stroke(ctx, C['trim'])
    ctx.rectangle(426, 414, 112, 160); fill_stroke(ctx, C['door'])
    ellipse(ctx, 522, 500, 4.5, 4.5); fill_stroke(ctx, C['dot_y'], 1.5)


def woodpile(ctx, x, y):
    for row in range(3):
        for i in range(5 - (row == 2)):
            cx = x + 15 + i * 26 + (13 if row == 1 else 0); cy = y + 64 - row * 23
            ellipse(ctx, cx, cy, 13, 12); fill_stroke(ctx, C['log'], 2)
            ellipse(ctx, cx, cy, 5, 4.5); col(ctx, C['log_d']); ctx.fill()


def porch(ctx):
    for i, (yy, x0) in enumerate([(574, 455), (598, 445), (622, 435), (646, 425)]):
        ctx.rectangle(x0, yy, 300 - i * -0, 24); fill_stroke(ctx, C['door'] if i == 0 else C['board'])
    for x in (470, 735):
        ctx.rectangle(x - 5, 520, 10, 150); fill_stroke(ctx, C['fence'], 2)
    ctx.rectangle(465, 518, 275, 8); fill_stroke(ctx, C['fence'], 2)


def snowbox(ctx, x, y):
    ctx.rectangle(x, y + 22, 58, 54); fill_stroke(ctx, C['fence'], 2)
    poly(ctx, [(x - 10, y + 26), (x + 4, y), (x + 62, y), (x + 70, y + 26)]); fill_stroke(ctx, C['snowcap'])
    ctx.rectangle(x + 20, y + 76, 10, 40); fill_stroke(ctx, C['fence'], 2)


def ground(ctx, x0, x1, y1):
    g = cairo.LinearGradient(0, 560, 0, 1200)
    g.add_color_stop_rgb(0, *C['snow2']); g.add_color_stop_rgb(1, *C['snow'])
    ctx.rectangle(x0, 560, x1 - x0, y1 - 560); ctx.set_source(g); ctx.fill()


def pot(ctx, x, y, steam_t=None):
    for lx in (x + 10, x + 120):
        line(ctx, [(lx, y + 100), (lx - 6 if lx < x + 60 else lx + 6, y + 190)], 6, C['fence'])
    ctx.rectangle(x, y, 135, 110); fill_stroke(ctx, C['pot'])
    ellipse(ctx, x + 67, y, 70, 14); fill_stroke(ctx, C['pot_d'])
    if steam_t is not None:
        for i in range(4):
            ph = (steam_t * 0.35 + i / 4) % 1
            ellipse(ctx, x + 70 + 25 * math.sin(ph * 6 + i), y - 30 - ph * 260, 30 + ph * 25, 30 + ph * 25)
            col(ctx, (0.8, 0.8, 0.9), 0.6 * (1 - ph)); ctx.fill()


def board(ctx, x0=50, y0=712, x1=650, y1=915):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); fill_stroke(ctx, C['board'])
    ctx.rectangle(x0, y1 - 20, x1 - x0, 20); fill_stroke(ctx, C['board_d'])
    # row of other pelmeni along the back edge
    for i in range(int((x1 - x0) / 46)):
        cx = x0 + 34 + i * 46
        ctx.move_to(cx - 21, y0 + 22); ctx.curve_to(cx - 18, y0 - 6, cx + 18, y0 - 6, cx + 21, y0 + 22)
        ctx.close_path(); fill_stroke(ctx, C['dough'], 2)


def boots(ctx, x, y, s=1.0):
    for dx in (0, 34 * s):
        rrect(ctx, x + dx, y - 70 * s, 30 * s, 72 * s, 8 * s); fill_stroke(ctx, C['boot'])
        ellipse(ctx, x + dx + 15 * s, y - 70 * s, 15 * s, 6 * s); fill_stroke(ctx, C['boot_d'], 2)


# ---------------------------------------------------------------- characters

def lyosha(ctx, cx=100, cy=805, frozen=0.0, look=0.0, blink=0.0, mouth='flat', covered=1.0,
           snot=False, sweat=0.0, boots_on=True, s=1.2, shirt=False):
    """Pelmen lying on the board, head to the left. cx,cy = head centre (world)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s); ctx.translate(-cx, -cy)
    _lyosha(ctx, cx, cy, frozen, look, blink, mouth, covered, snot, sweat, boots_on, shirt)
    ctx.restore()


def _lyosha(ctx, cx, cy, frozen, look, blink, mouth, covered, snot, sweat, boots_on, shirt):
    bx0, bx1, by0, by1 = cx + 40, cx + 440, cy - 70, cy + 72
    if shirt:
        ctx.rectangle(bx0, cy - 40, bx1 - bx0 - 40, 80); fill_stroke(ctx, C['blue'])
        for i in range(8):
            line(ctx, [(bx0 + 30 + i * 40, cy - 30), (bx0 + 30 + i * 40, cy + 30)], 2)
    if covered > 0:
        ctx.save()
        ctx.move_to(bx0, by0 + 10)
        n = 14
        for i in range(n + 1):
            x = bx0 + (bx1 - bx0) * i / n
            ctx.line_to(x, by0 + (4 if i % 2 else 0))
        ctx.curve_to(bx1 + 35, by0 + 10, bx1 + 35, by1 - 8, bx1, by1)
        ctx.line_to(bx0, by1); ctx.close_path()
        fill_stroke(ctx, C['dough'], a=covered)
        if covered > .6:
            for i in range(9):  # pinch marks
                x = bx0 + 60 + i * 40
                line(ctx, [(x - 9, by0 + 22), (x, by0 + 13), (x + 9, by0 + 22)], 2.2)
            line(ctx, [(bx0 + 30, by1 - 26), (bx1 - 30, by1 - 22)], 1.6, C['dough_d'])
        ctx.restore()
    # collar roll
    ellipse(ctx, cx + 52, cy, 34, 64); fill_stroke(ctx, C['dough'])
    if boots_on:
        boots(ctx, bx1 - 30, by0 + 30)
    # head: hat (left) + face (right)
    ctx.save(); ellipse(ctx, cx - 6, cy, 62, 64); ctx.clip()
    ctx.rectangle(cx - 80, cy - 80, 160, 160); col(ctx, C['skin']); ctx.fill()
    ctx.rectangle(cx - 80, cy - 80, 66, 160); col(ctx, C['hat']); ctx.fill()
    ctx.rectangle(cx - 20, cy - 80, 16, 160); fill_stroke(ctx, C['hatband'], 2.2)
    for i in range(5):  # chevrons
        y = cy - 46 + i * 23
        line(ctx, [(cx - 38, y - 7), (cx - 50, y), (cx - 38, y + 7)], 2.6, C['hatband'])
    # freckles
    for (fx, fy) in [(10, -38), (16, -32), (12, 30), (18, 36), (40, -8), (42, 6)]:
        ellipse(ctx, cx + fx, cy + fy, 1.8, 1.8); col(ctx, C['skin_d']); ctx.fill()
    if frozen > 0:
        ctx.rectangle(cx - 80, cy - 80, 160, 160); col(ctx, (0.55, 0.7, 1.0), 0.35 * frozen); ctx.fill()
    ctx.restore()
    ellipse(ctx, cx - 6, cy, 62, 64); col(ctx, OUT); ctx.set_line_width(LW); ctx.stroke()
    ellipse(ctx, cx - 70, cy, 14, 16); fill_stroke(ctx, C['hatband'])  # pompom
    # glasses + eyes (stacked vertically because he lies on his back)
    for ey in (cy - 30, cy + 30):
        ellipse(ctx, cx + 20, ey, 23, 23); fill_stroke(ctx, C['eye'], 3.4)
        ellipse(ctx, cx + 20, ey, 23, 23); col(ctx, C['glass']); ctx.set_line_width(2.2); ctx.stroke()
        if blink > .5:
            line(ctx, [(cx + 20, ey - 18), (cx + 20, ey + 18)], 2.6)
        else:
            ellipse(ctx, cx + 26 + look * 6, ey + 4, 4.5, 4.5); col(ctx, OUT); ctx.fill()
    line(ctx, [(cx + 20, cy - 7), (cx + 20, cy + 7)], 2.4, C['glass'])
    # nose + mouth
    line(ctx, [(cx + 42, cy - 4), (cx + 47, cy + 2), (cx + 42, cy + 6)], 2)
    if mouth == 'flat':
        line(ctx, [(cx + 58, cy - 8), (cx + 58, cy + 8)], 2.4)
    elif mouth == 'open':
        ellipse(ctx, cx + 58, cy, 6, 9); fill_stroke(ctx, C['mouth'], 2)
    elif mouth == 'wobble':
        line(ctx, [(cx + 58, cy - 9), (cx + 55, cy - 3), (cx + 59, cy + 3), (cx + 56, cy + 9)], 2.2)
    if snot:
        ellipse(ctx, cx + 48, cy + 1, 9, 4); fill_stroke(ctx, (0.75, 0.85, 1.0), 1.6)
    if sweat > 0:
        ellipse(ctx, cx + 10, cy - 62, 4, 7); fill_stroke(ctx, (0.75, 0.85, 1.0), 1.6, a=sweat)


def babka_head(ctx, cx, cy, s=1.0, mouth=0.0, look=0.0, blink=0.0, smile=False):
    """Head in a thick white headscarf. s=1 -> hood ~190 wide. (cx,cy) = hood centre."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    lw = LW / s * 1.15
    # hood
    ctx.move_to(-92, 70); ctx.curve_to(-104, -20, -86, -112, 0, -114)
    ctx.curve_to(86, -112, 104, -20, 92, 70)
    ctx.curve_to(90, 104, 60, 118, 0, 118); ctx.curve_to(-60, 118, -90, 104, -92, 70); ctx.close_path()
    fill_stroke(ctx, C['scarf'], lw)
    # face
    ellipse(ctx, 0, 20, 59, 66); fill_stroke(ctx, C['skin'], lw)
    # hood front edge overlapping the forehead
    ctx.move_to(-70, -10); ctx.curve_to(-66, -78, 66, -78, 70, -10)
    ctx.curve_to(60, -60, -60, -60, -70, -10); ctx.close_path(); fill_stroke(ctx, C['scarf'], lw * .8)
    rnd = random.Random(5)
    for i in range(22):  # beaded band along the scarf edge
        a = math.pi * (1.0 + i / 21.0)
        r = 74 + rnd.uniform(-5, 5)
        ellipse(ctx, r * math.cos(a), -6 + r * 0.95 * math.sin(a), 4.6, 4.6)
        col(ctx, C['dot_y'] if i % 5 == 2 else C['dot_b']); ctx.fill()
    # glasses
    for ex in (-28, 28):
        ellipse(ctx, ex, 10, 24, 24); fill_stroke(ctx, C['eye'], lw)
        ellipse(ctx, ex, 10, 21, 21); col(ctx, (0.62, 0.40, 0.20)); ctx.set_line_width(5.5); ctx.stroke()
        if blink > .5:
            line(ctx, [(ex - 12, 10), (ex + 12, 10)], 2.6)
        else:
            ellipse(ctx, ex + 4 + look * 6, 10, 4.8, 4.8); col(ctx, OUT); ctx.fill()
    line(ctx, [(-6, 8), (6, 8)], 3.4, (0.62, 0.40, 0.20))
    # nose, cheeks
    ctx.move_to(-2, 30); ctx.curve_to(10, 38, 8, 46, -4, 46); col(ctx, OUT); ctx.set_line_width(2.2); ctx.stroke()
    for sx in (-1, 1):
        ctx.move_to(sx * 50, 36); ctx.curve_to(sx * 56, 46, sx * 54, 54, sx * 46, 60)
        col(ctx, C['skin_d']); ctx.set_line_width(2); ctx.stroke()
        ctx.move_to(sx * 40, 34); ctx.curve_to(sx * 44, 40, sx * 44, 44, sx * 40, 48)
        ctx.stroke()
    # mouth
    if mouth > 0.12:
        ctx.move_to(-15, 62); ctx.curve_to(-12, 62 + 16 * mouth + 6, 12, 62 + 16 * mouth + 6, 15, 62)
        ctx.curve_to(5, 66, -5, 66, -15, 62); fill_stroke(ctx, C['mouth'], 2.2)
    elif smile:
        ctx.move_to(-13, 62); ctx.curve_to(-5, 70, 5, 70, 13, 62); col(ctx, OUT); ctx.set_line_width(2.4); ctx.stroke()
    else:
        line(ctx, [(-9, 66), (9, 66)], 2.4)
    ctx.restore()


def _cape(ctx, lw):
    """cape + apron + collar + bow in bust units (head hood ~190 wide, hood centre at 0,0)."""
    ctx.move_to(-78, 108); ctx.curve_to(-150, 118, -178, 160, -190, 230)
    ctx.line_to(-215, 560); ctx.line_to(215, 560); ctx.line_to(190, 230)
    ctx.curve_to(178, 160, 150, 118, 78, 108); ctx.close_path(); fill_stroke(ctx, C['coat'], lw)
    ctx.rectangle(-78, 168, 156, 400); fill_stroke(ctx, C['apron'], lw)
    line(ctx, [(-150, 200), (-158, 520)], lw * .8, C['coat_d'])
    line(ctx, [(150, 200), (158, 520)], lw * .8, C['coat_d'])
    # fur collar
    ctx.move_to(-88, 104); ctx.curve_to(-40, 132, 40, 132, 88, 104)
    ctx.curve_to(80, 128, 40, 148, 0, 148); ctx.curve_to(-40, 148, -80, 128, -88, 104); ctx.close_path()
    fill_stroke(ctx, (0.85, 0.79, 0.68), lw)
    # bow
    poly(ctx, [(0, 132), (-44, 206), (-18, 214)]); fill_stroke(ctx, C['scarf'], lw * .8)
    poly(ctx, [(0, 132), (44, 206), (18, 214)]); fill_stroke(ctx, C['scarf'], lw * .8)
    poly(ctx, [(-20, 122), (20, 122), (13, 142), (-13, 142)]); fill_stroke(ctx, C['scarf'], lw * .8)


def babka_full(ctx, x, feet, h=430, arm=None, mouth=0.0, sheet=None, blink=0.0):
    """Full-body grandma. x centre, feet y, height h (top of hood to feet)."""
    s = h / 430
    # in bust units the figure is hood top -114 .. feet ~ +560 => 674 units tall
    u = h / 680
    hx, hy = x, feet - 560 * u
    ctx.save(); ctx.translate(hx, hy); ctx.scale(u, u)
    for dx in (-60, 14):
        rrect(ctx, dx, 520, 46, 44, 8); fill_stroke(ctx, C['boot'], LW / u)
    _cape(ctx, LW / u)
    rrect(ctx, 150, 170, 52, 290, 24); fill_stroke(ctx, C['coat'], LW / u)  # left arm (hangs)
    if arm is None:
        rrect(ctx, -202, 170, 52, 290, 24); fill_stroke(ctx, C['coat'], LW / u)
    ctx.restore()
    if arm is not None:
        ang, ln = arm
        sx, sy = hx - 165 * u, hy + 190 * u
        ex, ey = sx + math.cos(ang) * ln * s, sy + math.sin(ang) * ln * s
        line(ctx, [(sx, sy), (ex, ey)], 50 * u + 2 * LW, OUT)
        line(ctx, [(sx, sy), (ex, ey)], 50 * u, C['coat'])
        ellipse(ctx, ex + math.cos(ang) * 14 * u, ey + math.sin(ang) * 14 * u, 22 * u, 18 * u, ang)
        fill_stroke(ctx, C['skin'])
    if sheet is not None:
        x0, y0, x1, y1 = sheet
        rrect(ctx, x0, y0, x1 - x0, y1 - y0, 14); fill_stroke(ctx, C['dough'])
    babka_head(ctx, hx, hy, u, mouth=mouth, blink=blink)


def babka_bust(ctx, cx, cy, s=1.0, mouth=0.0, blink=0.0, look=0.0, fingers=0, smile=False):
    """Close-up: hood centre at (cx,cy); s=1 -> hood ~350 px wide."""
    u = 1.84 * s
    ctx.save(); ctx.translate(cx, cy); ctx.scale(u, u)
    _cape(ctx, 4.2 / u)
    ctx.restore()
    babka_head(ctx, cx, cy, u, mouth=mouth, blink=blink, look=look, smile=smile)
    if fingers:
        ctx.save(); ctx.translate(cx - 215 * s, cy + 600 * s); ctx.scale(s, s)
        for i in range(fingers):
            rrect(ctx, -32 + i * 34, -115, 32, 115, 16); fill_stroke(ctx, C['skin'], 4)
        rrect(ctx, -40, -20, 110 if fingers > 1 else 90, 120, 26); fill_stroke(ctx, C['skin'], 4)
        rrect(ctx, 50, 30, 64, 26, 13); fill_stroke(ctx, C['skin'], 4)
        ctx.restore()


def khukhlik(ctx, x, y, r=30, seed=1, mouth='smile', look=(0, 0), spoon=True, legs=True,
             step=0.0, dark=False, talk=0.0, bowl=False, lw=None):
    """Hairy ball creature; (x,y) = body centre; r = body radius."""
    lw = lw or max(1.6, r * 0.035)
    rnd = random.Random(seed)
    body = (0.08, 0.07, 0.1) if dark else C['kh']
    fur = (0.03, 0.03, 0.05) if dark else C['kh_d']
    if spoon:
        sx = x + r * 1.05
        line(ctx, [(sx, y + r * 1.15), (sx + r * .05, y - r * 1.5)], r * .14 + lw * 2, OUT)
        line(ctx, [(sx, y + r * 1.15), (sx + r * .05, y - r * 1.5)], r * .14, C['spoon'])
        ellipse(ctx, sx + r * .07, y - r * 1.95, r * .34, r * .5); fill_stroke(ctx, C['spoon'], lw)
        ellipse(ctx, sx + r * .02, y - r * 2.02, r * .13, r * .28); col(ctx, (1, 1, 1), .5); ctx.fill()
    if legs:
        for i, dx in enumerate((-0.42, 0.22)):
            lift = math.sin(step * math.pi * 2 + i * math.pi) * r * .08 if step else 0
            ctx.rectangle(x + dx * r, y + r * .75 - lift, r * .22, r * .5); fill_stroke(ctx, fur, lw)
            ctx.rectangle(x + dx * r - r * .07, y + r * 1.18 - lift, r * .38, r * .24); fill_stroke(ctx, C['boot'], lw)
    # outer fur spikes
    for i in range(34):
        a = rnd.uniform(0, 2 * math.pi); l = rnd.uniform(.12, .4)
        x0, y0 = x + math.cos(a) * r * .85, y + math.sin(a) * r * .85
        x1, y1 = x + math.cos(a + rnd.uniform(-.2, .2)) * r * (1 + l), y + math.sin(a) * r * (1 + l)
        line(ctx, [(x0, y0), (x1, y1)], max(1.5, r * .055), fur)
    ellipse(ctx, x, y, r, r); fill_stroke(ctx, body, lw * 1.1)
    for i in range(26 + int(r / 6)):  # inner fur
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(.25, .9)
        x0, y0 = x + math.cos(a) * r * d, y + math.sin(a) * r * d
        if abs(x0 - x) < r * .55 and -r * .45 < y0 - y < r * .2:
            continue
        line(ctx, [(x0, y0), (x0 + rnd.uniform(-.08, .08) * r, y0 + r * rnd.uniform(.12, .25))],
             max(1.2, r * .035), fur)
    if dark:
        for ex in (-.27, .27):
            ellipse(ctx, x + ex * r, y - .12 * r, r * .07, r * .07); col(ctx, (0.9, 0.9, 1), .8); ctx.fill()
        return
    for ex in (-.27, .27):
        ellipse(ctx, x + ex * r, y - .15 * r, r * .27, r * .27); fill_stroke(ctx, C['eye'], lw)
        ellipse(ctx, x + ex * r + look[0] * r * .08, y - .15 * r + look[1] * r * .08, r * .055, r * .055)
        col(ctx, OUT); ctx.fill()
    ellipse(ctx, x, y + .2 * r, r * .1, r * .075); col(ctx, (0.15, 0.08, 0.06)); ctx.fill()
    if talk > 0.15 or mouth == 'open':
        o = max(talk, .5 if mouth == 'open' else 0)
        ellipse(ctx, x, y + .45 * r, r * .2, r * (.05 + .1 * o)); fill_stroke(ctx, C['mouth'], lw)
    elif mouth == 'smile':
        ctx.move_to(x - r * .2, y + .4 * r); ctx.curve_to(x - r * .1, y + .5 * r, x + r * .1, y + .5 * r, x + r * .2, y + .4 * r)
        col(ctx, OUT); ctx.set_line_width(lw); ctx.stroke()
    elif mouth == 'o':
        ellipse(ctx, x, y + .45 * r, r * .07, r * .09); fill_stroke(ctx, (0.15, 0.06, 0.05), lw)


def bowl(ctx, x, y, w, t=0.0):
    rnd = random.Random(2)
    for i in range(6):
        ellipse(ctx, x - w * .38 + i * w * .15, y - 6, w * .09, w * .06); fill_stroke(ctx, C['dough'], 2)
    ctx.move_to(x - w / 2, y); ctx.curve_to(x - w / 2, y + w * .5, x + w / 2, y + w * .5, x + w / 2, y)
    ctx.close_path(); fill_stroke(ctx, C['dough_d'], 3.5)
    ellipse(ctx, x, y, w / 2, w * .06); fill_stroke(ctx, C['dough'], 3)
    for i in range(3):
        ph = (t * .8 + i / 3) % 1
        bx = x - w * .2 + i * w * .2
        ctx.move_to(bx, y - 20 - ph * 120)
        ctx.curve_to(bx + 20, y - 50 - ph * 120, bx - 20, y - 80 - ph * 120, bx, y - 110 - ph * 120)
        col(ctx, (1, 1, 1), .8 * (1 - ph)); ctx.set_line_width(4); ctx.stroke()


def moon(ctx, x, y, r=40):
    g = cairo.RadialGradient(x, y, r * .8, x, y, r * 2.4)
    g.add_color_stop_rgba(0, 1, .95, .9, .35); g.add_color_stop_rgba(1, 1, .95, .9, 0)
    ctx.arc(x, y, r * 2.4, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ellipse(ctx, x, y, r, r); col(ctx, C['moon']); ctx.fill()


def note(ctx, x, y, s=1.0, a=1.0):
    ellipse(ctx, x, y, 7 * s, 5.5 * s, -0.4); col(ctx, (1, 1, 1), a); ctx.fill()
    line(ctx, [(x + 6 * s, y - 2 * s), (x + 6 * s, y - 30 * s), (x + 16 * s, y - 22 * s)], 2.4 * s, (1, 1, 1), a)
