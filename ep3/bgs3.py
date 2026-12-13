import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Detailed, more 'realistic' backgrounds for Варенье (kitchen + cellar), same layout as before."""
import random, math

S = 'stroke="#2b2420" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
S2 = 'stroke="#2b2420" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"'


def defs():
    return '''<defs>
<filter id="b6" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="b14" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="b30" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="30"/></filter>
<linearGradient id="log" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3a24"/><stop offset=".25" stop-color="#9a6a42"/>
<stop offset=".55" stop-color="#b07c50"/><stop offset=".85" stop-color="#7a5234"/><stop offset="1" stop-color="#3e2716"/></linearGradient>
<linearGradient id="plank" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6e4a30"/><stop offset=".5" stop-color="#8a5f3e"/><stop offset="1" stop-color="#6a452c"/></linearGradient>
<linearGradient id="white" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d9d2c4"/><stop offset=".4" stop-color="#f4efe4"/><stop offset="1" stop-color="#c9c0b0"/></linearGradient>
<linearGradient id="brass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a1e"/><stop offset=".35" stop-color="#f2c45c"/><stop offset=".55" stop-color="#ffe6a0"/><stop offset="1" stop-color="#9a6a24"/></linearGradient>
<linearGradient id="iron" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1c1c22"/><stop offset=".4" stop-color="#4a4a56"/><stop offset="1" stop-color="#16161a"/></linearGradient>
<linearGradient id="curt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7a1f24"/><stop offset=".3" stop-color="#b8353a"/><stop offset=".6" stop-color="#8a2228"/><stop offset="1" stop-color="#c0393f"/></linearGradient>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1236"/><stop offset="1" stop-color="#2a3a6e"/></linearGradient>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity=".55"/><stop offset=".2" stop-color="#ffffff" stop-opacity=".15"/>
<stop offset=".8" stop-color="#ffffff" stop-opacity=".05"/><stop offset="1" stop-color="#ffffff" stop-opacity=".35"/></linearGradient>
<linearGradient id="barrel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4e321e"/><stop offset=".45" stop-color="#a0703e"/><stop offset="1" stop-color="#3e2716"/></linearGradient>
<linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3a2e"/><stop offset="1" stop-color="#231a14"/></linearGradient>
<linearGradient id="sack" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a7350"/><stop offset=".5" stop-color="#c9ad7c"/><stop offset="1" stop-color="#7a6444"/></linearGradient>
<radialGradient id="lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd27a" stop-opacity=".75"/><stop offset=".4" stop-color="#ffb35a" stop-opacity=".25"/><stop offset="1" stop-color="#ffb35a" stop-opacity="0"/></radialGradient>
<radialGradient id="fire" cx=".5" cy=".6" r=".6"><stop offset="0" stop-color="#fff2a0"/><stop offset=".4" stop-color="#ff9a2a"/><stop offset="1" stop-color="#6a1a0a"/></radialGradient>
<radialGradient id="vign" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#05040a" stop-opacity=".65"/></radialGradient>
</defs>'''


def log_wall(x0, y0, x1, y1, h=30, seed=1):
    rnd = random.Random(seed)
    s = ''
    y = y0
    while y < y1:
        s += f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" fill="url(#log)"/>'
        s += f'<path d="M{x0} {y + h} H{x1}" stroke="#2e1d10" stroke-width="3"/>'
        for _ in range(int((x1 - x0) / 70)):
            kx = rnd.uniform(x0, x1); ky = y + rnd.uniform(.35, .65) * h
            s += f'<ellipse cx="{kx:.0f}" cy="{ky:.0f}" rx="{rnd.uniform(3, 6):.1f}" ry="{rnd.uniform(2, 3.5):.1f}" fill="#4e321e" opacity=".8"/>'
            s += f'<path d="M{kx - 16:.0f} {ky:.0f} q16 -5 32 0" stroke="#5e3e26" stroke-width="1.5" fill="none" opacity=".7"/>'
        for _ in range(int((x1 - x0) / 40)):
            gx = rnd.uniform(x0, x1)
            s += f'<path d="M{gx:.0f} {y + h * .3:.0f} h{rnd.uniform(20, 60):.0f}" stroke="#6e4a30" stroke-width="1" opacity=".6"/>'
        # moss/caulk between logs
        s += f'<path d="M{x0} {y + h - 1} H{x1}" stroke="#7a6a3a" stroke-width="2" stroke-dasharray="6 9" opacity=".6"/>'
        y += h
    return s


def kitchen_svg():
    rnd = random.Random(7)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960">{defs()}'
    s += log_wall(0, 0, 540, 660, 30, 3)
    # ceiling beam + drying herbs + onion braid
    s += f'<rect x="-10" y="96" width="560" height="26" fill="url(#log)" {S}/>'
    for i, x in enumerate((210, 250, 300, 340, 380)):
        col = ['#6f8a4a', '#8a7a3a', '#5e7a44', '#9a6a3a', '#7a8a52'][i]
        s += f'<path d="M{x} 122 v14" stroke="#7a6a52" stroke-width="2"/>'
        s += f'<path d="M{x - 12} 136 L{x + 12} 136 L{x + 6} 196 L{x - 6} 196 Z" fill="{col}" {S2}/>'
        for j in range(5):
            s += f'<path d="M{x - 8 + j * 4} 140 l{(j - 2) * 2} 50" stroke="#3e4a28" stroke-width="1.2" opacity=".7"/>'
        s += f'<rect x="{x - 9}" y="134" width="18" height="6" fill="#c9ad7c" {S2}/>'
    for i in range(7):
        s += f'<ellipse cx="{456 + (i % 2) * 7}" cy="{134 + i * 20}" rx="11" ry="10" fill="#c98a3a" {S2}/><path d="M{450 + (i % 2) * 7} {128 + i * 20} q6 -6 12 0" stroke="#e8b060" stroke-width="2" fill="none"/>'
    # window: double frame, frost, night with branches
    s += f'<rect x="246" y="190" width="178" height="200" fill="url(#white)" {S}/>'
    s += f'<rect x="260" y="204" width="150" height="172" fill="url(#night)" {S}/>'
    s += '<circle cx="380" cy="238" r="16" fill="#f3ecd2"/><circle cx="380" cy="238" r="30" fill="#f3ecd2" opacity=".15"/>'
    s += '<path d="M262 300 Q300 280 330 300 Q350 286 408 296" stroke="#1a1426" stroke-width="5" fill="none"/>'
    s += '<path d="M290 290 l10 -26 M340 296 l14 -30 M372 294 l-6 -24" stroke="#1a1426" stroke-width="3" fill="none"/>'
    s += '<path d="M262 296 Q300 276 330 296 Q350 282 408 292" stroke="#eef3fb" stroke-width="3" fill="none"/>'
    for i in range(18):
        x, y = rnd.uniform(264, 406), rnd.uniform(208, 300)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.8, 1.8):.1f}" fill="#ffffff" opacity=".8"/>'
    for (fx, fy, d) in ((262, 376, 1), (408, 376, -1), (262, 210, 1), (408, 210, -1)):
        for k in range(6):
            a = (k / 5) * 1.4 + (0 if d > 0 else math.pi - 1.4)
            if fy < 300: a = -a
            s += f'<path d="M{fx} {fy} q{d * 20 * math.cos(a):.0f} {-18 * math.sin(abs(a)) if fy > 300 else 18 * math.sin(abs(a)):.0f} {d * 44 * math.cos(a):.0f} {(-40 if fy > 300 else 40) * math.sin(abs(a)):.0f}" stroke="#e8f4ff" stroke-width="2" fill="none" opacity=".75"/>'
    s += '<path d="M335 204 V376 M260 290 H410" stroke="#efe9dc" stroke-width="8"/>'
    s += f'<path d="M238 392 h194 l-10 14 h-174 Z" fill="url(#white)" {S}/>'
    # geranium on the sill
    s += f'<path d="M300 392 l4 -28 h28 l4 28 Z" fill="#b0563a" {S2}/>'
    for (gx, gy) in ((306, 348), (318, 340), (330, 350), (314, 356)):
        s += f'<circle cx="{gx}" cy="{gy}" r="7" fill="#d8323a" {S2}/>'
    s += f'<path d="M318 364 q-14 -6 -20 -18 M318 364 q14 -4 22 -16" stroke="#3e6a34" stroke-width="5" fill="none"/>'
    # curtains with folds + tieback
    s += f'<path d="M226 180 h214" stroke="#5a3a24" stroke-width="8"/>'
    for (x0, d) in ((226, 1), (440, -1)):
        s += f'<path d="M{x0} 180 q{d * 50} 110 {d * 14} 250 l{d * 40} 0 q{d * -16} -150 {d * 30} -250 Z" fill="url(#curt)" {S}/>'
        for j in range(3):
            s += f'<path d="M{x0 + d * (10 + j * 10)} 184 q{d * 20} 100 {d * 6} 236" stroke="#5a1418" stroke-width="2" fill="none" opacity=".7"/>'
        s += f'<path d="M{x0 + d * 4} 330 q{d * 30} 6 {d * 50} -2" stroke="#d9a441" stroke-width="5" fill="none"/>'
    # shelf with painted plates + hanging cups (under the window, right behind grandma)
    s += f'<rect x="250" y="478" width="200" height="12" fill="url(#plank)" {S}/>'
    s += f'<path d="M262 490 l12 0 l-12 22 Z M438 490 l-12 0 l12 22 Z" fill="#5a3a24" {S2}/>'
    for i, x in enumerate((276, 318, 360, 402)):
        s += f'<ellipse cx="{x}" cy="452" rx="19" ry="26" fill="#f4f1ea" {S2}/>'
        s += f'<ellipse cx="{x}" cy="452" rx="12" ry="17" fill="none" stroke="#2f5fb8" stroke-width="3"/>'
        s += f'<path d="M{x - 6} 452 q6 -10 12 0 q-6 10 -12 0" fill="#2f5fb8"/>' if i % 2 == 0 else f'<circle cx="{x}" cy="452" r="5" fill="#c0392f"/>'
    for x in (286, 330, 374, 418):
        s += f'<path d="M{x} 490 v8" stroke="#2b2420" stroke-width="2"/><path d="M{x - 9} 498 h18 l-3 16 h-12 Z" fill="#e8e2d6" {S2}/><path d="M{x - 7} 504 h14" stroke="#c0392f" stroke-width="3"/>'
    # wall clock with weights + embroidered towel on the right
    s += f'<rect x="470" y="420" width="50" height="66" rx="8" fill="url(#plank)" {S}/><circle cx="495" cy="448" r="17" fill="#f1ead7" {S2}/>'
    s += f'<path d="M495 448 V436 M495 448 L504 453" stroke="#2b2420" stroke-width="2.5"/><path d="M485 486 V560 M505 486 V540" stroke="#2b2420" stroke-width="1.5"/>'
    s += f'<rect x="479" y="560" width="12" height="20" fill="url(#brass)" {S2}/><rect x="499" y="540" width="12" height="20" fill="url(#brass)" {S2}/>'
    # russian stove (left) with shading, firebox glow, pots, oven fork
    s += f'<rect x="-10" y="250" width="180" height="460" fill="url(#white)" {S}/>'
    s += f'<rect x="-16" y="236" width="196" height="22" fill="#e2d9c6" {S}/>'
    s += f'<rect x="10" y="140" width="70" height="100" fill="url(#white)" {S}/>'
    s += '<rect x="-10" y="250" width="180" height="460" fill="#000" opacity=".06"/>'
    s += f'<path d="M30 560 Q66 500 102 560 L102 620 L30 620 Z" fill="#1a1210" {S}/>'
    s += '<ellipse cx="66" cy="600" rx="30" ry="16" fill="url(#fire)"/><circle cx="66" cy="590" r="70" fill="#ff8a3a" opacity=".22" filter="url(#b14)"/>'
    s += '<path d="M40 540 Q66 470 92 540" stroke="#3a2a22" stroke-width="10" fill="none" opacity=".35" filter="url(#b6)"/>'
    for (px, py, r) in ((44, 520, 18), (88, 524, 14)):
        s += f'<path d="M{px - r} {py} q0 {r * 1.3} {r} {r * 1.3} q{r} 0 {r} -{r * 1.3} Z" fill="url(#iron)" {S2}/><ellipse cx="{px}" cy="{py}" rx="{r}" ry="4" fill="#2a2a30" {S2}/>'
    s += f'<rect x="12" y="640" width="108" height="12" fill="#cfc6b4" {S2}/>'
    s += f'<path d="M150 420 L190 700" stroke="#5a3a24" stroke-width="7"/><path d="M140 420 q10 -16 20 0 M152 410 q-2 10 -4 14" stroke="#2b2420" stroke-width="4" fill="none"/>'
    for i in range(6):  # whitewash cracks
        x, y = rnd.uniform(0, 160), rnd.uniform(270, 690)
        s += f'<path d="M{x:.0f} {y:.0f} l{rnd.uniform(-8, 8):.0f} {rnd.uniform(6, 14):.0f} l{rnd.uniform(-6, 6):.0f} {rnd.uniform(4, 10):.0f}" stroke="#a89f8e" stroke-width="1.2" fill="none"/>'
    # kerosene lamp hanging + warm light
    s += '<ellipse cx="410" cy="420" rx="260" ry="260" fill="url(#lamp)"/>'
    s += f'<path d="M410 122 V306" stroke="#2b2420" stroke-width="2"/>'
    s += f'<path d="M392 306 h36 l-6 12 h-24 Z" fill="url(#brass)" {S2}/><path d="M398 318 q12 -10 24 0 q4 26 -12 30 q-16 -4 -12 -30 Z" fill="#fff4c8" opacity=".9" {S2}/>'
    s += f'<path d="M404 348 h12 l6 14 h-24 Z" fill="url(#brass)" {S2}/><path d="M410 334 q-4 -8 0 -14 q4 6 0 14" fill="#ff9a2a"/>'
    # floor planks
    s += '<rect y="660" width="540" height="300" fill="url(#plank)"/>'
    for i, x in enumerate(range(0, 560, 54)):
        s += f'<path d="M{x} 660 L{x - 40 + i * 6} 960" stroke="#3e2716" stroke-width="3"/>'
    # table with embroidered cloth, samovar, bread, cups
    s += f'<rect x="-10" y="700" width="560" height="44" fill="url(#plank)" {S}/>'
    s += f'<path d="M-10 696 H550 V770 H-10 Z" fill="#f4f1ea" {S}/>'
    s += '<path d="M-10 752 H550" stroke="#c0392f" stroke-width="6"/>'
    s += ''.join(f'<path d="M{x} 760 l6 -6 l6 6 l-6 6 Z" fill="#c0392f"/>' for x in range(0, 540, 18))
    s += ''.join(f'<path d="M{x} 770 v10" stroke="#c0392f" stroke-width="2"/>' for x in range(0, 540, 9))
    s += f'<rect x="-10" y="780" width="560" height="200" fill="#5a3a24" {S}/><rect x="-10" y="780" width="560" height="200" fill="#000" opacity=".25"/>'
    # samovar
    sx, sy = 468, 700
    s += f'<path d="M{sx - 34} {sy} h68 l-10 -10 h-48 Z" fill="url(#brass)" {S2}/>'
    s += f'<path d="M{sx - 46} {sy - 10} Q{sx - 54} {sy - 70} {sx - 34} {sy - 110} H{sx + 34} Q{sx + 54} {sy - 70} {sx + 46} {sy - 10} Z" fill="url(#brass)" {S}/>'
    s += f'<rect x="{sx - 22}" y="{sy - 134}" width="44" height="26" fill="url(#brass)" {S2}/><path d="M{sx - 10} {sy - 150} h20 l-4 16 h-12 Z" fill="url(#brass)" {S2}/>'
    s += f'<path d="M{sx - 50} {sy - 90} q-18 0 -18 20 M{sx + 50} {sy - 90} q18 0 18 20" stroke="#2b2420" stroke-width="6" fill="none"/>'
    s += f'<path d="M{sx - 8} {sy - 40} h-24 v8 h18" fill="url(#brass)" {S2}/>'
    s += f'<path d="M{sx - 20} {sy - 96} v70" stroke="#fff8d8" stroke-width="5" opacity=".7"/>'
    # bread loaf + cup + jam jar
    s += f'<path d="M60 700 q40 -40 90 0 Z" fill="#c98a3a" {S}/><path d="M78 690 l8 -12 M98 684 l6 -12 M118 686 l4 -12" stroke="#8a5a20" stroke-width="3"/>'
    s += f'<path d="M180 700 h30 l-4 -26 h-22 Z" fill="#f4f1ea" {S2}/><path d="M184 684 h22" stroke="#2f5fb8" stroke-width="4"/>'
    s += f'<rect x="10" y="646" width="40" height="54" rx="7" fill="#dfe9f2" opacity=".8" {S2}/><rect x="14" y="664" width="32" height="34" rx="5" fill="#a81d34"/><rect x="8" y="640" width="44" height="10" fill="#c9a64a" {S2}/>'
    s += '<rect width="540" height="960" fill="url(#vign)"/>'
    return s + '</svg>'


def stone_wall(x0, y0, x1, y1, seed=3):
    rnd = random.Random(seed)
    s = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#231c28"/>'
    y = y0
    row = 0
    while y < y1:
        h = rnd.uniform(30, 42)
        x = x0 - (row % 2) * 30
        while x < x1:
            w = rnd.uniform(48, 82)
            c = rnd.choice(['#4a3f52', '#3f3548', '#544658', '#463c4e', '#4e4350'])
            s += f'<rect x="{x + 2:.0f}" y="{y + 2:.0f}" width="{w - 4:.0f}" height="{h - 4:.0f}" rx="7" fill="{c}"/>'
            s += f'<path d="M{x + 6:.0f} {y + 6:.0f} h{w - 16:.0f}" stroke="#6a5e72" stroke-width="3" opacity=".6"/>'
            s += f'<path d="M{x + 6:.0f} {y + h - 5:.0f} h{w - 12:.0f}" stroke="#1e1824" stroke-width="3" opacity=".6"/>'
            if rnd.random() < .3:
                s += f'<circle cx="{x + rnd.uniform(10, w - 10):.0f}" cy="{y + rnd.uniform(8, h - 8):.0f}" r="{rnd.uniform(1.5, 3):.1f}" fill="#2a2230"/>'
            if rnd.random() < .12:
                s += f'<path d="M{x + w * .3:.0f} {y + 4:.0f} l4 10 l-3 8" stroke="#2a2230" stroke-width="1.5" fill="none"/>'
            x += w
        y += h; row += 1
    return s


def jar(x, y, w, kind, rnd):
    h = w * 1.35
    col, k = kind
    s = f'<rect x="{x - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{w * .18:.1f}" fill="#cfd9e6" opacity=".45" {S2}/>'
    s += f'<rect x="{x - w / 2 + 3:.1f}" y="{y - h * .8:.1f}" width="{w - 6:.1f}" height="{h * .8 - 3:.1f}" rx="{w * .14:.1f}" fill="{col}" opacity=".92"/>'
    if k == 'cuc':
        for i in range(3):
            s += f'<rect x="{x - w * .32 + i * w * .22:.1f}" y="{y - h * .74:.1f}" width="{w * .16:.1f}" height="{h * .6:.1f}" rx="{w * .08:.1f}" fill="#4e7a34" {S2}/>'
            s += f'<circle cx="{x - w * .25 + i * w * .22:.1f}" cy="{y - h * .5:.1f}" r="1.5" fill="#2e4a1e"/>'
        s += f'<path d="M{x - w * .2:.1f} {y - h * .7:.1f} l4 10 M{x + w * .15:.1f} {y - h * .6:.1f} l-3 8" stroke="#c9d26a" stroke-width="2"/>'
    elif k == 'mush':
        for i in range(4):
            cx, cy = x - w * .25 + (i % 2) * w * .3 + rnd.uniform(-3, 3), y - h * .2 - (i // 2) * h * .3
            s += f'<path d="M{cx - w * .14:.1f} {cy:.1f} q{w * .14:.1f} -{w * .2:.1f} {w * .28:.1f} 0 Z" fill="#6a3a1e" {S2}/><rect x="{cx - 2:.1f}" y="{cy:.1f}" width="4" height="{w * .12:.1f}" fill="#e8dcc0"/>'
    elif k == 'tom':
        for i in range(4):
            s += f'<circle cx="{x - w * .2 + (i % 2) * w * .4:.1f}" cy="{y - h * .25 - (i // 2) * h * .3:.1f}" r="{w * .17:.1f}" fill="#d8402a" {S2}/>'
    else:
        for i in range(5):
            s += f'<circle cx="{x - w * .3 + rnd.uniform(0, w * .6):.1f}" cy="{y - h * rnd.uniform(.12, .65):.1f}" r="{w * .08:.1f}" fill="#ffffff" opacity=".22"/>'
    s += f'<rect x="{x - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{w * .18:.1f}" fill="url(#glass)"/>'
    lid = rnd.choice(['#d9d9d9', '#c9a64a', 'cloth'])
    if lid == 'cloth':
        c2 = rnd.choice(['#c0392f', '#3d6aa8', '#d9a441'])
        s += f'<path d="M{x - w * .55:.1f} {y - h + 4:.1f} q{w * .55:.1f} -18 {w * 1.1:.1f} 0 l-4 12 q{-w * .5:.1f} 6 {-w + 8:.1f} 0 Z" fill="{c2}" {S2}/>'
        s += f'<path d="M{x - w * .45:.1f} {y - h + 10:.1f} h{w * .9:.1f}" stroke="#f1ead7" stroke-width="2"/>'
    else:
        s += f'<rect x="{x - w * .44:.1f}" y="{y - h - 9:.1f}" width="{w * .88:.1f}" height="13" rx="3" fill="{lid}" {S2}/>'
    if rnd.random() < .6:  # paper label
        s += f'<rect x="{x - w * .3:.1f}" y="{y - h * .5:.1f}" width="{w * .6:.1f}" height="{h * .22:.1f}" fill="#efe6cc" {S2}/>'
        s += f'<path d="M{x - w * .22:.1f} {y - h * .43:.1f} q{w * .1:.1f} -4 {w * .2:.1f} 0 t{w * .2:.1f} 0" stroke="#5a3a2a" stroke-width="1.5" fill="none"/>'
    s += f'<path d="M{x - w * .3:.1f} {y - h * .88:.1f} v{h * .55:.1f}" stroke="#ffffff" stroke-width="3.5" opacity=".6"/>'
    return s


KINDS = [('#7aa34f', 'cuc'), ('#b07a3a', 'mush'), ('#c0392f', 'jam'), ('#7a3a5a', 'comp'), ('#e3b65c', 'apri'), ('#e8a07a', 'tom')]


def cellar_svg(hatch_open=True):
    rnd = random.Random(5)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960">{defs()}'
    s += stone_wall(0, 0, 540, 840, 4)
    # ceiling beams + hanging roots
    for y in (0, 0):
        pass
    s += f'<rect x="-10" y="-6" width="560" height="46" fill="url(#log)" {S}/>'
    for x in (210, 330, 450):
        s += f'<rect x="{x}" y="36" width="34" height="18" fill="#3e2716" {S2}/>'
    for i in range(9):
        x = 230 + i * 34 + rnd.uniform(-8, 8)
        s += f'<path d="M{x:.0f} 40 q{rnd.uniform(-10, 10):.0f} 30 {rnd.uniform(-6, 6):.0f} {rnd.uniform(40, 90):.0f}" stroke="#5a4636" stroke-width="2" fill="none"/>'
    # hatch + light beam
    if hatch_open:
        s += '<path d="M40 30 L190 30 L270 330 L-20 330 Z" fill="#ffd27a" opacity=".16"/>'
        s += '<path d="M60 30 L170 30 L230 260 L10 260 Z" fill="#ffe7a8" opacity=".12" filter="url(#b14)"/>'
        s += f'<rect x="40" y="-6" width="150" height="40" fill="#ffd98a" {S}/>'
        for i in range(14):
            s += f'<circle cx="{rnd.uniform(40, 220):.0f}" cy="{rnd.uniform(40, 320):.0f}" r="{rnd.uniform(1, 2.2):.1f}" fill="#fff2c0" opacity=".7"/>'
    else:
        s += f'<rect x="40" y="-6" width="150" height="40" fill="#4a3020" {S}/><path d="M56 14 h118" stroke="#2b2420" stroke-width="3"/>'
        s += '<path d="M44 34 h142" stroke="#ffd98a" stroke-width="2" opacity=".5"/>'
    # ladder with shading
    for x in (70, 150):
        s += f'<rect x="{x}" y="20" width="14" height="830" fill="url(#plank)" {S}/>'
    for y in range(70, 830, 66):
        s += f'<rect x="76" y="{y}" width="82" height="11" fill="url(#plank)" {S2}/><path d="M78 {y + 2} h78" stroke="#b08458" stroke-width="2"/>'
    # onion braid + garlic
    for i in range(8):
        s += f'<ellipse cx="{252 + (i % 2) * 8}" cy="{60 + i * 24}" rx="13" ry="12" fill="#c98a3a" {S2}/><path d="M{246 + (i % 2) * 8} {54 + i * 24} q6 -6 12 0" stroke="#e8b060" stroke-width="2" fill="none"/>'
    for i in range(5):
        s += f'<circle cx="{492 + (i % 2) * 8}" cy="{70 + i * 20}" r="9" fill="#eee6d6" {S2}/>'
    # cobwebs
    s += '<g stroke="#c9c6c2" stroke-width="1.5" fill="none" opacity=".55">'
    for (cx, cy, sx) in ((540, 40, -1), (200, 40, 1)):
        for k in range(5):
            a = k / 4 * (math.pi / 2)
            s += f'<path d="M{cx} {cy} L{cx + sx * 70 * math.cos(a):.0f} {cy + 70 * math.sin(a):.0f}"/>'
        for r in (20, 38, 56):
            s += f'<path d="M{cx + sx * r} {cy} Q{cx + sx * r * .8:.0f} {cy + r * .8:.0f} {cx} {cy + r}"/>'
    s += '</g>'
    # shelves (3 tiers), thick planks with brackets & shadows
    for i, y in enumerate((330, 520, 710)):
        s += f'<rect x="196" y="{y + 12}" width="346" height="22" fill="#000" opacity=".25" filter="url(#b6)"/>'
        s += f'<rect x="196" y="{y}" width="346" height="16" fill="url(#plank)" {S}/>'
        s += f'<path d="M206 {y + 16} l16 0 l-16 30 Z M524 {y + 16} l-16 0 l16 30 Z" fill="#5a3a24" {S2}/>'
        x = 220
        while x < 524:
            w = rnd.uniform(30, 46)
            if not (i == 1 and 245 < x < 480):
                s += jar(x + w / 2, y, w, rnd.choice(KINDS), rnd)
            x += w + rnd.uniform(3, 9)
    # floor: dirt, pebbles, crate of potatoes, barrel, sacks
    s += '<rect y="830" width="540" height="130" fill="url(#dirt)"/>'
    for _ in range(40):
        s += f'<ellipse cx="{rnd.uniform(0, 540):.0f}" cy="{rnd.uniform(840, 960):.0f}" rx="{rnd.uniform(2, 5):.1f}" ry="{rnd.uniform(1, 3):.1f}" fill="#5a4a3a" opacity=".7"/>'
    s += f'<rect x="300" y="760" width="124" height="150" rx="34" fill="url(#barrel)" {S}/>'
    s += f'<path d="M300 790 h124 M300 880 h124" stroke="#2a2a30" stroke-width="8"/><ellipse cx="362" cy="764" rx="56" ry="10" fill="#6e4a30" {S2}/>'
    for x in range(316, 420, 18):
        s += f'<path d="M{x} 770 q2 70 0 130" stroke="#3e2716" stroke-width="1.5" opacity=".6"/>'
    s += f'<path d="M420 910 q16 -92 60 -110 q56 12 60 110 Z" fill="url(#sack)" {S}/><path d="M462 806 l20 -20 l16 18" fill="none" {S}/>'
    s += f'<path d="M440 860 q30 8 70 0" stroke="#7a6444" stroke-width="2" fill="none"/>'
    s += f'<rect x="196" y="840" width="96" height="70" fill="url(#plank)" {S}/><path d="M196 862 h96 M196 886 h96" stroke="#3e2716" stroke-width="2"/>'
    for i in range(7):
        s += f'<ellipse cx="{210 + (i % 4) * 22 + (i // 4) * 10}" cy="{836 - (i // 4) * 12}" rx="12" ry="9" fill="#b08a5a" {S2}/>'
    # damp stains / drip
    s += '<path d="M330 80 q-10 80 6 160 q-30 -60 -6 -160" fill="#1a1420" opacity=".35"/>'
    s += '<rect width="540" height="960" fill="url(#vign)"/>'
    return s + '</svg>'


if __name__ == '__main__':
    open(REPO + '/ep3/kitchen.svg', 'w').write(kitchen_svg())
    open(REPO + '/ep3/cellar_lit.svg', 'w').write(cellar_svg(True))
    open(REPO + '/ep3/cellar_dark.svg', 'w').write(cellar_svg(False))
