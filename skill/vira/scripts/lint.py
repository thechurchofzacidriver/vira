#!/usr/bin/env python3
"""بررسی خودکار زبان فارسی، پیش از هر تحویل (حتی پیش‌نویس).

کاربرد:  python3 scripts/lint.py <فایل.md|.html|.txt> [فایل‌های دیگر]

نشانه‌های قطعی و احتمالی را گزارش می‌کند. هر مورد یا اصلاح می‌شود یا با
دلیل کنار گذاشته می‌شود. این ابزار جای خواندن جمله‌به‌جمله را نمی‌گیرد.
"""
import re
import sys
import html

BANNED = ["می‌باشد", "میباشد", "نمودن", "نموده", "نماید", "گردید", "گردیده",
          "در راستای", "لازم به ذکر است", "مذکور", "لذا", "به عنوان یک"]
# پایان‌هایی که پس از آن‌ها نقطه یعنی جمله‌ی ناقص
MACHINE = ["نه‌تنها", "در دنیای امروز", "نقش کلیدی", "کلید موفقیت", "سفر یادگیری",
           "تحقیقات نشان می‌دهد", "مطالعات نشان می‌دهد", "بسیاری از برندها"]
# نویسه‌های قالب‌بندی نامرئی به‌جز نیم‌فاصله (U+200C) که درست و لازم است
INVISIBLE = re.compile("[​‍‎‏⁠-⁤﻿­‪-‮⁦-⁩\U000E0000-\U000E007F]")
SOCIAL_MACHINE = ["تو این ویدیو می‌خوام", "تا آخر ویدیو", "فالو یادت نره", "لایک یادت نره",
                  "تگ کن کسی رو که", "الگوریتم عاشق", "این فقط یه"]
DANGLING = {"را", "که", "و", "به", "از", "با", "در", "برای", "تا", "یا", "اما"}
VERB_WORDS = {"است", "نیست", "هست", "بود", "شد", "شود", "کرد", "کند", "دارد",
              "ندارد", "باشد", "نباشد", "هستند", "بودند", "شدند", "کنند", "دارند",
              "می‌شه", "نمی‌شه", "میاد", "داره", "نداره", "بکن", "بکنید", "کن", "کنید",
              "بنویس", "بنویسید", "ببین", "ببینید", "بگو", "بگویید", "بخوان", "بخوانید",
              "بساز", "بسازید", "دار", "دارید", "برو", "بروید", "بده", "بدهید", "بپرس",
              "بپرسید", "نکن", "نکنید", "بگذار", "بگذارید", "کنار", "بیاور", "بیاورید", "باش", "باشید"}
VERB_SUFFIX = re.compile(r"(است|اند|ایم|اید|ام|‌ای|ه‌ست|ست)$")
VERB_PREFIX = re.compile(r"^(ن?می‌|ن?می|نه?)")
PAST_FORM = re.compile(r"^(ب|ن)?\S{1,}(د|ت)(م|ی|یم|ید|ند)?$")


# حکم ۶ (D-23): ساخت «X، نه فقط Y» ترجمه‌نماست
NOT_ONLY = re.compile(r"(?<![\u0600-\u06FF\u200c])(?:نه\s+فقط|نه‌تنها)|فقط\s+[^.؟!؛]{0,30}\s(?:نمی‌|نمی)\S+[^.؟!؛]{0,5}[،؛]\s*(?:بلکه|که)")
# حکم ۶ (D-78): بند فعل‌دار که با «نه» شروع شود، «نه این‌که» می‌خواهد
NEH_CLAUSE = re.compile(r"(?:^|[.؟!؛:]\s*|،\s*)نه\s+(?!این‌که|اینکه|فقط|تنها|هیچ)([^.؟!؛،:(]+)")


def neh_clause(c):
    out = []
    for m in NEH_CLAUSE.finditer(c):
        toks = m.group(1).split()
        if len(toks) < 3 or "را" not in toks:
            continue
        last = toks[-1].strip("«»\"')")
        if last in VERB_WORDS or VERB_PREFIX.match(last) and len(last) > 3 or re.search(r"(?:یم|ید|ند)$", last) and len(last) >= 4:
            out.append("هشدار: بند فعل‌دار با «نه» شروع شده؛ بنویس «نه این‌که …» (حکم ۶، D-78) ← «نه " + " ".join(toks[:5]) + "»")
    return out


