# 実績の作り直し（ユーザーの案。2026-12-21）のボード。
# 2回目（ユーザーの指定）：今のゲームのUIから離れすぎないように、ゲームの <style> とロビーの組み立て（/tmp/shots4/*.html に書き出したもの）をそのまま使う。
#   ・実績の一覧は今の .achl / .achr のまま（チェック・的のアイコン、達成した名前は金茶、右に小さな灰色の文字）。段ごとに同じパネルを縦に並べる
#   ・受け取るボタンは今の金色のボタン（.btn.pri）。受け取れる数の印は「えらんだ」の札と同じ金色の丸
#   ・市場：もらったパックがあるときは、今の金色の「買って開ける」が「もらったパックを開ける」になる（別のボタンは足さない）
import json, re, sys
P = '/home/claude/lobby-design/project/'
D = '/tmp/shots4/'
src = open('/home/claude/lobby-design/gen/build_home2.py', encoding='utf-8').read()
ns = {'json': json}
exec(src[src.index('P = '):src.index('# ---- 中身の例')], ns)
HEAD, TAIL = ns['HEAD'], ns['TAIL']

head = open('/home/claude/battle/head.html', encoding='utf-8').read()
GAME_CSS = '\n'.join(re.findall(r'<style>(.*?)</style>', head, re.S))
GAME_CSS = GAME_CSS.replace('</', '<\\/')

def ic(d, s=20, w=2):
    return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"></path></svg>'
CHECK = 'M5 12.5l4.5 4.5L19 7.5'
TARGET = 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2z'
CROSS = 'M7 7l10 10M17 7L7 17'

# 実績のために足す見た目（ゲームに入れるときも、この形で head.html に足す）
ACH_CSS = '''
.achs{display:flex;flex-direction:column;gap:14px}
.achl .tl{flex-wrap:wrap;row-gap:0}
.achl .tl .rw{margin-left:auto}
.achr .rt{flex:none;display:flex;align-items:center;gap:12px}
.achw{white-space:nowrap;font-size:14px}
.achr .rwg{display:flex;flex-direction:column;align-items:flex-end;line-height:1.35}.achr .rwg .sb{font-size:12px;white-space:nowrap}
#lobby .achr .btn{flex:none;height:40px;padding:0 16px;font-size:14px;white-space:nowrap}
.achg{display:flex;align-items:center;gap:8px;margin-top:6px}
.achg .gauge{flex:0 1 280px}.achc svg{flex:none}.achg .sb{flex:none;font-size:12px;white-space:nowrap}
.achr.got .achw{color:var(--sb)}.achr.got .gauge i{background:var(--sb)}
@media (max-width:760px){.achr .rt{flex-direction:column;align-items:flex-end;gap:6px}.achg .gauge{flex:1 1 auto}.achg .sb{white-space:normal}}
.achc{display:flex;flex-wrap:wrap;gap:2px 14px;margin-top:2px}
.achc span{display:inline-flex;align-items:center;gap:4px}
.achr.got .t,.achr.got>svg{color:var(--sb)}
.achc .ok svg{color:var(--upc)}.achc .ng svg{color:var(--dnc)}.achc .no svg{color:var(--sb)}
.achb{display:inline-grid;place-items:center;min-width:22px;height:22px;padding:0 7px;box-sizing:border-box;border-radius:99px;background:var(--gold);color:var(--ink);font-size:12px;font-weight:700;line-height:1}
.lnav .achb{margin-left:auto}
.tabsw .achb{margin-left:8px}
.tabsw button{display:flex;align-items:center;justify-content:center}
#lFoot button{position:relative}
#lFoot .achb{position:absolute;top:2px;left:calc(50% + 4px);min-width:20px;height:20px;padding:0 6px;font-size:11px}
'''
# キャンバスのボードとして描くための上書き（ゲームでは要らない）
def board_css(bg, w, h):
    return f'''
html,body{{height:auto!important;overflow:visible!important;background:#C9C3B8 url('./{bg}') center / cover no-repeat!important}}
#lobby{{position:relative!important;inset:auto!important;width:{w}px;height:{h}px;z-index:auto}}
#lMain{{overflow:hidden}}
'''
def page(title, w, h, bg, body, extra=''):
    css = GAME_CSS + ACH_CSS + board_css(bg, w, h) + extra
    return HEAD(title).replace('</helmet>', f'<style>{css}</style>\n</helmet>', 1) + body + '\n' + TAIL(w, h, {})

