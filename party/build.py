#!/usr/bin/env python3
"""Makes the build tracker and the printable plan. Usage: python3 party/build.py sets/my-set.json

Writes builds/<name>/index.html (the tracker) and builds/<name>/plan.html (print it from any browser).
Run party/split.py first, so the bags have been shared out.
"""
import html
import json
import math
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import qr        # noqa: E402
import split     # noqa: E402

e = html.escape
SCENES = ('plain', 'fields', 'ocean', 'mountains', 'space')      # drawn in tracker.html
FAN = 'Fan made. LEGO® is a trademark of the LEGO Group, which does not sponsor, authorise or endorse this plan.'


def slug(name):
    plain = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', plain).strip('-') or 'set'


def listed(bags):
    """33, 34, 35, 28 becomes "33 to 35, 28"."""
    runs = []
    for b in bags:
        if runs and b == runs[-1][1] + 1:
            runs[-1][1] = b
        else:
            runs.append([b, b])
    return ', '.join(str(a) if a == b else f'{a}, {b}' if b == a + 1 else f'{a} to {b}' for a, b in runs)


class Job:
    def __init__(self, s):
        if 'plan' not in s:
            sys.exit('Share the bags out first: python3 party/split.py ' + sys.argv[1])
        self.s, self.bags = s, s['bags']
        self.order = s['plan']['order']
        self.helpers = s['plan'].get('helpers', {})
        self.need = split.needs(s)
        self.owner = {b: p for p, bs in self.order.items() for b in bs}
        if sorted(self.owner) != sorted(self.bags):
            sys.exit('The plan does not match the bags. Run party/split.py again.')
        self.part = {b: p for p in s['parts'] for b in p['bags']}
        self.total = sum(v['pieces'] for v in self.bags.values())
        self.company = s.get('company', 'Brick & Daughters Ltd')
        self.start, self.end, free, todo = {}, {}, {p: 0 for p in self.order}, {p: list(b) for p, b in self.order.items()}
        while any(todo.values()):              # play the plan through, in the order it was written
            step = [p for p, bs in todo.items() if bs and all(d in self.end for d in self.need[bs[0]])]
            if not step:
                sys.exit('The plan can never finish: two people are waiting for each other. Run party/split.py again.')
            for p in step:
                b = todo[p].pop(0)
                self.start[b] = max([free[p]] + [self.end[d] for d in self.need[b]])
                self.end[b] = free[p] = self.start[b] + self.bags[b]['pieces']

    def pieces(self, bags):
        return sum(self.bags[b]['pieces'] for b in bags)

    def waits(self, b):
        """Bags other people must finish first, leaving out any that are covered by another on the list."""
        out = [d for d in self.need[b] if self.owner[d] != self.owner[b]]
        return sorted(d for d in out if not any(d in self.before(x) for x in out if x != d))

    def before(self, b, seen=None):
        seen = set() if seen is None else seen
        for d in self.need[b]:
            if d not in seen:
                seen.add(d)
                self.before(d, seen)
        return seen

    def wait_text(self, b):
        w = self.waits(b)
        if not w:
            return ''
        if len(w) > 3:
            return 'Wait for everyone'
        who = {}
        for d in w:
            who.setdefault(self.owner[d], []).append(d)
        return 'Wait for ' + ' and '.join(f'{p}’s bag{"s" * (len(b) > 1)} {" and ".join(map(str, b))}' for p, b in who.items())


def tracker(j):
    lanes = []
    for who, bags in j.order.items():
        rows = []
        for b in bags:
            if j.waits(b):
                rows.append({'text': j.wait_text(b), 'wait': j.waits(b)})
            rows.append({'bag': b})
            p = j.part[b]
            if b == p['bags'][-1] and p.get('note'):
                rows.append({'text': p['note'], 'after': b, **({'then': p['before']} if 'before' in p else {})})
        lanes.append({'who': who, 'rows': rows})
    data = {'name': j.s['set']['name'], 'slug': slug(j.s['set']['name']), 'crew': [c['name'] for c in j.s['crew']],
            'bags': {b: [v['book'], v['page'], v['pieces']] for b, v in j.bags.items()},
            'need': {b: sorted(n) for b, n in j.need.items()}, 'lanes': lanes, 'sections': j.s['model']['sections']}
    scene = j.s.get('background', 'plain')
    if re.fullmatch(r'\w+', scene) and scene not in SCENES:
        sys.exit(f'No background called "{scene}". Use {", ".join(SCENES)}, or a CSS background of your own.')
    data['background'] = scene
    page = open(os.path.join(HERE, 'tracker.html'), encoding='utf-8').read()
    page = page.replace('__TITLE__', e(data['name']) + ' build tracker')
    a, b = page.index('/*DATA*/'), page.index('/*END*/')
    return page[:a] + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + page[b + len('/*END*/'):]


