"""rarity-list.md と tools/card_colors.py から cards.csv と looks.csv を作る。
usage: python3 tools/build_cards.py   （作業フォルダで実行）"""
import csv, re, sys
from collections import Counter
sys.path.insert(0, 'tools')
from list_entries import entries
from card_colors import CHAPTER, INDIVIDUAL, SPECIAL, LOOKS, SIZE

text = open('rarity-list.md', encoding='utf-8').read()
lines = text.split('\n')
key = lambda n: re.sub(r'（(?!諸説あり|訂正前|訂正後|仮).*?）', '', n).strip()

chapter_at = {}
cur = None
for i, l in enumerate(lines):
    m = re.match(r'## (\d+)\. ', l)
    if m:
        cur = m.group(1)
    m = re.match(r'### (\d+-\d+)\. ', l)  # 節ごとに別の系統にしたいとき用（v0.56 からは1章1系統なので使っていない）
    if m and m.group(1) in CHAPTER:
        cur = m.group(1)
    chapter_at[i] = cur

rows, seen = [], set()
for i, abbrs, name in entries(text):
    n = key(name)
    ch = chapter_at[i]
    group, base = CHAPTER[ch]
    if n in SPECIAL:
        color, how = SPECIAL[n], '特殊'
    elif n in INDIVIDUAL:
        color, how = INDIVIDUAL[n], '個別'
    else:
        color, how = base, '系統'
    rows.append([abbrs[0], n, color, SIZE.get(n, '1'), group, how])
    seen.add(n)

missing = [n for n in list(INDIVIDUAL) + list(SPECIAL) + list(SIZE) if n not in seen]
assert not missing, missing
both = [n for n in INDIVIDUAL if n in SPECIAL]
assert not both, both
unknown = sorted({c for c in SPECIAL.values()} - set(LOOKS))
assert not unknown, unknown
for c in INDIVIDUAL.values():
    assert re.fullmatch(r'#[0-9A-F]{6}', c), c

with open('cards.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['略称', 'レアリティ', '色', '大きさ', '系統', '色の決め方'])
    w.writerows(rows)
def lum(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
# 縁取りの色：白と黒のうち、カードの色との差（コントラスト）が大きいほう。白と黒が同じになる明るさは約0.179
outline = lambda l: '白' if l < 0.179 else '黒'
with open('looks.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['名前', '種類', '色', '縁取り', 'メモ'])
    for k, (kind, cols, memo) in LOOKS.items():
        cs = cols.split(';')
        w.writerow([k, kind, cols, outline(sum(lum(c) for c in cs) / len(cs)), memo])

c = Counter(r[5] for r in rows)
print('cards', len(rows), dict(c), 'looks', len(LOOKS))