# ---- 実績の中身（ユーザーの案のとおり。説明文はゲームに書くもの。進み具合の数は見本） ----
# v2.92：達成したあとも説明文を残す。どの行にも進み具合のゲージ（今の .gauge）。右には報酬（受け取り待ちは、その横に金色の「受け取る」）
# 状態：('todo', ゲージの%, ゲージの横の文字, 下に足す行) / ('ready',) / ('got', いつ)。達成した行のゲージは満タンで、文字は「目標」
CATS = [
  ('basic', '初心者ミッション　基本編', ''),
  ('grad', '初心者ミッション　卒業編', ''),
  ('normal', 'ノーマル実績', ''),
  ('chal', 'チャレンジ実績', ''),
  ('rep', 'リピートミッション', ''),
]
RW = {'basic': 'パック1つ', 'grad': '+10,000', 'normal': '+10,000', 'chal': '+100,000'}
def chk(items):
    return '<div class="sb achc">' + ''.join(f'<span class="{c}">{ic(CHECK if c == "ok" else (CROSS if c == "ng" else TARGET), 16, 3 if c != "no" else 2)}{t}</span>' for c, t in items) + '</div>'
def sbl(t): return f'<div class="sb">{t}</div>'
ONE = '1 / 1'
ITEMS = {  # (名前, 説明文, 目標の文字, 状態)
 'basic': [
  ('とりあえず対戦をしよう', 'カードゲームのルールを理解しよう', ONE, ('got', '第1戦後')),
  ('「ログ」から実績の報酬を受け取ろう', '実績をヒントにゲームを進めよう', ONE, ('got', '第1戦後')),
  ('「デッキ」からデッキを組み替えよう', '新しく獲得したカードも混ぜて、理想のデッキを作ろう', ONE, ('got', '最初期')),
  ('「市場」で所持金を消費するか、獲得しよう', '手持ちのカードを増やす方法は「対戦」の他に「買い物」もある', ONE, ('got', '第2戦後')),
 ],
 'grad': [
  ('2連勝する', '対戦に勝つとデッキが強くなることを理解する', '2 / 2', ('todo', 50, '1 / 2', '')),
  ('「ホーム」で「速報」「デッキの値動き」「市場の5枚」を全て確認する', 'レアリティの強さの変化を分析する癖をつける', '3 / 3', ('todo', 67, '2 / 3', chk([('ok', '速報'), ('ok', 'デッキの値動き'), ('no', '市場の5枚')]))),
  ('「デッキ」から図鑑に到達する', 'レアリティは全部で1111種類であることを確認する', ONE, ('ready',)),
  ('「相場」でどれか一つのカードをクリック/タップして詳細を見る', '例えば、1番強いレアリティは何かを確認する', ONE, ('got', '第2戦後')),
  ('「相場」から理想の並び順を2枚以上登録する', 'このゲームの目標は「理想の強さの順にすること」', '2 / 2枚', ('got', '第2戦後')),
  ('「市場」でパックを開ける', 'カードを直接買うより安く手に入れる', ONE, ('ready',)),
  ('「市場」でインサイダー情報を開ける', '高精度な予測を獲得して備える', ONE, ('todo', 0, '0 / 1', '')),
  ('「市場」でミニゲームを遊ぶ', '対戦以外のお金を稼ぐ方法を知る', ONE, ('got', '第3戦後')),
  ('「市場」に5回通う', '市場に並ぶカードの品揃えは毎回変わる', '5 / 5回', ('todo', 60, '3 / 5回', '')),
  ('自分のデッキの中のカードがバブル崩壊する', 'デッキに入れたまま勝ち続けると急に弱くなるリスクがある', ONE, ('todo', 0, '0 / 1', '')),
  ('理想の並びとの一致度が50%を超える', '自分の思い通りの世界を作る', '50% / 50%', ('todo', 68, '34% / 50%', '')),
  ('評価額が500,000を超える', 'レアリティをたくさん持つ', '500,000 / 500,000', ('todo', 50, '251,372 / 500,000', '')),
 ],
 'normal': [
  ('自分の持っているカードの価値が「急騰」する', '', ONE, ('got', '第3戦後')),
  ('自分の持っているカードの系統の価値が「高騰」する', '', ONE, ('got', '第5戦後')),
  ('自分の持っているカードの系統の価値が「暴落」する', '', ONE, ('got', '第4戦後')),
  ('自分の持っているカードの取引が「一時停止」する', '', ONE, ('todo', 0, '0 / 1', '')),
  ('「新規上場」が発生する', '', ONE, ('got', '第4戦後')),
  ('「価値の逆転」が発生する', '', ONE, ('todo', 0, '0 / 1', '')),
  ('インサイダー情報で自分の持っているカードに言及される', '', ONE, ('todo', 0, '0 / 1', '')),
  ('過熱度が75%を超えたカードをデッキから外すことで、バブル崩壊せずに75%を下回させる', '', ONE, ('todo', 0, '0 / 1', '')),
  ('1種類の系統をコンプリートする', '', '', ('todo', 57, '31 / 54', sbl('いちばん近い系統：変なレア'))),
  ('ミニゲームで5連続正解する', '', '', ('todo', 60, 'いちばんよかった記録 3 / 5', '')),
  ('10連勝する', '', '', ('todo', 10, '今 1 / 10（いちばんよかった記録 4）', '')),
  ('累計で1,000,000稼ぐ', '', '', ('todo', 41, '412,600 / 1,000,000', '')),
 ],
 'chal': [
  ('「シンクロ」を体験する', '', ONE, ('ready',)),
  ('パックを開けた結果、全てのカードがダブる', '', ONE, ('todo', 0, '0 / 1', '')),
  ('1種類の系統で構成され、かつ16枚以上のデッキで対戦をした上で、3対0で勝利する', '', '', ('todo', None, '', chk([('ng', '1種類の系統（今のデッキは5系統）'), ('ok', '16枚以上（今のデッキは37枚）')]))),
  ('相場の上位8枚のみで構成されたデッキで対戦をした上で、その対戦の大引けでデッキの中のどのカードもバブル崩壊しない', '', '', ('todo', None, '', chk([('ng', '相場の上位8枚だけ（上位8枚でないカードが31枚）')]))),
  ('理想の並び順を100枚以上登録した上で、理想との一致度が95%を超える', '', '', ('todo', 0, '0% / 95%', sbl('理想の並びは 37 / 100枚'))),
  ('新進気鋭系を除く1111枚すべてのカードを獲得する', '', '', ('todo', 47, '523 / 1111', '')),
  ('ミニゲームで10連続以上正解する', '', '', ('todo', 30, 'いちばんよかった記録 3 / 10', '')),
  ('所持金が1,000,000を超える', '', '', ('todo', 1, '10,900 / 1,000,000', '')),
 ],
}
REP = [  # (名前, 次の回のゲージの%, 次の回の数え, 受け取れる回数)
  ('10回対戦する', 20, '2 / 10回', 1),
  ('100枚のカードを獲得する', 64, '64 / 100枚', 0),
  ('1000回クリックする', 81, '812 / 1000回', 0),
  ('100,000稼ぐ', 41, '41,300 / 100,000', 2),
]
def done_n(k): return sum(1 for x in ITEMS[k] if x[3][0] != 'todo')
READY = sum(1 for k in ITEMS for x in ITEMS[k] if x[3][0] == 'ready') + sum(1 for x in REP if x[3])
TOTAL = sum(len(v) for v in ITEMS.values()); DONE = sum(done_n(k) for k in ITEMS)
# 枠の並び（v2.96）：もとの順（基本編・卒業編・ノーマル・チャレンジ・リピート）のまま、受け取れるものがある枠を上へ、すべて受け取り済みの枠を下へ
KEYS = ['basic', 'grad', 'normal', 'chal', 'rep']
def has_ready(k): return any(x[3] for x in REP) if k == 'rep' else any(x[3][0] == 'ready' for x in ITEMS[k])
def all_got(k): return k != 'rep' and all(x[3][0] == 'got' for x in ITEMS[k])
ORDER = sorted(KEYS, key=lambda k: 0 if has_ready(k) else (2 if all_got(k) else 1))

