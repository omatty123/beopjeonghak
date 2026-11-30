#!/usr/bin/env python3
"""Build the reviewed source pages and writings index from drafts/*.json.
Run build_all.py --index-only to refresh just the index from the full set of drafts."""
import json, sys, html, pathlib, re, subprocess, os
from functools import lru_cache
sys.path.insert(0, os.path.dirname(__file__))
import build as B   # reuses HEAD/SCAN/SECTION/NOTES templates and paras()

SITE = B.SITE
PF = json.load(open(pathlib.Path(__file__).parent / 'pf_links.json'))
PARALLEL = set(os.environ.get('PARALLEL', '').split(',')) - {''}
LISTS = {'Unclear readings': 'unclear', 'Misprints, kept as printed in the Korean': 'misprints'}
PF_URL = 'https://www.buddhism.or.kr/board/file_down.php?baidx=290943'
SCANS = pathlib.Path.home() / 'Desktop/Project Beopjeong/ssial-ui-sori-scans'

@lru_cache(maxsize=1)
def issue_urls():
    archive_index = pathlib.Path('/Users/wegehaum/.gemini/antigravity/brain/53935269-de7f-4258-b6aa-1bc23bfdb754/scratch/ssialsori_1970s_index.json')
    return {entry['pdf'][0]: html.escape(entry['url']) for entry in json.loads(archive_index.read_text())}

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
        scan_ko=f"씨알의 소리 {d['issue']}, {d['pages']}쪽", issue_url=issue_urls().get(d['pdf'], 'https://www.ssialsori.org/45'),
        alt=f"Ssi'al-ui Sori {d['issue']} ({d['date']}), Beopjeong", imgs=scans(d),
        tr_note=f"Translated from the {d['date']} print", ko_note="Transcribed from the print; spelling as printed",
        en=items(d['en']), ko=items(d['ko']), notes=[(h, ('<ul>' + ''.join('<li>' + html.escape(plain(x)) + '</li>' for x in d[LISTS[h]]) + '</ul>') if d['id'] in PARALLEL and h in LISTS and d.get(LISTS[h]) else plain(p)) for h, p in d['notes']] + [('Later in <em>Pure and Fragrant</em>', f'{html.escape(x["kind"])}: “{x["pf"]}” ({x["ch"]}, p. {x["page"]}; from {x["coll"]}). {x["what"]} <a href="writings.html#pure-and-fragrant">All links to the book</a>.') for x in PF if x['root'] == d['id']])
    page['print_date'] = d['date']
    (B.build_parallel if PARALLEL and d['id'] in PARALLEL else B.build)(page)

INDEX_HEAD = B.HEAD.split('    <nav class="breadcrumb"')[0].replace(
    'href="writings.html" aria-current="location"',
    'href="writings.html" aria-current="page"',
)

def writing_links(d):
    slug = d["id"]
    return (
        f'<a href="{slug}.html#original" lang="ko">{html.escape(d["title_ko"])}</a>'
        f'<br /><a href="{slug}.html#translation" lang="en">{html.escape(d["title_en"])}</a>'
    )


