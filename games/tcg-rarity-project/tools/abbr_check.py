import re, sys
t = open(sys.argv[1], encoding='utf-8').read()
body = t.split('## 1. ')[1]
body = re.split(r'## \d+\. 組み合わせ用パーツ', body)[0]
entries = []  # (abbrs, name, line)
for l in body.splitlines():
    if not l.startswith('- '):
        continue
    s = l[2:].strip()
    abbrs = re.findall(r'`([^`]+)`', s.split(' — ')[0]) if s.startswith('`') else []
    name = re.sub(r'^(`[^`]+`\s*/?\s*)+', '', s).split(' — ')[0].split('（')[0].strip()
    entries.append((abbrs, name, l))
def reduce(a):
    while a.endswith('R') and len(a) > 1 and set(a) != {'R'}:
        a = a[:-1]
    return a
# namespace: every abbreviation (reduced) and every name -> entry index
space = {}
for i, (abbrs, name, _) in enumerate(entries):
    for a in abbrs:
        space.setdefault(reduce(a), set()).add(i)
    space.setdefault(reduce(name), set()).add(i)
bad = 0
for key, ids in sorted(space.items()):
    if len(ids) > 1:
        bad += 1
        print(f'[{key}]', ' | '.join(entries[i][2][2:] for i in sorted(ids)))
print('collisions:', bad)
