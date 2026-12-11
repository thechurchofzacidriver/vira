#!/usr/bin/env python3
"""fa-lint.py: deterministic checks for Persian text / Markdown (stdlib only).

Usage:
    python3 fa-lint.py FILE [--fix] [--fix-digits] [--no-style] [--max-examples 3]

--fix         apply only safe repairs in place (Arabic letters, Arabic-Indic digits,
              Latin punctuation after Persian, spaces around punctuation, double
              spaces, ZWNJ errors, detached ها/می/ی, straight/curly quotes around
              Persian text, thousands separators). Run it on a working copy.
--fix-digits  also convert Latin digits in Persian prose to Persian digits
              (skips code, URLs, and numbers next to Latin words).
--no-style    skip calque / sentence-length / connector warnings.

Code blocks, inline code, URLs, HTML tags, link targets and front matter are
never checked or changed. Exit status 1 if ERRORS remain.
"""
from __future__ import annotations

import argparse
import re
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

ZW = '‌'
FILL = ''
P = '[ء-غف-يپچژکگھۀی]'
FA_DIGITS = '۰۱۲۳۴۵۶۷۸۹'
AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'

PROTECT = re.compile(
    r'(?P<fm>\A---\n.*?\n---\n)'
    r'|(?P<fence>^(?:```|~~~).*?^(?:```|~~~)[ \t]*$)'
    r'|(?P<math>\$\$.*?\$\$)'
    r'|(?P<code>`[^`\n]+`)'
    r'|(?P<tag><[^>\n]+>)'
    r'|(?P<url>(?:https?://|www\.)[^\s)>\]]+)'
    r'|(?P<target>\]\([^)\n]*\))'
    r'|(?P<mail>[\w.+-]+@[\w-]+\.[\w.-]+)',
    re.S | re.M,
)


def split_segments(text: str) -> list[tuple[bool, str]]:
    out, pos = [], 0
    for m in PROTECT.finditer(text):
        if m.start() > pos:
            out.append((False, text[pos:m.start()]))
        out.append((True, m.group()))
        pos = m.end()
    if pos < len(text):
        out.append((False, text[pos:]))
    return out


def mask(text: str) -> str:
    return ''.join(re.sub(r'[^\n]', FILL, s) if prot else s
                   for prot, s in split_segments(text))


# ----------------------------------------------------------------- fixes
HARAKAT = re.compile('[ً-ْ]')


def fix_arabic_letters(s: str) -> tuple[str, int]:
    table = str.maketrans({'ي': 'ی', 'ك': 'ک', 'ى': 'ی'})
    n, lines = 0, s.split('\n')
    for i, line in enumerate(lines):
        if len(HARAKAT.findall(line)) >= 2:      # likely Arabic quotation: leave
            continue
        new = line.translate(table)
        n += sum(1 for a, b in zip(line, new) if a != b)
        lines[i] = new
    return '\n'.join(lines), n


def sub(pattern, repl, s, flags=0):
    return re.subn(pattern, repl, s, flags=flags)


def fix_ar_digits(s):
    n = sum(s.count(c) for c in AR_DIGITS)
    return s.translate(str.maketrans(AR_DIGITS, FA_DIGITS)), n


def fix_latin_punct(s):
    total = 0
    for pat, rep in ((f'(?<={P}),', '،'), (f'(?<={P});', '؛'), (f'(?<={P})\\?', '؟')):
        s, n = sub(pat, rep, s)
        total += n
    return s, total


def fix_space_punct(s):
    s, a = sub(r'[ \t‌]+(?=[،؛؟])', '', s)
    s, b = sub(f'(?<={P})[ \t]+(?=[!:]|\\.(?![.0-9]))', '', s)
    s, c = sub(f'([،؛؟])(?=[A-Za-z]|{P})', r'\1 ', s)
    return s, a + b + c


def fix_double_space(s):
    out, n = [], 0
    for line in s.split('\n'):
        if line.lstrip().startswith('|'):
            out.append(line)
            continue
        new, k = re.subn(r'(?<=\S) {2,}(?=\S)', ' ', line)
        n += k
        out.append(new)
    return '\n'.join(out), n


