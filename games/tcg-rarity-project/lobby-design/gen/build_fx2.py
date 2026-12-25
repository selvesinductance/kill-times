# 演出の候補 2「変なレア」を試すボード（キャンバス「出したときの演出の候補」。2026-12-20）。絵は render_fx2.py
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
    if wide:  # くらべる2枚を、ふつうの大きさで並べる（2列ぶん）
        pic = '<div style="display: flex; gap: 56px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 8px"><img src="./fx2-{k}.png" alt="{a}" width="250" height="350" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 2">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if len(imgs) == 1:
        pic = f'<img src="./fx2-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx2-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
cells = [
  ('枠の色が微妙に違うレア', '下の黒い帯（相場の帯）の色だけ、ほかのカードとほんの少し違う（#1B1B1F → #2A2632）', [('wakuNormal', 'ふつうなら'), ('waku', 'このカード')], True),
  ('マークが小さすぎて見えないレア', 'まん中の大きな略号が、米粒ほどの大きさ', [('mark', 'マークが小さすぎて見えないレア')]),
  ('誰も見たことがないレア', 'いつも裏向きで、表はだれも見られない', [('nobody', '誰も見たことがないレア')]),
  ('読めないレア', '名前がにじんで読めない', [('yomenai', '読めないレア')]),
  ('名前だけ知ってるレア', 'まん中の大きな略号（このゲームのカードの絵）がなく、名前だけ', [('namaedake', '名前だけ知ってるレア')]),
  ('光ってるだけのコモン', '見た目はふつうで、全体に光が走っているだけ', [('hikaru', '光ってるだけのコモン')]),
  ('404 Rarity Not Found', 'カードの面が、見つからないときのページ', [('p404', '404 Rarity Not Found')]),
  ('NaNレア', '下の帯の順位と価値が「NaN」', [('nan', 'NaNレア')]),
  ('nullレア', '下の帯の順位と価値が「null」', [('nul', 'nullレア')]),
  ('undefinedレア', '下の帯の順位と価値が「undefined」', [('udf', 'undefinedレア')]),
]
grid = ''.join(cell(*c) for c in cells)
H = 1640
html = HEAD('演出の候補 2：変なレア') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 2：変なレア</b>
    <p style="margin: 6px 0 0; font-size: 16px">名前がそのまま見た目の指示になっているもの。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX2.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['Main.dc.html']
y0 = c['boards']['FX2.dc.html']['y'] if 'FX2.dc.html' in c['boards'] else m['y'] + m['h'] + 120
c['boards']['FX2.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': H, 'title': '演出の候補 2：変なレア'}
if 'FX2.dc.html' not in c['order']: c['order'].append('FX2.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
