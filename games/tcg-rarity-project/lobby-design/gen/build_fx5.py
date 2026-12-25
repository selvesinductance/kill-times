# 演出の候補 5「押されている・付いている」を試すボード（キャンバス「出したときの演出の候補」。2026-12-20）。絵は render_fx5.py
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
    if wide == 'belts':  # 10枚を小さく1列に（4列ぶん）
        pic = '<div style="display: flex; gap: 8px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx5-{k}.png" alt="{a}" width="108" height="151" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 4">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if wide:  # くらべる2枚を、ふつうの大きさで並べる（2列ぶん）
        pic = '<div style="display: flex; gap: 56px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 8px"><img src="./fx5-{k}.png" alt="{a}" width="250" height="350" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 2">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if len(imgs) == 1:
        pic = f'<img src="./fx5-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx5-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
BELTS = [('b_shiro', '白帯'), ('b_ki', '黄帯'), ('b_daidai', '橙帯'), ('b_midori', '緑帯'), ('b_ao', '青帯'), ('b_murasaki', '紫帯'), ('b_cha', '茶帯'), ('b_kuro', '黒帯'), ('b_kohaku', '紅白帯'), ('b_beni', '紅帯')]
cells = [
  ('はなまる', '右下に、赤ペンで描いたはなまる', [('hanamaru', 'はなまる')]),
  ('たいへんよくできました', '右下に、先生のはんこ（赤、花の形のふち）', [('taihen', 'たいへんよくできました')]),
  ('よくできました', '右下に、先生のはんこ（朱色、丸）', [('yoku', 'よくできました')]),
  ('がんばりました', '右下に、先生のはんこ（青、四角）', [('ganbari', 'がんばりました')]),
  ('もうすこし', '右下に、先生のはんこ（緑、だ円）', [('mousukoshi', 'もうすこし')]),
  ('100点', '右下に、テストの赤ペンの「100」と2本の下線', [('p100', '100点')]),
  ('満点', '右下に、赤ペンの「満点」を丸でかこんである', [('manten', '満点')]),
  ('刻印入り', '下のほうに、へこんだ文字「SINCE 2026」と枠が彫ってある', [('kokuin', '刻印入り')]),
  ('金メダル', '右下に、リボンのついた金メダル（1）', [('gold', '金メダル')]),
  ('銀メダル', '右下に、リボンのついた銀メダル（2）', [('silver', '銀メダル')]),
  ('銅メダル', '右下に、リボンのついた銅メダル（3）', [('bronze', '銅メダル')]),
  ('シリアルナンバー入り', '右下に、金の箔で「No.1000」（分母なし）', [('serial', 'シリアルナンバー入り')]),
  ('帯（10色）', '武道の帯が、カードの下のほうに巻いて、まん中で結んである。帯の色はカードの色（紅白帯は紅と白が交互）', BELTS, 'belts'),
  ('サイン入り', '印刷された、細くてきれいな黒いサイン', [('sign', 'サイン入り')]),
  ('箔押しサイン', '金の箔で押したサイン（少し盛り上がって見える）', [('hakusign', '箔押しサイン')]),
  ('直筆サイン', '太いペンで手書きしたサイン。線の太さにむらがあり、書き始めと終わりにインクがたまっている', [('jikihitsu', '直筆サイン')]),
  ('開発者サイン', '手書きのサインに、にこちゃんの落書きと日付「2026.12.20」', [('devsign', '開発者サイン')]),
  ('1of1', '右下に、黒い札に金の箔で「1 of 1」「ONE OF ONE」', [('oneof1', '1of1')]),
  ('プロモ', '左下に、金の箔の星と「PROMO」', [('promo', 'プロモ')]),
  ('非売品', '右下に、赤い「非売品」のはんこ', [('hibai', '非売品')]),
  ('初版', '下のほうに、本の奥付のような「2026年12月20日　初版第1刷発行」', [('shohan', '初版')]),
  ('ファーストエディション', '左下に、黒い丸の「1st EDITION」のマーク', [('first', 'ファーストエディション')]),
  ('見本', 'お札の見本のように、赤い明朝体の「見　本」が、名前の下に横に大きく間をあけて刷られている', [('mihon', '見本')]),
  ('色校正', '四すみにトンボ、上に十字のしるし、下に色の見本の帯。赤ペンで「もう少し赤く」と上の帯を指している', [('irokosei', '色校正')]),
  ('テストプリント', 'うすい「TEST PRINT」がななめに入り、下にプリンターのノズルチェックの模様', [('testprint', 'テストプリント')]),
]
grid = ''.join(cell(*c) for c in cells)
H = 3346
html = HEAD('演出の候補 5：押されている・付いている') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 5：押されている・付いている</b>
    <p style="margin: 6px 0 0; font-size: 16px">はんこ・サイン・しるしなどが、名前のとおりカードに押されたり付いたりしているもの。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX5.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['FX4.dc.html']
y0 = c['boards']['FX5.dc.html']['y'] if 'FX5.dc.html' in c['boards'] else m['y'] + m['h'] + 120
c['boards']['FX5.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': H, 'title': '演出の候補 5：押されている・付いている'}
if 'FX5.dc.html' not in c['order']: c['order'].append('FX5.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
