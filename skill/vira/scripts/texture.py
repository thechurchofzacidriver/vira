#!/usr/bin/env python3
"""نبض متن: اندازه‌گیری بی‌بافتی و یک‌شکلی در متن فارسی.

کاربرد:  python3 scripts/texture.py <فایل.md|.html|.txt> [فایل دوم برای مقایسه]

این ابزار درست یا غلط بودن متن را نمی‌سنجد (کار lint.py است). فقط نشان می‌دهد
متن چقدر شبیه فهرست و فرم پرشده است: چند درصدش جمله‌ی کوتاه و تکه‌تکه است،
مثال و بازگفت چقدر دارد، و آیا بخش‌هایش را یک قالب ثابت ساخته است.
عددها هنجار «متن انسانی» نیستند؛ برای مقایسه‌ی پیش و پس از ویرایش‌اند.
فقط تکرارهای عینی (قالب، سطر یکسان، پایان یکسان) نشانه‌ی هشدار می‌گیرند.
"""
import html
import os
import re
import statistics as st
import sys
from collections import Counter

WORD = re.compile(r"[؀-ۿ‌]+")
STOP_START = {"و", "در", "که", "این", "آن", "از", "به", "با", "یک", "هر", "را", "اگر", "تا", "برای", "ما"}
EXAMPLE_TOKENS = {"مثلاً", "مثل", "مانند", "شبیه", "انگار", "گویی", "همچون"}
EXAMPLE_PHRASES = ["برای مثال", "برای نمونه", "تصور کنید", "فرض کنید", "را در نظر بگیرید", "مثال زیر"]
RESTATE_PHRASES = ["یعنی", "به عبارت دیگر", "به بیان دیگر", "به زبان ساده", "به‌عبارتی", "منظور این است", "به‌طور خلاصه"]