JOINERS = r'(?:و|را|که|از|به|در|با|تا|یا|هم|است)'


def fix_halfspace(s):
    total = 0
    s, n = sub(f'(?<={P}) (ها|های|هایی)(?!{P})', ZW + r'\1', s); total += n
    s, n = sub(f'(?<![\\w{ZW}])(ن?می) (?!{JOINERS}(?!{P}))(?={P})', r'\1' + ZW, s); total += n
    s, n = sub(r'(?<=ه) ی(?=[\s،؛؟.!:)»\]]|$)', ZW + 'ی', s, re.M); total += n
    return s, total


def fix_bad_zwnj(s):
    total = 0
    for pat, rep, fl in (
        (rf'{ZW}+(?=[\s،؛؟.!:)»\]]|$)', '', re.M),
        (rf'(?<=[\s(«\[]){ZW}+', '', 0),
        (rf'^{ZW}+', '', re.M),
        (rf'{ZW}{{2,}}', ZW, 0),
        (rf'(?<=[A-Za-z0-9]){ZW}|{ZW}(?=[A-Za-z0-9])', '', 0),
    ):
        s, n = sub(pat, rep, s, fl)
        total += n
    return s, total


def fix_quotes(s):
    total = 0
    s, n = sub(f'"([^"\\n]*?{P}[^"\\n]*?)"', r'«\1»', s); total += n
    s, n = sub(f'“([^”\\n]*?{P}[^”\\n]*?)”', r'«\1»', s); total += n
    return s, total


def fix_thousands(s):
    pat = re.compile(r'(?<![۰-۹,])([۰-۹]{1,3})((?:,[۰-۹]{3})+)(?![۰-۹])')
    return pat.subn(lambda m: m.group(1) + m.group(2).replace(',', '٬'), s)


def fix_latin_digits(s):
    """Latin digits -> Persian, only when not touching Latin words/identifiers."""
    def conv(m):
        a, b = m.start(), m.end()
        before = s[max(0, a - 12):a]
        after = s[b:b + 12]
        if re.search(r'[A-Za-z_]\W{0,2}$', before) or re.match(r'\W{0,2}[A-Za-z_]', after):
            return m.group()
        tok = m.group()
        if re.fullmatch(r'[0-9]{1,3}(,[0-9]{3})+', tok):
            tok = tok.replace(',', '٬')
        elif re.fullmatch(r'[0-9]+\.[0-9]+', tok):
            tok = tok.replace('.', '٫')
        return tok.translate(str.maketrans('0123456789', FA_DIGITS))
    n = 0
    def counted(m):
        nonlocal n
        r = conv(m)
        n += r != m.group()
        return r
    out = re.sub(r'(?<![\w/@#.-])[0-9]+(?:[.,][0-9]+)*(?![\w/-])', counted, s)
    return out, n


SAFE_FIXES = [
    ('arabic-letters', fix_arabic_letters), ('arabic-indic-digits', fix_ar_digits),
    ('latin-punctuation', fix_latin_punct), ('punctuation-spacing', fix_space_punct),
    ('double-space', fix_double_space), ('half-space', fix_halfspace),
    ('zwnj-misplaced', fix_bad_zwnj), ('quotes', fix_quotes),
    ('thousands-separator', fix_thousands),
]


def apply_fixes(text: str, digits: bool) -> tuple[str, Counter]:
    fixes = SAFE_FIXES + ([('latin-digits', fix_latin_digits)] if digits else [])
    done: Counter = Counter()
    parts = []
    for prot, seg in split_segments(text):
        if not prot:
            for name, fn in fixes:
                seg, n = fn(seg)
                done[name] += n
        parts.append(seg)
    return ''.join(parts), done


