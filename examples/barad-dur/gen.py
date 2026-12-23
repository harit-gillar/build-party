#!/usr/bin/env python3
"""Builds plan.html: the Barad-dur construction plan (6 A4 sheets). Run build.sh to turn it into the PDF."""

# ---------------------------------------------------------------- data
# bag: (book, first page, last page, first step, last step, pieces)
BAGS = {
    1: (1, 10, 21, 1, 21, 101), 2: (1, 22, 37, 22, 37, 155), 3: (1, 38, 49, 38, 57, 113),
    4: (1, 50, 74, 58, 88, 177), 5: (1, 75, 86, 89, 109, 139), 6: (1, 87, 101, 110, 142, 150),
    7: (1, 102, 117, 143, 174, 150), 8: (1, 118, 134, 175, 205, 152), 9: (1, 135, 147, 206, 223, 119),
    10: (1, 148, 159, 224, 242, 131), 11: (1, 160, 170, 243, 260, 167), 12: (1, 171, 178, 261, 278, 121),
    13: (1, 179, 189, 279, 289, 153), 14: (1, 190, 209, 290, 338, 123), 15: (1, 210, 217, 339, 351, 86),
    16: (1, 218, 242, 352, 383, 170), 17: (1, 243, 257, 384, 402, 96), 18: (1, 258, 266, 403, 416, 84),
    19: (1, 267, 279, 417, 440, 155),
    20: (2, 3, 11, 1, 13, 55), 21: (2, 12, 21, 14, 27, 107), 22: (2, 22, 41, 28, 56, 152),
    23: (2, 42, 59, 57, 88, 153), 24: (2, 60, 71, 89, 112, 133), 25: (2, 72, 87, 113, 144, 166),
    26: (2, 88, 99, 145, 169, 190), 27: (2, 100, 115, 170, 200, 153),
    28: (3, 3, 10, 1, 12, 85), 29: (3, 11, 23, 13, 34, 148), 30: (3, 24, 39, 35, 64, 151),
    31: (3, 40, 61, 65, 100, 175), 32: (3, 62, 71, 101, 119, 103), 33: (3, 72, 85, 120, 147, 134),
    34: (3, 86, 101, 148, 186, 140), 35: (3, 102, 122, 187, 225, 137), 36: (3, 123, 140, 226, 250, 96),
    37: (3, 141, 157, 251, 278, 153), 38: (3, 158, 175, 279, 306, 129), 39: (3, 176, 189, 307, 338, 151),
    40: (3, 190, 207, 339, 363, 159),
}
RATE = 5.0  # pieces a minute
# build order for each builder (bags a helper may take sit as late as they safely can)
ORDER = {
    'maya': [1, 2, 5, 6, 7, 8, 10, 11, 12, 13, 14, 17, 18, 19],
    'theo': [3, 4, 20, 21, 22, 9, 23, 24, 25, 15, 16, 26, 27],
    'nora': [33, 34, 35, 36, 37, 38, 39, 28, 29, 30, 31, 32, 40],
}
BEN = [9, 15, 16, 17]
JO = [28, 29, 30, 32]
TOTAL = sum(b[5] for b in BAGS.values())
assert TOTAL == 5412 and sorted(sum(ORDER.values(), [])) == list(range(1, 41))
NPAGES = 6
BOOK_MB = {1: 137, 2: 41, 3: 79}


def pcs(bags):
    return sum(BAGS[b][5] for b in bags)


def dur(b):
    return BAGS[b][5] / RATE


def hm(t):
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


