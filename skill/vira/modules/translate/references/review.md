# Review protocol

Three rounds. Rounds A and B are judgment; Round C is scripts. The order matters: restyling a sentence that is still wrong wastes work.

**Severity.** A = meaning: omission, addition, reversed/softened/hardened claim, wrong number, wrong referent, wrong term. B = Persian correctness: grammar, agreement, `را`, orthography, punctuation. C = style: translationese, rhythm, register drift. A and B must reach zero before delivery. C is fixed where it improves the text; stop when edits become taste.

**Token discipline.** Report defects as short lines and patch with Edit using exact old/new strings. Don't re-print clean paragraphs, don't write a report after each round, and don't read a text again just to feel safe.

## Round A: accuracy (source and draft side by side)

Go block by block (paragraph, list item, table row). Check, in this order:

1. **Coverage.** Each source sentence has a counterpart and nothing extra was added. Length outliers from `parity-check.py` tell you which blocks to inspect first; a block much shorter than the document norm is a likely omission, much longer a likely addition.
2. **Polarity and strength.** Negation (`not, never, hardly, no longer`), hedges and strength verbs (style-guide §9), quantifiers (`all/most/some/none`), modality, tense and aspect.
3. **Hard facts.** Numbers, units, dates, names, cross-references (`see above`, `the latter`).
4. **Logic.** `because / although / unless / whereas / therefore / however`: direction preserved.
5. **Reference.** Each pronoun has one clear antecedent in Persian.
6. **Terms** match the glossary; `⟦T⟧` items resolved.
7. **Untouched material**: quotes, citations, footnote markers, links, code.

For sentences you suspect (numbers, modals, negations, long chains), back-translate in your head and compare with the source; don't back-translate everything.

Defect line format: `¶12 s2 [A omission] "…second trial…" → add «در آزمایش دوم»`. If a block is fine, say nothing about it. If everything is fine, write `A: clean`.

## Round B: fluency (Persian only)

Read as a Persian editor who has not seen the source. Rewrite any sentence where you re-read, hear "translation", or recognise a pattern from style-guide §6–7. Quick list:

- more than ~40 words or three `که` → split or restructure
- stacked abstract nouns (`فرایند بررسی و ارزیابی عملکرد`) → verbs
- passive in more than about a third of sentences; any agentive `توسط`
- repeated openers (`همچنین`, `در واقع`) and repeated words within a paragraph
- register drift, or `شما`/`تو`, `او`/`وی` drift
- dialogue that no one would say aloud
- rhythm: alternate short and long sentences; openings and endings of sections carry the most weight
- word-for-word idioms and metaphors

**Guard.** A rewrite keeps every proposition. After Round B, compare only the sentences it changed with the source, so Round B cannot reintroduce A defects. Round B never changes a glossary term.

## Round C: scripts

| Script | What a clean result means | How to treat findings |
|---|---|---|
| `fa-lint.py` | ERRORS = 0 | `--fix` repairs safe items (letters, digits, punctuation spacing, ZWNJ, quotes). WARNINGS (calques, long sentences, connector density) feed Round B; some `توسط` or `نقش` uses are legitimate. CONSISTENCY lines: pick one variant and apply it everywhere. |
| `parity-check.py` | no numeric or structural mismatch | Each number difference needs an explanation (spelled out, calendar converted on request) or a fix. Structure mismatch means a lost or added block. Re-read length outliers. |
| `term-consistency-check.py` | forbidden = 0, untranslated = 0 | Fix to the locked equivalent. "Unused" locked terms are a prompt to check for omission or paraphrase, not necessarily an error. |

Python is run as `python3 <skill>/scripts/NAME.py --help` for options.

## High-stakes extras

For legal, medical, safety or "final for print" text, add an independent Round A: give a fresh subagent only the source and the final Persian, ask it for A-type defects as a list, and tell it nothing about your own findings. Without a subagent, back-translate every sentence containing a number, modal or negation.

## Stop rule

At most two A→B cycles. Stop earlier when Round A finds no A defects, Round B edits only wording, and Round C is clean.
