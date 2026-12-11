#!/usr/bin/env python3
"""term-consistency-check.py: glossary adherence in a Persian translation (stdlib only).

Reports, compactly (only problems):
  * FORBIDDEN equivalents found in the text (including deprecated targets of the same source)
  * UNTRANSLATED source terms still present in Latin script outside parentheses
  * UNUSED locked terms (never found: possible omission or paraphrase)
  * optional: first occurrence not followed by «(source)»  (--first-use)
  * optional: near-miss variants of a locked target       (--similar)

Matching is word-aware, tolerant of ZWNJ/space differences inside a term and of
Persian suffixes (ها، های، ی، ای، ان، تر...), so «قالب» does not fire inside
«قالب‌بندی». Glossary columns: source,target,status,forbidden,notes
(status: locked | proposed | deprecated; empty = locked; forbidden separated by ';').

Usage:
    python3 term-consistency-check.py --glossary glossary.csv --text out.md \
        [--report report.md] [--first-use] [--similar] [--verbose]
"""
from __future__ import annotations

import argparse
import csv
import difflib
import re
import sys
from pathlib import Path

ZW = '‌'
SUFFIX = rf'(?:{ZW}?(?:ها|های|هایی|ی|ای|ان|ات|ترین|تر|م|ت|ش|مان|تان|شان))?'


def norm(s: str) -> str:
    s = s.replace('ك', 'ک').replace('ي', 'ی').replace('ى', 'ی').replace('ة', 'ه')
    return re.sub('[ً-ْ]', '', s)


def term_re(term: str) -> re.Pattern:
    parts = [p for p in re.split(rf'[\s{ZW}]+', norm(term).strip()) if p]
    core = rf'[\s{ZW}]*'.join(re.escape(p) for p in parts)
    return re.compile(rf'(?<![\w{ZW}]){core}{SUFFIX}(?![\w{ZW}])')


def ctx(text: str, m: re.Match, w: int = 35) -> str:
    return text[max(0, m.start() - w):m.end() + w].replace('\n', ' ')


def load(path: Path) -> list[dict]:
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--glossary', required=True)
    ap.add_argument('--text', required=True)
    ap.add_argument('--report')
    ap.add_argument('--first-use', action='store_true')
    ap.add_argument('--similar', action='store_true')
    ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()
    for f in (a.glossary, a.text):
        if not Path(f).exists():
            print(f'file not found: {f}', file=sys.stderr)
            return 2
    rows = load(Path(a.glossary))
    text = norm(Path(a.text).read_text(encoding='utf-8'))

    deprecated: dict[str, list[str]] = {}
    active, skipped = [], 0
    for r in rows:
        src, tgt = (r.get('source') or '').strip(), (r.get('target') or '').strip()
        st = (r.get('status') or 'locked').strip().lower()
        if not src or not tgt:
            skipped += 1
            continue
        if st == 'deprecated':
            deprecated.setdefault(src, []).append(tgt)
        else:
            active.append((src, tgt, st, [x.strip() for x in (r.get('forbidden') or '').split(';') if x.strip()]))

    forbidden_hits, leftovers, unused, first_bad, similar = [], [], [], [], []
    usage = []
    tokens = set(re.findall(r'\w+', text)) if a.similar else set()
    for src, tgt, st, forb in active:
        tre = term_re(tgt)
        n = len(tre.findall(text))
        usage.append((src, tgt, st, n))
        if n == 0:
            unused.append(f'{src}→{tgt}')
        for fb in forb + deprecated.get(src, []):
            ms = list(term_re(fb).finditer(text))
            if ms:
                forbidden_hits.append((src, tgt, fb, len(ms), [ctx(text, m) for m in ms[:3]]))
        if re.search('[A-Za-z]', src) and len(src) >= 3 and not re.search('[A-Za-z]', tgt):
            lat = re.compile(rf'(?<![A-Za-z]){re.escape(src)}(?:s|es)?(?![A-Za-z])', re.I)
            bad = [m for m in lat.finditer(text) if not re.search(r'\(\s*$', text[max(0, m.start() - 4):m.start()])]
            if bad:
                leftovers.append((src, tgt, len(bad), [ctx(text, m) for m in bad[:3]]))
        if a.first_use and n:
            m = tre.search(text)
            if m and not re.match(r'\s*\(\s*[^)]*' + re.escape(src.split()[0]), text[m.end():m.end() + 80], re.I):
                first_bad.append(f'{tgt} ({src})')
        if a.similar and len(tgt) >= 5:
            base = norm(tgt).replace(ZW, '')
            for tok in tokens:
                t = tok.replace(ZW, '')
                if t == base or abs(len(t) - len(base)) > 2 or t[:2] != base[:2] or base in t or t in base:
                    continue
                sm = difflib.SequenceMatcher(None, t, base)
                if sm.real_quick_ratio() >= 0.88 and sm.quick_ratio() >= 0.88 and sm.ratio() >= 0.88:
                    similar.append(f'{tok} ~ {tgt}')

    out = [f'term-consistency-check: {len(active)} entries ({skipped} incomplete rows skipped)']
    if forbidden_hits:
        out.append('FORBIDDEN equivalents in text (fix to the locked term):')
        for src, tgt, fb, c, cs in forbidden_hits:
            out.append(f'  «{fb}» ×{c} (should be «{tgt}» for {src}); e.g. …{cs[0]}…')
    if leftovers:
        out.append('UNTRANSLATED source terms (Latin outside parentheses):')
        for src, tgt, c, cs in leftovers:
            out.append(f'  {src} ×{c} (→ «{tgt}»); e.g. …{cs[0]}…')
    if first_bad:
        out.append('FIRST USE lacks «(original)»: ' + ', '.join(first_bad))
    if unused:
        out.append('UNUSED entries (check for omission or paraphrase): ' + ', '.join(unused))
    if similar:
        out.append('NEAR-MISS tokens (review): ' + ', '.join(sorted(set(similar))[:30]))
    if a.verbose:
        out.append('USAGE: ' + '; '.join(f'{t}×{n}' for _, t, _, n in usage))
    if not (forbidden_hits or leftovers or first_bad):
        out.append('no forbidden or untranslated terms')
    rep = '\n'.join(out)
    print(rep)
    if a.report:
        Path(a.report).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report).write_text(rep + '\n', encoding='utf-8')
    return 1 if (forbidden_hits or leftovers) else 0


if __name__ == '__main__':
    sys.exit(main())
