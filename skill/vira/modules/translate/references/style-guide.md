# Persian style guide (compact)

Contents: 1 Defaults · 2 Orthography · 3 Punctuation · 4 Numbers, dates, units · 5 Names and terms · 6 Syntax and English interference · 7 Translationese table · 8 Idioms · 9 Hedges and strength · 10 Address and pronouns · 11 Mixed direction

## 1. Defaults — decide once, record in `style.md` (long projects), never drift

| Decision | Default | Alternative (only if the user or publisher asks) |
|---|---|---|
| Register | formal-standard written Persian: not colloquial, not archaic | colloquial for dialogue and informal blogs |
| Address | `شما` | `تو` (intimate fiction dialogue, some self-help) |
| Third person | `او` | `وی` (news, formal), `ایشان` (honorific) |
| Digits in prose | Persian `۰-۹` | Latin in code, URLs, IDs, formulas |
| Percent | `۵ درصد` in prose, `۵٪` in tables | one form only |
| Quotes | `«…»`, nested `“…”` | |
| Ellipsis | `…` | `...` if the user prefers; one form only |
| Dates | keep the source calendar, Persian month names (`۱۲ مارس ۲۰۲۴`) | add Solar Hijri only on request (conversion errors are easy) |
| Units | keep; original in parentheses if converted | convert only on request |
| Ezafe after silent `ه` | `خانه‌ی` (ZWNJ + ی) | `خانهٔ` (Academy style) |
| `اینکه` | joined: `اینکه` | `این‌که`; either is fine, pick one |
| Fixed adverbials | ZWNJ: `به‌عنوان`، `به‌طور`، `به‌ویژه` | spaced forms; pick one |

## 2. Orthography

| Rule | Right | Wrong |
|---|---|---|
| `می‌`/`نمی‌` + verb take ZWNJ | `می‌رود`، `نمی‌توان` | `می رود`، `میرود` |
| plural `ها` after joining letters or `ه` takes ZWNJ | `کتاب‌ها`، `خانه‌ها` | `کتاب ها`، `کتابها` |
| comparatives of long words | `بزرگ‌تر`، `بزرگ‌ترین` | `بزرگ تر` |
| short comparatives are one word | `بهتر`، `بیشتر`، `کمتر` | |
| `ای` after silent `ه` | `خانه‌ای` | `خانه ای` |
| prefix `بی` | `بی‌توجه`، `بی‌پایان` | `بی توجه` |
| `ها` + `است`/`اند` | `کتاب‌هاست`، `کتاب‌اند` | |
| Persian letters | `ک` `ی` | Arabic `ك` `ي` `ى` |
| tanvin joined | `نسبتاً`، `معمولاً` | |
| hamza | `مسئله`، `مؤسسه`، `تأثیر` | |
| fixed forms | `همچنین`، `درباره`، `به‌هرحال` or `به هر حال` (pick one) | |

Compounds that would produce awkward letter joins take ZWNJ (`تاب‌آوری`، `سخت‌افزار`). Never put ZWNJ next to a space, punctuation, Latin letter or digit.

## 3. Punctuation

`،` comma · `؛` semicolon · `؟` question mark · `!` · `:` · `«»` quotes · `…` · `—` for a break. No space before `، ؛ ؟ ! :`; one space after.

- A sentence ending in a direct quote puts the period inside: `او گفت: «می‌آیم.»` A mid-sentence quote keeps it outside: `او گفت «می‌آیم» و رفت.`
- No comma before the conjunction `و` unless needed for clarity.
- Comma after a fronted adverbial: `با این حال، …`
- Latin `, ? ;` right after Persian text is always wrong, even when the sentence ends in a Latin word.

## 4. Numbers, dates, units

