# 演出の候補 1「印刷のミス」を試すボード（2026-12-20）。カードの絵は render_fx1.py で試作の drawCard から作る
import json
P = '/home/claude/lobby-design/project/'
src = open('/home/claude/lobby-design/gen/build_home2.py', encoding='utf-8').read()
ns = {}; exec(src[src.index('HEAD = lambda'):src.index('def TAIL')], ns)  # ボードの頭の部分は build_home2.py と同じ
HEAD = ns['HEAD']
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
CARD = 'display: block; filter: drop-shadow(0 10px 18px rgba(0,0,0,.28))'
def cell(name, desc, imgs):
    if len(imgs) == 1:
        pic = f'<img src="./fx1-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx1-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
cells = [
  ('ふつう（くらべる用）', '「誤植」をふつうに印刷したとき', [('normal', '誤植（ふつう）')]),
  ('誤植', '名前の字が1字ちがう（誤植 → 誤殖）', [('goshoku', '誤植')]),
  ('ミスカット', '印刷が右下にずれて、上と左にとなりのカードのはしが見える', [('miscut', 'ミスカット')]),
  ('白紙カード', '名前の「白紙カード」と、下の相場の帯（遊ぶための表示）だけ残して、ほかは何も印刷されていない', [('blank', '白紙カード')]),
  ('両面表', '裏返しても表が出る', [('ryomen', '表'), ('ryomen', '裏（も表）')]),
  ('白抜け', 'インクがのらなかったところが、白く抜けている（名前の「白抜け」だけは抜けない）', [('shironuke', '白抜け')]),
  ('裏面ズレ', '裏の模様がずれて、白いふちが出る（表はふつう）', [('back', 'ふつうの裏'), ('urazure', '裏面ズレの裏')]),
  ('エラーカード', '大きな略号だけ、上下さかさまに印刷されている', [('error', 'エラーカード')]),
]
grid = ''.join(cell(*c) for c in cells)
html = HEAD('演出の候補 1：印刷のミス') + f'''<div style="min-height: 1140px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 1：印刷のミス</b>
    <p style="margin: 6px 0 0; font-size: 16px">カードの見た目だけで名前どおりになるもの。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, 1140, {})
open(P + 'FX1.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
y0 = c['boards']['FX1.dc.html']['y'] if 'FX1.dc.html' in c['boards'] else max(v['y'] + v['h'] for v in c['boards'].values()) + 420
c['boards']['FX1.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': 1140, 'title': '演出の候補 1：印刷のミス'}
if 'FX1.dc.html' not in c['order']: c['order'].append('FX1.dc.html')
c['notes']['tFX'] = {'x': 0, 'y': y0 - 300, 'text': '出したときの演出の候補：カードの見た目だけで名前どおりになるもの（1から順に試して採用を決める）', 'kind': 'title1', 'maxW': 3470}
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
