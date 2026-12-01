#!/usr/bin/env python3
"""Build corpus-map.html from the live Beopjeong corpus and verified Korean bibliography.

Usage:
  python3 tools/build_corpus_map.py

Reads:
  ~/workspaces/beopjeong-corpus/raw/korean/*.json      (21 foundation Korean web-books)
  ~/workspaces/beopjeong-corpus/data/corpus.jsonl      (indexed & searchable works)
  ~/workspaces/beopjeong-corpus/data/align-pf.jsonl    (50 Pure and Fragrant essays)
  ~/workspaces/beopjeong-corpus/data/align-mabbh.jsonl (May All Beings Be Happy alignments)
  standing-people.html, writings.html, quotes.js       (site pages & Daily Phrases)
  tools/books/build_korean.py                          (canonical TOC parser + PF mapping)

Writes:
  corpus-map.html
"""
import collections
import json
import re
import sys
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
CORPUS = Path.home() / "workspaces/beopjeong-corpus"
SITE_URL = "https://beopjeonghak.vercel.app"
CLEAN94_BIB = "http://beopjeong.clean94.or.kr/content/page13"
PF_PDF = "https://www.buddhism.or.kr/board/file_down.php?baidx=290943"
PF_FRONT_MATTER = 24

sys.path.insert(0, str(SITE / "tools/books"))
import build_korean as bk  # noqa: E402


def norm_key(text: str) -> str:
    return re.sub(r"[\s'‘’\"“”·.,?!()\[\]「」『』\-—–]+", "", text or "")


