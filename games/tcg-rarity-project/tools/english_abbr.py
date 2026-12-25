import re, sys, itertools
sys.path.insert(0, 'tools')
from list_entries import entries
from origin_spelling import SPELLING, ELEMENT_IN_MATERIALS
BLOCK = {'SEX', 'ASS', 'FCK', 'FUK', 'KKK', 'CUM', 'FAG', 'NIG', 'NGG', 'WTF', 'STD', 'KYS', 'DIE', 'KIL', 'GAY',
         'JAP', 'NIP', 'TIT', 'POO', 'PEE', 'NAZ', 'PMS', 'SHT', 'PIS', 'CNT', 'DCK', 'SLT', 'HO', 'HOE', 'PED', 'RAP'}
def reduce(a):
    while a.endswith('R') and len(a) > 1 and set(a) != {'R'}:
        a = a[:-1]
    return a
def key(name):
    return re.sub(r'（.*?）', '', name).strip()
def skeleton(w):
    out = [w[0].upper()]
    for c in w[1:].upper():
        if c.isalpha() and c not in 'AEIOU' and out[-1] != c:
            out.append(c)
    return out
def candidates(spelling):
    words = [w for w in re.split(r'[\s\-]+', spelling) if w]
    seen = []
    add = lambda c: seen.append(c) if c not in seen else None
    if len(words) == 1:
        w = words[0]
        if len(w) <= 4:
            add(w.upper())
        L = skeleton(w)
        for size in (3, 2, 4):
            for idx in itertools.combinations(range(1, len(L)), size - 1):
                add(L[0] + ''.join(L[i] for i in idx))
        up = w.upper()
        for idx in itertools.combinations(range(1, len(up)), 2):
            add(up[0] + ''.join(up[i] for i in idx))
    else:
        ini = ''.join(w[0].upper() for w in words)
        add(ini)
        for wi, w in enumerate(words):          # one extra consonant after a word's initial
            for c in skeleton(w)[1:]:
                add(ini[:wi + 1] + c + ini[wi + 1:])
        for wi, w in enumerate(words):
            for c in w[1:].upper():
                if c.isalpha():
                    add(ini[:wi + 1] + c + ini[wi + 1:])
    base = seen[0]
    for d in range(2, 100):
        add(f'{base}{d}')
    return seen
def main(path, write=False):
    text = open(path, encoding='utf-8').read()
    rows = list(entries(text))
    targets = {}
    for i, abbrs, name in rows:
        k = key(name)
        if k in ELEMENT_IN_MATERIALS or k in SPELLING:
            targets[i] = (abbrs, name, k)
    used = set()          # case-insensitive keys of codes we keep
    exact = set()
    for i, abbrs, name in rows:
        if i in targets:
            continue
        for a in abbrs:
            exact.add(reduce(a)); used.add(reduce(a).upper())
        if re.fullmatch(r'[A-Za-z0-9+.\- ]+', key(name)):
            used.add(key(name).upper())
    result = {}
    for i, (abbrs, name, k) in targets.items():
        if k in ELEMENT_IN_MATERIALS:
            sym = ELEMENT_IN_MATERIALS[k]
            assert sym not in exact, (name, sym)
            exact.add(sym); used.add(sym.upper()); result[i] = sym
    for i, (abbrs, name, k) in sorted((x for x in targets.items() if x[1][2] in SPELLING),
                                      key=lambda x: (len(x[1][2]), x[0])):
        code = next(c for c in candidates(SPELLING[k])
                    if len(c) >= 2 and not c.endswith('R') and c not in BLOCK and c.upper() not in used)
        used.add(code.upper()); exact.add(code); result[i] = code
    missing = [k for k in SPELLING if k not in {t[2] for t in targets.values()}]
    lines = text.split('\n')
    if write:
        for i, code in result.items():
            lines[i] = re.sub(r'^- (`[^`]+`\s*)', f'- `{code}` ', lines[i], count=1)
        open(path, 'w', encoding='utf-8').write('\n'.join(lines))
    return result, missing, lines
if __name__ == '__main__':
    result, missing, lines = main(sys.argv[1], '--write' in sys.argv)
    print('targets', len(result), 'missing', missing)
    if '--write' not in sys.argv:
        for i in sorted(result):
            print(result[i], re.sub(r'^- `[^`]+` ', '', lines[i]))