def elevation(j, w, h, only=None):
    """A front view drawn from the same solids as the 3D model. `only` inks in one person's sections."""
    items, xs, ys = [], [], []
    for sec in j.s['model']['sections']:
        mine = only is None or any(b in only for b in sec['bags'])
        for q in sec['solids']:
            c = q.get('copies', {'n': 1, 'r': 0})
            for i in range(c['n']):
                a = math.radians(c.get('turn', 0) + 360 * i / c['n'])
                x, y, z = q.get('x', 0) + math.sin(a) * c['r'], q.get('y', 0), q.get('z', 0) + math.cos(a) * c['r']
                if q['shape'] == 'box':
                    t = q.get('top', [q['w'], q['d']])
                    k = abs(math.cos(a)), abs(math.sin(a))
                    lo, hi = (q['w'] * k[0] + q['d'] * k[1]) / 2, (t[0] * k[0] + t[1] * k[1]) / 2
                    z += q['d'] / 2
                else:
                    lo, hi = q['r'], q.get('top', q['r'])
                    z += q['r'] * .6
                top = y + (2 * q['r'] if q['shape'] == 'ball' else q['h'])
                items.append((z, x, y, top, lo, hi, q['shape'], q.get('glow'), mine))
                r = max(lo, hi)
                xs += [x - r, x + r]
                ys += [y, top]
    k = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    ox, W, H = -min(xs) * k, (max(xs) - min(xs)) * k, (max(ys) - min(ys)) * k
    out = [f'<svg width="{W + 2:.0f}" height="{H + 2:.0f}" viewBox="-1 -1 {W + 2:.1f} {H + 2:.1f}">']
    for z, x, y, top, lo, hi, shape, glow, mine in sorted(items):
        ink = '#1c1b1a' if mine else '#b9b5ae'
        st = f'fill="#fff" stroke="{ink}" stroke-width=".7" stroke-linejoin="round"'
        X, Y = lambda v: f'{ox + v * k:.1f}', lambda v: f'{H - (v - min(ys)) * k:.1f}'
        if shape == 'ball':
            out.append(f'<circle cx="{X(x)}" cy="{Y((y + top) / 2)}" r="{lo * k:.1f}" fill="#fff" stroke="{"#b3261e" if glow and mine else ink}" stroke-width=".9"/>')
            continue
        out.append(f'<path d="M{X(x - lo)} {Y(y)}L{X(x - hi)} {Y(top)}L{X(x + hi)} {Y(top)}L{X(x + lo)} {Y(y)}Z" {st}/>')
        rows = int((top - y) * k / 7)
        for i in range(1, rows):               # a few courses, so it reads as brickwork
            v = y + (top - y) * i / rows
            r = lo + (hi - lo) * i / rows
            out.append(f'<path d="M{X(x - r)} {Y(v)}H{X(x + r)}" stroke="{ink}" stroke-width=".25" opacity=".6"/>')
    return ''.join(out) + '</svg>'


