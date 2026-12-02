#!/usr/bin/env python3
"""Build research.html as a plain scholarly bibliography.

Entry citations for existing items are read from the saved copy of the earlier page
(tools/bibliography-source.html) so that Korean titles are never retyped. English
studies and translations come from tools/build_english_corpus.py (E list); the English
press list comes from Bibliography/english-references.json.

Run:   python3 tools/build_bibliography.py          (writes research.html, then checks)
Check: python3 tools/build_bibliography.py --check
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_english_corpus as ec  # noqa: E402

SRC = ROOT / "tools/bibliography-source.html"
PAGE = ROOT / "research.html"
UPDATED = "December 2, 2026"
e = html.escape
old = SRC.read_text(encoding="utf-8")


def cite(id_):
    """Citation HTML of an entry on the earlier page, without the bold author span."""
    a = old[old.index(f'id="{id_}"'):]
    a = a[:a.index("</article>")]
    m = re.search(r'<h3 class="work-citation">(.*?)</h3>', a, re.S)
    c = m.group(1).strip()
    return re.sub(r'<span class="author">(.*?)</span>', r"\1", c, count=1, flags=re.S)


def strip_author(c):
    return re.sub(r'<span class="author">(.*?)</span>', r"\1", c, count=1, flags=re.S)


SECTIONS = []  # (id, title, tag, groups[(subtitle or None, [entries])])


def ent(id_, c, links=(), note="", anchors=()):
    return dict(id=id_, cite=c, links=list(links), note=note, anchors=list(anchors))


# ---------- I. Works by Beopjeong ----------
en_ids = {x["id"]: x for x in ec.E}
translations = [
    ent("2006-may-all-beings", cite("2006-may-all-beings"), [("Contents", "may-all-beings-be-happy.html")]),
    ent("2006-mirror-of-zen", strip_author(en_ids["2006-mirror-of-zen"]["cite"]),
        [("Publisher", "https://shambhala.com/authors/g-n/boep-joeng.html")],
        "English version of Beopjeong’s Korean translation of 『선가귀감』."),
    ent("2010-barry-sound-of-water", strip_author(en_ids["2010-barry-sound-of-water"]["cite"]),
        [("Publisher", "https://www.hanbooks.com/soofwasoofwi.html"), ("Full text", "https://terebess.hu/zen/mesterek/BeopJeong.html")]),
    ent("2012-bannon-meditations", strip_author(en_ids["2012-bannon-meditations"]["cite"])),
    ent("2021-pure-fragrant-prose", cite("2021-pure-fragrant-prose"),
        [("Editions", "pure-and-fragrant.html#editions"), ("PDF", "https://www.buddhism.or.kr/board/file_down.php?baidx=290943")]),
]
korean_items = [
    ent("1966-dont-let-history", cite("1966-dont-let-history"), [("RISS", "https://www.riss.kr/link?id=T15787677")],
        "Reprinted in Yeo Taedong’s dissertation, pp. 178–179, n. 390."),
    ent("1972-book-i-read", cite("1972-book-i-read"),
        [("Translation", "geu-yeoreum-1972.html#translation"), ("Scan", "geu-yeoreum-1972.html#scan"),
         ("Naver News Library", "https://newslibrary.naver.com/viewer/index.naver?publishDate=1972-08-02&officeId=00020&pageNo=5")]),
]
recordings = [
    ent("1980-may-17-1980",
        'May 18 Memorial Foundation (<span lang="ko">5·18기념재단</span>). “<span lang="ko">5·18민주화운동 전후 영상 7</span>” [Footage before and after May 18, no. 7]. Buddhist lecture at Gwangju Citizens’ Hall, May 17, 1980. Video.',
        [("YouTube", "https://www.youtube.com/watch?v=NnVhYEEC4lE"), ("Oral history", "media.html#oral-history")]),
    ent("1994-dharma-talk-videos",
        'Malgo Hyanggiropge (<span lang="ko">맑고 향기롭게</span>). Dharma talk recordings and Seon calligraphy, 1994–2010. Online collection.',
        [("Videos", "http://beopjeong.clean94.or.kr/video"), ("Calligraphy", "http://beopjeong.clean94.or.kr/calligraphy"),
         ("YouTube", "https://www.youtube.com/channel/UC1OB-Ua5tGUwHeUyFy6YeJQ"), ("By date", "media.html#talks")]),
]
SECTIONS.append(("primary-pdfs", "Works by Beopjeong", "primary",
                 [("English translations", translations), ("Korean writings cited", korean_items), ("Recordings", recordings)]))

# ---------- II. Periodicals, archives and reference ----------
i = old.index('<div class="ssial-table-wrap">')
ssial_table = old[i:old.index("</table>", i) + len("</table>")] + "\n</div>"
archives = [
    ent("1972-ssial-ui-sori",
        'Ham Seokheon Memorial Foundation (<span lang="ko">함석헌기념사업회</span>). <cite>Ssi’al-ui sori</cite> (<span lang="ko">씨알의 소리</span>), nos. 1–94 (1970–1980). Full-issue scans. Beopjeong’s 13 contributions, 1972–1978, are listed below.',
        [("Issue viewer", "https://www.ssialsori.org/66"), ("Texts and translations", "writings.html")]),
    ent("1970-korea-democracy-foundation",
        'Korea Democracy Foundation (<span lang="ko">민주화운동기념사업회</span>). Open Archives. archives.kdemo.or.kr.',
        [("Ssi’al-ui sori holdings", "https://archives.kdemo.or.kr/search/total-search?QU=%EC%94%A8%EC%95%8C%EC%9D%98+%EC%86%8C%EB%A6%AC"),
         ("Beopjeong and the 1971 council", "https://archives.kdemo.or.kr/contents/view/29"),
         ("1974 declaration", "https://dict.kdemo.or.kr/entry/177/")]),
    ent("1970-national-assembly-library",
        'National Assembly Library of Korea. <cite>Ssi’al-ui sori</cite>, serial record SERL1000000331.',
        [("Record", "https://dl.nanet.go.kr/detail/SERL1000000331")]),
    ent("1953-sasangge-master-table",
        'National Assembly Library of Korea. <cite>Sasangge</cite> (<span lang="ko">사상계</span>) master table of contents and name index, MONO12025000071995.',
        [("Record", "https://dl.nanet.go.kr/detail/MONO12025000071995"),
         ("KDF holdings", "https://archives.kdemo.or.kr/search/total-search?QU=%20%EC%82%AC%EC%83%81%EA%B3%84&TagSearch=on")]),
    ent("n-official-web-book",
        'Malgo Hyanggiropge (<span lang="ko">사단법인 맑고 향기롭게</span>). Beopjeong web-book reader, chronology and list of books. beopjeong.clean94.or.kr.',
        [("Web-book", "http://beopjeong.clean94.or.kr/ebook.php"), ("Chronology", "http://beopjeong.clean94.or.kr/content/page12"),
         ("Books", "http://beopjeong.clean94.or.kr/content/page13")]),
    ent("n-encyclopedia-korean-culture",
        'Academy of Korean Studies. <cite>Encyclopedia of Korean Culture</cite> (<span lang="ko">한국민족문화대백과사전</span>). Entries “<span lang="ko">무소유</span>” and “<span lang="ko">민주수호국민협의회</span>.”',
        [("Musoyu", "https://encykorea.aks.ac.kr/Article/E0071833"), ("1971 council", "https://encykorea.aks.ac.kr/Article/E0068054")]),
    ent("n-korea-citation-index",
        'National Research Foundation of Korea. Korea Citation Index (KCI). kci.go.kr.',
        [("Search: 법정스님", "https://www.kci.go.kr/kciportal/po/search/poArtiSearList.kci?poSearchBean.conditionList=KEYALL&poSearchBean.keywordList=%EB%B2%95%EC%A0%95%EC%8A%A4%EB%8B%98")]),
]
SECTIONS.append(("archives", "Periodicals, archives and reference", "archive", [(None, archives)]))

# ---------- III. Studies in Korean ----------
def kc(id_):
    return en_ids[id_]["cite"] if id_ in en_ids else cite(id_)

ko = [
    ent("2010-heo-woo-sung", cite("2010-heo-woo-sung"),
        [("Full text", "https://www.budreview.com/news/articleView.html?idxno=955"), ("Record", "https://dl.nanet.go.kr/detail/KINX2010098712")]),
    ent("2010-im-heon-yeong", cite("2010-im-heon-yeong"),
        [("Full text", "https://www.budreview.com/news/articleView.html?idxno=956"), ("Record", "https://dl.nanet.go.kr/detail/KINX2010098713")]),
    ent("2025-kim-hyungrog-musoyu", strip_author(kc("2025-kim-hyungrog-musoyu")),
        [("KCI", "https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci")]),
    ent("2021-park-cheon-walden", strip_author(kc("2021-park-cheon-walden")), [("DOI", "https://doi.org/10.14376/lar.2021.26.1.43")]),
    ent("2015-park-kyuri-seon", strip_author(kc("2015-park-kyuri-seon")), [("OpenAlex", "https://openalex.org/W2954201766")]),
    ent("2021-sin-myunghee-courtyard", strip_author(kc("2021-sin-myunghee-courtyard")), [("DOI", "https://doi.org/10.22253/jss.2021.12.60.139")]),
    ent("2020-yeo-taedong-late", cite("2020-yeo-taedong-late"),
        [("DOI", "https://doi.org/10.24956/SSC.28.7"), ("KISS", "https://kiss.kstudy.com/Detail/Ar?key=3803769")]),
    ent("2020-yeo-taedong-existential", cite("2020-yeo-taedong-existential"),
        [("DOI", "https://doi.org/10.35768/taegak.2020..34.007"),
         ("KCI", "https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART002671239")]),
    ent("2021-yeo-taedong-1970s", cite("2021-yeo-taedong-1970s"),
        [("DOI", "https://doi.org/10.33521/jbs.2021.13.1.41"), ("PDF", "https://www.e-jbs.org/download/download_pdf?pid=jbs-13-1-41")]),
    ent("2020-yeo-taedong-phd", cite("2020-yeo-taedong-phd"),
        [("RISS", "https://www.riss.kr/link?id=T15787677")]),
    ent("2025-yeo-taedong-early", cite("2025-yeo-taedong-early"),
        [("DOI", "https://doi.org/10.33521/jbs.2025.17.1.164"), ("PDF", "https://www.e-jbs.org/download/download_pdf?pid=jbs-17-1-164")]),
    ent("2025-yeo-taedong-bhikkhu", cite("2025-yeo-taedong-bhikkhu"),
        [("KOBIC", "https://kobic.net/book/bookInfo/view.do?isbn=9791192925271"), ("Review", "http://www.ibulgyo.com/news/articleView.html?idxno=423224")]),
    ent("2025-yeo-taedong-democratization", cite("2025-yeo-taedong-democratization"),
        [("DOI", "https://doi.org/10.35388/buddhi.26..202512.001"),
         ("KCI", "https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART003288813")]),
]
SECTIONS.append(("korean-scholarship", "Studies in Korean", "kr-scholarship", [(None, ko)]))

# ---------- IV. Studies in English ----------
def ee(id_, links=None, note=None):
    x = en_ids[id_]
    return ent(id_, strip_author(x["cite"]), x["links"] if links is None else links, x["desc"] if note is None else note)

en = [
    ee("2014-bu-chi-environmental", note="Three mentions: the expanded self; the Malgo Hyanggiropge movement."),
    ee("1992-buswell-zen-monastic", note="As “Popchong”: pp. xii, 43–44, 148, 156 n. 22, 204, 227."),
    ee("2024-hong-mideum-gwaneum", note="The Gwan-eum statue at Gilsangsa, p. 11."),
    ee("2010-jorgensen-minjung", note="House arrest and the 1975 democracy conference, p. 277; environmental work, p. 294."),
    ee("2026-kweon-yejun-land", note="Abstract only."),
    ee("2014-lee-sangyeop-donne-merton", note="Abstract only."),
    ee("2008-lee-youngho-mirror", note=""),
    ee("2016-mcdaniel-rowe-leisure", note="Gilsangsa and its donor, p. xi."),
    ee("2014-worldmark-south-korea", note="<em>Musoyu</em> as a best seller, p. 218."),
    ee("2011-senecal-kanhwa", note="Kilsang-sa, Torcy (1993), p. 92."),
    ee("2016-senecal-songchol", note="Bibliography only, p. 131."),
    ent("2021-wegehaupt-matty-entering", cite("2021-wegehaupt-matty-entering"),
        [("Contents", "pure-and-fragrant.html#introduction"), ("PDF", "texts/entering-beopjeongs-world.pdf")]),
    ent("2026-wegehaupt-matty-what", cite("2026-wegehaupt-matty-what"),
        [("Essay", "https://omatty123.github.io/beopjeong-site/#essay")]),
]
SECTIONS.append(("english-comparative", "Studies in English", "en-study", [(None, en)]))

# ---------- V. Press ----------
def P(id_, author, title_html, url, pub, date, anchors=(), ko=True):
    a = f"{author}. " if author else ""
    lang = ' lang="ko"' if ko else ""
    return ent(id_, f'{a}“<a href="{e(url)}"{lang}>{title_html}</a>.” <cite>{pub}</cite>, {date}.', anchors=anchors)

press_ko = [
    P("press-2004-beopbo-seonga", "", "법정 스님이 전하는 선가귀감", "https://www.beopbo.com/news/articleView.html?idxno=29273", "Beopbo Sinmun", "August 10, 2004"),
    P("press-2005-bulgyo-seongjeon", "", "광복60 불교60 기획", "http://www.ibulgyo.com/news/articleView.html?idxno=67603", "Bulgyo Sinmun", "August 17, 2005"),
    P("press-2006-bulgyo-hwaeom", "", "화엄사상 핵심 담은 발췌 번역본", "http://www.ibulgyo.com/news/articleView.html?idxno=76487", "Bulgyo Sinmun", "October 11, 2006", anchors=["2006-scriptural-translations"]),
    P("press-2010-hani-musoyu", "", "법정 스님 ‘무소유’ 마저도 ‘소유’ 말라", "https://www.hani.co.kr/arti/society/obituary/409486.html", "Hankyoreh", "March 11, 2010"),
    P("press-2010-hani-bulilam", "Jo Hyeon (조현)", "법정스님, 17년간 머물던 불일암엔", "https://www.hani.co.kr/arti/well/news/938958.html", "Hankyoreh", "March 14, 2010"),
    P("press-2010-hani-manuscript", "", "법정 스님의 미발표 원고 발견", "https://www.hani.co.kr/arti/culture/culture_general/413429.html", "Hankyoreh", "March 31, 2010"),
    P("press-2011-shindonga-dobeop", "Jo Seongsik", "생명운동 기수 도법 스님의 쾌도난담", "https://shindonga.donga.com/people/article/all/13/110723/1", "Shindonga", "November 22, 2011", anchors=["2011-disciple-monastic"]),
    P("press-2018-beopbo-ham", "", "60. 법정 스님과 함석헌", "https://www.beopbo.com/news/articleView.html?idxno=102788", "Beopbo Sinmun", "April 3, 2018"),
    P("press-2020-shindonga-deokjo", "Jeong Hyeonsang", "맏상좌 덕조스님 “큰스님 겸손 마음에 사무쳐”", "https://shindonga.donga.com/people/article/all/13/1982179/1", "Shindonga", "February 19, 2020"),
    P("press-2020-hyunbul-royalties", "Byeon Taekju (변택주)", "청빈, 선택한 가난은 사랑이다", "https://www.hyunbulnews.com/news/articleView.html?idxno=302637", "Hyundae Bulgyo", "February 21, 2020"),
    P("press-2020-bulgyo-poet", "Yeo Taedong (여태동)", "[법정스님 열반 10주기 특별기획] ⑯ 시인 법정스님의 면모", "http://www.ibulgyo.com/news/articleView.html?idxno=207645", "Bulgyo Sinmun", "August 24, 2020", anchors=["2019-1970s-resistance-poems"]),
    P("press-2020-bulgyo-democracy", "Yeo Taedong (여태동)", "[법정스님 열반 10주기 특별기획] ⑰ 사회민주화 운동가의 면모", "http://www.ibulgyo.com/news/articleView.html?idxno=208242", "Bulgyo Sinmun", "October 3, 2020"),
    P("press-2021-bbs-kimdongsu", "Jin Jaehun (진재훈)", "‘형의 보살행 이어 가겠습니다’...지광 김동수 열사 동생 동채씨", "https://news.bbsi.co.kr/news/articleView.html?idxno=3032774", "BBS", "May 25, 2021"),
    P("press-2024-bulkwang-kimdongsu", "", "[무등등無等等, 광주 무등산] 5·18민주화운동과 김동수 열사", "https://www.bulkwang.co.kr/news/articleView.html?idxno=38527", "Bulkwang Media", "January 25, 2024", anchors=["2020-may-1980-gwangju"]),
    P("press-2025-hani-resistance", "Park Yeongryul (박영률)", "독재정권에 맞선 ‘무소유’ 법정 스님", "https://www.hani.co.kr/arti/culture/book/1184691.html", "Hankyoreh", "February 28, 2025"),
    P("press-2025-hyunbul-518", "Sin Jungil (신중일)", "[5.18 45주년 특집] 군부독재 맞선 불교 사부대중", "https://www.hyunbulnews.com/news/articleView.html?idxno=419293", "Hyundae Bulgyo", "May 21, 2025"),
    P("press-2026-hyunbul-award", "Im Eunho (임은호)", "법정 스님 무소유 사상 현대적 조명…청라 스님 ‘대상’", "https://www.hyunbulnews.com/news/articleView.html?idxno=506274", "Hyundae Bulgyo", "November 8, 2026", anchors=["2026-2nd-academic-conference"]),
]
refs = json.load(open(ec.SRC))["items"]
MONTHS = "January February March April May June July August September October November December".split()


def us_date(d):
    """'12 March 2010' -> ('March 12, 2010', sortkey); leaves other forms as they are."""
    m = re.search(r"(\d{1,2}) (" + "|".join(MONTHS) + r") (\d{4})", d)
    if m:
        day, mon, yr = m.groups()
        return d[:m.start()] + f"{mon} {int(day)}, {yr}" + d[m.end():], (int(yr), MONTHS.index(mon), int(day))
    m = re.search(r"(" + "|".join(MONTHS) + r") (\d{4})", d)
    return d, ((int(m.group(2)), MONTHS.index(m.group(1)), 0) if m else (0, 0, 0))


press_en = []
rows = []
for r in refs:
    if r["category"].startswith("4") and "Korean-language" not in r["author_translator"]:
        pub, _, date = (r.get("publication") or "").partition(", ")
        if pub.startswith("Jogye Order News"):
            pub, date = "Jogye Order News", date.replace("jokb.org, ", "")
        date, key = us_date(date)
        rows.append((key, r, pub, date))
for n, (_, i, pub, date) in enumerate(sorted(rows, key=lambda x: x[0])):
    who = "" if i["author_translator"].startswith("(") else i["author_translator"]
    press_en.append(P(f"press-en-{n+1:02d}", e(who), e(i["title"]), i["url"], e(pub), e(date), anchors=["english-press-2008-2026"] if n == 0 else [], ko=False))
SECTIONS.append(("press-interviews", "Press", "press", [("Korean", press_ko), ("English", press_en)]))

# ---------- render ----------
def links_html(links):
    if not links:
        return ""
    return ' <span class="bib-links">' + " · ".join(f'<a href="{e(u)}">{l}</a>' for l, u in links) + "</span>"


def entry_html(x, tag):
    anchors = "".join(f'<span id="{a}"></span>' for a in x["anchors"])
    note = f' <span class="bib-note">{x["note"]}</span>' if x["note"] else ""
    body = f'<li class="ledger-item bib" id="{x["id"]}" data-tags="{tag}">{anchors}{x["cite"]}{links_html(x["links"])}{note}'
    if x["id"] == "1972-ssial-ui-sori":
        body += "\n" + ssial_table
    return body + "</li>"


def section_html(sid, title, tag, groups):
    out = [f'    <section id="{sid}" class="research-section bib-section" aria-labelledby="h-{sid}">',
           f'      <h2 id="h-{sid}">{title}</h2>']
    for sub, items in groups:
        if sub:
            out.append(f"      <h3>{sub}</h3>")
        out.append('      <ul class="bib-list">')
        out += ["        " + entry_html(x, tag) for x in items]
        out.append("      </ul>")
    out.append("    </section>")
    return "\n".join(out)


NAMES = ec.NAMES

head = old[:old.index("</head>")]
head = re.sub(r"\s*<style>\.names-table.*?</style>", "", head, flags=re.S)
CSS = """  <style>
    .page-research .bib-intro { max-width: 70ch; margin: .25rem 0 0; color: var(--ink-secondary); }
    .page-research .bib-contents { display: flex; flex-wrap: wrap; gap: .25rem 1.25rem; margin: 1rem 0 0; padding: 0; list-style: none; font-size: .95rem; }
    .page-research .bib-section { padding-block: 1.75rem .5rem; border-top: 1px solid var(--rule, #ddd); margin-top: 1.25rem; }
    .page-research .bib-section h2 { font-size: 1.35rem; margin: 0 0 .75rem; }
    .page-research .bib-section h3 { font-size: 1rem; font-weight: 650; margin: 1.25rem 0 .5rem; }
    .page-research .bib-list { list-style: none; margin: 0; padding: 0; max-width: 78ch; }
    .page-research li.ledger-item.bib { display: block; padding-block: 0; border: 0; }
    .page-research .bib { padding-inline-start: 2em; text-indent: -2em; margin: 0 0 .7rem; line-height: 1.55; overflow-wrap: anywhere; }
    .page-research .bib > * { text-indent: 0; }
    .page-research .bib-links { font-size: .88rem; white-space: normal; }
    .page-research .bib-links a { text-underline-offset: .17em; }
    .page-research .bib-note { display: block; font-size: .88rem; color: var(--ink-secondary); margin-top: .1rem; }
    .page-research .bib .ssial-table-wrap { margin: .75rem 0 1rem; }
    .page-research .names-table { border-collapse: collapse; font-size: .9rem; margin: .25rem 0 0; }
    .page-research .names-table td { padding: .3rem .9rem .3rem 0; border-bottom: 1px solid #ddd; vertical-align: top; }
    .page-research .names-table td:first-child { white-space: nowrap; font-weight: 600; }
    @media print {
      .page-research .filter-bar, .page-research .bib-contents, .page-research .site-header, .page-research .breadcrumb { display: none; }
      .page-research .bib { font-size: 10.5pt; margin-bottom: .35rem; }
    }
  </style>
"""
head += CSS + "</head>\n"
body_start = old[old.index('<body id="top"'):old.index('<section class="research-head"')]

counts = {sid: sum(len(g[1]) for g in groups) for sid, _, _, groups in SECTIONS}
total = sum(counts.values())
contents = "".join(f'<li><a href="#{sid}">{title}</a></li>' for sid, title, _, _ in SECTIONS) + '<li><a href="#gaps">Name forms and data</a></li><li><a href="#paper-projects">Proposed papers</a></li>'
intro = f'''    <section class="research-head" aria-labelledby="page-title">
      <h1 id="page-title">Bibliography <span class="ko" lang="ko">법정 연구 문헌</span></h1>
      <p class="bib-intro">Works by and about Beopjeong (법정, 1932–2010). {total} entries. Updated {UPDATED}. See also <a href="english-record.html">The English-Language Record on Beopjeong</a>.</p>
      <ul class="bib-contents">{contents}</ul>
    </section>

    <section class="filter-bar" aria-label="Search the bibliography" hidden>
      <div class="filter-controls" role="group" aria-label="Category filter" hidden>
        <button class="filter-btn is-active" type="button" data-filter="all" aria-pressed="true">All</button>
      </div>
      <div class="search-field">
        <label class="visually-hidden" for="research-search">Search the bibliography</label>
        <input id="research-search" type="search" placeholder="Search authors, titles, Korean or English" autocomplete="off" />
        <span class="result-count" id="result-count" aria-live="polite"></span>
      </div>
    </section>

    <section id="archive-matches" aria-labelledby="archive-matches-title" hidden>
      <h2 id="archive-matches-title">Matching <i>Ssi’al-ui sori</i> records</h2>
      <ul></ul>
    </section>
    <div class="empty-state" id="empty-state" hidden>No matching entries. <button class="filter-btn" id="reset-research" type="button">Show all entries</button></div>
'''

names_rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in NAMES)
gaps = f'''    <section id="gaps" class="bib-section" aria-labelledby="h-gaps">
      <h2 id="h-gaps">Name forms and data</h2>
      <table class="names-table"><tbody>{names_rows}</tbody></table>
      <p>The English-language references as <a href="data/beopjeong-english-references.ris">RIS</a> · <a href="data/beopjeong-english-references.bib">BibTeX</a> · <a href="data/beopjeong-english-references.json">JSON</a>.</p>
    </section>
'''
pp = old[old.index('<section id="paper-projects"'):old.index("</main>")]
footer = old[old.index("</main>"):]
footer = re.sub(r"updated [A-Z][a-z]+ \d{1,2}, \d{4}\.", f"updated {UPDATED}.", footer)

page = (head + body_start + intro + "\n" + "\n\n".join(section_html(*s) for s in SECTIONS) + "\n\n" + gaps + "    " + pp + footer)


def check(t):
    ok = True
    ids = re.findall(r'\sid="([^"]+)"', t)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        print("DUPLICATE ids", dup); ok = False
    for gone in ["2023-curran-jesse-thich", "2002-fulton-bruce-koreas", "2020-koh-grace-praise", "Thich Nhat Hanh"]:
        if gone in t:
            print("still present:", gone); ok = False
    for need in ['id="archive-records"', 'id="research-search"', 'id="reset-research"', 'id="empty-state"', 'id="result-count"']:
        if need not in t:
            print("missing", need); ok = False
    if t.count('class="ledger-item bib"') != total:
        print("entry count mismatch"); ok = False
    print(f"{total} entries:", ", ".join(f"{k}={v}" for k, v in counts.items()), "| CHECK", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    if "--check" not in sys.argv:
        PAGE.write_text(page, encoding="utf-8")
    sys.exit(0 if check(PAGE.read_text(encoding="utf-8")) else 1)
