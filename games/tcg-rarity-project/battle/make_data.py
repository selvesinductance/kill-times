"""対戦卓の試作で使うカードのデータ（battle/data.js）を、cards.csv・looks.csv・fx.csv・tools/tiers.py から作る。
作業フォルダの直下で実行する：python3 battle/make_data.py → そのあと battle で python3 build.py"""
import csv, json, sys
sys.path.insert(0, 'tools')
from tiers import T
from card_colors import CHAPTER
tier = {x: k for sec, (title, note, d) in T.items() for k, v in d.items() for x in v}
R = list(csv.DictReader(open('cards.csv', encoding='utf-8')))
groups = [CHAPTER[str(i)][0] for i in range(1, 23)]
gcol = [CHAPTER[str(i)][1] for i in range(1, 23)]
L = {r['名前']: r['色'].split(';') for r in csv.DictReader(open('looks.csv', encoding='utf-8'))}
out = []
for r in R:
    z = r['大きさ']; z = 1 if z in ('1', 'fit') else float(z)
    out.append([r['略称'], r['レアリティ'], r['色'], groups.index(r['系統']), tier[r['レアリティ']], z])  # 略称, 名前, 色, 系統番号, 段, 大きさ
# 出したときの演出（fx.csv。4.1、4.3）：レアリティの名前で cards.csv とつなぐ。つながらない名前があれば止める
idx = {r['レアリティ']: i for i, r in enumerate(R)}
fx, bad = {}, []
for r in csv.DictReader(open('fx.csv', encoding='utf-8')):
    if r['レアリティ'] not in idx: bad.append(r['レアリティ']); continue
    fx[idx[r['レアリティ']]] = [r['演出'], r['設定']]
if bad: sys.exit('fx.csv の名前が cards.csv にありません：' + '、'.join(bad))
js = ('const GROUPS=' + json.dumps(groups, ensure_ascii=False) + ';\nconst GCOL=' + json.dumps(gcol) + ';\nconst LOOKS='
      + json.dumps(L, ensure_ascii=False) + ';\nconst CARDS=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';\nconst FX='
      + json.dumps(fx, ensure_ascii=False, separators=(',', ':')) + ';\n')
open('battle/data.js', 'w', encoding='utf-8').write(js)
print(len(out), 'cards,', len(fx), 'fx')