# --------------------------------------------------------------- detection
ERROR_RULES = [
    ('arabic-letters', 'Arabic ك/ي/ى instead of Persian ک/ی', '[يكى]'),
    ('arabic-indic-digits', 'Arabic-Indic digits (٠-٩)', '[٠-٩]'),
    ('latin-punctuation', 'Latin , ; ? after Persian text', f'(?<={P})[,;?]'),
    ('punctuation-spacing', 'space before/missing space after Persian punctuation',
     rf'[ \t{ZW}]+[،؛؟]|(?<={P})[ \t]+(?:[!:]|\.(?![.0-9]))|[،؛؟](?=[A-Za-z]|{P})'),
    ('half-space', 'detached ها/می/ی (needs ZWNJ)',
     rf'(?<={P}) (?:ها|های|هایی)(?!{P})|(?<![\w{ZW}])ن?می (?!{JOINERS}(?!{P}))(?={P})'
     r'|(?<=ه) ی(?=[\s،؛؟.!:)»\]]|$)'),
    ('zwnj-misplaced', 'ZWNJ next to space/punctuation/Latin, or doubled',
     rf'{ZW}(?=[\s،؛؟.!:)»\]])|(?<=[\s(«\[]){ZW}|{ZW}{{2,}}|(?<=[A-Za-z0-9]){ZW}|{ZW}(?=[A-Za-z0-9])'),
    ('quotes', 'straight/curly quotes around Persian (use «»)',
     f'"[^"\\n]*?{P}[^"\\n]*?"|“[^”\\n]*?{P}[^”\\n]*?”'),
    ('thousands-separator', 'Latin comma as thousands separator in Persian digits',
     r'(?<![۰-۹,])[۰-۹]{1,3}(?:,[۰-۹]{3})+(?![۰-۹])'),
    ('leftover-marker', 'working marker left in text',
     r'⟦[^⟧\n]*⟧?|⟧|\[\?\]|\[G\]|\[S\]|\[C\]|\bTODO\b'),
]
DOUBLE = re.compile(r'(?<=\S) {2,}(?=\S)')

CALQUES = [
    (r'نقش\s+(?:\S+\s+)?ایفا', 'نقش ایفا کردن → فعل مستقیم / نقش داشتن'),
    (rf'مورد\s+\S+(?:\s+\S+)?\s+قرار\s+(?:می[\s{ZW}]?گیر|گرفت|داد|می[\s{ZW}]?دهد|دارد|گیرد)', 'مورد … قرار گرفتن → فعل مستقیم'),
    (r'توسط', 'توسط (عامل) → جملهٔ معلوم'),
    (r'در\s+رابطه\s+با|در\s+خصوص|پیرامون|راجع\s+به', '→ درباره'),
    (r'در\s+راستای|به\s+منظور', '→ برای'),
    (r'لازم\s+به\s+ذکر|شایان\s+ذکر|قابل\s+ذکر', 'حذف'),
    (r'حائز\s+(?:\S+\s+)?اهمیت|از\s+اهمیت\s+برخوردار', '→ مهم است'),
    (rf'می[\s{ZW}]?باشد|می[\s{ZW}]?باشند|می[\s{ZW}]?باشیم', 'می‌باشد → است'),
    (rf'(?<![\w{ZW}])(?:گردید|گردند|گردد)(?![\w{ZW}])', 'گردید → شد'),
    (rf'صورت\s+(?:می[\s{ZW}]?گیرد|می[\s{ZW}]?گیرند|گرفت|می[\s{ZW}]?پذیرد)', 'صورت گرفتن → فعل مستقیم'),
    (rf'به\s+عمل\s+(?:می[\s{ZW}]?آید|آمد|آورد)|انجام\s+می[\s{ZW}]?پذیرد', '→ انجام می‌شود'),
    (r'اقدام\s+به|مبادرت|مدنظر\s+قرار', '→ فعل مستقیم / در نظر گرفتن'),
    (r'در\s+بستر', 'در بستر → در'),
    (r'تأکید\s+روی|علاقه\s+نسبت\s+به', '→ تأکید بر / علاقه به'),
    (r'برخوردار\s+است|بهره[\s‌]?مند\s+است', '→ دارد'),
    (r'به\s+این\s+دلیل\s+که|با\s+توجه\s+به\s+اینکه|با\s+توجه\s+به\s+این[\s‌]?که', '→ چون'),
]
SENT_OPENERS = re.compile(r'(?:^|(?<=[.!؟?؛]\s)|(?<=\n))\s*(همچنین|علاوه\s+بر\s+این|در\s+واقع|در\s+نتیجه|به\s+طور\s+کلی|به‌طور\s+کلی)')

