import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
"""Original backgrounds in the Storozhka flat-vector manner (outline #2b2420, flat fills, soft glows)."""
import random, math

ST = 'stroke="#2b2420" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"'
DEFS = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1029"/>'
        '<stop offset=".45" stop-color="#232552"/><stop offset=".62" stop-color="#3d3368"/></linearGradient>'
        '<linearGradient id="snow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b3bedb"/><stop offset="1" stop-color="#e4eaf5"/></linearGradient>'
        '<filter id="b10" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="10"/></filter>'
        '<filter id="b20" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="22"/></filter>'
        '<pattern id="logs" width="40" height="22" patternUnits="userSpaceOnUse"><rect width="40" height="22" fill="#7a5234"/>'
        '<path d="M0 21 H40" stroke="#4e321f" stroke-width="3"/><path d="M6 8 q8 -3 16 0 M24 14 q6 -2 12 0" stroke="#694529" stroke-width="2" fill="none"/></pattern>'
        '</defs>')


def pine(x, y, h, dark='#1d2a45', snowc='#eef3fb'):
    w = h * .52
    s = f'<rect x="{x - 5}" y="{y - 14}" width="10" height="16" fill="#3b2a1e" {ST}/>'
    for i in range(4):
        ty = y - h + i * h * .22; by = ty + h * .34; ww = w * (.35 + .22 * i)
        s += f'<path d="M{x} {ty} L{x + ww / 2} {by} L{x - ww / 2} {by} Z" fill="{dark}" {ST}/>'
        s += f'<path d="M{x} {ty} L{x + ww * .22} {ty + h * .12} L{x + ww * .08} {ty + h * .1} L{x - ww * .05} {ty + h * .14} L{x - ww * .22} {ty + h * .12} Z" fill="{snowc}" stroke="none"/>'
        s += f'<path d="M{x - ww / 2 + 4} {by - 3} q{ww / 4} -8 {ww / 2} 0 q{ww / 4} -8 {ww / 2 - 8} 0" fill="none" stroke="{snowc}" stroke-width="4"/>'
    return s


