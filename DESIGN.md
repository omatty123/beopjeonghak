# Design System — Beopjeonghak (`beopjeonghak.vercel.app`)

Visual world: **Seoul Exhibition Monograph** (MMCA Seoul & Leeum architecture catalog aesthetic).

## Core Principles

- **Pure white ground (`#ffffff`)**: No dark mode, no beige paper, no grey box clutter, no drop-shadows.
- **Photography carries scale and rhythm**: Unframed gallery plates punctuate the scroll—entering through Matty's sunlit bamboo gate at Bulil-am, turning to panoramic Gilsangsa in Biography, and closing with his Bulil-am hermitage visit in About.
- **Strict sans-serif bilingual typography**: Pretendard Variable (designed for harmonious Hangul + Latin rhythm) with crisp system sans fallbacks. Zero serif fonts.
- **Restrained monochrome + single temple-pine accent**: Near-black ink (`#121413`), slate secondary ink (`#4a504d`), hairline dividers (`#e4e6e3`), and deep pine (`#1f3b2e`) reserved for primary CTAs and links.
- **Monochrome B&W print fidelity**: Clean `@media print` styling preserves legibility and section cohesion in black and white.

## Design Tokens

| Token | Value | Role |
|---|---|---|
| `--paper` | `#ffffff` | Page ground |
| `--paper-subtle` | `#f7f7f5` | Daily Phrase inset plate, image loading surface |
| `--ink` | `#121413` | Primary headings and body copy (18.6:1 contrast on white) |
| `--ink-secondary` | `#4a504d` | Secondary body copy, Korean subtitles (8.1:1 contrast) |
| `--ink-tertiary` | `#636a66` | Captions, dates, tabular chapter numbers (5.4:1 contrast) |
| `--rule` | `#e4e6e3` | Hairline structural dividers |
| `--rule-strong` | `#121413` | Footer anchor rule |
| `--pine` | `#1f3b2e` | Links, primary PDF button, focus rings (12.4:1 contrast on white) |
| `--pine-hover` | `#14291f` | Interactive hover state |
| `--pine-tint` | `#f1f5f3` | Outline button hover, active reader TOC item |

## Typography & Layout Rhythm

- Root scale: `rem`-based fluid scale using `clamp()` (max ≤ 2.5× min for WCAG 200% zoom).
- Headings: `text-wrap: balance`, tracking `-0.02em` to `-0.025em`.
- Running prose: `text-wrap: pretty`, `max-width: 56ch–62ch`, `line-height: 1.65–1.8`.
- Tabular numerals (`font-variant-numeric: tabular-nums`) on years, dates, chapter numbers, and page indices.
- Grid container: `max-width: 75rem` (`1200px`), responsive gutter `clamp(1.25rem, 3.5vw, 3rem)`, 12-column asymmetrical gallery spreads collapsing cleanly to 1 column below `900px`.

## Shipping Assets & Provenance

- `images/bulilam-gate.jpg` — Bamboo gate and sunlit stone path at Bulil-am hermitage, Songgwangsa (Personal photograph by Matty Wegehaupt; provenance embedded via JPEG COM).
- `images/gilsangsa.jpg` — Gilsangsa temple hall, Seongbuk-dong, Seoul (Photo: 인문360, Ministry of Culture, Sports and Tourism; provenance embedded).
- `images/bulilam-visit.jpg` — At Bulil-am hermitage, Songgwangsa (Personal photograph by Matty Wegehaupt; provenance embedded).
- `favicon.svg` — Custom crisp sans-serif `법` emblem in `#1f3b2e` pine frame on `#ffffff`.
