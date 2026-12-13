import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Characters as SVG templates in the 'Storozhka' style (outline #2b2420, width 4, flat fills)."""
import re, functools, io
import numpy as np, cv2, cairosvg

ST = '<g stroke="#2b2420" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'
SRC = REPO + '/st/'


def _scarf_dots(s):
    m = re.findall(r'<g stroke="none" fill="#e9b7b1">.*?</g>', s)
    return ''.join(m)

_BAB = open(SRC + 'b_05_babushka.svg').read()
DOTS = _scarf_dots(_BAB)
DEFS = ('<defs><pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" '
        'fill="#3f6b4c" stroke="none"/><circle cx="7" cy="7" r="2" fill="#9cc7a4" stroke="none"/></pattern>'
        '<clipPath id="scarfclip"><path d="M118 240 Q108 60 200 58 Q292 60 282 240 L260 290 Q200 310 140 290 Z"/></clipPath></defs>')


def _arm(x, ang, sleeve='#5b3f2d', hand='#f6cfa6', ln=170):
    # arm hinged at shoulder (x+14, 290); ang degrees, 0 = hanging down
    return (f'<g transform="rotate({ang} {x + 14} 292)"><rect x="{x}" y="282" width="28" height="{ln}" rx="13" fill="{sleeve}"/>'
            f'<circle cx="{x + 14}" cy="{282 + ln + 6}" r="14" fill="{hand}"/></g>')


def babka_eyes(blink=0, look=0, creepy=False):
    if creepy:
        out = ''
        for cx in (176, 224):
            out += (f'<ellipse cx="{cx}" cy="174" rx="17" ry="14" fill="#fff"/><circle cx="{cx + look * 3}" cy="174" r="5" fill="#2b2420" stroke="none"/>'
                    f'<circle cx="{cx}" cy="174" r="10" fill="none" stroke-width="2"/>'
                    f'<path d="M{cx - 18} 156 Q{cx} 150 {cx + 18} 156" fill="none" stroke-width="5"/>'
                    f'<path d="M{cx - 14} 192 Q{cx} 196 {cx + 14} 192" fill="none" stroke-width="2"/>')
        return out
    out = ''
    for cx in (176, 224):
        if blink:
            out += f'<path d="M{cx - 15} 176 Q{cx} 182 {cx + 15} 176" fill="none" stroke-width="3"/>'
        else:
            out += (f'<ellipse cx="{cx}" cy="174" rx="15" ry="12" fill="#fff"/>'
                    f'<path d="M{cx - 16} 172 Q{cx} 164 {cx + 16} 172" fill="#f1d3b8" stroke-width="3"/>'
                    f'<circle cx="{cx + 3 + look * 4}" cy="178" r="4.5" fill="#2b2420" stroke="none"/>')
        out += (f'<path d="M{cx - 16} 156 L{cx + 14} 158" stroke="#8b8b8b" stroke-width="6"/>'
                f'<path d="M{cx - 12} 192 Q{cx} 196 {cx + 12} 192" fill="none" stroke-width="2"/>')
    return out


def babka_mouth(m=0.0, smile=False, creepy=False, jaw=0.0):
    if creepy:
        o = 12 + 26 * jaw
        teeth = ''.join(f'<path d="M{x} {218 - 2} V{224 + o * .4}" stroke-width="2" fill="none"/>' for x in range(168, 236, 9))
        return (f'<path d="M158 210 Q200 {232 + o} 242 210 Q200 220 158 210 Z" fill="#f4f1e6"/>{teeth}'
                f'<path d="M162 220 Q200 {226 + o * .5} 238 220" stroke-width="2" fill="none"/>')
    if m > 0.15:
        h = 6 + 16 * m
        return f'<path d="M184 216 Q200 210 216 216 Q214 {216 + h} 200 {218 + h} Q186 {216 + h} 184 216 Z" fill="#7a2f2a" stroke-width="3"/>'
    if smile:
        return '<path d="M182 216 Q200 230 218 216" fill="none" stroke-width="3"/>'
    return '<path d="M184 222 Q200 214 216 222" fill="#7a2f2a" stroke-width="3"/>'


def babka_svg(arm_r=0, arm_l=0, mouth=0.0, blink=0, look=0, smile=False, creepy=False, jaw=0.0,
              crop=None, fingers=0):
    face = '#e9dccd' if creepy else '#f1d3b8'
    vb = crop or (0, 0, 400, 680)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
         '<rect x="154" y="470" width="38" height="160" rx="6" fill="#b7b9bb"/><rect x="208" y="470" width="38" height="160" rx="6" fill="#b7b9bb"/>'
         '<ellipse cx="172" cy="634" rx="32" ry="13" fill="#c8cacc"/><ellipse cx="228" cy="634" rx="32" ry="13" fill="#c8cacc"/>' + DEFS +
         '<path d="M122 270 L278 270 L296 490 Q200 506 104 490 Z" fill="url(#dots)"/>'
         '<path d="M120 268 L170 268 L170 440 L110 440 Z" fill="#6a4a35"/><path d="M280 268 L230 268 L230 440 L290 440 Z" fill="#6a4a35"/>'
         + _arm(88, arm_r) + _arm(284, -arm_l) +
         '<path d="M118 240 Q108 60 200 58 Q292 60 282 240 Q260 290 200 310 Q140 290 118 240 Z" fill="#8f2e3a"/>'
         f'<g clip-path="url(#scarfclip)">{DOTS}</g>'
         f'<ellipse cx="200" cy="176" rx="58" ry="70" fill="{face}"/>'
         '<path d="M140 146 Q200 72 260 146" fill="none" stroke="#8f2e3a" stroke-width="14"/>'
         '<path d="M134 148 Q200 64 266 148" fill="none" stroke-width="3"/>'
         '<path d="M152 142 Q200 106 248 142 Q200 126 152 142 Z" fill="#c9c6c2" stroke-width="3"/>'
         '<path d="M178 148 Q200 144 222 148" fill="none" stroke-width="2"/>'
         + babka_eyes(blink, look, creepy) +
         '<path d="M198 180 Q212 200 196 204" fill="none" stroke-width="3"/>'
         + babka_mouth(mouth, smile, creepy, jaw) +
         '<path d="M170 206 Q164 220 174 230 M230 206 Q236 220 226 230" fill="none" stroke-width="2"/>'
         '<circle cx="230" cy="202" r="3" fill="#5a3a2a" stroke="none"/>'
         '<path d="M186 252 L160 288 L192 272 Z M214 252 L240 288 L208 272 Z" fill="#8f2e3a"/><circle cx="200" cy="258" r="11" fill="#7a2530"/>')
    if fingers:
        # raised hand in front of the coat (bust shots)
        hx, hy = 120, 470
        g = f'<g transform="translate({hx} {hy})"><rect x="-26" y="-6" width="60" height="70" rx="20" fill="#f6cfa6"/>'
        for i in range(fingers):
            g += f'<rect x="{-24 + i * 19}" y="-62" width="17" height="66" rx="8.5" fill="#f6cfa6"/>'
        g += '<rect x="30" y="18" width="40" height="16" rx="8" fill="#f6cfa6"/><rect x="-30" y="58" width="68" height="40" rx="10" fill="#5b3f2d"/></g>'
        s += g
    return s + '</g></svg>'


