#!/usr/bin/env python3
"""Front elevation of the tower, drawn like an architect's sheet. True to 1:10 when printed at 100%.
Writes assets/elevation.svg (inlined into the cover) and tower_test.html (a large preview)."""
import math
import random

S = 72 / 254.0                      # points per model millimetre at 1:10
PAPER, INK, MUTE, RED = '#eeece7', '#1c1b1a', '#66635f', '#b3261e'
W, H = 224.0, 312.0                 # panel size in points
CX, GY = 136.0, 256.0               # centre line x and ground line y
o = []
marks = []                          # (section name, index into o), so a key drawing can ink one part of the tower
WK, WMIN, DETAIL = 1.0, 0.0, True   # line weight factor, thinnest line allowed, fine detail on or off


def sw(w):
    return f'{max(w * WK, WMIN):.3g}'


def mark(name):
    marks.append((name, len(o)))


def X(x):
    return CX + x * S


def Y(y):
    return GY - y * S


def p(x, y):
    return f'{X(x):.2f} {Y(y):.2f}'


def sn(a):
    return math.sin(math.radians(a))


def cs(a):
    return math.cos(math.radians(a))


def poly(pts, w=0.45, fill=PAPER, close=True, col=INK):
    d = 'M' + ' L'.join(p(x, y) for x, y in pts) + (' Z' if close else '')
    o.append(f'<path d="{d}" fill="{fill if close else "none"}" stroke="{col}" stroke-width="{sw(w)}"/>')


def dstr(cmds):
    return ' '.join('Z' if c == 'Z' else c[0] + ' '.join(p(*q) for q in c[1:]) for c in cmds)


def pth(cmds, w=0.45, fill=PAPER, col=INK):
    o.append(f'<path d="{dstr(cmds)}" fill="{fill}" stroke="{col}" stroke-width="{sw(w)}"/>')


def ln(x1, y1, x2, y2, w=0.25, col=INK):
    o.append(f'<line x1="{X(x1):.2f}" y1="{Y(y1):.2f}" x2="{X(x2):.2f}" y2="{Y(y2):.2f}" stroke="{col}" stroke-width="{sw(w)}"/>')


def ell(x, y, rx, ry, w=0.3, fill=PAPER, col=INK):
    o.append(f'<ellipse cx="{X(x):.2f}" cy="{Y(y):.2f}" rx="{rx * S:.2f}" ry="{ry * S:.2f}" fill="{fill}" stroke="{col}" stroke-width="{sw(w)}"/>')


# ---------------------------------------------------------------- building blocks
def drum(rb, rt, y0, y1, w=0.5):
    poly([(-rb, y0), (-rt, y1), (rt, y1), (rb, y0)], w)


def ribs(rb, rt, y0, y1, angs, w=0.22):
    # vertical ribs on a round shaft: evenly spaced round the drum, so they bunch up towards the edges
    for a in angs:
        ln(rb * sn(a), y0, rt * sn(a), y1, w)


def hband(rb, rt, y0, y1, y, w=0.22):
    r = rb + (rt - rb) * (y - y0) / (y1 - y0)
    ln(-r, y, r, y, w)


def spikes(r, y, h, bw, angs, w=0.3, lean=0.0):
    for a in sorted(angs, key=lambda a: -abs(a)):
        x = r * sn(a)
        hw = max(bw * cs(a), bw * 0.3) / 2
        poly([(x - hw, y), (x + lean * sn(a), y + h), (x + hw, y)], w)


def merlons(r, y, h, half, angs, w=0.3):
    for a in sorted(angs, key=lambda a: -abs(a)):
        x0, x1 = r * sn(a - half), r * sn(a + half)
        poly([(x0, y), (x0, y + h), (x1, y + h), (x1, y)], w)


def lancet_cmds(x, y0, y1, wd):
    hw = wd / 2
    rise = wd * 0.9
    return [('M', (x - hw, y0)), ('L', (x - hw, y1)), ('Q', (x - hw, y1 + rise * 0.6), (x, y1 + rise)),
            ('Q', (x + hw, y1 + rise * 0.6), (x + hw, y1)), ('L', (x + hw, y0)), 'Z']


def lancet(x, y0, y1, wd, fill=INK, w=0.25):
    pth(lancet_cmds(x, y0, y1, wd), w, fill)