# حکم ۶ (D-23): بند پیرو با فاعل دیگر + بند پایه با شناسه‌ی دوم‌شخص بی‌ضمیر
SUB_CLAUSE = re.compile(r"^(?P<sub>(?:روزی|وقتی|هنگامی|زمانی|اگر|تا\s+وقتی|همین‌که)[^،]*?(?:ند|(?<!ی)د)\s*)،\s*(?P<main>[^،.؟!؛]+?(?:اید|ای))\s*[.؟!؛]?$")
# حکم ۲ (D-59): دستور بی‌عمل و بند بی‌مرجع
VAGUE_NOUN = re.compile(r"(?:گزینه|ارزش|فضا|فرصت|پل|تجربه|پیوند)(?:ی|‌ای)?\s+(?:را\s+)?(?:بساز|بسازید|بسازیم|ایجاد|خلق)(?![\u0600-\u06FF\u200c])")
ELLIPTIC_REL = re.compile(r"\S‌ای\s+(?:\S+\s+){0,4}که\s+(?:هست|هستند|نیست|نیستند)\s*[.؟!؛]\s*$")
# حکم ۲ (D-64): «دارم» حالت جاری می‌سازد و با فعل التزامی نمی‌نشیند («دارم ببینم»؛ درست: «دارم بررسی می‌کنم»)
PROG_SUBJ = re.compile(r"(?:^|[.؟!؛:،«»]\s*|\sو\s+)(?:دارم\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+م|داریم\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+یم|دارید\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+ید|دارند\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+ند|دارد\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+د|داری\s+(?:(?:اول|الان|هم|فقط|دوباره)\s+)?ب[\u0600-\u06FF]+ی)(?![\u0600-\u06FF\u200c])(?!\s+(?:می|نمی)\u200c)", re.M)
PRONOUNS = ("شما", "ما", "تو", "من", "او", "آن‌ها", "ایشان")


# D-69: نشانه‌های بی‌احترامی به خواننده و نگارش (نُه الگو؛ همه هشدارند و متن داخل «…» و `…` را نمی‌بینند)
Z = "\u200c?"
FA_L = "\u0621-\u063a\u0641-\u064a\u067e\u0686\u0698\u06a9\u06af\u06cc"
D69 = [
    ("تلطیف", re.compile(r"تعدیل" + Z + r"\s+(?:نیرو|پاداش|حقوق|مزایا)|بهینه" + Z + r"سازی\s+(?:هزینه|نیرو|ساختار)|ناترازی|بازسازی\s+سازمانی|اصلاح\s+ساختار\s+نیرو|بازآرایی\s+نیرو"),
     "واژه‌ی تلطیف‌گر پنهان می‌کند چه کسی چه چیزی از دست می‌دهد؛ بنویس چه کسانی، چه مقدار، از کی"),
    ("مقصرسازی", re.compile(r"شما\s+اشتباه|اشتباه\s+(?:وارد|زدید|کردید)|ورودی\s+نامعتبر"),
     "خواننده را مقصر می‌کند؛ بنویس چه چیزی پذیرفته نشد و چه شکلی پذیرفته می‌شود"),
    ("بدون فاعل", re.compile(r"خطایی\s+رخ\s*(?:داد|داده)|مشکلی\s+(?:پیش\s+آمد|پیش\s+آمده|رخ\s+داد)|با\s+خطا\s+مواجه"),
     "فاعل و اثر روشن نیست؛ بنویس چه چیزی، به دست چه کسی یا چه سامانه‌ای، و چه اثری برای خواننده دارد"),
    ("خانواده", re.compile(r"ما\s+یک\s+خانواده|خانواده" + Z + r"ی?\s+بزرگ"),
     "ادعای عاطفی بی‌مصداق؛ فقط با کار مشخصی که کرده‌ایم بیاید"),
    ("فوریت و گناه", re.compile(r"فرصت\s+محدود|آخرین\s+فرصت|ظرفیت\s+محدود|دلمان\s+برایتان\s+تنگ|ما\s+را\s+ترک"),
     "فوریت جعلی یا گناه‌دادن به خواننده؛ فقط مهلت واقعی با تاریخ دقیق"),
    ("بدون مصداق", re.compile(r"بی" + Z + r"نظیر|راهکار\s+جامع|ارزش" + Z + r"آفرینی|کیفیت\s+برتر|تعالی\s+سازمانی"),
     "ادعای بی‌مصداق؛ عدد، نام یا مثال بیاور یا حذفش کن"),
]
SP_PUNCT = re.compile(r"(?<=[" + FA_L + r"])\s+[،؛؟]|(?<=[" + FA_L + r"])[,;?]|[،؛؟](?=[" + FA_L + r"A-Za-z])")
NON_JOIN = "آاأإدذرزژو"
HA_EXC = {"انتها", "منتها", "اشتها", "بها", "ها"}
MI_STEMS = ("خواه", "رو", "کن", "شو", "توان", "دان", "بین", "گوی", "آی", "گیر", "ده", "باش", "مان",
            "پرداز", "گذار", "نویس", "خوان", "فرست", "پذیر", "یاب", "افت", "رس", "آور", "شناس", "ساز", "زن")
MI_EXC = {"میدان", "میدانی", "میدانها", "میدانهای", "میرود"}
TOK = re.compile("[" + FA_L + "\u200c]+")