def izba(lit=True):
    win = '#ffd27a' if lit else '#1a2042'
    glow = (f'<circle cx="230" cy="530" r="70" fill="#ffc560" opacity=".45" filter="url(#b20)"/>'
            f'<circle cx="352" cy="560" r="40" fill="#ffc560" opacity=".5" filter="url(#b20)"/>') if lit else ''
    s = glow
    # log body with round log ends
    s += f'<rect x="160" y="430" width="230" height="215" fill="url(#logs)" {ST}/>'
    for y in range(440, 640, 22):
        s += f'<circle cx="160" cy="{y}" r="10" fill="#a07650" {ST}/><circle cx="160" cy="{y}" r="4" fill="none" stroke="#6e4a2e" stroke-width="2"/>'
        s += f'<circle cx="390" cy="{y}" r="10" fill="#a07650" {ST}/><circle cx="390" cy="{y}" r="4" fill="none" stroke="#6e4a2e" stroke-width="2"/>'
    # steep gable roof with heavy snow
    s += f'<path d="M134 448 L275 300 L416 448 Z" fill="#4a3324" {ST}/>'
    s += f'<path d="M190 440 L275 352 L360 440 Z" fill="url(#logs)" {ST}/>'
    s += f'<path d="M122 452 L275 288 L428 452 L410 458 Q395 446 380 458 Q362 444 346 458 L275 318 L204 458 Q188 444 170 458 Q155 446 140 458 Z" fill="#f4f7fc" {ST}/>'
    # attic carved round window
    s += f'<circle cx="275" cy="400" r="20" fill="#f1ead7" {ST}/><circle cx="275" cy="400" r="12" fill="{win}" {ST}/>'
    # icicles
    for x in range(206, 352, 13):
        s += f'<path d="M{x} 458 l4 {10 + (x * 7) % 14} l4 -{10 + (x * 7) % 14}" fill="#dff2ff" stroke="#2b2420" stroke-width="1.5"/>'
    # window with carved frame (nalichnik) and blue shutters
    s += f'<rect x="168" y="482" width="26" height="92" fill="#3d6aa8" {ST}/><rect x="266" y="482" width="26" height="92" fill="#3d6aa8" {ST}/>'
    s += f'<path d="M176 492 l10 10 M176 512 l10 10 M176 532 l10 10 M274 492 l10 10 M274 512 l10 10 M274 532 l10 10" stroke="#2a4f82" stroke-width="2"/>'
    s += f'<path d="M190 482 L230 456 L270 482 Z" fill="#f1ead7" {ST}/><circle cx="230" cy="472" r="4" fill="#3d6aa8" stroke="none"/>'
    s += f'<rect x="192" y="484" width="76" height="90" fill="#f1ead7" {ST}/>'
    s += f'<rect x="202" y="494" width="56" height="70" fill="{win}" {ST}/><path d="M230 494 V564 M202 522 H258" stroke="#2b2420" stroke-width="3"/>'
    if lit:
        s += '<path d="M206 528 q8 -10 18 -6 q4 10 -6 18 Z" fill="#c0392f" stroke="#2b2420" stroke-width="1.5"/>'  # geranium
    s += f'<path d="M188 576 h84 l-6 12 h-72 Z" fill="#f1ead7" {ST}/>'
    for i in range(6):
        s += f'<circle cx="{198 + i * 13}" cy="594" r="5" fill="#f1ead7" {ST}/>'
    s += '<path d="M190 574 Q230 566 270 574" stroke="#f4f7fc" stroke-width="6" fill="none"/>'
    # door + porch canopy
    s += f'<rect x="318" y="520" width="62" height="125" fill="#5a3a24" {ST}/><path d="M326 530 h46 v52 h-46 Z M326 590 h46 v46 h-46 Z" fill="#6b4630" {ST}/>'
    s += f'<circle cx="370" cy="586" r="3.5" fill="#d9a441" stroke="none"/>'
    s += f'<path d="M306 512 L349 486 L392 512 Z" fill="#4a3324" {ST}/><path d="M300 514 L349 482 L398 514 L392 520 L349 492 L306 520 Z" fill="#f4f7fc" {ST}/>'
    if lit:
        s += f'<circle cx="398" cy="532" r="22" fill="#ffd27a" opacity=".55" filter="url(#b10)"/><rect x="392" y="524" width="12" height="16" rx="3" fill="#ffd98a" {ST}/>'
    else:
        s += f'<rect x="392" y="524" width="12" height="16" rx="3" fill="#2b3150" {ST}/>'
    # steps
    for i, y in enumerate((645, 657, 669)):
        s += f'<rect x="{308 - i * 6}" y="{y}" width="{82 + i * 12}" height="12" fill="#6b4630" {ST}/>'
    s += f'<path d="M302 645 q44 -8 88 0" stroke="#f4f7fc" stroke-width="5" fill="none"/>'
    # chimney
    s += f'<rect x="318" y="318" width="26" height="70" fill="#b0453a" {ST}/><rect x="312" y="310" width="38" height="12" fill="#f4f7fc" {ST}/>'
    s += f'<path d="M322 340 h18 M318 356 h26 M322 372 h18" stroke="#8a3027" stroke-width="2"/>'
    return s


