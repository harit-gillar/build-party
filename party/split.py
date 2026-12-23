#!/usr/bin/env python3
"""Shares a set's bags out fairly. Usage: python3 party/split.py sets/my-set.json

Reads the crew, bags and parts, then writes a "plan" back into the same file.
Rules: equal pieces each (or by "share"), one person per bag, as little waiting as possible, and people stay on one part where they can.
"""
import json
import random
import sys


def load(path):
    with open(path, encoding='utf-8') as f:
        s = json.load(f)
    s['bags'] = {int(k): v for k, v in s['bags'].items()}
    check(s)
    return s


def check(s):
    bags, seen = s['bags'], {}
    for p in s['parts']:
        for b in p['bags']:
            if b not in bags:
                sys.exit(f'Part "{p["name"]}" uses bag {b}, which is not in the bag list.')
            if b in seen:
                sys.exit(f'Bag {b} is in two parts: "{seen[b]}" and "{p["name"]}".')
            seen[b] = p['name']
    left = sorted(set(bags) - set(seen))
    if left:
        sys.exit(f'These bags are not in any part: {left}')
    names = [c['name'] for c in s['crew']]
    if len(set(names)) != len(names):
        sys.exit('Two people in the crew have the same name.')
    if not builders(s):
        sys.exit('The crew needs at least one builder who is not a helper.')
    if any(not c.get('share', 1) > 0 for c in s['crew']):
        sys.exit('Every share must be more than nothing.')
    for b, who in s.get('pin', {}).items():
        if int(b) not in bags or who not in builders(s):
            sys.exit(f'The pin for bag {b} needs a real bag and a builder from the crew.')


def builders(s):
    return [c['name'] for c in s['crew'] if not c.get('helper')]


def needs(s):
    """What must be finished before each bag can be opened."""
    need = {b: set() for b in s['bags']}
    parts = {p['name']: p for p in s['parts']}
    for p in s['parts']:
        for a, b in zip(p['bags'], p['bags'][1:]):
            need[b].add(a)
        if 'before' in p:                      # this part clips on before that bag is opened
            need[p['before']].add(p['bags'][-1])
        after = p.get('after', [])
        if after == 'all':
            need[p['bags'][0]] |= set(s['bags']) - set(p['bags'])
        else:
            for name in after:
                need[p['bags'][0]].add(parts[name]['bags'][-1])
    return need


class Planner:
    def __init__(self, s):
        self.s, self.need = s, needs(s)
        self.size = {b: v['pieces'] for b, v in s['bags'].items()}
        self.part = {b: i for i, p in enumerate(s['parts']) for b in p['bags']}
        share = {c['name']: c.get('share', 1) for c in s['crew'] if not c.get('helper')}
        self.share = {p: v * len(share) / sum(share.values()) for p, v in share.items()}
        self.next = {b: [c for c in self.need if b in self.need[c]] for b in self.need}
        self.tail, left = {}, dict(self.next)
        while left:                            # the longest run of work that hangs off each bag
            free = [b for b in left if all(c in self.tail for c in self.next[b])]
            if not free:
                sys.exit(f'These bags wait for each other in a circle: {sorted(left)}')
            for b in free:
                self.tail[b] = self.size[b] + max((self.tail[c] for c in self.next[b]), default=0)
                del left[b]

    def run(self, who):
        """Plays the build through. Time is measured in pieces, so one unit is one brick placed."""
        free, end, order = {p: 0 for p in builders(self.s)}, {}, {p: [] for p in builders(self.s)}
        wait = {b: len(n) for b, n in self.need.items()}
        ready = {b: 0 for b, n in wait.items() if n == 0}
        start, on, stay = {}, {}, .05 * sum(self.size.values())     # on: the part each person is in the middle of
        while ready:
            b = min(ready, key=lambda x: (max(free[who[x]], ready[x]), -self.tail[x] - stay * (on.get(who[x]) == self.part[x]), x))
            p, at = who[b], max(free[who[b]], ready.pop(b))
            start[b], end[b] = at, at + self.size[b]
            free[p], on[p] = end[b], self.part[b]
            order[p].append(b)
            for c in self.next[b]:
                wait[c] -= 1
                if not wait[c]:
                    ready[c] = max(end[d] for d in self.need[c])
        return order, start, end

    def cost(self, who):
        order, start, end = self.run(who)
        load = [sum(self.size[b] for b in o) / self.share[p] for p, o in order.items()]
        hops = sum(self.part[a] != self.part[b] for o in order.values() for a, b in zip(o, o[1:]))
        swaps = sum(who[a] != who[b] for p in self.s['parts'] for a, b in zip(p['bags'], p['bags'][1:]))
        spread = max(load) - min(load)
        fuss = 0.02 * sum(self.size.values()) * (hops + swaps)    # changing part, or handing a part over halfway
        return max(end.values()) + spread + 3 * max(0, spread - 0.03 * sum(load)) + fuss

    def solve(self, rounds=12000, seed=7):
        rnd, crew = random.Random(seed), builders(self.s)
        pin = {int(b): p for b, p in self.s.get('pin', {}).items()}
        run = [b for p in self.s['parts'] for b in p['bags']]
        total, sofar, who = sum(self.size.values()), 0, {}
        for b in run:                          # start from one straight cut into shares
            at, k = sofar / total * len(crew), 0
            while k < len(crew) - 1 and at >= self.share[crew[k]]:
                at, k = at - self.share[crew[k]], k + 1
            who[b] = pin.get(b, crew[k])
            sofar += self.size[b]
        loose = [b for b in run if b not in pin]
        if len(crew) == 1 or not loose:
            return who
        best, now = dict(who), self.cost(who)
        low, heat = now, total * .02
        for i in range(rounds):                # then swap and move bags, keeping what helps
            t, new = heat * (1 - i / rounds) + 1, dict(who)
            kind = rnd.random()
            if kind < .25:
                new[rnd.choice(loose)] = rnd.choice(crew)
            elif kind < .4:                    # a whole part, or everything in it from one bag on
                part, p = rnd.choice(self.s['parts'])['bags'], rnd.choice(crew)
                for b in part[rnd.choice([0, rnd.randrange(len(part))]):]:
                    if b not in pin:
                        new[b] = p
            elif kind < .6:
                a, b = rnd.choice(loose), rnd.choice(loose)
                new[a], new[b] = new[b], new[a]
            else:
                k, p = rnd.randrange(len(loose)), rnd.choice(crew)
                for b in loose[k:k + rnd.randint(2, 6)]:
                    new[b] = p
            c = self.cost(new)
            if c < now or rnd.random() < 2.718 ** ((now - c) / t):
                who, now = new, c
                if c < low:
                    best, low = dict(new), c
        return best


