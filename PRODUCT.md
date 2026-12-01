# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Readers of Korean and English, students, translators, and scholars tracing an event in Beopjeong Seunim’s life or looking for a particular book, letter, periodical, photograph, or recording.

## Product Purpose

Beopjeonghak (법정학) documents the life and work of Beopjeong Seunim (법정 스님, 1932–2010). Start with a sourced biography, a chronology, the Korean catalogue and the surviving records. Include the people who knew Seunim and identify who is speaking in a letter, interview, recollection, Dharma talk, or documentary. Matty Wegehaupt (오상진) translated the two English books in the catalogue. His introduction “Entering Beopjeong’s World” belongs to the published record.

## Beopjeong’s world

The local editorial map is `world.html`. It carries forward the illustrated December 1 audit in `tools/site-audit-2026-12-01.html#world-audit`. Start from a work, a witness, or a place that visitors can encounter for themselves. Follow connections that a named source actually makes.

- **Intellectual world.** Give Beopjeong Seon a page of its own. Let the subtitled KBS exchange establish what Beopjeong called his personal hwadu. Give Seon writing, Hwaeom, translation and reading their own sources. Attribute the interpretation of the orchid through the Gaṇḍavyūha to Matty Wegehaupt.
- **Cultural world.** Follow texts into the hands of particular readers. Mun names the book his counselor gave him. His account and Lee Jeong-ok’s account each give a different view of the Beethoven room. Anchor the 1966 antiwar essay in its newspaper issue, the later portrait in its own 1972 caption, Jang Junha in the printed letter, and Kim Hee-suk in her filmed testimony.
- **Physical world.** Map the places at the scale the evidence supports. At Bulil-am distinguish the account of the 1975 founding from the dated 1997 repair. Label the Odaesan region at the geographic scale supported by the film. Index Walden and Ground Zero under their own program times.
- **Editorial test.** Every proposed transition should be expressible as a documented relationship: who read, translated, studied with, wrote to, visited or spoke at which place. Shared locations and appearances in the same documentary can support a cross-reference. Stronger historical claims need a source that establishes the connection.

## Editorial remit

For a date, identify what happened and who recorded it. For a book, identify the first publication, the edition supplying the contents, and the copy shown in each cover image. Retain a source’s disagreement or an unknown printing. For a recording, name the speaker or filmmaker, the event date when known, and the recording’s custodian. Identify later editing, subtitles, and reconstructions where documented.

Reading notes and proposed papers have their own place under Research. The Hwaeom-master question and the argument about Beopjeong’s erasure in the Western reception of Byung-Chul Han are open to investigation. Keep the homepage broad enough to accommodate new witnesses and new media.

## Operating Context

Multi-page static site for Brave on desktop and mobile, with print styles. It lives in the omatty123/beopjeonghak repository. Local previews should work when index.html is opened as a file on the Mac.

## Capabilities and Constraints

- Preserve all existing sections, factual copy, Korean/English text, links, interactive "Copy this phrase" button with live status and dynamic today's date, and the two photographs (Gilsangsa and Bulil-am) with their full attributions.
- Strictly white background (`#ffffff` ground), light mode only — no dark mode or `prefers-color-scheme: dark`.
- Sans-serif typography only (system or clean modern web sans-serif with strong Hangul/Hanja pairing; no serif fonts).
- No flourish copy: no taglines, eyebrow kickers, slogans, subtitles under titles, or decorative filler lines.
- Compact header, no oversized 100vh hero traps, no forced line breaks in headings.
- Monochrome B&W print support (`@media print`).
- Must pass `house-style-check.py` and deploy checklist (themed SVG favicon, `og:` + `twitter:` tags with absolute `og:image`).
- Redesign requires LOCAL preview and user approval before pushing to live Vercel.

## Brand Commitments

- Name: **Beopjeonghak 법정학**
- Voice: Plain, scholarly, generous, direct — zero marketing hype, zero spiritualized clichés.
- Visual constraints locked by user: white ground, sans-serif only, keep all current copy, links, and the two existing photos (Gilsangsa, Bulil-am) intact; elevate photography presence and visual rhythm.

## Evidence on Hand

- `images/gilsangsa.jpg` — Gilsangsa temple hall, Seongbuk-dong, Seoul (Photo: 인문360, Ministry of Culture, Sports and Tourism).
- `images/bulilam.webp` — Bulil-am hermitage at Songgwangsa (Photo: The Travel News).
- Check internal navigation, fragments, asset paths, and Daily source links with `python3 tools/check_links.py`. For external sources, distinguish an incorrect destination from an access block. Check the title and edition on the destination as well as the HTTP response.
- No unverified portrait images may be added (Jeon Jae-woo portraits in other local folders lack reuse clearance).

## Product Principles

1. Let the photographs of Gilsangsa and Bulil-am carry space, scale, and cadence across the page rather than sitting inside cramped boxes.
2. Practice *musoyu* in layout: remove heavy borders, redundant boxes, and corporate chrome so typography, whitespace, and photography do the work.
3. Treat bilingual English and Korean (Hangul/Hanja) typography as equal, harmonious structural partners.
4. Keep every reading path, free PDF link, daily phrase copy action, and source citation effortless to reach and clean to print in greyscale.

## Editorial language

Use singular *they*, a neutral noun, or a natural plural when the Korean leaves a person’s gender open. Preserve meaningful distinctions in the original Korean and quote published English as printed. Ground interpretive notes in the Korean passage or edition cited, and credit a scholar or translator for their own reading.
