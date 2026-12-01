// Search the Writings: server-side search over Beopjeong's Korean web-books and the English translations.
// The full text stays here (api/_data/search.json, built by tools/build_search_index.py).
// Each hit sends back one sentence only.
const fs = require("fs");
const path = require("path");

let DATA = null;
let VOCAB = null; // [{word, rr: [syllable romanizations]}]

function load() {
  if (DATA) return DATA;
  const plain = path.join(__dirname, "_data", "search.json");
  if (!process.env.SEARCH_KEY && fs.existsSync(plain)) return (DATA = JSON.parse(fs.readFileSync(plain, "utf8")));
  // Deployed: decrypt the committed index with the SEARCH_KEY setting (AES-256-GCM over gzip).
  const buf = fs.readFileSync(path.join(__dirname, "_data", "search.enc"));
  const decipher = require("crypto").createDecipheriv("aes-256-gcm", Buffer.from(process.env.SEARCH_KEY, "hex"), buf.subarray(0, 12));
  decipher.setAuthTag(buf.subarray(buf.length - 16));
  const zipped = Buffer.concat([decipher.update(buf.subarray(12, buf.length - 16)), decipher.final()]);
  return (DATA = JSON.parse(require("zlib").gunzipSync(zipped).toString("utf8")));
}

// ---------- Revised Romanization, syllable by syllable, with the common sound changes inside a word
const INI = ["g", "kk", "n", "d", "tt", "r", "m", "b", "pp", "s", "ss", "", "j", "jj", "ch", "k", "t", "p", "h"];
const MED = ["a", "ae", "ya", "yae", "eo", "e", "yeo", "ye", "o", "wa", "wae", "oe", "yo", "u", "wo", "we", "wi", "yu", "eu", "ui", "i"];
// final: [sound class, consonant that moves to an empty next initial]
const FIN = [["", ""], ["K", "g"], ["K", "kk"], ["K", "s"], ["N", "n"], ["N", "j"], ["N", "h"], ["T", "d"], ["L", "r"], ["K", "g"],
  ["M", "m"], ["L", "b"], ["L", "s"], ["L", "t"], ["P", "p"], ["L", "h"], ["M", "m"], ["P", "b"], ["P", "s"], ["T", "s"], ["T", "ss"],
  ["NG", ""], ["T", "j"], ["T", "ch"], ["K", "k"], ["T", "t"], ["P", "p"], ["T", "h"]];
const PLAIN = { K: "k", N: "n", T: "t", L: "l", M: "m", P: "p", NG: "ng", "": "" };

function romanizeWord(word) {
  const syl = [];
  for (const ch of word) {
    const c = ch.codePointAt(0) - 0xac00;
    if (c < 0 || c > 11171) return null;
    syl.push([Math.floor(c / 588), Math.floor((c % 588) / 28), c % 28]);
  }
  const out = [];
  for (let i = 0; i < syl.length; i++) {
    const [ini, med, fin] = syl[i];
    let head = INI[ini];
    if (i > 0) {
      const [cls, mover] = FIN[syl[i - 1][2]];
      if (ini === 11 && cls && cls !== "NG") head = mover;              // liaison: 국어 gugeo
      else if (ini === 5 && (cls === "N" || cls === "L")) head = "l";   // 신라 silla
      else if (ini === 5 && cls) head = "n";                            // 종로 jongno, 백로 baengno
    }
    let tail = "";
    if (fin) {
      const [cls] = FIN[fin];
      const next = syl[i + 1];
      if (next && next[0] === 11 && cls !== "NG") {
        tail = "";                                                      // the consonant moves to the next syllable
      } else if (next && (next[0] === 2 || next[0] === 6 || next[0] === 5)) { // before ㄴ ㅁ ㄹ
        tail = { K: "ng", T: "n", P: "m", N: next[0] === 5 ? "l" : "n", L: "l", M: "m", NG: "ng" }[cls];
      } else tail = PLAIN[cls];
    }
    out.push(head + MED[med] + tail);
  }
  return out;
}

const loose = s => s.toLowerCase().normalize("NFKD").replace(/[̀-ͯ]/g, "").replace(/[^a-z]/g, "");

function vocab() {
  if (VOCAB) return VOCAB;
  const seen = new Set();
  VOCAB = [];
  for (const [w, , text] of load().lines) {
    if (load().works[w].lang !== "ko") continue;
    for (const word of text.match(/[가-힣]+/g) || []) {
      if (seen.has(word)) continue;
      seen.add(word);
      const rr = romanizeWord(word);
      if (rr) VOCAB.push({ word, rr });
    }
  }
  return VOCAB;
}

// Korean spellings whose romanization matches the query exactly (any part of a word).
function fromRomanization(q) {
  const target = loose(q);
  if (target.length < 4) return [];
  const found = new Map();
  for (const { word, rr } of vocab()) {
    for (let i = 0; i < rr.length; i++) {
      let acc = "";
      for (let j = i; j < rr.length && acc.length < target.length; j++) {
        acc += rr[j];
        if (acc === target) {
          const ko = [...word].slice(i, j + 1).join("");
          found.set(ko, (found.get(ko) || 0) + 1);
        }
      }
    }
  }
  return [...found.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([ko]) => ko);
}

function hanjaReading(han) {
  const d = load();
  if (d.hanja[han]) return d.hanja[han];
  const out = [...han].map(h => d.hanjaChars[h] || "").join("");
  return out.length === [...han].length ? out : "";
}