VARIANTS = [
    ('به‌عنوان', ['به‌عنوان', 'به عنوان']), ('به‌طور', ['به‌طور', 'به طور']),
    ('به‌ویژه', ['به‌ویژه', 'به ویژه']), ('همچنین', ['همچنین', 'هم‌چنین', 'هم چنین']),
    ('اینکه', ['اینکه', 'این‌که']), ('آنکه', ['آنکه', 'آن‌که']),
    ('پایین', ['پایین', 'پائین']), ('مسئله', ['مسئله', 'مسأله']),
    ('ezafe ه', [f'ه{ZW}ی(?=\\s)', 'هٔ|ۀ']),
]


def line_index(text: str):
    starts = [0] + [m.end() for m in re.finditer('\n', text)]
    return lambda pos: bisect_right(starts, pos)


def find(rule_pattern: str, masked: str, flags=0):
    return list(re.finditer(rule_pattern, masked, flags))


def show(ctx: str) -> str:
    return ctx.replace('\n', ' ').replace(FILL, '·')


def report(path: str, text: str, style: bool, max_ex: int, fixed: Counter | None) -> int:
    masked = mask(text)
    ln = line_index(text)
    out: list[str] = []
    errors = 0

    words = re.findall(rf'[^\s{ZW}.,،؛؟!?:;«»()\[\]"…—-]+', masked)
    out.append(f'fa-lint: {path}: {len(words)} words')
    if fixed is not None and sum(fixed.values()):
        out.append('fixed: ' + ', '.join(f'{k}×{v}' for k, v in fixed.items() if v))

    err_lines = []
    for name, desc, pat in ERROR_RULES:
        ms = find(pat, masked, re.M)
        if name == 'punctuation-spacing' or name == 'half-space':
            pass
        if not ms:
            continue
        errors += len(ms)
        lines = sorted({ln(m.start()) for m in ms})
        ex = '; '.join(f'«{show(text[max(0, m.start() - 12):m.end() + 12])}»' for m in ms[:max_ex])
        err_lines.append(f'  [{name}] {len(ms)}× {desc} — lines {", ".join(map(str, lines[:8]))}\n      e.g. {ex}')
    dbl = [m for line in masked.split('\n') if not line.lstrip().startswith('|') for m in DOUBLE.finditer(line)]
    if dbl:
        errors += len(dbl)
        err_lines.append(f'  [double-space] {len(dbl)}× repeated spaces inside lines')
    if err_lines:
        out.append('ERRORS (fix before delivery; most are fixed by --fix):')
        out += err_lines

    digits = [m for m in re.finditer(r'(?<![\w/@#.-])[0-9]+(?:[.,][0-9]+)*(?![\w/-])', masked)
              if len(re.findall(P, masked[max(0, masked.rfind('\n', 0, m.start())):masked.find('\n', m.end()) if masked.find('\n', m.end()) != -1 else len(masked)])) >= 3]
    if digits:
        out.append(f'NOTE: {len(digits)} Latin-digit number(s) in Persian lines (keep only in code/IDs; '
                   f'use --fix-digits): lines {", ".join(map(str, sorted({ln(m.start()) for m in digits})[:8]))}')

    warns: list[str] = []
    if style:
        for pat, hint in CALQUES:
            ms = find(pat, masked)
            if ms:
                ex = '; '.join(f'«{show(text[max(0, m.start() - 15):m.end() + 15])}»' for m in ms[:max_ex])
                warns.append(f'  [calque] {len(ms)}× {hint} — lines {", ".join(str(l) for l in sorted({ln(m.start()) for m in ms})[:6])}\n      e.g. {ex}')
        det = find(rf'(?<={P}{{3}}) (?:تر|ترین)(?![\w{ZW}])', masked)
        if det:
            warns.append(f'  [comparative] {len(det)}× possible detached تر/ترین (needs ZWNJ unless «تر» means wet) — lines '
                         + ', '.join(str(l) for l in sorted({ln(m.start()) for m in det})[:6]))
        ops = SENT_OPENERS.findall(masked)
        if len(ops) >= 3:
            warns.append(f'  [connectors] {len(ops)} sentences open with همچنین/در واقع/در نتیجه… (vary or delete)')
        paras = [p for p in re.split(r'\n\s*\n', masked) if not p.lstrip().startswith(('#', '|', '```'))]
        long_s, che = [], []
        for p in paras:
            for sent in re.split(r'(?<=[.!؟?؛])\s+|\n', p):
                w = re.findall(rf'[^\s{ZW}.,،؛؟!?:;«»()\[\]"…—-]+', sent)
                if len(w) > 45:
                    long_s.append((len(w), sent.strip()))
                if len(re.findall(rf'(?<![\w{ZW}])که(?![\w{ZW}])', sent)) >= 3:
                    che.append(sent.strip())
        if long_s:
            warns.append(f'  [long-sentence] {len(long_s)} sentence(s) over 45 words, longest {max(l for l, _ in long_s)}: '
                         f'«{show(long_s[0][1][:70])}…»')
        if che:
            warns.append(f'  [che-chain] {len(che)} sentence(s) with 3+ «که»: «{show(che[0][:70])}…»')
        if re.search(rf'(?<![\w{ZW}])تو(?![\w{ZW}])', masked) and re.search(rf'(?<![\w{ZW}])شما(?![\w{ZW}])', masked):
            warns.append('  [address] both «تو» and «شما» appear — check address consistency')
        if re.search(rf'(?<![\w{ZW}])وی(?![\w{ZW}])', masked) and re.search(rf'(?<![\w{ZW}])او(?![\w{ZW}])', masked):
            warns.append('  [pronoun] both «وی» and «او» appear — check third-person consistency')
    if warns:
        out.append('WARNINGS (judge in Round B):')
        out += warns

    cons = []
    for label, forms in VARIANTS:
        counts = [(f, len(re.findall(f if '(' in f or '|' in f else re.escape(f), masked))) for f in forms]
        present = [(f, c) for f, c in counts if c]
        if len(present) > 1:
            cons.append(f'  {label}: ' + ' / '.join(f'{f.replace("(?=\\s)", "")}×{c}' for f, c in present) + ' → pick one')
    pct_sym = len(re.findall(r'[۰-۹0-9]\s?٪', masked))
    pct_word = len(re.findall(r'درصد', masked))
    if pct_sym and pct_word:
        cons.append(f'  percent: ٪×{pct_sym} / «درصد»×{pct_word} → pick one (prose: درصد; tables: ٪)')
    dots, ell = len(re.findall(r'\.{3}', masked)), masked.count('…')
    if dots and ell:
        cons.append(f'  ellipsis: ...×{dots} / …×{ell} → pick one')
    if cons:
        out.append('CONSISTENCY:')
        out += cons

    print('\n'.join(out))
    if not err_lines and not warns and not cons:
        print('clean')
    return 1 if errors else 0


def main() -> int:
    ap = argparse.ArgumentParser(description='Persian text linter')
    ap.add_argument('file')
    ap.add_argument('--fix', action='store_true')
    ap.add_argument('--fix-digits', action='store_true')
    ap.add_argument('--no-style', action='store_true')
    ap.add_argument('--max-examples', type=int, default=3)
    a = ap.parse_args()
    path = Path(a.file)
    if not path.exists():
        print(f'file not found: {path}', file=sys.stderr)
        return 2
    text = path.read_text(encoding='utf-8')
    fixed = None
    if a.fix or a.fix_digits:
        text2, fixed = apply_fixes(text, a.fix_digits)
        if text2 != text:
            path.write_text(text2, encoding='utf-8')
        text = text2
    return report(str(path), text, not a.no_style, a.max_examples, fixed)


if __name__ == '__main__':
    sys.exit(main())