def d69(c):
    out = []
    for tag, rx, fix in D69:
        for m in rx.finditer(c):
            out.append(f"هشدار: «{m.group(0)}»؛ {fix} [D-69:{tag}]")
    fa_n = len(re.findall("[" + FA_L + "]", c)); la_n = len(re.findall("[A-Za-z]", c))
    if fa_n > la_n and SP_PUNCT.search(c):
        out.append("هشدار: فاصله پیش از نشانه، نبود فاصله پس از آن یا نشانه‌ی لاتین در متن فارسی؛ ، ؛ ؟ پیش از خود فاصله ندارند و پس از خود یک فاصله می‌گیرند [D-69:نشانه]")
    for t in TOK.findall(c):
        if "\u200c" in t:
            continue
        for suf in ("های", "ها"):
            if t.endswith(suf):
                stem = t[:-len(suf)]
                if len(stem) >= 3 and t not in HA_EXC and (stem + "ها") not in HA_EXC and stem[-1] not in NON_JOIN:
                    out.append(f"هشدار: «{t}» نشانه‌ی جمع بدون نیم‌فاصله؛ «{stem}\u200c{suf}» [D-69:جمع]")
                break
        for pre in ("نمی", "می"):
            if t.startswith(pre):
                rest = t[len(pre):]
                if len(rest) >= 3 and rest.startswith(MI_STEMS) and t not in MI_EXC:
                    out.append(f"هشدار: «{t}» «می» چسبیده به فعل؛ «{pre}\u200c{rest}» [D-69:می]")
                break
    return out


def extract(path):
    text = open(path, encoding="utf-8").read()
    if path.endswith((".html", ".htm")):
        text = re.sub(r"(?is)<(style|script)[^>]*>.*?</\1>", " ", text)
        text = re.sub(r"(?i)<br\s*/?>", " ", text)
        text = re.sub(r"(?i)</?(p|div|li|h\d|td|th|tr|section|span|b|em|small)[^>]*>", "\n", text)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
    else:
        text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return [ln.strip() for ln in text.splitlines()]


# D-81 (معنا): سه الگوی کم‌خطا؛ همه هشدارند و متن داخل «…» و `…` را نمی‌بینند
NEG_WORDS = {"نه", "نیست", "نیستند", "نبود", "نباشد", "بدون", "غیر"}  # «هیچ X نمی‌شود» یک نفی شمرده می‌شود (پایلوت ۳۰ آبان)
ABSTRACT = re.compile(r"^(?:ایجاد|خلق|تحقق|ارتقا|بسترسازی|تعامل|توسعه|بهینه‌سازی|تسهیل|ظرفیت|راهکار|رویکرد|فرصت|پتانسیل|مسیر|آینده|تجربه|بستر|چشم‌انداز|هم‌افزایی|ارزش‌آفرینی)(?:‌ها|‌های|ی|‌ای)?$")
BARE_DEM = re.compile(r"(?:^|[.؟!؛]\s*)(?:این|همین)\s+(?:باعث|موجب|سبب|یعنی|نشان)")


def d81(c):
    out = []
    for m in re.finditer(r"[^.؟!؛]+[.؟!؛]?", c):
        toks = [t.strip("«»\"'()[]*:،") for t in m.group(0).split()]
        cl, neg = 0, 0  # نفی‌ها در یک بند شمرده می‌شوند؛ «،» و «و» و «یا» بند را می‌شکنند (فهرست دستورهای موازی خطا نیست)
        for tk in m.group(0).split():
            if tk.endswith(("،", "؛")) or tk in ("و", "یا"):
                cl = 0
            w = tk.strip("«»\"'()[]*:،؛")
            if w in NEG_WORDS or w.startswith(("نمی‌", "نمی")):
                cl += 1; neg = max(neg, cl)
        if neg >= 3:
            out.append("هشدار: سه نفی یا بیشتر در یک جمله؛ جمله را مثبت یا دو تکه کن (معنا، D-81)")
        if sum(1 for t in toks if ABSTRACT.match(t)) >= 4:
            out.append("هشدار: چند اسم انتزاعی کنار هم؛ بگو چه کسی چه کاری می‌کند (آزمون ۲ و ۶ معنا، D-81)")
    if BARE_DEM.search(c):
        out.append("هشدار: «این/آن» در آغاز جمله بی‌مرجع به نظر می‌رسد؛ مرجع را بنویس (معنا، D-81)")
    return out


def has_verb(tokens):
    for t in tokens:
        t = t.strip("«»\"'()[]*:،")
        if not t:
            continue
        if t in VERB_WORDS or VERB_PREFIX.match(t) and len(t) > 3:
            return True
        if VERB_SUFFIX.search(t) and len(t) > 3:
            return True
        if PAST_FORM.match(t) and len(t) > 3:
            return True
    return False


