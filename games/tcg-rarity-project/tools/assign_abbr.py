"""Assign provisional abbreviations to every counted rarity that has none.
Rule: romanized reading -> first letter + consonant initials, 3 letters preferred.
Never end with R (it would reduce away under the ◦◦=◦◦R rule); must be unique
against existing abbreviations (reduced), ASCII names and each other."""
import re, sys, itertools
sys.path.insert(0, 'tools')
from list_entries import entries
import pykakasi
kks = pykakasi.kakasi()

READING = {  # romaji overrides for bad auto readings
    '束': 'taba', '蓄光': 'chikkou', '甲': 'kou', '丙': 'hei', '丁': 'tei', '人': 'jin',
    '中吉': 'chuukichi', '小盛': 'komori', '並盛': 'namimori', 'メガ盛': 'megamori',
    'ギガ盛': 'gigamori', 'テラ盛': 'teramori', '黄帯': 'kiobi', '紅帯': 'beniobi',
    '末等': 'mattou', '白抜け': 'shironuke', '光ってるだけのコモン': 'hikatterudakenokomon',
    '説明書にしか載っていないレア': 'setsumeishonishikanotteinairea',
    'レアリティ一覧に載っていないレア': 'reariteiichiranninotteinairea',
    '略称が他と被るレア': 'ryakushougahokatokaburururea', '極': 'kiwami', '上': 'jou',
    '前頭': 'maegashira', '2月30日限定': 'nigatsusanjuunichigentei',
    '幻の第0弾': 'maboroshinodaizerodan', '100年に1枚': 'hyakunenniichimai',
    '1000年に1枚': 'sennenniichimai', '奇跡の1枚': 'kisekinoichimai', '100点': 'hyakuten',
    '1円カード': 'ichienkaado', '直筆サイン': 'jikihitsusain',
}
READING['略称が他と被るレア'] = 'ryakushougahokatokaburerea'
FIXED = {  # abbreviations decided by hand (symbols, ASCII, numbered series)
    '20thシークレットレア': '20TH', '10000シークレットレア': '10KS', '1of1': '1OF1', '999': '999',
    '★1': 'ST1', '★2': 'ST2', '★3': 'ST3', '★4': 'ST4', '★5': 'ST5', '★6': 'ST6', '★7': 'ST7',
    '★★★★★★★★★★': 'ST10', '☆': 'WST', '♛': 'QN', 'Ω': 'OMG', '∞': 'INF', '???': '?', 'ジュッセンパイヤー': '810',
    'ーーー': 'TBD', 'Lv.MAX': 'LVM', 'VIP': 'VIP', 'VVIP': 'VVIP',
    'NaNレア': 'NAN', 'nullレア': 'NUL', 'undefinedレア': 'UDF', 'レア.exe': 'EXE',
    '404 Rarity Not Found': '404',
    'C席': 'CSK', 'B席': 'BSK', 'A席': 'ASK', 'S席': 'SSK', 'SS席': 'SSSK', 'VIP席': 'VSK',
    'SSサイズ': 'SSZ', 'MSサイズ': 'MSZ', 'Mサイズ': 'MZ', 'Lサイズ': 'LZ', 'LLサイズ': 'LLZ',
    'XSサイズ': 'XSZ', 'XLサイズ': 'XLZ', 'XXLサイズ': 'XXLZ', '3XLサイズ': '3XLZ', '4XLサイズ': '4XLZ',
    'Fランク': 'FRK', 'Eランク': 'ERK', 'Dランク': 'DRK', 'Bランク': 'BRK', 'Aランク': 'ARK',
    'A+ランク': 'A+RK', 'S+ランク': 'S+RK', 'SSSランク': 'SSSRK', 'SSSSランク': 'SSSSRK', 'Zランク': 'ZRK',
    '1等': '1T', '1等前後賞': '1TZ', '1等組違い賞': '1TK', '2等': '2T', '3等': '3T',
    '4等': '4T', '5等': '5T', '6等': '6T', 'B級品': 'BKH',
}
BLOCK = {'SEX', 'ASS', 'FCK', 'FUK', 'KKK', 'CUM', 'FAG', 'NIG', 'NGG', 'WTF', 'STD', 'KYS', 'DIE', 'KIL', 'GAY'}
STRIP_PAREN = re.compile(r'（(?:.*と統合|卵|透明カード|金属製カード|イラスト違い|3D|未設定|全部これ)）')

