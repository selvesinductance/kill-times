# 演出の候補 6「素材・加工」を試すボード（キャンバス「出したときの演出の候補」。2026-12-20）。絵は render_fx6.py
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
            f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 8px"><img src="./fx6-{k}.png" alt="{a}" width="250" height="350" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 2">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if len(imgs) == 1:
        pic = f'<img src="./fx6-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx6-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
cells = [
  ('クリア', '透明なプラスチック。刷ったところだけが見え、うしろが透ける。ふちが光る', [('clear', 'クリア')]),
  ('トランスペアレント', 'ほぼ完全に透けて、刷ったところだけが浮いて見える。ふちもほとんど見えない', [('transparent', 'トランスペアレント')]),
  ('ゴーストレア', '白く半分透けて、少しずれた残像が重なる。文字だけは濃いまま（下の帯の白い文字も濃い字に）', [('ghost', 'ゴーストレア')]),
  ('カモフラージュ', '面が迷彩柄で、大きな略号と名前がまぎれる', [('camo', 'カモフラージュ')]),
  ('レンチキュラー', '見る角度で、色と位置が切りかわる。細いすじが入っている', [('lentA', '正面'), ('lentB', 'かたむけると')], True),
  ('蓄光', '暗いところで、刷ったところが緑に光る', [('glowA', '明るいところ'), ('glowB', '暗いところ')], True),
  ('示温インク', '指でさわったところだけ、インクの色がうすいピンクに変わる', [('thermoA', 'ふだん'), ('thermoB', 'さわると')], True),
  ('エンボス', '面が白一色になり、大きな略号や名前が浮き上がって見える', [('emboss', 'エンボス')]),
  ('デボス', '面が白一色になり、大きな略号や名前がへこんで見える', [('deboss', 'デボス')]),
  ('立体', '大きな略号が、厚みのある立体の文字', [('rittai', '立体')]),
  ('レリーフレア', 'カード全体が、ブロンズの浮き彫りの板', [('relief', 'レリーフレア')]),
  ('ウッド', '白い面が木。木目と節があり、文字は焼きつけたよう', [('wood', 'ウッド')]),
  ('ストーン', '白い面が石。細かい粒と白いすじ', [('stone', 'ストーン')]),
  ('ペーパー', '白い面が、繊維の見えるざらっとした紙。ふちが少しけば立っている', [('paper', 'ペーパー')]),
  ('ミスト', 'うすいもやがかかる', [('mist', 'ミスト')]),
  ('フォグ', 'こい霧で、ほとんど見えない', [('fog', 'フォグ')]),
  ('ヘイズ', '黄色っぽいかすみがかかり、色がくすむ', [('haze', 'ヘイズ')]),
  ('ホイル', '白い面が銀色のホイルになり、虹色がうっすら', [('foil', 'ホイル')]),
  ('エッチングホイル', 'ホイルに、細い同心円の模様が彫ってある', [('etching', 'エッチングホイル')]),
  ('テクスチャーホイル', 'ホイルに、細かいつぶつぶの手ざわりの模様', [('texture', 'テクスチャーホイル')]),
  ('全面ホロ', '下の相場の帯までふくめて、全体が虹色に光る', [('fullholo', '全面ホロ')]),
  ('箔押し', '大きな略号と名前が、金の箔', [('hakuoshi', '箔押し')]),
  ('金箔', '金箔のかけらが、カードのあちこちに散っている', [('kinpaku', '金箔')]),
  ('銀箔', '銀箔のかけらが、カードのあちこちに散っている', [('ginpaku', '銀箔')]),
  ('メタル', '金属の板。細いヘアラインと、四すみにびょう', [('metal', 'メタル')]),
  ('ボーダーレス', '上の色の帯（ふち）がない', [('borderless', 'ボーダーレス')]),
  ('フルアート', '面全体がカードの色でぬられ、大きな略号が白く大きく', [('fullart', 'フルアート')]),
  ('拡張アート', '大きな略号が大きくなり、ゲージやふちまではみ出す', [('extart', '拡張アート')]),
  ('枠違い', '上の色の帯のかわりに、まわりを太い枠でかこむ', [('wakuchigai', '枠違い')]),
  ('旧枠', 'このゲームの前のカードのデザイン（試作で見送った「名前が主役型」）。名前の帯・何もないイラスト枠・銀の丸に略号が2か所', [('kyuwaku', '旧枠')]),
  ('新枠', '角がもっと丸く、色の帯が左の縦に。相場の帯が浮いた札になる', [('shinwaku', '新枠')]),
  ('未来枠', '角を切り落とした暗い札に、光る線とマス目。大きな略号は光る線だけ', [('miraiwaku', '未来枠')]),
  ('ショーケース', '金のかざり枠でかこまれている', [('showcase', 'ショーケース')]),
  ('異画（おまけ）', '候補のリストにはなかったが、同じ仲間なので足した。大きな略号（このゲームのカードの絵にあたる）が、ちがう書体で描かれている', [('iga', '異画')]),
]
grid = ''.join(cell(*c) for c in cells)
H = 5108
html = HEAD('演出の候補 6：素材・加工') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 6：素材・加工</b>
    <p style="margin: 6px 0 0; font-size: 16px">素材や加工を、そのままカードの見た目にしたもの。同じ見た目（looks.csv の @clear など）のカードでも、名前に合わせて1枚ずつちがう描き方にしてある。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX6.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['FX5.dc.html']
y0 = c['boards']['FX6.dc.html']['y'] if 'FX6.dc.html' in c['boards'] else m['y'] + m['h'] + 120
c['boards']['FX6.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': H, 'title': '演出の候補 6：素材・加工'}
if 'FX6.dc.html' not in c['order']: c['order'].append('FX6.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
