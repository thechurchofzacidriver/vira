# Genre notes

Read only the section for the text at hand. Everything not listed here follows `style-guide.md`.

## Literary and narrative
- Rhythm carries meaning. Vary sentence length as the source does; keep a deliberately repeated word repeated.
- Dialogue: spoken, not bookish. Register differences between characters survive (class, age, dialect) as stylistic shifts in vocabulary and syntax, not as a geographic accent.
- Character names: one transliteration for the whole book (record in the glossary). Meaningful names (`Hope`) are decided once: transliterate, or translate with a footnote the first time.
- Sensory detail and metaphor: rebuild the image in Persian; don't explain it.
- Verse: ask once, prose or metrical. Default is faithful prose that keeps line breaks. Brief poetic quotations inside prose: natural prose rendering.

## Academic and scientific
- Keep the abstract's length and the hedges. Keep citations, reference lists (titles untranslated), tables, figure numbers, formulas (LTR) and variable names exactly.
- Fix terminology before drafting; first occurrence gets the Latin term in parentheses. Statistical `significant` = `معنادار`; general `significant` is context-dependent (`چشمگیر/مهم`).
- Methods are often passive; keep that. Results sections: numbers, p-values and effect sizes must survive exactly (`parity-check.py` verifies digits).
- Author's `we` stays `ما`; `I` stays `من` only when the text is personal.

## News and journalism
- The lead is short, active, factual. Attribution verbs carry strength: `said` = `گفت`, `claimed` = `ادعا کرد`, `announced` = `اعلام کرد`; never upgrade or downgrade.
- Direct quotes in `«»`, unchanged in meaning; paraphrase stays paraphrase.
- Titles and positions: Persian equivalents; names per the established form.

## Technical and instructional
- Imperative, second person plural: `دکمهٔ … را فشار دهید.` One word per concept (`کاربر`, never `یوزر` in the same text).
- UI labels: if the interface is in English, keep the exact label in Latin (`روی Save کلیک کنید`); if localized, use the localized label. Code, commands, paths and flags are untouched and LTR.
- Keep numbering, warnings and notes (`توجه:`، `هشدار:`) in the source's structure.

## Self-help and popular psychology
- Warm and direct; `شما` by default, `تو` only if the source's voice is intimate and the user agrees. Short sentences, no ornate bookishness.
- Technical psychology terms: glossary first; first occurrence with the English term.
- Culture-bound examples stay as written; add a half-sentence gloss in brackets only when a Persian reader would otherwise be lost.

## Legal, contractual, regulatory
- Precision beats elegance. Keep `shall/must/may/shall not` distinct (`باید / مجاز است / نباید`), keep defined terms capitalized-term-for-term (one Persian equivalent each, glossary mandatory), and keep clause numbering.
- This is a working translation, not a certified one; say so in the delivery note when relevant.

## Religious and sacred texts
- Quranic verses and established liturgical texts: don't re-translate; use the original Arabic where the source quotes it and a recognised Persian translation if one is needed. When unsure of the standard rendering, ask the user.
- Established Persian terms (`خلافت`، `امام`) are used as they are in Persian usage, not recoined.

## Speeches and presentations
- Spoken rhythm, short sentences, deliberate repetition kept. Direct address stays direct.

## Marketing and branded copy
- Default is faithful translation. Transcreation (rewriting for effect) only when the user asks; then keep claims, numbers and legal disclaimers exact.

## Humor and wordplay
- Rebuild the effect if a Persian equivalent exists; otherwise translate the meaning and, if the user wants annotations, add a footnote with the original. Don't leave a dead word-for-word joke.

## Arabic (and other Arabic-script) sources
- Shared vocabulary is a trap: many Arabic words have shifted meaning in Persian. Choose by sense in context, not by spelling. Arabic names take their established Persian form (`محمد`، `عبدالله`).
- Arabic text has no Persian-style ZWNJ conventions to carry over; apply Persian orthography to the translation.

## Other regional varieties
- Default is standard Iranian Persian. Dari (Afghan) or Tajik requests change vocabulary and orthography; confirm the target once and record it in `style.md`.