# ---------------------------------------------------------------- Tema
def tema_head(blink=0, look=(0, 0), mouth='flat', frost=0.0, cheeks=False, bucket=False, carrot=False):
    px, py = look
    eyes = ''
    for cx in (138, 182):
        if blink:
            eyes += f'<circle cx="{cx}" cy="158" r="17" fill="#f6cfa6" stroke="none"/><path d="M{cx - 12} 160 Q{cx} 166 {cx + 12} 160" fill="none" stroke-width="3"/>'
        else:
            eyes += f'<circle cx="{cx}" cy="158" r="17" fill="#fff"/><circle cx="{cx + 3 + px * 6}" cy="{158 + py * 6}" r="6" fill="#2b2420" stroke="none"/>'
    m = {'flat': '<path d="M151 194 L169 194" fill="none" stroke-width="3.5"/>',
         'o': '<ellipse cx="160" cy="196" rx="6" ry="8" fill="#7a2f2a"/>',
         'wobble': '<path d="M148 196 Q152 190 156 196 Q160 202 164 196 Q168 190 172 196" fill="none" stroke-width="3"/>',
         'puff': '<path d="M152 194 L168 194" fill="none" stroke-width="3.5"/>'}[mouth]
    face = '#f6cfa6'
    s = ('<ellipse cx="108" cy="158" rx="12" ry="17" fill="#f6cfa6"/><ellipse cx="212" cy="158" rx="12" ry="17" fill="#f6cfa6"/>'
         f'<ellipse cx="160" cy="150" rx="54" ry="62" fill="{face}"/>')
    if cheeks:
        s += '<ellipse cx="160" cy="182" rx="56" ry="26" fill="#f6cfa6" stroke="none"/><path d="M104 170 Q106 206 128 206 M216 170 Q214 206 192 206" fill="none" stroke-width="3"/>'
    if not bucket:
        s += '<path d="M100 160 Q94 76 160 74 Q226 76 220 158 L204 120 L194 136 L182 114 L168 134 L154 112 L140 134 L126 114 L114 138 Z" fill="#e3b65c"/>'
    else:
        s += ('<path d="M104 140 L216 140 L204 120 L194 136 L182 114 L168 134 L154 112 L140 134 L126 114 L114 138 Z" fill="#e3b65c"/>'
              '<path d="M92 124 L228 124 L210 34 L110 34 Z" fill="#8a929b"/><path d="M90 116 h140 v14 h-140 Z" fill="#6f7780"/>'
              '<path d="M118 60 q42 10 84 0" stroke="#6f7780" stroke-width="3" fill="none"/>'
              '<path d="M104 124 Q160 150 216 124" stroke="#6f7780" stroke-width="3" fill="none"/>')
    s += eyes
    s += ('<path d="M124 131 L150 125" stroke-width="6"/><path d="M170 125 L196 131" stroke-width="6"/>'
          '<circle cx="138" cy="158" r="20" fill="none" stroke-width="4"/><circle cx="182" cy="158" r="20" fill="none" stroke-width="4"/>'
          '<path d="M158 158 L162 158" fill="none"/>' + m)
    s += '<ellipse cx="122" cy="180" rx="11" ry="6" fill="#f3a593" stroke="none" opacity=".7"/><ellipse cx="198" cy="180" rx="11" ry="6" fill="#f3a593" stroke="none" opacity=".7"/>'
    if carrot:
        s += '<path d="M150 192 L226 186 L150 202 Z" fill="#e8742a"/><path d="M168 192 l4 6 M186 191 l4 6 M204 190 l3 5" stroke-width="2" fill="none"/>'
    if frost > 0:
        s += f'<ellipse cx="160" cy="150" rx="54" ry="62" fill="#9fd0ff" stroke="none" opacity="{0.35 * frost:.2f}"/>'
        s += f'<path d="M110 120 l8 6 M116 112 l-2 10 M206 118 l-8 6 M200 110 l2 10" stroke="#ffffff" stroke-width="2.5" opacity="{frost:.2f}"/>'
    return s


