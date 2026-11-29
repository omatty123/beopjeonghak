#!/usr/bin/env python3
"""Format glosses in the English of the drafts as (*romanization*, original), e.g. (*hwahae*, 和解).
Readings: hanja -> hangul (hanja library), then Revised Romanization with sound changes across syllables
(linking, nasalization, ㄹ assimilation), word by word. overrides.json fixes readings by hand.
A term is glossed at most as many times as the reviewed text glossed it (min 1); later repeats are removed.
Usage: gloss_format.py --list (print unique glosses and readings) | --apply ID..."""
import json, re, sys, glob, pathlib, hanja
D = pathlib.Path(__file__).parent / 'drafts'
BK = pathlib.Path('/private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/polish')
OV = pathlib.Path(__file__).parent / 'gloss_overrides.json'
over = json.load(open(OV)) if OV.exists() else {}
I = ['g','kk','n','d','tt','r','m','b','pp','s','ss','','j','jj','ch','k','t','p','h']
V = ['a','ae','ya','yae','eo','e','yeo','ye','o','wa','wae','oe','yo','u','wo','we','wi','yu','eu','ui','i']
F = ['', 'k','k','k','n','n','n','t','l','k','m','l','l','l','p','l','m','p','p','t','t','ng','t','t','k','t','p','t']
LINK = {1:'g',2:'kk',4:'n',7:'d',8:'r',16:'m',17:'b',19:'s',20:'ss',22:'j',23:'ch',24:'k',25:'t',26:'p',27:''}
def rr_word(w):
    syl = [(ord(c)-0xAC00)//588 for c in w], [((ord(c)-0xAC00)%588)//28 for c in w], [(ord(c)-0xAC00)%28 for c in w]
    ini, vow, fin = [list(x) for x in syl]; out = []
    for k in range(len(w)):
        i = I[ini[k]]
        if k and fin[k-1] is not None:
            pf, pi = fin[k-1], ini[k]
            prev = F[pf]
            if pi == 11 and pf in LINK: prev, i = '', LINK[pf]          # linking into ㅇ
            elif pi == 5 and prev in ('n', 'l'): prev, i = 'l', 'l'      # ㄴ/ㄹ + ㄹ
            elif pi == 2 and prev == 'l': i = 'l'                         # ㄹ + ㄴ
            elif pi == 5 and prev in ('k','p','t','m','ng'): i = 'n'; prev = {'k':'ng','p':'m','t':'n'}.get(prev, prev)  # ㄱ/ㅂ/ㅁ/ㅇ + ㄹ
            elif pi in (2, 6): prev = {'k':'ng','t':'n','p':'m'}.get(prev, prev)     # nasalization
            out[-1] = out[-1] + prev
        out.append(i + V[vow[k]])
    if fin[-1]: out[-1] += F[fin[-1]]
    return ''.join(out)
def rr(x):
    if x in over: return over[x]
    h = hanja.translate(x, 'substitution')
    return ' '.join(rr_word(w) if re.fullmatch(r'[가-힣]+', w) else w for w in h.split())
G = re.compile(r'(\*[^*]+\* )?\((\*[^*]+\*, )?([^()A-Za-z0-9*]*?[\u4e00-\u9fff가-힣][^()A-Za-z0-9*]*?)\)')
SKIP = {'비즈냐아나', '프라즈냐아'}
def fmt_one(m, x):
    return m.group(0)[len(m.group(1) or ''):] if m.group(2) else f'(*{rr(x)}*, {x})'
def fmt(text, seen, allow):
    def sub(m):
        x = m.group(3).strip()
        if m.group(1):                                         # *jjokbari* (쪽발이): reading already given
            it = re.sub(r'[^a-z]', '', m.group(1).lower())
            if x in SKIP or it[:3] == re.sub(r'[^a-z]', '', rr(x))[:3]: return m.group(0)
            return m.group(1) + fmt_one(m, x)
        seen[x] = seen.get(x, 0) + 1
        if seen[x] > allow.get(x, 1): return '\x00'           # repeat beyond the reviewed count: drop
        return fmt_one(m, x)
    t = G.sub(sub, text)
    return re.sub(r' ?\x00', '', t)
def allowed(i):
    src = BK / f'{i}.before.json'
    old = json.load(open(src if src.exists() else D / f'{i}.json'))['en']
    c = {}
    for e in old:
        for m in re.finditer(r'\((?:\*[^*]+\*, )?([^()A-Za-z0-9]*?[一-鿿가-힣][^()A-Za-z0-9]*?)\)', e): c[m.group(1).strip()] = c.get(m.group(1).strip(), 0) + 1
    return c
if sys.argv[1] == '--list':
    terms = {}
    for f in sorted(D.glob('*.json')):
        for e in json.load(open(f)).get('en') or []:
            for m in G.finditer(e):
                if not m.group(1) and not m.group(2): terms.setdefault(m.group(3).strip(), f.stem)
    for x, s in terms.items(): print(f'{x}\t{rr(x)}\t{s}')
else:
    for i in sys.argv[2:]:
        f = D / f'{i}.json'; d = json.load(open(f)); seen = {}; al = allowed(i)
        d['en'] = [fmt(e, seen, al) for e in d['en']]
        json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1); print('formatted', i)