# Verified Korean books printed in Beopjeong's lifetime (plus 2011 early letters),
# ordered by genre and first-edition year.
# Sources: Malgo Hyanggiropge Foundation bibliography (beopjeong.clean94.or.kr/content/page13),
# collections.html / korean-editions.json, Pure and Fragrant (2021) bibliography, Yeo Taedong (2021).
BOOK_GROUPS = [
    (
        "essays",
        "Essay Collections",
        "산문집",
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
            {"seq": 79, "year": "2006", "ko": "맑고 향기롭게", "en": "Pure and Fragrant (50 selected essays)", "pub": "Johwaroun Salm"},
            {"seq": 82, "year": "2008", "ko": "아름다운 마무리", "en": "A Beautiful Ending", "pub": "Munhak ui Sup"},
        ],
    ),
    (
        "talks",
        "Dharma Talks",
        "법문집",
        [
            {"seq": 80, "year": "2009", "ko": "일기일회", "en": "One Time, One Meeting", "pub": "Munhak ui Sup"},
            {"seq": 81, "year": "2009", "ko": "한 사람은 모두를 모두는 한 사람을", "en": "One for All, All for One", "pub": "Munhak ui Sup"},
        ],
    ),
    (
        "selections",
        "Aphorisms, Selections & Reading Records",
        "잠언집 · 선집",
        [
            {"seq": 83, "year": "1998", "ko": "산에는 꽃이 피네", "en": "Flowers Bloom on the Mountain", "pub": "Dongjjok Nara"},
            {
                "year": "2001",
                "ko": "봄 여름 가을 겨울",
                "en": "Spring, Summer, Autumn, Winter (ed. Shiva Ryu)",
                "pub": "Ire",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "manual_toc": [
                    ("Print sections (YES24 / Foundation record)", [
                        "봄", "여름", "가을", "겨울", "편지",
                    ]),
                ],
                "note": "Seasonal anthology compiled by Shiva Ryu from twenty years of Beopjeong’s writings. Not in the foundation’s digital reading room.",
            },
            {
                "year": "2006",
                "ko": "살아 있는 것은 다 행복하라",
                "en": "May All Beings Be Happy (ed. Shiva Ryu)",
                "pub": "Johwaroun Salm",
                "page": "may-all-beings-be-happy.html",
                "status_override": "enonly",
                "source_url": "https://www.yes24.com/product/goods/1951050",
                "source_label": "YES24 Korean edition record",
                "note": "Korean anthology text is not yet in the digital corpus. Matty Wegehaupt’s 2006 English translation (122 passages) is indexed in Search, and 107 passages are aligned to their Korean source essays across the 21 digitized books.",
            },
            {
                "year": "2010",
                "ko": "법정 스님의 내가 사랑한 책들",
                "en": "The Books I Have Loved",
                "pub": "Munhak ui Sup",
                "source_url": "https://www.yes24.com/Product/Goods/3724874",
                "source_label": "YES24 record",
                "note": "Fifty books Beopjeong recommended in essays and talks, compiled by the publisher shortly before his death. Full table of contents not yet digitized.",
            },
        ],
    ),
    (
        "travel",
        "Travel Writing",
        "여행서",
        [
            {"seq": 70, "year": "1991", "ko": "인도기행", "en": "A Journey in India", "pub": "Samtoh"},
        ],
    ),
    (
        "translations",
        "Scripture Translations, Compilations & Biography",
        "역서 · 편저 · 전기",
        [
            {
                "year": "1962",
                "ko": "선가귀감 (깨달음의 거울)",
                "en": "Mirror of the Seon School (Seosan Hyujeong)",
                "pub": "Beoptongsa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Beopjeong’s Korean translation of Seosan’s Seonga gwigam. Not yet digitized into the corpus.",
            },
            {
                "year": "1972",
                "ko": "불교성전",
                "en": "Buddhist Scriptures (chief compiler, co-authored)",
                "pub": "Dongguk Translation Center",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "manual_toc": [
                    ("Major divisions (Dongguk Translation Center edition)", [
                        "제1편 부처님의 생애",
                        "제2편 초기 경전",
                        "제3편 대승경전",
                        "제4편 교단의 규범",
                        "제5편 조사어록",
                    ]),
                ],
                "note": "Anthology of sutras and patriarch sayings compiled under Beopjeong’s lead editorship at Dongguk Translation Center. Not yet digitized into the corpus.",
            },
            {"seq": 76, "year": "1974", "ko": "숫타니파타", "en": "The Sutta Nipāta", "pub": "Jeongeumsa · Samtoh 1991"},
            {
                "year": "1975",
                "ko": "효봉어록 (曉峰語錄)",
                "en": "Recorded Sayings of Master Hyobong (co-edited)",
                "pub": "Jogyesan Samil-am",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Co-edited collection of Beopjeong’s teacher Hyobong. Table of contents not yet digitized.",
            },
            {"seq": 64, "year": "1982", "ko": "말과 침묵", "en": "Words and Silence", "pub": "Samtoh"},
            {
                "year": "1984",
                "ko": "나누는 기쁨 — 보현행원품",
                "en": "The Joy of Sharing (Samantabhadra’s Vows)",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Korean translation and exposition of the Bohyeon haengwonpum from the Avatamsaka Sutra. Not yet digitized.",
            },
            {"seq": 74, "year": "1984", "ko": "진리의 말씀", "en": "Words of Truth: the Dhammapada", "pub": "Buril Chulpansa"},
            {"seq": 51, "year": "1984", "ko": "달이 일천강에 비치리", "en": "The Moon Shines on a Thousand Rivers: the life of Hyobong", "pub": "Buril Chulpansa"},
            {
                "year": "1988",
                "ko": "신역 화엄경",
                "en": "New Translation of the Avatamsaka Sutra (8 core chapters)",
                "pub": "Dongguk Translation Center · Ire 2003",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "manual_toc": [
                    ("Selected chapters (Dongguk / Ire edition)", [
                        "해제",
                        "一. 보살문명품 (菩薩問明品)",
                        "二. 정행품 (淨行品)",
                        "三. 십행품 (十行品)",
                        "四. 십회향품 (十廻向品)",
                        "五. 십지품 (十地品)",
                        "六. 여래출현품 (如來出現品)",
                        "七. 이세간품 (離世間品)",
                        "八. 입법계품 (入法界品)",
                    ]),
                ],
                "note": "Excerpted Korean translation of eight core chapters of the Hwaeomgyeong. Not yet digitized into the corpus.",
            },
            {
                "year": "1989",
                "ko": "밖에서 찾지 말라 — 보조선사 법어",
                "en": "Do Not Seek Outside (Dharma Words of Master Bojo Jinul)",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Korean rendering of Jinul’s Gwon Sujeonghye Gyeolsamun and teachings. Not yet digitized.",
            },
            {
                "year": "1990",
                "ko": "불타 석가모니",
                "en": "Shakyamuni Buddha (by Watanabe Shōkō, trans. Beopjeong)",
                "pub": "Samtoh",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Beopjeong’s Korean translation of Watanabe Shōkō’s biography of the Buddha. Not yet digitized.",
            },
            {"seq": 69, "year": "1990", "ko": "그물에 걸리지 않는 바람처럼", "en": "Like the Wind Not Caught in a Net", "pub": "Samtoh"},
            {
                "year": "1992",
                "ko": "인연 이야기",
                "en": "Stories of Dependent Origination",
                "pub": "Buril Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Selected Jātaka and Dhammapada parables with Beopjeong’s commentary. Not yet digitized.",
            },
        ],
    ),
    (
        "other-books",
        "Co-authored, Children’s & Posthumous Letters",
        "공저 · 어린이 편저 · 서간",
        [
            {
                "year": "1980",
                "ko": "아! 장준하 그 심지에 다시 불길을",
                "en": "Ah! Jang Junha (co-authored)",
                "pub": "Donggwang Chulpansa",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Memorial volume for democracy activist Jang Junha. Not yet digitized.",
            },
            {
                "year": "2002",
                "ko": "참 좋은 이야기",
                "en": "Truly Good Stories (children’s compilation)",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Children’s book listed in the foundation bibliography. Not yet digitized.",
            },
            {
                "year": "2002",
                "ko": "참 맑은 이야기",
                "en": "Truly Clear Stories (children’s compilation)",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Children’s book listed in the foundation bibliography. Not yet digitized.",
            },
            {
                "year": "2003",
                "ko": "법정 스님의 슬기로운 동화나라 1·2·3",
                "en": "Beopjeong’s Wise Fairy-Tale Land, vols. 1–3",
                "pub": "Dongjjok Nara",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Three-volume children’s compilation listed in the foundation bibliography. Not yet digitized.",
            },
            {
                "year": "2004",
                "ko": "대화",
                "en": "Dialogues (co-authored)",
                "pub": "Samtoh",
                "source_url": CLEAN94_BIB,
                "source_label": "Foundation bibliography",
                "note": "Co-authored dialogue volume listed in the foundation bibliography. Not yet digitized.",
            },
            {
                "year": "2011",
                "ko": "마음하는 아우야!",
                "en": "Dear Younger Cousin (early letters, ed. Park Seong-jik)",
                "pub": "Nokyawon (posthumous)",
                "source_url": "https://www.e-jbs.org/archive/view_article?pid=jbs-17-1-164",
                "source_label": "Yeo Taedong study of the letters",
                "note": "Early letters to Beopjeong’s younger cousin from his initial monastic training, published posthumously in 2011 (reissued 2018). Not yet digitized.",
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
    """Parse all 13 Ssi'al-ui Sori and 1 Dong-A Ilbo pieces directly from writings.html."""
    html_text = (SITE / "writings.html").read_text(encoding="utf-8")
    ssial_sec = re.search(r'<section id="list".*?</section>', html_text, re.S).group(0)
    donga_sec = re.search(r'<section id="newspaper".*?</section>', html_text, re.S).group(0)

    def extract_rows(sec_html):
        items = []
        for tr in re.findall(r"<tr>(.*?)</tr>", sec_html, re.S):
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

    return extract_rows(ssial_sec), extract_rows(donga_sec)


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
    # 1. Load live corpus.jsonl stats
    corpus_rows = [json.loads(l) for l in (CORPUS / "data/corpus.jsonl").open(encoding="utf-8") if l.strip()]
    indexed_works = {(r["work"], r["lang"]) for r in corpus_rows}
    ko_indexed_works = {w for w, l in indexed_works if l == "ko"}
    en_indexed_works = {w for w, l in indexed_works if l == "en"}
    ko_chars = sum(len(r["text"]) for r in corpus_rows if r["lang"] == "ko")
    en_words = sum(len(r["text"].split()) for r in corpus_rows if r["lang"] == "en")
    paras_by_work = collections.Counter(r["work"] for r in corpus_rows if r["lang"] == "ko")

    # 2. Load Pure and Fragrant (50 aligned essays)
    pf_aligned = {}
    for line in (CORPUS / "data/align-pf.jsonl").open(encoding="utf-8"):
        x = json.loads(line)
        pf_aligned[x["essay"]] = (x["title_ko"], x["title_en"])

    # 3. Load May All Beings Be Happy confirmed alignments
    mabbh_by_book = collections.defaultdict(list)
    mabbh_passages_all = set()
    mabbh_passages_confirmed = set()
    for line in (CORPUS / "data/align-mabbh.jsonl").open(encoding="utf-8"):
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
    ssial_items, donga_items = parse_writings_periodicals(indexed_works)

    # 6. Process all 38 Korean books and derive exact totals
    total_books = 0
    books_ko_digitized = 0
    books_en_only = 0
    books_missing = 0

    toc_total_digitized = 0
    toc_full_en = 0          # book-entry occurrences with full EN (excl. web79 anthology duplicate count tracked separately)
    toc_full_en_non_anth = 0
    toc_partial_en = 0
    toc_ko_only = 0
    toc_omitted = 0

    rendered_sections = []

    for sec_id, sec_en, sec_ko, books in BOOK_GROUPS:
        sec_books_html = []
        sec_in_corpus = 0

        for b in books:
            total_books += 1
            seq = b.get("seq")
            if seq is not None:
                books_ko_digitized += 1
                sec_in_corpus += 1
                raw = json.loads((CORPUS / f"raw/korean/{seq}.json").read_text(encoding="utf-8"))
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
                            extras = '<span class="toc-note">1978 edition only · not in corpus</span>'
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
                                pdf_href = f"{PF_PDF}#page={pnum + PF_FRONT_MATTER}"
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
                            else:
                                st = "ko"
                                filter_st = "ko"
                                b_ko += 1
                                toc_ko_only += 1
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

                # Determine book-level status badge
                if seq == 79:
                    book_st = "full"
                    tag_cls = "tag-full"
                    tag_txt = "KO + Full EN · Indexed"
                    book_filter = "en"
                elif b_full > 0 or b_partial > 0:
                    book_st = "partial"
                    tag_cls = "tag-partial"
                    tag_txt = f"KO · {b_full} full / {b_partial} excerpt EN" if b_full and b_partial else (
                        f"KO · {b_full} full EN" if b_full else f"KO · {b_partial} excerpt EN"
                    )
                    book_filter = "en"
                else:
                    book_st = "ko"
                    tag_cls = "tag-ko"
                    tag_txt = "KO Indexed · Needs EN"
                    book_filter = "ko"

                total_in_book = b_full + b_partial + b_ko + b_missing
                mini = seg_bar_html([("full", b_full), ("partial", b_partial), ("ko", b_ko), ("missing", b_missing)], "mini-bar")
                page_href = b.get("page") or f"book-{seq}.html"
                reader_href = f"http://ebook.cafe24app.com/book/{seq}"
                paras_n = paras_by_work.get(f"web{seq}", 0)

                links_bar = (
                    f'<div class="book-links-bar">'
                    f'<a href="{page_href}">Book page →</a>'
                    f'<a href="{reader_href}">Foundation Korean text →</a>'
                    f'<a href="search.html">Search corpus →</a>'
                    f'<span>{paras_n:,} indexed Korean paragraphs</span>'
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
                # Book NOT in Korean digital corpus
                if b.get("status_override") == "enonly":
                    books_en_only += 1
                    book_st = "enonly"
                    tag_cls = "tag-enonly"
                    tag_txt = f"EN Indexed ({len(mabbh_passages_all)} passages) · KO book missing"
                    book_filter = "en"
                    mini = seg_bar_html([("enonly", len(mabbh_passages_confirmed)), ("missing", len(mabbh_passages_all) - len(mabbh_passages_confirmed))], "mini-bar")
                    count_txt = f"{len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} matched"
                else:
                    books_missing += 1
                    book_st = "missing"
                    tag_cls = "tag-missing"
                    tag_txt = "Not in corpus"
                    book_filter = "missing"
                    mini = seg_bar_html([("missing", 1)], "mini-bar")
                    count_txt = "Not digitized"

                links_parts = []
                if b.get("page"):
                    links_parts.append(f'<a href="{b["page"]}">English edition page &amp; contents →</a>')
                if b.get("source_url"):
                    links_parts.append(f'<a href="{b["source_url"]}">{escape(b.get("source_label") or "Source")} →</a>')
                links_bar = f'<div class="book-links-bar">{"".join(links_parts)}</div>' if links_parts else ""

                manual_html = ""
                if b.get("manual_toc"):
                    m_groups = []
                    for g_label, items in b["manual_toc"]:
                        lis = [
                            f'<li class="toc-entry st-missing" data-item-st="missing">'
                            f'<span class="toc-num">{i}.</span> '
                            f'<span class="toc-ko" lang="ko">{escape(t)}</span></li>'
                            for i, t in enumerate(items, 1)
                        ]
                        m_groups.append(
                            f'<div class="toc-group"><p class="toc-group-label">{escape(g_label)}</p>'
                            f'<ol class="toc-entries single-col">' + "\n".join(lis) + "</ol></div>"
                        )
                    manual_html = "\n".join(m_groups)

                note_html = f'<p class="toc-empty-note">{escape(b.get("note", "Table of contents not yet digitized."))}</p>'
                sec_books_html.append(
                    f'<details class="map-book st-{book_st}" data-book-st="{book_filter}" data-search="{escape((b["ko"] + " " + b["en"] + " " + b["year"] + " " + b["pub"]).lower(), quote=True)}">'
                    f'<summary>'
                    f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
                    f'<span class="book-yr">{escape(b["year"])}</span>'
                    f'<span class="book-id-col"><span class="book-ko" lang="ko">{escape(b["ko"])}</span>'
                    f'<span class="book-en">{escape(b["en"])}</span>'
                    f'<span class="book-pub">{escape(b["pub"])}</span></span>'
                    f'<span class="book-metrics">{mini}<span class="book-counts">{escape(count_txt)}</span>'
                    f'<span class="tag {tag_cls}">{escape(tag_txt)}</span></span>'
                    f'</summary>'
                    f'<div class="book-toc-body">{links_bar}{note_html}{manual_html}</div></details>'
                )

        rendered_sections.append(
            f'<section class="map-section" id="sec-{sec_id}" aria-labelledby="h-{sec_id}">'
            f'<div class="map-section-head"><h2 id="h-{sec_id}">{escape(sec_en)} <span lang="ko">{escape(sec_ko)}</span></h2>'
            f'<span class="section-tally">{sec_in_corpus} of {len(books)} in Korean corpus</span></div>'
            f'<div class="map-list">' + "\n".join(sec_books_html) + "</div></section>"
        )

    # 7. Periodicals & Newspapers section
    ssial_indexed = sum(1 for x in ssial_items if x["indexed"])
    ssial_site_only = len(ssial_items) - ssial_indexed
    donga_indexed = sum(1 for x in donga_items if x["indexed"])
    donga_site_only = len(donga_items) - donga_indexed
    periodical_full_en = len(ssial_items) + len(donga_items)
    periodical_unindexed = ssial_site_only + donga_site_only

    def periodical_li(item, idx):
        st = "full" if item["indexed"] else "site"
        badge = "Indexed" if item["indexed"] else "On site · awaiting index"
        return (
            f'<li class="toc-entry st-{st}" data-item-st="en">'
            f'<span class="toc-num">{idx}.</span> '
            f'<a class="toc-ko" href="{item["href"]}#original" lang="ko">{escape(item["ko"])}</a> '
            f'<a class="toc-en-link" href="{item["href"]}#translation">{escape(item["en"])}</a> '
            f'<span class="toc-note">{escape(item["issue"])} · {badge}</span></li>'
        )

    ssial_block = (
        f'<details class="map-book st-full" data-book-st="en" data-search="씨알의 소리 ssial 1972 1978 magazine">'
        f'<summary>'
        f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
        f'<span class="book-yr">1972–78</span>'
        f'<span class="book-id-col"><span class="book-ko" lang="ko">씨알의 소리</span>'
        f'<span class="book-en">Ssi’al-ui Sori (Voice of the People)</span>'
        f'<span class="book-pub">13 documented contributions</span></span>'
        f'<span class="book-metrics">{seg_bar_html([("full", ssial_indexed), ("site", ssial_site_only)], "mini-bar")}'
        f'<span class="book-counts">{len(ssial_items)} pieces</span>'
        f'<span class="tag tag-full">{ssial_indexed} Indexed · {ssial_site_only} Site only</span></span>'
        f'</summary>'
        f'<div class="book-toc-body">'
        f'<div class="book-links-bar"><a href="writings.html#list">Writings index &amp; scans →</a><a href="search.html">Search corpus →</a></div>'
        f'<ol class="toc-entries single-col">'
        + "\n".join(periodical_li(x, i) for i, x in enumerate(ssial_items, 1))
        + "</ol></div></details>"
    )

    donga_block = (
        f'<details class="map-book st-site" data-book-st="en" data-search="동아일보 dong-a ilbo 1972 newspaper">'
        f'<summary>'
        f'<span class="disclosure-caret" aria-hidden="true">▸</span>'
        f'<span class="book-yr">1972–</span>'
        f'<span class="book-id-col"><span class="book-ko" lang="ko">동아일보</span>'
        f'<span class="book-en">Dong-A Ilbo columns</span>'
        f'<span class="book-pub">1 transcribed; full run uninventoried</span></span>'
        f'<span class="book-metrics">{seg_bar_html([("site", len(donga_items)), ("missing", 4)], "mini-bar")}'
        f'<span class="book-counts">1 on site</span>'
        f'<span class="tag tag-site">1 KO+EN · Awaiting index</span></span>'
        f'</summary>'
        f'<div class="book-toc-body">'
        f'<div class="book-links-bar"><a href="writings.html#newspaper">Newspaper index →</a></div>'
        f'<ol class="toc-entries single-col">'
        + "\n".join(periodical_li(x, i) for i, x in enumerate(donga_items, 1))
        + '<li class="toc-entry st-missing" data-item-st="missing"><span class="toc-num">…</span> Remaining <span lang="ko">동아일보</span> columns not yet inventoried or digitized.</li>'
        + "</ol></div></details>"
    )

    daehan_block = (
        '<details class="map-book st-missing" data-book-st="missing" data-search="대한불교 불교신문 daehan bulgyo 1960 1975 yeo taedong">'
        '<summary>'
        '<span class="disclosure-caret" aria-hidden="true">▸</span>'
        '<span class="book-yr">1960–75</span>'
        '<span class="book-id-col"><span class="book-ko" lang="ko">대한불교 (현 불교신문)</span>'
        '<span class="book-en">Daehan Bulgyo early columns &amp; editorials</span>'
        '<span class="book-pub">Cataloged in Yeo Taedong (2021)</span></span>'
        '<span class="book-metrics"><div class="mini-bar" aria-hidden="true"><span class="seg-missing" style="width:100%"></span></div>'
        '<span class="book-counts">Early run</span>'
        '<span class="tag tag-missing">Not in corpus</span></span>'
        '</summary>'
        '<div class="book-toc-body">'
        '<div class="book-links-bar"><a href="research.html">Bibliography &amp; Yeo Taedong (2021) →</a></div>'
        '<p class="toc-empty-note">Early newspaper pieces cited in Matty Wegehaupt’s 2021 bibliography and Yeo Taedong’s dissertation. Full Korean transcription and English translation remain to be added.</p>'
        '<ol class="toc-entries single-col">'
        '<li class="toc-entry st-missing" data-item-st="missing"><span class="toc-num">1.</span> <span class="toc-ko" lang="ko">겁쟁이들</span> <span class="toc-note">July 1, 1963 · cited in PF bibliography</span></li>'
        '<li class="toc-entry st-missing" data-item-st="missing"><span class="toc-num">2.</span> <span class="toc-ko" lang="ko">부처님 전상서</span> <span class="toc-note">October 11, 1964 · cited in PF bibliography</span></li>'
        '<li class="toc-entry st-missing" data-item-st="missing"><span class="toc-num">3.</span> <span class="toc-ko" lang="ko">歷史여 되풀이 되지 말라</span> <span class="toc-note">July 10, 1966 · Vietnam antiwar essay; archival scan held, full EN translation pending</span></li>'
        '<li class="toc-entry st-missing" data-item-st="missing"><span class="toc-num">…</span> Remaining 1960–1975 <span lang="ko">대한불교</span> run (editorials, essays, poems) not yet digitized.</li>'
        '</ol></div></details>'
    )

    serials_block = (
        '<details class="map-book st-missing" data-book-st="missing" data-search="샘터 사목 여성동아 서울신문 맑고 향기롭게 월간 serials magazines">'
        '<summary>'
        '<span class="disclosure-caret" aria-hidden="true">▸</span>'
        '<span class="book-yr">1970–2010</span>'
        '<span class="book-id-col"><span class="book-ko" lang="ko">샘터 · 사목 · 여성동아 · 서울신문 · 월간 맑고 향기롭게</span>'
        '<span class="book-en">Other magazines, newspapers &amp; foundation newsletters</span>'
        '<span class="book-pub">First-print &amp; uncollected runs</span></span>'
        '<span class="book-metrics"><div class="mini-bar" aria-hidden="true"><span class="seg-missing" style="width:100%"></span></div>'
        '<span class="book-counts">Uninventoried</span>'
        '<span class="tag tag-missing">Not in corpus</span></span>'
        '</summary>'
        '<div class="book-toc-body">'
        '<p class="toc-empty-note">Many essays first ran in <span lang="ko">샘터</span>, <span lang="ko">서울신문</span>, <span lang="ko">여성동아</span> (e.g. <span lang="ko">「미리 쓰는 유서」</span>, March 1971), <span lang="ko">사목</span> (e.g. <span lang="ko">「침묵의 의미」</span>, Sept. 1974), and the foundation’s monthly newsletter before revision into books. Uncollected pieces and textual variants remain to be inventoried.</p>'
        '</div></details>'
    )

    periodicals_section = (
        '<section class="map-section" id="sec-periodicals" aria-labelledby="h-periodicals">'
        '<div class="map-section-head"><h2 id="h-periodicals">Periodicals &amp; Newspapers <span lang="ko">정기간행물 · 신문 기고</span></h2>'
        f'<span class="section-tally">{periodical_full_en} full KO + EN pieces on site ({ssial_indexed} indexed)</span></div>'
        f'<div class="map-list">{ssial_block}\n{donga_block}\n{daehan_block}\n{serials_block}</div></section>'
    )

    # 8. English Editions Cross-Reference Section
    english_section = f"""<section class="map-section" id="sec-english" aria-labelledby="h-english">
  <div class="map-section-head">
    <h2 id="h-english">English Editions <span lang="ko">영역본</span></h2>
    <span class="section-tally">2 editions indexed in our corpus · 2 external editions noted</span>
  </div>
  <table class="en-editions-table">
    <thead>
      <tr><th scope="col">English edition</th><th scope="col">Korean source</th><th scope="col">Corpus status</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row"><a href="pure-and-fragrant.html"><cite>Pure and Fragrant</cite></a> (2021, Jogye Order; trans. Matty Wegehaupt)</th>
        <td><a href="book-79.html" lang="ko">맑고 향기롭게</a> (2006) — 50 essays drawn from 10 earlier Korean collections</td>
        <td><span class="tag tag-full">KO + EN · Indexed</span> <span class="toc-note">50/50 essays aligned</span></td>
      </tr>
      <tr>
        <th scope="row"><a href="may-all-beings-be-happy.html"><cite>May All Beings Be Happy</cite></a> (2006, The Good Life; ed. Shiva Ryu, trans. Matty Wegehaupt)</th>
        <td><span lang="ko">살아 있는 것은 다 행복하라</span> (2006) — 122 passages across Beopjeong’s books and talks</td>
        <td><span class="tag tag-enonly">EN Indexed · KO book missing</span> <span class="toc-note">{len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} passages aligned to Korean books</span></td>
      </tr>
      <tr>
        <th scope="row"><a href="writings.html">Beopjeonghak periodical translations</a> (2026, working translations)</th>
        <td><span lang="ko">씨알의 소리</span> (13 pieces, 1972–78) · <span lang="ko">동아일보</span> (1 piece, 1972)</td>
        <td><span class="tag tag-full">{ssial_indexed} Indexed</span> <span class="tag tag-site">{periodical_unindexed} Site only</span></td>
      </tr>
      <tr>
        <th scope="row"><cite>The Sound of Water, the Sound of Wind</cite> (2010, Jain; trans. Brian Barry)</th>
        <td>Selected early essays</td>
        <td><span class="tag tag-missing">External · not in corpus</span></td>
      </tr>
      <tr>
        <th scope="row"><cite>Meditations of a Zen Master</cite> &amp; <cite>Meditations of a Korean Monk</cite> (2012, Bilingual Library; trans. David Bannon)</th>
        <td>Selected sayings and essays</td>
        <td><span class="tag tag-missing">External · not in corpus</span></td>
      </tr>
    </tbody>
  </table>
</section>"""

    # Dashboard numbers
    non_anth_digitized = toc_total_digitized - 51  # web79 has 1 preface + 50 anthology essays
    # Unique digitized book entries in the 20 non-anthology Korean books vs web79:
    # Report clear, exact counts without double counting!
    dash_books_bar = seg_bar_html([
        ("full", 1),  # web79 full KO+EN
        ("partial", sum(1 for _, _, _, bs in BOOK_GROUPS for b in bs if b.get("seq") and b["seq"] != 79)),
        ("enonly", books_en_only),
        ("missing", books_missing),
    ])
    # Better: accurate breakdown of the 38 printed books by actual status
    n_bk_full = 1  # web79
    n_bk_partial = 0
    n_bk_ko_only = 0
    for _, _, _, bs in BOOK_GROUPS:
        for b in bs:
            seq = b.get("seq")
            if not seq or seq == 79:
                continue
            raw = json.loads((CORPUS / f"raw/korean/{seq}.json").read_text(encoding="utf-8"))
            if seq == 63:
                keys = [norm_key(t) for _, rows, miss in parse_web63_groups() if not miss for t, _ in rows]
                pf_pos = WEB63_PF_POSITIONS
            else:
                keys = [norm_key(t) for g in bk.contents(raw) for t, _ in g.rows]
                pf_pos = list(bk.ANTHOLOGY_MATCHES.get(seq, ()))
            pf_k = {norm_key(pf_aligned[p - 1][0]) for p in pf_pos}
            has_en = any(
                k in pf_k or (seq, k) in SITE_ESSAY_TRANSLATIONS or (seq, k) in mabbh_by_book or (seq, k) in quotes_by_book
                for k in keys
            )
            if has_en:
                n_bk_partial += 1
            else:
                n_bk_ko_only += 1

    dash_books_bar = seg_bar_html([
        ("full", n_bk_full),
        ("partial", n_bk_partial),
        ("ko", n_bk_ko_only),
        ("enonly", books_en_only),
        ("missing", books_missing),
    ])
    dash_toc_bar = seg_bar_html([
        ("full", toc_full_en),
        ("partial", toc_partial_en),
        ("ko", toc_ko_only),
        ("missing", toc_omitted),
    ])
    dash_index_bar = seg_bar_html([
        ("full", len(ko_indexed_works)),
        ("site", periodical_unindexed),
        ("missing", books_missing + books_en_only),
    ])
    dash_en_bar = seg_bar_html([
        ("full", 50 + periodical_full_en),
        ("partial", toc_partial_en),
        ("ko", toc_ko_only),
    ])

    nav_page = (SITE / "collections.html").read_text(encoding="utf-8")
    header = re.search(r"<header\b.*?</header>", nav_page, re.S).group(0).replace(' aria-current="page"', "")

    html_out = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
  <meta name="color-scheme" content="light" />
  <title>Corpus Map | Beopjeonghak</title>
  <meta name="description" content="Text map and dashboard of Beopjeong Seunim’s printed Korean corpus, tables of contents, English translations, and search index coverage." />
  <meta property="og:title" content="Corpus Map | Beopjeonghak" />
  <meta property="og:description" content="Text map and dashboard of Beopjeong Seunim’s printed Korean corpus, tables of contents, English translations, and search index coverage." />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{SITE_URL}/corpus-map.html" />
  <meta property="og:image" content="{SITE_URL}/images/bulilam-gate.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="Corpus Map | Beopjeonghak" />
  <meta name="twitter:description" content="Text map and dashboard of Beopjeong Seunim’s printed Korean corpus, tables of contents, English translations, and search index coverage." />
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
    </nav>

    <header class="corpus-head">
      <h1>Corpus Map <span lang="ko">법정 전집 지도</span></h1>
      <p class="corpus-scope">A text map of Beopjeong’s printed Korean books and periodical writings, with tables of contents, showing what is digitized in Korean, indexed in <a href="search.html">Search the Writings</a>, and translated into English. The book inventory follows the <a href="{CLEAN94_BIB}">Malgo Hyanggiropge Foundation bibliography</a>, verified first editions, and documented periodical runs.</p>
    </header>

    <section class="dash-grid" aria-label="Corpus progress summary">
      <div class="dash-stat">
        <p class="dash-label">Printed Korean books</p>
        <p class="dash-num">{books_ko_digitized} <small>of {total_books} digitized</small></p>
        {dash_books_bar}
        <p class="dash-detail">{n_bk_full} full EN · {n_bk_partial} partial EN · {n_bk_ko_only} KO only · {books_en_only} EN-only · {books_missing} not yet in corpus</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">Digitized book contents</p>
        <p class="dash-num">{toc_total_digitized:,} <small>TOC entries</small></p>
        {dash_toc_bar}
        <p class="dash-detail">{toc_full_en} full EN listings ({toc_full_en_non_anth} outside the 2006 anthology) · {toc_partial_en} with excerpts · {toc_ko_only:,} KO only · {toc_omitted} omitted 1978 essays</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">Indexed &amp; searchable</p>
        <p class="dash-num">{len(ko_indexed_works)} KO · {len(en_indexed_works)} EN <small>works</small></p>
        {dash_index_bar}
        <p class="dash-detail">{len(corpus_rows):,} paragraphs · {ko_chars / 1_000_000:.2f}M Korean chars · {en_words / 1_000:.1f}K English words · {periodical_unindexed} site pieces await indexing</p>
      </div>
      <div class="dash-stat">
        <p class="dash-label">English translation horizon</p>
        <p class="dash-num">{50 + periodical_full_en} <small>full essays</small></p>
        {dash_en_bar}
        <p class="dash-detail">50 essays in <cite>Pure and Fragrant</cite> + {periodical_full_en} periodical pieces · {len(mabbh_passages_confirmed)}/{len(mabbh_passages_all)} <cite>MABBH</cite> passages + {book_quote_count} Daily Phrases mapped</p>
      </div>
    </section>

    <div class="corpus-legend" aria-label="Color key">
      <span class="legend-item"><span class="swatch swatch-full" aria-hidden="true"></span> KO + Full EN · Indexed</span>
      <span class="legend-item"><span class="swatch swatch-site" aria-hidden="true"></span> KO + Full EN · Site only</span>
      <span class="legend-item"><span class="swatch swatch-partial" aria-hidden="true"></span> KO Indexed · Partial EN</span>
      <span class="legend-item"><span class="swatch swatch-ko" aria-hidden="true"></span> KO Indexed · Needs EN</span>
      <span class="legend-item"><span class="swatch swatch-enonly" aria-hidden="true"></span> EN Indexed · KO book missing</span>
      <span class="legend-item"><span class="swatch swatch-missing" aria-hidden="true"></span> Not in corpus</span>
    </div>

    <div class="corpus-controls" role="region" aria-label="Filter and expand corpus map">
      <div class="filter-group" role="group" aria-label="Filter by status">
        <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All ({total_books + 4})</button>
        <button type="button" class="filter-btn" data-filter="en" aria-pressed="false">Has English</button>
        <button type="button" class="filter-btn" data-filter="ko" aria-pressed="false">Korean only</button>
        <button type="button" class="filter-btn" data-filter="missing" aria-pressed="false">Not in corpus</button>
      </div>
      <div class="control-right">
        <label class="visually-hidden" for="map-search">Filter books and essay titles</label>
        <input id="map-search" class="map-filter-input" type="search" autocomplete="off" placeholder="Filter titles (Korean or English)..." />
        <button type="button" class="text-btn" id="expand-all">Expand all TOCs</button>
        <button type="button" class="text-btn" id="collapse-all">Collapse all</button>
      </div>
    </div>

    <nav class="corpus-jump" aria-label="Corpus sections">
      <a href="#sec-essays">Essay collections (12)</a>
      <a href="#sec-talks">Dharma talks (2)</a>
      <a href="#sec-selections">Aphorisms &amp; selections (4)</a>
      <a href="#sec-travel">Travel (1)</a>
      <a href="#sec-translations">Translations &amp; biography (13)</a>
      <a href="#sec-other-books">Co-authored, children’s &amp; letters (6)</a>
      <a href="#sec-periodicals">Periodicals &amp; newspapers</a>
      <a href="#sec-english">English editions</a>
    </nav>

    <p class="filter-status" id="filter-status" aria-live="polite" hidden></p>

    {"".join(rendered_sections)}
    {periodicals_section}
    {english_section}

    <p class="corpus-sources-note">
      <strong>Scope and method.</strong> Counts and tables of contents on this page are generated directly from the digitized Korean editions, aligned English translations, and site pages. Book listings follow the <a href="{CLEAN94_BIB}">Malgo Hyanggiropge Foundation bibliography</a>, first-edition catalog records, and Yeo Taedong’s 2021 dissertation. Posthumous Korean compilations of previously unpublished talks (such as 2024 lecture volumes) lie outside this lifetime print map.
    </p>
  </main>

  <footer class="site-footer">
    <div class="wrap footer-compact">
      <p><strong>Beopjeonghak.</strong> Return to <a href="index.html">Beopjeonghak</a>, <a href="collections.html">Books</a>, or <a href="search.html">Search the Writings</a>.</p>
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
        f"Wrote {out_path.name}: {total_books} Korean books ({books_ko_digitized} digitized, "
        f"{books_en_only} EN-only, {books_missing} missing), {toc_total_digitized} TOC entries "
        f"({toc_full_en} full EN, {toc_partial_en} partial EN, {toc_ko_only} KO only, {toc_omitted} omitted)"
    )


if __name__ == "__main__":
    main()
