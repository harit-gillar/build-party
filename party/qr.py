"""A small QR code maker: text up to 213 bytes, medium error correction, drawn as an SVG path."""

# version: (codewords in all, error codewords per block, blocks), medium correction
SIZES = {1: (26, 10, 1), 2: (44, 16, 1), 3: (70, 26, 1), 4: (100, 18, 2), 5: (134, 24, 2),
         6: (172, 16, 4), 7: (196, 18, 4), 8: (242, 22, 4), 9: (292, 22, 5), 10: (346, 26, 5)}
MARKS = {2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50]}
EXP, LOG = [0] * 512, [0] * 256
x = 1
for i in range(255):
    EXP[i] = EXP[i + 255] = x
    LOG[x] = i
    x = x << 1 ^ (0x11d if x & 128 else 0)


def fix(data, n):
    """The error correction codewords for one block."""
    gen = [1]
    for i in range(n):
        gen = [a ^ b for a, b in zip(gen + [0], [0] + [EXP[LOG[g] + i] for g in gen])]
    rest = list(data) + [0] * n
    for i in range(len(data)):
        k = rest[i]
        if k:
            for j, g in enumerate(gen):
                rest[i + j] ^= EXP[LOG[g] + LOG[k]]
    return rest[-n:]


def bch(value, poly, bits):
    v = value << bits
    while v.bit_length() > bits:
        v ^= poly << (v.bit_length() - poly.bit_length())
    return value << bits | v


def matrix(text):
    raw = text.encode()
    for ver, (total, ec, blocks) in SIZES.items():
        room = total - ec * blocks
        if len(raw) + (3 if ver > 9 else 2) <= room:
            break
    else:
        raise ValueError('That link is too long for a QR code.')
    bits = '0100' + format(len(raw), '016b' if ver > 9 else '08b') + ''.join(format(c, '08b') for c in raw)
    bits += '0' * min(4, room * 8 - len(bits))
    bits += '0' * (-len(bits) % 8)
    data = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    data += [(0xEC, 0x11)[i % 2] for i in range(room - len(data))]
    short, cut, at = blocks - room % blocks, [], 0
    for i in range(blocks):
        n = room // blocks + (i >= short)
        cut.append(data[at:at + n])
        at += n
    checks = [fix(c, ec) for c in cut]
    stream = [c[i] for i in range(max(map(len, cut))) for c in cut if i < len(c)] + [c[i] for i in range(ec) for c in checks]
    flow = ''.join(format(c, '08b') for c in stream) + '0' * 7
    n = 17 + 4 * ver
    base = [[None] * n for _ in range(n)]
    for r, c in ((0, 0), (0, n - 7), (n - 7, 0)):
        for i in range(-1, 8):
            for j in range(-1, 8):
                if 0 <= r + i < n and 0 <= c + j < n:
                    base[r + i][c + j] = int(max(abs(i - 3), abs(j - 3)) in (0, 1, 3))
    for r in MARKS.get(ver, []):
        for c in MARKS.get(ver, []):
            if base[r][c] is None:
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        base[r + i][c + j] = int(max(abs(i), abs(j)) != 1)
    for i in range(8, n - 8):
        base[6][i] = base[i][6] = 1 - i % 2
    base[n - 8][8] = 1
    spots = [[(8, i) for i in (0, 1, 2, 3, 4, 5, 7, 8)] + [(i, 8) for i in (7, 5, 4, 3, 2, 1, 0)],
             [(n - 1 - i, 8) for i in range(7)] + [(8, n - 8 + i) for i in range(8)]]
    for r, c in spots[0] + spots[1]:
        base[r][c] = base[r][c] if (r, c) == (n - 8, 8) else 0
    if ver > 6:
        info = bch(ver, 0x1f25, 12)
        for i in range(18):
            base[i // 3][n - 11 + i % 3] = base[n - 11 + i % 3][i // 3] = info >> i & 1
    free = []
    for k, col in enumerate(c for c in range(n - 1, 0, -2) if True):
        col = col if col > 6 else col - 1
        rows = range(n - 1, -1, -1) if k % 2 == 0 else range(n)
        free += [(r, c) for r in rows for c in (col, col - 1) if c >= 0 and base[r][c] is None]
    best = None
    for m, rule in enumerate((lambda r, c: (r + c) % 2, lambda r, c: r % 2, lambda r, c: c % 3, lambda r, c: (r + c) % 3,
                              lambda r, c: (r // 2 + c // 3) % 2, lambda r, c: r * c % 2 + r * c % 3,
                              lambda r, c: (r * c % 2 + r * c % 3) % 2, lambda r, c: ((r + c) % 2 + r * c % 3) % 2)):
        q = [row[:] for row in base]
        for (r, c), b in zip(free, flow):
            q[r][c] = int(b) ^ (rule(r, c) == 0)
        info = bch(m, 0x537, 10) ^ 0x5412          # medium correction is 00, so the mask number is the whole message
        for spot in spots:
            for i, (r, c) in enumerate(spot):
                q[r][c] = info >> (14 - i) & 1
        q[n - 8][8] = 1
        bad = score(q, n)
        if best is None or bad < best[0]:
            best = (bad, q)
    return best[1]


def score(q, n):
    bad = 0
    for g in (q, list(zip(*q))):
        for row in g:
            line = ''.join(map(str, row))
            run = 1
            for a, b in zip(line, line[1:] + '2'):
                if a == b:
                    run += 1
                else:
                    bad += run - 2 if run > 4 else 0
                    run = 1
            bad += 40 * (line.count('10111010000') + line.count('00001011101'))
    bad += 3 * sum(q[r][c] == q[r + 1][c] == q[r][c + 1] == q[r + 1][c + 1] for r in range(n - 1) for c in range(n - 1))
    return bad + 10 * int(abs(sum(map(sum, q)) / n / n - .5) * 20)


def svg(text):
    q = matrix(text)
    n = len(q)
    path = ''.join(f'M{c} {r}h1v1h-1z' for r in range(n) for c in range(n) if q[r][c])
    return f'<svg viewBox="-1 -1 {n + 2} {n + 2}" shape-rendering="crispEdges"><path d="{path}"/></svg>'
