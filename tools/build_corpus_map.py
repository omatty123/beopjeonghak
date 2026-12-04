#!/usr/bin/env python3
"""Build corpus-map.html from the Beopjeong corpus data and verified Korean bibliography.

Usage:
  python3 tools/build_corpus_map.py [--corpus /path/to/beopjeong-corpus]

Writes:
  corpus-map.html
"""
import argparse
import collections
import json
import re
import sys
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SITE_URL = "https://beopjeonghak.vercel.app"
CLEAN94_BIB = "http://beopjeong.clean94.or.kr/content/page13"
PF_PDF = "https://www.buddhism.or.kr/board/file_down.php?baidx=290943"
PF_FRONT_MATTER = 24
PF_PDF_MAP = json.loads((SITE / "tools/pf_pdf_map.json").read_text(encoding="utf-8")) if (SITE / "tools/pf_pdf_map.json").exists() else {}

sys.path.insert(0, str(SITE / "tools/books"))
import build_korean as bk  # noqa: E402


def norm_key(text: str) -> str:
    return re.sub(r"[\s'‘’\"“”·.,?!()\[\]「」『』\-—–]+", "", text or "")


# Verified Korean books printed in Beopjeong's lifetime plus the 2011 posthumous letters volume.
# Sources: Malgo Hyanggiropge Foundation bibliography (beopjeong.clean94.or.kr/content/page13),
# collections.html / korean-editions.json, Pure and Fragrant (2021) bibliography, Yeo Taedong (2021).
BOOK_GROUPS = [
    (
        "essays",
        "Essay Collections",
        "산문집",
        "",
        [
            {"seq": 66, "year": "1973", "ko": "영혼의 모음", "en": "The Sound of Souls", "pub": "Dongseo Munhwawon"},
            {"seq": 46, "year": "1976", "ko": "무소유", "en": "Without Possession", "pub": "Beomusa"},
            {"seq": 63, "year": "1978", "ko": "서 있는 사람들", "en": "Standing People", "pub": "Samtoh (2001 rev.)", "page": "standing-people.html"},
            {"seq": 65, "year": "1983", "ko": "산방한담", "en": "Quiet Chats in a Mountain Cabin", "pub": "Samtoh"},
            {"seq": 68, "year": "1986", "ko": "물소리 바람소리", "en": "Sound of Water, Sound of Wind", "pub": "Samtoh"},
            {"seq": 67, "year": "1989", "ko": "텅 빈 충만", "en": "Totally Empty Abundance", "pub": "Samtoh"},
            {"seq": 71, "year": "1993", "ko": "버리고 떠나기", "en": "Throwing Away and Leaving Behind", "pub": "Samtoh"},
            {"seq": 72, "year": "1996", "ko": "새들이 떠나간 숲은 적막하다", "en": "The Forest the Birds Have All Left Is So Lonely", "pub": "Samtoh"},
            {"seq": 77, "year": "1999", "ko": "오두막 편지", "en": "Letters from the Cabin", "pub": "Ire"},
            {"seq": 73, "year": "2004", "ko": "홀로 사는 즐거움", "en": "The Pleasure of Living Alone", "pub": "Samtoh"},
            {"seq": 82, "year": "2008", "ko": "아름다운 마무리", "en": "A Beautiful Ending", "pub": "Munhak ui Sup"},
        ],
    ),
    (
        "talks",
        "Dharma Talks",
        "법문집",
        "",
        [
            {"seq": 80, "year": "2009", "ko": "일기일회", "en": "One Time, One Meeting", "pub": "Munhak ui Sup"},
            {"seq": 81, "year": "2009", "ko": "한 사람은 모두를 모두는 한 사람을", "en": "One for All, All for One", "pub": "Munhak ui Sup"},
        ],
    ),
    (
        "selections",
        "Selections, Aphorisms & Lectures",
        "선집 · 잠언 · 강론",
        "Grouped to match Books (collections.html). Titles marked Print only appear in the foundation bibliography and print catalog records without a foundation digital edition.",
        [
            {"seq": 64, "year": "1982", "ko": "말과 침묵", "en": "Words and Silence", "pub": "Samtoh"},
            {"seq": 69, "year": "1990", "ko": "그물에 걸리지 않는 바람처럼", "en": "Like the Wind Not Caught in a Net (Sutta Nipāta lectures)", "pub": "Samtoh"},
            {"seq": 83, "year": "1998", "ko": "산에는 꽃이 피네", "en": "Flowers Bloom on the Mountain", "pub": "Dongjjok Nara"},
            {
                "year": "2001",
                "ko": "봄 여름 가을 겨울",
                "en": "Spring, Summer, Autumn, Winter (ed. Shiva Ryu)",
                "pub": "Ire",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Seasonal anthology compiled by Shiva Ryu from Beopjeong’s writings.",
            },
            {"seq": 79, "year": "2006", "ko": "맑고 향기롭게", "en": "Pure and Fragrant (50 selected essays)", "pub": "Johwaroun Salm"},
            {
                "year": "2006",
                "ko": "살아 있는 것은 다 행복하라",
                "en": "May All Beings Be Happy (ed. Shiva Ryu)",
                "pub": "Johwaroun Salm",
                "page": "may-all-beings-be-happy.html",
                "status_override": "enonly",
                "source_url": "https://www.yes24.com/product/goods/1951050",
                "source_label": "YES24 Korean edition record",
                "note": "Matty Wegehaupt’s 2006 English translation (122 passages) is indexed in Search, with 107 passages aligned to Korean source essays across the 21 foundation digital volumes.",
            },
            {
                "year": "2010",
                "ko": "법정 스님의 내가 사랑한 책들",
                "en": "The Books I Have Loved",
                "pub": "Munhak ui Sup",
                "source_url": "https://www.yes24.com/Product/Goods/3724874",
                "source_label": "YES24 record (ISBN 978-89-93838-10-7)",
                "note": "Published March 3, 2010, compiling fifty books Beopjeong recommended in his essays and Dharma talks.",
            },
        ],
    ),
    (
        "travel",
        "Travel Writing",
        "여행서",
        "",
        [
            {"seq": 70, "year": "1991", "ko": "인도기행", "en": "A Journey in India", "pub": "Samtoh"},
        ],
    ),
    (
        "translations",
        "Scripture Translations, Compilations & Biography",
        "역서 · 편저 · 전기",
        "Three volumes are in the foundation digital reading room and search index; eight print volumes appear in the foundation bibliography only.",
        [
            {
                "year": "1962",
                "ko": "선가귀감 (깨달음의 거울)",
                "en": "Mirror of the Seon School (Seosan Hyujeong)",
                "pub": "Beoptongsa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Beopjeong’s Korean translation of Seosan’s Seonga gwigam.",
            },
            {
                "year": "1972",
                "ko": "불교성전",
                "en": "Buddhist Scriptures (chief compiler, co-authored)",
                "pub": "Dongguk Translation Center",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Anthology of sutras and patriarch sayings compiled under Beopjeong’s lead editorship at Dongguk Translation Center.",
            },
            {"seq": 76, "year": "1974", "ko": "숫타니파타", "en": "The Sutta Nipāta", "pub": "Jeongeumsa · Samtoh 1991"},
            {
                "year": "1975",
                "ko": "효봉어록 (曉峰語錄)",
                "en": "Recorded Sayings of Master Hyobong (co-edited)",
                "pub": "Jogyesan Samil-am",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Co-edited collection of the teachings of Beopjeong’s teacher Hyobong.",
            },
            {
                "year": "1984",
                "ko": "나누는 기쁨 — 보현행원품",
                "en": "The Joy of Sharing (Samantabhadra’s Vows)",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Korean translation and exposition of the Bohyeon haengwonpum from the Avatamsaka Sutra.",
            },
            {"seq": 74, "year": "1984", "ko": "진리의 말씀", "en": "Words of Truth: the Dhammapada", "pub": "Buril Chulpansa"},
            {"seq": 51, "year": "1984", "ko": "달이 일천강에 비치리", "en": "The Moon Shines on a Thousand Rivers: the life of Hyobong", "pub": "Buril Chulpansa"},
            {
                "year": "1988",
                "ko": "신역 화엄경",
                "en": "New Translation of the Avatamsaka Sutra",
                "pub": "Dongguk Translation Center · Ire 2003",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Excerpted Korean translation of core chapters of the Hwaeomgyeong.",
            },
            {
                "year": "1989",
                "ko": "밖에서 찾지 말라 — 보조선사 법어",
                "en": "Do Not Seek Outside (Dharma Words of Master Bojo Jinul)",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Korean rendering of Jinul’s Dharma teachings.",
            },
            {
                "year": "1990",
                "ko": "불타 석가모니",
                "en": "Shakyamuni Buddha (by Watanabe Shōkō, trans. Beopjeong)",
                "pub": "Samtoh",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Korean translation of Watanabe Shōkō’s biography of the Buddha.",
            },
            {
                "year": "1992",
                "ko": "인연 이야기",
                "en": "Stories of Dependent Origination",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Selected Buddhist parables with Beopjeong’s commentary.",
            },
        ],
    ),
    (
        "other-books",
        "Co-authored, Children’s & Posthumous Letters",
        "공저 · 어린이 편저 · 서간",
        "Print editions documented in the foundation bibliography and Yeo Taedong’s study of Beopjeong’s early letters; none are in the digital corpus.",
        [
            {
                "year": "1980",
                "ko": "아! 장준하 그 심지에 다시 불길을",
                "en": "Ah! Jang Junha (co-authored)",
                "pub": "Donggwang Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Memorial volume for democracy activist Jang Junha.",
            },
            {
                "year": "2002",
                "ko": "참 좋은 이야기",
                "en": "Truly Good Stories (children’s compilation)",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Children’s volume listed in the foundation bibliography.",
            },
            {
                "year": "2002",
                "ko": "참 맑은 이야기",
                "en": "Truly Clear Stories (children’s compilation)",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Children’s volume listed in the foundation bibliography.",
            },
            {
                "year": "2003",
                "ko": "법정 스님의 슬기로운 동화나라 1·2·3",
                "en": "Beopjeong’s Wise Fairy-Tale Land, vols. 1–3",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Three-volume children’s compilation listed in the foundation bibliography.",
            },
            {
                "year": "2004",
                "ko": "대화",
                "en": "Dialogues (co-authored)",
                "pub": "Samtoh",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Co-authored dialogue volume listed in the foundation bibliography.",
            },
            {
                "year": "2011",
                "ko": "마음하는 아우야!",
                "en": "Dear Younger Cousin (early letters, ed. Park Seong-jik)",
                "pub": "Nokyawon (posthumous)",
                "source_url": "https://www.e-jbs.org/archive/view_article?pid=jbs-17-1-164",
                "source_label": "Yeo Taedong study of the letters",
                "note": "Early letters to Beopjeong’s younger cousin from his initial monastic training, published posthumously in 2011.",
            },
        ],
    ),
]