BRICK = '<svg width="34" height="34" viewBox="0 0 64 64" fill="#fff" stroke="#1c1b1a" stroke-width="2.6" stroke-linejoin="round"><path d="M32 12 58 24v24L32 60 6 48V24Z"/><path d="M6 24l26 12 26-12M32 36v24" fill="none"/><path d="M14 19v5a8 4 0 0 0 16 0v-5"/><ellipse cx="22" cy="19" rx="8" ry="4"/><path d="M34 19v5a8 4 0 0 0 16 0v-5"/><ellipse cx="42" cy="19" rx="8" ry="4"/></svg>'
HATCH = '<svg width="0" height="0" style="position:absolute"><defs><pattern id="h" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V4" stroke="#1c1b1a" stroke-width=".7"/></pattern></defs></svg>'
CSS = '''*{box-sizing:border-box;margin:0}body{background:#d9d6d0;color:#1c1b1a;font:10px/1.4 "Avenir Next",Avenir,"Nunito Sans",Arial,sans-serif;font-variant-numeric:tabular-nums;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{position:relative;width:595px;height:842px;margin:20px auto;background:#fff;overflow:hidden;display:flex;flex-direction:column}
h1,h2,.b{font-family:Baskerville,"Libre Baskerville",Georgia,serif;font-weight:600;line-height:1.04}
.top{display:flex;align-items:center;gap:10px;flex:none;height:64px;padding:0 32px;font-size:15px}.top .b{margin-right:auto}.pill{border:1px solid #1c1b1a;border-radius:3px;padding:3px 8px;font-size:8px;font-weight:600}.pill+.pill{background:#1c1b1a;color:#fff}
.band{background:#efede8;border-block:1px solid #1c1b1a;display:flex}.pad{padding:18px 32px}
.foot{margin-top:auto;padding:0 32px 22px;font-size:7.5px;color:#66635f;display:flex;justify-content:space-between}
table{border-collapse:collapse;width:100%}th{font-weight:500;color:#66635f;font-size:8px;text-align:left;border-bottom:1px solid #1c1b1a;padding:5px 6px 5px 0}td{border-bottom:.6px solid #cdcac5;padding:var(--p,5px) 6px var(--p,5px) 0;vertical-align:middle}.n{font-weight:600;font-size:12px}.r{text-align:right;padding-right:16px}
.box{display:inline-block;width:9px;height:9px;border:.9px solid #1c1b1a;border-radius:2px;vertical-align:-1px}.red{color:#b3261e;font-weight:600}.mute{color:#66635f}.lab{font-size:7.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase}
.nums{display:grid;border-block:1px solid #1c1b1a}.nums>div{padding:10px 8px 12px 12px;border-left:1px solid #1c1b1a}.nums>div:nth-child(5n+1){border-left:0;padding-left:0}.nums .b{font-size:var(--f,26px)}
.qr svg{display:block;width:96px;height:96px;background:#fff}
@page{size:A4;margin:0}@media print{body{background:#fff}.sheet{margin:0;zoom:1.3333;height:841px;break-after:page}.sheet:last-child{break-after:auto}}'''


