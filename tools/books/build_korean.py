"""Build the Korean book catalogue from the foundation's Korean witnesses.

Run with --corpus /path/to/beopjeong-corpus. The HTML pages are standalone
static site files. Korean contents follow the foundation’s copies.
"""
import argparse
import json
import re
from dataclasses import dataclass, field
from html import escape, unescape
from pathlib import Path

SITE = Path(__file__).resolve().parents[2]
SITE_URL = "https://beopjeonghak.vercel.app"
PDF = "https://www.buddhism.or.kr/board/file_down.php?baidx=290943"
PDF_MAP_PATH = Path(__file__).resolve().parent.parent / "pf_pdf_map.json"
PF_PDF_MAP = json.loads(PDF_MAP_PATH.read_text(encoding="utf-8")) if PDF_MAP_PATH.exists() else {}

def pf_href(pdf_page):
    return PF_PDF_MAP.get(str(pdf_page), f"{PDF}#page={pdf_page}")
# Printed page 1 begins on physical page 25 of the 2023 ebook served at this URL.
PDF_FRONT_MATTER_PAGES = 24

# These are positions in the Korean anthology, in the order of its fifty texts.
# The counterparts were checked by comparing the Korean essays in both volumes.
# A match denotes a text available in English, not a claim of first publication.
ANTHOLOGY_MATCHES = {
    46: [33], 65: [2, 27, 24, 37, 13, 8], 66: [1, 33, 12],
    67: [4, 11, 28, 17], 68: [3, 35, 44, 49, 25, 16],
    71: [36, 10, 38, 46, 20, 29, 5], 72: [6, 32, 47, 39, 14, 21, 26],
    73: [43, 18, 40, 50], 77: [22, 7, 48, 41, 31, 15],
    79: range(1, 51),
}
PRINT_PAGES = (
    43, 45, 50, 56, 60, 66, 72, 78, 84, 90, 96,
    105, 110, 116, 119, 124, 130, 135, 140, 146, 152, 155,
    165, 174, 179, 183, 188, 193, 204, 210, 213, 218,
    229, 232, 236, 241, 248, 252, 256, 261, 266,
    275, 277, 282, 286, 289, 293, 300, 304, 309,
)
# Page 313 of the published 2021 English bibliography gives these book-title translations.
PUBLISHED_CATALOGUE_TITLES = {46, 63, 65, 66, 67, 68, 71, 72, 73, 77}
# The table of contents of the 2006 Samtoh travel edition groups the forty
# dispatches into these eight parts. Each number is the printed opening page.
INDIA_PART_PAGES = (
    (15, 22), (30, 35, 42, 49, 53), (62, 67, 74, 81, 88),
    (96, 101, 108, 115, 122, 128, 135), (142, 149, 156, 161, 168),
    (176, 181, 188, 195, 199), (208, 213, 220, 227, 234, 241),
    (248, 253, 260, 267, 274),
)
GENRE = {
    51: "Biography", 64: "Buddhist teachings", 69: "Scripture and commentary",
    70: "Travel writing", 74: "Korean translation of the Dhammapada",
    76: "Korean translation of the Sutta Nipāta", 79: "Selected essays",
    80: "Dharma talks", 81: "Dharma talks", 83: "Selected teachings",
}
CONTENTS_NOTES = {
    64: 'The digital edition includes the December 2002 preface. The fourteen sections below follow its contents page.',
    65: 'The contents include both the original preface and the preface to the 2001 revision.',
    66: 'The contents follow the revised Korean edition and include its December 2001 preface.',
    69: 'The Korean digital edition opens with the preface to the 2002 revision.',
    70: 'Korean titles follow the foundation’s digital text. The eight parts and the page numbers are from the '
        '<a href="https://www.yes24.com/product/goods/2117597">2006 Samtoh edition</a>.',
    74: 'Titles and printed page numbers come from the Korean contents page, which includes the preface to the 1999 revision.',
    76: 'The titles and page numbers below follow the Korean contents page of the Ire edition, with a preface dated July 1999.',
    67: 'The Korean contents page lists <span lang="ko">「그 지역을 떠나보라」</span>. '
        'The digital reader has no separate menu entry for this essay.',
    71: 'The section headings, essay titles and order follow the Korean digital reader’s menu.',
    72: 'The Korean contents page lists <span lang="ko">「광복절에 생각한다」</span>, which has no separate '
        'entry in the reading menu. Farther on, the contents page gives <span lang="ko">「다 이야기」</span> '
        'where the menu gives <span lang="ko">「차 이야기」</span>. The list below follows the contents page.',
    80: 'The titles follow the Korean digital reader. Dates and occasions appear as given at the head of each talk.',
    81: 'The titles and order follow the Korean digital reader’s menu. Dates and occasions appear as given '
        'at the head of each talk.',
}
PREFACE_COUNT = {46: 0, 51: 1, 64: 1, 65: 2, 66: 2, 67: 2, 68: 2,
                 69: 1, 70: 2, 71: 2, 72: 1, 73: 1, 74: 2, 76: 1,
                 77: 0, 79: 1, 80: 1, 81: 1, 82: 1, 83: 1}