# Essays Beopjeong removed from the 2001 revision of 서 있는 사람들 (standing-people.html)
WEB63_OMITTED_1978 = [
    "불교의 구원관",
    "호국불교",
    "장의불교",
    "벽돌을 갈아 거울을",
    "불교의 경제윤리",
]

# Cross-links from Korean book essays to earlier periodical/newspaper full bilingual pages on this site
SITE_ESSAY_TRANSLATIONS = {
    (63, norm_key("외화도 좋지만")): ("oehwa-1973.html#translation", "1973 Ssi’al EN"),
    (63, norm_key("파장")): ("pajang-1974.html#translation", "1974 Ssi’al EN"),
    (63, norm_key("제비꽃은 제비꽃답게")): ("jisik-1973.html#translation", "1973 Ssi’al EN"),
    (46, norm_key("그 여름에 읽은 책")): ("geu-yeoreum-1972.html#translation", "1972 Dong-A EN"),
    (66, norm_key("그 여름에 읽은 책")): ("geu-yeoreum-1972.html#translation", "1972 Dong-A EN"),
}

# PF anthology matches for web63 (Standing People) — verified from standing-people.html + align-pf.jsonl
WEB63_PF_POSITIONS = [9, 19, 23, 30, 34, 42, 45]


def parse_web63_groups():
    """Read Standing People's canonical Korean contents groups from standing-people.html."""
    html_text = (SITE / "standing-people.html").read_text(encoding="utf-8")
    groups = []
    for summary, body in re.findall(
        r'<details class="toc-part"[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>',
        html_text,
        re.S,
    ):
        rows = [bk.clean_html(t) for t in re.findall(r'<th scope="row" lang="ko">(.*?)</th>', body)]
        if not rows:
            continue
        label = bk.clean_html(summary)
        groups.append((label, [(r, "") for r in rows], False))
    groups.append(("Omitted from 2001 revision (1978 first edition only)", [(t, "") for t in WEB63_OMITTED_1978], True))
    return groups