function fromGlosses(q) {
  const words = q.toLowerCase().replace(/[^a-z\s'’-]/g, " ").split(/\s+/).filter(w => w && !["the", "a", "an", "of"].includes(w));
  const phrase = words.join(" ");
  const lq = loose(q);
  const out = [];
  for (const g of load().glosses) {
    const byRom = lq.length >= 3 && g.rom && loose(g.rom) === lq;
    // A one-word query must equal the whole English term ("compassion"), so "mind" does not pull in "ordinary mind".
    const norm = e => e.split(/\s+/).filter(w => !["the", "a", "an", "of"].includes(w)).join(" ");
    const byEn = phrase.length >= 3 && g.en.map(norm).some(e => e === phrase || (words.length > 1 && e.endsWith(" " + phrase)));
    if (byRom || byEn) out.push(g);
  }
  return out.slice(0, 8);
}

function sentenceAround(text, needle) {
  const at = text.toLowerCase().indexOf(needle.toLowerCase());
  if (at < 0) return null;
  const parts = text.split(/(?<=[.?!。])\s+|(?<=[”"])\s+(?=[“"])/);
  let pos = 0;
  for (const s of parts) {
    const start = text.indexOf(s, pos);
    if (at >= start && at < start + s.length) {
      let snip = s.trim();
      if (snip.length > 220) {
        const rel = at - start;
        const from = Math.max(0, rel - 90);
        snip = (from > 0 ? "…" : "") + s.slice(from, from + 200).trim() + "…";
      }
      return snip;
    }
    pos = start + s.length;
  }
  return null;
}

function search(qRaw) {
  const q = (qRaw || "").trim().slice(0, 60);
  const d = load();
  const hasKo = /[가-힣]/.test(q);
  const hasHan = /[㐀-鿿豈-﫿]/.test(q);
  const ascii = /^[A-Za-z\s'’\-]+$/.test(q);
  if ([...q].length < (hasHan ? 1 : 2)) return { q, error: "Type at least two letters." };

  const needles = new Set();   // Korean or hanja strings searched in the Korean texts
  const via = [];              // how the query was expanded, shown to the reader
  let englishNeedle = "";
  if (hasKo || hasHan) {
    needles.add(q);
    if (hasHan && !hasKo) {
      const r = hanjaReading(q);
      if (r) { needles.add(r); via.push({ kind: "reading", text: `${q} → ${r}` }); }
    }
  }
  if (ascii) {
    englishNeedle = q;
    for (const g of fromGlosses(q)) {
      // A one-syllable reading (악 for 惡) sits inside unrelated words, so search the hanja alone.
      if (g.ko && ([...g.ko].length > 1 || !g.han)) needles.add(g.ko);
      if (g.han) needles.add(g.han);
      if (g.forms) { const fresh = g.forms.filter(f => !needles.has(f)); g.forms.forEach(f => needles.add(f)); if (fresh.length) via.push({ kind: "term", text: `${q} → ${fresh.join(", ")}` }); continue; }
      via.push({ kind: "gloss", text: `${q} → ${g.rom}${g.han ? ", " + g.han : ""}${g.ko ? ", " + g.ko : ""}` });
    }
    // Romanized Korean only when the word is not plain English found in the translations.
    const englishHit = d.lines.some(([w, , text]) => d.works[w].lang === "en" && new RegExp(`\\b${q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`, "i").test(text));
    if (!englishHit) for (const ko of fromRomanization(q)) {
      if (!needles.has(ko)) { needles.add(ko); via.push({ kind: "romanization", text: `${q} → ${ko}` }); }
    }
  }

  const groups = new Map();
  const enRe = englishNeedle ? new RegExp(`\\b${englishNeedle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+")}`, "i") : null;
  for (const [w, section, text] of d.lines) {
    const work = d.works[w];
    let needle = null;
    if (work.lang === "ko") {
      for (const n of needles) if (text.includes(n)) { needle = n; break; }
    } else if (enRe) {
      const m = text.match(enRe);
      if (m) needle = m[0];
    }
    if (!needle) continue;
    let g = groups.get(w);
    if (!g) groups.set(w, g = { id: work.id, title: work.title, lang: work.lang, page: work.page, src: work.src, count: 0, hits: [], perSection: {} });
    g.count++;
    // At most 8 sentences per book and 2 per essay, so results point to passages without reproducing them.
    if (g.hits.length < 8 && (g.perSection[section] || 0) < 2) {
      const s = sentenceAround(text, needle);
      if (s) { g.hits.push({ section, text: s }); g.perSection[section] = (g.perSection[section] || 0) + 1; }
    }
  }
  const list = [...groups.values()].map(({ perSection, ...g }) => g)
    .sort((a, b) => (a.lang === b.lang ? b.count - a.count : (a.lang === (ascii ? "en" : "ko") ? -1 : 1)));
  return { q, terms: [...needles], via, total: list.reduce((n, g) => n + g.count, 0), groups: list };
}

module.exports = (req, res) => {
  const url = new URL(req.url, "http://x");
  const body = JSON.stringify(search(url.searchParams.get("q")));
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "public, max-age=3600, s-maxage=86400");
  res.end(body);
};
module.exports.search = search;
module.exports.romanizeWord = romanizeWord;