def rock(outline, facets, w=0.45):
    poly(outline, w)
    for a, b in facets:
        ln(a[0], a[1], b[0], b[1], 0.2)


def rubble(x0, x1, seed, hmax=25):
    rnd = random.Random(seed)
    stones = []
    x = x0
    while x < x1 - 8:
        wd = rnd.uniform(11, 25)
        stones.append((x, min(wd, x1 - x), rnd.uniform(8, hmax), rnd.random(), rnd.random()))
        x += wd * rnd.uniform(0.5, 0.8)
    for x, wd, ht, r1, r2 in sorted(stones, key=lambda s: -s[2]):      # tall stones at the back
        c = (x + wd * (0.3 + 0.2 * r1), ht)
        poly([(x, 0), (x + wd * (0.04 + 0.12 * r1), ht * (0.45 + 0.3 * r2)), c,
              (x + wd * (0.68 + 0.14 * r2), ht * (0.72 + 0.2 * r1)), (x + wd * 0.97, ht * (0.25 + 0.3 * r2)), (x + wd, 0)], 0.3)
        ln(c[0], c[1], x + wd * (0.42 + 0.2 * r2), 0, 0.2)


def pier(x, y0, y1, spike, wb=15, wt=10):
    ym = y0 + (y1 - y0) * 0.55
    poly([(x - wb / 2, y0), (x - wb / 2, ym), (x - wt / 2, ym + 7), (x - wt / 2, y1), (x, y1 + spike),
          (x + wt / 2, y1), (x + wt / 2, ym + 7), (x + wb / 2, ym), (x + wb / 2, y0)], 0.45)
    ln(x - wt / 2, y1, x + wt / 2, y1, 0.2)


def turret(x, y0, y1, hw=11):
    poly([(x - hw, y0), (x - hw + 1, y1), (x + hw - 1, y1), (x + hw, y0)], 0.45)
    ln(x - hw + .2, y0 + 10, x + hw - .2, y0 + 10, 0.2)
    if y1 - y0 > 40:
        lancet(x, y1 - 32, y1 - 18, 3.6)
        lancet(x, y0 + 18, y0 + 28, 3.2)
    else:
        lancet(x, y1 - 12, y1 - 5, 3.2)
    for dx in (-5.75, 5.75):
        poly([(x + dx - 2, y1 + 13), (x + dx, y1 + 32), (x + dx + 2, y1 + 13)], 0.3)
    poly([(x - hw + 1, y1), (x - hw - 4, y1 + 7), (x - hw - 4, y1 + 13), (x + hw + 4, y1 + 13), (x + hw + 4, y1 + 7),
          (x + hw - 1, y1)], 0.45)
    ln(x - hw - 4, y1 + 7, x + hw + 4, y1 + 7, 0.2)
    for dx in (-hw - 4, -3.5, hw - 3):
        poly([(x + dx, y1 + 13), (x + dx, y1 + 20), (x + dx + 7, y1 + 20), (x + dx + 7, y1 + 13)], 0.3)


def minifig(x):
    # a LEGO minifigure, 40 mm tall, standing on the table for scale
    poly([(x - 8, 0), (x - 8, 12.5), (x + 8, 12.5), (x + 8, 0)], 0.3)
    ln(x, 0, x, 11, 0.2)
    poly([(x - 8.2, 12.5), (x - 8.2, 15), (x + 8.2, 15), (x + 8.2, 12.5)], 0.3)
    for sg in (-1, 1):
        poly([(x + sg * 6.4, 27), (x + sg * 10.6, 25.4), (x + sg * 12.6, 17), (x + sg * 9.8, 16.3), (x + sg * 8.2, 22.5)], 0.3)
        ell(x + sg * 11.4, 14.7, 1.9, 1.9, 0.3)
    poly([(x - 8, 15), (x - 6.3, 27.5), (x + 6.3, 27.5), (x + 8, 15)], 0.3)
    poly([(x - 3, 27.5), (x - 3, 29), (x + 3, 29), (x + 3, 27.5)], 0.25)
    o.append(f'<rect x="{X(x - 5.2):.2f}" y="{Y(38.2):.2f}" width="{10.4 * S:.2f}" height="{9.2 * S:.2f}" rx="{1.7 * S:.2f}" '
             f'fill="{PAPER}" stroke="{INK}" stroke-width="0.3"/>')
    poly([(x - 2.4, 38.2), (x - 2.4, 40), (x + 2.4, 40), (x + 2.4, 38.2)], 0.25)


