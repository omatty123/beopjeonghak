# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

English-speaking readers, students, scholars, and curious visitors encountering the Korean Buddhist monk and essayist Beopjeong Seunim (법정 스님 · 法頂 · 1932–2010), his writings on *musoyu* (무소유, non-possession), his biography, and current Korean scholarship and news.

## Product Purpose

Beopjeonghak (`https://beopjeonghak.vercel.app/`) is the public, non-commercial English-language hub for Beopjeong Seunim and Beopjeong-hak (법정학), maintained by Matty Wegehaupt (오상진, Professor of East Asian History at Lawrence University and translator of both English collections). It gathers his two English collections (including free official PDF distribution of *Pure and Fragrant*), a list of eleven key Korean books, a daily phrase with copy interaction and link to `@BeopjeongSeunim` on X, a concise biography and timeline linking to the fuller map/timeline site, Korean press news updates, and complete source citations.

Success means the page honors the stillness, clarity, and beauty of Beopjeong's world — giving the photography of Gilsangsa and Bulil-am real presence and visual rhythm — while remaining crisp, legible, deeply grounded in source citations, and clean to read and print.

## Positioning

Non-commercial *beopbosi* (법보시, Dharma giving) scholarship and literature hub maintained by Beopjeong's English translator. Every biographical and press claim is directly sourced; the official Jogye Order free PDF of *Pure and Fragrant* is given freely without commercial branding or filler copy.

## Operating Context

Single-page static website hosted on Vercel from `omatty123/beopjeonghak` (local clone at `/Users/wegehaum/workspaces/beopjeonghak`). Read on desktop and mobile browsers, and printed in black-and-white.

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
- All verified links: Jogye Order free PDF (`buddhism.or.kr`), `@BeopjeongSeunim` on X, Korea Policy Briefing, `omatty123.github.io/beopjeong-site/`, Korean press articles (BBS, 불교IN, 불교신문, Kyobo crowdfunding), and `banglangdang.vercel.app`.
- No unverified portrait images may be added (Jeon Jae-woo portraits in other local folders lack reuse clearance).

## Product Principles

1. Let the photographs of Gilsangsa and Bulil-am carry space, scale, and cadence across the page rather than sitting inside cramped boxes.
2. Practice *musoyu* in layout: remove heavy borders, redundant boxes, and corporate chrome so typography, whitespace, and photography do the work.
3. Treat bilingual English and Korean (Hangul/Hanja) typography as equal, harmonious structural partners.
4. Keep every reading path, free PDF link, daily phrase copy action, and source citation effortless to reach and clean to print in greyscale.

## Editorial language

Use singular *they*, a neutral noun, or a natural plural when the Korean leaves a person’s gender open. Preserve meaningful distinctions in the original Korean and quote published English as printed. Ground interpretive notes in the Korean passage or edition cited, and credit a scholar or translator for their own reading.