def offer(s, plan, start, end):
    """Bags a helper could take without holding anyone up: the ones with the most slack, kept together."""
    pl, last = Planner(s), max(end.values())
    late, early = {}, {}
    for b in sorted(start, key=start.get):     # the soonest each bag could be done by somebody free
        early[b] = pl.size[b] + max([early[d] for d in pl.need[b]], default=0)
    for b in sorted(end, key=end.get, reverse=True):
        late[b] = min([late[c] - pl.size[c] for c in pl.next[b]] + [last])
    slack = {b: late[b] - early[b] for b in end}
    taken, out, busy = {int(b) for b in s.get('pin', {})}, {}, set()
    worth = .02 * sum(pl.size.values())
    for h in (c for c in s['crew'] if c.get('helper')):
        mine = []
        while len(mine) < h['helper']:
            runs = []
            for i, p in enumerate(s['parts']):
                for k in range(len(p['bags'])):
                    for n in range(1, h['helper'] - len(mine) + 1):
                        r = p['bags'][k:k + n]
                        if len(r) == n and not taken & set(r):     # roomy bags first, and not behind another helper
                            runs.append((sum(slack[b] + worth for b in r) * (.3 if i in busy else 1), r, i))
            if not runs:
                break
            _, r, i = max(runs, key=lambda x: x[0])
            mine += r
            taken |= set(r)
            busy.add(i)
        out[h['name']] = mine
    return out


def make_plan(s):
    pl = Planner(s)
    who = pl.solve()
    order, start, end = pl.run(who)
    busy = sum(pl.size.values()) / len(order)
    return {'order': order, 'start': start, 'end': end, 'helpers': offer(s, order, start, end),
            'waiting': round(100 * (max(end.values()) / busy - 1), 1)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    s = load(sys.argv[1])
    plan = make_plan(s)
    raw = json.load(open(sys.argv[1], encoding='utf-8'))
    raw['plan'] = {'order': plan['order'], 'helpers': plan['helpers']}
    save(sys.argv[1], raw)
    total = sum(v['pieces'] for v in s['bags'].values())
    print(f'{s["set"]["name"]}: {len(s["bags"])} bags, {total:,} pieces')
    for p, bags in plan['order'].items():
        n = sum(s['bags'][b]['pieces'] for b in bags)
        print(f'  {p}: {n:,} pieces ({100 * n / total:.1f}%), bags {", ".join(map(str, bags))}')
    for p, bags in plan['helpers'].items():
        print(f'  {p} could take: {", ".join(map(str, bags)) or "nothing"}')
    print(f'  Time lost to waiting: {plan["waiting"]}%')


def save(path, raw):
    """One bag, person or solid to a line, so the file stays easy to read and edit."""
    out = json.dumps(raw, ensure_ascii=False, indent=1)
    import re
    for _ in range(3):
        out = re.sub(r'([\[{])\n\s*([^\[\]{}]*?)\n\s*([\]}])',
                     lambda m: m[1] + re.sub(r'\n\s*', ' ', m[2]) + m[3] if len(m[2]) < 400 else m[0], out)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out + '\n')


if __name__ == '__main__':
    main()