def plan(j):
    s, name, order = j.s, j.s['set']['name'], j.order
    offered = {b: h for h, bs in j.helpers.items() for b in bs}
    pages, count = [], 2 + len(order) + math.ceil(sum(bool(b) for b in j.helpers.values()) / 2)

    def sheet(body, foot=''):
        n = len(pages) + 1
        pages.append(f'<section class="sheet"><div class="top">{BRICK}<span class="b">{e(j.company)}</span><span class="pill">Project {e(str(s["set"]["number"]))}</span>'
                     f'<span class="pill">Page {n} of {count}</span></div>{body}<div class="foot"><span>{foot or e(j.company)}</span><span>Page {n} of {count}</span></div></section>')

    # the cover
    shown = list(order) + [h for h, b in j.helpers.items() if b]
    rows = ''.join(f'<tr><td class="b" style="font-size:14px">{e(p)}</td><td>{e(jobs(j, bs))}</td><td>{listed(bs)}</td></tr>' for p, bs in order.items())
    rows += ''.join(f'<tr><td class="b" style="font-size:14px">{e(h)}</td><td><span class="mute">Optional:</span> {e(jobs(j, bs))}</td><td>{listed(bs)}</td></tr>' for h, bs in j.helpers.items() if bs)
    nums = ''.join(f'<div><div class="b">{j.pieces(bs):,}</div><b>{e(p)}</b> · {100 * j.pieces(bs) / j.total:.1f}%<br><span class="mute">{len(bs)} bags{", optional" if p in j.helpers else ""}</span></div>'
                   for p, bs in list(order.items()) + [(h, b) for h, b in j.helpers.items() if b])
    books = len(s.get('books', {}))
    facts = [f'LEGO® {e(str(s["set"]["number"]))}', f'{s["set"].get("pieces", j.total):,} pieces', f'{len(j.bags)} bags'] + ([f'{books} booklet{"s" * (books > 1)}'] if books else [])
    sheet(f'<div class="band" style="height:316px"><div style="width:46%;border-right:1px solid #1c1b1a;display:grid;place-items:center">{elevation(j, 210, 262)}</div>'
          f'<div style="flex:1;display:flex;flex-direction:column"><h1 style="font-size:{min(38, 420 // max(9, max(map(len, name.split()))))}px;padding:26px 24px;margin:auto 0">The {e(name)} Construction Plan</h1>'
          f'<div style="border-top:1px solid #1c1b1a;padding:14px 24px 18px"><div class="lab">Project</div>{", ".join(facts)}.</div></div></div>'
          f'<div class="pad"><h2 style="font-size:20px;margin-bottom:8px">Who builds what</h2><table style="--p:6px"><tr><th style="width:20%">&nbsp;</th><th style="width:42%">Builds</th><th>Bags</th></tr>{rows}</table>'
          f'<div class="nums" style="margin-top:14px;grid-template-columns:repeat({5 if len(shown) > 5 else len(shown)},1fr);--f:{26 if len(shown) < 5 else 20}px">{nums}</div></div>', FAN)

    # the programme: time runs down the page, one column each
    span, top, tall = max(j.end.values()), 38, 610
    wide, mid = 531 / len(order), {p: i for i, p in enumerate(order)}
    y = lambda t: top + t / span * tall                                     # noqa: E731
    g, joins = [], []
    for p, bs in order.items():
        x = mid[p] * wide
        g.append(f'<text x="{x}" y="14" font-size="15" font-weight="600" font-family="Baskerville,\'Libre Baskerville\',Georgia,serif">{e(p)}</text><text x="{x}" y="26" font-size="8" fill="#66635f">{len(bs)} bags · {j.pieces(bs):,} pieces</text>')
        for b in bs:
            a, h, w = y(j.start[b]), (j.end[b] - j.start[b]) / span * tall - 2, wide - 26
            g.append(f'<rect x="{x}" y="{a:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="#fff" stroke="#1c1b1a"/>' + (f'<rect x="{x}" y="{a:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="url(#h)"/>' if b in offered else ''))
            if h > 7:
                g.append(f'<rect x="{x + w / 2 - 10:.1f}" y="{a + h / 2 - 6:.1f}" width="20" height="12" fill="#fff"/><text x="{x + w / 2:.1f}" y="{a + h / 2 + 3.5:.1f}" text-anchor="middle" font-size="10" font-weight="600">{b}</text>')
            for d in j.waits(b) if len(j.waits(b)) < 4 else []:
                joins.append((d, b))
    lines, dots = [], []
    for d, b in joins:                         # a red line from the bag that finishes to the bag that needed it, behind the bags
        p, q = mid[j.owner[d]], mid[j.owner[b]]
        x0, x1 = (p * wide + wide - 26, q * wide) if p < q else (p * wide, q * wide + wide - 26)
        lines.append(f'<path d="M{x0:.1f} {y(j.end[d]) - 3:.1f}L{x1:.1f} {y(j.start[b]) + 1:.1f}" stroke="#b3261e" fill="none"/>')
        dots.append(f'<circle cx="{x1:.1f}" cy="{y(j.start[b]) + 1:.1f}" r="3" fill="#b3261e"/>')
    key = '<span><span class="box"></span> Bag</span>' + (f'<span><svg width="12" height="9" style="vertical-align:-1px"><rect x=".5" y=".5" width="11" height="8" fill="url(#h)" stroke="#1c1b1a"/></svg> A helper may take it</span>' if offered else '') + ('<span class="red">● Needs the other bag first</span>' if joins else '')
    sheet(f'<div class="band pad" style="align-items:center;gap:16px;font-size:8.5px"><h1 style="font-size:26px;margin-right:auto">Master programme</h1>{key}</div><div class="pad"><svg width="531" height="{top + tall + 4}" viewBox="0 -2 531 {top + tall + 4}" style="overflow:visible">{"".join(lines + g + dots)}</svg></div>')

    # one page each
    for p, bs in order.items():
        tight, lines = max(2, min(7, 330 / len(bs) - 9)), []
        for b in bs:
            v, notes = j.bags[b], []
            if j.waits(b):
                notes.append(f'<span class="red">{e(j.wait_text(b))}.</span>')
            if b in offered:
                notes.append(f'{e(offered[b])} may take it.')
            part = j.part[b]
            if b == part['bags'][0]:
                notes.append(f'Start of {e(part["name"][0].lower() + part["name"][1:])}.')
            if b == part['bags'][-1] and part.get('note'):
                notes.append(e(part['note']))
            lines.append(f'<tr><td style="width:20px"><span class="box"></span></td><td class="n" style="width:40px">{b}</td><td style="width:44px">{v["book"]}</td><td style="width:50px">{v["page"]}</td><td class="r" style="width:64px">{v["pieces"]}</td><td>{" ".join(notes)}</td></tr>')
        sheet(head(j, p, bs) + f'<div class="pad"><table style="--p:{tight:.1f}px"><tr><th></th><th>Bag</th><th>Book</th><th>Page</th><th class="r">Pieces</th><th>Notes</th></tr>{"".join(lines)}</table></div>')

    pairs = [(h, b) for h, b in j.helpers.items() if b]
    for i in range(0, len(pairs), 2):
        body = ''
        for h, bs in pairs[i:i + 2]:
            who = list(dict.fromkeys(j.owner[b] for b in bs))
            lines = ''.join(f'<tr><td style="width:20px"><span class="box"></span></td><td class="n" style="width:40px">{b}</td><td style="width:44px">{j.bags[b]["book"]}</td><td style="width:50px">{j.bags[b]["page"]}</td><td class="r" style="width:64px">{j.bags[b]["pieces"]}</td><td>{"" if not j.need[b] else "after bag " + " and ".join(map(str, sorted(d for d in j.need[b])[-2:]))}</td></tr>' for b in bs)
            body += head(j, h, bs, f'Optional. Take any of these from {" and ".join(who)} while they are still sealed.') + f'<div class="pad"><table><tr><th></th><th>Bag</th><th>Book</th><th>Page</th><th class="r">Pieces</th><th>Start</th></tr>{lines}</table></div>'
        sheet(body)
    return f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>The {e(name)} Construction Plan</title><style>{CSS}</style></head><body>{HATCH}{"".join(pages)}</body></html>'


