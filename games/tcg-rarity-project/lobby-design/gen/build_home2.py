# ホームの考え直し（2026-12-19）：PCは「対戦する」の枠を下に横幅いっぱい、上は左に実績・右にローテーション（速報→デッキの値動き→市場の5枚）。
# スマホはデッキの絵をしまった状態が最初で、上から実績・ローテーション。ボード Home2 / Home2-phone / Home2-rotate を作る
import json
P = '/home/claude/lobby-design/project/'
GEAR = open('/home/claude/lobby-design/gen/gear_path.txt').read().strip()
EYE = 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z'
NEWS = 'M4 5h12v14H6.5A2.5 2.5 0 0 1 4 16.5V5zM16 9h3.5v8a2 2 0 0 1-2 2H16M7 9h6M7 12h6M7 15h4'
TARGET = 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2z'
WHITE = 'background: rgba(255,255,255,.86); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: 0 8px 24px rgba(0,0,0,.14); border-radius: 12px'
DARK = 'background: rgba(27,27,31,.80); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: 0 8px 24px rgba(0,0,0,.14); color: #FFFFFF; border-radius: 12px'
ICONS = {'home': 'M4 11l8-7 8 7v9H4v-9z', 'log': 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z', 'market': 'M4 18l5-6 4 3 7-9', 'deck': 'M8 3h11v15H8zM5 7v14h11', 'shop': 'M5 8h14l-1 12H6L5 8zM9 8V6a3 3 0 0 1 6 0v2'}

HEAD = lambda title: f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;font-family:"Noto Sans JP",system-ui,sans-serif;font-variant-numeric:tabular-nums}}
button{{font:inherit;cursor:pointer}}
a{{color:#7A4A00}}a:hover{{color:#1B1B1F}}
</style>
</helmet>
'''
def TAIL(w, h, data):
    return f'''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {json.dumps(data, ensure_ascii=False)};
  }}
}}
</script>
</body>
</html>
'''
svg = lambda d, s=20, color='currentColor', w=2: f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex: none"><path d="{d}"></path></svg>'

# ---- 中身の例（試作の見た目にそろえる） ----
news_html = f'''<div style="display: flex; align-items: center; gap: 6px; font-size: 14px; border-radius: 12px; padding: 8px 10px; background: #1B1B1F; color: #FFFFFF">{svg(EYE, 18, '#FFC857')}<b style="color: #FFC857; flex: none">関係者筋</b><span style="min-width: 0">次の大引けで、元素系が暴落する</span></div>
          <div style="font-size: 14px; border-radius: 12px; padding: 8px 10px; background: rgba(244,243,239,.9); display: flex; flex-direction: column; gap: 2px"><b>「金属系に買い集中か」</b><span style="display: flex; align-items: center; gap: 4px; font-size: 12px; color: #66666E">— {svg(NEWS, 15)}日刊レアリティ</span></div>
          <div style="font-size: 14px; border-radius: 12px; padding: 8px 10px; background: #FBE3E0"><b style="color: #178A4E; margin-right: 6px">速報</b>急騰：「ハラショー」「毛」</div>
          <div style="font-size: 14px; border-radius: 12px; padding: 8px 10px; background: rgba(244,243,239,.9)"><b style="color: #C73A3A; margin-right: 6px">速報</b>「ピンクダイヤモンド」がバブル崩壊</div>'''
news_more = f'''
          <div style="font-size: 14px; border-radius: 12px; padding: 8px 10px; background: rgba(244,243,239,.9); display: flex; flex-direction: column; gap: 2px"><b>『オガネソン』に大口の売りか</b><span style="display: flex; align-items: center; gap: 4px; font-size: 12px; color: #66666E">— {svg(NEWS, 15)}多すぎ速報</span></div>
          <div style="font-size: 14px; border-radius: 12px; padding: 8px 10px; background: #FBE3E0"><b style="color: #178A4E; margin-right: 6px">速報</b>急騰：「お茶の水女子大学」</div>'''
movers_more = [('Og', 'オガネソン', '#6A5ACD', 207, 12), ('CLE', 'クリア', '#A9B7C0', 489, -3), ('OCU', 'お茶の水女子大学', '#8A3B9A', 323, 27), ('SEK', '世界遺産', '#2F6F8F', 905, -8)]
movers = [('KHS', 'ハラショー', '#7E57C2', 664, 140), ('TCG', 'TCG、でもレアリティが多すぎる', '#FF69B4', 74, 33), ('Yi', 'ヨビ', '#34495E', 82, 30), ('1E-3', '毛', '#34495E', 711, -17)]
HOT = {'TCG', 'OCU'}  # 過熱度75以上の例（順位の左に火。v2.65）
FIRE = '<svg width="13" height="16" viewBox="1.6 .3 10.8 14.6" role="img" aria-label="過熱度75以上" style="flex: none"><path d="M7 1c.5 2.8 4.5 4.6 4.5 8.6A4.5 4.5 0 0 1 2.5 9.6c0-1.8 1-3 2-3.8.2 1.4.9 2.2 1.8 2.5C6.6 6.4 6.2 3.6 7 1z" fill="#FF7043" stroke="#D84315" stroke-width="1.3" stroke-linejoin="round"/></svg>'
mover_row = lambda ab, nm, c, rk, d: f'''          <div style="display: flex; align-items: center; gap: 10px; padding: 9px 0; border-bottom: 1px solid #E4E2DC; font-size: 14px"><span style="width: 6px; height: 22px; border-radius: 3px; background: {c}; flex: none"></span><b style="width: 44px">{ab}</b><span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{nm}</span><b style="display: inline-flex; align-items: center; gap: 6px; white-space: nowrap">{FIRE if ab in HOT else ''}{rk}位</b><b style="width: 48px; text-align: right; color: {'#178A4E' if d > 0 else '#C73A3A'}">{'▲' if d > 0 else '▼'}{abs(d)}</b></div>''' 
movers_html = '\n'.join(mover_row(*m) for m in movers)
movers_tall = '\n'.join(mover_row(*m) for m in movers + movers_more)
shop = [('THD', '#FFD300', '3,584'), ('ENFJ', '#C49A6C', '5,782'), ('KSK', '#7E57C2', '3,185'), ('CLE', '#A9B7C0', '4,714'), ('EX', '#F4C430', '5,337')]
def shop_html(cw=62):
    ch = round(cw * 1.4)
    return '\n'.join(f'''          <div style="display: flex; flex-direction: column; align-items: center; gap: 6px"><div style="width: {cw}px; height: {ch}px; background: #FFFFFF; border: 1px solid #DEDCD5; border-radius: 5px; display: flex; flex-direction: column; overflow: hidden"><div style="height: 5px; background: {c}"></div><div style="flex: 1; display: grid; place-items: center; font-size: {round(cw * .24)}px; font-weight: 900; color: {c}; -webkit-text-stroke: .6px #8A8A90">{ab}</div></div><b style="font-size: 14px">{v}</b></div>''' for ab, c, v in shop)
def shop_grid():
    return '\n'.join(f'''          <div style="display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0"><div style="width: 100%; aspect-ratio: 5 / 7; box-sizing: border-box; background: #FFFFFF; border: 1px solid #DEDCD5; border-radius: 6px; display: flex; flex-direction: column; overflow: hidden"><div style="height: 6px; background: {c}"></div><div style="flex: 1; display: grid; place-items: center; font-size: 20px; font-weight: 900; color: {c}; -webkit-text-stroke: .6px #8A8A90">{ab}</div></div><b style="font-size: 14px">{v}</b></div>''' for ab, c, v in shop) + f'''
          <div style="display: flex; flex-direction: column; align-items: center; gap: 6px; min-width: 0"><div aria-label="インサイダー情報" style="width: 100%; aspect-ratio: 5 / 7; box-sizing: border-box; background: #1B1B1F; border-radius: 6px; display: grid; place-items: center">{svg(EYE, 40, '#FFC857')}</div><b style="font-size: 14px">5,200</b></div>'''
ITEMS = [('速報', '相場へ'), ('デッキの値動き', 'デッキへ'), ('市場の5枚', '市場へ')]
def rot_tile(active=0, h=262, phone=False, label=None, size='', fill=False):
    """ローテーションの枠：上に3つの名前（今の1つに下線と、次へ切り替わるまでの細い線）、中身の高さは固定（切り替わっても枠が動かない）"""
    tabs = ''.join(f'''<button role="tab" aria-selected="{'true' if i == active else 'false'}" style="border: 0; background: none; padding: 0 0 6px; font-size: {'14' if phone else '16'}px; font-weight: {'900' if i == active else '700'}; color: {'#1B1B1F' if i == active else '#66666E'}; position: relative; white-space: nowrap{'; min-width: 0' if fill else ''}"{f' title="{t}"' if fill else ''}>{f'<span style="display: block; overflow: hidden; text-overflow: ellipsis">{t}</span>' if fill else t}<span aria-hidden="true" style="position: absolute; left: 0; right: 0; bottom: 0; height: 3px; border-radius: 2px; background: {'#E4E2DC' if i == active else 'transparent'}; overflow: hidden"><span style="display: block; width: {'40%' if i == active else '0'}; height: 100%; background: #7A4A00"></span></span></button>''' for i, (t, _) in enumerate(ITEMS))
    body = [f'''<div style="display: flex; flex-direction: column; gap: 6px">
          {news_html + news_more if fill else news_html if not phone else news_html.rsplit(chr(10), 1)[0]}
        </div>''', f'''<div style="display: grid; grid-template-columns: minmax(0, 1fr)">
{movers_tall if fill else movers_html if not phone else chr(10).join(movers_html.split(chr(10))[:3])}
        </div>''', f'''<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px 10px; padding-top: 6px">
{shop_grid()}
        </div>''' if fill else f'''<div style="display: flex; gap: 6px; justify-content: space-between; padding-top: 6px">
{shop_html(54 if phone else 66)}
        </div>'''][active]
    return f'''<section aria-label="{label or '速報・デッキの値動き・市場の5枚（自動で切り替わる）'}" style="{WHITE}; padding: {'12px 16px 14px' if phone else '16px 20px 20px'}; display: flex; flex-direction: column; gap: 10px; min-width: 0; box-sizing: border-box{size}">
      <div style="display: flex; align-items: flex-start; gap: {'14' if phone else '20'}px">
        <div role="tablist" aria-label="切り替え" style="{'flex: 1; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr))' if fill else 'display: flex; gap: ' + ('14' if phone else '20') + 'px'}; min-width: 0">{tabs}</div>
        {'' if fill else f'<a href="#" style="margin-left: auto; font-size: 14px; white-space: nowrap; padding-top: 2px">{ITEMS[active][1]}</a>'}
      </div>
      <div style="{'flex: 1; min-height: 0' if fill else f'height: {h}px'}; overflow: hidden">
        {body}
      </div>
      {f'<a href="#" style="align-self: flex-end; font-size: 14px; white-space: nowrap">{ITEMS[active][1]}</a>' if fill else ''}
    </section>'''
def ach_tile(phone=False, n_next=3, size='', narrow=False):
    goals = ['はじめて引き分ける', '自分で選んだレアリティを1位にする', '3対0で勝つ'][:n_next]
    rows = ''.join(f'''<div style="display: flex; gap: 10px; align-items: center; border-radius: 12px; padding: {'6px 8px' if narrow else '7px 10px' if phone else '9px 10px'}; background: rgba(244,243,239,.9); font-size: 14px; font-weight: 700; min-width: 0{'; gap: 8px; line-height: 1.35' if narrow else ''}">{svg(TARGET, 18 if narrow else 20, '#7A4A00')}<span style="{'min-width: 0' if narrow else 'overflow: hidden; text-overflow: ellipsis; white-space: nowrap'}">{g}</span></div>''' for g in goals)
    return f'''<section aria-label="実績" style="{WHITE}; padding: {'12px 16px 14px' if phone or narrow else '16px 20px 20px'}; display: flex; flex-direction: column; gap: {'6' if narrow else '8'}px; min-width: 0; box-sizing: border-box{size}">
      <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">実績</b><span style="font-size: 14px; color: #66666E"><b style="color: #1B1B1F; font-size: 16px">8</b> / 20</span><a href="#" style="margin-left: auto; font-size: 14px">すべて見る</a></div>
      <div aria-hidden="true" style="height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><div style="width: 40%; height: 100%; border-radius: 3px; background: #7A4A00"></div></div>
      <div style="font-size: 14px; font-weight: 700; color: #66666E; margin-top: 2px">次にねらう</div>
      {rows}
    </section>'''
deck = [('KJN', '#2E8B57', 31), ('THD', '#FFD300', 402), ('Yi', '#34495E', 82), ('PND', '#E75480', 118), ('KHS', '#7E57C2', 664), ('Og', '#6A5ACD', 207), ('CLE', '#A9B7C0', 489), ('OCU', '#8A3B9A', 323), ('SEK', '#2F6F8F', 905)]
FAN_CW = 56  # デッキの扇のカードの幅（ふつうのとき。v2.62で66から小さく）
FAN_DIV = 7.6  # 扇の全体の幅 ≒ カードの幅×FAN_DIV＋24（重なり・傾きを入れて）
def fan_html():
    """扇の大きさはすべてカードの幅 --cw から。--cw は ふつう FAN_CW、列が狭いときは列の幅に合わせて小さくなる（コンテナクエリの cqw）"""
    n = len(deck); cards = []
    u = lambda px: f'calc(var(--cw) * {px / 66:.4f})'  # 元の大きさ（幅66）のときの px を、今のカードの幅に合わせる
    for i, (ab, c, rk) in enumerate(deck):
        off = i - (n - 1) / 2
        cards.append(f'''<div style="position: relative; flex: none; width: var(--cw); height: {u(92)}; margin: 0 {u(-7)}; transform: rotate({off * 4:.1f}deg) translateY({u(off * off * 1.6)}); background: #FFFFFF; color: #1B1B1F; border-radius: 5px; box-shadow: 0 6px 14px rgba(0,0,0,.4); display: flex; flex-direction: column; overflow: hidden"><div style="height: 5px; background: {c}"></div><div style="flex: 1; display: grid; place-items: center; font-size: {u(17)}; font-weight: 900; color: {c}; -webkit-text-stroke: 1px #8A8A90">{ab}</div><div style="background: #1B1B1F; color: #FFFFFF; font-size: clamp(8px, calc(var(--cw) * .21), 10px); font-weight: 700; padding: 2px clamp(2px, calc(var(--cw) * .09), 5px); white-space: nowrap; overflow: hidden">{rk}位</div></div>''')
    k = 4; layers = []
    for i in range(k, -1, -1):
        sh = '0 0 0 .5px rgba(255,255,255,.35), 0 6px 14px rgba(0,0,0,.4)' if i == 0 else '0 0 0 .5px rgba(255,255,255,.35)'
        layers.append(f'<div style="position: absolute; left: {i * 1.5:.1f}px; top: {u(24 - i * 2)}; width: var(--cw); height: {u(92)}; border-radius: 4px; background: #1B1B1F url(\'./card-back.png\') center / 100% 100% no-repeat; box-shadow: {sh}"></div>')
    return f'''<div style="--cw: min({FAN_CW}px, calc((100cqw - 24px) / {FAN_DIV})); position: relative; display: flex; padding: {u(64)} 12px 4px">
          <div aria-hidden="true" style="position: absolute; left: 50%; top: 0; margin-left: {u(-33)}; width: {u(84)}; height: {u(116)}">{''.join(layers)}</div>
          <span style="position: absolute; left: calc(50% + {u(58)}); top: {u(18)}; z-index: 2; white-space: nowrap; background: #F4F3EF; color: #1B1B1F; border-radius: 12px; padding: 2px 10px; font-size: 14px; font-weight: 700; box-shadow: 0 2px 8px rgba(0,0,0,.3)">ほか28枚</span>
          {''.join(cards)}
        </div>'''

# ---- PC ----
side = ''.join(f'''<button aria-current="{'page' if k == 'home' else 'false'}" style="height: 48px; border: 0; border-radius: 12px; padding: 0 12px; display: flex; align-items: center; gap: 12px; font-size: 16px; font-weight: 700; background: {'rgba(255,255,255,.16)' if k == 'home' else 'transparent'}; color: #FFFFFF; text-align: left">{svg(ICONS[k] if k in ICONS else GEAR, 22)}{l}</button>''' for k, l in [('home', 'ホーム'), ('log', 'ログ'), ('market', '相場'), ('deck', 'デッキ'), ('shop', '市場'), ('gear', '設定')])
pc = HEAD('ホーム（考え直し・PC）') + f'''<div style="min-height: 780px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
  <nav aria-label="ロビーの画面" style="flex: 1 1 200px; max-width: 220px; background: rgba(27,27,31,.80); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); color: #FFFFFF; padding: 20px 14px; display: flex; flex-direction: column; gap: 6px; box-sizing: border-box">
    <b style="font-size: 16px; font-weight: 900; padding: 0 10px 14px">レアリティ取引所</b>
    {side}
    <div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px; padding: 14px 10px 0; border-top: 1px solid rgba(255,255,255,.16)">
      <div><div style="font-size: 14px; color: #C9C9CE">所持金</div><div style="font-size: 24px; font-weight: 700">10,900</div></div>
      <div><div style="font-size: 14px; color: #C9C9CE">評価額</div><div style="font-size: 24px; font-weight: 700">251,372 <span style="font-size: 14px; color: #7FD6A4">▲3,210</span></div></div>
      <div><div style="font-size: 14px; color: #C9C9CE">理想との一致度</div><div style="font-size: 24px; font-weight: 700">34% <span style="font-size: 14px; color: #7FD6A4">▲2</span></div></div>
      <div style="font-size: 14px; color: #C9C9CE">対戦 12回</div>
    </div>
  </nav>

  <main style="flex: 999 1 640px; min-width: 0; min-height: 780px; box-sizing: border-box; padding: 24px; display: flex; flex-direction: column; gap: 16px">
    <div style="flex: 1 1 auto; display: flex; justify-content: space-between; align-items: flex-start; gap: 16px">
    {ach_tile(size='; flex: 0 0 20vw; height: 256px', narrow=True)}
    {rot_tile(0, size='; flex: 0 0 30vw; min-width: 376px; align-self: stretch', fill=True)}
    </div>

    <section aria-label="次の対戦" style="{DARK}; padding: 20px 28px; display: grid; grid-template-columns: 200px 280px minmax(0, 1fr); align-items: center; gap: 24px">
      <div style="display: flex; flex-direction: column; align-items: center; gap: 6px; text-align: center">
        <div style="font-size: 14px; color: #C9C9CE">次の相手</div>
        <div style="width: 64px; height: 64px; border-radius: 12px; background: #FFC857; color: #1B1B1F; display: grid; place-items: center; font-size: 34px; font-weight: 900">E</div>
        <div style="font-size: 24px; font-weight: 900">ENTP山口</div>
        <div style="font-size: 14px; color: #C9C9CE">MBTI好き ・ 資産 231,700</div>
      </div>
      <button style="width: 100%; height: 72px; border: 0; border-radius: 12px; background: #FFC857; color: #1B1B1F; font-size: 24px; font-weight: 900">対戦する</button>
      <div style="display: flex; flex-direction: column; align-items: center; gap: 10px; min-width: 0; container-type: inline-size">
        {fan_html()}
        <div style="font-size: 14px; color: #C9C9CE; text-align: center">あなたのデッキ <b style="color: #FFFFFF; font-size: 16px">37枚</b> ・ 価値の合計 <b style="color: #FFFFFF; font-size: 16px">224,310</b></div>
      </div>
    </section>
  </main>