def gauge(pct, text):
    return f'<div class="achg"><span class="gauge"><i style="width:{pct}%"></i></span><span class="sb">{text}</span></div>'
def right(reward, ready):
    return f'<div class="rt"><b class="achw">{reward}</b>{"<button class=\"btn pri\">受け取る</button>" if ready else ""}</div>'
def row(k, t, d, goal, st):
    s = st[0]
    desc = sbl(d) if d else ''
    if s == 'todo':
        g = gauge(st[1], st[2]) if st[1] is not None else ''
        return f'<div class="achr">{ic(TARGET)}<div style="flex:1;min-width:0"><div class="t">{t}</div>{desc}{st[3]}{g}</div>{right(RW[k], False)}</div>'
    g = gauge(100, goal or '達成')
    rt = right(RW[k], True) if s == 'ready' else f'<div class="rt"><span class="sb achw" style="font-weight:400">{st[1]}</span></div>'  # 受け取り済み：報酬の文字を「第◦戦後」（達成した時。対戦の前なら「最初期」）に書きかえる（v2.94・v2.95）
    return f'<div class="achr done{" got" if s == "got" else ""}">{ic(CHECK, 20, 3)}<div style="flex:1;min-width:0"><div class="t">{t}</div>{desc}{g}</div>{rt}</div>'
