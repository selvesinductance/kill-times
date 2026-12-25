import re
def entries(text):
    """Yield (line_index, abbrs, name) for counted rarity entries (chapters before the parts chapter)."""
    lines = text.split('\n')
    start = next(i for i, l in enumerate(lines) if l.startswith('## 1. '))
    end = next(i for i, l in enumerate(lines) if re.match(r'## \d+\. 組み合わせ用パーツ', l))
    for i in range(start, end):
        l = lines[i]
        if not l.startswith('- '):
            continue
        s = l[2:]
        abbrs = re.findall(r'`([^`]+)`', s.split(' — ')[0]) if s.startswith('`') else []
        name = re.sub(r'^(`[^`]+`\s*/?\s*)+', '', s).split(' — ')[0].strip()
        yield i, abbrs, name