def tema_snowman_svg(snow=1.0, buttons=True, bucket=True, carrot=True, blink=0, look=(0, 0), mouth='flat',
                     frost=0.0, cheeks=False, arms_up=0.0, crop=None):
    """snow 0..1: how far the snow pile is built up (0 = boy in pajamas)."""
    vb = crop or (0, -40, 320, 600)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
    # pajama body (visible until covered)
    a = arms_up
    if snow < .98: s += ('<rect x="112" y="352" width="42" height="150" rx="6" fill="#b9d2f0"/><rect x="166" y="352" width="42" height="150" rx="6" fill="#b9d2f0"/>'
          f'<g transform="rotate({140 * a} 84 246)"><rect x="69" y="236" width="30" height="126" rx="14" fill="#b9d2f0"/><circle cx="84" cy="370" r="15" fill="#f6cfa6"/></g>'
          f'<g transform="rotate({-140 * a} 236 246)"><rect x="221" y="236" width="30" height="126" rx="14" fill="#b9d2f0"/><circle cx="236" cy="370" r="15" fill="#f6cfa6"/></g>'
          '<rect x="95" y="222" width="130" height="150" rx="26" fill="#b9d2f0"/>'
          + ''.join(f'<path d="M{x} 228 V368" stroke="#9bbbe0" stroke-width="3" fill="none"/>' for x in (117, 138, 160, 182, 203)) +
          ''.join(f'<circle cx="148" cy="{y}" r="5" fill="#fff" stroke-width="2"/>' for y in (252, 284, 316, 348)) +
          '<path d="M126 222 L148 248 L172 222" fill="#f6cfa6" stroke-width="3"/><rect x="146" y="196" width="28" height="30" fill="#f6cfa6"/>')
    # snow pile rising: big ball (bottom) then middle ball
    if snow > 0:
        top = 560 - snow * 330  # top of pile surface
        s += '<clipPath id="pile"><rect x="-50" y="{:.0f}" width="420" height="700"/></clipPath>'.format(top)
        s += ('<g clip-path="url(#pile)"><ellipse cx="160" cy="470" rx="130" ry="110" fill="#f4f7fc"/>'
              '<ellipse cx="160" cy="300" rx="100" ry="92" fill="#f4f7fc"/>'
              '<path d="M60 480 q30 20 60 6 M200 520 q30 10 50 -6 M90 330 q20 14 40 4" stroke="#c9d6ea" stroke-width="3" fill="none"/></g>')
        if snow < .98:
          s += f'<path d="M{30 + (1 - snow) * 40} {top + 6} Q160 {top - 16} {290 - (1 - snow) * 40} {top + 6}" stroke="#c9d6ea" stroke-width="3" fill="none" opacity=".8"/>'
        if snow > 0.98:
            s += ('<path d="M66 300 L0 250 M30 274 L12 240 M254 300 L320 250 M290 274 L308 240" stroke="#5a3a24" stroke-width="7" fill="none"/>')
    if buttons and snow > .98:
        for y in (300, 340, 440, 490):
            s += f'<circle cx="160" cy="{y}" r="9" fill="#2b2420"/>'
    s += tema_head(blink, look, mouth, frost, cheeks, bucket, carrot)
    return s + '</g></svg>'


# ---------------------------------------------------------------- Stuzha (frost creature)
def stuzha_svg(jaw=0.0, blink=0, tilt=0, reach=0.0, crop=None, lean=0):
    vb = crop or (0, -60, 460, 960)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}<g transform="rotate({lean} 230 840)">'
    # tattered dress
    s += ('<path d="M150 330 Q120 560 96 820 L120 800 L140 840 L166 806 L190 850 L214 808 L240 852 L264 806 L290 848 L312 804 L336 842 L360 800 L366 820 Q340 560 310 330 Q230 300 150 330 Z" fill="#dfe9f2"/>'
          '<path d="M170 380 Q160 560 150 780 M230 360 V800 M290 380 Q300 560 310 780" stroke="#b9cbdc" stroke-width="3" fill="none"/>'
          '<path d="M190 460 q20 -20 30 0 q10 20 -10 26 M262 540 q-20 -18 -28 4 q-6 20 14 22 M200 650 q18 -14 26 4 M270 700 q-16 -12 -24 6" stroke="#9fb8d0" stroke-width="3" fill="none"/>'
          '<path d="M150 330 Q230 360 310 330 L300 372 Q230 396 160 372 Z" fill="#b9cbdc"/>')
    # arms with icicle fingers; right arm can reach forward
    for side in (-1, 1):
        sx = 230 + side * 82
        ang = side * (8 + (60 * reach if side < 0 else 0))
        s += f'<g transform="rotate({-ang if side<0 else ang} {sx} 340)">'
        s += f'<rect x="{sx - 23}" y="330" width="46" height="320" rx="20" fill="#dfe9f2"/>'
        s += f'<path d="M{sx - 17} 600 l8 16 l8 -12 l8 16 l8 -14 l2 -6" fill="#b9cbdc" stroke-width="3"/>'
        hx = sx
        s += f'<ellipse cx="{hx}" cy="652" rx="20" ry="18" fill="#c9dbe6"/>'
        for i in range(4):
            fx = hx - 15 + i * 10
            s += f'<path d="M{fx - 4} 660 L{fx + 4} 660 L{fx} {720 + (i % 2) * 14} Z" fill="#bfe3f5"/>'
        s += '</g>'
    # head
    s += f'<g transform="rotate({tilt} 230 230)">'
    # hair strands (icicle hair)
    for i, x in enumerate(range(150, 316, 16)):
        L = 150 + (i * 37) % 90
        s += f'<path d="M{x} 170 Q{x - 8 + (i % 3) * 6} {230 + L * .4} {x + (i % 2) * 6 - 3} {200 + L} L{x + 9} {190 + L * .9} Q{x + 10} {230 + L * .3} {x + 12} 170 Z" fill="#e8f3fb"/>'
    s += '<ellipse cx="230" cy="220" rx="70" ry="96" fill="#c9dbe6"/>'
    # crown of ice spikes
    for i, x in enumerate(range(170, 300, 20)):
        h = 46 + (i % 2) * 26 + (12 if i == 3 else 0)
        s += f'<path d="M{x - 9} 140 L{x} {140 - h} L{x + 9} 140 Z" fill="#bfe3f5"/>'
    s += '<path d="M160 150 Q230 118 300 150 Q230 138 160 150 Z" fill="#e8f3fb"/>'
    # eyes: dark sockets with glowing pupils
    for cx in (202, 258):
        if blink:
            s += f'<path d="M{cx - 18} 212 Q{cx} 220 {cx + 18} 212" fill="none" stroke-width="4"/>'
        else:
            s += f'<ellipse cx="{cx}" cy="210" rx="20" ry="25" fill="#1a2030"/><circle cx="{cx}" cy="212" r="13" fill="#7fe6ff" stroke="none" opacity=".35"/><circle cx="{cx}" cy="212" r="6" fill="#eaffff" stroke="none"/>'
    s += '<path d="M228 236 Q238 254 224 258" fill="none" stroke-width="3"/>'
    o = 14 + 34 * jaw
    teeth = ''.join(f'<path d="M{x - 4} 276 L{x} 290 L{x + 4} 276" fill="#ffffff" stroke-width="1.5"/>' for x in range(190, 272, 10))
    teethb = ''.join(f'<path d="M{x - 4} {276 + o} L{x} {262 + o} L{x + 4} {276 + o}" fill="#ffffff" stroke-width="1.5"/>' for x in range(195, 268, 10))
    s += f'<path d="M184 274 Q230 {290 + o} 276 274 Q230 282 184 274 Z" fill="#3a1822"/>{teeth}{teethb}'
    s += '<path d="M178 300 l6 10 M282 300 l-6 10" stroke="#9fb4c6" stroke-width="3"/>'
    s += '</g></g></g></svg>'
    return s