def rep_row(t, pct, cnt, n):
    if n:
        return f'<div class="achr done">{ic(CHECK, 20, 3)}<div style="flex:1;min-width:0"><div class="t">{t}</div>{gauge(pct, f"受け取れる {n}回 ・ 次の回 {cnt}")}</div>{right(f"+{10000 * n:,}", True)}</div>'
    return f'<div class="achr">{ic(TARGET)}<div style="flex:1;min-width:0"><div class="t">{t}</div>{gauge(pct, cnt)}</div>{right("+10,000", False)}</div>'
def panel(k):
    name = next(n for kk, n, r in CATS if kk == k)
    if k == 'rep':
        head_ = f'<div class="tl" style="margin:0 4px 4px"><b>{name}</b><span class="sb">達成するたびに、また最初から数える</span></div>'
        rows = ''.join(rep_row(*x) for x in REP)
    else:
        head_ = f'<div class="tl" style="margin:0 4px 4px"><b>{name}</b><span class="sb">{done_n(k)} / {len(ITEMS[k])}</span></div>'
        rows = ''.join(row(k, *x) for x in ITEMS[k])
    return f'<section class="pn achl" aria-label="{name}">{head_}{rows}</section>'
SW = f'<div class="pn seg tabsw" role="tablist"><button role="tab" data-logsub="rec" aria-selected="false">対戦の記録</button><button role="tab" data-logsub="ach" aria-selected="true">実績<span class="achb" aria-label="受け取れる報酬 {READY}">{READY}</span></button></div>'
BADGE = f'<span class="achb" aria-label="受け取れる報酬 {READY}">{READY}</span>'

def lobby_with(dump, main_inner, foot=False):
    s = open(D + dump, encoding='utf-8').read()
    i = s.index('<main id="lMain">') + len('<main id="lMain">'); j = s.index('</main>')
    s = s[:i] + main_inner + s[j:]
    s = s.replace('ログ</button>', 'ログ' + BADGE + '</button>')  # 左のナビと下のフッター（ある方）の両方
    return s

# ---- 1. PC：ログ → 実績（上から） ----
W1, H1 = 1280, 900
pc = page('実績（PC）', W1, H1, 'bg-exchange-pc.jpg', lobby_with('pc_log.html', SW + '<div class="achs">' + ''.join(panel(k) for k in ORDER) + '</div>'))
open(P + 'Ach.dc.html', 'w', encoding='utf-8').write(pc)