def floor5(t):
    return int(t // 5) * 5


def n(x):
    return f"{x:,}"


def share(bags):
    return f"{100 * pcs(bags) / TOTAL:.1f}%"


# ---------------------------------------------------------------- schedule (minutes from kick off)
S = {}
t = 0.0
for b in [3, 4]:
    S[b] = (t, t + dur(b)); t += dur(b)
JOIN1 = t
for b in ORDER['theo'][2:]:
    S[b] = (t, t + dur(b)); t += dur(b)
K_END = t
t = 0.0
for b in [1, 2]:
    S[b] = (t, t + dur(b)); t += dur(b)
t = max(t, JOIN1)
for b in [5, 6, 7, 8]:
    S[b] = (t, t + dur(b)); t += dur(b)
JOIN2 = t
for b in [10, 11, 12, 13, 14]:
    S[b] = (t, t + dur(b)); t += dur(b)
JOIN3 = t
for b in [17, 18, 19]:
    S[b] = (t, t + dur(b)); t += dur(b)
FINAL = t
t = 0.0
for b in ORDER['nora']:
    S[b] = (t, t + dur(b)); t += dur(b)
A_END = t
assert S[9][1] <= JOIN2 and S[16][1] <= JOIN3 and K_END <= FINAL and A_END <= FINAL
SB9, SB15, SB28 = hm(floor5(S[9][0])), hm(floor5(S[15][0])), hm(floor5(S[28][0]))
T_J2, T_J3 = hm(floor5(JOIN2)), hm(floor5(JOIN3))

# ---------------------------------------------------------------- css
CSS = """
:root{--ink:#1c1b1a;--mute:#66635f;--hair:#cdcac5;--red:#b3261e;--tint:#f4f2ee}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#777}
body{font-family:"Avenir Next","Helvetica Neue",Helvetica,sans-serif;color:var(--ink);font-size:10px;line-height:1.4;-webkit-font-smoothing:antialiased}
.sheet{width:595px;height:842px;background:#fff;position:relative;overflow:hidden;margin:0 0 14px}
.sheet.land{width:842px;height:595px}
img{display:block}
b{font-weight:600}
.mute{color:var(--mute)}

/* running header and footer */
.hd{position:absolute;left:44px;right:44px;top:12px;height:52px;display:flex;align-items:center;gap:10px}
.hd img{height:34px}
.hd .co{font-family:Baskerville,Georgia,serif;font-size:16px;font-weight:600}
.hd .c-tags{position:static;margin-left:auto}
.ft{position:absolute;left:44px;right:44px;bottom:26px;border-top:.5px solid var(--hair);padding-top:7px;display:flex;justify-content:space-between;font-size:8px;color:var(--mute)}
.main{position:absolute;left:44px;right:44px;top:86px}
h2{font-family:Baskerville,Georgia,serif;font-weight:600;font-size:18px;line-height:1.15}

/* cover (old format: letterhead bar, hero, who builds what) */
.c-top{position:absolute;left:0;right:0;top:0;height:112px;border-bottom:.5px solid var(--ink)}
.c-top img{position:absolute;left:32px;top:22px;height:68px}
.c-co{position:absolute;left:118px;top:31px;font-family:Baskerville,Georgia,serif;font-size:27px;font-weight:600;line-height:1}
.c-war{position:absolute;left:119px;top:68px;font-size:8px;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);white-space:nowrap}
.c-tags{position:absolute;right:32px;top:46px;display:flex;gap:6px}
.c-tag{font-size:8.5px;font-weight:600;padding:5px 9px;border:.5px solid var(--ink);border-radius:3px;line-height:1;white-space:nowrap}
.c-tag.k{background:var(--ink);color:#fff}
.c-hero{position:absolute;left:0;right:0;top:112px;height:340px;background:#eeece7;border-bottom:.5px solid var(--ink)}
.c-hero .dwg{position:absolute;left:32px;top:14px;width:224px;height:312px}
.c-hero .dwg svg{display:block}
.c-hero .mid{position:absolute;left:268px;top:0;bottom:0;border-left:.5px solid var(--ink)}
.c-h1{position:absolute;left:290px;top:34px;font-family:Baskerville,Georgia,serif;font-weight:600;font-size:44px;line-height:1.02;letter-spacing:-.01em;white-space:nowrap}
.c-cards{position:absolute;left:268px;right:0;bottom:0;height:84px;border-top:.5px solid var(--ink);display:grid;grid-template-columns:1fr 1fr;overflow:hidden}
.c-card{padding:13px 14px 0 22px;font-size:9.5px;line-height:1.4}
.c-card+.c-card{border-left:.5px solid var(--ink);padding:13px 32px 0 14px}
.c-card h4{font-size:8px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;margin-bottom:5px}
.c-body{position:absolute;left:32px;right:32px;top:472px}
.c-tt{display:flex;justify-content:space-between;align-items:baseline}
.c-tt h2{font-size:24px;line-height:1}
.c-tt span{font-size:9px;color:var(--mute)}
.c-who{margin-top:11px;border-top:.5px solid var(--ink)}
.c-who .w{display:grid;grid-template-columns:78px 1fr 88px 172px;column-gap:12px;align-items:baseline;padding:8px 0 7px;border-bottom:.5px solid var(--hair);font-size:10.5px;line-height:1.3}
.c-who .w.h{font-size:9px;color:var(--mute);padding:5px 0;border-bottom:.5px solid var(--ink)}
.c-who .w:last-child{border-bottom-color:var(--ink)}
.c-who .nm{font-family:Baskerville,Georgia,serif;font-size:16px;font-weight:600;line-height:1}
.c-split{display:grid;grid-template-columns:1.2fr 1.2fr 1.2fr 1fr 1fr;border-bottom:.5px solid var(--ink)}
.c-split>div{padding:12px 0 11px}
.c-split>div+div{border-left:.5px solid var(--ink);padding-left:12px}
.c-split .num{font-family:Baskerville,Georgia,serif;font-weight:600;font-size:34px;line-height:1;font-variant-numeric:lining-nums}
.c-split .lab{font-size:10.5px;line-height:1.2;margin-top:6px}
.c-split .sub{font-size:9px;line-height:1.2;margin-top:3px;color:var(--mute)}

/* title block on pages 2 to 6: the cover's tinted panel, ruled into cells */
.pg{position:absolute;left:0;right:0;top:64px}
.in{margin:0 44px}
.tb{position:relative;background:#eeece7;border-top:.5px solid var(--ink);border-bottom:.5px solid var(--ink)}
.tb+.tb{border-top:0}
.tb h1{position:absolute;left:44px;font-family:Baskerville,Georgia,serif;font-weight:600;font-size:28px;line-height:1;letter-spacing:-.005em;white-space:nowrap}
.tb .vr{position:absolute;top:0;bottom:0;border-left:.5px solid var(--ink)}
.cells{position:absolute;right:0;bottom:0;display:grid}
.cell{padding:9px 8px 0 14px}
.cell+.cell{border-left:.5px solid var(--ink)}
.cell h4{font-size:7.5px;letter-spacing:.14em;text-transform:uppercase;font-weight:600;line-height:1;white-space:nowrap}
.cell div{font-family:Baskerville,Georgia,serif;font-size:16px;font-weight:600;line-height:1;margin-top:6px;white-space:nowrap;font-variant-numeric:lining-nums}
.cells.p{left:142px;height:46px;border-top:.5px solid var(--ink);grid-template-columns:.75fr 1fr 1.7fr}
.cells.p .cell:first-child{padding-left:18px}
.cells.t{top:0;width:332px;border-left:.5px solid var(--ink);grid-template-columns:1fr 1fr 1.1fr}
.cells.t .cell{padding-top:13px}
.key{position:absolute;left:44px;top:12px}
.key svg{display:block}
.kcap{font-size:6px;line-height:1.35;margin-top:5px;color:var(--mute);white-space:nowrap}
.kcap b{display:block;color:var(--ink);letter-spacing:.13em;text-transform:uppercase}
.big .kcap{font-size:6.5px}
.ptx{position:absolute;top:19px}
.tb .qrs{position:absolute;right:44px;top:16px}

/* person block */
.top{display:flex;gap:20px;align-items:flex-start}
.top .tx{flex:1;min-width:0}
.name{font-family:Baskerville,Georgia,serif;font-size:38px;font-weight:600;line-height:.95;letter-spacing:-.005em}
.role{font-size:9.5px;color:var(--mute);margin-top:7px}
.brief{margin-top:9px;max-width:345px;text-wrap:balance}
.big .brief{max-width:none}
.stats{margin-top:9px;font-weight:600}
.qrs{display:flex;gap:12px;flex:none}
.qrb{width:98px}
.qrb img{width:98px;height:98px}
.qrb .c{font-size:8px;line-height:1.35;margin-top:9px}

/* bag table */
.th{display:flex;justify-content:space-between;align-items:baseline;margin-top:22px}
.th span{font-size:8.5px;color:var(--mute)}
.tbl{margin-top:8px;border-top:.5px solid var(--ink)}
.r{display:grid;grid-template-columns:18px 30px 30px 60px 62px 52px 1fr;align-items:center;min-height:21px;padding:3px 0;border-bottom:.5px solid var(--hair);font-size:9.5px;line-height:1.3}
.r.h{min-height:17px;padding:0;font-size:8.5px;color:var(--mute);border-bottom:.5px solid var(--ink)}
.r .bag{font-size:12.5px;font-weight:600;line-height:1}
.r .nr{text-align:right;padding-right:22px;font-variant-numeric:tabular-nums}
.box{width:10px;height:10px;border:.75px solid var(--ink);border-radius:1.5px}
.r.hold{grid-template-columns:18px 1fr;background:var(--tint)}
.r.hold .sq{width:6px;height:6px;border-radius:50%;background:var(--red);margin-left:2px}
.opt{color:var(--red);font-weight:600}

/* contractors page: larger type */
.big{font-size:11px}
.big .role{font-size:10.5px}
.big .qrb{width:108px}
.big .qrb img{width:108px;height:108px}
.big .qrb .c{font-size:9.5px}
.big .r{grid-template-columns:22px 36px 68px 70px 100px 1fr;font-size:11px;min-height:26px}
.big .r.h{font-size:9.5px;min-height:18px}
.big .r .bag{font-size:16px}
.big .r span:nth-child(5){padding-right:10px}
.big .box{width:12px;height:12px}

/* gantt */
.g{position:absolute;left:44px;top:128px;width:754px}
.g .lane{position:absolute;left:0;width:754px;border-top:.5px solid var(--hair)}
.g .lane.k{border-top:.5px solid var(--ink)}
.g .grid{position:absolute;border-left:.5px solid #dedbd6}
.g .grid.tea{border-left:.75px dashed #9a9792}
.g .ax{position:absolute;font-size:8.5px;line-height:1;color:var(--mute);white-space:nowrap}
.g .bar{position:absolute;background:#fff;color:var(--ink);border:1px solid var(--ink);border-radius:2px;font-size:9px;font-weight:600;display:flex;align-items:center;justify-content:center;line-height:1;font-variant-numeric:tabular-nums;overflow:hidden}
.g .bar svg,.lg i svg{position:absolute;left:0;top:0}
.g .bar span{position:relative;background:#fff;padding:2px 3px;border-radius:2px}
.g .bar.helper{border-style:dashed}
.g .cap{position:absolute;font-size:8.5px;line-height:1;white-space:nowrap;color:var(--mute);background:#fff;padding:1px 2px;margin-left:-2px}
.g .jn{position:absolute;font-size:8.5px;line-height:1.25;white-space:nowrap;background:#fff;padding:0 2px}
.g .jl{position:absolute;border-left:1px solid var(--red)}
.g .dot{position:absolute;width:8px;height:8px;border-radius:50%;background:var(--red);box-shadow:0 0 0 2px #fff;margin:-4px 0 0 -3.5px}
.g .who1{position:absolute;left:0;width:112px}
.g .who1 .nm{font-family:Baskerville,Georgia,serif;font-size:17px;font-weight:600;line-height:1}
.g .who1 div+div{font-size:8.5px;line-height:1.3;margin-top:4px}
.lg{display:flex;gap:16px;align-items:center;font-size:8.5px;line-height:1}
.lg span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.lg i{display:inline-block;width:24px;height:12px;border-radius:2px;border:1px solid var(--ink);background:#fff;position:relative;overflow:hidden}
.lg i.helper{border-style:dashed}
.lg i.dotk{width:8px;height:8px;border:0;border-radius:50%;background:var(--red)}
"""

SIGNET = 'assets/logo.svg'
CO = 'Brick &amp; Mordor Ltd'


def head(page):
    return (f'<div class="hd"><img src="{SIGNET}" alt=""><span class="co">{CO}</span>'
            f'<div class="c-tags"><span class="c-tag">Project 10333</span><span class="c-tag k">Page {page} of {NPAGES}</span></div></div>')


def foot(page):
    return (f'<div class="ft"><span>{CO} · By appointment to the Dark Lord Sauron</span>'
            f'<span>Page {page} of {NPAGES}</span></div>')


def bag_row(b, note=''):
    bk, p1, p2, s1, s2, pc = BAGS[b]
    return (f'<div class="r"><span class="box"></span><span class="bag">{b}</span><span>{bk}</span>'
            f'<span>{p1} to {p2}</span><span>{s1} to {s2}</span>'
            f'<span class="nr">{pc}</span><span>{note}</span></div>')


def helper_row(b, start, note=''):
    bk, p1, p2, s1, s2, pc = BAGS[b]
    return (f'<div class="r"><span class="box"></span><span class="bag">{b}</span>'
            f'<span>{p1} to {p2}</span><span>{s1} to {s2}</span>'
            f'<span>{start}</span><span>{note}</span></div>')


def hold_row(label, text):
    return f'<div class="r hold"><span class="sq"></span><span><b>{label}.</b> {text}</span></div>'


TBL_HEAD = ('<div class="r h"><span></span><span>Bag</span><span>Book</span><span>Pages</span><span>Steps</span>'
            '<span class="nr">Pieces</span><span>Notes</span></div>')
HELPER_HEAD = ('<div class="r h"><span></span><span>Bag</span><span>Pages</span><span>Steps</span>'
            '<span>Start</span><span>Notes</span></div>')


def qr(book, line2, line3=None):
    line3 = line3 or f'{BOOK_MB[book]} MB, use Wi-Fi'
    return (f'<div class="qrb"><img src="assets/qr-book{book}-t.svg" alt="">'
            f'<div class="c"><b>Book {book}</b>, {line2}<br>{line3}</div></div>')


def cell(a, b):
    return f'<div class="cell"><h4>{a}</h4><div>{b}</div></div>'


def keyblock(who):
    return (f'<div class="key">{open(f"assets/key-{who}.svg", encoding="utf-8").read()}'
            '<div class="kcap"><b>Key elevation</b>Your part in black</div></div>')


def person_band(who, name, role, brief, qrs, book):
    bags = ORDER[who]
    qw = 44 + 98 * len(qrs) + 12 * (len(qrs) - 1) + 16
    return (f'<div class="tb" style="height:198px">{keyblock(who)}<div class="vr" style="left:142px"></div>'
            f'<div class="ptx" style="left:160px;right:{qw}px"><div class="name">{name}</div><div class="role">{role}</div>'
            f'<div class="brief">{brief}</div></div><div class="qrs">{"".join(qrs)}</div>'
            '<div class="cells p">' + cell('Bags', len(bags)) + cell('Pieces', n(pcs(bags)))
            + cell('Booklet', book) + '</div></div>')


def person_page(page, band, rows):
    return (f'<div class="sheet">{head(page)}<div class="pg">{band}'
            f'<div class="in"><div class="tbl" style="margin-top:18px">{TBL_HEAD}{"".join(rows)}</div></div></div>{foot(page)}</div>')


# ---------------------------------------------------------------- page 1: cover
def cover():
    rows = [
        ('Maya', 'The base', 'Book 1', '1, 2, 5 to 8, 10 to 14, 17 to 19'),
        ('Theo', 'Base sections, then the orc hall', 'Books 1 and 2', '3, 4, 9, 15, 16, 20 to 27'),
        ('Nora', 'Tower, Eye and throne room', 'Book 3', '28 to 40'),
        ('Ben', '<span class="mute">Optional:</span> rocks and gatehouse', 'Book 1', '9, 15, 16, 17'),
        ('Jo', '<span class="mute">Optional:</span> throne room', 'Book 3', '28, 29, 30, 32'),
    ]
    o = ['<div class="sheet">']
    o.append(f'<div class="c-top"><img src="{SIGNET}" alt=""><div class="c-co">{CO}</div>'
             '<div class="c-war">By appointment to the Dark Lord Sauron</div>'
             f'<div class="c-tags"><span class="c-tag">Project 10333</span><span class="c-tag k">Page 1 of {NPAGES}</span></div>'
             '</div>')
    o.append('<div class="c-hero"><div class="dwg">' + open('assets/elevation.svg', encoding='utf-8').read() + '</div>'
             '<div class="mid"></div>'
             '<div class="c-h1">The<br>Barad-dûr™<br>Construction<br>Plan</div>'
             '<div class="c-cards">'
             '<div class="c-card"><h4>Project</h4>LEGO® Icons 10333. 5,471 pieces, 40 bags, 3 booklets, 83 cm tall.</div>'
             '<div class="c-card"><h4>Client</h4>S. Auron, Gorgoroth, Mordor.</div>'
             '</div></div>')
    o.append('<div class="c-body"><div class="c-tt"><h2>Who builds what</h2></div>'
             '<div class="c-who"><div class="w h"><span></span><span>Builds</span><span>Booklet</span><span>Bags</span></div>')
    for nm, what, book, bags in rows:
        o.append(f'<div class="w"><span class="nm">{nm}</span><span>{what}</span><span>{book}</span><span>{bags}</span></div>')
    o.append('</div><div class="c-split">')
    for who, bags, sub in (('Maya', ORDER['maya'], ''), ('Theo', ORDER['theo'], ''), ('Nora', ORDER['nora'], ''),
                           ('Ben', BEN, ', optional'), ('Jo', JO, ', optional')):
        o.append(f'<div><div class="num">{n(pcs(bags))}</div><div class="lab"><b>{who}</b> · {share(bags)}</div>'
                 f'<div class="sub">{len(bags)} bags{sub}</div></div>')
    o.append('</div></div>')
    o.append(foot(1).replace('class="ft"', 'class="ft" style="left:32px;right:32px"').replace('By appointment to the Dark Lord Sauron', 'Fan made. LEGO® is a trademark of the LEGO Group, which does not sponsor, authorise or endorse this plan') + '</div>')
    return ''.join(o)


# ---------------------------------------------------------------- page 2: gantt
def hatch(w, h, step=4.5, sw=0.6):
    # diagonal hatching drawn as vector lines, so it prints crisply and uses almost no ink
    ln = []
    x = -h
    while x < w:
        ln.append(f'<line x1="{x:.1f}" y1="{h:.1f}" x2="{x + h:.1f}" y2="0"/>')
        x += step
    return (f'<svg width="{w:.1f}" height="{h:.1f}" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'stroke="#1c1b1a" stroke-width="{sw}">{"".join(ln)}</svg>')


def gantt():
    LW, W, TMAX = 118.0, 754.0, 432.0
    ppm = (W - LW) / TMAX

    def X(tt):
        return LW + tt * ppm

    AX, HH, CH, DH = 22, 98, 88, 59
    lanes = [('maya', AX, HH), ('theo', AX + HH, CH), ('nora', AX + HH + CH, CH),
             ('ben', AX + HH + 2 * CH, DH), ('jo', AX + HH + 2 * CH + DH, DH)]
    top = {k: tp for k, tp, _ in lanes}
    H = AX + HH + 2 * CH + 2 * DH
    GT = 124
    BT, BH = 30, 34      # bar top and height in a builder lane
    DT, DBH = 12, 28     # in a helper lane
    o = ['<div class="sheet land">', head(2)]
    o.append('<div class="tb" style="position:absolute;left:0;right:0;top:64px;height:48px"><h1 style="top:10px">Master programme</h1>'
             f'<div class="lg" style="position:absolute;right:44px;top:0;bottom:0"><span><i></i>Bag</span><span><i class="may">{hatch(22, 10)}</i>A helper may take it</span>'
             f'<span><i class="helper">{hatch(22, 10)}</i>A helper’s latest slot</span><span><i class="dotk"></i>Join</span></div></div>')
    o.append(f'<div class="g" style="top:{GT}px;height:{H}px">')
    # no clock times: the chart shows the order of work, and a bar's width shows the size of the bag
    o.append(f'<div class="grid" style="left:{X(0):.1f}px;top:0;height:{H}px"></div>')
    o.append(f'<div class="ax" style="left:{X(0) + 4:.1f}px;top:6px">Kick off</div>')
    for k, tp, hh in lanes:
        o.append(f'<div class="lane{" k" if k in ("maya", "ben") else ""}" style="top:{tp}px;height:{hh}px"></div>')
    o.append(f'<div class="lane k" style="top:{H}px;height:0"></div>')

    def who(k, name, a, b=None, dy=12):
        o.append(f'<div class="who1" style="top:{top[k] + dy}px"><div class="nm">{name}</div><div>{a}</div>'
                 + (f'<div class="mute">{b}</div>' if b else '') + '</div>')

    who('maya', 'Maya', 'The base', f'{len(ORDER["maya"])} bags · {n(pcs(ORDER["maya"]))} pieces')
    who('theo', 'Theo', 'Base sections, orc hall', f'{len(ORDER["theo"])} bags · {n(pcs(ORDER["theo"]))} pieces')
    who('nora', 'Nora', 'Tower, Eye, throne room', f'{len(ORDER["nora"])} bags · {n(pcs(ORDER["nora"]))} pieces')
    who('ben', 'Ben', f'<span class="mute">Optional · {pcs(BEN)} pieces</span>', dy=12)
    who('jo', 'Jo', f'<span class="mute">Optional · {pcs(JO)} pieces</span>', dy=12)

    def bar(k, b, cls='', bt=BT, bh=BH):
        s0, s1 = S[b]
        w = (s1 - s0) * ppm - 2
        inner = hatch(w - 2, bh - 2) + f'<span>{b}</span>' if cls else str(b)
        nar = ';font-size:8px;letter-spacing:-.2px' if w < 16 else ''
        o.append(f'<div class="bar {cls}" style="left:{X(s0) + 1:.1f}px;top:{top[k] + bt}px;'
                 f'width:{w:.1f}px;height:{bh}px{nar}">{inner}</div>')

    def cap(k, tt, text, y=14):
        o.append(f'<div class="cap" style="left:{X(tt) + 1:.1f}px;top:{top[k] + y}px">{text}</div>')

    helpers = set(BEN + JO)
    for k in ('maya', 'theo', 'nora'):
        for b in ORDER[k]:
            bar(k, b, 'may' if b in helpers else '')
    for b in BEN:
        bar('ben', b, 'helper', DT, DBH)
    for b in JO:
        bar('jo', b, 'helper', DT, DBH)

    cap('maya', 0, 'Book 1, the base')
    cap('theo', 0, 'Bags 3, 4, 9, 15 and 16 are in Book 1. Bags 20 to 27 are in Book 2.', y=BT + BH + 6)
    cap('nora', 0, 'Book 3, the tower')
    cap('nora', S[28][0], 'the throne room')
    cap('nora', S[40][0], 'the Eye, last of all')
    yb = DT + DBH + 5
    cap('ben', S[9][0], 'before Theo finishes 22', y=yb)
    cap('ben', S[15][0], 'before Theo finishes 25', y=yb)
    cap('ben', S[17][0], 'after Join 3', y=yb)
    cap('jo', S[28][0], 'before Nora finishes 39', y=yb)

    # joins: a finished section is clipped onto Maya's base
    hb = top['maya'] + BT + BH
    kt = top['theo'] + BT
    for tj, lab, sub in ((JOIN1, 'Join 1', 'bag 4, step 85'), (JOIN2, 'Join 2', 'bag 9, step 223'),
                         (JOIN3, 'Join 3', 'bag 16, step 382')):
        x = X(tj)
        o.append(f'<div class="jl" style="left:{x - .5:.1f}px;top:{hb}px;height:{kt - hb}px"></div>')
        o.append(f'<div class="dot" style="left:{x:.1f}px;top:{hb + 1}px"></div>')
        o.append(f'<div class="jn" style="left:{x + 6:.1f}px;top:{hb + 5}px"><b>{lab}</b><br>{sub}</div>')
    xf = X(FINAL)
    o.append(f'<div class="jl" style="left:{xf - .5:.1f}px;top:{AX}px;height:{HH + 2 * CH}px"></div>')
    o.append(f'<div class="ax" style="left:{xf + 5:.1f}px;top:6px;color:var(--red);font-weight:600">Final stack</div>')
    o.append('</div>')
    o.append(foot(2) + '</div>')
    return ''.join(o)


# ---------------------------------------------------------------- pages 3 to 5: the builders
def maya():
    own = ORDER['maya']
    rows = [
        bag_row(1, 'Frodo first (page 10), then a small rock build.'),
        bag_row(2, 'Includes Sam.'),
        hold_row('Hold', 'Theo clips section 2 on and finishes bag 4 on your base. Then open bag 5.'),
        bag_row(5), bag_row(6), bag_row(7), bag_row(8),
        hold_row('Hold', 'Theo, or Ben, clips section 3 on (bag 9, step 223). Then open bag 10.'),
        bag_row(10), bag_row(11), bag_row(12), bag_row(13), bag_row(14),
        hold_row('Hold', 'Theo, or Ben, fits the gatehouse (bag 16, steps 382 and 383).'),
        bag_row(17, '<span class="opt">Ben may take it</span> as soon as the gatehouse is on. If not, it is yours.'),
        bag_row(18, 'Two orcs and a cage on a chain.'),
        bag_row(19, 'The last bag of the base.'),
        hold_row('Base complete', 'Shout it. Theo lowers the orc hall on, then Nora tops out.'),
    ]
    top = person_band('maya', 'Maya', 'Pit Boss of the Black Foundations',
                     'You build the base from the paper Book&nbsp;1. Theo clips three finished sections onto it as you go, '
                     'so wait at each hold.',
                     [qr(1, 'full instructions', 'Start at page 10')], 'Book 1, paper')
    return person_page(3, top, rows)


def theo():
    own = ORDER['theo']
    rows = [
        bag_row(3, 'Section 2 of the base, built on its own.'),
        bag_row(4, 'Gollum first (page 50). <b>Join 1</b> is step 85 (page 71): clip section 2 onto Maya’s base '
                   'once his bag 2 is done. Steps 86 to 88 are on the joined base.'),
        bag_row(20, 'The orc hall begins.'), bag_row(21), bag_row(22),
        bag_row(9, f'Section 3. <span class="opt">Ben may take it:</span> if it is still sealed when you get here, it is yours. '
                   'Build to step 222. <b>Join 2</b> is step 223 (page 147), when Maya finishes bag 8.'),
        bag_row(23, 'Includes Gothmog.'), bag_row(24), bag_row(25),
        bag_row(15, f'The gatehouse. <span class="opt">Ben may take 15 and 16:</span> if still sealed when you get here, they are yours.'),
        bag_row(16, 'Build to step 381. <b>Join 3</b> is steps 382 and 383 (pages 241 to 242), when Maya finishes bag 14.'),
        bag_row(26),
        bag_row(27, 'Two orcs. Stop after step 198. Step 199 (page 114) lowers the hall onto Maya’s finished base.'),
    ]
    top = person_band('theo', 'Theo', 'Barracks Boss of Gorgoroth',
                     'Three sections of the base, each clipped onto Maya’s base by you, and the whole orc hall in between.',
                     [qr(1, 'full instructions', 'Bags 3, 4, 9, 15, 16'), qr(2, 'full instructions', 'Bags 20 to 27')],
                     'Books 1 and 2')
    return person_page(4, top, rows)


def nora():
    own = ORDER['nora']
    rows = [
        bag_row(33, '<b>Start here, not at bag 28.</b> Mouth of Sauron first (page 72). Skip steps 120 and 121 and keep '
                    'their parts in a cup. The tower starts at step 122 (page 75).'),
        bag_row(34), bag_row(35), bag_row(36), bag_row(37), bag_row(38), bag_row(39),
        bag_row(28, f'The throne room, back at page 3. <span class="opt">Jo may take 28, 29 and 30:</span> '
                    'if still sealed when you get here, they are yours.'),
        bag_row(29), bag_row(30),
        bag_row(31, 'Yours either way: Sauron and his throne.'),
        bag_row(32, '<span class="opt">Jo may take it</span> once your bag 31 is done.'),
        hold_row('Hold', 'Do steps 120 and 121 on the finished throne room. Save bag 40 until every other bag is done.'),
        bag_row(40, 'The Eye. Light brick at step 360 (page 204).'),
        hold_row('Top out', 'Step 361 puts the tower on the throne room. Steps 362 and 363 finish the stack, '
                            'once Theo’s orc hall is on the base.'),
    ]
    top = person_band('nora', 'Nora', 'Polisher of the Great Eye',
                     'You build everything above the orc hall, from the paper Book&nbsp;3. The tower comes first, then the throne '
                     'room, then the Eye, so you start at bag&nbsp;33.',
                     [qr(3, 'full instructions', 'Start at page 72')], 'Book 3, paper')
    return person_page(5, top, rows)


# ---------------------------------------------------------------- page 6: the contractors
def contractors():
    ben_rows = [
        helper_row(9, 'before Theo finishes 22', 'Rock section 3. Stop at step 222. Maya calls you for step 223.'),
        helper_row(15, 'before Theo finishes 25', 'The gatehouse floor.'),
        helper_row(16, 'after 15', 'Arches and winch. Stop at step 381. Maya calls you for 382 and 383.'),
        helper_row(17, 'after fitting', 'Built on the base, right after you fit the gatehouse.'),
    ]
    jo_rows = [
        helper_row(28, 'before Nora finishes 39', 'The throne room floor.'),
        helper_row(29, 'after 28', 'More floor, then the first walls.'),
        helper_row(30, 'after 29', 'The walls. Nora then does bag 31, the fiddly one.'),
        helper_row(32, 'after Nora’s 31', 'A few small Technic parts, then big panels. Stop at step 119.'),
    ]
    def band(who, name, role, brief, bags, q):
        return (f'<div class="tb" style="height:164px">{keyblock(who)}<div class="vr" style="left:128px"></div>'
                f'<div class="ptx" style="left:146px;right:168px;top:17px"><div class="name" style="font-size:30px">{name}</div>'
                f'<div class="role">{role}</div><div class="brief">{brief}</div>'
                f'<div class="stats">4 bags · {pcs(bags)} pieces</div></div>'
                f'<div class="qrs">{q}</div></div>')

    def table(rows):
        return f'<div class="in"><div class="tbl" style="margin-top:10px">{HELPER_HEAD}{"".join(rows)}</div></div>'

    o = [f'<div class="sheet">{head(6)}<div class="pg big">']
    o.append('<div class="tb" style="height:42px"><h1 style="top:8px;font-size:26px">Independent contractors</h1></div>')
    o.append(band('ben', 'Ben', 'Captain of the Black Gate',
                  'Three chunky sections built away from the tower, then one bag on the base.', BEN, qr(1, 'from page 135')))
    o.append(table(ben_rows) + '<div style="height:14px"></div>')
    o.append(band('jo', 'Jo', 'Steward of the Dark Throne',
                  'The floor, walls and roof of the throne room, built away from the tower. Nora does the fiddly bit.',
                  JO, qr(3, 'from page 3')))
    o.append(table(jo_rows))
    o.append(f'</div>{foot(6)}</div>')
    return ''.join(o)


doc = ('<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>Barad-dûr Construction Plan</title>'
       f'<style>{CSS}</style></head><body>' + cover() + gantt() + maya() + theo() + nora() + contractors() + '</body></html>')
open('plan.html', 'w', encoding='utf-8').write(doc)
print('joins', hm(JOIN1), hm(JOIN2), hm(JOIN3), 'final', hm(FINAL), 'K end', hm(K_END), 'A end', hm(A_END))
print('start by', SB9, SB15, SB28, '| bag 9 ready', hm(S[9][1]), '| gatehouse ready', hm(S[16][1]), '| bag 17 at', hm(S[17][0]))
print('pieces', {k: pcs(v) for k, v in ORDER.items()}, 'ben', pcs(BEN), 'jo', pcs(JO))
