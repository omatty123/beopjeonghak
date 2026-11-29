#!/usr/bin/env python3
"""Apply an English polish to a draft, with checks. Usage: polish_apply.py ID NEW_EN_JSON
Checks: same paragraph count; same [tag] markers; every hanja gloss in the old English survives;
italics markers balanced. Backs up the old draft to the scratchpad and appends a log line to ID.review.md."""
import json, re, sys, pathlib, shutil
D = pathlib.Path(__file__).parent / 'drafts'
BK = pathlib.Path('/private/tmp/claude-463954690/-Users-wegehaum/1f7a3a9f-5942-461f-a737-579d21b33841/scratchpad/polish')
i, newf = sys.argv[1], sys.argv[2]
f = D / f'{i}.json'; d = json.load(open(f)); new = json.load(open(newf)); old = d['en']
tag = lambda s: re.match(r'^\[\w+\]', s).group(0) if re.match(r'^\[\w+\]', s) else ''
H = lambda s: re.findall(r'[一-鿿]+', s)
errs = []
if len(new) != len(old): errs.append(f'count {len(old)} -> {len(new)}')
for k, (a, b) in enumerate(zip(old, new)):
    if tag(a) != tag(b): errs.append(f'¶{k} tag {tag(a)!r} -> {tag(b)!r}')
    miss = [h for h in set(H(a)) if H(b).count(h) < H(a).count(h)]
    if miss: errs.append(f'¶{k} lost glosses {miss}')
    if re.sub(r'^\* ', '', b.split('] ', 1)[-1]).count('*') % 2: errs.append(f'¶{k} odd italics markers')
if errs: print('FAIL', i, *errs, sep='\n  '); sys.exit(1)
BK.mkdir(exist_ok=True); bk = BK / f'{i}.before.json'
if not bk.exists(): shutil.copy(f, bk)
d['en'] = new; json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1)
n = sum(a != b for a, b in zip(old, new))
open(D / f'{i}.review.md', 'a').write(f"\n## Polish pass, 2026-11-29 (Opus, English only; Korean, meaning and hanja glosses kept)\n- {n} of {len(new)} English paragraphs revised toward the plain register of the published translations (Pure and Fragrant). Quotations translated from Beopjeong's Korean. Checked by code: paragraph count, markers, every gloss kept; drift check below.\n")
print('applied', i, n, 'of', len(new), 'changed')