- Thousands `٬` and decimal `٫`: `۱٬۰۰۰٬۰۰۰`، `۳٫۱۴`. Section numbers like `۲.۱` keep the dot.
- Ranges in prose: `۱۰ تا ۲۰` (not `۱۰-۲۰`). Ordinals as words (`اول، دوم`) unless the source numbers a list.
- Never change a number's value, unit or precision while "adapting" it. Currency stays as in the source (`۵ دلار`).
- In-text citations like `(Smith, 2020)` stay in Latin script by default; if the target journal wants Persian in-text citations, transliterate the names (`اسمیت، ۲۰۲۰`) consistently. Reference lists stay Latin.
- Statistical symbols and values in running prose (`p < .001`) may stay Latin; pick one convention for the whole text.
- Markdown list markers (`1.`, `-`) stay ASCII even in Persian text: Persian digits do not render as a list.

## 5. Names and terms

Equivalent ladder, take the first that applies: established Persian form (`شکسپیر`، `نیچه`، `فروید`) → Academy or field-standard equivalent in real use → transliteration with the original in parentheses on first occurrence → coinage (last resort, only for frequent terms).

- First occurrence: `چارچوب (framework)`, `یورگن هابرماس (Jürgen Habermas)`; afterwards the Persian only. If the source itself gives the original in parentheses, keep it.
- Abbreviations: Persian full name first, then the abbreviation: `سازمان جهانی بهداشت (WHO)`.
- Titles of works: the established Persian title if one exists; otherwise translation plus original in parentheses on first mention. Reference-list titles stay untranslated.
- Polysemy: one glossary row per sense (`bank` → `بانک` / `ساحل`).
- Arabic-script quotations in the source (Quran, hadith, poetry): keep the original text; add the established Persian translation only if the source did.

## 6. Syntax and English interference

- Order is SOV. Put long modifiers before the object or split the sentence; don't leave the verb stranded behind three clauses.
- `را` marks a definite direct object and may sit after a long object: `این کتاب را که دیروز خریدی، خواندم.`
- Agreement: animate plural subject → plural verb; inanimate plural subject → singular verb is normal (`کتاب‌ها روی میز است`). Pick one convention and keep it.
- After numerals the noun stays singular: `سه کتاب`.
- English `a/an` is usually nothing or a suffix `ـی`; overusing `یک` is a classic tell. English `the` has no Persian counterpart.
- English `-ing` clauses and stacked relative clauses → separate sentences, `و`, or `با + اسم`. English passive → active, or impersonal `گفته می‌شود`/`می‌توان`.
- `There is/are` → a direct verb unless existence is the point (`وجود دارد`).
- Overused: `می‌تواند` (can/may), `بسیار` (very), `همچنین` and `در واقع` as sentence openers, `که`-chains, strings of abstract nouns (`فرایند بررسی و ارزیابی عملکرد`).
- `یکی از … است` takes a singular verb.
- Use `گردید`/`می‌باشد` only for deliberately archaic or bureaucratic style.

## 7. Translationese table (`fa-lint.py` flags most of these)

| Avoid | Write |
|---|---|
| نقش ایفا می‌کند | نقش دارد / [direct verb] |
| مورد بررسی قرار می‌گیرد / مورد استفاده قرار می‌گیرد | بررسی می‌شود / به کار می‌رود |
| صورت می‌گیرد / به عمل می‌آید / انجام می‌پذیرد | انجام می‌شود / [direct verb] |
| اقدام به … می‌کند / مبادرت می‌ورزد | [direct verb] |
| مدنظر قرار می‌دهد | در نظر می‌گیرد |
| در دسترس قرار دادن | در اختیار گذاشتن / فراهم کردن |
| به نمایش گذاشتن / از خود نشان دادن | نشان دادن |
| برخوردار است / بهره‌مند است | دارد |
| حائز اهمیت است / از اهمیت برخوردار است | مهم است |
| محسوب می‌شود / تلقی می‌شود / قلمداد می‌شود | به شمار می‌رود / دانسته می‌شود |
| حاکی از آن است که | نشان می‌دهد که (only if the source is that strong) |
| در رابطه با / در خصوص / پیرامون / راجع به | درباره |
| در راستای / به منظور / جهت (purpose) | برای |
| در بستر / در چارچوب (filler) | در |
| به این دلیل که / با توجه به اینکه | چون |
| برای اینکه | تا |
| توسط (agent) | active sentence |
| لازم به ذکر است / شایان ذکر است / قابل ذکر است | delete |
| تأکید روی / علاقه نسبت به | تأکید بر / علاقه به |
| می‌باشد / گردید | است / شد |