# ---- 2. PC：下へスクロールしたところ（ノーマル・チャレンジ・リピート。右の列だけ） ----
W2 = 1060
more_body = f'<section id="lobby" class=""><main id="lMain"><div class="achs">{''.join(panel(k) for k in ORDER[1:])}</div></main></section>'
def more_page(h):
    return page('実績（PC・下へスクロール）', W2, h, 'bg-exchange-pc.jpg', more_body, '#lobby{grid-template-columns:minmax(0,1fr)!important}')

# ---- 3. スマホ：上から／チャレンジのあたり ----
W3, H3 = 390, 844
ph = page('実績（スマホ）', W3, H3, 'bg-exchange-phone.jpg', lobby_with('ph_log.html', SW + '<div class="achs">' + ''.join(panel(k) for k in ORDER[:2]) + '</div>'))
open(P + 'Ach-phone.dc.html', 'w', encoding='utf-8').write(ph)
ph2 = page('実績（スマホ・いちばん下）', W3, H3, 'bg-exchange-phone.jpg', lobby_with('ph_log.html', '<div class="achs">' + ''.join(panel(k) for k in ORDER[-2:]) + '</div>'), '#lMain{display:flex;flex-direction:column;justify-content:flex-end}')  # いちばん下までスクロールしたところ
open(P + 'Ach-phone2.dc.html', 'w', encoding='utf-8').write(ph2)

# ---- 4. 実績のまわり：ホームの実績の枠・達成したときのお知らせ・市場のパック ----
NEXT = [('2連勝する', '対戦に勝つとデッキが強くなることを理解する'), ('「ホーム」で「速報」「デッキの値動き」「市場の5枚」を全て確認する', 'レアリティの強さの変化を分析する癖をつける')]
def home_tile(ready):
    btn = f'<button class="btn pri" style="flex:none;height:40px;font-size:14px">報酬を受け取る（{READY}つ）</button>' if ready else ''
    nx = NEXT if ready else NEXT + [('「市場」でインサイダー情報を開ける', '高精度な予測を獲得して備える')]
    return f'''<div class="hm2" style="min-height:0"><div class="top" style="min-height:0;flex:none"><section class="pn tile ach" aria-label="実績" style="flex:0 0 256px"><div class="tl" style="margin:0"><b>実績</b><span class="sb"><b style="color:var(--tx)">{DONE}</b> / {TOTAL}</span><button class="lk">すべて見る</button></div>
    <span class="gauge" style="flex:none"><i style="width:{round(DONE / TOTAL * 100)}%"></i></span>{btn}
    <div class="sb" style="font-weight:700">次にねらう</div>{''.join(f'<div class="achn" title="{d}">{ic(TARGET)}<span>{t}</span></div>' for t, d in nx)}</section></div></div>'''
def pack_tile(owned):
    pkp = f'<div class="pkp"><b>{owned}つ</b><span class="sb">実績でもらったパック</span></div>' if owned else '<div class="pkp"><b>20,000</b><span class="sb">1枚あたり 2,000</span></div>'
    btn = f'<button class="btn pri">もらったパックを開ける</button>' if owned else '<button class="btn pri">買って開ける</button>'
    info = ic('M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5.5M12 7.6v.1', 22)
    return f'''<section class="pn tile" aria-label="パック" style="height:340px;box-sizing:border-box"><div class="tl" style="margin:0"><b>パック</b><span class="sb">10枚入り</span></div>
    <div class="pkimgw"><img class="pkimg" src="./ach-pack.png" alt="パックの絵（銀の袋）"><span class="tipw pkinfo"><button class="info" aria-label="パックについて">{info}</button></span></div>
    {pkp}
    {btn}</section>'''