def tower_geometry():
    mark('tower')
    # upper shaft
    drum(46, 41, 595, 716)
    ribs(46, 41, 595, 716, [-80, -64, -44, -20, 20, 44, 64, 80])
    for yy in (622, 626, 700, 704):
        hband(46, 41, 595, 716, yy)
    lancet(0, 640, 682, 5.6)
    for sg in (-1, 1):
        lancet(sg * 23.5, 650, 670, 3.2)

    # crown, horns and the Eye
    pth([('M', (-41, 716)), ('Q', (-45, 739), (-64, 747)), ('L', (-64, 753)), ('L', (64, 753)), ('L', (64, 747)),
         ('Q', (45, 739), (41, 716)), 'Z'], 0.5)
    ln(-64, 747, 64, 747, 0.22)
    for a in (-58, -36, -12, 12, 36, 58):
        ln(41 * sn(a), 716, 62 * sn(a), 747, 0.2)
    for sg in (-1, 1):
        pth([('M', (sg * 64, 753)), ('Q', (sg * 58, 795), (sg * 45, 830)), ('Q', (sg * 46, 783), (sg * 29, 753)), 'Z'], 0.5)
        pth([('M', (sg * 45, 828)), ('Q', (sg * 51, 790), (sg * 48, 753))], 0.2, 'none')
    ex, ey = 0.0, 779.0
    star = []
    N = 24
    for i in range(2 * N):
        a = math.pi * i / N + 0.07
        r = (33.5 if i % 2 == 0 else 27.0) * (1 + 0.05 * math.sin(i * 1.9))
        star.append((ex + r * math.cos(a), ey + r * math.sin(a) * 0.93))
    poly(star, 0.35, col=RED)
    ell(ex, ey, 23.5, 21.5, 0.25, col=RED)
    pth([('M', (-21, ey)), ('Q', (0, ey + 25), (21, ey)), ('Q', (0, ey - 25), (-21, ey)), 'Z'], 0.4, col=RED)
    pth([('M', (0, ey + 11.5)), ('Q', (4.6, ey), (0, ey - 11.5)), ('Q', (-4.6, ey), (0, ey + 11.5)), 'Z'], 0.25, RED, RED)
    spikes(64, 753, 11, 7, [-34, -17, 0, 17, 34], 0.3)

    # lower shaft
    drum(60, 52, 415, 562)
    ribs(60, 52, 415, 562, [-80, -62, -40, -16, 16, 40, 62, 80])
    for yy in (430, 434, 540, 544):
        hband(60, 52, 415, 562, yy)
    lancet(0, 452, 474, 13)
    poly([(-16, 444), (-16, 452), (16, 452), (16, 444)], 0.35)
    ln(-12, 444, -8, 436, 0.25)
    ln(12, 444, 8, 436, 0.25)
    for sg in (-1, 1):
        lancet(sg * 26, 500, 524, 3.4)
        poly([(sg * 59.2, 430), (sg * 76, 446), (sg * 73, 500), (sg * 68, 536), (sg * 55.5, 498)], 0.4)
    # ring of spikes
    poly([(-52, 562), (-61, 575), (-61, 583), (61, 583), (61, 575), (52, 562)], 0.5)
    ln(-61, 575, 61, 575, 0.22)
    spikes(61, 583, 25, 10, range(-80, 81, 16), 0.3, lean=3)

    mark('throne')
    # throne room
    drum(92, 92, 268, 396)
    poly([(-92, 396), (-62, 416), (62, 416), (92, 396)], 0.5)
    for a in (-70, -48, -24, 0, 24, 48, 70):
        ln(92 * sn(a), 396, 62 * sn(a), 416, 0.2)
    ln(-92, 391, 92, 391, 0.22)
    for a in (-76, -53, -27, 0, 27, 53, 76):
        lancet(92 * sn(a), 316, 364, max(11 * cs(a), 2.4))
    for a in (-86, -65, -40, -13.5, 13.5, 40, 65, 86):
        x = 92 * sn(a)
        hw = max(3.4 * cs(a), 1.1)
        poly([(x - hw, 268), (x - hw, 399), (x, 410), (x + hw, 399), (x + hw, 268)], 0.3)

    mark('hall')
    # orc hall
    drum(166, 166, 180, 262)
    for yy in (189, 252, 256):
        ln(-166, yy, 166, yy, 0.22)
    for a in range(-72, 73, 9):
        lancet(166 * sn(a), 197, 232, max(12.5 * cs(a), 2.2))
    poly([(-170, 262), (-170, 268), (170, 268), (170, 262)], 0.45)
    merlons(170, 268, 8.5, 3.0, range(-78, 79, 12))
    turret(-128, 268, 338)
    turret(122, 268, 286)

    mark('wall')
    # base: curtain wall, coursing, battlements
    poly([(-204, 26), (-197, 172), (197, 172), (204, 26)], 0.5)
    rnd = random.Random(3)
    yy = 35.6
    while yy < 160:
        x = -192 + rnd.uniform(0, 14)
        while x < 190:
            if rnd.random() < 0.24:
                L = rnd.uniform(12, 34)
                if DETAIL:
                    ln(x, yy, min(x + L, 192), yy, 0.2)
                x += L
            x += rnd.uniform(6, 20)
        yy += 9.6
    ln(-197.4, 163, 197.4, 163, 0.22)
    for i in range(18):
        x = -195 + i * 22.3
        poly([(x, 172), (x, 180.5), (x + 11, 180.5), (x + 11, 172)], 0.3)
    for sg in (-1, 1):
        lancet(sg * 99, 44, 104, 36, PAPER, 0.3)
        lancet(sg * 99, 44, 101, 28, PAPER, 0.2)
        lancet(sg * 99, 58, 92, 6)
        lancet(sg * 164, 44, 98, 30, PAPER, 0.3)
        lancet(sg * 164, 44, 95, 23, PAPER, 0.2)
        lancet(sg * 164, 58, 88, 5)
        for dx in (-10, 10):
            poly([(sg * 99 + dx - 2.5, 140), (sg * 99 + dx - 2.5, 150), (sg * 99 + dx + 2.5, 150), (sg * 99 + dx + 2.5, 140)], 0.2, INK)
        pier(sg * 197, 26, 186, 20)
        pier(sg * 132, 26, 190, 22)
        pier(sg * 66, 26, 200, 30, 17, 11)
    mark('gate')
    # gatehouse
    poly([(-50, 26), (-50, 140), (0, 172), (50, 140), (50, 26)], 0.5)
    poly([(-43, 139), (0, 166.5), (43, 139)], 0.2, close=False)
    ell(0, 147, 5.5, 5.5, 0.3)
    ell(0, 147, 2, 2, 0.2, INK)
    lancet(0, 40, 90, 50, PAPER, 0.3)
    gate = lancet_cmds(0, 40, 88, 40)
    o.append(f'<clipPath id="gate"><path d="{dstr(gate)}"/></clipPath>')
    pth(gate, 0.3, INK)
    bars = ''.join(f'<line x1="{X(x):.2f}" y1="{Y(40):.2f}" x2="{X(x):.2f}" y2="{Y(126):.2f}"/>' for x in (-15, -9, -3, 3, 9, 15))
    bars += ''.join(f'<line x1="{X(-20):.2f}" y1="{Y(y):.2f}" x2="{X(20):.2f}" y2="{Y(y):.2f}"/>' for y in (51, 63, 75, 87, 99, 111))
    o.append(f'<g clip-path="url(#gate)" stroke="{PAPER}" stroke-width="0.3">{bars}</g>')
    for i in range(6):
        y = 2 + i * 6.4
        hw = 40 - i * 3.2
        poly([(-hw, y), (-hw, y + 6.4), (hw, y + 6.4), (hw, y)], 0.3)
    mark('rock')
    # the rock stair on the left, then the rubble at the foot of the wall
    poly([(-238, 0), (-234, 30), (-222, 44), (-226, 70), (-212, 86), (-214, 108), (-200, 128), (-190, 118), (-184, 96),
          (-172, 84), (-174, 58), (-160, 40), (-158, 18), (-146, 0)], 0.45)
    for seg in ([(-200, 128), (-202, 100), (-196, 72)], [(-226, 70), (-208, 64), (-196, 72), (-178, 60)],
                [(-222, 44), (-204, 36), (-186, 40)], [(-204, 36), (-206, 12)], [(-186, 40), (-172, 22)]):
        poly(seg, 0.2, close=False)
    mark('rubble')
    rubble(-230, -42, 7)
    rubble(42, 228, 11)
    mark('fig')
    minifig(246)