Filler connectors (`همچنین`، `در واقع`، `در نتیجه`، `به طور کلی`) are fine singly and wrong as a rhythm: no more than one sentence opener of this kind per paragraph.

Example. Bad: «بررسی و ارزیابی عملکرد کارکنان توسط مدیریت در چارچوب فرایندهای سازمانی، به منظور شناسایی نقاط قوت و ضعف، صورت می‌پذیرد.» Good: «مدیریت عملکرد کارکنان را بررسی می‌کند تا نقاط قوت و ضعف را بشناسد.»

## 8. Idioms: Persian equivalent, or plain paraphrase, never word-for-word

| English | Persian |
|---|---|
| in the long run | در بلندمدت |
| at the end of the day | سرانجام / در نهایت |
| a double-edged sword | شمشیر دولبه |
| a blessing in disguise | بلایی که به خیر گذشت (paraphrase: در دل بدی، خیری نهفته بود) |
| bite the bullet | تن دادن به کاری ناخوشایند اما ناگزیر |
| hit the nail on the head | درست به هدف زدن / حرف دل را زدن |
| once in a blue moon | سالی یک‌بار / به‌ندرت |
| kill two birds with one stone | با یک تیر دو نشان زدن |
| let the cat out of the bag | راز را فاش کردن / لو دادن |
| break the ice | یخ جمع را شکستن |
| the elephant in the room | مسئله‌ای که همه می‌بینند و کسی از آن حرف نمی‌زند |
| the ball is in your court | نوبت شماست |
| raining cats and dogs | سیل‌آسا می‌بارد |
| a piece of cake | کاری ندارد / مثل آب خوردن |
| tip of the iceberg | نوک کوه یخ (established) |
| low-hanging fruit | اقدام‌های ساده و پربازده (paraphrase) |

If no equivalent is established, keep the image only when it works in Persian; otherwise state the meaning plainly.

## 9. Hedges and strength: keep the level, never harden or soften

| English | Persian | Note |
|---|---|---|
| prove | اثبات می‌کند | |
| show / demonstrate | نشان می‌دهد | |
| indicate | نشان‌دهندهٔ … است / حاکی از … است | |
| suggest | به … اشاره دارد / می‌توان از آن … برداشت کرد | never «نشان می‌دهد» |
| appear / seem | به نظر می‌رسد | |
| may / might / could | ممکن است / شاید / می‌تواند | |
| likely / probably | احتمالاً / به احتمال زیاد | |
| tend to | گرایش دارد / معمولاً | |
| arguably | می‌توان استدلال کرد / شاید بتوان گفت | |
| consistent with | با … سازگار است | |
| hardly / scarcely / barely | به‌زحمت / به‌ندرت / تقریباً (نه) | `hardly any` = تقریباً هیچ; not «هرگز» |
| few / a few | اندک، معدود / چند | *few* is negative, *a few* positive |
| somewhat / fairly | تا حدی / نسبتاً | |
| significant | معنادار (statistics) / چشمگیر / مهم | context decides |

When no softer verb exists, add a hedge word (`احتمالاً`، `به نظر می‌رسد`) rather than strengthening the verb. Modals: must = `باید`, should = `بهتر است`/`باید`, may (permission) = `مجاز است`/`می‌تواند`; legal text keeps these distinctions.

## 10. Address and pronouns

One address form and one third-person form per text. If the antecedent of `او/آن/این` could be misread, repeat the noun: repeating a noun is better Persian than an ambiguous pronoun. Gender is not marked in Persian pronouns, so check that "he/she" in the source is still clear from context; name the person when it is not.

## 11. Mixed direction

Write Persian in logical order, never reversed. Latin fragments inside Persian prose need no markup in Markdown; in `.docx` give the paragraph RTL direction and let Latin runs stay LTR. A sentence ending in a Latin word still ends in `؟` or `.` placed after it. Tables: first column on the right. Code, formulas and URLs stay LTR and untouched.
