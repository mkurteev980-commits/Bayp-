import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""New cast for ВАРЕНЬЕ: баба Нюра and Ваня (same rig points as Zina / Misha so scenes can swap them)."""
import sys, math, random
sys.path.insert(0, REPO + '/ep2')
import chars as C
ST = C.ST
SK = '#f4c9a2'; SK2 = '#d99c78'


def _rose(x, y, r=6):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d8323a" stroke="none"/><path d="M{x - r * .5} {y} q{r * .5} -{r * .6} {r} 0" stroke="#8a1a22" stroke-width="1.5" fill="none"/>'
            f'<path d="M{x - r - 3} {y + 2} q4 -5 7 0 Z M{x + r + 3} {y + 2} q-4 -5 -7 0 Z" fill="#7aa34f" stroke="none"/>')


def nura_svg(arm_r=0, arm_l=0, mouth=0.0, blink=0, look=0, smile=False, crop=None, fingers=0, ln_l=150,
             hand_dy=0, hand_rot=0, creepy=False, jaw=0.0):
    vb = crop or (0, 0, 400, 680)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}">{ST}'
    # felt boots with embroidery + wool stockings
    for x in (152, 210):
        s += f'<rect x="{x + 6}" y="500" width="28" height="40" fill="#8a8590"/>'
        s += f'<path d="M{x} 530 h40 v76 q0 18 -16 18 h-30 q-10 0 -10 -12 Z" fill="#4a4650"/>'
        s += ''.join(f'<circle cx="{x + 8 + i * 12}" cy="548" r="3" fill="#d8323a" stroke="none"/>' for i in range(3))
        s += f'<path d="M{x + 4} 560 h32" stroke="#2f2c34" stroke-width="2" stroke-dasharray="4 4"/>'
    # skirt with little flowers + hem
    s += '<path d="M124 384 L276 384 L314 548 Q200 568 86 548 Z" fill="#2d3a6a"/>'
    rnd = random.Random(2)
    for _ in range(26):
        x, y = rnd.uniform(110, 290), rnd.uniform(400, 540)
        if 100 + (y - 384) * .22 < x < 300 - (y - 384) * .22:
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="3.2" fill="#f1ead7" stroke="none"/><circle cx="{x:.0f}" cy="{y:.0f}" r="1.4" fill="#d8323a" stroke="none"/>'
    s += '<path d="M92 532 Q200 552 308 532" stroke="#d8323a" stroke-width="6" fill="none"/>'
    # apron with cross-stitch border and pocket
    s += '<path d="M158 380 L242 380 L254 524 Q200 534 146 524 Z" fill="#f4f1ea"/>'
    s += ''.join(f'<path d="M{x - 4} 506 l8 8 M{x + 4} 506 l-8 8" stroke="#d8323a" stroke-width="2"/>' for x in range(156, 248, 12))
    s += '<rect x="178" y="430" width="44" height="34" rx="4" fill="#f4f1ea"/><path d="M182 438 h36" stroke="#d8323a" stroke-width="2" stroke-dasharray="3 3"/>'
    # blouse body + vest (dushegreika) with quilting and fur trim
    s += '<path d="M116 262 Q200 238 284 262 Q302 330 290 404 L110 404 Q98 330 116 262 Z" fill="#d9b36a"/>'
    s += '<path d="M116 262 Q150 250 180 252 L184 404 L110 404 Q98 330 116 262 Z" fill="#7a2430"/>'
    s += '<path d="M284 262 Q250 250 220 252 L216 404 L290 404 Q302 330 284 262 Z" fill="#7a2430"/>'
    for i in range(5):
        y = 272 + i * 26
        s += f'<path d="M116 {y} l60 26 M176 {y} l-60 26 M284 {y} l-60 26 M224 {y} l60 26" stroke="#5a1820" stroke-width="1.5" opacity=".8"/>'
    for (x0, d) in ((182, 1), (218, -1)):
        s += f'<path d="M{x0} 254 ' + ''.join(f'q{d * 8} 6 0 12 ' for _ in range(13)) + '" stroke="#e9dcc4" stroke-width="9" fill="none"/>'
    s += '<path d="M110 404 ' + ''.join('q6 8 12 0 ' for _ in range(6)) + '" stroke="#e9dcc4" stroke-width="8" fill="none"/>'
    s += '<path d="M218 404 ' + ''.join('q6 8 12 0 ' for _ in range(6)) + '" stroke="#e9dcc4" stroke-width="8" fill="none"/>'
    # arms: blouse sleeves rolled up, forearms
    def arm(x, ang, ln=150):
        return (f'<g transform="rotate({ang} {x + 15} 280)"><rect x="{x}" y="270" width="32" height="{min(ln, 150) * .55:.0f}" rx="15" fill="#d9b36a"/>'
                f'<rect x="{x - 2}" y="{270 + min(ln, 150) * .5:.0f}" width="36" height="14" rx="6" fill="#c49a50"/>'
                f'<rect x="{x + 4}" y="{280 + min(ln, 150) * .55:.0f}" width="24" height="{ln - min(ln, 150) * .55 - 4:.0f}" rx="11" fill="{SK}"/>'
                f'<circle cx="{x + 16}" cy="{280 + ln:.0f}" r="15" fill="{SK}"/></g>')
    s += arm(88, arm_r)
    arm_l_svg = arm(280, -arm_l, ln_l)
    if ln_l <= 150:
        s += arm_l_svg
    # coral beads
    s += ''.join(f'<circle cx="{200 + 42 * math.cos(a):.0f}" cy="{250 + 20 * math.sin(a):.0f}" r="5" fill="#e0483a" stroke-width="2"/>' for a in [i * .26 + .35 for i in range(10)])
    s += ''.join(f'<circle cx="{200 + 50 * math.cos(a):.0f}" cy="{256 + 28 * math.sin(a):.0f}" r="4.5" fill="#e0483a" stroke-width="2"/>' for a in [i * .25 + .4 for i in range(10)])
    # headscarf (green with roses) framing the face, knot under the chin
    s += '<path d="M128 214 Q112 64 200 58 Q288 64 272 214 Q262 254 200 262 Q138 254 128 214 Z" fill="#3f6b4c"/>'
    for (x, y) in ((150, 100), (200, 80), (250, 100), (136, 160), (264, 160), (176, 76), (226, 78)):
        s += _rose(x, y, 6)
    s += '<path d="M132 210 Q200 226 268 210" stroke="#2d5038" stroke-width="3" fill="none"/>'
    # face in the original style (Zina-like), slightly refined
    face = '#e6e1d8' if creepy else '#f3cfae'
    s += f'<ellipse cx="200" cy="166" rx="60" ry="64" fill="{face}"/>'
    s += '<path d="M138 146 Q140 100 200 96 Q260 100 262 146 Q244 120 200 124 Q156 120 138 146 Z" fill="#d6d6dc"/>'
    s += '<path d="M200 98 V122" stroke="#a9a9b4" stroke-width="2"/>'
    for (x, y, d) in ((146, 132, -1), (140, 150, -1), (142, 168, -1), (254, 132, 1), (260, 150, 1), (258, 168, 1)):
        s += f'<path d="M{x} {y} q{d * 14} 6 {d * 10} 22 q{-d * 4} -10 {-d * 12} -14 Z" fill="#d6d6dc"/>'
    s += '<path d="M156 126 q20 -14 40 -12 M204 114 q20 -2 40 12 M150 140 q-4 14 2 28 M250 140 q4 14 -2 28" stroke="#a9a9b4" stroke-width="2" fill="none"/>'
    s += '<path d="M139 182 v10" stroke="#c99a2a" stroke-width="2"/><ellipse cx="139" cy="197" rx="4" ry="6" fill="#e8b84a" stroke-width="2"/>'
    s += '<path d="M261 182 v10" stroke="#c99a2a" stroke-width="2"/><ellipse cx="261" cy="197" rx="4" ry="6" fill="#e8b84a" stroke-width="2"/>'
    for cx in (176, 224):
        if creepy:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="#11141c"/><circle cx="{cx + look * 3}" cy="160" r="5" fill="#f4ffff" stroke="none"/>'
        elif blink:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="{face}"/><path d="M{cx - 11} 162 Q{cx} 168 {cx + 11} 162" fill="none" stroke-width="3"/>'
        else:
            s += f'<circle cx="{cx}" cy="160" r="20" fill="#fff"/><circle cx="{cx + 2 + look * 5}" cy="162" r="6.5" fill="#2b2420" stroke="none"/>'
            s += f'<circle cx="{cx + 4.5 + look * 5}" cy="159" r="2" fill="#fff" stroke="none"/>'
        s += f'<circle cx="{cx}" cy="160" r="22" fill="none" stroke="#7a4a26" stroke-width="7"/>'
    s += '<path d="M196 158 h8" stroke="#7a4a26" stroke-width="6"/>'
    s += '<path d="M200 170 Q214 190 198 196" fill="#e8b48e" stroke-width="3"/>'
    s += '<ellipse cx="152" cy="192" rx="13" ry="8" fill="#f09a86" stroke="none" opacity=".75"/><ellipse cx="248" cy="192" rx="13" ry="8" fill="#f09a86" stroke="none" opacity=".75"/>'
    s += '<circle cx="236" cy="206" r="3.2" fill="#5a3a2a" stroke="none"/>'
    s += '<path d="M158 186 Q164 192 172 190 M242 186 Q236 192 228 190" fill="none" stroke="#b98a6a" stroke-width="2"/>'
    if creepy:
        o = 10 + 26 * jaw
        s += f'<path d="M158 206 Q200 {226 + o} 242 206 Q200 214 158 206 Z" fill="#3a1418"/>'
    elif mouth > 0.15:
        h = 6 + 16 * mouth
        s += f'<path d="M184 210 Q200 204 216 210 Q214 {210 + h} 200 {212 + h} Q186 {210 + h} 184 210 Z" fill="#7a2f2a" stroke-width="3"/>'
    elif smile:
        s += '<path d="M182 210 Q200 224 218 210" fill="none" stroke-width="3"/>'
    else:
        s += '<path d="M186 214 Q200 208 214 214" fill="none" stroke-width="3"/>'
    # scarf knot + ends under the chin
    s += '<path d="M186 248 L164 290 L194 268 Z M214 248 L236 290 L206 268 Z" fill="#3f6b4c"/>' + _rose(176, 272, 4) + _rose(224, 272, 4)
    s += '<ellipse cx="200" cy="252" rx="13" ry="10" fill="#335a40"/>'
    if ln_l > 150:
        s += arm_l_svg
    if fingers:
        hx, hy = 112, 330
        s += f'<g transform="translate({hx} {hy + hand_dy:.1f}) rotate({hand_rot:.1f} 0 60)"><rect x="-26" y="-6" width="62" height="70" rx="22" fill="{SK}"/>'
        for i in range(fingers):
            s += f'<rect x="{-24 + i * 19}" y="-62" width="17" height="66" rx="8.5" fill="{SK}"/><path d="M{-20 + i * 19} -48 h9" stroke="{SK2}" stroke-width="1.5"/>'
        s += f'<rect x="32" y="18" width="40" height="16" rx="8" fill="{SK}"/><rect x="-32" y="56" width="72" height="44" rx="12" fill="#d9b36a"/><rect x="-34" y="54" width="76" height="12" rx="5" fill="#c49a50"/></g>'
    return s + '</g></svg>'


def vanya_head(blink=0, look=(0, 0), mouth='flat', frost=0.0, cheeks=False, bucket=False, carrot=False):
    """the original Misha head with the ushanka (eye highlights only)."""
    if mouth == 'gap':
        mouth = 'flat'
    s = C.misha_head(blink, look, mouth, frost, cheeks, bucket, carrot)
    if not blink:
        for cx in (136, 184):
            s += f'<circle cx="{cx + 5 + look[0] * 6}" cy="{161 + look[1] * 6}" r="2.2" fill="#fff" stroke="none"/>'
    return s


def vanya_body():
    """sweater with deer pattern + striped scarf, for the jar (coordinates of misha_in_jar)."""
    s = '<rect x="38" y="200" width="144" height="112" rx="30" fill="#2f6ab8"/>'
    s += '<rect x="38" y="236" width="144" height="26" fill="#f1ead7" stroke="none"/>'
    for x in (66, 110, 154):  # little deer
        s += f'<path d="M{x - 8} 256 l4 -8 h10 l4 -6 l2 6 h-4 l-2 8 M{x - 4} 248 v8 M{x + 6} 248 v8" stroke="#c0392f" stroke-width="2" fill="none"/>'
    s += ''.join(f'<path d="M{x} 240 l4 4 l4 -4" stroke="#c0392f" stroke-width="2" fill="none"/>' for x in range(44, 176, 12))
    s += '<path d="M60 200 Q110 222 160 200 L164 214 Q110 238 56 214 Z" fill="#e8742a"/>'
    s += ''.join(f'<path d="M{x} 204 l6 16" stroke="#f1ead7" stroke-width="5"/>' for x in range(68, 160, 16))
    return s


def vanya_full_svg(look=(0, 0), mouth='flat', blink=0):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -20 320 600">{ST}'
    s += '<rect x="112" y="370" width="42" height="120" rx="6" fill="#3a3a48"/><rect x="166" y="370" width="42" height="120" rx="6" fill="#3a3a48"/>'
    s += '<path d="M104 470 h54 v52 q0 12 -12 12 h-36 q-8 0 -8 -10 Z M162 470 h54 v52 q0 12 -12 12 h-36 q-8 0 -8 -10 Z" fill="#8d8a86"/>'
    s += '<rect x="66" y="236" width="32" height="128" rx="14" fill="#2f6ab8"/><rect x="66" y="340" width="32" height="12" fill="#f1ead7"/><circle cx="82" cy="372" r="16" fill="#c0392f"/>'
    s += '<rect x="222" y="236" width="32" height="128" rx="14" fill="#2f6ab8"/><rect x="222" y="340" width="32" height="12" fill="#f1ead7"/><circle cx="238" cy="372" r="16" fill="#c0392f"/>'
    s += '<path d="M82 360 Q160 420 238 360" stroke="#f1ead7" stroke-width="2" fill="none"/>'
    s += '<rect x="94" y="222" width="132" height="152" rx="28" fill="#2f6ab8"/>'
    s += '<rect x="94" y="270" width="132" height="34" fill="#f1ead7" stroke="none"/><path d="M94 270 H226 M94 304 H226" stroke-width="2"/>'
    for x in (118, 160, 202):
        s += f'<path d="M{x - 10} 296 l5 -10 h12 l5 -8 l3 8 h-5 l-3 10 M{x - 5} 286 v10 M{x + 8} 286 v10" stroke="#c0392f" stroke-width="2.5" fill="none"/>'
    s += ''.join(f'<path d="M{x} 276 l5 5 l5 -5" stroke="#c0392f" stroke-width="2" fill="none"/>' for x in range(100, 222, 14))
    s += '<path d="M104 222 Q160 250 216 222 L220 240 Q160 270 100 240 Z" fill="#e8742a"/>'
    s += ''.join(f'<path d="M{x} 228 l6 18" stroke="#f1ead7" stroke-width="6"/>' for x in range(114, 210, 18))
    s += '<path d="M196 244 l12 60 l16 -4 l-8 -58" fill="#e8742a"/><path d="M200 262 h14 M204 282 h14" stroke="#f1ead7" stroke-width="5"/>'
    s += vanya_head(blink, look, mouth)
    return s + '</g></svg>'