def drafting():
    def L(x1, y1, x2, y2, w=0.3, col=INK, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col}" stroke-width="{sw(w)}"{da}/>')


    def tick(x, y):
        L(x - 1.7, y + 1.7, x + 1.7, y - 1.7, 0.6)


    def T(x, y, s, size=5.4, anchor='start', weight=500, col=INK, ls=0.0, rot=None):
        tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ''
        o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" '
                 f'fill="{col}" letter-spacing="{ls}"{tr}>{s}</text>')


    XB, XD = 62.0, X(268)
    # ground line and hatching
    L(X(-258), GY, X(258), GY, 0.9)
    gx = X(-252)
    while gx < X(256):
        for i in range(3):
            L(gx + i * 1.7, GY + 0.9, gx + i * 1.7 - 2.6, GY + 3.5, 0.22)
        gx += 12.4
    # zones on the left
    L(XB, Y(0), XB, Y(830), 0.3)
    L(XB - 3, GY, X(-258), GY, 0.25, MUTE)
    for lv, xe in ((180, -214), (280, -176), (415, -68), (830, -50)):
        L(XB - 3, Y(lv), X(xe), Y(lv), 0.25, MUTE)
    for lv in (0, 180, 280, 415, 830):
        tick(XB, Y(lv))
    for y0, y1, a, b in ((415, 830, 'TOWER AND EYE', 'Bags 33 to 40'), (280, 415, 'THRONE ROOM', 'Bags 28 to 32'),
                         (180, 280, 'ORC HALL', 'Bags 20 to 27'), (0, 180, 'BASE', 'Bags 1 to 19')):
        ym = (Y(y0) + Y(y1)) / 2
        T(XB - 5, ym - 1.2, a, 5.9, 'end', 600, INK, 0.35)
        T(XB - 5, ym + 5.8, b, 5.9, 'end', 400, MUTE)
    # overall height on the right
    L(XD, Y(0), XD, Y(830), 0.3)
    L(X(50), Y(830), XD + 3, Y(830), 0.25, MUTE)
    L(X(258), GY, XD + 3, GY, 0.25, MUTE)
    tick(XD, Y(0))
    tick(XD, Y(830))
    T(XD - 2.6, (Y(0) + Y(830)) / 2, '830', 6.2, 'middle', 500, INK, 0.2, rot=-90)
    # overall width underneath
    YD = GY + 16
    L(X(-225), YD, X(225), YD, 0.3)
    for sg in (-1, 1):
        L(X(sg * 225), GY + 5, X(sg * 225), YD + 3, 0.25, MUTE)
        tick(X(sg * 225), YD)
    T(CX, YD - 2.4, '450', 6.2, 'middle', 500, INK, 0.2)
    # centre line
    L(CX, Y(850), CX, GY + 6, 0.25, MUTE, '7 1.6 1.2 1.6')
    T(CX + 2.2, Y(850) + 4.4, 'CL', 4.8, 'start', 500, MUTE, 0.2)
    # drawing title and scale bar
    TY = GY + 38
    o.append(f'<circle cx="13" cy="{TY}" r="6.6" fill="none" stroke="{INK}" stroke-width="0.45"/>')
    T(13, TY + 1.9, '01', 5.2, 'middle', 600)
    L(19.6, TY, XD, TY, 0.45)
    T(24, TY - 3.4, 'FRONT ELEVATION', 7, 'start', 600, INK, 0.7)
    T(24, TY + 8.6, 'Scale 1:10 at A4. Orc for scale.', 5.9, 'start', 400, MUTE)
    x0 = XD - 200 * S
    for a, b, fill in ((0, 50, INK), (50, 100, PAPER), (100, 200, INK)):
        o.append(f'<rect x="{x0 + a * S:.2f}" y="{TY + 3.2}" width="{(b - a) * S:.2f}" height="2" fill="{fill}" stroke="{INK}" stroke-width="0.3"/>')
    T(x0, TY + 11.4, '0', 5, 'middle', 400, MUTE)
    T(x0 + 100 * S, TY + 11.4, '100', 5, 'middle', 400, MUTE)
    T(XD, TY + 11.4, '200 mm', 5, 'end', 400, MUTE)


