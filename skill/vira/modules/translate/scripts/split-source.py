#!/usr/bin/env python3
"""split-source.py: split a long source into translation chunks (stdlib only).

Cuts only at block boundaries (never inside a paragraph, code fence or table),
keeps every heading with the block that follows it, prefers cutting before a
heading once a chunk has reached the target size, and never exceeds --max-words
unless a single block is larger.

Usage:
    python3 split-source.py --input book.md --outdir project/src \
        [--target-words 1800] [--max-words 2400]

Writes NN.md files and index.tsv (id, words, first line).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CJK = re.compile('[぀-ヿ㐀-鿿가-힯]')


def words(s: str) -> int:
    cjk = len(CJK.findall(s))
    return len(re.findall(r'\w+', CJK.sub(' ', s))) + round(cjk / 1.8)


def blocks(text: str) -> list[str]:
    out, cur, fence = [], [], False
    for line in text.split('\n'):
        if re.match(r'\s*(```|~~~)', line):
            fence = not fence
            cur.append(line)
            continue
        if fence:
            cur.append(line)
        elif not line.strip():
            if cur:
                out.append('\n'.join(cur))
                cur = []
        else:
            cur.append(line)
    if cur:
        out.append('\n'.join(cur))
    return out


def is_heading(b: str) -> bool:
    return bool(re.match(r'#{1,6}\s', b))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--target-words', type=int, default=1800)
    ap.add_argument('--max-words', type=int, default=2400)
    a = ap.parse_args()
    text = Path(a.input).read_text(encoding='utf-8')
    bl = blocks(text)
    chunks: list[list[str]] = []
    cur: list[str] = []
    n = 0
    for i, b in enumerate(bl):
        w = words(b)
        nxt = bl[i + 1] if i + 1 < len(bl) else ''
        need = w + (words(nxt) if is_heading(b) else 0)     # heading travels with its next block
        if cur and ((n + need > a.max_words) or (n >= a.target_words and is_heading(b))):
            chunks.append(cur)
            cur, n = [], 0
        cur.append(b)
        n += w
    if cur:
        chunks.append(cur)
    # a chunk must not end with a lone heading
    for i in range(len(chunks) - 1):
        while len(chunks[i]) > 1 and is_heading(chunks[i][-1]):
            chunks[i + 1].insert(0, chunks[i].pop())

    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    width = max(2, len(str(len(chunks))))
    rows = []
    for i, ch in enumerate(chunks, 1):
        name = f'{i:0{width}d}.md'
        body = '\n\n'.join(ch) + '\n'
        (out / name).write_text(body, encoding='utf-8')
        first = ch[0].split('\n')[0][:70]
        rows.append((name, words(body), first))
    (out / 'index.tsv').write_text(
        'id\twords\tfirst_line\n' + '\n'.join(f'{r[0]}\t{r[1]}\t{r[2]}' for r in rows) + '\n', encoding='utf-8')
    total = sum(r[1] for r in rows)
    big = [r[0] for r in rows if r[1] > a.max_words]
    print(f'{len(rows)} chunks, {total} words -> {out}')
    if big:
        print('note: oversize single-block chunks (split manually if needed): ' + ', '.join(big))
    return 0


if __name__ == '__main__':
    sys.exit(main())
