"""Check the built site's internal links without a browser, server or network.

From the repository root, run python3 tools/check_links.py. The default site
directory is relative to this script; pass an explicit root to check another copy.
Research results reuse links already present in the HTML. Daily sources come from
quotes.js and link to the Korean original when a passage cites a local article.
"""

import argparse
import json
import posixpath
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urldefrag, urljoin, urlsplit
from urllib.request import Request, urlopen


SITE = "https://beopjeonghak.vercel.app/"
CSS_URL = re.compile(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)'"]*?))\s*\)|@import\s+["']([^"']+)["']""", re.I)
META_URLS = {"og:url", "og:image", "twitter:image"}
MISSING = re.compile(
    r"^(?:(?:error|http)\s*)?(?:404|410)(?:\s+(?:error|not found|gone|page not found))?$|"
    r"^(?:(?:404|410)\s*[-: ]*)?(?:(?:this |the requested )?(?:page|article|video) "
    r"(?:not found|could not be found|has been (?:deleted|removed))|not found|resource gone)$|"
    r"^(?:요청(?:하신|한) (?:페이지|게시물|게시글|기사)[을를]? ?찾을 수 없습니다|"
    r"(?:삭제된|존재하지 않는) (?:페이지|게시물|게시글|기사)(?:입니다)?|"
    r"(?:게시물|게시글|페이지|기사)[이가] (?:삭제되었습니다|존재하지 않습니다))$", re.I)
BLOCKED = re.compile(
    r"^(?:just a moment|access denied|forbidden|checking your browser|"
    r"verify (?:that )?you are human|robot check|captcha|sign in|log in|"
    r"접근이 거부되었습니다|접근이 제한되었습니다|로그인)$", re.I)


def css_links(css):
    for match in CSS_URL.finditer(re.sub(r"/\*.*?\*/", "", css, flags=re.S)):
        yield next(group for group in match.groups() if group is not None)


def image_candidates(value):
    # URL tokens may contain commas, notably in data: images. A final comma
    # ends a descriptorless candidate; otherwise skip the width/density.
    while value.strip(" ,\t\r\n"):
        value = value.lstrip(" ,\t\r\n")
        token = re.match(r"\S+", value)[0]
        yield token.rstrip(",")
        value = value[len(token):]
        if not token.endswith(","):
            value = value.partition(",")[2]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()
        self.ids = set()
        self.duplicates = set()
        self.links = []
        self.in_style = False

    def add(self, url, role="resource"):
        self.links.append((self.getpos()[0], role, url))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        target = a.get("id")
        if target:
            if target in self.ids:
                self.duplicates.add(target)
            self.ids.add(target)
            self.targets.add(target)
        if tag == "a" and a.get("name"):
            self.targets.add(a["name"])
        if "href" in a and a["href"] is not None:
            role = "navigation" if tag in {"a", "area"} else "resource"
            if tag == "link" and "canonical" in a.get("rel", "").lower().split():
                role = "metadata"
            self.add(a["href"], role)
        if tag == "meta" and a.get("content"):
            if (a.get("property") or a.get("name")) in META_URLS:
                self.add(a["content"], "metadata")
            if a.get("http-equiv", "").lower() == "refresh":
                redirect = re.search(r"""\burl\s*=\s*(.*)""", a["content"], re.I)
                if redirect:
                    self.add(redirect[1].strip().strip("'\""), "navigation")
        for field in ("src", "poster", "action", "xlink:href"):
            if a.get(field):
                self.add(a[field])
        if tag == "object" and a.get("data"):
            self.add(a["data"])
        for field in ("srcset", "imagesrcset"):
            if a.get(field):
                for url in image_candidates(a[field]):
                    self.add(url)
        for url in css_links(a.get("style", "")):
            self.add(url)
        self.in_style = tag == "style"

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            for url in css_links(data):
                self.add(url)


class ResponseText(HTMLParser):
    """Limit soft-error detection to page headings or a short standalone message."""

    def __init__(self):
        super().__init__()
        self.headings = []
        self.visible = []
        self.heading = None
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in {"title", "h1", "h2"}:
            self.heading = []
        if tag in {"script", "style"}:
            self.hidden = True

    def handle_endtag(self, tag):
        if tag in {"title", "h1", "h2"} and self.heading is not None:
            self.headings.append("".join(self.heading))
            self.heading = None
        if tag in {"script", "style"}:
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.visible.append(data)
            if self.heading is not None:
                self.heading.append(data)


def check_remote(url):
    try:
        request = Request(quote(url, safe=":/?&=+;%#@!$'()*,-._~[]"),
                          headers={"User-Agent": "Beopjeonghak-Link-Check/1.0"})
        with urlopen(request, timeout=10) as response:
            sample = response.read(128 * 1024)
            if response.geturl() != request.full_url:
                redirected = urlsplit(response.geturl()).path
                if re.search(r"/(?:login|log-in|signin|sign-in)(?:[/.]|$)", redirected, re.I):
                    return "unverified", f"HTTP {response.status}, redirected to sign-in"
            if not sample.strip():
                return "unverified", f"HTTP {response.status}, empty response"
            kind = response.headers.get_content_type()
            if kind not in {"text/html", "application/xhtml+xml", "text/plain"}:
                return "responded", f"HTTP {response.status}"
            raw = sample.decode(response.headers.get_content_charset() or "utf-8", errors="replace")
            text = ResponseText()
            text.feed(raw)
            text.close()
            headings = [part for heading in text.headings for part in re.split(r"\s+[|–—-]\s+", heading)]
            visible = " ".join(" ".join(text.visible).split())
            if len(visible) < 180:
                headings.append(visible)
            for heading in headings:
                heading = " ".join(heading.split()).strip(" .…!")
                if MISSING.fullmatch(heading):
                    return "missing", f"HTTP {response.status}, {heading}"
                if BLOCKED.fullmatch(heading):
                    return "unverified", f"HTTP {response.status}, {heading}"
            return "responded", f"HTTP {response.status}"
    except HTTPError as error:
        error.close()
        return ("missing" if error.code in {404, 410} else "unverified"), f"HTTP {error.code}"
    except (OSError, URLError, HTTPException, ValueError, LookupError) as error:
        return "unverified", str(error)


def check(root, external=False):
    # Comparing path strings guards against case errors even on a macOS volume.
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()
             and not any(part.startswith(".") or part in {"tools", "reader-prototype"}
                         for part in p.relative_to(root).parts)}
    pages = {}
    links = []
    errors = []
    counts = Counter()
    for name in sorted(files):
        path = root / name
        if path.suffix.lower() == ".html":
            page = Page()
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
            pages[name] = page.targets
            for target in sorted(page.duplicates):
                errors.append(f"{name}: duplicate id {target!r}")
            links.extend((name, *reference) for reference in page.links)
        elif path.suffix.lower() == ".css":
            counts["stylesheets"] += 1
            for url in css_links(path.read_text(encoding="utf-8")):
                links.append((name, 0, "resource", url))

    if not pages:
        errors.append(f"{root}: no built HTML pages found")

    # quotes.js has one JSON array assigned to window.BJ_QUOTES.
    if "quotes.js" in files and "daily.html" in pages:
        data = (root / "quotes.js").read_text(encoding="utf-8")
        rows = json.loads(data.split("window.BJ_QUOTES =", 1)[1].strip().removesuffix(";"))
        passage_ids = set()
        for index, row in enumerate(rows, start=1):
            url, passage = row[3], row[5]
            if not passage or passage in passage_ids:
                errors.append(f"quotes.js: passage {index} has empty or duplicate permalink id {passage!r}")
            passage_ids.add(passage)
            links.append(("daily.html", 0, "daily source", url + "#original" if url.endswith(".html") else url))
        counts["daily passages"] = len(rows)

    resolved = set()
    remote = {}
    for source, line, role, raw in links:
        raw = raw.strip()
        url = urlsplit(urljoin(SITE + source, raw))
        where = f"{source}:{line}" if line else source
        if url.scheme == "file":
            errors.append(f"{where}: machine-local file URL {raw!r}")
            continue
        if url.scheme not in {"http", "https"} or url.hostname != urlsplit(SITE).hostname:
            counts["external or special"] += 1
            if url.scheme in {"http", "https"}:
                remote.setdefault(urldefrag(url.geturl()).url, where)
            continue
        name = unquote(url.path).lstrip("/")
        if not name or name.endswith("/"):
            name += "index.html"
        if role != "metadata":
            path = unquote(urlsplit(raw).path)
            relative = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
            if path.startswith("/") or urlsplit(raw).netloc or relative == ".." or relative.startswith("../"):
                errors.append(f"{where}: {role} {raw!r} cannot resolve inside the saved site under file://")
        counts["internal"] += 1
        resolved.add(name)
        if name not in files:
            errors.append(f"{where}: missing {name!r} from {raw!r}")
            continue
        if name in pages:
            counts["page references"] += 1
            fragment = unquote(url.fragment).split(":~:", 1)[0]
            if fragment:
                counts["fragment references"] += 1
                if fragment not in pages[name] and fragment.lower() != "top":
                    errors.append(f"{where}: missing fragment {raw!r}")
        else:
            counts["asset references"] += 1
    print(f"{len(pages)} HTML pages, {counts['stylesheets']} stylesheets, {counts['daily passages']} Daily passages")
    print(f"{counts['internal']} internal references to {len(resolved)} files: "
          f"{counts['page references']} page references ({counts['fragment references']} with fragments), "
          f"{counts['asset references']} asset references")
    print(f"{len(errors)} internal failures; {len(remote)} distinct external HTTP(S) URLs "
          f"across {counts['external or special']} external or special-scheme references")
    for error in errors:
        print(error, file=sys.stderr)
    if not external:
        return int(bool(errors))
    # A nonempty 2xx response is not proof the underlying citation is accurate.
    urls = sorted(remote)
    totals = Counter()
    with ThreadPoolExecutor(max_workers=4) as workers:
        for url, (status, reason) in zip(urls, workers.map(check_remote, urls)):
            totals[status] += 1
            if status != "responded":
                print(f"{status}: {reason} — {url} (from {remote[url]})")
    print(f"External results: {totals['responded']} responded, "
          f"{totals['missing']} missing, {totals['unverified']} unverified")
    if errors or totals["missing"]:
        return 1
    return 2 if totals["unverified"] else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--external", action="store_true",
                        help="GET external URLs. Exit 1 for a missing target, 2 for unverified responses only.")
    args = parser.parse_args()
    sys.exit(check(args.root.resolve(), args.external))
