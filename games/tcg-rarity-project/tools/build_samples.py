"""B案（銘柄ティッカー型）の見本カードをたくさん並べたアートボードを作る。
相場は標準順位から仮に作った1回ぶんの状態（段の範囲の中でランダム）。"""
import csv, json, random, sys
sys.path.insert(0, 'tools')
from tiers import T
from card_colors import LOOKS, NEW_LISTING_GROUP
tier = {x: k for sec, (title, note, d) in T.items() for k, v in d.items() for x in v}
R = list(csv.DictReader(open('cards.csv', encoding='utf-8')))
byname = {r['レアリティ']: r for r in R}
RANGE = {1: (9000, 10000), 2: (7500, 8999), 3: (6000, 7499), 4: (4500, 5999), 5: (3000, 4499), 6: (1500, 2999), 7: (0, 1499)}
random.seed(20261210)
vals, used = {}, set()
for r in R:
    lo, hi = RANGE[tier[r['レアリティ']]]
    v = random.randint(lo, hi)
    while v in used: v -= 1
    used.add(v); vals[r['レアリティ']] = v
# 新規上場（見本）：ギガ(6)+ネオ(5)+レア(4)+（真）(3) → 平均4.5 → 段5
NEW = {'name': 'ギガネオレア（真）', 'code': 'GNRS', 'color': '#982865', 'value': 3620}  # 略称はパーツの頭文字、色は上場のたびにランダム（決定。v1.65）
vals[NEW['name']] = NEW['value']
order = sorted(vals, key=lambda n: -vals[n])
rank = {n: i + 1 for i, n in enumerate(order)}

PICK = ['SSSランク', '無量大数', '大凶', 'オガネソン', '月虹', 'グリーンフラッシュ', '東京大学', '横綱', 'ゲーミング', 'ウルトラレア',
        '???', 'シークレットレア', 'Sランク', '説明書にしか載っていないレア', '404 Rarity Not Found', 'ジュッセンパイヤー', '★★★★★★★★★★', 'TCG、でもレアリティが多すぎる', '早稲田大学', 'INTJ',
        'スーパーレア', 'ゴールド', '黒帯', '誤植レア', 'NaNレア', 'プラチナ会員', '万バズ', 'ホロレア', '金メダル', 'エメラルド',
        'レインボーレア', 'ダイヤモンド', 'ルビー', '狐の嫁入り', '大吉', 'レア', 'ネオン', '刹那', 'XSサイズ', 'サルファー',
        '京', 'LLサイズ', '炎上', 'カッパー', 'ギガネオレア（真）', '卵かけご飯', 'コモン', 'フリーサイズ', '草', 'ハズレ', '1円カード']
HEAT = {'SSSランク': 88, '無量大数': 81, '大凶': 77, 'オガネソン': 64, 'ゲーミング': 58, '東京大学': 40, 'ウルトラレア': 52}
SUSPENDED = {'誤植レア', '炎上'}
NEWS = {  # 見出し, インサイダーか
    '大凶': [('大凶、暴落へ', False, 'AAB'), ('あの記事は本当', True), ('大凶、底打ちか', False, '月刊RARE')],  # 新しい順。3つ以上の見本
    'SSSランク': [('次はバブル崩壊', True)],
    '狐の嫁入り': [('気象系に買い集中か', False, 'Zのトレンド')],
    'ゴールド': [('ゴールド、高騰か', False, '多すぎ速報')],
    '1円カード': [('次は急騰', True)],
    '無量大数': [('無量大数、天井知らず', False, '日刊レアリティ')],
    '誤植レア': [('誤植レア、取引停止', False)],
    '炎上': [('炎上、取引停止', False)],
    'ギガネオレア（真）': [('ギガネオレア（真）、新規上場', False)],
    'ジュッセンパイヤー': [('ジュッセンパイヤー、急落のうわさ', False, 'チャンネルTCG'), ('あの記事はガセ', True)],
}
SRC = {False: 'レアリティ市況通信', True: '関係者筋'}  # 3つ目の要素があれば、それを出どころにする（市況ニュースの出どころは10個 → game-spec 9章）

def rest_n(heat, hot=75):
    """何回休ませると過熱度が hot を下回るか。冷め方（決定）：勝たない対戦の1回目は1、2回目は2、そのあと4、8、16……と倍々（満タン100）。"""
    n, cum = 0, 0
    while heat - cum >= hot:
        n += 1; cum = 2 ** n - 1
    return n

def grad(cols, angle=90):
    return f'linear-gradient({angle}deg, ' + ', '.join(cols) + ')'