def clean(ln):
    """کد، نقل‌قول نمونه و نقطه‌ی درون نام فایل در تقطیع جمله اثر نگذارند."""
    ln = re.sub(r"`[^`]*`", "X", ln)
    ln = re.sub(r"«[^»]*»", "X", ln)
    ln = re.sub(r"(?<=[A-Za-z0-9])\.(?=[A-Za-z])", "", ln)
    ln = re.sub(r"^(\s*[-*]?\s*)[0-9۰-۹]+\.\s", r"\1", ln)  # شماره‌ی فهرست
    return ln


def check_line(ln):
    out = []
    raw = ln
    if raw.lstrip().startswith(("|", "#")):  # خانه‌ی جدول و تیتر Markdown  # خانه‌ی جدول: فقط بررسی‌های قطعی واژه‌ای
        ln = ""
    else:
        ln = clean(raw)
    if re.search(r"[يك]", raw):
        out.append("قطعی: «ي» یا «ك» عربی")
    hidden = INVISIBLE.findall(raw)
    if hidden:
        names = sorted({f"U+{ord(c):04X}" for c in hidden})
        out.append("قطعی: نویسه‌ی نامرئی (نیم‌فاصله مجاز است) " + "، ".join(names))
    for w in SOCIAL_MACHINE:
        if w in raw:
            out.append(f"هشدار: نشانه‌ی متن ماشینی یا طعمه در محتوای کوتاه «{w}» (pieces.md)")
    for w in BANNED:
        if re.search(r"(?<![\u0600-\u06FF\u200c])" + re.escape(w) + r"(?![\u0600-\u06FF])", clean(raw)):
            out.append(f"قطعی: واژه‌ی ممنوع «{w}»")
    if NOT_ONLY.search(clean(raw)):
        out.append("هشدار: ساخت ترجمه‌نمای «X، نه فقط Y»؛ دو جمله‌ی کوتاه بنویس (حکم ۶)")
    c = clean(raw)
    out += neh_clause(c)
    if VAGUE_NOUN.search(c):
        out.append("هشدار: دستور بی‌عمل؛ بگو چه کسی چه کاری بکند و یک نمونه بیاور (حکم ۲، D-59)")
    if ELLIPTIC_REL.search(c):
        out.append("هشدار: بند با «که هست/که نیست» تمام شده و مرجعش جمله‌ی قبل است؛ بند را کامل بنویس (حکم ۲، D-59)")
    if PROG_SUBJ.search(c):
        out.append("هشدار: «دارم» با فعل التزامی؛ حالت جاری بنویس («دارم بررسی می‌کنم»، نه «دارم ببینم») (حکم ۲، D-64)")
    out += d69(c)
    out += d81(c)
    for w in MACHINE:
        if w in clean(raw):
            out.append(f"هشدار: نشانه‌ی متن ماشینی «{w}» (حکم ۷)")
    if re.search(r"(^|\s)ن?می\s+\S", raw):
        out.append("قطعی: «می» بدون نیم‌فاصله")
    # فقط جمله‌هایی که با نشانه‌ی پایان بسته شده‌اند (تیتر و خانه‌ی جدول نشانه‌ی پایان ندارند)
    for m in re.finditer(r"[^.؟!؛]+[.؟!؛]", ln):
        seg = m.group(0)
        body = seg[:-1].strip()
        toks = body.split()
        if not toks:
            continue
        last = toks[-1].strip("«»\"')")
        if last in DANGLING:
            out.append(f"قطعی: جمله با «{last}» تمام شده ← «{body[-40:]}{seg[-1]}»")
        elif not has_verb(toks) and (seg.endswith("؛") or len(toks) >= 3):
            out.append(f"احتمالی: جمله‌ی بی‌فعل ← «{body[:60]}{seg[-1]}»")
        sm = SUB_CLAUSE.match(seg.strip())
        if sm and not any(p in sm.group("main").split() for p in PRONOUNS):
            out.append(f"هشدار: فاعل بند پایه با بند پیرو فرق دارد؛ ضمیر را بنویس ← «{body[:50]}»")
        if len(toks) > 30:
            out.append(f"هشدار: جمله‌ی {len(toks)} واژه‌ای؛ برای گفتار بشکنید ← «{body[:40]}…»")
    return out


def main(paths):
    total = 0
    for p in paths:
        for i, ln in enumerate(extract(p), 1):
            if not ln:
                continue
            for msg in check_line(ln):
                total += 1
                print(f"{p}:{i}: {msg}")
    print(f"\n{total} مورد. هر مورد را اصلاح کنید یا دلیل کنار گذاشتنش را بنویسید."
          if total else "موردی پیدا نشد. حالا جمله‌به‌جمله بخوانید.")
    return 1 if total else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
