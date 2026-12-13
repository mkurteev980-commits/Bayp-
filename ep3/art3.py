import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Варенье: new assets in the Storozhka manner."""
import sys, random, math
sys.path.insert(0, REPO + '/ep2')
import chars as C
ST = C.ST
SA = 'stroke="#2b2420" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
DEFS = ('<defs><filter id="b10" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="10"/></filter>'
        '<filter id="b25" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="25"/></filter>'
        '<pattern id="stone" width="60" height="34" patternUnits="userSpaceOnUse"><rect width="60" height="34" fill="#3a3040"/>'
        '<path d="M0 33 H60 M30 0 V17 M0 17 H60 M10 17 V34 M50 17 V34" stroke="#2a2230" stroke-width="3"/></pattern>'
        '<linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3a30"/><stop offset="1" stop-color="#2e241d"/></linearGradient></defs>')

JAR_FILLS = [('#7aa34f', 'cuc'), ('#c98a3a', 'mush'), ('#c0392f', 'jam'), ('#7a3a5a', 'comp'), ('#e3b65c', 'apri')]


def small_jar(x, y, w, kind, rnd):
    """jar with bottom-centre at x,y and width w (bg units)."""
    h = w * 1.35
    col, k = kind
    s = f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" rx="{w * .18}" fill="#dfe9f2" opacity=".55" {SA}/>'
    s += f'<rect x="{x - w / 2 + 4}" y="{y - h * .78}" width="{w - 8}" height="{h * .78 - 4}" rx="{w * .14}" fill="{col}" stroke="none" opacity=".9"/>'
    if k == 'cuc':
        for i in range(3):
            s += f'<rect x="{x - w * .3 + i * w * .2}" y="{y - h * .7}" width="{w * .14}" height="{h * .55}" rx="{w * .07}" fill="#4e7a34" stroke="#2b2420" stroke-width="2"/>'
    elif k == 'mush':
        for i in range(3):
            cx, cy = x - w * .22 + i * w * .22, y - h * .25 - (i % 2) * h * .25
            s += f'<path d="M{cx - w * .12} {cy} q{w * .12} -{w * .16} {w * .24} 0 Z" fill="#7a4a26" stroke="#2b2420" stroke-width="2"/>'
    else:
        for i in range(4):
            s += f'<circle cx="{x - w * .25 + rnd.uniform(0, w * .5):.1f}" cy="{y - h * rnd.uniform(.15, .6):.1f}" r="{w * .07:.1f}" fill="#ffffff" opacity=".25"/>'
    s += f'<rect x="{x - w * .42}" y="{y - h - 10}" width="{w * .84}" height="14" rx="3" fill="{rnd.choice(["#d9d9d9", "#c9a64a", "#b0453a"])}" {SA}/>'
    s += f'<path d="M{x - w * .3} {y - h * .85} v{h * .6}" stroke="#ffffff" stroke-width="4" opacity=".55"/>'
    return s


def cellar_svg(hatch_open=True):
    rnd = random.Random(5)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960">{DEFS}<rect width="540" height="960" fill="url(#stone)"/>'
    s += '<rect y="820" width="540" height="140" fill="url(#dirt)"/>'
    # hatch + ladder (top left)
    if hatch_open:
        s += '<path d="M40 0 L190 0 L230 260 L0 260 Z" fill="#ffcf72" opacity=".18"/>'
        s += f'<rect x="40" y="-10" width="150" height="40" fill="#ffd98a" {SA}/>'
    else:
        s += f'<rect x="40" y="-10" width="150" height="40" fill="#5a3a24" {SA}/><path d="M60 10 h110" stroke="#2b2420" stroke-width="3"/>'
        s += '<path d="M60 26 h110" stroke="#ffd98a" stroke-width="2" opacity=".6"/>'
    for x in (70, 150):
        s += f'<rect x="{x}" y="20" width="12" height="820" fill="#6b4630" {SA}/>'
    for y in range(70, 820, 70):
        s += f'<rect x="76" y="{y}" width="80" height="10" fill="#7a5234" {SA}/>'
    # onion braid + cobweb
    for i in range(7):
        s += f'<ellipse cx="{250 + (i % 2) * 8}" cy="{40 + i * 26}" rx="13" ry="12" fill="#c98a3a" {SA}/>'
    s += '<path d="M540 0 L470 0 Q500 40 540 70 M540 30 Q505 20 490 0 M540 50 Q515 40 482 10" stroke="#c9c6c2" stroke-width="2" fill="none" opacity=".7"/>'
    # shelves (3 tiers) right side
    for i, y in enumerate((330, 520, 710)):
        s += f'<rect x="200" y="{y}" width="340" height="14" fill="#7a5234" {SA}/>'
        s += f'<rect x="210" y="{y + 14}" width="10" height="40" fill="#5a3a24" {SA}/><rect x="520" y="{y + 14}" width="10" height="40" fill="#5a3a24" {SA}/>'
        x = 222
        while x < 520:
            w = rnd.uniform(30, 44)
            if not (i == 1 and 260 < x < 470):   # free space for the special jars
                s += small_jar(x + w / 2, y, w, rnd.choice(JAR_FILLS), rnd)
            x += w + rnd.uniform(4, 10)
    # barrel + potato sack on the floor
    s += (f'<rect x="300" y="760" width="120" height="140" rx="30" fill="#8a5a36" {SA}/><path d="M300 790 h120 M300 870 h120" stroke="#3a2a1e" stroke-width="7"/>'
          f'<path d="M420 900 q20 -80 60 -100 q50 10 50 100 Z" fill="#b59a6a" {SA}/><path d="M462 810 l20 -18 l14 16" fill="none" stroke="#2b2420" stroke-width="3"/>')
    s += '</svg>'
    return s


def kitchen_svg():
    s = open(REPO + '/ep2/bed_room.svg').read()
    s = s.replace('</svg>', '')
    # big table in the foreground
    s += (f'<rect x="-10" y="700" width="560" height="40" fill="#8a5a36" {SA}/><rect x="-10" y="740" width="560" height="240" fill="#6b4630" {SA}/>'
          '<path d="M-10 712 H550" stroke="#a87a50" stroke-width="4"/>'
          f'<rect x="20" y="640" width="50" height="62" rx="8" fill="#dfe9f2" opacity=".8" {SA}/><rect x="24" y="660" width="42" height="40" rx="6" fill="#c0392f"/>'
          f'<ellipse cx="460" cy="690" rx="60" ry="16" fill="#c0392f" {SA}/><path d="M410 690 q50 -40 100 0" fill="#8a2a24" {SA}/>')
    return s + '</svg>'


def misha_in_jar(look=(0, 0), blink=0, mouth='flat', fog=0.0, lid=True, jam=1.0, cheeks=False, press=False):
    """viewBox 0 0 220 320: big jar, Misha squeezed inside with raspberries."""
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 320">{ST}'
    s += '<rect x="14" y="40" width="192" height="276" rx="36" fill="#e8f0f8" opacity=".55"/>'
    # Misha: sweater body + head (scaled)
    import cast3 as K
    s += K.vanya_body()
    s += f'<g transform="translate(110 150) scale(0.78) translate(-160 -166)">{K.vanya_head(blink, look, mouth, 0, cheeks)}</g>'
    if press:
        s += '<ellipse cx="110" cy="190" rx="40" ry="10" fill="#f6cfa6" opacity=".6" stroke="none"/>'
    # jam
    top = 316 - 250 * jam
    s += f'<clipPath id="jj"><rect x="0" y="{top:.0f}" width="220" height="320"/></clipPath>'
    s += f'<g clip-path="url(#jj)"><rect x="18" y="44" width="184" height="268" rx="32" fill="#c0233a" opacity=".62" stroke="none"/>'
    rnd = random.Random(3)
    for _ in range(16):
        x, y = rnd.uniform(36, 184), rnd.uniform(70, 300)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="#a81d34" stroke="#2b2420" stroke-width="2"/>'
        s += f'<circle cx="{x - 3:.0f}" cy="{y - 3:.0f}" r="2" fill="#ff8a9a" stroke="none"/>'
    s += '</g>'
    if fog > 0:
        s += f'<rect x="18" y="44" width="184" height="268" rx="32" fill="#ffffff" opacity="{0.45 * fog:.2f}" stroke="none"/>'
    # glass outline + highlights
    s += '<rect x="14" y="40" width="192" height="276" rx="36" fill="none"/>'
    s += '<path d="M36 80 V280" stroke="#ffffff" stroke-width="9" opacity=".6"/><path d="M54 70 V140" stroke="#ffffff" stroke-width="5" opacity=".5"/>'
    s += '<path d="M40 40 Q40 20 60 18 H160 Q180 20 180 40" fill="#e8f0f8" opacity=".5"/>'
    if lid:
        s += '<rect x="34" y="4" width="152" height="30" rx="6" fill="#c9a64a"/><path d="M40 16 H180" stroke="#a5852f" stroke-width="3"/>'
        s += '<path d="M48 4 v30 M70 4 v30 M92 4 v30 M114 4 v30 M136 4 v30 M158 4 v30" stroke="#a5852f" stroke-width="2"/>'
    return s + '</g></svg>'


def ded_head(look=(0, 0), blink=0, mouth='flat', wet=True):
    """grandfather in the series style: bald with grey tufts, thick black round glasses, big beard (refined)."""
    px, py = look
    s = '<ellipse cx="36" cy="104" rx="13" ry="19" fill="#f0c9a4"/><ellipse cx="164" cy="104" rx="13" ry="19" fill="#f0c9a4"/>'
    s += '<path d="M34 96 q6 8 0 16 M166 96 q-6 8 0 16" stroke="#c98f6a" stroke-width="2" fill="none"/>'
    s += '<ellipse cx="100" cy="96" rx="62" ry="70" fill="#f0c9a4"/>'
    s += '<path d="M72 46 q28 -8 56 0 M78 58 q22 -6 44 0" stroke="#d9a580" stroke-width="2.5" fill="none"/>'  # forehead wrinkles
    s += '<ellipse cx="82" cy="40" rx="16" ry="7" fill="#ffffff" opacity=".35" stroke="none"/>'          # shine on the bald head
    s += '<path d="M40 96 q-12 -26 8 -42 q-2 16 6 22 Z M160 96 q12 -26 -8 -42 q2 16 -6 22 Z" fill="#e6e6ec"/>'
    s += '<path d="M44 80 q6 -10 14 -10 M156 80 q-6 -10 -14 -10" stroke="#b9b9c4" stroke-width="2" fill="none"/>'
    if wet:
        s += '<path d="M70 34 q4 14 -2 24 M100 28 q4 14 -2 22 M128 34 q4 14 -2 24" stroke="#b9c6d6" stroke-width="3" fill="none"/>'
    for cx in (76, 124):
        if blink:
            s += f'<path d="M{cx - 12} 96 Q{cx} 102 {cx + 12} 96" fill="none" stroke-width="3.5"/>'
        else:
            s += f'<circle cx="{cx}" cy="96" r="16" fill="#fff"/><circle cx="{cx + px * 6}" cy="{96 + py * 6}" r="6.5" fill="#2b2420" stroke="none"/>'
            s += f'<circle cx="{cx + 2.5 + px * 6}" cy="{93 + py * 6}" r="2.2" fill="#fff" stroke="none"/>'
        s += f'<circle cx="{cx}" cy="96" r="21" fill="none" stroke="#1f1b1b" stroke-width="8"/>'
        s += f'<path d="M{cx - 22} 66 q22 -14 44 0" stroke="#e6e6ec" stroke-width="11" fill="none"/>'
        s += f'<path d="M{cx - 20} 64 l4 -6 M{cx - 6} 60 l2 -7 M{cx + 8} 60 l-1 -7 M{cx + 20} 64 l-3 -6" stroke="#b9b9c4" stroke-width="2"/>'
    s += '<path d="M97 94 h6" stroke="#1f1b1b" stroke-width="7"/><path d="M55 96 h-14 M145 96 h14" stroke="#1f1b1b" stroke-width="4"/>'
    s += '<ellipse cx="100" cy="124" rx="15" ry="12" fill="#e0786a"/><circle cx="95" cy="120" r="3" fill="#fff" opacity=".6" stroke="none"/>'
    s += '<ellipse cx="58" cy="124" rx="12" ry="7" fill="#f08a78" opacity=".5" stroke="none"/><ellipse cx="142" cy="124" rx="12" ry="7" fill="#f08a78" opacity=".5" stroke="none"/>'
    # big beard with strands + curly moustache
    s += '<path d="M40 116 Q34 214 100 240 Q166 214 160 116 Q142 150 100 146 Q58 150 40 116 Z" fill="#e6e6ec"/>'
    s += '<path d="M60 156 q6 34 20 52 M80 162 q4 36 10 58 M100 168 v60 M120 162 q-4 36 -10 58 M140 156 q-6 34 -20 52" stroke="#c4c4cc" stroke-width="2.5" fill="none"/>'
    s += '<path d="M60 136 Q100 116 140 136 Q130 150 112 146 Q100 140 88 146 Q70 150 60 136 Z" fill="#d6d6dc"/>'
    s += '<path d="M62 138 q-10 4 -12 -6 M138 138 q10 4 12 -6" stroke="#2b2420" stroke-width="2.5" fill="none"/>'
    m = {'flat': '<path d="M88 154 q12 6 24 0" fill="none" stroke-width="3"/>',
         'o': '<ellipse cx="100" cy="156" rx="9" ry="11" fill="#7a2f2a"/>',
         'talk': '<ellipse cx="100" cy="156" rx="12" ry="7" fill="#7a2f2a"/>'}[mouth]
    return s + m


def compote_jar(look=(0, 0), blink=0, mouth='flat', reveal=0.0, press=0.0, shake=0.0):
    """viewBox 0 0 220 320; murky compote; ded's face pressed to the glass when reveal>0."""
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 320">{ST}<g transform="rotate({shake:.1f} 110 316)">'
    s += '<rect x="14" y="40" width="192" height="276" rx="36" fill="#e8f0f8" opacity=".55"/>'
    if reveal > 0:
        sc = 0.8 + 0.12 * press
        s += f'<g opacity="{min(1, reveal * 1.4):.2f}" transform="translate(110 {170 - 6 * press:.1f}) scale({sc:.2f}) translate(-100 -130)">{ded_head(look, blink, mouth)}</g>'
        if press > 0:
            s += f'<ellipse cx="110" cy="{150:.0f}" rx="{30 + 20 * press:.0f}" ry="{14 + 8 * press:.0f}" fill="#f0c9a4" opacity="{.35 * press:.2f}" stroke="none"/>'
    murk = 0.92 - 0.45 * reveal
    s += f'<rect x="18" y="62" width="184" height="250" rx="32" fill="#6a2c4a" opacity="{murk:.2f}" stroke="none"/>'
    rnd = random.Random(8)
    for _ in range(10):
        x, y = rnd.uniform(40, 180), rnd.uniform(90, 300)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(8, 14):.0f}" fill="#d9a441" opacity=".55" stroke="#2b2420" stroke-width="2"/>'
    s += '<rect x="14" y="40" width="192" height="276" rx="36" fill="none"/>'
    s += '<path d="M36 80 V280" stroke="#ffffff" stroke-width="9" opacity=".5"/>'
    s += '<rect x="34" y="4" width="152" height="30" rx="6" fill="#d9d9d9"/><path d="M40 16 H180" stroke="#a9a9a9" stroke-width="3"/>'
    return s + '</g></g></svg>'


