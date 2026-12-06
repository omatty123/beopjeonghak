#!/usr/bin/env python3
"""Build HTML reading pages for Pure and Fragrant essays from split PDFs + annotations.

Usage:
  python3 tools/build_pf_essays.py 10
  python3 tools/build_pf_essays.py --all
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parent.parent
ANNOTATIONS_PATH = ROOT / "tools" / "pf_annotations.json"


def _escape(text: str) -> str:
    return html.escape(text, quote=False)


def _extract_paragraphs(pdf_path: Path, keep_hyphens: set[str]) -> tuple[list[str], str]:
    """Extract ordered HTML paragraphs and the trailing source citation line from a PF split PDF."""
    doc = fitz.open(pdf_path)
    paragraphs: list[list[tuple[str, bool]]] = []  # each para = list of (line_html, ends_with_hyphen)
    source_line = ""

    for pno, page in enumerate(doc):
        blocks = page.get_text("dict")["blocks"]
        # Determine body left margin on this page (minimum x of 11.5pt body lines)
        body_xs = []
        for b in blocks:
            if b["type"] != 0:
                continue
            for line in b["lines"]:
                y = line["bbox"][1]
                if y < 40:
                    continue
                if any(10.5 <= s["size"] <= 12.5 and not (s["flags"] & 16) for s in line["spans"]):
                    body_xs.append(line["bbox"][0])
        if not body_xs:
            continue
        base_x = min(body_xs)

        for b in blocks:
            if b["type"] != 0:
                continue
            for line in b["lines"]:
                y = line["bbox"][1]
                x = line["bbox"][0]
                if y < 40:
                    continue  # running header / page number

                # Skip the essay H1 title on page 1 (14pt bold)
                if pno == 0 and y < 120 and any(s["size"] >= 13.0 for s in line["spans"]):
                    continue

                # Build HTML for the spans in this line
                segs: list[tuple[str, str]] = []  # (kind, text)
                for s in line["spans"]:
                    t = s["text"]
                    if not t:
                        continue
                    if s["size"] < 8.0 and t.strip().isdigit():
                        segs.append(("fn", t.strip()))
                    elif s["flags"] & 2:
                        segs.append(("em", t))
                    else:
                        segs.append(("txt", t))

                # Merge adjacent same-kind segments (e.g. italic words separated by italic/plain space)
                merged: list[tuple[str, str]] = []
                for kind, text in segs:
                    if merged and merged[-1][0] == kind:
                        merged[-1] = (kind, merged[-1][1] + text)
                    else:
                        merged.append((kind, text))

                # Merge "em + single-space txt + em" into one continuous <em> span
                compact: list[tuple[str, str]] = []
                i = 0
                while i < len(merged):
                    if (
                        i + 2 < len(merged)
                        and merged[i][0] == "em"
                        and merged[i + 1][0] == "txt"
                        and merged[i + 1][1].strip() == ""
                        and merged[i + 2][0] == "em"
                    ):
                        combined = merged[i][1] + merged[i + 1][1] + merged[i + 2][1]
                        merged[i + 2] = ("em", combined)
                        i += 2
                        continue
                    compact.append(merged[i])
                    i += 1

                line_html_parts: list[str] = []
                for kind, text in compact:
                    if kind == "fn":
                        num = html.escape(text)
                        line_html_parts.append(
                            f'<sup class="pf-fn"><a href="#note-{num}" id="ref-{num}" '
                            f'aria-label="Translator note {num}">{num}</a></sup>'
                        )
                    elif kind == "em":
                        # Normalize curly apostrophes inside text
                        clean = text.replace("'", "’")
                        line_html_parts.append(f"<em>{_escape(clean)}</em>")
                    else:
                        clean = text.replace("'", "’")
                        line_html_parts.append(_escape(clean))

                line_html = "".join(line_html_parts).strip()
                if not line_html:
                    continue

                # Detect right-aligned source citation line at end of essay (e.g. "<em>Throwing Away...</em> (1993)")
                if x > base_x + 60 and re.search(r"\(\d{4}\)", line_html):
                    source_line = line_html.replace("<em>", "<cite>").replace("</em>", "</cite>")
                    continue

                is_indented = (x - base_x) > 12.0
                if is_indented or not paragraphs:
                    paragraphs.append([])

                paragraphs[-1].append((line_html, line_html.endswith("-")))

    # Join lines inside each paragraph, resolving line-end hyphens carefully
    rendered_paras: list[str] = []
    for lines in paragraphs:
        buf = ""
        for idx, (lhtml, ends_hyphen) in enumerate(lines):
            if idx == 0:
                buf = lhtml
                continue
            if buf.endswith("-"):
                # Inspect the joined word across the hyphen
                m_prev = re.search(r"([A-Za-z-]+)-$", buf)
                m_next = re.match(r"^([A-Za-z]+)", lhtml)
                if m_prev and m_next:
                    candidate = f"{m_prev.group(1)}-{m_next.group(1)}".lower()
                    if candidate in keep_hyphens:
                        buf = buf + lhtml
                    else:
                        buf = buf[:-1] + lhtml
                else:
                    buf = buf + lhtml
            else:
                buf = buf + " " + lhtml
        # Clean multiple spaces created by PDF justification/spans
        buf = re.sub(r" {2,}", " ", buf).strip()
        # Normalize spaces right before </sup> or after punctuation
        buf = re.sub(r"\u2009+(<sup)", r"\1", buf)
        rendered_paras.append(buf)

    return rendered_paras, source_line



def _apply_inline_links(paragraphs: list[str], links: list[dict]) -> list[str]:
    """Link the first occurrence of each phrase in the essay (tags inside the phrase are allowed)."""
    done: set[int] = set()
    out = list(paragraphs)
    for li, link in enumerate(links):
        pattern = re.compile("(?:<[^>]+>)*".join(re.escape(ch) for ch in link["text"]))
        for pi, para in enumerate(out):
            for m in pattern.finditer(para):
                before = para[: m.start()]
                if before.count("<a ") > before.count("</a>"):
                    continue  # already inside a link
                if before.rfind("<") > before.rfind(">"):
                    continue  # inside a tag
                href = html.escape(link["url"], quote=True)
                out[pi] = (
                    para[: m.start()]
                    + f'<a class="pf-ext" href="{href}" target="_blank" rel="noopener">'
                    + m.group(0)
                    + "</a>"
                    + para[m.end():]
                )
                done.add(li)
                break
            if li in done:
                break
        if li not in done:
            raise SystemExit(f"inline link text not found: {link['text']!r}")
    return out

def _render_embed_card(embed: dict) -> str:
    eid = html.escape(embed["id"])
    tag = html.escape(embed.get("tag", "Listen"))
    title = html.escape(embed["title"])
    yt_id = html.escape(embed["youtube_id"])
    url = html.escape(embed["url"])
    caption = html.escape(embed.get("caption", ""))
    return (
        f'<details class="pf-listen" id="{eid}" data-youtube-id="{yt_id}" data-youtube-title="{title}">\n'
        f'  <summary>\n'
        f'    <span class="pf-listen-label">'
        f'<span class="pf-listen-tag">{tag}</span> '
        f'<span class="pf-listen-title">{title}</span>'
        f'</span>\n'
        f'    <span class="pf-listen-toggle">'
        f'<span class="state-open">Play</span>'
        f'<span class="state-close">Hide</span>'
        f'</span>\n'
        f'  </summary>\n'
        f'  <div class="pf-listen-body">\n'
        f'    <div class="pf-embed-frame" data-embed-slot></div>\n'
        f'    <p class="pf-listen-foot">{caption} '
        f'<a href="{url}" target="_blank" rel="noopener">Open on YouTube</a>.</p>\n'
        f'  </div>\n'
        f'  <p class="pf-listen-print">{tag}: {title} — {url}</p>\n'
        f'</details>'
    )


def build_essay(num_key: str, meta: dict) -> Path:
    pdf_path = ROOT / meta["pdf"]
    keep_hyphens = {w.lower() for w in meta.get("keep_hyphens", [])}
    paragraphs, source_line = _extract_paragraphs(pdf_path, keep_hyphens)

    paragraphs = _apply_inline_links(paragraphs, meta.get("inline_links", []))
    embeds = meta.get("embeds", [])
    used_embeds: set[str] = set()
    body_blocks: list[str] = []
    for p in paragraphs:
        body_blocks.append(f"      <p>{p}</p>")
        for emb in embeds:
            if emb["id"] not in used_embeds and emb["after_contains"] in p:
                body_blocks.append("      " + _render_embed_card(emb).replace("\n", "\n      "))
                used_embeds.add(emb["id"])

    if source_line:
        body_blocks.append(f'      <p class="pf-source-date">{source_line}</p>')

    # Notes section
    notes = meta.get("notes", {})
    notes_html = ""
    if notes:
        items = []
        for n_num, n_text in notes.items():
            esc_num = html.escape(str(n_num))
            esc_txt = _escape(n_text)
            items.append(
                f'        <li id="note-{esc_num}" value="{esc_num}">{esc_txt} '
                f'<a class="pf-note-back" href="#ref-{esc_num}" aria-label="Return to text">↩</a></li>'
            )
        notes_html = (
            '    <section class="pf-notes" id="notes" aria-labelledby="notes-heading">\n'
            '      <h2 id="notes-heading">Translator’s notes</h2>\n'
            '      <ol>\n'
            + "\n".join(items)
            + "\n      </ol>\n"
            "    </section>\n"
        )

    title_en = _escape(meta["title_en"])
    title_ko = _escape(meta["title_ko"])
    slug = meta["slug"]
    pdf_href = html.escape(meta["pdf"])
    ch_num = meta["chapter_num"]
    ch_title = _escape(meta["chapter_title"])
    pages = _escape(meta["pages"])
    src_book_en = _escape(meta["source_book_en"])
    src_book_page = html.escape(meta["source_book_page"])
    src_year = _escape(meta["source_year"])

    desc = (
        f"“{meta['title_en']}” ({meta['title_ko']}) by Beopjeong, translated by Matty Wegehaupt, "
        f"from Pure and Fragrant (Jogye Order of Korean Buddhism, 2021), pp. {meta['pages']}."
    )
    desc_attr = html.escape(desc, quote=True)

    built = {}
    for k, v in json.loads(ANNOTATIONS_PATH.read_text(encoding="utf-8")).items():
        built[Path(v["pdf"]).name] = v["slug"]

    def _page_or_pdf(link):
        if not link:
            return link
        name = Path(link["href"]).name
        if name in built:
            return {"label": link["label"].replace(" (PDF)", ""), "href": built[name]}
        return link

    prev_link = _page_or_pdf(meta.get("prev"))
    next_link = _page_or_pdf(meta.get("next"))
    pager_parts = []
    if prev_link:
        pager_parts.append(
            f'<a href="{html.escape(prev_link["href"])}">← {html.escape(prev_link["label"])}</a>'
        )
    pager_parts.append('<a href="pure-and-fragrant.html">All fifty essays</a>')
    if next_link:
        pager_parts.append(
            f'<a href="{html.escape(next_link["href"])}">{html.escape(next_link["label"])} →</a>'
        )

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="light">
  <title>{title_en} · Pure and Fragrant | Beopjeonghak</title>
  <meta name="description" content="{desc_attr}">
  <meta property="og:title" content="{title_en} · Pure and Fragrant | Beopjeonghak">
  <meta property="og:description" content="{desc_attr}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="https://beopjeonghak.vercel.app/{slug}">
  <meta property="og:image" content="https://beopjeonghak.vercel.app/images/books/pure-and-fragrant.jpg">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title_en} · Pure and Fragrant | Beopjeonghak">
  <meta name="twitter:description" content="{desc_attr}">
  <meta name="twitter:image" content="https://beopjeonghak.vercel.app/images/books/pure-and-fragrant.jpg">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="styles.css">
  <link rel="stylesheet" href="archive.css">
  <link rel="stylesheet" href="pf-essay.css">
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <script>document.documentElement.dataset.season=["winter","winter","spring","spring","spring","summer","summer","summer","autumn","autumn","autumn","winter"][new Date().getMonth()]</script><div class="wrap site-banner-wrap"><div class="site-banner" role="img" aria-label="Bulil-am hermitage below the ridges of Jogye-san, illustration">
      <p class="site-title"><a href="index.html">Beopjeonghak <span class="ko" lang="ko">법정학</span></a></p>
    </div></div>
    <div class="wrap masthead">
      <nav class="site-nav" aria-label="Primary">
        <ul>
          <li><a href="collections.html">Books</a></li>
          <li><a href="writings.html" aria-current="location">Writings</a></li>
          <li><a href="biography.html">Biography</a></li>
          <li><a href="media.html">Media</a></li>
          <li><a href="daily.html">Daily Phrases</a></li>
          <li><a href="research.html">Research</a></li>
          <li><a href="news.html">News</a></li>
          <li><a href="sources.html">Sources</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main id="main" class="wrap pf-main">
    <nav class="pf-crumb" aria-label="Breadcrumb">
      <a href="pure-and-fragrant.html">← Back to Pure and Fragrant</a>
      <span aria-hidden="true">·</span>
      <a href="corpus-map.html">Corpus map</a>
      <span aria-hidden="true">·</span>
      <a href="index.html">Beopjeonghak</a>
    </nav>

    <header class="pf-head">
      <h1>{title_en} <span class="ko" lang="ko">{title_ko}</span></h1>
      <p class="pf-meta">Beopjeong · Translated by Matty Wegehaupt · <a href="pure-and-fragrant.html"><cite>Pure and Fragrant</cite></a> (2021), Chapter {ch_num}: {ch_title}, pp. {pages} · First published in <a href="{src_book_page}"><cite>{src_book_en}</cite></a> ({src_year}) · <a href="{pdf_href}">Open PDF</a></p>
    </header>

    <article class="pf-article" aria-label="{title_en}">
{chr(10).join(body_blocks)}
    </article>

{notes_html}    <nav class="pf-pager" aria-label="Essay navigation">
      {" ".join(pager_parts)}
    </nav>
  </main>
  <footer class="site-footer" aria-hidden="true"></footer>
  <script>
    document.querySelectorAll("details.pf-listen[data-youtube-id]").forEach((card) => {{
      card.addEventListener("toggle", () => {{
        if (!card.open) return;
        const slot = card.querySelector("[data-embed-slot]");
        if (!slot || slot.childElementCount > 0) return;
        const iframe = document.createElement("iframe");
        iframe.src = `https://www.youtube-nocookie.com/embed/${{card.dataset.youtubeId}}`;
        iframe.title = card.dataset.youtubeTitle || "Embedded YouTube recording";
        iframe.loading = "lazy";
        iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
        iframe.allowFullscreen = true;
        iframe.referrerPolicy = "strict-origin-when-cross-origin";
        slot.appendChild(iframe);
      }});
    }});
  </script>
</body>
</html>
"""

    out_path = ROOT / slug
    out_path.write_text(page_html, encoding="utf-8")
    return out_path


def main() -> int:
    data = json.loads(ANNOTATIONS_PATH.read_text(encoding="utf-8"))
    args = sys.argv[1:]
    if not args or "--all" in args:
        keys = list(data.keys())
    else:
        keys = args
    for k in keys:
        if k not in data:
            print(f"ERROR: essay {k!r} not in {ANNOTATIONS_PATH}", file=sys.stderr)
            return 1
        out = build_essay(k, data[k])
        print(f"Built {out.relative_to(ROOT)} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