def clean_html(text):
    return unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", text)).strip()


def title_key(title):
    return re.sub(r"\s", "", title)


def read_shelf():
    markup = (SITE / "collections.html").read_text()
    shelf = {}
    for item in re.findall(r"<li\b[^>]*>(.*?)</li>", markup, re.S):
        page_link = re.search(r'href="book-(\d+)\.html"', item)
        if not page_link:
            continue
        number = int(page_link[1])
        english = re.search(r'<span class="catalog-english"[^>]*>(.*?)</span>', item, re.S)
        imprint = re.search(r'<span class="catalogue-meta"[^>]*>(.*?)</span>', item, re.S)
        if not english or not imprint:
            raise ValueError(f"Missing shelf bibliography for book {number}")
        shelf[number] = (clean_html(english[1]), clean_html(imprint[1]))
    if set(shelf) != set(PREFACE_COUNT):
        raise ValueError("The shelf and the Korean book index disagree")
    return shelf


@dataclass
class Group:
    label: str
    korean: bool = True
    rows: list = field(default_factory=list)


def contents(book):
    number = book["seq"]
    titles = [row["title"].strip() for row in book["toc"] if row["title"].strip() != "차례"]
    count = PREFACE_COUNT[number]
    pref = Group("Prefaces" if count > 1 else "Preface", False, [(t, "") for t in titles[:count]])
    groups = [pref] if pref.rows else []
    leaf = next((r["message"] for r in book["content"] if r["toc"].strip() == "차례"), "")
    lines = [clean_html(s) for s in leaf.splitlines() if clean_html(s)]
    # These editions separate part titles from essays on the contents leaf,
    # even when an essay and its part have the same name.
    if number in (65, 66, 67):
        for line in lines[count:]:
            if "/" not in line:
                groups.append(Group(line))
            else:
                groups[-1].rows.extend((t.strip(), "") for t in line.split("/") if t.strip())
    elif number in (68, 72, 73):
        for line in lines[count:]:
            if line.startswith(("-", "<")):
                groups.append(Group(line.lstrip("-<").rstrip(">").strip()))
            else:
                groups[-1].rows.append((line, ""))
    elif number in (64, 76, 77, 79):
        if number == 76:
            pref.rows = [parse_page(lines[0])]
        for line in lines:
            if re.match(r"^\d+\.\s*", line):
                groups.append(Group(line))
            elif number == 76 and line.startswith("-"):
                if groups[-1].label != "End matter":
                    groups.append(Group("End matter", False))
                title, page = parse_page(line.lstrip("-").strip())
                groups[-1].rows.append((title, page))
            elif groups and groups[-1] is not pref:
                title, page = parse_page(line.lstrip("-").strip())
                groups[-1].rows.append((title, page))
    elif number == 74:
        # Title spellings and page numbers follow this edition's contents leaf.
        pref.rows = [parse_page(line) for line in lines[:count]]
        groups.append(Group("Chapters", False, [parse_page(line) for line in lines[count:-1]]))
        groups.append(Group("Notes", False, [parse_page(lines[-1])]))
    elif number == 70:
        dispatches = titles[count:]
        if len(dispatches) != sum(map(len, INDIA_PART_PAGES)):
            raise ValueError("The Korean travel text and the 2006 contents page disagree")
        start = 0
        for part, pages in enumerate(INDIA_PART_PAGES, start=1):
            section_titles = dispatches[start:start + len(pages)]
            groups.append(Group(f"Part {part}", False, [
                (title, f"p. {page}") for title, page in zip(section_titles, pages)
            ]))
            start += len(pages)
    elif number == 71:
        for row in book["toc"]:
            sort = row["sort"]
            if sort <= 3:
                continue
            if sort in (4, 15, 33, 42, 50):
                groups.append(Group(row["title"].strip()))
            else:
                groups[-1].rows.append((row["title"].strip(), ""))
    elif number in (80, 81):
        groups.append(Group("Dharma talks", False))
        for row in book["content"]:
            name = row["toc"].strip()
            if name in titles[:count] or name == "차례":
                continue
            heading = re.match(r"\s*<p[^>]*>([^<]*)</p>", row["message"])
            date = clean_html(heading[1]) if heading and re.match(r"\s*\d{4}년", heading[1]) else ""
            groups[-1].rows.append((name, date))
    else:
        label = {51: "Chapters", 69: "Chapters",
                 83: "Chapters"}.get(number, "Essays")
        groups.append(Group(label, False, [(name, "") for name in titles[count:]]))
    if not groups or any(not g.rows for g in groups):
        raise ValueError(f"Empty contents section in {number}")
    return groups


