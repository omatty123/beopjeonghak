#!/usr/bin/env python3
"""Build the server-side index for search.html (Search the Writings).

  python3 tools/build_search_index.py

Reads   ~/workspaces/beopjeong-corpus/data/corpus.jsonl  (Korean web-books + English translations)
        *.html and quotes.js in this folder               (for translation glosses)
Writes  api/_data/search.enc   encrypted index, committed (key: ~/.config/beopjeonghak/search-key = Vercel SEARCH_KEY)
        api/_data/search.json  plain copy for local testing, git-ignored

What it learns, by code only:
  - hanja readings: from places where the Korean text pairs a word with its hanja (평상심平常心, 연기(緣起))
  - glosses: from Matty's translations, "the ordinary mind (pyeongsangsim, 平常心)" gives
    English words + romanization + hanja, linked to the Korean reading
The full text stays on the server. The page receives one sentence per hit.
"""
import collections
import glob
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
CORPUS = Path.home() / "workspaces/beopjeong-corpus/data/corpus.jsonl"
OUT = SITE / "api/_data/search.json"
ENC = SITE / "api/_data/search.enc"
KEY = Path.home() / ".config/beopjeonghak/search-key"

HAN = r"㐀-鿿豈-﫿"
HANGUL = r"가-힣"

# Where each work opens on this site (otherwise its foundation web-book).
SITE_PAGES = {"web63": "standing-people.html", "pure-and-fragrant": "pure-and-fragrant.html",
              "may-all-beings-be-happy": "may-all-beings-be-happy.html"}


def site_page(work):
    if work in SITE_PAGES:
        return SITE_PAGES[work]
    m = re.fullmatch(r"web(\d+)", work)
    if m and (SITE / f"book-{m.group(1)}.html").exists():
        return f"book-{m.group(1)}.html"
    if (SITE / f"{work}.html").exists():
        return f"{work}.html"
    return ""


def main():
    rows = [json.loads(l) for l in CORPUS.open(encoding="utf-8") if l.strip()]

    # 1. Hanja readings learned from the corpus itself.
    pairs = collections.Counter()
    for d in rows:
        if d["lang"] != "ko":
            continue
        for ko, han in re.findall(rf"([{HANGUL}]{{1,8}})\(?([{HAN}]{{1,8}})\)?", d["text"]):
            if len(ko) >= len(han):
                pairs[(han, ko[-len(han):])] += 1
    words, chars = {}, collections.defaultdict(collections.Counter)
    for (han, ko), n in pairs.items():
        words.setdefault(han, collections.Counter())[ko] += n
        for h, k in zip(han, ko):
            chars[h][k] += n
    hanja_words = {h: c.most_common(1)[0][0] for h, c in words.items()}
    hanja_chars = {h: c.most_common(1)[0][0] for h, c in chars.items()}

    def reading(han):
        if han in hanja_words:
            return hanja_words[han]
        out = "".join(hanja_chars.get(h, "") for h in han)
        return out if len(out) == len(han) else ""

    # 2. Glosses from the English translations.
    gloss_re = re.compile(rf"((?:[A-Za-z’'\-]+\s+){{0,5}})\(\s*\*?([A-Za-zŏŭ’'\- ]{{2,40}}?)\*?\s*,\s*([{HAN}{HANGUL}]{{1,12}})\s*\)")
    texts = [d["text"] for d in rows if d["lang"] == "en"]
    for f in sorted(glob.glob(str(SITE / "*.html"))) + [str(SITE / "quotes.js")]:
        t = Path(f).read_text(encoding="utf-8", errors="replace")
        texts.append(re.sub(r"<[^>]+>", "", re.sub(r"</?(em|i)>", "", t)))
    glosses = {}
    for t in texts:
        for before, rom, term in gloss_re.findall(t):
            rom = rom.strip().lower()
            if re.search(f"[{HAN}]", term):
                han, ko = term, reading(term)
            else:
                han, ko = "", term
            # The English term is the short phrase right before the gloss, cut at the first function word:
            # "illness came from great compassion (daebi, 大悲)" gives "great compassion".
            stop = {"the", "a", "an", "of", "or", "and", "is", "it", "was", "were", "be", "to", "from", "in", "on",
                    "for", "by", "as", "with", "his", "her", "their", "our", "my", "this", "that", "came", "called",
                    "what", "which", "who", "we", "i", "you", "he", "she", "they", "its", "not", "no", "so", "but"}
            kept = []
            for w in reversed(before.lower().split()):
                w = w.strip(".,;:!?\"“”‘’()[]")
                if w in {"of", "the"} and kept and len(kept) < 4:   # "field of the mind" stays whole
                    kept.insert(0, w)
                    continue
                if not w or w in stop or len(kept) == 4:
                    break
                kept.insert(0, w)
            while kept and kept[0] in {"of", "the"}:
                kept.pop(0)
            en = " ".join(kept)
            key = (rom, han, ko)
            g = glosses.setdefault(key, {"rom": rom, "han": han, "ko": ko, "en": set()})
            if en:
                g["en"].add(en)
    gloss_list = [dict(g, en=sorted(g["en"])) for g in glosses.values() if g["ko"] or g["han"]]
    # The approved term list (tools/terms.json): English words that the translations do not gloss.
    for t in json.loads((SITE / "tools/terms.json").read_text(encoding="utf-8")):
        gloss_list.append({"rom": "", "han": "", "ko": "", "en": [e.lower() for e in t["en"]], "forms": t["ko"], "list": True})

    # 3. The searchable lines.
    works, wi = [], {}
    lines = []
    for d in rows:
        w = d["work"]
        key = (w, d["lang"])          # a translated article has Korean and English lines under one work id
        if key not in wi:
            wi[key] = len(works)
            works.append({"id": w, "title": d["work_title"], "lang": d["lang"], "page": site_page(w), "src": d.get("src") or ""})
        lines.append([wi[key], d.get("section_title") or (f"p. {d['page']}" if d.get("page") else ""), d["text"]])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps({"works": works, "lines": lines, "glosses": gloss_list,
                      "hanja": hanja_words, "hanjaChars": hanja_chars},
                     ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    OUT.write_bytes(raw)  # plain copy for local use only; git-ignored
    # Encrypted copy for the public repo: AES-256-GCM over gzip. The key never enters git;
    # it lives in ~/.config/beopjeonghak/search-key and in Vercel's SEARCH_KEY setting.
    import gzip, os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    if not KEY.exists():
        KEY.parent.mkdir(parents=True, exist_ok=True)
        KEY.write_text(os.urandom(32).hex())
        KEY.chmod(0o600)
    nonce = os.urandom(12)
    sealed = AESGCM(bytes.fromhex(KEY.read_text().strip())).encrypt(nonce, gzip.compress(raw, 9), None)
    ENC.write_bytes(nonce + sealed)
    print(f"{len(lines)} lines, {len(works)} works, {len(gloss_list)} glosses, "
          f"{len(hanja_words)} hanja words, {len(hanja_chars)} hanja characters -> {OUT.relative_to(SITE)}")


if __name__ == "__main__":
    main()