cards = []
for n in PICK:
    if n == NEW['name']:
        code, color, size = NEW['code'], NEW['color'], '1'
    else:
        r = byname[n]; code, color, size = r['略称'], r['色'], r['大きさ']
    special = color.startswith('@')
    if special:
        cols = LOOKS[color][1].split(';')
        band = grad(cols); paint = f'background-image: {grad(cols, 135)}; -webkit-background-clip: text; background-clip: text; color: transparent'
        abbr_class = 'rgbtext edge-thin' + (' gaming' if color == '@gaming' else '')
        band_class = 'gaming' if color == '@gaming' else ''
    else:
        band = color; paint = f'color: {color}'
        abbr_class = 'edge'; band_class = ''
    s = 1.0 if size in ('1', 'fit') else float(size)
    L = len(n)
    name_size = 17  # 名前は全部17px。入らなければ折り返す（決定。v1.61）
    heat = HEAT.get(n, random.choice([0, 3, 8, 12, 18, 25, 31]))
    floor = max(0.0, min(50.0, (vals[n] - 5000) / 5000 * 50))  # 過熱度の最低値：数値5000まで0%、10000で50%（最大50%）
    heat = max(heat, round(floor + 0.5))
    hot = heat >= 75
    news = [(x[0], x[1], x[2] if len(x) > 2 else SRC[x[1]]) for x in NEWS.get(n, [])]  # (見出し, インサイダーか, 出どころ)
    item = {
        'code': code, 'name': n, 'nameSize': name_size,
        'wrapW': round(250 * s), 'wrapH': round(350 * s), 'scale': s,
        'bandBg': band, 'bandClass': band_class, 'abbrClass': abbr_class, 'abbrPaint': paint,
        'heatTitle': f'過熱度：{heat} / 100 (最低：{round(floor)})' + (  # ゲージにカーソルを向けたときの表示
            ('\n過熱度が高いので、バブル崩壊が起きやすくなっています。\n下げるには、しばらくデッキから外して休ませましょう'
             + f'({rest_n(heat)}回休ませると75を下回る)。') if hot else ''),  # 高いとき（赤い部分＝75以上）は説明を足す
        'heat': heat, 'floorTop': round(70 + 222 * (1 - floor / 100) - 0.5, 1), 'hasFloor': floor > 0, 'flameFill': '#FF7043' if hot else 'none',
        'flameFilter': 'drop-shadow(0 0 3px #FF5722) drop-shadow(0 0 6px #FFAB40)' if hot else 'none',
        'hasNews': bool(news), 'single': len(news) == 1, 'multi': len(news) > 1,
        'news': [{'text': t, 'insider': i, 'press': not i} for t, i, _ in news[:2]],  # 出すのは新しいものから2つ（決定）
        'hasMore': len(news) > 2, 'moreCount': max(0, len(news) - 2),  # 3つ以上なら「ほか◦件」
        'src': news[0][2] if len(news) == 1 else '',
        'srcInsider': len(news) == 1 and news[0][1], 'srcPress': len(news) == 1 and not news[0][1],
        'newsTitle': '\n'.join(f'「{t}」— {s}' for t, i, s in news),
        'group': byname[n]['系統'] if n in byname else NEW_LISTING_GROUP,  # 白い部分の右下に出す系統。「系」は付けない（新規上場は新進気鋭）
    }
    if n in SUSPENDED:
        item.update(rank='—', rankColor='#8A8A90', sub='', subColor='#8A8A90', right='順位表の外')
    elif n == NEW['name']:
        item.update(rank=f'{rank[n]:,}', rankColor='#FFFFFF', sub='初値', subColor='#FFC857', right='')
    else:
        d = random.choice([-31, -12, -5, -2, 0, 1, 3, 7, 14, 26])
        sub = '—' if d == 0 else (f'▲{d}' if d > 0 else f'▼{-d}')
        sc = '#8A8A90' if d == 0 else ('#7CE0A3' if d > 0 else '#FF8A80')
        item.update(rank=f'{rank[n]:,}', rankColor='#FFFFFF', sub=sub, subColor=sc, right='')
    item['value'] = f'{vals[n]:,}'
    # 黒い帯にカーソルを向けたときの表示
    if item['rank'] == '—':
        item['stripTitle'] = f"カードの値段：{item['value']}\n順位：順位表の外（取引停止中）"
    else:
        s = item['sub']
        ch = '+' + s[1:] if s.startswith('▲') else ('-' + s[1:] if s.startswith('▼') else ('±0' if s == '—' else s))
        item['stripTitle'] = f"カードの値段：{item['value']}\n順位：{item['rank']}位 ({ch})"
    cards.append(item)

