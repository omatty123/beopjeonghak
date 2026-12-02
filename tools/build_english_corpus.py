#!/usr/bin/env python3
"""Add the verified English-language corpus to research.html and write open-data exports.

Source of record: ~/Desktop/Project Beopjeong/Bibliography/english-references.json
Writes:  data/beopjeong-english-references.{json,ris,bib}
Edits:   research.html between <!-- EN-CORPUS:<name>:START/END --> markers (idempotent)
Check:   python3 tools/build_english_corpus.py --check
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path.home() / "Desktop/Project Beopjeong/Bibliography/english-references.json"
PAGE = ROOT / "research.html"
DATA = ROOT / "data"
UPDATED = "December 2, 2026"
e = html.escape

# ---- curated entries for the page (citations checked against the items themselves) ----
E = []
def add(sec, id_, year, tag, lang, cite, desc, links=()):
    E.append(dict(sec=sec, id=id_, year=year, tag=tag, lang=lang, cite=cite, desc=desc, links=list(links)))

# 01 primary: translations of his writing not yet on the page
add("primary", "2006-mirror-of-zen", "2006", "Translation", "EN",
    '<span class="author">Sŏsan Taesa (Hyujeong).</span> <cite>The Mirror of Zen: The Classic Guide to Buddhist Practice by Zen Master So Sahn</cite>. Translated from the Chinese by Boep Joeng [Beopjeong]; translated from the Korean by Hyon Gak. Shambhala, 2006.',
    "An English translation of Beopjeong’s Korean edition of 『선가귀감』 (Korean edition 2003). The Library of Congress heads it under “Pŏpchong.”",
    [("Publisher’s author page", "https://shambhala.com/authors/g-n/boep-joeng.html")])
add("primary", "2010-barry-sound-of-water", "2010", "Translation", "EN",
    '<span class="author">Beopjeong.</span> <cite>The Sound of Water, the Sound of Wind, and Other Early Works by a Mountain Monk</cite>. Translated by Brian Barry. Jain Publishing, 2010.',
    "Selections from <em>Musoyu</em> (1976), <em>Seo inneun saramdeul</em> (1978), <em>Yeonghon-ui moeum</em>, <em>Sanbang handam</em> (1983) and <em>Mulsori baramsori</em> (1986).",
    [("Publisher", "https://www.hanbooks.com/soofwasoofwi.html"), ("Full text (Terebess)", "https://terebess.hu/zen/mesterek/BeopJeong.html")])
add("primary", "2012-bannon-meditations", "2012", "Translation", "EN",
    '<span class="author">Beopjeong.</span> <cite>Meditations of a Zen Master: English–Korean Parallel Text Edition</cite>. Translated by David Bannon. The Bilingual Library, 2012.',
    "A parallel-text edition of selected essays.")

# 03 Korean scholarship not yet on the page
add("korean", "2015-park-kyuri-seon", "2015", "Journal article", "KR",
    '<span class="author">Park Kyuri (박규리).</span> “법정 『무소유』에서 드러나는 선적(禪的) 사유” [The Seon philosophy in Beopjeong’s <em>Musoyu</em>]. <cite>불교학보</cite> 70 (2015): 283–309.',
    "Reads <em>Musoyu</em> through Seon and Madhyamaka thought. English title and abstract.",
    [("OpenAlex record", "https://openalex.org/W2954201766")])
add("korean", "2021-park-cheon-walden", "2021", "Journal article", "KR",
    '<span class="author">Park Jong-mu (박종무) and Cheon Kyoung-ho (천경호).</span> “소로우의 『월든』과 법정의 『무소유』 그리고 ‘생명존중’” [Thoreau’s <em>Walden</em>, Beopjeong’s <em>Musoyu</em>, and respect for life]. <cite>문학과 종교</cite> 26, no. 1 (2021): 43–69.',
    "A comparative study of <em>Walden</em> and <em>Musoyu</em>.",
    [("DOI", "https://doi.org/10.14376/lar.2021.26.1.43")])
add("korean", "2021-sin-myunghee-courtyard", "2021", "Journal article", "KR",
    '<span class="author">Sin Myung-hee (신명희).</span> “The World of the ‘Inner Courtyard’ of Beopjeong Seen from the Viewpoint of the Zen Thought.” <cite>선학</cite> [Journal of Seon Studies] 60 (2021): 139–175.',
    "Reads Beopjeong’s “inner courtyard” (안뜰) through Seon thought.",
    [("DOI", "https://doi.org/10.22253/jss.2021.12.60.139")])
add("korean", "2025-kim-hyungrog-musoyu", "2025", "Journal article", "KR",
    '<span class="author">Kim Hyungrog (김형록).</span> “법정스님의 ‘무소유’, 고집멸도에 기반한 마음치유의 길” [A therapeutic understanding of Beopjeong’s <em>Musoyu</em> framed by the Four Noble Truths]. <cite>불교문예연구</cite> 26 (2025): 47–81.',
    "A corpus-based reading of <em>Musoyu</em> through the Four Noble Truths.",
    [("KCI record", "https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci")])

# 04 English scholarship and reference
add("english", "1992-buswell-zen-monastic", "1992", "Book", "EN",
    '<span class="author">Buswell, Robert E., Jr.</span> <cite>The Zen Monastic Experience: Buddhist Practice in Contemporary Korea</cite>. Princeton University Press, 1992.',
    "An eyewitness account of Songgwang-sa that names him six times as “Popchong”: thanked in the preface (p. xii); explaining Buddha’s Birthday lanterns (pp. 43–44); appointed head of the Pojo Sasang Yŏn’guwŏn in 1987 (p. 148); his 1976 translation of 『선가귀감』 (p. 156 n. 22); as provost, distinguishing sanction from transmission (p. 204); drawing monk-intellectuals to the monastery (p. 227).")
add("english", "2008-lee-youngho-mirror", "2008", "Review", "EN",
    '<span class="author">Lee Young Ho.</span> Review of <cite>The Mirror of Zen</cite>, by Zen Master So Sahn, translated by Boep Joeng and Hyon Gak. <cite>The Review of Korean Studies</cite> 11, no. 1 (2008): 169–171.',
    "Reviews the English translation of Beopjeong’s Korean 『선가귀감』.",
    [("OpenAlex record", "https://openalex.org/W2160483030")])
add("english", "2010-jorgensen-minjung", "2010", "Book chapter", "EN",
    '<span class="author">Jorgensen, John.</span> “Minjung Buddhism: A Buddhist Critique of the Status Quo—Its History, Philosophy, and Critique.” In <cite>Makers of Modern Korean Buddhism</cite>, edited by Jin Y. Park, 275–313. SUNY Press, 2010.',
    "Names “Pŏpchŏng” as a Songgwang-sa dissident placed under house arrest after the 1975 citizens’ conference for democracy, and his teaching of early Buddhism at Haein-sa (p. 277); later notes his environmental work (p. 294).",
    [("Project MUSE", "https://muse.jhu.edu/book/153")])
add("english", "2011-senecal-kanhwa", "2011", "Journal article", "EN",
    '<span class="author">Senécal, Bernard.</span> “A Critical Reflection on the Chogye Order’s Campaign for the Worldwide Propagation of Kanhwa Sŏn 看話禪.” <cite>Journal of Korean Religions</cite> 2, no. 1 (2011): 75–105.',
    "Notes Kilsang-sa in Torcy, near Paris, founded by Pŏpchŏng in 1993 (p. 92).",
    [("DOI", "https://doi.org/10.1353/jkr.2011.0004")])
add("english", "2014-bu-chi-environmental", "2014", "Journal article", "EN",
    '<span class="author">Bu, Nam Chul, and Young-hae Chi.</span> “The Christian and Buddhist Environmental Movements in Contemporary Korea.” <cite>Korea Journal</cite> 54, no. 4 (2014): 52–79.',
    "Three mentions: his idea of the expanded self and the Malgo Hyanggiropge movement.",
    [("PDF (Korea Journal)", "https://accesson.kr/kj/assets/pdf/8364/journal-54-4-52.pdf")])
add("english", "2014-lee-sangyeop-donne-merton", "2014", "Journal article", "EN",
    '<span class="author">Lee, Sangyeop.</span> “The Thought of Buddhism’s Interdependence Reflected in Donne and Merton.” <cite>Journal of Medieval and Early Modern English Studies</cite> 24, no. 1 (2014): 69–96.',
    "Mentions Beopjeong in its abstract.",
    [("DOI", "https://doi.org/10.17054/jmemes.2014.24.1.69")])
add("english", "2014-worldmark-south-korea", "2014", "Reference", "EN",
    '<span class="author">Reinschmidt, Michael; revised by Myung-Sahm Suh.</span> “South Korea.” In <cite>Worldmark Encyclopedia of Religious Practices</cite>, 2nd ed., vol. 4, 211–224. Gale, 2014.',
    "One sentence names Beopjeong among modern Buddhist authors and <em>Musoyu</em> as a best seller (p. 218).")
add("english", "2016-mcdaniel-rowe-leisure", "2016", "Book", "EN",
    '<span class="author">McDaniel, Justin Thomas, and Mark Michael Rowe.</span> <cite>Architects of Buddhist Leisure: Socially Disengaged Buddhism in Asia’s Museums, Monuments, and Amusement Parks</cite>. University of Hawai‘i Press, 2016.',
    "A visit to Gilsangsa and the donation that founded it (p. xi).",
    [("Open access (Project MUSE)", "https://muse.jhu.edu/pub/5/oa_monograph/book/49883")])
add("english", "2016-senecal-songchol", "2016", "Journal article", "EN",
    '<span class="author">Senécal, Bernard.</span> “The Philosophy of Sŏn Master T’oeong Sŏngch’ŏl (1912–1993).” <cite>Journal of Korean Religions</cite> 7, no. 1 (2016): 93–132.',
    "Cites 『설전: 법정이 묻고 성철이 답하다』 (2016) in its bibliography (p. 131).",
    [("DOI", "https://doi.org/10.1353/jkr.2016.0003")])
add("english", "2024-hong-mideum-gwaneum", "2024", "Journal article", "EN",
    '<span class="author">Hong, Mideum.</span> “The Virgin Mary with the Face of Gwan-eum: Theological Reflection on Choi Jong-tae’s Artworks.” <cite>Maria: A Journal of Marian Studies</cite>, n.s. 4, no. 1 (2024): 1–16.',
    "Beopjeong asked Choi Jong-tae to make the Gwan-eum statue for Gilsangsa as a sign of religious harmony (p. 11).")
add("english", "2026-kweon-yejun-land", "2026", "Dissertation", "EN",
    '<span class="author">Kweon, Yejun.</span> “Caring for the Land, Sustaining Life: Gender, Everyday Labor, and Environmental Consciousness.” PhD diss., University of Hawai‘i at Mānoa, 2026.',
    "Mentions Beopjeong in its abstract.",
    [("OpenAlex record", "https://openalex.org/W7167397964")])

# ---- render helpers ----
def item_html(x):
    tags = {"primary": "en-study", "korean": "kr-scholarship", "english": "en-study"}[x["sec"]]
    links = " ".join(f'<a href="{e(u)}">{e(l)}</a>' for l, u in x["links"])
    links_html = f'\n            <p class="ledger-links">{links}</p>' if links else ""
    return f'''        <article class="ledger-item" id="{x["id"]}" data-tags="{tags}">
          <div class="ledger-meta"><a class="ledger-year" href="#{x["id"]}" title="Link to this entry">{x["year"]}</a><span class="tag">{e(x["tag"])}</span><span class="lang-code">{x["lang"]}</span></div>
          <div class="ledger-body">
            <h3 class="work-citation">{x["cite"]}</h3>
            <p class="ledger-desc">{x["desc"]}</p>{links_html}
          </div>
        </article>'''

refs = json.load(open(SRC))["items"]
press = sorted([i for i in refs if i["category"].startswith("4") and "Korean-language" not in i["author_translator"]],
               key=lambda i: (i.get("year") or 0, i.get("publication") or ""))

def press_html():
    lis = []
    for i in press:
        who = i["author_translator"]
        who = "" if who.startswith("(") else e(who) + ". "
        pub = e(i.get("publication") or "")
        lis.append(f'              <li>{who}<a href="{e(i["url"])}">{e(i["title"])}</a>. <cite>{pub}</cite>.</li>')
    return f'''        <article class="ledger-item" id="english-press-2008-2026" data-tags="press">
          <div class="ledger-meta"><a class="ledger-year" href="#english-press-2008-2026" title="Link to this entry">2008–2026</a><span class="tag">English press</span><span class="lang-code">EN</span></div>
          <div class="ledger-body">
            <h3>English-language press</h3>
            <p class="ledger-desc">{len(press)} reports and opinion pieces in Korea’s English-language papers and agencies. Most date from his death in March 2010 and its first anniversary.</p>
            <ul class="press-citations">
{chr(10).join(lis)}
            </ul>
          </div>
        </article>'''

NAMES = [("Beopjeong", "Revised Romanization; most press since 2000, Korean journals, <cite>Pure and Fragrant</cite>"),
         ("Beop Jeong, Beop-jeong", "<cite>The Korea Times</cite> (2008–2010); <cite>May All Beings Be Happy</cite>"),
         ("Pŏpchŏng", "McCune–Reischauer; Jorgensen (2010), Senécal (2011, 2016)"),
         ("Popchong", "Buswell (1992)"),
         ("Pǒpchong, 1932-2010", "ATLA Religion Database subject heading"),
         ("Pŏpchong", "Library of Congress heading (<cite>The Mirror of Zen</cite>)"),
         ("Boep Joeng", "Shambhala, <cite>The Mirror of Zen</cite> (2006)"),
         ("Bopjong, Bop Jong", "Brian Barry translation (2010); Wikidata Q12598060"),
         ("Beobjeong", "Park Kyuri (2015), English title")]

def gaps_html():
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in NAMES)
    return f'''        <div class="gap-item">
          <h3>Names and catalogue headings</h3>
          <p>Search every form; catalogues disagree.</p>
          <table class="names-table"><tbody>{rows}</tbody></table>
        </div>

        <div class="gap-item">
          <h3>Download the English bibliography</h3>
          <p>All {len(refs)} verified English-language references, for citation managers: <a href="data/beopjeong-english-references.ris">RIS</a> · <a href="data/beopjeong-english-references.bib">BibTeX</a> · <a href="data/beopjeong-english-references.json">JSON</a>. The <a href="english-record.html">English-language record</a> report describes how they were found and compares Beopjeonghak with scholarly sites for other great monastics.</p>
        </div>'''

BLOCKS = {
    "primary": ("primary-pdfs", "\n".join(item_html(x) for x in E if x["sec"] == "primary")),
    "korean": ("korean-scholarship", "\n".join(item_html(x) for x in E if x["sec"] == "korean")),
    "english": ("english-comparative", "\n".join(item_html(x) for x in E if x["sec"] == "english")),
    "press": ("press-interviews", press_html()),
}

def inject(t):
    for name, (sid, body) in BLOCKS.items():
        start, end = f"<!-- EN-CORPUS:{name}:START -->", f"<!-- EN-CORPUS:{name}:END -->"
        block = f"{start}\n{body}\n        {end}"
        if start in t:
            t = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda m: block, t, flags=re.S)
        else:
            i = t.index(f'id="{sid}"')
            j = t.index('<div class="ledger-list">', i) + len('<div class="ledger-list">')
            k = t.index("</section>", j)
            close = t.rindex("</div>", j, k)  # end of ledger-list
            t = t[:close] + "  " + block + "\n      " + t[close:]
    start, end = "<!-- EN-CORPUS:gaps:START -->", "<!-- EN-CORPUS:gaps:END -->"
    block = f"{start}\n{gaps_html()}\n        {end}"
    if start in t:
        t = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda m: block, t, flags=re.S)
    else:
        i = t.index('id="gaps"'); j = t.index('<div class="gaps-grid">', i) + len('<div class="gaps-grid">')
        t = t[:j] + "\n        " + block + t[j:]
    if ".names-table" not in t:
        t = t.replace("</head>", "  <style>.names-table{width:100%;border-collapse:collapse;font-size:.88rem;margin-top:6px}.names-table td{padding:4px 6px;border-bottom:1px solid #ddd;vertical-align:top}.names-table td:first-child{white-space:nowrap;font-weight:600}</style>\n</head>", 1)
    t = re.sub(r"updated [A-Z][a-z]+ \d{1,2}, \d{4}\. https://beopjeonghak\.vercel\.app/research\.html", f"updated {UPDATED}. https://beopjeonghak.vercel.app/research.html", t)
    t = re.sub(r"Last updated [A-Z][a-z]+ \d{1,2}, \d{4}", f"Last updated {UPDATED}", t)
    return t

# ---- exports ----
def ris_type(i):
    f = (i.get("format") or "").lower(); c = i["category"][0]
    if c == "1": return "BOOK" if f == "book" else "ELEC"
    if c == "4": return "NEWS"
    if "book" in f: return "BOOK"
    if "article" in f or c == "2": return "JOUR"
    return "ELEC"

def exports():
    DATA.mkdir(exist_ok=True)
    clean = []
    for n, i in enumerate(refs, 1):
        url = i.get("url") or ""
        clean.append({"id": f"bjh-en-{n:03d}", "type": ris_type(i), "authors": i["author_translator"], "title": i["title"],
                      "year": i.get("year"), "publication": i.get("publication"), "url": url if url.startswith("http") else None,
                      "name_spelling": i.get("name_spelling"), "treatment": i.get("treatment"),
                      "category": i["category"].split(" ", 1)[1]})
    (DATA / "beopjeong-english-references.json").write_text(json.dumps(
        {"title": "Beopjeong (법정, 1932–2010): English-language references", "compiled_by": "Beopjeonghak",
         "updated": UPDATED, "count": len(clean), "items": clean}, ensure_ascii=False, indent=1))
    ris = []
    for c in clean:
        ris += [f"TY  - {c['type']}"] + [f"AU  - {a.strip()}" for a in re.split(r";| and ", c["authors"]) if a.strip()] + [f"TI  - {c['title']}"]
        if c["year"]: ris.append(f"PY  - {c['year']}")
        if c["publication"]: ris.append(f"T2  - {c['publication']}")
        if c["url"]: ris.append(f"UR  - {c['url']}")
        if c["treatment"]: ris.append(f"N1  - Beopjeong: {c['treatment']} (spelling: {c['name_spelling']})")
        ris += [f"ID  - {c['id']}", "ER  - ", ""]
    (DATA / "beopjeong-english-references.ris").write_text("\n".join(ris))
    def b(s): return (s or "").replace("{", "(").replace("}", ")")
    bib = []
    for c in clean:
        kind = {"BOOK": "book", "JOUR": "article", "NEWS": "article"}.get(c["type"], "misc")
        f = [f"  title = {{{b(c['title'])}}}", f"  author = {{{b(c['authors'])}}}"]
        if c["year"]: f.append(f"  year = {{{c['year']}}}")
        if c["publication"]: f.append(f"  howpublished = {{{b(c['publication'])}}}")
        if c["url"]: f.append(f"  url = {{{c['url']}}}")
        if c["treatment"]: f.append(f"  note = {{Beopjeong: {b(c['treatment'])}}}")
        bib.append(f"@{kind}{{{c['id']},\n" + ",\n".join(f) + "\n}\n")
    (DATA / "beopjeong-english-references.bib").write_text("\n".join(bib))
    return clean

def check():
    t = PAGE.read_text(); ok = True
    ids = re.findall(r'<article class="ledger-item" id="([^"]+)"', t)
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: print("DUPLICATE ids:", dup); ok = False
    for x in E:
        if f'id="{x["id"]}"' not in t: print("missing", x["id"]); ok = False
    j = json.load(open(DATA / "beopjeong-english-references.json"))
    nris = (DATA / "beopjeong-english-references.ris").read_text().count("ER  - ")
    nbib = (DATA / "beopjeong-english-references.bib").read_text().count("\n@") + 1
    print(f"entries on page: {len(E)} curated + press list of {len(press)}; exports json={j['count']} ris={nris} bib={nbib} source={len(refs)}")
    if not (j["count"] == nris == nbib == len(refs)): ok = False
    print("CHECK", "PASS" if ok else "FAIL"); return ok

if __name__ == "__main__":
    if "--check" not in sys.argv:
        exports()  # page entries are rendered by tools/build_bibliography.py
    sys.exit(0 if check() else 1)
