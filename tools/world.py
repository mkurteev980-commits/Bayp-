import os as _os; REPO = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import math
import cairocffi as cairo
import art
from art import C

W, H = 720, 1280


def cam(ctx, cx, cy, s):
    ctx.translate(W / 2, H / 2); ctx.scale(s, s); ctx.translate(-cx, -cy)


def view_box(cx, cy, s):
    return cx - W / 2 / s, cy - H / 2 / s, cx + W / 2 / s, cy + H / 2 / s


def draw_world(ctx, camera, st):
    """st: dict of scene state."""
    cx, cy, s = camera
    ctx.save(); cam(ctx, cx, cy, s)
    x0, y0, x1, y1 = view_box(cx, cy, s)
    x0 -= 50; x1 += 50; y0 -= 50; y1 += 50
    art.sky(ctx, x0, y0, x1, 600)
    art.stars(ctx, x0, y0, x1, y1)
    ctx.restore()
    if st.get('moon'):
        mx, my, mr = st['moon']; art.moon(ctx, mx, my, mr)
    ctx.save(); cam(ctx, cx, cy, s)
    for bx in (-110, -25, 60, 760, 840):
        art.birch(ctx, bx, y0, 560, 17)
    art.ground(ctx, x0, x1, y1 + 50)
    art.fence(ctx, x0, 165, 560, 50)
    art.fence(ctx, 735, x1, 560, 50)
    if st.get('pot') is not None:
        art.pot(ctx, -20, 386, st['pot'])
    art.snowbox(ctx, 18, 380)
    lit = st.get('lit', True)
    art.house(ctx, lit=lit, attic_lit=st.get('attic', lit))
    art.woodpile(ctx, 548, 478)
    art.porch(ctx)
    art.tree(ctx, 108, 400, 600, 112)
    for k in st.get('crowd', []):  # khukhliki in yard (behind board)
        art.khukhlik(ctx, k['x'], k['y'], k.get('r', 24), seed=k.get('seed', 1), spoon=k.get('spoon', True),
                     dark=k.get('dark', False), step=k.get('step', 0), look=k.get('look', (0, 0)),
                     mouth=k.get('mouth', 'smile'))
    b = st.get('babka')
    if b and b.get('behind', True):
        art.babka_full(ctx, b['x'], b['feet'], b['h'], arm=b.get('arm'), mouth=b.get('mouth', 0),
                       sheet=b.get('sheet'), blink=b.get('blink', 0))
    art.board(ctx)
    art.lyosha(ctx, **st.get('lyosha', {}))
    for k in st.get('front', []):  # khukhliki in front of / on the board
        art.khukhlik(ctx, k['x'], k['y'], k.get('r', 24), seed=k.get('seed', 1), spoon=k.get('spoon', True),
                     step=k.get('step', 0), look=k.get('look', (0, 0)), mouth=k.get('mouth', 'smile'))
    if b and not b.get('behind', True):
        art.babka_full(ctx, b['x'], b['feet'], b['h'], arm=b.get('arm'), mouth=b.get('mouth', 0),
                       sheet=b.get('sheet'), blink=b.get('blink', 0))
    for (fx, fy, fa) in st.get('flour', []):
        art.ellipse(ctx, fx, fy, 2.2, 2.2); art.col(ctx, (1, 1, 1), fa); ctx.fill()
    ctx.restore()