def index(ds):
    ordered = sorted(ds, key=lambda d: d['sort'])
    themes = {}
    for d in ordered:
        for theme in d['themes']:
            themes.setdefault(theme, []).append(d)
    rows = "\n".join(
        f'<tr><th scope="row">{writing_links(d)}</th><td>{html.escape(d["date"])}'
        f'<br /><a href="{d["id"]}.html#scan">{html.escape(d["issue"])}, pp. {html.escape(d["pages"])}</a></td></tr>'
        for d in ordered
    )
    tl = "\n".join(
        f'<div class="gap-item"><h3>{html.escape(theme)}</h3><ul>'
        + ''.join(f'<li>{writing_links(d)} ({d["date"].split()[-1]})</li>' for d in works)
        + '</ul></div>'
        for theme, works in sorted(themes.items(), key=lambda item: (-len(item[1]), item[0]))
    )
    byid = {d['id']: d for d in ds}
    pfrows = []
    for x in sorted(PF, key=lambda item: item['page']):
        d = byid[x['root']]
        pfrows.append(
            f'<tr><th scope="row">{writing_links(d)}<br />{html.escape(d["date"])}</th>'
            f'<td>“{html.escape(x["pf"])}”<br />{html.escape(x["ch"])}, p. {x["page"]}; '
            f'from <em>{html.escape(x["coll"])}</em></td>'
            f'<td><strong>{html.escape(x["kind"])}.</strong> {html.escape(x["what"])}</td></tr>'
        )
    pfrows = "\n".join(pfrows)
    head = INDEX_HEAD.format(
        base=B.BASE, img0='tongil-1972-p50.jpg', slug='writings',
        title="Beopjeong’s Writings",
        desc="Beopjeong’s Korean magazine and newspaper writings, with English translations, original scans, and a thematic index."
    )
    head = head.replace('</head>', """  <style>
    .writing-index { width: 100%; border-collapse: collapse; line-height: 1.5; }
    .writing-index th, .writing-index td { padding: 0.7rem 0.65rem 0.7rem 0; text-align: start; vertical-align: top; border-bottom: 1px solid var(--rule); }
    .writing-index thead th { font-size: 0.85rem; color: var(--ink-secondary); }
    .writing-index tbody th { font-weight: 400; }
    .writing-index th a[lang=ko], .writing-themes a[lang=ko] { font-weight: 600; }
    .writing-index a[lang=en], .writing-themes a[lang=en] { color: var(--ink-secondary); }
    .writing-index td { font-size: 0.93rem; }
    .writing-themes ul { padding-inline-start: 1.15rem; margin: 0; }
    .writing-themes li + li { margin-top: 0.5rem; }
    @media (max-width: 640px) {
      .writing-index th, .writing-index td { overflow-wrap: anywhere; }
      .writing-index tbody th { width: 63%; }
      .writing-index.pf-connections { font-size: 0.91rem; }
      .pf-connections tbody th { width: 32%; }
    }
  </style>
</head>""")
    body = f'''
    <section class="research-head"><h1 id="doc-title"><span lang="ko">법정 스님의 글</span> <span class="ko" lang="en">Beopjeong’s writings</span></h1>
    <p class="research-scope">Read Beopjeong’s Korean texts as printed, alongside their working English translations and page scans.</p>
    <nav class="doc-jump" aria-label="Browse writings"><a href="reading-notes.html">Reading across the writings</a><a href="#list"><em>Ssi’al-ui Sori</em></a><a href="#newspaper"><em>Dong-A Ilbo</em></a><a href="#themes">Themes</a><a href="#pure-and-fragrant"><em>Pure and Fragrant</em> connections</a></nav></section>
    <section id="list" class="chapter"><div class="chapter-head"><div class="chapter-title-group"><h2><span lang="ko">씨알의 소리</span> · <em>Ssi’al-ui Sori</em></h2></div></div>
    <p>Beopjeong contributed these {len(ds)} writings to Ham Seokheon’s magazine between 1972 and 1978.</p>
    <table class="writing-index"><thead><tr><th scope="col">Korean original / Working English translation</th><th scope="col">Magazine issue</th></tr></thead><tbody>
{rows}
    </tbody></table></section>
    <section id="newspaper" class="chapter"><div class="chapter-head"><div class="chapter-title-group"><h2><span lang="ko">동아일보</span> · <em>Dong-A Ilbo</em></h2></div></div>
    <table class="writing-index"><thead><tr><th scope="col">Korean original / Working English translation</th><th scope="col">Newspaper issue</th></tr></thead><tbody>
    <tr><th scope="row"><a href="geu-yeoreum-1972.html#original" lang="ko">그 여름에 읽은 책 ③</a><br /><a href="geu-yeoreum-1972.html#translation" lang="en">The Book I Read That Summer</a></th><td>August 2, 1972<br /><a href="https://www.donga.com/archive/newslibrary/view?ymd=19720802">Evening edition, p. 5</a> · <a href="geu-yeoreum-1972.html#scan">Clipping</a></td></tr>
    </tbody></table></section>
    <section id="themes" class="sources-band writing-themes"><div class="chapter-head"><div class="chapter-title-group"><h2>Themes in <em>Ssi’al-ui Sori</em></h2><span class="chapter-ko" lang="ko">주제별 색인</span></div></div>
    <div class="gaps-grid">
{tl}
    </div></section>
    <section id="pure-and-fragrant" class="chapter"><div class="chapter-head"><div class="chapter-title-group"><h2>Roots of <em>Pure and Fragrant</em></h2><span class="chapter-ko" lang="ko">맑고 향기롭게의 뿌리</span></div></div>
    <p class="research-scope">Essays in <a href="{PF_URL}"><em>Pure and Fragrant</em></a> (2021) that go back to these magazine pieces. Of the book’s 50 essays, 13 come from collections of the <em>Ssi’al-ui Sori</em> years (1973–1978); these four have a traceable root here.</p>
    <table class="writing-index pf-connections"><thead><tr><th scope="col"><em>Ssi’al-ui Sori</em></th><th scope="col"><em>Pure and Fragrant</em></th><th scope="col">Connection</th></tr></thead><tbody>
{pfrows}
    </tbody></table></section>
  </main>
  <footer class="site-footer"><div class="wrap footer-compact"><p><strong>Primary Source Edition.</strong> Compiled for <a href="index.html">Beopjeonghak</a> by Matty Wegehaupt (<span lang="ko">오상진</span>). Return to <a href="research.html#archives">Research &amp; Primary Sources</a>.</p></div></footer>
</body>
</html>
'''
    (SITE / 'writings.html').write_text(head + body)
    print('wrote writings.html with', len(ds), 'pieces,', len(themes), 'themes')

if __name__ == '__main__':
    index_only = sys.argv[1:] == ['--index-only']
    files = sorted(pathlib.Path(__file__).with_name('drafts').glob('*.json')) if index_only else sys.argv[1:]
    ds = [json.loads(pathlib.Path(f).read_text()) for f in files]
    ds = sorted([d for d in ds if d.get('reviewed')], key=lambda d: d['sort'])
    if not index_only:
        for d in ds:
            if not d.get('static'): page(d)
    if ds: index(ds)