def pogrebnitsa_svg(jaw=0.0, blink=0, tilt=0, point=0.0, candle=True, crop=None, sniff=0.0):
    """cellar creature: stooped, long neck, huge yellow eyes, hooked nose, sackcloth, ring of keys, candle."""
    vb = crop or (0, 0, 420, 900)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
    # body (sackcloth dress with patches)
    s += '<path d="M150 360 Q120 600 110 880 L330 880 Q320 600 280 360 Q215 330 150 360 Z" fill="#7a6a52"/>'
    s += '<rect x="170" y="520" width="44" height="40" fill="#5e5140" transform="rotate(-8 190 540)"/><rect x="240" y="640" width="40" height="46" fill="#8f7d60" transform="rotate(6 260 660)"/>'
    s += '<path d="M176 528 l30 4 M244 650 l30 -2" stroke="#2b2420" stroke-width="2" stroke-dasharray="4 4"/>'
    s += '<circle cx="290" cy="560" r="22" fill="none" stroke="#9a9aa6" stroke-width="6"/>'
    for a in (0.3, 1.0, 1.8):
        s += f'<path d="M{290 + 22 * math.cos(a):.0f} {560 + 22 * math.sin(a):.0f} l{6 * math.cos(a):.0f} {26:.0f} l8 0" stroke="#9a9aa6" stroke-width="5" fill="none"/>'
    # arms: left holds candle, right points (counting)
    s += '<path d="M156 380 Q100 500 120 600" stroke="#2b2420" stroke-width="30" fill="none"/><path d="M156 380 Q100 500 120 600" stroke="#7a6a52" stroke-width="22" fill="none"/>'
    s += '<circle cx="120" cy="606" r="16" fill="#b8c4a8"/>'
    if candle:
        s += '<circle cx="120" cy="540" r="60" fill="#ffcf72" opacity=".35" stroke="none"/>'
        s += '<rect x="110" y="560" width="20" height="44" fill="#f1ead7"/><path d="M120 560 q-10 -20 0 -34 q10 14 0 34 Z" fill="#ffb35a"/>'
    ang = -70 * point
    s += f'<g transform="rotate({ang:.0f} 270 380)"><path d="M270 380 Q320 500 300 620" stroke="#2b2420" stroke-width="30" fill="none"/><path d="M270 380 Q320 500 300 620" stroke="#7a6a52" stroke-width="22" fill="none"/>'
    s += '<circle cx="300" cy="628" r="16" fill="#b8c4a8"/><path d="M300 640 l4 46" stroke="#2b2420" stroke-width="12"/><path d="M300 640 l4 46" stroke="#b8c4a8" stroke-width="7"/>'
    s += '<path d="M290 642 l-8 30 M312 640 l10 26" stroke="#2b2420" stroke-width="10"/><path d="M290 642 l-8 30 M312 640 l10 26" stroke="#b8c4a8" stroke-width="5"/></g>'
    # long neck + head
    s += f'<g transform="rotate({tilt} 215 360)">'
    s += '<path d="M200 360 Q196 300 206 250 L226 250 Q236 300 232 360 Z" fill="#b8c4a8"/>'
    # stringy black hair
    for i, x in enumerate(range(140, 296, 14)):
        L = 120 + (i * 41) % 110
        s += f'<path d="M{x} 130 Q{x - 10 + (i % 3) * 8} {200 + L * .3} {x + (i % 2) * 8 - 4} {150 + L}" stroke="#1d1a22" stroke-width="7" fill="none"/>'
    s += '<ellipse cx="216" cy="180" rx="70" ry="84" fill="#b8c4a8"/>'
    s += '<path d="M146 150 Q216 70 286 150 Q250 110 216 112 Q182 110 146 150 Z" fill="#1d1a22"/>'
    for cx in (190, 244):
        if blink:
            s += f'<path d="M{cx - 20} 170 Q{cx} 178 {cx + 20} 170" fill="none" stroke-width="4"/>'
        else:
            s += f'<circle cx="{cx}" cy="168" r="26" fill="#f2d04a"/><circle cx="{cx}" cy="168" r="5" fill="#1d1a22" stroke="none"/>'
    nose_y = 190 - 6 * sniff
    s += f'<path d="M214 {nose_y} Q236 {nose_y + 34} 212 {nose_y + 46} Q204 {nose_y + 40} 208 {nose_y + 30}" fill="#a6b296"/>'
    if sniff > 0:
        s += f'<path d="M202 {nose_y + 46} q-8 4 -14 0 M222 {nose_y + 46} q8 4 14 0" stroke="#2b2420" stroke-width="2" fill="none"/>'
    o = 8 + 30 * jaw
    s += f'<path d="M178 236 Q216 {248 + o} 254 236 Q216 242 178 236 Z" fill="#2a1418"/>'
    s += ''.join(f'<path d="M{x - 4} 238 L{x} 250 L{x + 4} 239" fill="#efe9c8" stroke-width="1.5"/>' for x in range(186, 248, 9))
    s += '</g></g></svg>'
    return s


def lid_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="30 0 160 40">{ST}<rect x="34" y="4" width="152" height="30" rx="6" fill="#c9a64a"/>'
            '<path d="M40 16 H180" stroke="#a5852f" stroke-width="3"/></g></svg>')


def ladle_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 200 80">{ST}<path d="M0 10 L120 30" stroke-width="10"/>'
            '<path d="M0 10 L120 30" stroke="#8a929b" stroke-width="5"/><path d="M110 22 Q150 70 180 26 Z" fill="#8a929b"/>'
            '<path d="M118 28 Q150 54 172 30 Z" fill="#c0233a" stroke="none"/></g></svg>')