def parse_writings_periodicals(indexed_works):
    """Parse Ssi'al-ui Sori, Dong-A Ilbo, and Daehan Bulgyo pieces directly from writings.html."""
    html_text = (SITE / "writings.html").read_text(encoding="utf-8")

    def extract_section(sec_id):
        m = re.search(rf'<section id="{sec_id}".*?</section>', html_text, re.S)
        if not m:
            return []
        items = []
        for tr in re.findall(r"<tr>(.*?)</tr>", m.group(0), re.S):
            m_ko = re.search(r'href="([^"#]+)#original"[^>]*>(.*?)</a>', tr, re.S)
            m_en = re.search(r'href="([^"#]+)#translation"[^>]*>(.*?)</a>', tr, re.S)
            m_td = re.search(r"<td>(.*?)</td>", tr, re.S)
            if not m_ko or not m_en:
                continue
            slug = m_ko.group(1).replace(".html", "")
            items.append({
                "slug": slug,
                "href": m_ko.group(1),
                "ko": bk.clean_html(m_ko.group(2)),
                "en": bk.clean_html(m_en.group(2)),
                "issue": bk.clean_html(m_td.group(1)) if m_td else "",
                "indexed": (slug, "ko") in indexed_works and (slug, "en") in indexed_works,
            })
        return items

    return extract_section("list"), extract_section("newspaper"), extract_section("daehan-bulgyo")