CAP = 'color:#FFFFFF;font-size:14px;font-weight:700;text-shadow:0 1px 6px rgba(0,0,0,.6)'
around_body = f'''<section id="lobby" class=""><main id="lMain" style="padding:32px;display:flex;flex-direction:column;gap:20px">
  <div style="color:#FFFFFF;text-shadow:0 1px 6px rgba(0,0,0,.6)"><b style="font-size:24px;font-weight:900">実績のまわり</b>
    <p style="margin:6px 0 0;font-size:16px">今のホームの枠・お知らせ・市場のパックの形のまま。受け取れる報酬があるときだけ、金色のボタンと数の印が出る</p></div>
  <div style="display:flex;gap:32px;align-items:flex-start">
    <div style="display:flex;flex-direction:column;gap:8px"><span style="{CAP}">ホームの実績の枠（受け取れる報酬があるとき）</span>{home_tile(True)}</div>
    <div style="display:flex;flex-direction:column;gap:8px"><span style="{CAP}">（ないとき。今と同じ）</span>{home_tile(False)}</div>
    <div style="display:flex;flex-direction:column;gap:8px"><span style="{CAP}">達成したときのお知らせ（今と同じ形）</span>
      <div id="lToast" class="on" style="position:static;transform:none;white-space:nowrap"><b>実績</b>「デッキ」から図鑑に到達する ・ ログで報酬を受け取れる</div></div>
  </div>
  <div style="display:flex;flex-direction:column;gap:8px"><span style="{CAP}">市場のパック：基本編でもらったパックがあるときは、金色の「買って開ける」が「もらったパックを開ける」になる。なくなったら元に戻る</span>
    <div class="sh3" style="grid-template-columns:repeat(2,326px);margin-top:0">{pack_tile(0)}{pack_tile(1)}</div></div>
</main></section>'''
W4 = 1280
def around_page(h):
    return page('実績のまわり', W4, h, 'bg-exchange-pc.jpg', around_body, '#lobby{grid-template-columns:minmax(0,1fr)!important}#lobby::after{content:"";position:absolute;inset:0;background:rgba(14,14,18,.40);z-index:-1}')

# 高さを測ってから書く（スクロールしたところとまわりは、中身に合わせる）
H2 = int(sys.argv[1]) if len(sys.argv) > 1 else 1400
H4 = int(sys.argv[2]) if len(sys.argv) > 2 else 760
open(P + 'Ach-more.dc.html', 'w', encoding='utf-8').write(more_page(H2))
open(P + 'Ach-home.dc.html', 'w', encoding='utf-8').write(around_page(H4))

c = json.load(open(P + 'canvas.json', encoding='utf-8'))
y0 = c['boards']['Ach.dc.html']['y']
c['boards']['Ach.dc.html'] = {'x': 0, 'y': y0, 'w': W1, 'h': H1, 'title': '実績（PC）：ログ → 実績。受け取れるものがある枠が上、すべて受け取り済みの枠が下（それ以外はもとの順）'}
c['boards']['Ach-more.dc.html'] = {'x': 1360, 'y': y0, 'w': W2, 'h': H2, 'title': '実績（PC）：下へスクロールしたところ（いちばん下は、すべて受け取り済みの基本編）'}
c['boards']['Ach-phone.dc.html'] = {'x': 2500, 'y': y0, 'w': W3, 'h': H3, 'title': '実績（スマホ）：上から'}
c['boards']['Ach-phone2.dc.html'] = {'x': 2970, 'y': y0, 'w': W3, 'h': H3, 'title': '実績（スマホ）：いちばん下までスクロールしたところ'}
c['boards']['Ach-home.dc.html'] = {'x': 0, 'y': y0 + max(H1, H2) + 120, 'w': W4, 'h': H4, 'title': '実績のまわり：ホームの枠・お知らせ・市場のパック'}
for k in ['Ach.dc.html', 'Ach-more.dc.html', 'Ach-phone.dc.html', 'Ach-phone2.dc.html', 'Ach-home.dc.html']:
    if k not in c['order']: c['order'].append(k)
c['notes']['tAch'] = {'x': 0, 'y': y0 - 300, 'text': '実績の作り直し（ユーザーの案）：初心者ミッション基本編・卒業編、ノーマル実績、チャレンジ実績、リピートミッション。今の一覧・ボタン・タイルの形のまま、ボタンを押して報酬を受け取る', 'kind': 'title1', 'maxW': 3360}
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0, 'ready', READY, 'done', DONE, '/', TOTAL)