def ext_svg(lit=True):
    rnd = random.Random(7)
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960">{DEFS}<rect width="540" height="960" fill="url(#sky)"/>'
    for _ in range(140):
        x, y, r = rnd.uniform(0, 540), rnd.uniform(0, 520), rnd.choice([.8, 1, 1.3, 1.8])
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{rnd.uniform(.4, 1):.2f}"/>'
    # moon (left) + glow
    s += '<circle cx="110" cy="130" r="80" fill="#fff6d8" opacity=".25" filter="url(#b20)"/><circle cx="110" cy="130" r="38" fill="#f3ecd2" stroke="#2b2420" stroke-width="3"/>'
    s += '<circle cx="98" cy="120" r="7" fill="#ddd3b4"/><circle cx="122" cy="142" r="5" fill="#ddd3b4"/><circle cx="118" cy="114" r="3.5" fill="#ddd3b4"/>'
    # purple haze band
    s += '<ellipse cx="380" cy="230" rx="260" ry="40" fill="#8a5bbf" opacity=".25" filter="url(#b20)"/>'
    # smoke
    for i, (x, y, r) in enumerate([(331, 288, 13), (338, 256, 17), (330, 220, 21), (344, 180, 25), (334, 136, 28)]):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c9cde4" opacity="{.55 - i * .08:.2f}"/>'
    # distant forest hill
    s += '<path d="M0 470 Q140 420 280 450 Q420 420 540 460 L540 620 L0 620 Z" fill="#26325a"/>'
    for i in range(22):
        x = i * 26 + rnd.uniform(-6, 6)
        s += pine(x, 480 + rnd.uniform(-10, 14), rnd.uniform(60, 95), '#1b2440', '#cfd9ee')
    # neighbour huts
    for (x, w) in ((40, 70), (468, 66)):
        s += f'<rect x="{x - w / 2}" y="520" width="{w}" height="46" fill="#4d3a33" {ST}/><path d="M{x - w / 2 - 8} 524 L{x} 488 L{x + w / 2 + 8} 524 Z" fill="#eef3fb" {ST}/>'
        s += f'<rect x="{x - 8}" y="532" width="16" height="16" fill="{"#ffd27a" if lit else "#1a2042"}" {ST}/>'
    # snow ground
    s += '<path d="M0 600 Q270 580 540 604 L540 960 L0 960 Z" fill="url(#snow)"/>'
    # birches
    for bx in (126, 522):
        s += f'<rect x="{bx}" y="360" width="13" height="260" fill="#f2f2f2" {ST}/>'
        for yy in range(380, 610, 26):
            s += f'<path d="M{bx} {yy} h6 M{bx + 13} {yy + 12} h-6" stroke="#2b2420" stroke-width="3"/>'
        s += f'<path d="M{bx + 6} 380 L{bx - 30} 330 M{bx + 6} 410 L{bx + 40} 360 M{bx - 12} 352 L{bx - 22} 320" stroke="#2b2420" stroke-width="3" fill="none"/>'
    # little bathhouse behind the right fence
    s += (f'<rect x="452" y="548" width="76" height="52" fill="url(#logs)" {ST}/><path d="M444 552 L490 520 L536 552 Z" fill="#f4f7fc" {ST}/>'
          f'<rect x="470" y="562" width="14" height="14" fill="{"#ffb35a" if lit else "#1a2042"}" {ST}/><rect x="500" y="526" width="10" height="22" fill="#6b4630" {ST}/>')
    s += izba(lit)
    # woodpile
    for row in range(3):
        for i in range(5 - row):
            cx, cy = 52 + i * 21 + row * 10, 640 - row * 19
            s += f'<circle cx="{cx}" cy="{cy}" r="10" fill="#c08a5a" {ST}/><circle cx="{cx}" cy="{cy}" r="4" fill="none" stroke="#8a5f3a" stroke-width="2"/>'
    s += f'<path d="M30 590 L150 590 L144 580 L36 580 Z" fill="#f4f7fc" {ST}/>'
    # well (right)
    s += (f'<rect x="440" y="600" width="70" height="56" fill="url(#logs)" {ST}/><rect x="446" y="540" width="8" height="64" fill="#5a3a24" {ST}/>'
          f'<rect x="496" y="540" width="8" height="64" fill="#5a3a24" {ST}/><path d="M430 548 L475 514 L520 548 Z" fill="#4a3324" {ST}/>'
          f'<path d="M426 550 L475 508 L524 550 L516 554 L475 520 L434 554 Z" fill="#f4f7fc" {ST}/><rect x="452" y="566" width="46" height="8" fill="#7a5234" {ST}/>'
          f'<path d="M470 574 v18" stroke="#2b2420" stroke-width="2"/><rect x="462" y="590" width="18" height="16" fill="#8a929b" {ST}/>'
          f'<path d="M436 600 q38 -10 78 0" stroke="#f4f7fc" stroke-width="6" fill="none"/>')
    # fence
    for x in list(range(0, 150, 18)) + list(range(410, 540, 18)):
        if 430 < x < 515: continue
        s += f'<path d="M{x} 670 V618 l6 -8 l6 8 V670 Z" fill="#6b4a33" {ST}/><ellipse cx="{x + 6}" cy="{611}" rx="7" ry="3.5" fill="#f4f7fc" stroke="none"/>'
    s += f'<rect x="0" y="632" width="150" height="7" fill="#5a3d2a" {ST}/>'
    if lit:
        s += '<ellipse cx="236" cy="700" rx="110" ry="30" fill="#ffd27a" opacity=".28" filter="url(#b20)"/>'
    # lantern pole
    s += (f'<rect x="468" y="610" width="8" height="120" fill="#3b2a1e" {ST}/><path d="M462 610 h20 l-4 -8 h-12 Z" fill="#3b2a1e" {ST}/>'
          f'<rect x="463" y="586" width="18" height="22" rx="3" fill="{"#ffd98a" if lit else "#2b3150"}" {ST}/>')
    if lit:
        s += '<circle cx="472" cy="597" r="30" fill="#ffd27a" opacity=".5" filter="url(#b10)"/><ellipse cx="472" cy="736" rx="60" ry="14" fill="#ffd27a" opacity=".25" filter="url(#b10)"/>'
    # sled by the woodpile
    s += (f'<path d="M48 712 h88 q14 0 16 -14" fill="none" stroke="#2b2420" stroke-width="5"/><rect x="56" y="690" width="76" height="12" rx="3" fill="#b0453a" {ST}/>'
          f'<path d="M66 702 v10 M120 702 v10" stroke="#2b2420" stroke-width="3"/>')
    # path + footprints
    s += '<path d="M318 676 Q300 760 250 960 L360 960 Q370 790 392 676 Z" fill="#c4cde4" opacity=".7"/>'
    for i in range(9):
        y = 700 + i * 28; x = 345 - i * 6 + (8 if i % 2 else -8)
        s += f'<ellipse cx="{x}" cy="{y}" rx="5" ry="8" fill="#9aa6c6"/>'
    # foreground pines
    s += pine(28, 960, 300, '#1d2a45') + pine(530, 975, 330, '#1d2a45')
    # foreground drifts
    s += '<path d="M0 880 Q120 840 240 880 Q380 830 540 870 L540 960 L0 960 Z" fill="#eef2fa" stroke="#b3bedb" stroke-width="3"/>'
    s += '</svg>'
    return s


def bedroom_svg():
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 960">{DEFS}'
    s += '<defs><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a3f2b"/><stop offset="1" stop-color="#3a281b"/></linearGradient></defs>'
    s += '<rect width="540" height="640" fill="url(#logs)"/>'
    s += '<rect y="640" width="540" height="320" fill="url(#fl)"/>'
    for y in range(668, 960, 40):
        s += f'<path d="M0 {y} H540" stroke="#2e2015" stroke-width="3"/>'
    s += ''.join(f'<path d="M{x} {668 + (i % 2) * 40} v40" stroke="#2e2015" stroke-width="2"/>' for i, x in enumerate(range(40, 540, 90)))
    # russian stove on the left (warm embers)
    s += (f'<rect x="0" y="300" width="130" height="350" fill="#efe6d6" {ST}/><rect x="-6" y="286" width="150" height="20" fill="#e2d6c0" {ST}/>'
          f'<rect x="30" y="500" width="72" height="56" rx="26" fill="#2b2018" {ST}/><ellipse cx="66" cy="540" rx="26" ry="10" fill="#ff8a3a" opacity=".9"/>'
          '<circle cx="66" cy="530" r="44" fill="#ff8a3a" opacity=".25" filter="url(#b20)"/>'
          + ''.join(f'<rect x="{12 + (i % 3) * 38}" y="{340 + (i // 3) * 40}" width="26" height="12" fill="#c76a4a" stroke="#2b2420" stroke-width="2"/>' for i in range(9)) +
          f'<rect x="0" y="240" width="40" height="50" fill="#efe6d6" {ST}/>')
    # window with curtains + frost
    s += f'<rect x="250" y="150" width="170" height="190" fill="#f1ead7" {ST}/><rect x="262" y="162" width="146" height="166" fill="#16204a" {ST}/>'
    s += '<circle cx="378" cy="200" r="15" fill="#f3ecd2"/>'
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff"/>' for x, y in ((290, 190), (330, 230), (300, 280), (360, 260), (390, 300)))
    s += '<path d="M262 328 q20 -30 40 -6 q10 -26 34 -4 q14 -22 36 -2 q18 -18 36 6 L408 328 Z" fill="#dff2ff" opacity=".85"/>'
    s += '<path d="M335 162 V328 M262 240 H408" stroke="#f1ead7" stroke-width="7"/>'
    s += f'<path d="M240 140 h190" stroke="#5a3a24" stroke-width="7"/>'
    for (x0, d) in ((236, 1), (434, -1)):
        s += f'<path d="M{x0} 140 q{d * 40} 90 {d * 10} 220 l{d * 34} 0 q{d * -10} -120 {d * 16} -220 Z" fill="#b0453a" {ST}/>'
        s += ''.join(f'<circle cx="{x0 + d * (14 + (j % 2) * 10)}" cy="{170 + j * 30}" r="3" fill="#f1d27a" stroke="none"/>' for j in range(6))
    s += f'<path d="M244 344 h182 l-10 14 h-162 Z" fill="#f1ead7" {ST}/>'
    s += '<path d="M262 328 L170 760 L520 760 L408 328 Z" fill="#cfd8ff" opacity=".10"/>'
    # embroidered towel over a small mirror
    s += f'<rect x="452" y="170" width="60" height="80" rx="8" fill="#8fa3b8" {ST}/><path d="M440 166 h84 v40 l-10 70 h-64 l-10 -70 Z" fill="#f4f1ea" {ST}/>'
    s += '<path d="M446 250 h72 M446 262 h72" stroke="#c0392f" stroke-width="5"/><path d="M452 236 l8 -8 l8 8 l8 -8 l8 8 l8 -8 l8 8" stroke="#c0392f" stroke-width="2.5" fill="none"/>'
    # wall clock + shelf with jars
    s += f'<rect x="170" y="140" width="56" height="74" rx="9" fill="#6b4630" {ST}/><circle cx="198" cy="172" r="19" fill="#f1ead7" {ST}/>'
    s += f'<path d="M198 172 V160 M198 172 L208 178" stroke="#2b2420" stroke-width="3"/><path d="M188 214 V290 M208 214 V270" stroke="#2b2420" stroke-width="2"/>'
    s += f'<rect x="182" y="290" width="12" height="20" fill="#d9a441" {ST}/><rect x="202" y="270" width="12" height="20" fill="#d9a441" {ST}/>'
    s += f'<rect x="150" y="400" width="120" height="9" fill="#5a3a24" {ST}/>'
    for i, c in enumerate(('#7aa34f', '#c0392f', '#e3b65c')):
        x = 158 + i * 38
        s += f'<rect x="{x}" y="362" width="28" height="38" rx="6" fill="#dfe9f2" {ST}/><rect x="{x + 4}" y="372" width="20" height="24" rx="4" fill="{c}" stroke="none"/><rect x="{x - 2}" y="356" width="32" height="8" fill="#d9d9d9" {ST}/>'
    # chest with a sleeping cat
    s += (f'<rect x="400" y="560" width="130" height="90" rx="8" fill="#8f2e3a" {ST}/><path d="M400 584 h130 M400 626 h130" stroke="#d9a441" stroke-width="5"/>'
          f'<rect x="456" y="592" width="18" height="22" fill="#d9a441" {ST}/>'
          f'<path d="M418 560 q10 -36 50 -34 q40 2 44 34 Z" fill="#e8742a" {ST}/><path d="M424 540 l4 -14 l10 10 M456 528 l10 -12 l4 14" fill="#e8742a" {ST}/>'
          '<path d="M434 548 q6 4 12 0 M454 546 q6 4 12 0" stroke="#2b2420" stroke-width="2.5" fill="none"/><path d="M500 556 q30 -10 20 -40" stroke="#2b2420" stroke-width="6" fill="none"/><path d="M500 556 q30 -10 20 -40" stroke="#e8742a" stroke-width="3" fill="none"/>')
    s += '<text x="470" y="508" font-family="Inter" font-weight="900" font-size="18" fill="#fff" stroke="#2b2420" stroke-width="3" paint-order="stroke">z</text>'
    # rag rug
    s += f'<ellipse cx="270" cy="880" rx="210" ry="50" fill="#8f2e3a" {ST}/><ellipse cx="270" cy="880" rx="160" ry="36" fill="#d9a441" {ST}/><ellipse cx="270" cy="880" rx="100" ry="22" fill="#3d6aa8" {ST}/>'
    s += '<rect width="540" height="960" fill="#0b1030" opacity=".35"/>'
    s += '</svg>'
    return s


if __name__ == '__main__':
    open('ext_lit.svg', 'w').write(ext_svg(True))
    open('ext_dark.svg', 'w').write(ext_svg(False))
    open('bed_room.svg', 'w').write(bedroom_svg())
