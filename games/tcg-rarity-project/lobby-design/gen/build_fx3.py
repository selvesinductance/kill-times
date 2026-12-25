# 演出の候補 3「見えない・隠されている」を試すボード（キャンバス「出したときの演出の候補」。2026-12-20）。絵は render_fx3.py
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
            f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 8px"><img src="./fx3-{k}.png" alt="{a}" width="250" height="350" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
        return f'''<div style="display: flex; flex-direction: column; gap: 12px; grid-column: span 2">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
    if len(imgs) == 1:
        pic = f'<img src="./fx3-{imgs[0][0]}.png" alt="{imgs[0][1]}" width="250" height="350" style="{CARD}">'
    else:
        pic = '<div style="display: flex; gap: 10px; align-items: flex-end; height: 350px">' + ''.join(
            f'<figure style="margin: 0; display: flex; flex-direction: column; align-items: center; gap: 6px"><img src="./fx3-{k}.png" alt="{a}" width="120" height="168" style="{CARD}"><figcaption style="font-size: 14px; font-weight: 700">{a}</figcaption></figure>' for k, a in imgs) + '</div>'
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">
      {pic}
      <div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div>
    </div>'''
cells = [
  ('ネタバレ', 'まん中（大きな略号と名前）がぼかされて、「ネタバレを含みます」', [('netabare', 'ネタバレ')]),
  ('鍵垢', '大きな略号のかわりに鍵。名前の右に小さな鍵、下に「このカードは非公開です」', [('kagi', '鍵垢')]),
  ('削除済み', '面が黒い画面になり、白い文字で「本日はTCG、でもレアリティが多すぎるに御アクセスいただき、ありがとうございます。大変申し訳ございませんが、このカードは削除されました。」。上の色の帯と下の相場の帯は残す', [('sakujo', '削除済み')]),
  ('シャドウバン', 'カード全体が影に沈んで、ほとんど見えない', [('shadow', 'シャドウバン')]),
  ('ヘッダー', 'いつもの見た目のまま、大きな略号と名前が上に寄っている', [('header', 'ヘッダー')]),
  ('ボディー', 'まん中（ボディー）だけ。上の色の帯、左上の略号、下の相場の帯がない', [('body', 'ボディー')]),
  ('フッター', 'いつもの見た目のまま、大きな略号と名前が下に寄っている', [('footer', 'フッター')]),
  ('下書き', '鉛筆で描いたような薄い灰色で、点線のふち。右上に赤い「下書き」', [('shitagaki', '下書き')]),
  ('炎上', '下から炎が上がっている', [('enjo', '炎上')]),
  ('大炎上', 'カード全体が炎に包まれている', [('daienjo', '大炎上')]),
  ('鎮火', '火は消えたが、右下が焼け落ちて、ふちが焦げ、煙が残っている', [('chinka', '鎮火')]),
  ('黒歴史', '大きな略号と名前が、黒いペンでぐしゃぐしゃに塗りつぶされている', [('kuro', '黒歴史')]),
  ('凍結', 'カードが氷づけ。上の帯からつらら、ふちに霜', [('toketsu', '凍結')]),
  ('認証済み', '名前の右に、認証済みのバッジ', [('ninsho', '認証済み')]),
  ('既読', '大きな略号が送ったメッセージのふきだしになり、左に「既読」と時刻', [('kidoku', '既読')]),
]
grid = ''.join(cell(*c) for c in cells)
H = 2100
html = HEAD('演出の候補 3：見えない・隠されている') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 3：見えない・隠されている</b>
    <p style="margin: 6px 0 0; font-size: 16px">見えない・隠されている状態を、そのままカードの見た目にしたもの。絵は試作のカードの描き方そのままに、ちがうところだけ描きかえた</p></div>
  <div style="display: grid; grid-template-columns: repeat(4, 250px); gap: 48px 56px">
    {grid}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX3.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['FX2.dc.html']
y0 = c['boards']['FX3.dc.html']['y'] if 'FX3.dc.html' in c['boards'] else m['y'] + m['h'] + 120
c['boards']['FX3.dc.html'] = {'x': 0, 'y': y0, 'w': 1280, 'h': H, 'title': '演出の候補 3：見えない・隠されている'}
if 'FX3.dc.html' not in c['order']: c['order'].append('FX3.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', y0)