def snowman_svg(seed=0, alive=False, blink=0, look=0, tilt=None):
    tilt = (seed % 3 - 1) * 4 if tilt is None else tilt
    scarf = ['#3d6aa8', '#c98a3a', '#7aa34f', '#8f2e3a'][seed % 4]
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 340">{ST}<g transform="rotate({tilt} 110 330)">'
         '<path d="M52 170 L4 130 M26 150 L14 124 M168 170 L216 130 M194 150 L206 124" stroke="#5a3a24" stroke-width="6" fill="none"/>'
         '<ellipse cx="110" cy="270" rx="86" ry="66" fill="#f4f7fc"/><path d="M156 224 Q190 270 156 324" stroke="#c9d6ea" stroke-width="13" fill="none"/>'
         '<ellipse cx="110" cy="170" rx="62" ry="54" fill="#f4f7fc"/><path d="M142 132 Q166 170 142 208" stroke="#c9d6ea" stroke-width="10" fill="none"/>'
         '<circle cx="110" cy="84" r="44" fill="#f4f7fc"/><path d="M132 56 Q148 84 132 112" stroke="#c9d6ea" stroke-width="8" fill="none"/>'
         f'<path d="M66 118 Q110 140 154 118 L158 132 Q110 156 62 132 Z" fill="{scarf}"/><path d="M128 136 l6 36 l14 -4 l-8 -34" fill="{scarf}"/>'
         '<path d="M70 60 L150 60 L140 8 L80 8 Z" fill="#8a929b"/><path d="M66 56 h88 v10 h-88 Z" fill="#6f7780"/>')
    if alive:
        for cx in (94, 126):
            if blink:
                s += f'<path d="M{cx - 9} 82 Q{cx} 88 {cx + 9} 82" fill="none" stroke-width="3"/>'
            else:
                s += f'<ellipse cx="{cx}" cy="80" rx="9" ry="11" fill="#fff"/><circle cx="{cx + 2 + look * 3}" cy="81" r="4" fill="#2b2420" stroke="none"/>'
    else:
        s += '<circle cx="94" cy="80" r="5" fill="#2b2420"/><circle cx="126" cy="80" r="5" fill="#2b2420"/>'
    s += ('<path d="M108 90 L150 98 L108 102 Z" fill="#e8742a"/>'
          '<circle cx="110" cy="176" r="6" fill="#2b2420"/><circle cx="110" cy="202" r="6" fill="#2b2420"/>'
          '</g></g></svg>')
    return s


def babka_sleep_svg(snore=0.0):
    s = open(SRC + '04_ded_spit.svg').read()
    # replace grandpa head (from face ellipse up to the moustache group end) with grandma in scarf
    a = s.index('<ellipse cx="160" cy="186" rx="56" ry="60" fill="#efc39d"/>')
    b = s.index('<path d="M210 160 Q470 120 712 170')
    head = ('<path d="M96 200 Q86 116 160 112 Q234 116 224 200 Q214 250 160 256 Q106 250 96 200 Z" fill="#8f2e3a"/>'
            '<ellipse cx="160" cy="192" rx="48" ry="54" fill="#f1d3b8"/>'
            '<path d="M114 168 Q160 110 206 168" fill="none" stroke="#8f2e3a" stroke-width="12"/>'
            '<path d="M128 186 Q140 194 152 186" fill="none" stroke-width="4"/><path d="M168 186 Q180 194 192 186" fill="none" stroke-width="4"/>'
            '<path d="M124 172 L152 174" stroke="#8b8b8b" stroke-width="5"/><path d="M168 174 L196 172" stroke="#8b8b8b" stroke-width="5"/>'
            f'<ellipse cx="160" cy="220" rx="9" ry="{5 + 6 * snore:.1f}" fill="#7a2f2a"/>')
    s = s[:a] + head + s[b:]
    s = re.sub(r'<text .*?</text>', '', s)
    return s