</div>
''' + TAIL(1280, 780, {})
open(P + 'Home2.dc.html', 'w', encoding='utf-8').write(pc)

# ---- スマホ（デッキの絵をしまった状態が最初） ----
def navbtn(k, l):
    home = k == 'home'
    return f'''<button aria-current="{'page' if home else 'false'}" style="height: {68 if home else 56}px; margin-top: {-14 if home else 0}px; border: 0; border-radius: 12px; background: {'#1B1B1F' if home else 'transparent'}; color: {'#FFFFFF' if home else '#1B1B1F'}; box-shadow: {'0 6px 16px rgba(0,0,0,.25)' if home else 'none'}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; font-size: 14px; font-weight: {900 if home else 700}">{svg(ICONS[k], 26 if home else 22)}{l}</button>'''
ph = HEAD('ホーム（考え直し・スマホ）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: #1B1B1F; display: flex; flex-direction: column; overflow: hidden; background: #C9C3B8 url('./bg-exchange-phone.jpg') center / cover no-repeat">
  <div style="display: flex; gap: 8px; margin: 12px 12px 0">
    <header style="flex: 1; min-width: 0; min-height: 84px; box-sizing: border-box; display: grid; grid-template-columns: auto auto; justify-content: space-between; align-items: center; column-gap: 8px; padding: 6px 12px; {WHITE}">
      <div style="min-width: 0"><div style="font-size: 14px; color: #66666E; white-space: nowrap">評価額 <b style="color: #178A4E">▲3,210</b></div><div style="font-size: 24px; font-weight: 900; line-height: 1.25">251,372</div></div>
      <div style="text-align: right"><div style="font-size: 14px; color: #66666E">所持金</div><div style="font-size: 24px; font-weight: 900; line-height: 1.25">10,900</div></div>
      <div title="理想の並びとの一致度" style="grid-column: 1 / -1; display: flex; align-items: center; gap: 8px; margin-top: 2px; line-height: 1.4; font-size: 14px; color: #66666E; white-space: nowrap">一致度<span aria-hidden="true" style="flex: 1; height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><span style="display: block; width: 34%; height: 100%; border-radius: 3px; background: #7A4A00"></span></span><b style="color: #1B1B1F">34%</b></div>
    </header>
    <button aria-label="設定" style="width: 84px; flex: none; border: 0; {WHITE}; color: #1B1B1F; display: grid; place-items: center">{svg(GEAR, 28)}</button>
  </div>

  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    {ach_tile(True, 1)}
    {rot_tile(0, 150, True)}
  </div>

  <div style="padding: 4px 12px 30px">
    <section aria-label="次の対戦" style="{DARK}; padding: 16px; display: flex; flex-direction: column; gap: 12px">
      <div role="button" aria-label="上にひっぱるとデッキの絵を出す" style="align-self: center; width: 120px; height: 20px; margin: -10px 0 -10px; display: grid; place-items: center; cursor: grab"><span style="width: 44px; height: 5px; border-radius: 3px; background: rgba(255,255,255,.45)"></span></div>
      <div style="display: flex; align-items: center; gap: 12px">
        <div style="width: 48px; height: 48px; border-radius: 12px; background: #FFC857; color: #1B1B1F; display: grid; place-items: center; font-size: 24px; font-weight: 900; flex: none">E</div>
        <div><div style="font-size: 14px; color: #C9C9CE">次の相手</div><div style="font-size: 16px; font-weight: 900">ENTP山口 <span style="font-size: 14px; font-weight: 400; color: #C9C9CE">MBTI好き ・ 資産 231,700</span></div></div>
      </div>
      <div style="text-align: center; font-size: 14px; color: #C9C9CE">あなたのデッキ <b style="color: #FFFFFF; font-size: 16px">37枚</b> ・ 価値の合計 <b style="color: #FFFFFF; font-size: 16px">224,310</b></div>
      <button style="height: 60px; border: 0; border-radius: 12px; background: #FFC857; color: #1B1B1F; font-size: 24px; font-weight: 900">対戦する</button>
    </section>
  </div>
  <nav aria-label="ロビーの画面" style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 4px; align-items: end; background: rgba(255,255,255,.90); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); padding: 6px 8px 18px">
    {''.join(navbtn(k, l) for k, l in [('log', 'ログ'), ('market', '相場'), ('home', 'ホーム'), ('deck', 'デッキ'), ('shop', '市場')])}
  </nav>
</div>
''' + TAIL(390, 844, {})
open(P + 'Home2-phone.dc.html', 'w', encoding='utf-8').write(ph)

