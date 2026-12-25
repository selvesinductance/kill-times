# 演出の候補 4「状態」を試すボード（キャンバス「出したときの演出の候補」。2026-12-20）。絵は render_fx4.py
import json
P = '/home/claude/fx-canvas/project/'
src = open('/home/claude/lobby-design/gen/build_home2.py', encoding='utf-8').read()
ns = {}; exec(src[src.index('HEAD = lambda'):src.index('def TAIL')], ns)  # ボードの頭の部分は build_home2.py と同じ
HEAD = ns['HEAD']
def TAIL(w, h):
    return f'''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {{}};
  }}
}}
</script>
</body>
</html>
'''
CARD = 'display: block; filter: drop-shadow(0 10px 18px rgba(0,0,0,.28))'
def cell(name, desc, imgs, wide=False):
    if wide == 'kikaku':
        k, alt = imgs[0]
        pic = f'<div style="position: relative; width: 250px; height: 350px"><div style="position: absolute; inset: 0; border: 2px dashed #8A8A90; border-radius: 14px; box-sizing: border-box"></div><img src="./fx4-{k}.png" alt="{alt}" width="250" height="300" style="position: absolute; left: 0; top: 0; {CARD}"></div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if wide:  # くらべる2枚を、ふつうの大きさで並べる（2列ぶん）
        pic = '<div style="display: flex; gap: 56px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 8px"><img src="./fx4-{k}.png" alt="{a}" width="250" height="350" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 2">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if len(imgs) == 1:
        pic = f'<img src="./fx4-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx4-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
cells = [
  ('ジェムミント', '完璧よりさらに上。全体につやが走り、きらきらが光っている', [('gem', 'ジェムミント')]),
  ('ミント', '新品そのまま。つやが少し走っている', [('mint', 'ミント')]),
  ('ニアミント', 'ほぼ新品。右上の角に、よく見ないとわからない小さな白い欠けが1つ', [('nm', 'ニアミント')]),
  ('エクセレント', '4つの角が少し白くすれて、細い傷が1本', [('ex', 'エクセレント')]),
  ('ベリーグッド', '角とふちが白くすれて、傷が数本。左下の角に小さな折れ目', [('vg', 'ベリーグッド')]),
  ('グッド', '全体が少し黄ばみ、横に折れ目。ふちのすれと傷が多い', [('good', 'グッド')]),
  ('フェア', 'かなり黄ばみ、折れ目が2本、コーヒーのしみ。右上の角が折れて、左のふちが破れている', [('fair', 'フェア')]),
  ('セピア', '古い写真のように、全体がセピア色。まわりが暗く、細かい粒が見える', [('sepia', 'セピア')]),
  ('訳あり', '没。黄色いシールをやめて、ふつうの見た目に戻した', [('normal-wake', '訳あり')]),
  ('B級品', '没。色むら・二重の略号・はんこをやめて、ふつうの見た目に戻した', [('normal-bkyu', 'B級品')]),
  ('アウトレット', '没。値札をやめて、ふつうの見た目に戻した', [('normal-outlet', 'アウトレット')]),
  ('規格外（おまけ）', '候補のリストにはなかったが、同じ仲間なので足した。縦がふつうより短い（350 → 300）。点線はふつうの大きさ', [('kikaku', '規格外')], 'kikaku'),
]
grid = ''.join(cell(*c) for c in cells)
H = 1636
html = HEAD('演出の候補 4：状態') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 4：状態</b>
    <p style="margin: 6px 0 0; font-size: 16px">カードの状態（いたみ具合や売られ方）を、そのままカードの見た目にしたもの。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX4.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['FX3.dc.html']
y0 = c['boards']['FX4.dc.html']['y'] if 'FX4.dc.html' in c['boards'] else m['y'] + m['h'] + 120
c['boards']['FX4.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': H, 'title': '演出の候補 4：状態'}
if 'FX4.dc.html' not in c['order']: c['order'].append('FX4.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
