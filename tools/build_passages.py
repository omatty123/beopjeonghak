#!/usr/bin/env python3
"""Build passages.html: every daily passage with its source.

Reads quotes.js (the daily passages) and the Beopjeong corpus (foundation
web-books, paragraph by paragraph). For each passage from a Korean book it
prints the paragraph the line comes from, the line marked, and the book,
essay and essay number. Ssi'al-ui Sori passages link to our essay pages.

Run from the site root:  python3 tools/build_passages.py
Fails loudly if any Korean-book passage is not found in its named essay.
"""
import collections
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = Path.home() / "workspaces/beopjeong-corpus/data/corpus.jsonl"


def load_quotes():
    s = (ROOT / "quotes.js").read_text(encoding="utf-8")
    return json.loads(s[s.index("["): s.rindex("]") + 1])


def norm(t):
    return re.sub(r"[\s\W_]", "", t)


def load_corpus():
    sections = collections.OrderedDict()
    for line in CORPUS.open(encoding="utf-8"):
        p = json.loads(line)
        if p["lang"] != "ko":
            continue
        key = (p["work_title"], p["section_title"].strip())
        sec = sections.setdefault(key, {"work": p["work"], "section": p["section"], "src": p["src"], "paras": []})
        sec["paras"].append(p["text"])
    counts = collections.Counter(k[0] for k in sections)
    return sections, counts


def mark(paragraphs, quote):
    """Return the paragraphs that hold the quote, with the quote wrapped in <mark>."""
    q = norm(quote)
    joined = "\n".join(paragraphs)
    # Map each character of the normalized text back to its place in the joined text.
    idx = [i for i, ch in enumerate(joined) if norm(ch)]
    flat = "".join(joined[i] for i in idx)
    start = flat.find(q)
    if start < 0:
        return None
    a, b = idx[start], idx[start + len(q) - 1] + 1
    # Widen to whole paragraphs.
    pa = joined.rfind("\n", 0, a) + 1
    pb = joined.find("\n", b)
    pb = len(joined) if pb < 0 else pb
    out = html.escape(joined[pa:a]) + "<mark>" + html.escape(joined[a:b]) + "</mark>" + html.escape(joined[b:pb])
    return "</p>\n<p lang=\"ko\">".join(out.split("\n"))


def book_page(src):
    m = re.search(r"/book/(\d+)", src or "")
    if not m:
        return None
    n = m.group(1)
    return "standing-people.html" if n == "63" else f"book-{n}.html"


def cite_as(e, source, ko):
    """Plain citation line for one passage (no links)."""
    if ko:
        return (f'Beopjeong (법정), <span lang="ko">「{html.escape(e["plain"])}」</span>, in '
                f'<span lang="ko">『{html.escape(source)}』</span>, translated by Matty Wegehaupt.')
    return f'Beopjeong (법정), “{html.escape(e["title"])},” in <i>{html.escape(source)}</i>.'


def main():
    quotes = load_quotes()
    sections, counts = load_corpus()
    groups = collections.OrderedDict()
    missing = []
    for english, source, title, trace, korean, pid in quotes:
        plain = title.strip("“”\" ")
        entry = {"id": pid, "english": english, "korean": korean, "source": source, "title": title, "trace": trace}
        if re.search("[가-힣]", source):
            sec = sections.get((source, plain))
            ctx = mark(sec["paras"], korean) if sec else None
            if not ctx:
                missing.append((pid, source, plain))
                continue
            entry.update(context=ctx, number=sec["section"], total=counts[source], src=sec["src"], plain=plain)
        groups.setdefault(source, []).append(entry)
    if missing:
        sys.exit("Not found in the named essay: " + repr(missing))

    for items in groups.values():
        items.sort(key=lambda e: (e.get("number", 0), e["id"]))

    body = []
    toc = []
    for source, items in groups.items():
        ko = bool(re.search("[가-힣]", source))
        gid = "book-" + items[0]["id"]
        label = f'<span lang="ko">『{html.escape(source)}』</span>' if ko else f"<i>{html.escape(source)}</i>"
        toc.append(f'<li><a href="#{gid}">{label}</a> <span class="pass-count">{len(items)}</span></li>')
        page = book_page(items[0].get("src"))
        head = f'<h2 id="{gid}">{label}</h2>'
        if page:
            head += f'\n<p class="pass-book"><a href="{page}#contents">Book edition and Korean contents</a> · <a href="{items[0]["src"]}">Foundation web-book</a></p>'
        body.append(f'<section class="pass-group">\n{head}')
        for e in items:
            if ko:
                cite = (f'<span lang="ko">「{html.escape(e["plain"])}」</span>, essay {e["number"]} of {e["total"]} in '
                        f'<span lang="ko">『{html.escape(source)}』</span>')
                ctx = f'<div class="pass-context"><p lang="ko">{e["context"]}</p></div>'
            else:
                link = e["trace"] + ("#original" if e["trace"].endswith(".html") else "")
                cite = f'<a href="{html.escape(link)}">{html.escape(e["title"])}</a>, <i>{html.escape(source)}</i>'
                ctx = f'<div class="pass-context"><p lang="ko"><mark>{html.escape(e["korean"])}</mark></p></div>'
            body.append(f'''<article class="pass" id="{e["id"]}">
{ctx}
<p class="pass-english">{html.escape(e["english"])}</p>
<p class="pass-cite">{cite} · <a href="daily.html?p={e["id"]}">Daily page</a></p>
<p class="pass-cite-as">Cite: {cite_as(e, source, ko)} <cite>Beopjeonghak</cite>, https://beopjeonghak.vercel.app/passages.html#{e["id"]}.</p>
</article>''')
        body.append("</section>")

    daily = (ROOT / "daily.html").read_text(encoding="utf-8")
    head = daily[: daily.index("<main")]
    head = head.replace("<title>Daily Phrases — Beopjeonghak</title>", "<title>Passages — Beopjeonghak</title>")
    head = re.sub(r'(content=")A passage by Beopjeong[^"]*(")',
                  r"\1Every daily passage by Beopjeong, shown in the paragraph it comes from, with book and essay.\2", head)
    head = head.replace('content="Daily phrases | Beopjeonghak"', 'content="Passages | Beopjeonghak"')
    head = head.replace("https://beopjeonghak.vercel.app/daily.html", "https://beopjeonghak.vercel.app/passages.html")
    head = head.replace('<link rel="stylesheet" href="daily.css" />', '<link rel="stylesheet" href="passages.css" />')
    head = head.replace(' aria-current="page"', "")

    total = sum(len(v) for v in groups.values())
    page = f'''{head}<main id="main" class="wrap">
    <section class="chapter" aria-labelledby="heading-passages">
      <p class="breadcrumb"><a href="daily.html">← Back to Daily Phrases</a></p>
      <div class="chapter-head">
        <div class="chapter-title-group">
          <h1 id="heading-passages">Passages</h1>
          <span class="chapter-ko" lang="ko">말씀 출처</span>
        </div>
      </div>
      <p class="pass-intro">The {total} daily passages, each shown in the paragraph it comes from. The marked words are the passage. Korean books are the foundation's web-books; essay numbers follow their contents.</p>
      <ol class="pass-toc">
{chr(10).join(toc)}
      </ol>
{chr(10).join(body)}
    </section>
  </main>

  <footer class="site-footer" aria-hidden="true"></footer>
</body>
</html>
'''
    (ROOT / "passages.html").write_text(page, encoding="utf-8")
    print(f"passages.html: {total} passages in {len(groups)} sources")


if __name__ == "__main__":
    main()