def seg_bar_html(parts, cls="seg-bar"):
    total = sum(v for _, v in parts)
    if total <= 0:
        return f'<div class="{cls}" aria-hidden="true"><span class="seg-missing" style="width:100%"></span></div>'
    spans = []
    for name, val in parts:
        if val > 0:
            pct = (val / total) * 100
            spans.append(f'<span class="seg-{name}" style="width:{pct:.2f}%"></span>')
    return f'<div class="{cls}" aria-hidden="true">' + "".join(spans) + "</div>"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--corpus", type=Path, default=Path.home() / "workspaces/beopjeong-corpus")
    args = cli.parse_args()
    corpus_dir = args.corpus

    # 1. Load indexed works from corpus.jsonl
    corpus_rows = [json.loads(l) for l in (corpus_dir / "data/corpus.jsonl").open(encoding="utf-8") if l.strip()]
    indexed_works = {(r["work"], r["lang"]) for r in corpus_rows}
    ko_indexed_works = {w for w, l in indexed_works if l == "ko"}
    en_indexed_works = {w for w, l in indexed_works if l == "en"}

    # 2. Load Pure and Fragrant (50 aligned essays)
    pf_aligned = {}
    for line in (corpus_dir / "data/align-pf.jsonl").open(encoding="utf-8"):
        x = json.loads(line)
        pf_aligned[x["essay"]] = (x["title_ko"], x["title_en"])

    # 3. Load May All Beings Be Happy confirmed alignments
    mabbh_by_book = collections.defaultdict(list)
    mabbh_passages_all = set()
    mabbh_passages_confirmed = set()
    for line in (corpus_dir / "data/align-mabbh.jsonl").open(encoding="utf-8"):
        x = json.loads(line)
        mabbh_passages_all.add(x["passage"])
        if x.get("confirmed"):
            mabbh_passages_confirmed.add(x["passage"])
            key = (int(x["web"]), norm_key(x["title_ko"]))
            if x["title_en"] not in mabbh_by_book[key]:
                mabbh_by_book[key].append(x["title_en"])

    # 4. Load Daily Phrases (quotes.js)
    qtxt = (SITE / "quotes.js").read_text(encoding="utf-8")
    quotes = json.loads(re.search(r"window\.BJ_QUOTES\s*=\s*(\[.*\]);", qtxt, re.S).group(1))
    quotes_by_book = collections.defaultdict(list)
    book_quote_count = 0
    for q in quotes:
        _, _, essay_name, src, _, qid = q
        bm = re.search(r"ebook\.cafe24app\.com/book/(\d+)", src)
        if bm:
            book_quote_count += 1
            clean_e = essay_name.strip("“”\"「」 ")
            quotes_by_book[(int(bm.group(1)), norm_key(clean_e))].append(qid)

    # 5. Parse periodical writings from writings.html
    ssial_items, donga_items, daehan_items = parse_writings_periodicals(indexed_works)

    # 6. Process all Korean books and derive exact totals
    total_books = 0
    books_ko_digitized = 0
    books_en_only = 0
    books_missing = 0

    n_bk_full = 0
    n_bk_some_full = 0
    n_bk_excerpts = 0
    n_bk_ko_only = 0

    toc_total_digitized = 0
    toc_full_en = 0
    toc_full_en_non_anth = 0
    toc_partial_en = 0
    toc_partial_en_non_anth = 0
    toc_ko_only = 0
    toc_ko_only_non_anth = 0
    toc_omitted = 0

    rendered_sections = []
    jump_links = []

    for sec_id, sec_en, sec_ko, sec_note, books in BOOK_GROUPS:
        sec_books_html = []
        sec_in_corpus = 0
        jump_links.append(f'<a href="#sec-{sec_id}">{escape(sec_en)} ({len(books)})</a>')

        for b in books:
            total_books += 1
            seq = b.get("seq")
            if seq is not None:
                books_ko_digitized += 1
                sec_in_corpus += 1
                raw = json.loads((corpus_dir / f"raw/korean/{seq}.json").read_text(encoding="utf-8"))
                if seq == 63:
                    groups = parse_web63_groups()
                    pf_positions = WEB63_PF_POSITIONS
                else:
                    groups = [(g.label, g.rows, False) for g in bk.contents(raw)]
                    pf_positions = list(bk.ANTHOLOGY_MATCHES.get(seq, ()))

                pf_map = {
                    norm_key(pf_aligned[pos - 1][0]): (pf_aligned[pos - 1][1], bk.PRINT_PAGES[pos - 1])
                    for pos in pf_positions
                }

                b_full = 0
                b_partial = 0
                b_ko = 0
                b_missing = 0
                groups_html = []
                entry_idx = 0

                for g_label, g_rows, is_missing_group in groups:
                    li_html = []
                    for title_ko, loc in g_rows:
                        entry_idx += 1
                        k = norm_key(title_ko)
                        if is_missing_group:
                            b_missing += 1
                            toc_omitted += 1
                            st = "missing"
                            extras = '<span class="toc-note">1978 edition only · print only</span>'
                            filter_st = "missing"
                        else:
                            toc_total_digitized += 1
                            pf_hit = pf_map.get(k)
                            site_en = SITE_ESSAY_TRANSLATIONS.get((seq, k))
                            mabbh_hits = mabbh_by_book.get((seq, k), [])
                            q_hits = quotes_by_book.get((seq, k), [])

                            parts_extra = []
                            if loc:
                                parts_extra.append(f'<span class="toc-note">{escape(loc)}</span>')
                            if pf_hit:
                                en_title, pnum = pf_hit
                                pdf_page = pnum + PF_FRONT_MATTER
                                pdf_href = PF_PDF_MAP.get(str(pdf_page), f"{PF_PDF}#page={pdf_page}")
                                parts_extra.append(
                                    f'<a class="toc-en-link" href="{pdf_href}">PF p. {pnum} ({escape(en_title)})</a>'
                                )
                            if site_en:
                                href, label = site_en
                                parts_extra.append(f'<a class="toc-en-link" href="{href}">{escape(label)}</a>')
                            if mabbh_hits:
                                n_m = len(mabbh_hits)
                                lbl = f"MABBH ({n_m})" if n_m > 1 else "MABBH excerpt"
                                parts_extra.append(f'<a class="toc-note" href="may-all-beings-be-happy.html">{lbl}</a>')
                            if q_hits:
                                q_href = f"passages.html#{q_hits[0]}"
                                lbl = f"Daily ({len(q_hits)})" if len(q_hits) > 1 else "Daily phrase"
                                parts_extra.append(f'<a class="toc-note" href="{q_href}">{lbl}</a>')

                            if pf_hit or site_en:
                                st = "full"
                                filter_st = "en"
                                b_full += 1
                                toc_full_en += 1
                                if seq != 79:
                                    toc_full_en_non_anth += 1
                            elif mabbh_hits or q_hits:
                                st = "partial"
                                filter_st = "en"
                                b_partial += 1
                                toc_partial_en += 1
                                if seq != 79:
                                    toc_partial_en_non_anth += 1
                            else:
                                st = "ko"
                                filter_st = "ko"
                                b_ko += 1
                                toc_ko_only += 1
                                if seq != 79:
                                    toc_ko_only_non_anth += 1
                            extras = "".join(parts_extra)

                        li_html.append(
                            f'<li class="toc-entry st-{st}" data-item-st="{filter_st}">'
                            f'<span class="toc-num">{entry_idx}.</span> '
                            f'<span class="toc-ko" lang="ko">{escape(title_ko)}</span>{extras}</li>'
                        )
                    groups_html.append(
                        f'<div class="toc-group"><p class="toc-group-label">{escape(g_label)}</p>'
                        f'<ol class="toc-entries">' + "\n".join(li_html) + "</ol></div>"
                    )

                # Determine book-level status badge accurately (distinguish full essays vs excerpts)
                if seq == 79:
                    book_st = "full"
                    tag_cls = "tag-full"
                    tag_txt = "KO + Full EN · Indexed"
                    book_filter = "en"
                    n_bk_full += 1
                elif b_full > 0:
                    book_st = "partial"
                    tag_cls = "tag-partial"
                    tag_txt = f"KO · {b_full} full / {b_partial} excerpts" if b_partial else f"KO · {b_full} full EN"
                    book_filter = "en"
                    n_bk_some_full += 1
                elif b_partial > 0:
                    book_st = "partial"
                    tag_cls = "tag-partial"
                    tag_txt = f"KO · {b_partial} excerpts"
                    book_filter = "en"
                    n_bk_excerpts += 1
                else:
                    book_st = "ko"
                    tag_cls = "tag-ko"
                    tag_txt = "KO Indexed · Korean only"
                    book_filter = "ko"
                    n_bk_ko_only += 1

                total_in_book = b_full + b_partial + b_ko + b_missing
                mini = seg_bar_html([("full", b_full), ("partial", b_partial), ("ko", b_ko), ("missing", b_missing)], "mini-bar")
                page_href = b.get("page") or f"book-{seq}.html"
                reader_href = f"http://ebook.cafe24app.com/book/{seq}"

                links_bar = (
                    f'<div class="book-links-bar">'
                    f'<a href="{page_href}">Book page →</a>'
                    f'<a href="{reader_href}">Foundation Korean text →</a>'
                    f'<a href="search.html">Search corpus →</a>'
                )
                if seq == 79:
                    links_bar += '<a href="pure-and-fragrant.html">Pure and Fragrant (2021) →</a>'
                links_bar += "</div>"

                sec_books_html.append(
                    f'<details class="map-book st-{book_st}" data-book-st="{book_filter}" data-search="{escape((b["ko"] + " " + b["en"] + " " + b["year"] + " " + b["pub"]).lower(), quote=True)}">'
                    f'<summary>'
                    f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
                    f'<span class="book-yr">{escape(b["year"])}</span>'
                    f'<span class="book-id-col"><span class="book-ko" lang="ko">{escape(b["ko"])}</span>'
                    f'<span class="book-en">{escape(b["en"])}</span>'
                    f'<span class="book-pub">{escape(b["pub"])}</span></span>'
                    f'<span class="book-metrics">{mini}<span class="book-counts">{total_in_book} items</span>'
                    f'<span class="tag {tag_cls}">{escape(tag_txt)}</span></span>'
                    f'</summary>'
                    f'<div class="book-toc-body">{links_bar}' + "\n".join(groups_html) + "</div></details>"
                )
            else:
                if b.get("status_override") == "enonly":
                    books_en_only += 1
                    book_st = "enonly"
                    tag_cls = "tag-enonly"
                    tag_txt = f"EN Indexed ({len(mabbh_passages_all)} passages) · KO print only"
                    book_filter = "en"
                    mini = seg_bar_html(
                        [("enonly", len(mabbh_passages_confirmed)), ("missing", len(mabbh_passages_all) - len(mabbh_passages_confirmed))],
                        "mini-bar",
                    )
                    count_txt = f"{len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} aligned"
                else:
                    books_missing += 1
                    book_st = "missing"
                    tag_cls = "tag-missing"
                    tag_txt = "Print only"
                    book_filter = "missing"
                    mini = ""
                    count_txt = ""

                links_parts = []
                if b.get("page"):
                    links_parts.append(f'<a href="{b["page"]}">English edition page &amp; contents →</a>')
                if b.get("source_url"):
                    links_parts.append(f'<a href="{b["source_url"]}">{escape(b.get("source_label") or "Source")} →</a>')
                links_bar = f'<div class="book-links-bar">{"".join(links_parts)}</div>' if links_parts else ""
                note_html = f'<p class="toc-empty-note">{escape(b["note"])}</p>' if b.get("note") else ""
                count_span = f'<span class="book-counts">{escape(count_txt)}</span>' if count_txt else ""

                sec_books_html.append(
                    f'<details class="map-book st-{book_st}" data-book-st="{book_filter}" data-search="{escape((b["ko"] + " " + b["en"] + " " + b["year"] + " " + b["pub"]).lower(), quote=True)}">'
                    f'<summary>'
                    f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
                    f'<span class="book-yr">{escape(b["year"])}</span>'
                    f'<span class="book-id-col"><span class="book-ko" lang="ko">{escape(b["ko"])}</span>'
                    f'<span class="book-en">{escape(b["en"])}</span>'
                    f'<span class="book-pub">{escape(b["pub"])}</span></span>'
                    f'<span class="book-metrics">{mini}{count_span}'
                    f'<span class="tag {tag_cls}">{escape(tag_txt)}</span></span>'
                    f'</summary>'
                    f'<div class="book-toc-body">{links_bar}{note_html}</div></details>'
                )

        note_p = f'<p class="section-note">{escape(sec_note)}</p>' if sec_note else ""
        rendered_sections.append(
            f'<section class="map-section" id="sec-{sec_id}" aria-labelledby="h-{sec_id}">'
            f'<div class="map-section-head"><h2 id="h-{sec_id}">{escape(sec_en)} <span lang="ko">{escape(sec_ko)}</span></h2>'
            f'<span class="section-tally">{sec_in_corpus} of {len(books)} in digital corpus</span></div>'
            f'{note_p}<div class="map-list">' + "\n".join(sec_books_html) + "</div></section>"
        )

    # 7. Periodicals & Newspapers section (counts derived dynamically)
    ssial_indexed = sum(1 for x in ssial_items if x["indexed"])
    ssial_site_only = len(ssial_items) - ssial_indexed
    donga_indexed = sum(1 for x in donga_items if x["indexed"])
    donga_site_only = len(donga_items) - donga_indexed
    daehan_indexed = sum(1 for x in daehan_items if x["indexed"])
    daehan_site_only = len(daehan_items) - daehan_indexed
    periodical_full_en = len(ssial_items) + len(donga_items) + len(daehan_items)
    periodical_indexed_total = ssial_indexed + donga_indexed + daehan_indexed
    periodical_unindexed = ssial_site_only + donga_site_only + daehan_site_only

    def periodical_li(item, idx):
        st = "full" if item["indexed"] else "site"
        badge = "In search index" if item["indexed"] else "On site"
        return (
            f'<li class="toc-entry st-{st}" data-item-st="en">'
            f'<span class="toc-num">{idx}.</span> '
            f'<a class="toc-ko" href="{item["href"]}#original" lang="ko">{escape(item["ko"])}</a> '
            f'<a class="toc-en-link" href="{item["href"]}#translation">{escape(item["en"])}</a> '
            f'<span class="toc-note">{escape(item["issue"])} · {badge}</span></li>'
        )

    ssial_tag = f"{ssial_indexed} Indexed · {ssial_site_only} On site" if ssial_site_only else f"{ssial_indexed} Indexed"
    ssial_block = (
        f'<details class="map-book st-full" data-book-st="en" data-search="씨알의 소리 ssial 1972 1978 magazine">'
        f'<summary>'
        f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
        f'<span class="book-yr">1972–78</span>'
        f'<span class="book-id-col"><span class="book-ko" lang="ko">씨알의 소리</span>'
        f'<span class="book-en">Ssi’al-ui Sori (Voice of the People)</span>'
        f'<span class="book-pub">{len(ssial_items)} documented contributions</span></span>'
        f'<span class="book-metrics">{seg_bar_html([("full", ssial_indexed), ("site", ssial_site_only)], "mini-bar")}'
        f'<span class="book-counts">{len(ssial_items)} pieces</span>'
        f'<span class="tag tag-full">{escape(ssial_tag)}</span></span>'
        f'</summary>'
        f'<div class="book-toc-body">'
        f'<div class="book-links-bar"><a href="writings.html#list">Writings index &amp; scans →</a><a href="search.html">Search corpus →</a></div>'
        f'<ol class="toc-entries single-col">'
        + "\n".join(periodical_li(x, i) for i, x in enumerate(ssial_items, 1))
        + "</ol></div></details>"
    )

    if donga_indexed and donga_site_only:
        donga_tag = f"{donga_indexed} Indexed · {donga_site_only} On site"
        donga_st = "full"
    elif donga_indexed:
        donga_tag = f"{donga_indexed} KO + EN · Indexed"
        donga_st = "full"
    else:
        donga_tag = f"{donga_site_only} KO + EN · On site"
        donga_st = "site"

    donga_block = (
        f'<details class="map-book st-{donga_st}" data-book-st="en" data-search="동아일보 dong-a ilbo 1972 newspaper">'
        f'<summary>'
        f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
        f'<span class="book-yr">1972–</span>'
        f'<span class="book-id-col"><span class="book-ko" lang="ko">동아일보</span>'
        f'<span class="book-en">Dong-A Ilbo columns</span>'
        f'<span class="book-pub">{len(donga_items)} transcribed; full run uncataloged</span></span>'
        f'<span class="book-metrics">'
        f'<span class="book-counts">{len(donga_items)} on site</span>'
        f'<span class="tag tag-{donga_st}">{escape(donga_tag)}</span></span>'
        f'</summary>'
        f'<div class="book-toc-body">'
        f'<div class="book-links-bar"><a href="writings.html#newspaper">Newspaper index →</a></div>'
        f'<ol class="toc-entries single-col">'
        + "\n".join(periodical_li(x, i) for i, x in enumerate(donga_items, 1))
        + "</ol></div></details>"
    )

    if daehan_indexed and daehan_site_only:
        daehan_tag = f"{daehan_indexed} Indexed · {daehan_site_only} On site"
        daehan_st = "full"
    elif daehan_indexed:
        daehan_tag = f"{daehan_indexed} KO + EN · Indexed"
        daehan_st = "full"
    elif daehan_site_only:
        daehan_tag = f"{daehan_site_only} KO + EN · On site"
        daehan_st = "site"
    else:
        daehan_tag = "Print only"
        daehan_st = "missing"
    daehan_book_filter = "en" if daehan_items else "missing"
    daehan_count_span = f'<span class="book-counts">{len(daehan_items)} on site</span>' if daehan_items else ""

    daehan_print_refs = [
        ("겁쟁이들", "July 1, 1963 · <cite>Pure and Fragrant</cite> bibliography, p. 313"),
        ("부처님 전상서", "October 11, 1964 · <cite>Pure and Fragrant</cite> bibliography, pp. 313–314"),
        ("歷史여 되풀이 되지 말라", "July 10, 1966 · Vietnam antiwar essay; <cite>Pure and Fragrant</cite> bibliography, p. 314"),
    ]
    daehan_lis = [periodical_li(x, i) for i, x in enumerate(daehan_items, 1)]
    for offset, (t_ko, ref_html) in enumerate(daehan_print_refs, len(daehan_items) + 1):
        daehan_lis.append(
            f'<li class="toc-entry st-missing" data-item-st="missing">'
            f'<span class="toc-num">{offset}.</span> '
            f'<span class="toc-ko" lang="ko">{escape(t_ko)}</span> '
            f'<span class="toc-note">{ref_html} · Print only</span></li>'
        )

    daehan_block = (
        f'<details class="map-book st-{daehan_st}" data-book-st="{daehan_book_filter}" data-search="대한불교 불교신문 daehan bulgyo 1960 1975 yeo taedong bongeunsa">'
        f'<summary>'
        f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
        f'<span class="book-yr">1960–75</span>'
        f'<span class="book-id-col"><span class="book-ko" lang="ko">대한불교 (현 불교신문)</span>'
        f'<span class="book-en">Daehan Bulgyo early columns &amp; editorials</span>'
        f'<span class="book-pub">Documented in Yeo Taedong (2021)</span></span>'
        f'<span class="book-metrics">{daehan_count_span}<span class="tag tag-{daehan_st}">{escape(daehan_tag)}</span></span>'
        f'</summary>'
        f'<div class="book-toc-body">'
        f'<div class="book-links-bar"><a href="writings.html#daehan-bulgyo">Daehan Bulgyo texts →</a><a href="research.html">Bibliography &amp; Yeo Taedong (2021) →</a></div>'
        f'<p class="toc-empty-note">Early newspaper pieces from <cite>Daehan Bulgyo</cite>, including transcribed columns on this site and entries cited in the 2021 <cite>Pure and Fragrant</cite> bibliography.</p>'
        f'<ol class="toc-entries single-col">' + "\n".join(daehan_lis) + '</ol></div></details>'
    )

    serials_block = (
        '<details class="map-book st-missing" data-book-st="missing" data-search="샘터 사목 여성동아 서울신문 맑고 향기롭게 월간 serials magazines">'
        '<summary>'
        '<span class="disclosure-caret" aria-hidden="true">▸</span>'
        '<span class="book-yr">1970–2010</span>'
        '<span class="book-id-col"><span class="book-ko" lang="ko">샘터 · 사목 · 여성동아 · 서울신문 · 월간 맑고 향기롭게</span>'
        '<span class="book-en">Other magazines, newspapers &amp; foundation newsletters</span>'
        '<span class="book-pub">First-print &amp; uncollected runs</span></span>'
        '<span class="book-metrics"><span class="tag tag-missing">Print only</span></span>'
        '</summary>'
        '<div class="book-toc-body">'
        '<p class="toc-empty-note">Many essays first appeared in <span lang="ko">샘터</span>, <span lang="ko">서울신문</span>, <span lang="ko">여성동아</span> (including <span lang="ko">「미리 쓰는 유서」</span>, March 1971), <span lang="ko">사목</span> (including <span lang="ko">「침묵의 의미」</span>, Sept. 1974), and the foundation’s monthly newsletter before book publication.</p>'
        '</div></details>'
    )

    periodical_blocks_count = 4
    periodicals_section = (
        '<section class="map-section" id="sec-periodicals" aria-labelledby="h-periodicals">'
        '<div class="map-section-head"><h2 id="h-periodicals">Periodicals &amp; Newspapers <span lang="ko">정기간행물 · 신문 기고</span></h2>'
        f'<span class="section-tally">{periodical_full_en} full KO + EN pieces on site ({periodical_indexed_total} indexed)</span></div>'
        f'<div class="map-list">{ssial_block}\n{donga_block}\n{daehan_block}\n{serials_block}</div></section>'
    )

    # 8. English Editions Cross-Reference Section (with verified publisher & ISBN citations)
    english_section = f"""<section class="map-section" id="sec-english" aria-labelledby="h-english">
  <div class="map-section-head">
    <h2 id="h-english">English Editions <span lang="ko">영역본</span></h2>
    <span class="section-tally">2 editions indexed in our corpus · 2 external editions cited</span>
  </div>
  <table class="en-editions-table">
    <thead>
      <tr><th scope="col">English edition</th><th scope="col">Korean source</th><th scope="col">Status</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row"><a href="pure-and-fragrant.html"><cite>Pure and Fragrant</cite></a> (Seoul: Jogye Order of Korean Buddhism, 2021; trans. Matty Wegehaupt; ISBN 978-89-7479-114-8)</th>
        <td><a href="book-79.html" lang="ko">맑고 향기롭게</a> (2006) — 50 essays drawn from 10 earlier Korean collections</td>
        <td><span class="tag tag-full">KO + EN · Indexed</span> <span class="toc-note">50/50 essays aligned</span></td>
      </tr>
      <tr>
        <th scope="row"><a href="may-all-beings-be-happy.html"><cite>May All Beings Be Happy</cite></a> (Seoul: The Good Life, 2006; ed. Shiva Ryu, trans. Matty Wegehaupt; ISBN 978-89-957577-3-4)</th>
        <td><span lang="ko">살아 있는 것은 다 행복하라</span> (2006) — 122 passages across Beopjeong’s books and talks</td>
        <td><span class="tag tag-enonly">EN Indexed · KO print only</span> <span class="toc-note">{len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} passages aligned to Korean books</span></td>
      </tr>
      <tr>
        <th scope="row"><a href="writings.html">Beopjeonghak periodical translations</a> (working English translations)</th>
        <td><span lang="ko">씨알의 소리</span> ({len(ssial_items)} pieces, 1972–78) · <span lang="ko">동아일보</span> ({len(donga_items)} piece, 1972) · <span lang="ko">대한불교</span> ({len(daehan_items)} piece, 1970)</td>
        <td><span class="tag tag-full">{periodical_indexed_total} Indexed</span> <span class="tag tag-site">{periodical_unindexed} On site</span></td>
      </tr>
      <tr>
        <th scope="row"><cite>The Sound of Water, the Sound of Wind</cite> (Fremont, CA: Jain Publishing, 2010; trans. Brian Barry; ISBN 978-0-89581-825-6)</th>
        <td>Selected early essays (<a href="{CLEAN94_BIB}">foundation bibliography</a>)</td>
        <td><span class="tag tag-missing">External · not in corpus</span></td>
      </tr>
      <tr>
        <th scope="row"><cite>Meditations of a Zen Master</cite> (ISBN 1300327405) &amp; <cite>Meditations of a Korean Monk</cite> (ISBN 1105519201) (Bilingual Library, 2012; trans. David Bannon)</th>
        <td>Selected sayings and essays</td>
        <td><span class="tag tag-missing">External · not in corpus</span></td>
      </tr>
    </tbody>
  </table>
</section>"""

    # Single-unit segmented bars (every bar strictly compares one consistent unit!)
    # 1. Printed Korean books (38 books)
    dash_books_bar = seg_bar_html([
        ("full", n_bk_full),
        ("partial", n_bk_some_full + n_bk_excerpts),
        ("ko", n_bk_ko_only),
        ("enonly", books_en_only),
        ("missing", books_missing),
    ])
    # 2. Digitized book contents (997 digitized + 5 omitted = 1,002 listed entries)
    dash_toc_bar = seg_bar_html([
        ("full", toc_full_en),
        ("partial", toc_partial_en),
        ("ko", toc_ko_only),
        ("missing", toc_omitted),
    ])
    # 3. Search index coverage across digitized Korean works (32 indexed + 3 on-site only = 35 works)
    total_site_ko_works = len(ko_indexed_works) + periodical_unindexed
    dash_index_bar = seg_bar_html([
        ("full", len(ko_indexed_works)),
        ("site", periodical_unindexed),
    ])
    # 4. English translation coverage across non-anthology digitized book entries + periodical pieces (no double-counting PF)
    unique_full_en = 50 + periodical_full_en
    dash_en_bar = seg_bar_html([
        ("full", unique_full_en),
        ("partial", toc_partial_en_non_anth),
        ("ko", toc_ko_only_non_anth),
    ])

    jump_links.append('<a href="#sec-periodicals">Periodicals &amp; newspapers</a>')
    jump_links.append('<a href="#sec-english">English editions</a>')

    nav_page = (SITE / "collections.html").read_text(encoding="utf-8")
    header = re.search(r"<header\b.*?</header>", nav_page, re.S).group(0).replace(' aria-current="page"', "")

    html_out = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <meta name="color-scheme" content="light" />
  <title>Corpus Map | Beopjeonghak</title>
  <meta name="description" content="Text map of Beopjeong Seunim’s printed Korean books and periodical writings, with tables of contents, English translations, and search index status." />
  <meta property="og:title" content="Corpus Map | Beopjeonghak" />
  <meta property="og:description" content="Text map of Beopjeong Seunim’s printed Korean books and periodical writings, with tables of contents, English translations, and search index status." />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{SITE_URL}/corpus-map.html" />
  <meta property="og:image" content="{SITE_URL}/images/bulilam-gate.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Corpus Map | Beopjeonghak" />
  <meta name="twitter:description" content="Text map of Beopjeong Seunim’s printed Korean books and periodical writings, with tables of contents, English translations, and search index status." />
  <meta name="twitter:image" content="{SITE_URL}/images/bulilam-gate.jpg" />
  <link rel="icon" href="favicon.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css" />
  <link rel="stylesheet" href="styles.css" />
  <link rel="stylesheet" href="archive.css" />
  <link rel="stylesheet" href="corpus-map.css" />