def load(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    if path.endswith((".html", ".htm")):
        text = re.sub(r"(?is)<(style|script|svg)[^>]*>.*?</\1>", " ", text)
        text = re.sub(r"(?i)<br\s*/?>", "\n", text)
        text = re.sub(r"(?i)</(p|div|li|h\d|section|tr|blockquote|figcaption|article)>", "\n", text)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
    else:
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    return [ln for ln in lines if ln]


def words(s):
    return WORD.findall(s)


def tail(w):
    w = w.replace("‌", "").strip("«»\"'()[]:،؛.!؟*")
    return w


def analyse(path):
    lines = load(path)
    body = [ln for ln in lines if not ln.startswith("#")]
    wc_line = [len(words(ln)) for ln in body]
    total = sum(wc_line)
    if total < 50:
        return None
    is_list = [ln.startswith(("- ", "* ", "|")) or re.match(r"^[0-9۰-۹]+[.)]\s", ln) is not None for ln in body]

    prose_w = sum(n for n, ls in zip(wc_line, is_list) if n >= 40 and not ls)
    frag_w = sum(n for n, ls in zip(wc_line, is_list) if n <= 12 or ls)
    frag_lines = sum(1 for n, ls in zip(wc_line, is_list) if n <= 12 or ls)

    sents = []
    for ln, ls in zip(body, is_list):
        for s in re.split(r"(?<=[.؟!؛])\s+", ln):
            if len(words(s)) >= 3:
                sents.append(s)
    sl = [len(words(s)) for s in sents] or [0]
    mean = st.mean(sl)
    cv = (st.pstdev(sl) / mean) if mean else 0

    allw = words(" ".join(body))
    toks = [tail(w) for w in allw]
    text = " ".join(body)
    k = total / 1000
    example = sum(1 for t in toks if t in EXAMPLE_TOKENS) + sum(text.count(p) for p in EXAMPLE_PHRASES)
    restate = sum(len(re.findall(r"(?<![؀-ۿ‌])" + re.escape(p), text)) for p in RESTATE_PHRASES)
    questions = text.count("؟")

    # تکرار آغاز میان بندها (نشانه‌ی قالب ثابت)
    openers = Counter(" ".join(words(ln)[:2]) for ln, n in zip(body, wc_line) if n >= 8)
    rep_open = [(o, c) for o, c in openers.most_common(5) if c >= 5]
    same_lines = Counter(ln for ln, n in zip(body, wc_line) if n >= 4)
    rep_lines = [(ln, c) for ln, c in same_lines.most_common(5) if c >= 3]
    # «است» و «می‌شود» پایان طبیعی بسیاری از جمله‌هایند و نشانه‌ی یک‌نواختی نیستند
    common_ends = {"است", "میشود", "شود", "نیست", "بود", "هستند"}
    enders = Counter(words(s)[-1].strip("«»") for s in sents if words(s) and tail(words(s)[-1]) not in common_ends)
    top_end, top_end_c = enders.most_common(1)[0] if enders else ("", 0)
    end_share = top_end_c / len(sents) if sents else 0

    # پیش‌نمای آرایه‌ها
    anaphora = 0
    for ln in body:
        firsts = [(words(s) or [""])[0] for s in re.split(r"(?<=[.؟!؛])\s+", ln)]
        run = 1
        for a, b in zip(firsts, firsts[1:]):
            if a and a == b and a not in STOP_START and len(a) > 1:
                run += 1
            else:
                if run >= 2:
                    anaphora += 1
                run = 1
        if run >= 2:
            anaphora += 1
    saj = 0
    for s in sents:
        cl = [c for c in re.split(r"[،؛:]\s*", s) if len(words(c)) >= 3]
        for a, b in zip(cl, cl[1:]):
            wa, wb = tail(words(a)[-1]), tail(words(b)[-1])
            if wa != wb and len(wa) >= 4 and len(wb) >= 4 and wa[-3:] == wb[-3:] and wa[-2:] not in ("ها", "ان", "ات"):
                saj += 1

    win = 250
    mt = [len(set(toks[i:i + win])) / win for i in range(0, len(toks) - win + 1, win)]
    return {
        "واژه": total,
        "بند و سطر": len(body),
        "سهم واژه در بندهای نثری (۴۰ واژه به بالا)": prose_w / total,
        "سهم واژه در سطرهای کوتاه یا فهرستی (۱۲ واژه و کمتر)": frag_w / total,
        "سهم سطرهای کوتاه یا فهرستی": frag_lines / len(body),
        "میانگین طول جمله": mean,
        "ضریب تنوع طول جمله (انحراف معیار ÷ میانگین)": cv,
        "مثال و تشبیه در هر ۱۰۰۰ واژه": example / k,
        "بازگفت («یعنی»، «به عبارت دیگر») در هر ۱۰۰۰ واژه": restate / k,
        "پرسش در هر ۱۰۰۰ واژه": questions / k,
        "تکرار آغاز جمله‌ها (نشانه‌ی خطابه) در هر ۱۰۰۰ واژه": anaphora / k,
        "هم‌پایانی بندهای مجاور (نشانه‌ی سجع) در هر ۱۰۰۰ واژه": saj / k,
        "تنوع واژگان (میانگین در پنجره‌های ۲۵۰ واژه‌ای)": (sum(mt) / len(mt)) if mt else float("nan"),
        "_rep_open": rep_open,
        "_rep_lines": rep_lines,
        "_end": (top_end, top_end_c, end_share),
    }


def fmt(key, v):
    if key.startswith(("سهم", "تنوع", "ضریب")):
        return f"{v:.0%}" if key.startswith("سهم") else f"{v:.2f}"
    if key in ("واژه", "بند و سطر"):
        return f"{int(v)}"
    return f"{v:.1f}"


def main(paths):
    results = []
    for p in paths:
        r = analyse(p)
        if r is None:
            print(f"{p}: متن برای اندازه‌گیری خیلی کوتاه است (کمتر از ۵۰ واژه).")
            return 2
        results.append(r)
    keys = [k for k in results[0] if not k.startswith("_")]
    print("نبض متن" + ("" if len(paths) == 1 else " (مقایسه)"))
    print("-" * 60)
    for k in keys:
        print(f"{k}: " + "  |  ".join(fmt(k, r[k]) for r in results))
    print("-" * 60)
    flags = 0
    for p, r in zip([os.path.basename(x) for x in paths], results):
        for o, c in r["_rep_open"]:
            flags += 1
            print(f"هشدار [{p}]: «{o} …» آغاز {c} بند است؛ قالب ثابت؟ بندها را با هم نسنج و جدا بساز.")
        for ln, c in r["_rep_lines"]:
            flags += 1
            print(f"هشدار [{p}]: یک سطر عینی {c} بار تکرار شده ← «{ln[:50]}»")
        w, c, share = r["_end"]
        if c >= 5 and share >= 0.10:
            flags += 1
            print(f"هشدار [{p}]: {share:.0%} جمله‌ها با «{w}» تمام شده‌اند؛ فعل پایان را متنوع کن.")
    if not flags:
        print("هشدار قطعی‌ای نیست. عددها را با نسخه‌ی پیش از ویرایش مقایسه کن.")
    print("یادآوری: عددها هنجار «متن انسانی» نیستند؛ فقط برای مقایسه‌ی پیش و پس‌اند.")
    return 1 if flags else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
