# Long projects (books, multi-chapter documents, anything > ~3,000 words)

Why a workflow at all: a book cannot be translated in one pass of attention. Output per turn is limited, terms drift between chapters, and sessions end. The files below are the project's memory; keep them few and small so reading them costs less than the errors they prevent.

```
project/
  style.md       decisions (style-guide §1) + continuity log, append-only one-liners
  glossary.csv   source,target,status,forbidden,notes   (status: locked | proposed | deprecated)
  progress.md    current chunk, finished chunks, open questions for the user
  src/NN.md      source chunks
  out/NN.md      reviewed translations
  final/         assembled output
```

## 0. Set up

1. Split the source, never by hand: `python3 scripts/split-source.py --input book.md --outdir project/src --target-words 1800 --max-words 2400`. It cuts only at block boundaries, never inside a paragraph, code block or table, and keeps each heading with its first paragraph. It writes `index.tsv` (id, words, first line).
2. Create `style.md` from style-guide §1 and the genre notes. Add the decisions that are specific to this work (names of recurring characters, treatment of the author's coined words, footnote policy, front/back matter policy).
3. Build `glossary.csv`: `python3 scripts/term-extract.py --text book.md --output candidates.csv`, then curate. Keep recurring terms with competing equivalents and all names; put rejected equivalents in `forbidden` (separated by `;`). Mark them `locked`.
4. Translate chunk 1 completely, review it, then show the user the result together with the `style.md` decisions and glossary so they can redirect early. If the user is not around, continue and list the decisions in the final note.

## 1. Per chunk (repeat)

Input to the model: the source chunk, `style.md`, the glossary rows whose source term occurs in that chunk (`grep -iF` the terms, don't load the whole glossary), and the last two sentences of the previous `out/` chunk for continuity.

1. Draft → Round A → Round B → Round C scripts (SKILL.md steps 2–5), with `--glossary` on the term check.
2. Save to `out/NN.md`. Append to `style.md` any new decision (one line each) and add new terms to `glossary.csv` as `proposed`, using the chosen equivalent immediately; promote to `locked` at the end of the chunk.
3. Update `progress.md` before starting the next chunk. No per-chunk report files.

A locked term is never changed silently. If it proves wrong: change the row, run `term-consistency-check.py` over `out/`, fix every earlier occurrence, and note the change in `style.md`.

## 2. Subagents

Use them for parallel chunks only after chunks 1–2 have settled style and glossary. Each worker gets the same `style.md`, the full `glossary.csv`, and its own source chunk; it returns the translation, glossary proposals (`proposed` rows) and open questions. Only the lead edits `style.md` and `glossary.csv`. Round B for each chunk is best given to a different agent that sees only the Persian.

## 3. Global pass (after the last chunk)

1. Concatenate `out/*.md` into `final/`.
2. Run all three scripts on the whole text; fix glossary violations, variant inconsistencies and structure/number differences.
3. Check chunk boundaries (last and first paragraph of adjacent chunks), cross-references between chapters, name spellings (`grep` each name), the table of contents against the headings, and repeated metaphors that should be rendered identically.
4. Read the opening and the closing of the book once more; they carry the most weight.

## 4. Front and back matter

Translate title page, dedication, epigraphs (established Persian translation of a famous quotation if it exists), preface and notes. Footnote text is translated, numbering preserved. Bibliographic entries stay in the original script. A back-of-book index is not translated mechanically; offer to rebuild it in Persian alphabetical order. The table of contents is regenerated from the translated headings.

## 5. Resuming in a new session

Read, in order: `progress.md`, `style.md`, the glossary rows needed for the next chunk. Never retranslate finished chunks unless the user asks. If the quality of recent chunks has slipped or terms have become unstable, stop and run an early global check before continuing.

## 6. Delivery

Deliver the assembled file (`.docx` with RTL paragraphs and an embedded Persian font, or `.md`) plus `glossary.csv` if the user wants it. Final note: counts (chapters, words), key decisions, open questions. Keep `style.md` and `progress.md` out of the delivery unless asked.