NEWS_ICON = '<svg style="flex: none" width="9" height="9" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.3" role="img" aria-label="市況ニュース"><rect x="1" y="1.5" width="10" height="9" rx="1"/><path d="M3 4h6M3 6h6M3 8h4"/></svg>'
EYE_ICON = '<svg style="flex: none" width="10" height="9" viewBox="0 0 14 12" fill="none" stroke="currentColor" stroke-width="1.3" role="img" aria-label="インサイダー情報"><path d="M1 6s2.2-4 6-4 6 4 6 4-2.2 4-6 4-6-4-6-4z"/><circle cx="7" cy="6" r="1.8"/></svg>'
SG = "font-family: 'Space Grotesk', sans-serif"
W = 2800
_rows, _cur, _w = [], [], 0
for _c in cards:
    if _cur and _w + 24 + _c['wrapW'] > W - 80: _rows.append(_cur); _cur, _w = [], 0
    _w = _c['wrapW'] if not _cur else _w + 24 + _c['wrapW']; _cur.append(_c)
_rows.append(_cur)
H = 80 + sum(max(c['wrapH'] for c in r) for r in _rows) + 24 * (len(_rows) - 1)
html = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>B 見本いろいろ</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&amp;family=Space+Grotesk:wght@500;700&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#555}}a:hover{{color:#222}}
@keyframes rgbspin{{to{{filter:hue-rotate(360deg)}}}}
.gaming{{animation:rgbspin 4s linear infinite}}
.rgbtext{{-webkit-background-clip:text;background-clip:text;color:transparent}}
.edge{{-webkit-text-stroke:2px #A0A0A0;paint-order:stroke fill}}
.edge-thin{{-webkit-text-stroke:1px #A0A0A0}}
</style>
</helmet>
<div style="width: {W}px; box-sizing: border-box; padding: 40px; background: #EFEDE8; display: flex; flex-wrap: wrap; gap: 24px; align-items: center; font-family: 'Noto Sans JP', sans-serif; color: #1B1B1F">
<sc-for list="{{{{ cards }}}}" as="c" hint-placeholder-count="12">
<div style="flex: none; width: {{{{ c.wrapW }}}}px; height: {{{{ c.wrapH }}}}px">
<div title="{{{{ c.name }}}}" style="position: relative; width: 250px; height: 350px; box-sizing: border-box; border-radius: 14px; overflow: hidden; background: #FFFFFF; display: flex; flex-direction: column; box-shadow: 0 1px 3px rgba(0,0,0,0.12); transform-origin: top left; transform: scale({{{{ c.scale }}}})">
<svg style="position: absolute; left: 13px; top: 50px; filter: {{{{ c.flameFilter }}}}" width="14" height="16" viewBox="0 0 14 16" fill="{{{{ c.flameFill }}}}" stroke="#D84315" stroke-width="1.6" stroke-linejoin="round" role="img" aria-label="過熱度"><path d="M7 1c.5 2.8 4.5 4.6 4.5 8.6A4.5 4.5 0 0 1 2.5 9.6c0-1.8 1-3 2-3.8.2 1.4.9 2.2 1.8 2.5C6.6 6.4 6.2 3.6 7 1z"></path></svg>
<div style="position: absolute; left: 16px; top: 70px; height: 222px; width: 8px; border-radius: 4px; background: #ECECEF; overflow: hidden"><div style="position: absolute; left: 0; right: 0; bottom: 0; height: {{{{ c.heat }}}}%; background: linear-gradient(to top, #FFD54F, #FF7043 60%, #D32F2F); background-size: 8px 222px; background-position: bottom"></div></div>
<sc-if value="{{{{ c.hasFloor }}}}" hint-placeholder-val="{{{{ true }}}}"><div style="position: absolute; left: 14px; width: 12px; height: 1px; background: #A0A0A0; top: {{{{ c.floorTop }}}}px"></div></sc-if><div title="{{{{ c.heatTitle }}}}" style="position: absolute; z-index: 2; left: 6px; top: 46px; width: 28px; height: 250px; cursor: help"></div>
<div class="{{{{ c.bandClass }}}}" style="height: 12px; background: {{{{ c.bandBg }}}}"></div>
<div style="display: flex; justify-content: space-between; align-items: flex-start; padding: 10px 14px 0; font-size: 11px; color: #5A5A60">
<span style="{SG}; font-weight: 700; font-size: 13px; color: #1B1B1F">{{{{ c.code }}}}</span>
<sc-if value="{{{{ c.hasNews }}}}" hint-placeholder-val="{{{{ false }}}}">
<div title="{{{{ c.newsTitle }}}}" style="max-width: 150px; box-sizing: border-box; background: #EEF1F5; border-radius: 4px; padding: 3px 6px; display: flex; flex-direction: column; align-items: flex-end">
<sc-for list="{{{{ c.news }}}}" as="n" hint-placeholder-count="1">
<div style="display: flex; align-items: center; max-width: 100%; font-size: 10px; font-weight: 700; line-height: 1.3; color: #2E3644; white-space: nowrap"><span style="flex: none">「</span><span style="overflow: hidden; text-overflow: ellipsis; min-width: 0">{{{{ n.text }}}}</span><span style="flex: none">」</span><sc-if value="{{{{ c.multi }}}}" hint-placeholder-val="{{{{ false }}}}"><span style="display: inline-flex; justify-content: center; flex: none; width: 11px; margin-left: 3px; color: #5F6B7D"><sc-if value="{{{{ n.insider }}}}" hint-placeholder-val="{{{{ false }}}}">{EYE_ICON}</sc-if><sc-if value="{{{{ n.press }}}}" hint-placeholder-val="{{{{ true }}}}">{NEWS_ICON}</sc-if></span></sc-if></div>
</sc-for>
<sc-if value="{{{{ c.hasMore }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="font-size: 8.5px; line-height: 1.3; color: #5F6B7D; white-space: nowrap">ほか{{{{ c.moreCount }}}}件</div></sc-if>
<sc-if value="{{{{ c.single }}}}" hint-placeholder-val="{{{{ true }}}}">
<div style="display: flex; align-items: center; gap: 3px; font-size: 8.5px; line-height: 1.3; color: #5F6B7D; white-space: nowrap"><sc-if value="{{{{ c.srcInsider }}}}" hint-placeholder-val="{{{{ false }}}}">{EYE_ICON}</sc-if><sc-if value="{{{{ c.srcPress }}}}" hint-placeholder-val="{{{{ true }}}}">{NEWS_ICON}</sc-if>— {{{{ c.src }}}}</div>
</sc-if>
</div>
</sc-if>
</div>
<div style="flex: 1"></div>
<div class="{{{{ c.abbrClass }}}}" style="{SG}; font-weight: 700; font-size: 56px; line-height: 1; letter-spacing: -2px; position: absolute; left: 0; right: 0; top: calc(50% - 30px); transform: translateY(-50%); text-align: center; {{{{ c.abbrPaint }}}}">{{{{ c.code }}}}</div>
<div style="position: absolute; left: 14px; right: 14px; top: calc(50% + 6px); font-weight: 900; font-size: {{{{ c.nameSize }}}}px; text-align: center; line-height: 1.35">{{{{ c.name }}}}</div>
<div style="padding: 0 14px 8px; text-align: right; font-size: 11px; font-weight: 700; line-height: 1.2; color: #5A5A60; white-space: nowrap">{{{{ c.group }}}}</div>
<div title="{{{{ c.stripTitle }}}}" style="position: relative; background: #1B1B1F; color: #FFFFFF; padding: 10px 14px; display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: baseline">
<div style="display: flex; justify-content: space-between; align-items: baseline; min-width: 0"><span style="font-size: 11px; color: #C9C9CE">相場</span><span style="{SG}; font-weight: 700; font-size: 18px; white-space: nowrap; color: {{{{ c.rankColor }}}}">{{{{ c.rank }}}}</span></div>
<span style="font-weight: 700; font-size: 18px; color: {{{{ c.rankColor }}}}">位</span>
<div style="display: flex; justify-content: space-between; align-items: baseline; min-width: 0"><span style="position: relative; top: 4px; margin-left: 2px; font-size: 11px; font-weight: 700; white-space: nowrap; color: {{{{ c.subColor }}}}">{{{{ c.sub }}}}</span><span style="font-size: 11px; color: #8A8A90; white-space: nowrap">{{{{ c.right }}}}</span></div>
<span style="position: absolute; top: 4px; right: 10px; {SG}; font-size: 9px; color: #8A8A90">{{{{ c.value }}}}</span>
</div>
</div>
</div>
</sc-for>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    const cards = {json.dumps(cards, ensure_ascii=False)};
    return {{ cards: cards }};
  }}
}}
</script>
</body>
</html>
'''
open('design/project/Samples.dc.html', 'w', encoding='utf-8').write(html)
print(len(cards), len(html))