# ---- ローテーションの3つの中身 ----
steps = ''.join(f'''<div style="display: flex; flex-direction: column; gap: 12px; min-width: 0">
      <b style="font-size: 16px; color: #FFFFFF; text-shadow: 0 1px 6px rgba(0,0,0,.6)">{i + 1}. {t}{' → 2へ' if i == 0 else ' → 3へ' if i == 1 else ' → 1に戻る'}</b>
      {rot_tile(i, label=t, size='; height: 482px', fill=True)}
    </div>''' for i, (t, _) in enumerate(ITEMS))
rot = HEAD('ローテーションの3つの中身') + f'''<div style="min-height: 668px; box-sizing: border-box; padding: 32px; background: linear-gradient(rgba(14,14,18,.45), rgba(14,14,18,.45)), #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat; color: #1B1B1F; display: flex; flex-direction: column; gap: 20px">
  <div style="color: #FFFFFF; text-shadow: 0 1px 6px rgba(0,0,0,.6)"><b style="font-size: 24px; font-weight: 900">右上の枠は、速報 → デッキの値動き → 市場の5枚 と自動で切り替わる</b>
    <p style="margin: 6px 0 0; font-size: 16px">上の名前を押すとその中身に移る。今の名前の下の細い線が伸びきると次へ。中身の高さは同じなので、切り替わっても枠の大きさは変わらない</p></div>
  <div style="display: grid; grid-template-columns: repeat(3, 384px); gap: 24px; align-items: start">
    {steps}
  </div>
</div>
''' + TAIL(1264, 668, {})
open(P + 'Home2-rotate.dc.html', 'w', encoding='utf-8').write(rot)