def parse_page(line):
    title, separator, page = line.rpartition("/")
    return (title.strip(), f"p. {page.strip()}") if separator and page.strip().isdigit() else (line, "")


def text_link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'


def edition_html(records):
    rows = []
    for record in records:
        citation = text_link(record["url"], record.get("source") or "Source") if record.get("url") else ""
        rows.append(f'<dt>{escape(record["label"])}</dt><dd>{escape(record["text"])} {citation}</dd>')
    return '<dl class="edition-list">' + "\n".join(rows) + '</dl>'


def render_contents(groups, translations, reading_notes):
    used = set()
    result = []
    for i, section in enumerate(groups):
        lang = ' lang="ko"' if section.korean else ""
        rows = []
        for title, location in section.rows:
            qualifier = f' <small class="toc-cite">{escape(location)}</small>' if location else ""
            key = title_key(title)
            if key in translations:
                english, page = translations[key]
                href = pf_href(page + PDF_FRONT_MATTER_PAGES)
                qualifier += f' <small class="toc-cite">{text_link(href, f"{english} · p. {page}")}</small>'
            if key in reading_notes:
                note = reading_notes[key]
                link = text_link(note["url"], note["label"])
                qualifier += f' <small class="toc-cite">Reading note · {link}</small>'
            used.add(key)
            rows.append(f'<li><span lang="ko">{escape(title)}</span>{qualifier}</li>')
        result.append(f'<details class="toc-part" id="contents-{i+1}"' + (" open>" if i == 0 else ">") +
                      f'<summary><span{lang}>{escape(section.label)}</span></summary>\n<ol>\n' +
                      "\n".join(rows) + '\n</ol></details>')
    if not used.issuperset(translations):
        raise ValueError("A Korean anthology counterpart is absent from the contents")
    if not used.issuperset(reading_notes):
        raise ValueError("A reading note has no matching Korean contents entry")
    return "\n".join(result)


def cover_figure(src, alt, caption):
    referrer = ' referrerpolicy="no-referrer"' if src.startswith("https://") else ""
    src = escape(src, quote=True)
    return (f'<figure class="book-cover"><a class="cover-frame" href="{src}"{referrer}>'
            f'<img src="{src}"{referrer} alt="{escape(alt, quote=True)}"></a>'
            f'<figcaption>{caption}</figcaption></figure>')


def cover_gallery(number, korean, imprint, historical, source_record):
    reader = f"http://ebook.cafe24app.com/book/{number}"
    digital_caption = ('<strong>Digital edition</strong> ' +
                       text_link(reader, "Malgo Hyanggiropge Foundation"))
    image = f"images/books/ko-{number}.jpg"
    if not historical or not historical.get("src"):
        if source_record:
            note = text_link(source_record, "See the print cover in the catalogue record.")
        else:
            publisher, year = imprint.split(", ", 1)
            note = escape(f"An image of the {year} {publisher} edition awaits verification.")
        caption = f'{digital_caption}<span class="cover-note">{note}</span>'
        return cover_figure(image, f"Digital edition of {korean}", caption)
    source = text_link(historical["source_url"], historical["credit"])
    label = escape(" · ".join(filter(None, (historical["edition"], historical["date"]))))
    historical_caption = f'<strong>{label}</strong> {source}'
    if historical.get("note"):
        historical_caption += f'<span class="cover-note">{escape(historical["note"])}</span>'
    if historical.get("related_edition"):
        record = historical["related_edition"]
        historical_caption += f'<span class="cover-note">{text_link(record["url"], record["label"])}</span>'
    first = cover_figure(historical["src"], historical["alt"], historical_caption)
    digital = cover_figure(image, f"Digital edition of {korean}", digital_caption)
    return f'<div class="book-gallery" role="group" aria-label="Book covers">{first}\n{digital}</div>'