def reduce(a):
    while a.endswith('R') and len(a) > 1 and set(a) != {'R'}:
        a = a[:-1]
    return a

def key_name(n):
    n = STRIP_PAREN.sub('', n).strip()
    return n

def romaji(n):
    if n in READING:
        return READING[n]
    s = ''.join(x['hepburn'] for x in kks.convert(n))
    return re.sub(r"[^a-z0-9]", '', s.lower())

SYL = re.compile(r'(ch|sh|ts|[bcdfghjklmnpqrstvwxyz])y?[aeiou]|([aeiou])|(n)|(\d)|(.)')
def letters(r):
    L = [r[0].upper()]
    first = True
    for m in SYL.finditer(r):
        if first:
            first = False
            continue
        if m.group(1):
            L.append(m.group(1)[0].upper())
        elif m.group(4):
            L.append(m.group(4))
    return L

def candidates(L, r):
    seen = []
    def add(c):
        if c not in seen:
            seen.append(c)
    rest = L[1:]
    if len(L) >= 3:
        for size in (3, 4):
            for idx in itertools.combinations(range(len(rest)), size - 1):
                add(L[0] + ''.join(rest[i] for i in idx))
    if len(L) >= 2:
        for i in range(len(rest)):
            add(L[0] + rest[i])
    letters_all = [c.upper() for c in r[1:]]
    for size in (2, 3):
        for idx in itertools.combinations(range(len(letters_all)), size - 1):
            add(r[0].upper() + ''.join(letters_all[i] for i in idx))
    base = seen[0] if seen else r[:3].upper()
    for d in range(2, 100):
        add(f'{base}{d}')
    return seen

def main(path):
    text = open(path, encoding='utf-8').read()
    rows = list(entries(text))
    taken = {}
    for _, abbrs, name in rows:
        for a in abbrs:
            taken[reduce(a)] = name
        nm = re.sub(r'(?<!^)レア$', '', key_name(name))
        if re.fullmatch(r'[A-Za-z0-9+\-.]+', nm):
            taken.setdefault(reduce(nm), name)
    for r in ['R', 'RR', 'RRR', 'RRRR']:
        taken[r] = 'reserved'
    for _, abbrs, name in rows:  # reserve hand-picked codes first
        if not abbrs and key_name(name) in FIXED:
            c = reduce(FIXED[key_name(name)])
            assert c not in taken or taken[c] == name, (name, c, taken.get(c))
            taken[c] = name
    result = {}
    order = sorted((r for r in rows if not r[1]), key=lambda r: (len(key_name(r[2])), r[0]))
    for i, abbrs, name in order:
        k = key_name(name)
        if k in FIXED:
            code = FIXED[k]
            assert taken.get(reduce(code), name) == name, (name, code, taken.get(reduce(code)))
        else:
            stem = re.sub(r'(?<=.)レア$', '', k) if set(k.replace('レア', '')) else k
            r = romaji(stem)
            L = letters(r)
            code = next(c for c in candidates(L, r)
                        if not c.endswith('R') and c not in BLOCK and len(c) >= 2
                        and c not in taken)
        taken[reduce(code)] = name
        result[i] = code
    return text, result

if __name__ == '__main__':
    path = sys.argv[1]
    text, result = main(path)
    lines = text.split('\n')
    if '--write' in sys.argv:
        for i, code in result.items():
            lines[i] = '- `' + code + '` ' + lines[i][2:]
        open(path, 'w', encoding='utf-8').write('\n'.join(lines))
        print('written', len(result))
    else:
        for i in sorted(result):
            print(result[i], lines[i][2:])
