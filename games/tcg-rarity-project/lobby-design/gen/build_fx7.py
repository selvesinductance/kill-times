# 演出の候補 7「サイン（やり直し）」のボード（キャンバス「出したときの演出の候補」。2026-12-22）。絵は render_fx7.py
import json
P = '/home/claude/fx-canvas/project/'
src = open('/home/claude/lobby-design/gen/build_fx4.py', encoding='utf-8').read()
ns = {'json': json}; exec(src[src.index('P = '):src.index('def cell')], ns)  # HEAD・TAIL・CARD は候補4と同じ
HEAD, TAIL, CARD = ns['HEAD'], ns['TAIL'], ns['CARD']
ROWS = [
  ('sgn', 'サイン入り', '印刷された、細くて流れるような黒いサイン', ['Whisper', 'Mrs Saint Delafield', 'Mr De Haviland', 'Over the Rainbow']),
  ('fs', '箔押しサイン', '筆で書いたようなサインを、金の箔で押してある', ['Mr Dafoe', 'Yellowtail', 'Marck Script', 'Mrs Saint Delafield']),
  ('atg', '直筆サイン', '太いペンで書いたサインと下線。インクが少しかすれている', ['Rock Salt', 'Permanent Marker', 'Covered By Your Grace', 'Nothing You Could Do']),
]
def row(k, name, desc, fonts):
    pic = lambda v, alt: f'<img src="./fx7-{k}{v}.png" alt="{alt}" width="250" height="350" style="{CARD}">'
    alts = ''.join(f'<figure style="margin: 0; display: flex; flex-direction: column; gap: 6px"><img src="./fx7-{k}F{i}.png" alt="{name}の字 {i + 1}" width="256" height="141" style="display: block; background: #FFFFFF; border-radius: 12px"><figcaption style="font-size: 14px"><b>{i + 1}</b>　{f}{"（左の絵の字）" if i == 0 else ""}</figcaption></figure>' for i, f in enumerate(fonts))
    return f'''<div style="display: flex; flex-direction: column; gap: 12px; width: 250px">{pic('A', name + '（A）')}<div><b style="font-size: 18px">{name}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{desc}</p></div></div>
    <div>{pic('B', name + '（B）')}</div>
    <div style="display: grid; grid-template-columns: 256px 256px; gap: 24px 16px; align-content: start">{alts}</div>'''
FINAL = [('sgn', 'サイン入り', 'B・字は2。いつもの略号の下に、印刷された黒いサイン'), ('fs', '箔押しサイン', 'A・字は1。大きな略号が金の箔のサイン'), ('atg', '直筆サイン', 'A・字は4。大きな略号がペンのサインと下線')]  # 決定（v2.99）。絵は試作80の drawCard で描いたもの
final = ''.join(f'<div style="display: flex; flex-direction: column; gap: 12px; width: 250px"><img src="./fx7-final-{k}.png" alt="{n}（決定）" width="250" height="350" style="{CARD}"><div><b style="font-size: 18px">{n}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{d}</p></div></div>' for k, n, d in FINAL)
H = 2254
head = lambda t, d: f'<div><b style="font-size: 18px">{t}</b><p style="margin: 4px 0 0; font-size: 14px; line-height: 1.5">{d}</p></div>'
html = HEAD('演出の候補 7：サイン（やり直し）') + f'''<div style="min-height: {H}px; box-sizing: border-box; padding: 48px; background: #D9D4CA; color: #1B1B1F; display: flex; flex-direction: column; gap: 32px">
  <div><b style="font-size: 24px; font-weight: 900">演出の候補 7：サイン（やり直し）</b>
    <p style="margin: 6px 0 0; font-size: 16px">手書き風の字で、そのカードの略号を書いたもの。3枚で字と書き方を変えてある</p></div>
  <div style="display: flex; flex-direction: column; gap: 16px"><b style="font-size: 20px; font-weight: 900">決定</b><div style="display: flex; gap: 56px">{final}</div></div>
  <b style="font-size: 20px; font-weight: 900; margin-top: 16px">くらべた案</b>
  <div style="display: grid; grid-template-columns: 250px 250px 528px; gap: 40px 56px">
    {head('A', '大きな略号そのものがサイン')}{head('B', 'いつもの略号の下にサインを足す')}{head('字の候補', '1は左の2枚に使った字')}
    {''.join(row(*r) for r in ROWS)}
  </div>
</div>
''' + TAIL(1280, H)
open(P + 'FX7.dc.html', 'w', encoding='utf-8').write(html)
c = json.load(open(P + 'canvas.json', encoding='utf-8'))
m = c['boards']['FX5.dc.html']
c['boards']['FX7.dc.html'] = {'x': m['x'] + m['w'] + 80, 'y': m['y'], 'w': 1280, 'h': H, 'title': '演出の候補 7：サイン（やり直し）'}  # 前のサインがある候補5の右どなり
if 'FX7.dc.html' not in c['order']: c['order'].append('FX7.dc.html')
json.dump(c, open(P + 'canvas.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', c['boards']['FX7.dc.html'])
