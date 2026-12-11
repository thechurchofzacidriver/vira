#!/usr/bin/env python3
"""parity-check.py: compare a source and its translation for lost or added material.

Checks (language-independent, stdlib only):
  * block structure: headings per level, paragraphs, list items, table rows, code blocks
  * numbers (Latin / Persian / Arabic-Indic digits are normalised), per aligned block
  * URLs, footnote markers, images, fenced and inline code
  * length outliers: blocks whose translated length is far from the document's norm
    (likely omission or addition; look at these first in Round A)

Usage:
    python3 parity-check.py --source src.md --target out.md [--low 0.55 --high 1.8]

Exit status 1 when a mismatch is found. Spelled-out numbers cannot be compared.
"""
from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

DIG = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')


def blocks(text: str) -> list[tuple[str, str]]:
    """Split into (type, text) blocks; fenced code is one block."""
    out, cur, fence = [], [], False

    def flush():
        if cur:
            body = '\n'.join(cur)
            first = cur[0].lstrip()
            if first.startswith(('```', '~~~')):
                t = 'code'
            elif re.match(r'#{1,6}\s', first):
                t = 'h' + str(len(first) - len(first.lstrip('#')))
            elif first.startswith('|'):
                t = 'table'
            elif re.match(r'([-*+]|\d+[.)])\s', first):
                t = 'list'
            elif first.startswith('>'):
                t = 'quote'
            else:
                t = 'para'
            out.append((t, body))
            cur.clear()

    for line in text.split('\n'):
        if re.match(r'\s*(```|~~~)', line):
            if not fence:
                flush()
            cur.append(line)
            if fence:
                flush()
            fence = not fence
            continue
        if fence:
            cur.append(line)
        elif not line.strip():
            flush()
        elif re.match(r'#{1,6}\s', line) and cur:
            flush()
            cur.append(line)
            flush()
        else:
            cur.append(line)
    flush()
    return out


def norm_number(tok: str) -> str:
    tok = tok.translate(DIG).replace('٫', '.').replace('٬', ',')
    if re.fullmatch(r'\d{1,3}(,\d{3})+(\.\d+)?', tok):
        tok = tok.replace(',', '')
    elif ',' in tok:
        tok = tok.replace(',', '.')
    return tok


def numbers(text: str) -> Counter:
    t = re.sub(r'`[^`\n]*`|https?://\S+|\[\^[^\]]+\]|^\s*(?:\d+[.)])\s', ' ', text, flags=re.M)
    t = t.translate(DIG)
    toks = re.findall(r'\d+(?:[.,٫٬]\d+)*', t)
    return Counter(norm_number(x) for x in toks)


def clen(s: str) -> int:
    return len(re.sub(r'\s|‌', '', s))


def multiset(pattern: str, text: str) -> Counter:
    return Counter(re.findall(pattern, text))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True)
    ap.add_argument('--target', required=True)
    ap.add_argument('--low', type=float, default=0.55)
    ap.add_argument('--high', type=float, default=1.8)
    a = ap.parse_args()
    s_text = Path(a.source).read_text(encoding='utf-8')
    t_text = Path(a.target).read_text(encoding='utf-8')
    sb, tb = blocks(s_text), blocks(t_text)
    problems: list[str] = []
    ok: list[str] = []

    st, tt = Counter(t for t, _ in sb), Counter(t for t, _ in tb)
    diff = [f'{k}: source {st[k]} / target {tt[k]}' for k in sorted(set(st) | set(tt)) if st[k] != tt[k]]
    if diff:
        problems.append('STRUCTURE differs: ' + '; '.join(diff))
    else:
        ok.append(f'structure ({len(sb)} blocks)')

    aligned = [t for t, _ in sb] == [t for t, _ in tb]
    if not aligned and len(sb) != len(tb):
        problems.append(f'blocks: source {len(sb)} / target {len(tb)}; per-block checks use global totals. '
                        f'First type mismatch at block '
                        f'{next((i + 1 for i, (x, y) in enumerate(zip(sb, tb)) if x[0] != y[0]), min(len(sb), len(tb)) + 1)}')

    # numbers
    num_issues = []
    if aligned:
        for i, ((_, s), (_, t)) in enumerate(zip(sb, tb), 1):
            ns, nt = numbers(s), numbers(t)
            miss, add = ns - nt, nt - ns
            if miss or add:
                num_issues.append(f'  block {i}: ' + (f'missing in target {sorted(miss.elements())} ' if miss else '')
                                  + (f'added in target {sorted(add.elements())}' if add else ''))
    else:
        ns, nt = numbers(s_text), numbers(t_text)
        miss, add = ns - nt, nt - ns
        if miss or add:
            num_issues.append('  total: ' + (f'missing in target {sorted(miss.elements())} ' if miss else '')
                              + (f'added in target {sorted(add.elements())}' if add else ''))
    if num_issues:
        problems.append(f'NUMBERS differ in {len(num_issues)} place(s) (digits only):\n' + '\n'.join(num_issues[:20]))
    else:
        ok.append('numbers')

    for label, pat in (('URLs', r'https?://[^\s)>\]]+'), ('footnote markers', r'\[\^[^\]]+\]'),
                       ('images', r'!\[[^\]]*\]\([^)]*\)'), ('inline code', r'`[^`\n]+`')):
        ms, mt = multiset(pat, s_text), multiset(pat, t_text)
        if label == 'images':     # alt text may be translated: compare targets only
            ms = Counter(re.findall(r'!\[[^\]]*\]\(([^)]*)\)', s_text))
            mt = Counter(re.findall(r'!\[[^\]]*\]\(([^)]*)\)', t_text))
        if ms != mt:
            problems.append(f'{label.upper()} differ: missing {sorted((ms - mt).elements())[:5]} '
                            f'added {sorted((mt - ms).elements())[:5]}')
        else:
            ok.append(label)
    cs = [b for t, b in sb if t == 'code']
    ct = [b for t, b in tb if t == 'code']
    if cs != ct:
        problems.append('CODE BLOCKS differ from source (they should pass through unchanged)')
    else:
        ok.append('code blocks')

    # length outliers
    if aligned:
        ratios = [(i, clen(t) / clen(s)) for i, ((_, s), (_, t)) in enumerate(zip(sb, tb), 1)
                  if clen(s) >= 40 and sb[i - 1][0] in ('para', 'list', 'quote')]
        if len(ratios) >= 4:
            med = statistics.median(r for _, r in ratios)
            out = [(i, r / med) for i, r in ratios if r / med < a.low or r / med > a.high]
            if out:
                problems.append('LENGTH outliers (relative to document norm; re-read these): ' +
                                ', '.join(f'block {i} ×{x:.2f}' for i, x in out[:15]))
            else:
                ok.append('length ratios')
    else:
        problems.append('length outliers not computed (structure not aligned)')

    print('parity-check: ' + a.target)
    if ok:
        print('OK: ' + ', '.join(ok))
    for p in problems:
        print('!! ' + p)
    return 1 if any(not p.startswith('length outliers not') for p in problems) else 0


if __name__ == '__main__':
    sys.exit(main())