# ---------------------------------------------------------------- rasterising with cache
@functools.lru_cache(maxsize=4000)
def raster(svg, width):
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=int(width))
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)


def blit(dst, src, x, y, alpha=1.0):
    """paste BGRA src with its top-left at (x,y) on BGR dst."""
    h, w = src.shape[:2]
    x, y = int(round(x)), int(round(y))
    xs, ys = max(0, x), max(0, y); xe, ye = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if xe <= xs or ye <= ys:
        return
    sub = src[ys - y:ye - y, xs - x:xe - x]
    a = sub[:, :, 3:4].astype(np.float32) / 255 * alpha
    roi = dst[ys:ye, xs:xe]
    dst[ys:ye, xs:xe] = (sub[:, :, :3] * a + roi * (1 - a)).astype(np.uint8)


# ================================================================ NEW CAST (original designs)
SK = '#f6cfa6'

def zina_svg(arm_r=0, arm_l=0, mouth=0.0, blink=0, look=0, smile=False, creepy=False, jaw=0.0, crop=None, fingers=0,
             ln_l=150, hand_dy=0, hand_rot=0):
    """Баба Зина: grey wool shawl with white snowflakes, mustard cardigan, long brown skirt, felt boots, round glasses."""
    face = '#e6e1d8' if creepy else '#f3cfae'
    vb = crop or (0, 0, 400, 680)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
    # felt boots with black galoshes
    for x in (150, 212):
        s += f'<rect x="{x}" y="520" width="40" height="100" rx="10" fill="#8d8a86"/><path d="M{x - 4} 600 h48 v22 q0 10 -10 10 h-30 q-8 0 -8 -10 Z" fill="#26262b"/>'
        s += f'<path d="M{x + 6} 540 h28 M{x + 6} 560 h28" stroke="#6f6c68" stroke-width="2.5" stroke-dasharray="4 4"/>'
    # skirt
    s += '<path d="M128 380 L272 380 L308 540 Q200 560 92 540 Z" fill="#6a3f2f"/>'
    s += '<path d="M104 520 Q200 540 296 520" stroke="#4e2c20" stroke-width="3" fill="none"/>'
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#8a5a44" stroke="none"/>' for x in range(112, 296, 18) for y in (420, 452, 484, 512) if 104 + (y - 380) * .2 < x < 296 - (y - 380) * .2)
    # apron
    s += '<path d="M160 380 L240 380 L252 520 Q200 530 148 520 Z" fill="#f1ead7"/><path d="M156 496 Q200 506 244 496" stroke="#c9bfa6" stroke-width="3" fill="none"/>'
    # cardigan body (plump)
    s += '<path d="M118 262 Q200 240 282 262 Q300 330 286 410 L114 410 Q100 330 118 262 Z" fill="#c98a3a"/>'
    s += '<path d="M200 262 V410" stroke="#a06a26" stroke-width="3"/>' + ''.join(f'<circle cx="212" cy="{y}" r="5" fill="#6a3f2f"/>' for y in (300, 336, 372))
    s += ''.join(f'<path d="M{x} 280 v120" stroke="#b47a30" stroke-width="2.5" fill="none" stroke-dasharray="6 6"/>' for x in (140, 170, 232, 262))
    s += '<rect x="128" y="352" width="44" height="34" rx="6" fill="#b47a30"/><rect x="228" y="352" width="44" height="34" rx="6" fill="#b47a30"/>'
    s += '<path d="M134 360 h32 M234 360 h32" stroke="#8a5a20" stroke-width="2.5"/>'
    # arms (cardigan sleeves)
    def arm(x, ang, ln=150):
        return (f'<g transform="rotate({ang} {x + 15} 280)"><rect x="{x}" y="270" width="32" height="{ln:.0f}" rx="15" fill="#c98a3a"/>'
                f'<rect x="{x}" y="{254 + ln:.0f}" width="32" height="16" rx="6" fill="#a06a26"/><circle cx="{x + 16}" cy="{280 + ln:.0f}" r="15" fill="{SK}"/></g>')
    s += arm(88, arm_r)
    arm_l_svg = arm(280, -arm_l, ln_l)
    s += arm_l_svg if ln_l <= 150 else ''
    # shawl over shoulders (triangle on the back/chest) + head shawl
    s += '<path d="M108 252 Q200 226 292 252 L250 330 Q200 350 150 330 Z" fill="#8e909c"/>'
    for (x, y) in ((150, 262), (200, 300), (250, 262), (176, 284), (226, 284)):
        s += f'<path d="M{x - 6} {y} h12 M{x} {y - 6} v12 M{x - 4} {y - 4} l8 8 M{x + 4} {y - 4} l-8 8" stroke="#ffffff" stroke-width="2"/>'
    s += ''.join(f'<path d="M{150 + i * 10} {330 + (5 - abs(i - 5)) * 3.2} l{(i - 5) * 1.2} 16" stroke="#6e7080" stroke-width="3"/>' for i in range(11))
    s += '<path d="M126 210 Q114 70 200 62 Q286 70 274 210 Q262 250 200 256 Q138 250 126 210 Z" fill="#8e909c"/>'
    for (x, y) in ((150, 112), (200, 88), (250, 112), (138, 170), (262, 170)):
        s += f'<path d="M{x - 6} {y} h12 M{x} {y - 6} v12 M{x - 4} {y - 4} l8 8 M{x + 4} {y - 4} l-8 8" stroke="#ffffff" stroke-width="2"/>'
    # fringe / knot under chin
    s += '<path d="M186 246 L170 282 L196 262 Z M214 246 L230 282 L204 262 Z" fill="#8e909c"/><circle cx="200" cy="250" r="10" fill="#7a7c88"/>'
    # round face
    s += f'<ellipse cx="200" cy="166" rx="60" ry="64" fill="{face}"/>'
    # grey hair peeking
    s += '<path d="M146 130 Q200 96 254 130 Q228 116 200 120 Q172 116 146 130 Z" fill="#d6d6dc"/>'
    # big round glasses (thick frames)
    for cx in (176, 224):
        if creepy:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="#11141c"/><circle cx="{cx + look * 3}" cy="160" r="5" fill="#f4ffff" stroke="none"/>'
        elif blink:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="{face}"/><path d="M{cx - 11} 162 Q{cx} 168 {cx + 11} 162" fill="none" stroke-width="3"/>'
        else:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="#fff"/><circle cx="{cx + 2 + look * 5}" cy="162" r="6.5" fill="#2b2420" stroke="none"/>'
        s += f'<circle cx="{cx}" cy="160" r="22" fill="none" stroke="#7a4a26" stroke-width="7"/>'
    s += '<path d="M196 158 h8" stroke="#7a4a26" stroke-width="6"/>'
    if creepy:
        s += '<path d="M160 146 l-6 18 M232 170 l10 12" stroke="#2b2420" stroke-width="2"/>'  # cracked lenses
    # nose, cheeks, mole
    s += '<path d="M200 170 Q214 190 198 196" fill="#e8b48e" stroke-width="3"/>'
    s += '<ellipse cx="152" cy="192" rx="13" ry="8" fill="#f09a86" stroke="none" opacity=".75"/><ellipse cx="248" cy="192" rx="13" ry="8" fill="#f09a86" stroke="none" opacity=".75"/>'
    s += '<circle cx="236" cy="206" r="3.2" fill="#5a3a2a" stroke="none"/>'
    s += '<path d="M158 186 Q164 192 172 190 M242 186 Q236 192 228 190" fill="none" stroke="#b98a6a" stroke-width="2"/>'
    s += '<path d="M174 196 Q168 210 176 222 M226 196 Q232 210 224 222" fill="none" stroke="#b98a6a" stroke-width="2"/>'
    # mouth
    if creepy:
        o = 10 + 26 * jaw
        s += f'<path d="M158 206 Q200 {226 + o} 242 206 Q200 214 158 206 Z" fill="#3a1418"/>'
        s += ''.join(f'<path d="M{x - 4} 208 L{x} 220 L{x + 4} 209" fill="#fff" stroke-width="1.5"/>' for x in range(168, 236, 9))
        s += ''.join(f'<path d="M{x - 4} {214 + o * .8} L{x} {204 + o * .8} L{x + 4} {214 + o * .8}" fill="#fff" stroke-width="1.5"/>' for x in range(174, 230, 9))
    elif mouth > 0.15:
        h = 6 + 16 * mouth
        s += f'<path d="M184 210 Q200 204 216 210 Q214 {210 + h} 200 {212 + h} Q186 {210 + h} 184 210 Z" fill="#7a2f2a" stroke-width="3"/>'
    elif smile:
        s += '<path d="M182 210 Q200 224 218 210" fill="none" stroke-width="3"/>'
    else:
        s += '<path d="M186 214 Q200 208 214 214" fill="none" stroke-width="3"/>'
    if ln_l > 150:
        s += arm_l_svg
    if fingers:
        hx, hy = 112, 330
        s += f'<g transform="translate({hx} {hy + hand_dy:.1f}) rotate({hand_rot:.1f} 0 60)"><rect x="-26" y="-6" width="62" height="70" rx="22" fill="{SK}"/>'
        for i in range(fingers):
            s += f'<rect x="{-24 + i * 19}" y="-62" width="17" height="66" rx="8.5" fill="{SK}"/>'
        s += f'<rect x="32" y="18" width="40" height="16" rx="8" fill="{SK}"/><rect x="-32" y="56" width="72" height="44" rx="12" fill="#c98a3a"/></g>'
    return s + '</g></svg>'