GHOST = '#a39f98'
KEYS = (('maya', {'wall', 'rubble'}, 0.6), ('theo', {'hall', 'gate', 'rock'}, 0.6), ('nora', {'tower', 'throne'}, 0.6),
        ('ben', {'gate', 'rock'}, 0.5), ('jo', {'throne'}, 0.5))


def wrap(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            'font-family="Avenir Next, Helvetica Neue, Helvetica, sans-serif" stroke-linejoin="miter" stroke-miterlimit="8">'
            + body + '</svg>')


def setup(k, cx, gy, wk, wmin, detail):
    global S, CX, GY, WK, WMIN, DETAIL
    S, CX, GY, WK, WMIN, DETAIL = k * 72 / 254.0, cx, gy, wk, wmin, detail
    del o[:]
    del marks[:]


def cover_svg():
    setup(1.0, 136.0, 256.0, 1.0, 0.0, True)
    tower_geometry()
    drafting()
    return wrap(''.join(o), W, H)


def parts():
    ends = [i for _, i in marks[1:]] + [len(o)]
    return {nm: ''.join(o[i:j]) for (nm, i), j in zip(marks, ends)}


def key_svg(zones, k, uid):
    """The tower again, small, with one builder's part in ink and the rest ghosted."""
    s = k * 72 / 254.0
    w, gy, cx = round(474 * s + 2, 2), round(3 + 830 * s, 2), 1 + 240 * s
    setup(k, cx, gy, 0.8, 0.2, False)
    tower_geometry()
    ghost, order = parts(), [nm for nm, _ in marks]
    setup(k, cx, gy, 1.0, 0.25, False)
    tower_geometry()
    ink = parts()
    body = [ink[nm] if nm in zones else ghost[nm].replace(INK, GHOST).replace(RED, GHOST) for nm in order if nm != 'fig']
    body.append(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="{INK}" stroke-width="0.7"/>')
    x = 3.5
    while x < w - 1:
        for i in range(3):
            body.append(f'<line x1="{x + i * 1.5:.2f}" y1="{gy + 0.7:.2f}" x2="{x + i * 1.5 - 2.2:.2f}" y2="{gy + 2.9:.2f}" '
                        f'stroke="{INK}" stroke-width="0.2"/>')
        x += 11
    out = ''.join(body).replace('id="gate"', f'id="gate-{uid}"').replace('url(#gate)', f'url(#gate-{uid})')
    return wrap(out, w, round(gy + 3.4, 2))


if __name__ == '__main__':
    import re
    svg = cover_svg()
    open('assets/elevation.svg', 'w', encoding='utf-8').write(svg)
    n_el = len(o)
    big = []
    for nm, zones, k in KEYS:
        ks = key_svg(zones, k, nm)
        open(f'assets/key-{nm}.svg', 'w', encoding='utf-8').write(ks)
        m = re.match(r'<svg xmlns="[^"]+" width="([\d.]+)" height="([\d.]+)"', ks)
        wd, ht = float(m.group(1)), float(m.group(2))
        z = 2.5 * 0.6 / k
        big.append(ks.replace(f'width="{m.group(1)}" height="{m.group(2)}"', f'width="{wd * z:.1f}" height="{ht * z:.1f}"', 1))
    open('tower_test.html', 'w', encoding='utf-8').write(
        '<!doctype html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0}'
        f'.sheet{{width:842px;height:595px;background:{PAPER};display:flex;gap:26px;padding:20px 24px;flex-wrap:wrap;overflow:hidden}}'
        '</style></head><body><div class="sheet">' + ''.join(big[:3]) + '</div><div class="sheet">' + ''.join(big[3:]) + '</div></body></html>')
    print('elements', n_el, 'bytes', len(svg))