c = json.load(open(P + 'canvas.json', encoding='utf-8'))
y0 = c['boards']['Home2.dc.html']['y'] if 'Home2.dc.html' in c['boards'] else max(v['y'] + v['h'] for v in c['boards'].values()) + 420
c['boards']['Home2.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': 780, 'title': 'ホーム考え直し（PC）：対戦するは下に横幅いっぱい、上は実績とローテーション', 'expand': 'fill'}
c['boards']['Home2-phone.dc.html'] = {'x': 1360, 'y': y0, 'w': 390, 'h': 844, 'title': 'ホーム考え直し（スマホ）：デッキの絵はしまった状態が最初'}
c['boards']['Home2-rotate.dc.html'] = {'x': 1830, 'y': y0, 'w': 1264, 'h': 668, 'title': 'ローテーションの3つの中身'}
for k in ['Home2.dc.html', 'Home2-phone.dc.html', 'Home2-rotate.dc.html']:
    if k not in c['order']: c['order'].append(k)
c['notes']['tHome2'] = {'x': 0, 'y': y0 - 300, 'text': 'ホームの考え直し：PCは「対戦する」の枠を下に横幅いっぱい、上は左に実績・右に速報／デッキの値動き／市場の5枚のローテーション。スマホは絵をしまった状態が最初で、上から実績・ローテーション', 'kind': 'title1', 'maxW': 3470}
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
