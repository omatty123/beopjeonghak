#!/usr/bin/env python3
"""Build one source page per reviewed draft JSON, plus a theme index (beopjeonghak/writings.html).
Usage: build_all.py drafts/*.json   (only files with "reviewed": true are built)"""
import json, sys, html, pathlib, re, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
import build as B   # reuses HEAD/SCAN/SECTION/NOTES templates and paras()

SITE = B.SITE
PF = json.load(open(pathlib.Path(__file__).parent / 'pf_links.json'))
PARALLEL = set(os.environ.get('PARALLEL', '').split(',')) - {''}
LISTS = {'Unclear readings': 'unclear', 'Misprints, kept as printed in the Korean': 'misprints'}
PF_URL = 'https://www.buddhism.or.kr/board/file_down.php?baidx=290943'
ISSUE = {}  # pdf name -> issue page url, from the crawl index
for x in json.load(open('/Users/wegehaum/.gemini/antigravity/brain/53935269-de7f-4258-b6aa-1bc23bfdb754/scratch/ssialsori_1970s_index.json')):
    ISSUE[x['pdf'][0]] = x['url'].replace('&', '&amp;')
SCANS = pathlib.Path.home() / 'Desktop/Project Beopjeong/ssial-ui-sori-scans'

def ital(s):
    # *word* -> <em>word</em>; a printed footnote mark ("* text") has a space after it and is kept
    return re.sub(r'\*(?=\S)([^*\n]+?)(?<=\S)\*', r'<em>\1</em>', s)

def items(lst):
    out = []
    for s in lst:
        s = ital(s)
        m = re.match(r'\[(h|poem|quote|box|sig)\]\s*(.*)', s, re.S)
        if not m: out.append(s); continue
        k, t = m.groups()
        if k == 'h': out.append(('h', t))
        elif k == 'quote': out.append(('quote', t))
        elif k == 'poem': out.append(('quote', t.replace(' / ', '<br />')))
        elif k == 'sig': out.append(f'<span style="display:block;text-align:right">{t}</span>')
        else: out.append(('box', [t]))
    return out

def scans(d):
    from PIL import Image
    pp = d.get('pdf_pages', d['pages'])
    a, b = [int(x) for x in re.findall(r'\d+', pp)[:2]] if '–' in pp or '-' in pp else [int(pp)]*2
    imgs = []
    for p in range(a, b + 1):
        out = SITE / 'images' / f"{d['id']}-p{p}.jpg"
        if not out.exists():
            tmp = f"/tmp/_bj_{d['id']}_{p}"
            subprocess.run(['pdftoppm', '-r', '150', '-f', str(p), '-l', str(p), '-gray', '-png', '-singlefile', str(SCANS / d['pdf']), tmp], check=True)
            im = Image.open(tmp + '.png').convert('L'); im.thumbnail((900, 1300)); im.save(out, quality=78, optimize=True); os.remove(tmp + '.png')
        imgs.append((out.name, p - a + int(re.findall(r'\d+', d['pages'])[0])))
    return imgs

def plain(t):
    for a, b in [('[h] items', 'headings'), ('[h] item', 'heading'), ('[box] item', 'boxed item'), ('[quote] item', 'quotation'),
                 ('[poem] stanzas', 'stanzas'), ('[poem] item', 'stanza'), ('[sig]', 'sign-off'), ('[h]', 'heading'), ('[box]', 'box'),
                 ('[quote]', 'quotation'), ('[poem]', 'stanza'), ('ko and en', 'the Korean and English'), ('`', '')]:
        t = t.replace(a, b)
    return t

def page(d):
    esc = html.escape
    page = dict(
        slug=d['id'], title=f"{d['title_en']} ({d['date'].split()[-1]})",
        desc=esc(f"Page scans, transcribed Korean text and English translation of Beopjeong's {d['title_ko']}, Ssi'al-ui Sori {d['issue']} ({d['date']}), pp. {d['pages']}."),
        h1=f"“{esc(d['title_en'])}” <span class=\"ko\" lang=\"ko\">{esc(d['title_ko'])}</span>",
        scope=f"Beopjeong, byline as printed <span lang=\"ko\">{esc(d['byline_as_printed'])}</span>. <em>Ssi’al-ui Sori</em> (<span lang=\"ko\">씨알의 소리</span>) {esc(d['issue'])}, {esc(d['date'])}, pp. {esc(d['pages'])}.",
        scan_ko=f"씨알의 소리 {d['issue']}, {d['pages']}쪽", issue_url=ISSUE.get(d['pdf'], 'https://www.ssialsori.org/45'),
        alt=f"Ssi'al-ui Sori {d['issue']} ({d['date']}), Beopjeong", imgs=scans(d),
        tr_note=f"Translated from the {d['date']} print", ko_note="Transcribed from the print; spelling as printed",
        en=items(d['en']), ko=items(d['ko']), notes=[(h, ('<ul>' + ''.join('<li>' + html.escape(plain(x)) + '</li>' for x in d[LISTS[h]]) + '</ul>') if d['id'] in PARALLEL and h in LISTS and d.get(LISTS[h]) else plain(p)) for h, p in d['notes']] + [('Later in <em>Pure and Fragrant</em>', f'{html.escape(x["kind"])}: “{x["pf"]}” ({x["ch"]}, p. {x["page"]}; from {x["coll"]}). {x["what"]} <a href="writings.html#pure-and-fragrant">All links to the book</a>.') for x in PF if x['root'] == d['id']])
    page['print_date'] = d['date']
    (B.build_parallel if PARALLEL and d['id'] in PARALLEL else B.build)(page)