def render(book, shelf_entry, editorial, historical, anthology, header):
    number = book["seq"]
    korean = book["title"]
    english, imprint = shelf_entry
    genre = GENRE.get(number, "Essay collection")
    reader = f"http://ebook.cafe24app.com/book/{number}"
    image = f"images/books/ko-{number}.jpg"
    page = f"book-{number}.html"
    title = f"{korean} · {english} | Beopjeonghak"
    description = editorial.get("description") or f"Publication history and Korean contents of {english}."
    groups = contents(book)
    reading_notes = {title_key(title): note for title, note in editorial.get("reading_notes", {}).items()}
    history = editorial["history"]
    gallery = cover_gallery(number, korean, imprint, historical, editorial.get("original_cover_url"))
    hero_class = "book-hero has-cover-pair" if historical and historical.get("src") else "book-hero"
    sources = "\n".join(f'<li>{text_link(s["url"], s["label"])}</li>' for s in editorial["sources"])
    translations = {
        title_key(anthology[pos - 1]["title_ko"]): (anthology[pos - 1]["title_en"], PRINT_PAGES[pos - 1])
        for pos in ANTHOLOGY_MATCHES.get(number, ())
    }
    contents_note = CONTENTS_NOTES.get(number, "Titles and order follow the foundation’s Korean digital edition.")
    english_note = ""
    if translations:
        english_note = (' <span>English titles link to their opening pages in Matty Wegehaupt’s published translation, '
                        '<a href="pure-and-fragrant.html"><cite>Pure and Fragrant</cite></a> (2021).</span>')
    nav = ('<a href="#history">Publication history</a> <a href="#contents">Korean contents</a> '
           '<a href="#sources">Sources</a>')
    title_label = ""
    if number in PUBLISHED_CATALOGUE_TITLES:
        title_label = f' <small class="toc-cite">{text_link(pf_href(313 + PDF_FRONT_MATTER_PAGES), "Title in the 2021 English bibliography")}</small>'
    elif number not in (76, 79):
        title_label = ' <small class="toc-cite">Working English title</small>'
    return f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:type" content="article"><meta property="og:url" content="{SITE_URL}/{page}">
<meta property="og:image" content="{SITE_URL}/{image}"><meta name="twitter:card" content="summary">
<meta name="twitter:image" content="{SITE_URL}/{image}">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="styles.css"><link rel="stylesheet" href="book-page.css"><link rel="stylesheet" href="archive.css">
</head>
<body id="top"><a class="skip-link" href="#main">Skip to content</a>
{header}
<main class="book-main wrap" id="main">
<nav class="book-breadcrumb" aria-label="Breadcrumb"><a href="collections.html">Books</a> / <span lang="ko">{escape(korean)}</span></nav>
<section class="{hero_class}" aria-labelledby="book-title">
{gallery}
<div class="book-heading"><p class="book-year">{escape(genre)} · {escape(imprint)}</p>
<h1 id="book-title" lang="ko">{escape(korean)}</h1><p class="book-title-en">{escape(english)}{title_label}</p>
<p class="book-lede">{escape(editorial.get("description", ""))}</p>
<nav class="book-sections" aria-label="On this page">{nav}</nav>
<p>{text_link(reader, "Read the Korean book")}</p></div></section>
<div class="book-body"><div class="book-prose">
<section class="book-section" id="history"><h2>Publication history</h2>
{edition_html(history)}</section>
<section class="book-section" id="contents"><h2>Korean contents</h2>
<p>{contents_note}{english_note}</p>
{render_contents(groups, translations, reading_notes)}</section>
</div><aside class="book-aside"><h2 id="sources">Sources</h2><ul>{sources}</ul></aside></div>
<footer class="book-foot"><a href="collections.html">Return to Books</a></footer></main>
</body></html>
"""


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--corpus", type=Path, required=True)
    cli.add_argument("--editions", type=Path, default=Path(__file__).with_name("korean-editions.json"))
    args = cli.parse_args()
    shelf = read_shelf()
    editions = json.loads(args.editions.read_text())
    covers = json.loads(Path(__file__).with_name("covers.json").read_text())
    aligned = {}
    for line in (args.corpus / "data/align-pf.jsonl").read_text().splitlines():
        x = json.loads(line)
        aligned[x["essay"]] = {"title_ko": x["title_ko"], "title_en": x["title_en"]}
    if sorted(aligned) != list(range(50)):
        raise ValueError("Incomplete published English anthology title index")
    nav_page = (SITE / "standing-people.html").read_text()
    header = re.search(r"<header\b.*?</header>", nav_page, re.S)[0]
    for number, entry in sorted(shelf.items()):
        path = args.corpus / "raw/korean" / f"{number}.json"
        book = json.loads(path.read_text())
        rendered = render(book, entry, editions[str(number)], covers.get(str(number)), aligned, header)
        (SITE / f"book-{number}.html").write_text(rendered)


if __name__ == "__main__":
    main()
