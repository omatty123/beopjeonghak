# Brief: transcribe and translate Beopjeong (법정) articles from Ssi'al-ui Sori scans

You are transcribing and translating essays by the Korean monk Beopjeong (法頂, 1932–2010) from 1970s
issues of the magazine *Ssi'al-ui Sori* (씨알의 소리). Accuracy matters more than speed. Never guess
silently; flag what you cannot read.

## Input
Scanned issue PDFs (image-only, no text layer) in:
`/Users/wegehaum/Desktop/Project Beopjeong/ssial-ui-sori-scans/`
PDF page number = printed page number.

Render each page yourself and read the image (OCR is useless on this mixed hangul/hanja print):
```
pdftoppm -r 170 -f P -l P -gray -png "<pdf>" /private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/ssial/work/<id>-p
```
If a word is unclear, crop and zoom with Python PIL at -r 400. Pages are often two columns: read the
left column top to bottom, then the right column.

## Find the exact extent
The page range given to you is approximate. Confirm where Beopjeong's piece starts (title + byline 法頂)
and ends (the next author's title). Report the confirmed range. For the 1972 roundtable, transcribe ONLY
the remarks attributed to 법정 / 法頂 (or his name as printed, e.g. 법정스님), each with its page number, and
note the speaker list from the opening page.

## Output: one JSON file per article
Write to `/private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/ssial/drafts/<id>.json`:
```json
{
  "id": "...", "issue": "No. 39", "date": "December 1974", "pages": "43–52",
  "title_ko": "as printed, including hanja", "title_en": "...", "byline_as_printed": "...",
  "ko": ["paragraph as printed", ...],
  "en": ["paragraph", ...],
  "structure": ["notes on section numbers, subheadings, boxes, poems, breaks"],
  "unclear": ["page + exact spot + what you could and could not read"],
  "misprints": ["as printed -> likely intended, with page"],
  "people_events": ["each named person/event/text, one line, ONLY what the article itself says"],
  "themes": ["3–6 short theme tags, e.g. 'surveillance under Emergency Measures', 'non-possession'"],
  "summary": "3 sentences, plain, what he argues"
}
```
`ko` and `en` must have the same number of items, paragraph for paragraph. Subheadings, poem stanzas,
quotations and boxed inserts are their own items; prefix them with `[h]`, `[poem]`, `[quote]`, `[box]`.
Keep hanja exactly as printed in `ko`. Keep misprints as printed in `ko`.

## Translation rules
- Faithful, plain, literary English. Keep his sentence order and his rhetorical questions. No added
  explanation inside the translation; context goes in `people_events` or `structure`.
- Keep Korean terms that carry weight in romanized form with hanja in parentheses the first time,
  Revised Romanization: e.g. *minjung*, *ssi'al*, *gwanyong* (寬容). It is the East Sea.
- No em dashes in English (use commas, colons or parentheses). No added headings.
- Names: Revised Romanization unless a fixed English form exists (Park Chung-hee, Kim Dae-jung,
  Jang Junha, Ham Seokheon).
- If text appears to be missing (blank space, rows of dots, an editor's note, an abrupt jump), say so
  in `structure`. Do not speculate about censorship; describe what is on the page.

## Final reply
Reply with ONLY: each article id, confirmed pages, paragraph count, number of unclear spots. Do not paste
the transcription or translation into your reply.
