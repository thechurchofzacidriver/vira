#!/usr/bin/env python3
"""term-extract.py: glossary candidates from a source text (stdlib only).

Sentence-aware: n-grams never cross sentence boundaries. Counts are case-folded
and lightly de-pluralised; proper nouns are detected from capitalisation
statistics (a word capitalised only because it starts sentences is not a name);
very common words are dropped automatically in longer texts. Works for
space-delimited scripts (Latin, Cyrillic, Arabic...). CJK sources are not
supported (list terms manually).

Output CSV uses the glossary template columns (source,target,status,forbidden,notes)
so it can be curated in place; `notes` holds the count and type.

Usage:
    python3 term-extract.py --text src.md --output candidates.csv \
        [--min-count 2] [--top 60] [--stopwords extra.txt]
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

STOP = {
    'en': """a an the and or but if then else when where while of in on at to for from by with without about as into
    through during before after above below between under over is are was were be been being have has had do does did
    will would should could may might must can this that these those it its i you he she we they them him her us me my
    your his their our not no yes so than too very just only also such some any all each every both few more most other
    however moreover furthermore therefore thus hence yet still although though because since unless upon within among
    across along around beyond despite except inside outside toward towards until via what which who whom whose why how
    there here one two three first second new many much own same""".split(),
    'fr': "le la les un une des de du et ou mais si que qui dans sur pour par avec sans est sont été être avoir a ont ce cet cette ces il elle ils elles nous vous je tu ne pas plus très aussi comme au aux en se sa son ses leur leurs".split(),
    'de': "der die das ein eine und oder aber wenn dass ist sind war waren sein haben hat nicht auch mit von zu im in an auf für aus bei nach über unter als wie es er sie wir ihr den dem des einen einem".split(),
    'es': "el la los las un una unos unas y o pero si que en de del al por para con sin es son fue ser estar ha han no más muy también como se su sus lo le les este esta estos estas".split(),
    'ar': "في من على إلى عن مع أن إن كان كانت هذا هذه ذلك التي الذي الذين هو هي هم هن ما لا لم لن قد كل بعد قبل أو ثم حتى بين عند أي".split(),
}
SENT_START_COMMON = {'the', 'a', 'an', 'this', 'that', 'these', 'those', 'it', 'we', 'they', 'he', 'she', 'i',
                     'you', 'there', 'here', 'but', 'and', 'or', 'so', 'if', 'when', 'while', 'as', 'for', 'to',
                     'in', 'on', 'at', 'by', 'of', 'from', 'with', 'however', 'moreover', 'also', 'yet', 'still',
                     'thus', 'many', 'some', 'most', 'all', 'no', 'not', 'every', 'each', 'such', 'what', 'which',
                     'who', 'why', 'how', 'where', 'first', 'second', 'next', 'then', 'now', 'today'}
TOKEN = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*|[0-9]+")
CJK = re.compile('[぀-ヿ㐀-鿿가-힯]')


def sentences(text: str) -> list[str]:
    text = re.sub(r'```.*?```', ' ', text, flags=re.S)
    text = re.sub(r'`[^`\n]*`|https?://\S+', ' 0 ', text)
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r' \1 ', text)
    return [s.strip() for s in re.split(r'(?<=[.!?؟。])\s+|\n+', text) if s.strip()]


def stem(tok: str) -> str:
    t = tok.lower()
    if len(t) > 4 and t.endswith('ies'):
        return t[:-3] + 'y'
    if len(t) > 4 and t.endswith('s') and not t.endswith(('ss', 'us', 'is')):
        return t[:-1]
    return t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--text', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--min-count', type=int, default=2)
    ap.add_argument('--top', type=int, default=60, help='max terms (names and acronyms have their own caps)')
    ap.add_argument('--stopwords', help='extra stopwords file, one per line')
    a = ap.parse_args()
    p = Path(a.text)
    if not p.exists():
        print(f'file not found: {p}', file=sys.stderr)
        return 1
    text = p.read_text(encoding='utf-8')
    if len(CJK.findall(text)) > 0.2 * max(1, len(text)):
        print('CJK source: automatic extraction not supported; list terms manually.')
        return 0

    stop = set().union(*[set(v) for v in STOP.values()])
    if a.stopwords:
        stop |= {w.strip().lower() for w in Path(a.stopwords).read_text(encoding='utf-8').splitlines() if w.strip()}

    sents = sentences(text)
    toks_per_sent = [TOKEN.findall(s) for s in sents]

    # statistical stopwords: words present in a large share of sentences (long texts only)
    if len(sents) >= 40:
        df = Counter()
        for toks in toks_per_sent:
            df.update({t.lower() for t in toks})
        stop |= {w for w, c in df.items() if c / len(sents) >= 0.15 and len(w) < 9}

    # capitalisation statistics
    caps, total = Counter(), Counter()
    mid_caps = Counter()
    for toks in toks_per_sent:
        for i, t in enumerate(toks):
            low = t.lower()
            total[low] += 1
            if t[0].isupper() and not t.isupper():
                caps[low] += 1
                if i > 0:
                    mid_caps[low] += 1

    # proper nouns
    names: Counter = Counter()
    maybe: Counter = Counter()
    for toks in toks_per_sent:
        i = 0
        while i < len(toks):
            if toks[i][0].isupper() and not toks[i].isupper():
                j = i
                while j < len(toks) and toks[j][0].isupper() and not toks[j].isupper():
                    j += 1
                run = toks[i:j]
                if i == 0:
                    while run and run[0].lower() in SENT_START_COMMON:
                        run = run[1:]
                if len(run) >= 2:
                    names[' '.join(run)] += 1
                elif len(run) == 1:
                    low = run[0].lower()
                    if low not in stop and len(run[0]) > 1 and caps[low] / total[low] >= 0.6:
                        if i > 0 or mid_caps[low] > 0:
                            names[run[0]] += 1
                        elif len(run[0]) >= 3 and caps[low] == total[low]:
                            maybe[run[0]] += 1      # sentence-initial only: could be a name
                i = j
            else:
                i += 1

    # acronyms
    acr = Counter(m.group() for m in re.finditer(r'\b[A-Z][A-Z0-9]{1,9}\b', text)
                  if not re.fullmatch(r'[IVXLCDM]{1,4}', m.group()))

    # terms (1-3 grams within sentences)
    surf: dict[str, Counter] = defaultdict(Counter)
    cnt: Counter = Counter()
    for toks in toks_per_sent:
        low = [t.lower() for t in toks]
        for n in (1, 2, 3):
            for i in range(len(toks) - n + 1):
                g = low[i:i + n]
                if g[0] in stop or g[-1] in stop or any(x.isdigit() for x in g):
                    continue
                if n == 1 and len(g[0]) < 4:
                    continue
                key = ' '.join(stem(x) for x in g)
                cnt[key] += 1
                surf[key][' '.join(low[i:i + n])] += 1
    kept = {}
    for k, c in cnt.items():
        n = len(k.split())
        need = max(3, a.min_count) if n == 1 else a.min_count
        if c >= need:
            kept[k] = c
    # prune n-grams contained in a longer one with nearly the same count
    pruned = {}
    for k, c in kept.items():
        padded = f' {k} '
        if any(len(o.split()) > len(k.split()) and padded in f' {o} ' and oc >= 0.7 * c
               for o, oc in kept.items()):
            continue
        pruned[k] = c
    name_lows = {n.lower() for n in names}
    ranked = sorted(((k, c) for k, c in pruned.items()
                     if surf[k].most_common(1)[0][0] not in name_lows),
                    key=lambda kc: -kc[1] * (1 + 0.5 * (len(kc[0].split()) - 1)))[:a.top]

    rows = []
    for k, c in ranked:
        rows.append((surf[k].most_common(1)[0][0], f'n={c}; term'))
    for nm, c in names.most_common(40):
        if c >= a.min_count:
            rows.append((nm, f'n={c}; name'))
    for nm, c in maybe.most_common(15):
        if c >= a.min_count and nm not in names:
            rows.append((nm, f'n={c}; name? (sentence-initial only)'))
    for ac, c in acr.most_common(20):
        if c >= a.min_count:
            rows.append((ac, f'n={c}; acronym'))

    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source', 'target', 'status', 'forbidden', 'notes'])
        for src, note in rows:
            w.writerow([src, '', 'proposed', '', note])
    print(f'{len(rows)} candidates -> {out} (curate: keep recurring terms with competing equivalents, and all names)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