def misha_head(blink=0, look=(0, 0), mouth='flat', frost=0.0, cheeks=False, bucket=False, carrot=False):
    px, py = look
    s = ''
    # ushanka (red) or bucket
    if True:
        s += ('<path d="M96 150 Q92 60 160 56 Q228 60 224 150 Z" fill="#b8352b"/>'
              '<rect x="90" y="112" width="140" height="34" rx="14" fill="#7a5a44"/>'
              '<path d="M92 140 q-8 40 6 70 q14 -6 18 -20 L112 140 Z M228 140 q8 40 -6 70 q-14 -6 -18 -20 L208 140 Z" fill="#7a5a44"/>')
    s += f'<ellipse cx="160" cy="166" rx="56" ry="58" fill="{SK}"/>'
    if cheeks:
        s += f'<ellipse cx="160" cy="194" rx="60" ry="26" fill="{SK}" stroke="none"/><path d="M102 180 Q104 214 126 216 M218 180 Q216 214 194 216" fill="none" stroke-width="3"/>'
    # dark curly fringe
    s += ''.join(f'<circle cx="{x}" cy="{118 + (i % 2) * 6}" r="13" fill="#4a2f22"/>' for i, x in enumerate(range(116, 210, 18)))
    s += '<rect x="90" y="104" width="140" height="30" rx="13" fill="#7a5a44"/>'
    s += ''.join(f'<path d="M{x} 110 q4 10 0 20" stroke="#5e4433" stroke-width="2.5" fill="none"/>' for x in range(104, 224, 16))
    if bucket:  # bucket sits on top of the ushanka, slightly tilted
        s += ('<g transform="rotate(-6 160 60)"><path d="M98 70 L222 70 L206 -16 L114 -16 Z" fill="#8a929b"/><path d="M94 62 h132 v14 h-132 Z" fill="#6f7780"/>'
              '<path d="M122 10 q38 9 76 0" stroke="#6f7780" stroke-width="3" fill="none"/><path d="M200 -10 l6 70" stroke="#a9b0b8" stroke-width="5"/></g>')
    # eyes (big, no glasses) + brows
    for cx in (136, 184):
        if blink:
            s += f'<path d="M{cx - 13} 166 Q{cx} 174 {cx + 13} 166" fill="none" stroke-width="3.5"/>'
        else:
            s += f'<ellipse cx="{cx}" cy="164" rx="16" ry="19" fill="#fff"/><circle cx="{cx + 2 + px * 6}" cy="{166 + py * 6}" r="6.5" fill="#2b2420" stroke="none"/>'
        s += f'<path d="M{cx - 14} 138 Q{cx} 132 {cx + 14} 138" fill="none" stroke-width="5"/>'
    # freckles + ears
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#b0643a" stroke="none"/>' for x, y in ((118, 192), (126, 198), (112, 199), (202, 192), (194, 198), (208, 199)))
    s += '<path d="M156 176 Q166 188 154 192" fill="none" stroke-width="3"/>'
    m = {'flat': '<path d="M148 204 Q160 210 172 204" fill="none" stroke-width="3.5"/>',
         'o': '<ellipse cx="160" cy="206" rx="7" ry="9" fill="#7a2f2a"/>',
         'wobble': '<path d="M146 206 Q150 200 154 206 Q158 212 162 206 Q166 200 170 206 Q174 212 176 206" fill="none" stroke-width="3"/>',
         'puff': '<path d="M150 206 L170 206" fill="none" stroke-width="3.5"/>',
         'gap': '<path d="M146 202 Q160 218 174 202 Z" fill="#7a2f2a"/><rect x="155" y="202" width="5" height="6" fill="#fff" stroke-width="1.5"/><rect x="161" y="202" width="5" height="6" fill="#fff" stroke-width="1.5"/>'}[mouth]
    s += m
    if carrot:
        s += '<path d="M150 202 L228 196 L150 212 Z" fill="#e8742a"/><path d="M170 202 l4 6 M190 201 l4 6 M208 200 l3 5" stroke-width="2" fill="none"/>'
    if frost > 0:
        s += f'<ellipse cx="160" cy="166" rx="56" ry="58" fill="#9fd0ff" stroke="none" opacity="{0.35 * frost:.2f}"/>'
        s += f'<path d="M112 150 l8 4 M118 140 l-2 10 M206 150 l-8 4 M200 140 l2 10" stroke="#fff" stroke-width="2.5" opacity="{frost:.2f}"/>'
    return s


