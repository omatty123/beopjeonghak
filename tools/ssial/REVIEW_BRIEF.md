# Brief: line-by-line review of Beopjeong (법정) translations against the scans

A first pass already transcribed and translated these 1970s *Ssi'al-ui Sori* pieces. Your job is the
scholarly second pass: compare every paragraph of the Korean transcription with the page image, and every
English paragraph with the Korean. Fix errors in place. Accuracy is the only goal.

## Files
- Drafts: `/private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/ssial/drafts/<id>.json`
  (fields `ko`, `en`, parallel lists; `pdf`, `pdf_pages` give the scan and PDF page range;
  `unclear`, `misprints`, `structure`, `summary`, `notes`).
- Scans: `/Users/wegehaum/Desktop/Project Beopjeong/ssial-ui-sori-scans/<pdf>`
- Render: `pdftoppm -r 200 -f P -l P -gray -png -singlefile "<pdf>" /private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/ssial/work/rv-<id>-pP`
  Zoom unclear words by cropping with Python PIL at -r 400. Pages are often two columns: left column
  top to bottom, then right.

## What to check, paragraph by paragraph
1. **Korean vs scan:** every word, hanja, number and punctuation mark as printed. Missing or extra
   sentences, wrong paragraph breaks, columns read out of order. Keep misprints as printed (note them in
   `misprints`). Resolve entries in `unclear` where the zoomed image allows; remove resolved ones.
2. **English vs Korean:** mistranslations, omitted or added clauses, wrong subject or tense, wrong
   reference of pronouns, lost negation, idioms rendered literally when the meaning is otherwise, Buddhist
   terms rendered wrongly, wrong names or dates. Keep his sentence order, his rhetorical questions and his
   register (plain, literary). Do not polish style that is already accurate; change English only for
   accuracy, or where the English is unidiomatic enough to mislead.
3. **Terms and names:** Revised Romanization; romanized weight-bearing terms with hanja at first use
   (e.g. *ssi'al*, *minjung*, *hwadu* (話頭)). Fixed forms: Park Chung-hee, Kim Dae-jung, Jang Junha,
   Ham Seokheon. It is the East Sea. Chinese masters, temples and places in Pinyin only, as in *Pure and Fragrant* (Zhaozhou, Nanquan, Guishan, Guanyin Monastery), with hanja at first use; no Korean readings. Chan (not Seon) for masters, monks and schools in China.
4. **Notes:** `summary`, `structure`, `people_events` must state only what the article says. Fix them if
   the corrected text changes them. Rebuild `notes` the same way they were built:
   `[["Summary", summary], ["The printed text", " ".join(structure)], ["Unclear readings", " ".join(unclear)],
   ["Misprints, kept as printed in the Korean", " ".join(misprints)]]` (HTML-escape &, <, >; omit empty ones).
5. No em dashes in English. `ko` and `en` must stay the same length, item for item, with the same
   `[h]`/`[poem]`/`[quote]`/`[box]` prefixes. Do not change `id`, `pdf`, `pages`, `pdf_pages`, `issue`,
   `date`, `sort`, `themes`, `reviewed`.

## Log every change
Write `drafts/<id>.review.md`:
- One line per change: `item N | ko|en | old (short) -> new (short) | reason`.
- A section **Remaining doubts**: anything you could not settle from the image or the language.
- A section **Verdict**: count of changes by kind (transcription, mistranslation, omission, terms, style).

Save the JSON with `json.dump(d, f, ensure_ascii=False, indent=1)` and verify it reloads and lengths match.

## Final reply
Only: each id, number of changes by kind, number of remaining doubts, and the one most serious error you
fixed in each. Do not paste the text.