def jobs(j, bags):
    names = list(dict.fromkeys(j.part[b]['name'] for b in bags))
    return ', '.join([names[0]] + [n[0].lower() + n[1:] if n.startswith('The ') else n for n in names[1:]])


def head(j, who, bags, line=''):
    books = list(dict.fromkeys(str(j.bags[b]['book']) for b in bags))
    links = [(b, j.s['books'][b]) for b in sorted(books) if j.s.get('books', {}).get(b)][:2]
    codes = ''.join(f'<div class="qr">{qr.svg(u)}<div style="margin-top:4px;font-size:8px"><b>Book {e(b)}</b></div></div>' for b, u in links)
    return (f'<div class="band"><div style="width:104px;border-right:1px solid #1c1b1a;display:grid;place-items:center;padding:10px 8px">{elevation(j, 78, 118, set(bags))}</div>'
            f'<div style="flex:1;padding:16px 20px"><h1 style="font-size:32px">{e(who)}</h1><p style="margin:8px 0 12px;font-size:11px">{e(line or jobs(j, bags) + ".")}</p>'
            f'<b>{len(bags)} bags · {j.pieces(bags):,} pieces</b></div><div style="display:flex;gap:14px;padding:16px 32px 12px 0">{codes}</div></div>')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    s = split.load(sys.argv[1])
    check_model(s)
    j = Job(s)
    out = os.path.join(os.path.dirname(HERE), 'builds', slug(s['set']['name']))
    os.makedirs(out, exist_ok=True)
    for name, text in (('index.html', tracker(j)), ('plan.html', plan(j))):
        with open(os.path.join(out, name), 'w', encoding='utf-8') as f:
            f.write(text)
    print(f'Tracker: {os.path.relpath(out)}/index.html\nPlan:    {os.path.relpath(out)}/plan.html')


def check_model(s):
    secs = s['model']['sections']
    names, used = [q['name'] for q in secs], [b for q in secs for b in q['bags']]
    if sorted(used) != sorted(s['bags']):
        twice = sorted({b for b in used if used.count(b) > 1})
        sys.exit(f'Every bag must be in exactly one model section. Missing: {sorted(set(s["bags"]) - set(used))}, repeated: {twice}, unknown: {sorted(set(used) - set(s["bags"]))}')
    for q in secs:
        if q.get('onto') and q['onto'] not in names[:names.index(q['name'])]:
            sys.exit(f'Section "{q["name"]}" sits on "{q["onto"]}", which must come before it in the list.')
        for z in q['solids']:
            want = {'box': ('w', 'd', 'h'), 'round': ('r', 'h'), 'ball': ('r',)}.get(z.get('shape'))
            if not want or not all(isinstance(z.get(k), (int, float)) and z[k] > 0 for k in want):
                sys.exit(f'Section "{q["name"]}" has a solid that is not a box (w, d, h), round (r, h) or ball (r): {z}')


if __name__ == '__main__':
    main()