def misha_snowman_svg(snow=1.0, buttons=True, bucket=True, carrot=True, blink=0, look=(0, 0), mouth='flat',
                      frost=0.0, cheeks=False, arms_up=0.0, crop=None):
    vb = crop or (0, -40, 320, 600)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
    a = arms_up
    if snow < .98:
        # green striped sweater + dark trousers + felt boots
        s += ('<rect x="112" y="352" width="42" height="140" rx="6" fill="#2d3548"/><rect x="166" y="352" width="42" height="140" rx="6" fill="#2d3548"/>'
              '<rect x="106" y="476" width="52" height="40" rx="10" fill="#8d8a86"/><rect x="162" y="476" width="52" height="40" rx="10" fill="#8d8a86"/>'
              f'<g transform="rotate({140 * a} 84 246)"><rect x="69" y="236" width="30" height="126" rx="14" fill="#3f7a52"/><circle cx="84" cy="370" r="15" fill="#c0392f"/></g>'
              f'<g transform="rotate({-140 * a} 236 246)"><rect x="221" y="236" width="30" height="126" rx="14" fill="#3f7a52"/><circle cx="236" cy="370" r="15" fill="#c0392f"/></g>'
              '<rect x="95" y="222" width="130" height="150" rx="26" fill="#3f7a52"/>'
              + ''.join(f'<path d="M97 {y} H223" stroke="#f1ead7" stroke-width="7"/>' for y in (262, 300, 338)) +
              '<rect x="130" y="212" width="60" height="22" rx="9" fill="#3f7a52"/>'
              '<path d="M96 226 Q160 250 224 226 L228 244 Q160 270 92 244 Z" fill="#b8352b"/><path d="M196 246 l10 40 l14 -4 l-6 -38" fill="#b8352b"/>'
              f'<path d="M98 250 Q160 300 222 250" stroke="#f1ead7" stroke-width="2" fill="none" opacity="{1 - a:.2f}"/>')
    if snow > 0:
        top = 560 - snow * 330
        s += f'<clipPath id="pile"><rect x="-50" y="{top:.0f}" width="420" height="700"/></clipPath>'
        s += ('<g clip-path="url(#pile)"><ellipse cx="160" cy="470" rx="130" ry="110" fill="#f4f7fc"/>'
              '<ellipse cx="160" cy="300" rx="100" ry="92" fill="#f4f7fc"/>'
              '<path d="M60 480 q30 20 60 6 M200 520 q30 10 50 -6 M90 330 q20 14 40 4" stroke="#c9d6ea" stroke-width="3" fill="none"/>'
              '<path d="M232 392 Q276 470 232 556" stroke="#c9d6ea" stroke-width="16" fill="none" opacity=".8"/>'
              '<path d="M210 240 Q248 300 214 366" stroke="#c9d6ea" stroke-width="13" fill="none" opacity=".8"/></g>')
        if snow > .98:
            s += '<path d="M66 300 L0 250 M30 274 L12 240 M254 300 L320 250 M290 274 L308 240" stroke="#5a3a24" stroke-width="7" fill="none"/>'
            s += '<path d="M-6 244 q-6 -16 8 -20 q14 0 10 16 Z M326 244 q6 -16 -8 -20 q-14 0 -10 16 Z" fill="#b8352b"/>'
            s += '<path d="M90 218 Q160 250 230 218 L236 236 Q160 270 84 236 Z" fill="#b8352b"/>'  # his scarf peeks out
    nb = 4 if buttons is True else int(buttons or 0)
    if snow > .98:
        for y in (300, 340, 440, 490)[:nb]:
            s += f'<circle cx="160" cy="{y}" r="9" fill="#2b2420"/>'
    s += misha_head(blink, look, mouth, frost, cheeks, bucket, carrot)
    return s + '</g></svg>'