</head>
<body id="top">
  <a class="skip-link" href="#main">Skip to content</a>

  {header}

  <main id="main" class="wrap corpus-page">
    <nav class="corpus-crumb" aria-label="Breadcrumb">
      <a href="collections.html">← Back to Books</a>
      <a href="writings.html">Writings</a>
      <a href="search.html">Search the Writings</a>
      <a href="site-map.html">Site map</a>
    </nav>

    <header class="corpus-head">
      <h1>Corpus Map <span lang="ko">법정 저작 지도</span></h1>
      <p class="corpus-scope">A text map of Beopjeong’s printed Korean books and periodical writings, with tables of contents, showing what is in the digital Korean corpus, indexed in <a href="search.html">Search the Writings</a>, and translated into English. The book inventory follows the <a href="{CLEAN94_BIB}">Malgo Hyanggiropge Foundation bibliography</a>, verified print records, and documented periodical runs.</p>
    </header>

    <section class="dash-grid" aria-label="Corpus progress summary">
      <div class="dash-stat">
        <p class="dash-label">Printed Korean books</p>
        <p class="dash-num">{books_ko_digitized} <small>of {total_books} in digital corpus</small></p>
        {dash_books_bar}
        <p class="dash-detail">{n_bk_full} full EN · {n_bk_some_full} with full essays · {n_bk_excerpts} with excerpts · {n_bk_ko_only} KO only · {books_en_only} EN-only · {books_missing} print only</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">Digitized book contents</p>
        <p class="dash-num">{toc_total_digitized:,} <small>TOC entries</small></p>
        {dash_toc_bar}
        <p class="dash-detail">{toc_full_en} full EN listing occurrences ({toc_full_en_non_anth} outside the 2006 anthology) · {toc_partial_en} with excerpts · {toc_ko_only:,} KO only · {toc_omitted} omitted 1978 essays</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">Indexed in Search</p>
        <p class="dash-num">{len(ko_indexed_works)} <small>of {total_site_ko_works} digitized KO works</small></p>
        {dash_index_bar}
        <p class="dash-detail">{len(ko_indexed_works)} Korean works and {len(en_indexed_works)} English works indexed in <a href="search.html">Search</a> · {periodical_unindexed} periodical pieces on site only</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">English translations</p>
        <p class="dash-num">{unique_full_en} <small>unique full essays</small></p>
        {dash_en_bar}
        <p class="dash-detail">50 essays in <cite>Pure and Fragrant</cite> + {periodical_full_en} periodical pieces · {len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} <cite>MABBH</cite> passages aligned · {book_quote_count} Daily Phrases linked to source books</p>
      </div>
    </section>

    <div class="corpus-legend" aria-label="Status key">
      <span class="legend-item"><span class="swatch swatch-full" aria-hidden="true"></span> KO + Full EN · Indexed</span>
      <span class="legend-item"><span class="swatch swatch-site" aria-hidden="true"></span> KO + Full EN · On site</span>
      <span class="legend-item"><span class="swatch swatch-partial" aria-hidden="true"></span> KO Indexed · Full essays or excerpts in EN</span>
      <span class="legend-item"><span class="swatch swatch-ko" aria-hidden="true"></span> KO Indexed · Korean only</span>
      <span class="legend-item"><span class="swatch swatch-enonly" aria-hidden="true"></span> EN Indexed · KO print only</span>
      <span class="legend-item"><span class="swatch swatch-missing" aria-hidden="true"></span> Print only</span>
    </div>

    <div class="corpus-controls" role="region" aria-label="Filter and expand corpus map">
      <div class="filter-group" role="group" aria-label="Filter by status">
        <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All ({total_books + periodical_blocks_count})</button>
        <button type="button" class="filter-btn" data-filter="en" aria-pressed="false">Has English</button>
        <button type="button" class="filter-btn" data-filter="ko" aria-pressed="false">Korean only</button>
        <button type="button" class="filter-btn" data-filter="missing" aria-pressed="false">Print only</button>
      </div>
      <div class="control-right">
        <label class="visually-hidden" for="map-search">Filter books and essay titles</label>
        <input id="map-search" class="map-filter-input" type="search" autocomplete="off" placeholder="Filter titles (Korean or English)..." />
        <button type="button" class="text-btn" id="expand-all">Expand all TOCs</button>
        <button type="button" class="text-btn" id="collapse-all">Collapse all</button>
      </div>
    </div>

    <nav class="corpus-jump" aria-label="Corpus sections">
      {" ".join(jump_links)}
    </nav>

    <p class="filter-status" id="filter-status" aria-live="polite" hidden></p>

    {"".join(rendered_sections)}
    {periodicals_section}
    {english_section}

    <p class="corpus-sources-note">
      <strong>Scope and sources.</strong> This map lists books published in Beopjeong’s lifetime, the 2011 posthumous volume of early letters, and documented periodical runs. Posthumous Korean compilations of previously unpublished talks lie outside this map. Counts and tables of contents are generated directly from the foundation’s digital Korean texts, the aligned English translations, and site records, alongside the <a href="{CLEAN94_BIB}">Malgo Hyanggiropge Foundation bibliography</a>, first-edition catalog entries, and Yeo Taedong’s 2021 dissertation.
    </p>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-compact">
      <p><strong>Beopjeonghak.</strong> Return to <a href="index.html">Beopjeonghak</a>, <a href="collections.html">Books</a>, <a href="search.html">Search the Writings</a>, or the <a href="site-map.html">site map</a>.</p>
    </div>
  </footer>

  <script>
  (() => {{
    const books = Array.from(document.querySelectorAll(".map-book"));
    const filterBtns = Array.from(document.querySelectorAll(".filter-btn"));
    const searchInput = document.getElementById("map-search");
    const statusEl = document.getElementById("filter-status");
    const expandBtn = document.getElementById("expand-all");
    const collapseBtn = document.getElementById("collapse-all");
    let activeFilter = "all";

    function apply() {{
      const q = searchInput.value.trim().toLowerCase();
      let shownBooks = 0;
      let matchedItems = 0;

      for (const b of books) {{
        const bst = b.dataset.bookSt;
        const items = Array.from(b.querySelectorAll(".toc-entry"));
        const bookText = (b.dataset.search || "") + " " + (b.querySelector("summary")?.textContent || "").toLowerCase();
        const bookMatchesQuery = !q || bookText.includes(q);

        let anyItemVisible = false;
        for (const li of items) {{
          const ist = li.dataset.itemSt;
          const stOk = activeFilter === "all" || ist === activeFilter;
          const txtOk = !q || bookMatchesQuery || li.textContent.toLowerCase().includes(q);
          const show = stOk && txtOk;
          li.hidden = !show;
          if (show) {{
            anyItemVisible = true;
            if (q && li.textContent.toLowerCase().includes(q)) matchedItems++;
          }}
        }}

        const bookStOk = activeFilter === "all" || bst === activeFilter || (items.length > 0 && anyItemVisible);
        const showBook = items.length > 0
          ? (bookStOk && (anyItemVisible || (bookMatchesQuery && activeFilter === "all")))
          : (bookStOk && bookMatchesQuery);

        b.hidden = !showBook;
        if (showBook) {{
          shownBooks++;
          if (q && anyItemVisible && !bookMatchesQuery) {{
            if (!b.open) b.dataset.autoOpen = "1";
            b.open = true;
          }} else if (!q && b.dataset.autoOpen === "1") {{
            b.open = false;
            delete b.dataset.autoOpen;
          }}
        }}
      }}

      if (q || activeFilter !== "all") {{
        statusEl.hidden = false;
        statusEl.textContent = q
          ? `Showing ${{shownBooks}} entries matching “${{searchInput.value.trim()}}”` + (matchedItems ? ` (${{matchedItems}} matching TOC lines)` : "")
          : `Showing ${{shownBooks}} of ${{books.length}} works`;
      }} else {{
        statusEl.hidden = true;
        statusEl.textContent = "";
      }}
    }}

    for (const btn of filterBtns) {{
      btn.addEventListener("click", () => {{
        activeFilter = btn.dataset.filter;
        for (const b of filterBtns) b.setAttribute("aria-pressed", String(b === btn));
        apply();
      }});
    }}
    searchInput.addEventListener("input", apply);
    expandBtn.addEventListener("click", () => {{
      for (const b of books) if (!b.hidden) b.open = true;
    }});
    collapseBtn.addEventListener("click", () => {{
      for (const b of books) b.open = false;
    }});
  }})();
  </script>
</body>
</html>
"""
    out_path = SITE / "corpus-map.html"
    out_path.write_text(html_out, encoding="utf-8")
    print(
        f"Wrote {out_path.name}: {total_books} Korean books ({books_ko_digitized} digitized: "
        f"{n_bk_full} full EN, {n_bk_some_full} some full EN, {n_bk_excerpts} excerpts only, {n_bk_ko_only} KO only; "
        f"{books_en_only} EN-only; {books_missing} print only), "
        f"{toc_total_digitized} TOC entries ({toc_full_en} full EN occurrences, {toc_partial_en} excerpts, "
        f"{toc_ko_only} KO only, {toc_omitted} omitted)"
    )


if __name__ == "__main__":
    main()
