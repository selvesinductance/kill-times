# パックの絵の案（A〜D）を並べたボード Pack.dc.html を作る。絵は battle の __dbg.packArt で書き出した PNG（600×960）
import json
P = '/home/claude/lobby-design/project/'
packs = [
  ('A', 'A 扇', '上に大きなロゴ、まん中に5枚のカードの扇、うしろから光が広がる。いちばん「パック」らしい形'),
  ('B', 'B 大きな1枚', 'ゴッドレアを大きく斜めに出し、金色に光らせる。ロゴは下、丸い「10枚入り」のシール'),
  ('C', 'C 略号の雨', '1,111種類の略号を地いっぱいに散らして「多すぎる」を見せる。黒い札のロゴと大きな「1,111」'),
  ('D', 'D 黒い帯', '左の黒い帯に縦書きのロゴ（カードの裏と同じ模様）、右に重なった3枚のカード'),
]
cols = []
for v, title, desc in packs:
    cols.append(f'''  <section style="width: 360px; display: flex; flex-direction: column; align-items: center; gap: 14px">
    <b style="font-size: 24px; font-weight: 900; color: #FFFFFF; align-self: flex-start">{title}</b>
    <p style="margin: 0; font-size: 15px; line-height: 1.6; color: #E8E8EC; min-height: 72px; align-self: stretch">{desc}</p>
    <img src="./pack-{v}.png" alt="パックの案{v}" width="300" height="480" style="display: block; filter: drop-shadow(0 14px 22px rgba(0,0,0,.45))">
    <div style="align-self: stretch; background: rgba(255,255,255,.86); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-radius: 16px; padding: 14px 16px; display: flex; flex-direction: column; gap: 8px; color: #1B1B1F">
      <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">パック</b><span style="font-size: 13px; color: #66666E">10枚入り ・ 市場の欄での大きさ</span></div>
      <div style="display: flex; gap: 14px; align-items: center">
        <img src="./pack-{v}.png" alt="" width="86" height="138" style="display: block; flex: none; filter: drop-shadow(0 6px 10px rgba(0,0,0,.28))">
        <span style="font-size: 14px; line-height: 1.5">どのカードも同じ出やすさ。持っているカードが出たら、価値の1割のお金に変わる。</span>
      </div>
      <div><b style="font-size: 24px; font-weight: 900">20,000</b> <span style="font-size: 13px; color: #66666E">1枚あたり 2,000</span></div>
      <div style="height: 44px; border-radius: 12px; background: #FFC857; display: grid; place-items: center; font-weight: 700">買って開ける</div>
    </div>
  </section>''')
html = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>パックの絵の案</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;font-family:"Noto Sans JP",system-ui,sans-serif;font-variant-numeric:tabular-nums}}
</style>
</helmet>
<div style="min-height: 1080px; box-sizing: border-box; padding: 40px 40px 44px; background: linear-gradient(rgba(14,14,18,.62), rgba(14,14,18,.62)), #3A3B40 url('./bg-exchange-pc.jpg') center / cover no-repeat; display: flex; flex-direction: column; gap: 26px">
  <div style="color: #FFFFFF"><b style="font-size: 28px; font-weight: 900">パックの絵（王道の銀の袋）の案</b>
    <p style="margin: 8px 0 0; font-size: 16px; color: #E8E8EC">どれも上下はギザギザの封、上の帯に「ここから開ける」と破る線。虹色の光はマウスに合わせて動く（ここでは1つの角度で止めている）。中のカードは裏の価値と順位を隠した絵</p></div>
  <div style="display: flex; gap: 40px; align-items: flex-start">
{chr(10).join(cols)}
  </div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1640,"height":1080}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
open(P + 'Pack.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
c['boards']['Pack.dc.html'] = {'x': 0, 'y': 16510, 'w': 1640, 'h': 1080, 'title': 'パックの絵の案（A〜D）'}
if 'Pack.dc.html' not in c['order']: c['order'].append('Pack.dc.html')
c['notes']['tPack'] = {'x': 0, 'y': 16210, 'text': 'パック：王道の銀の袋。絵の案を4つ（A 扇 / B 大きな1枚 / C 略号の雨 / D 黒い帯）。市場の欄では小さく出る', 'kind': 'title1', 'maxW': 2220}
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok')

# E：ユーザーの指定（略号の雨＋カードの裏の扇、タイトルなし、「10枚入り」は四角い札）。v2.28
e_html = html.split('<div style="min-height')[0] + f'''<div style="min-height: 1080px; box-sizing: border-box; padding: 40px 40px 44px; background: linear-gradient(rgba(14,14,18,.62), rgba(14,14,18,.62)), #3A3B40 url('./bg-exchange-pc.jpg') center / cover no-repeat; display: flex; flex-direction: column; gap: 26px">
  <div style="color: #FFFFFF"><b style="font-size: 28px; font-weight: 900">E 略号の雨＋裏の扇</b>
    <p style="margin: 8px 0 0; font-size: 16px; color: #E8E8EC; line-height: 1.6">C の略号の雨に、カードの裏を扇に重ねる。タイトルは袋にもカードの裏にも入れない。「10枚入り」は四角い札。値段はボタンのすぐ上</p></div>
''' + cols[0].replace("A 扇", "E").replace("pack-A", "pack-E").replace("パックの案A", "パックの案E").replace(
  '上に大きなロゴ、まん中に5枚のカードの扇、うしろから光が広がる。いちばん「パック」らしい形',
  '1,111種類の略号を地いっぱいに散らし、まん中に5枚のカードの裏（タイトルの札なし）を扇に重ねる。うしろはやわらかく光らせて、扇を浮かせる').replace('<b style="font-size: 24px; font-weight: 900; color: #FFFFFF; align-self: flex-start">E</b>\n', '') + '''
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":440,"height":1080}}'>
class Component extends DCLogic {
  renderVals() { return {}; }
}
</script>
</body>
</html>
'''
open(P + 'Pack-E.dc.html', 'w', encoding='utf-8').write(e_html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
c['boards']['Pack-E.dc.html'] = {'x': 1720, 'y': 16510, 'w': 440, 'h': 1080, 'title': 'パック E 略号の雨＋裏の扇（試作に入れた案）'}
if 'Pack-E.dc.html' not in c['order']: c['order'].append('Pack-E.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('E ok')