def zina_sleep_svg(snore=0.0):
    """iron bed with a tower of pillows; Zina asleep under a lace-edged quilt."""
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 420">{ST}'
    s += ''.join(f'<rect x="{x}" y="120" width="10" height="260" fill="#3a4a5a"/>' for x in (30, 74))
    s += '<path d="M30 120 Q52 80 84 120" fill="none" stroke="#3a4a5a" stroke-width="8"/>'
    s += ''.join(f'<circle cx="{x}" cy="116" r="9" fill="#d9a441"/>' for x in (35, 79))
    s += '<rect x="30" y="300" width="700" height="34" fill="#3a4a5a"/><rect x="716" y="200" width="14" height="180" fill="#3a4a5a"/><circle cx="723" cy="196" r="9" fill="#d9a441"/>'
    # pillow tower with lace
    for i, (w, y) in enumerate(((180, 250), (150, 206), (120, 168))):
        s += f'<rect x="{100 - w / 2 + 70}" y="{y}" width="{w}" height="{50 - i * 4}" rx="18" fill="#f4f1ea"/>'
    s += '<path d="M100 166 l40 -26 l40 26 Z" fill="#f4f1ea"/>'  # top pillow corner up
    # head in grey night shawl
    s += '<path d="M168 262 Q160 194 226 190 Q292 194 284 262 Q276 300 226 304 Q176 300 168 262 Z" fill="#8e909c"/>'
    s += '<ellipse cx="226" cy="252" rx="44" ry="46" fill="#f3cfae"/>'
    for cx in (208, 244):
        s += f'<path d="M{cx - 12} 248 Q{cx} 256 {cx + 12} 248" fill="none" stroke-width="4"/>'
        s += f'<circle cx="{cx}" cy="246" r="18" fill="none" stroke="#7a4a26" stroke-width="5"/>'
    s += f'<ellipse cx="226" cy="282" rx="8" ry="{4 + 6 * snore:.1f}" fill="#7a2f2a"/>'
    # quilt
    s += '<path d="M260 230 Q480 200 716 236 L716 304 L260 304 Z" fill="#3d6aa8"/>'
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#f1ead7" stroke="none"/>' for x in range(300, 700, 40) for y in (250, 280))
    s += '<path d="M262 300 ' + ''.join(f'q10 14 20 0 ' for _ in range(23)) + '" fill="#f4f1ea" stroke-width="2"/>'
    return s + '</g></svg>'


def carrot_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -14 88 28">{ST}<path d="M0 -6 L80 0 L0 8 Z" fill="#e8742a"/>'
            '<path d="M20 -4 l4 6 M40 -3 l4 6 M58 -1 l3 4" stroke-width="2" fill="none"/>'
            '<path d="M0 -2 l-10 -10 M0 2 l-12 2 M0 4 l-8 10" stroke="#3f7a52" stroke-width="4"/></g></svg>')


def bucket_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="80 20 160 120">{ST}<path d="M92 124 L228 124 L210 30 L110 30 Z" fill="#8a929b"/>'
            '<path d="M88 116 h144 v14 h-144 Z" fill="#6f7780"/><path d="M118 58 q42 10 84 0" stroke="#6f7780" stroke-width="3" fill="none"/></g></svg>')


def coal_svg():
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 -14 28 28">{ST}<circle cx="0" cy="0" r="9" fill="#2b2420"/></g></svg>'


def mitten_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 140 120">{ST}'
            '<path d="M10 70 Q0 20 40 10 Q80 4 96 40 L112 30 Q124 40 112 56 L100 70 Q96 96 60 98 Q20 100 10 70 Z" fill="#b8352b"/>'
            '<path d="M14 74 Q60 90 98 72" stroke="#f1ead7" stroke-width="8" fill="none"/>'
            '<path d="M40 40 l8 8 l8 -8 l8 8 l8 -8" stroke="#f1ead7" stroke-width="3" fill="none"/>'
            '<path d="M-6 96 Q40 86 120 98" stroke="#eef3fb" stroke-width="10" fill="none"/></g></svg>')


def pies_svg(steam_t=0.0):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -150 280 230">{ST}'
    for i in range(3):
        ph = (steam_t * .7 + i / 3) % 1
        x = 70 + i * 50
        s += (f'<path d="M{x} {-20 - ph * 90} q14 -16 0 -32 q-14 -16 0 -32" stroke="#ffffff" stroke-width="5" fill="none" '
              f'opacity="{0.8 * (1 - ph):.2f}" stroke-linecap="round"/>')
    s += '<ellipse cx="120" cy="40" rx="130" ry="30" fill="#f1ead7"/><ellipse cx="120" cy="34" rx="104" ry="20" fill="#dfe9f2"/>'
    for (x, y) in ((70, 20), (120, 14), (170, 20), (95, 0), (145, 0)):
        s += f'<ellipse cx="{x}" cy="{y}" rx="30" ry="18" fill="#d9993f"/><path d="M{x - 16} {y - 4} q16 -8 32 0" stroke="#a8692a" stroke-width="3" fill="none"/>'
    return s + '</g></svg>'
