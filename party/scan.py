#!/usr/bin/env python3
"""Drafts the bag list from LEGO's own instruction PDFs. Mac only.

Usage: python3 party/scan.py book1.pdf [book2.pdf ...]

Prints a "bags" block for your set file, then a list of what to check by eye. It finds the big bag numbers
and adds up the "2x" part counts on the pages that follow, so sub builds you make several times come out low.
Tested on Barad-dûr it found all 40 bags on the right pages, and most counts were within ten.
Download the PDFs from lego.com yourself and keep them out of the repo: they belong to LEGO.
"""
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), 'tools')


def folds(t):
    """The booklets draw some text two, three or four times over: "1111" can be 1, 11 or 1111."""
    return [t[:len(t) // k] for k in (1, 2, 3, 4) if t and len(t) % k == 0 and t == t[:len(t) // k] * k]


def rows(path):
    if path.endswith('.tsv'):
        text = open(path, encoding='utf-8').read()
    else:
        tool = os.path.join(TOOLS, 'pdfscan')
        if not os.path.exists(tool):
            subprocess.run([os.path.join(TOOLS, 'build-tools.sh')], check=True, stdout=sys.stderr)
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([tool, path, os.path.join(d, 'o.tsv')], check=True, capture_output=True)
            text = open(os.path.join(d, 'o.tsv'), encoding='utf-8').read()
    for line in text.splitlines():
        r = line.split('\t')
        if len(r) > 5:
            yield int(r[0]), float(r[1]), r[5]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    bags, check, last = {}, [], 0
    for book, path in enumerate(sys.argv[1:], 1):
        now, runs = None, sorted(rows(path), key=lambda r: r[0])
        busy = Counter(page for page, size, text in runs if size < 9 for _ in re.findall(r'\dx', text))
        for page, size, text in runs:
            if busy[page] > 40:                # the parts list at the back of the last book
                continue
            if size >= 35:
                got = [int(f) for f in folds(text.strip()) if f.isdigit()]
                new = next((n for n in range(last + 1, last + 4) if n in got), None) if last else min(got, default=None)
                if new:
                    check += [f'Bag {n} was not found. Look between bags {last} and {new}.' for n in range(last + 1, new) if last]
                    now, last = new, new
                    bags[now] = {'book': book, 'page': page, 'pieces': 0}
            if now:
                for word in text.split():
                    m = next((m for m in (re.fullmatch(r'(\d+)x', f) for f in reversed(folds(word))) if m), None)
                    if m and size < 9:
                        bags[now]['pieces'] += int(m[1])
    if not bags:
        sys.exit('No bag numbers found. Read the booklets by eye instead.')
    print(' "bags": {\n' + ',\n'.join(f'  "{n}": {{"book": {b["book"]}, "page": {b["page"]}, "pieces": {b["pieces"]}}}' for n, b in bags.items()) + '\n },')
    check.append('Bags where you make the same sub build two or more times come out low.')
    check.append(f'The counts add up to {sum(b["pieces"] for b in bags.values()):,}. Compare that with the number on the box.')
    print('\nCheck by eye:\n  ' + '\n  '.join(check), file=sys.stderr)


if __name__ == '__main__':
    main()