INDEX_HEAD = B.HEAD.split('<section class="research-head"')[0]

def index(ds):
    themes = {}
    for d in ds:
        for t in d['themes']: themes.setdefault(t, []).append(d)
    rows = "\n".join(
        f'<tr><td>{d["date"]}</td><td><a href="{d["id"]}.html">“{html.escape(d["title_en"])}”</a> <span lang="ko">{html.escape(d["title_ko"])}</span></td><td style="white-space:nowrap">{html.escape(d["issue"])}, pp. {d["pages"]}</td></tr>'
        for d in sorted(ds, key=lambda d: d['sort']))
    tl = "\n".join(
        f'<div class="gap-item"><h3>{html.escape(t)}</h3><p>' + " · ".join(f'<a href="{d["id"]}.html">{html.escape(d["title_en"])}</a> ({d["date"].split()[-1]})' for d in sorted(v, key=lambda d: d['sort'])) + '</p></div>'
        for t, v in sorted(themes.items(), key=lambda kv: (-len(kv[1]), kv[0])))
    byid = {d['id']: d for d in ds}
    pfrows = "\n".join(f'<tr><td>“{x["pf"]}”<br />{x["ch"]}, p. {x["page"]}; from <em>{x["coll"]}</em></td><td><a href="{x["root"]}.html">“{html.escape(byid[x["root"]]["title_en"])}”</a> ({byid[x["root"]]["date"]})</td><td><strong>{x["kind"]}.</strong> {x["what"]}</td></tr>' for x in sorted(PF, key=lambda x: x['page']))
    head = INDEX_HEAD.format(base=B.BASE, img0=[x for x in ds if not x.get('static')][0]['id'] + '-p' + re.findall(r'\d+', [x for x in ds if not x.get('static')][0].get('pdf_pages', ds[0]['pages']))[0] + '.jpg', slug='writings',
        title="Beopjeong in Ssi'al-ui Sori, 1972–1978", desc="Every Beopjeong piece in Ssi'al-ui Sori, 1972–1978: page scans, Korean text, English translations, and an index of themes.")
    body = f'''
    <section class="research-head"><h1 id="doc-title">Beopjeong in <em>Ssi’al-ui Sori</em>, 1972–1978 <span class="ko" lang="ko">씨알의 소리 기고문</span></h1>
    <p class="research-scope">{len(ds)} pieces Beopjeong published in Ham Seokheon’s magazine, each with page scans, the Korean text as printed and an English translation.</p></section>
    <section id="list" class="chapter"><div class="chapter-head"><div class="chapter-title-group"><span class="chapter-num">01</span><h2>The writings</h2><span class="chapter-ko" lang="ko">목록</span></div></div>
    <div class="ssial-table-wrap"><table class="ssial-table"><thead><tr><th>Date</th><th>Title</th><th>Issue</th></tr></thead><tbody>
{rows}
    </tbody></table></div></section>
    <section id="themes" class="sources-band"><div class="chapter-head"><div class="chapter-title-group"><span class="chapter-num">02</span><h2>Index of themes</h2><span class="chapter-ko" lang="ko">주제별 색인</span></div></div>
    <div class="gaps-grid">
{tl}
    </div></section>
    <section id="pure-and-fragrant" class="chapter"><div class="chapter-head"><div class="chapter-title-group"><span class="chapter-num">03</span><h2>Roots of <em>Pure and Fragrant</em></h2><span class="chapter-ko" lang="ko">맑고 향기롭게의 뿌리</span></div></div>
    <p class="research-scope">Essays in <a href="{PF_URL}"><em>Pure and Fragrant</em></a> (2021) that go back to these magazine pieces. Of the book’s 50 essays, 13 come from collections of the <em>Ssi’al-ui Sori</em> years (1973–1978); these four have a traceable root here.</p>
    <div class="ssial-table-wrap"><table class="ssial-table pf-table"><thead><tr><th><em>Pure and Fragrant</em></th><th>Root in <em>Ssi’al-ui Sori</em></th><th>Link</th></tr></thead><tbody>
{pfrows}
    </tbody></table></div></section>
  </main>
  <footer class="site-footer"><div class="wrap footer-compact"><p><strong>Primary Source Edition.</strong> Compiled for <a href="index.html">Beopjeonghak</a> by Matty Wegehaupt (<span lang="ko">오상진</span>). Return to <a href="research.html#archives">Research &amp; Primary Sources</a>.</p></div></footer>
</body>
</html>
'''
    (SITE / 'writings.html').write_text(head + body)
    print('wrote writings.html with', len(ds), 'pieces,', len(themes), 'themes')

if __name__ == '__main__':
    ds = [json.load(open(f)) for f in sys.argv[1:]]
    ds = sorted([d for d in ds if d.get('reviewed')], key=lambda d: d['sort'])
    for d in ds:
        if not d.get('static'): page(d)
    if ds: index(ds)
