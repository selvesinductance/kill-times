"""Regenerate standard-ranking.md from tools/tiers.py.
usage: python3 tools/gen_ranking.py <version> "<changelog line>"   (keeps older changelog lines)"""
import re, sys, importlib
from collections import Counter
sys.path.insert(0, 'tools')
import tiers; importlib.reload(tiers)
from tiers import T
from list_entries import entries
version, note = sys.argv[1], sys.argv[2]
import datetime
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')  # 日本時間
old = open('standard-ranking.md', encoding='utf-8').read()
old_log = [l for l in re.split(r'## \d+\. 変更履歴', old)[1].split('\n') if l.startswith('- v')]
t = open('rarity-list.md', encoding='utf-8').read()
def key(n): return re.sub(r'（(?!諸説あり|訂正前|訂正後|仮).*?）', '', n).strip()
names = [key(n) for _, _, n in entries(t)]
assigned = Counter(x for _, _, d in T.values() for v in d.values() for x in v)
missing = [n for n in names if n not in assigned]
extra = [n for n in assigned if n not in names]
dups = [n for n, c in assigned.items() if c > 1]
assert not (missing or extra or dups), (missing, extra, dups)
tc = Counter()
for _, _, d in T.values():
    for k, v in d.items(): tc[k] += len(v)
RANGE = {1: '9000〜10000', 2: '7500〜8999', 3: '6000〜7499', 4: '4500〜5999', 5: '3000〜4499', 6: '1500〜2999', 7: '0〜1499'}
DESC = {1: 'ほぼ存在しない・世界に数えるほど', 2: 'とても珍しい', 3: '珍しい', 4: 'ときどき見る', 5: 'よく見る', 6: 'ありふれている', 7: 'どこにでもある'}
n = len(names)
out = [f'# 標準順位 {version}', '',
 '> 相場の最初の並び（リセットすると戻る並び）を決めるための作業ファイル。',
 f'> 関連ファイル：`game-spec.md` 6.2（標準順位）、`rarity-list.md`（レアリティ単語集、いま{n}語）', '',
 '## 1. 基準（決定）', '',
 '- **「珍しさ」で並べる。** TCGの「レアリティ」本来の意味。',
 '  - めったに出ない・めったに見ない・数が少ないものほど上。',
 '  - 意味の良し悪しは関係ない。大凶は大吉より上、オガネソンはオキシジェンよりずっと上。', '',
 '## 2. 段と並び方（決定）', '',
 '- **1語ずつに、段1〜段7のどれかを固定で振る。**',
 '- **同じ段の中の並びは、リセットのたびにランダムに変わる。** だから「標準順位」は、段の順番だけが毎回同じで、段の中の顔ぶれの順番は毎回ちがう。',
 '- **最初の内部の数値（game-spec.md 6.4）は、段ごとの範囲の中で、なるべくランダムに付ける。**',
 '  - 段の中の並びは、この数値で決まる（リセットのたびに付け直すので、並びも毎回変わる）。',
 '  - 数値は1語ずつ順番に付ける。**同じ数値になったら、あとから付けたほうを -1 する。** -1 した先もふさがっていれば、空くまで繰り返す。',
 '  - **-1 すると段の下限を割る（下の段の範囲に入る）ときだけは、引き直す。** 段の順番を崩さないため。',
 '  - 対戦中に同じ数値になったときも、同じく「あとから来たほうを -1」（game-spec.md 6.4）。', '',
 '| 段 | 目安 | 最初の数値の範囲（決定） | 語数 |', '| --- | --- | --- | --- |']
for k in range(1, 8):
    out.append(f'| 段{k} | {DESC[k]} | {RANGE[k]} | {tc[k]} |')
out += [f'| 計 | | | {sum(tc.values())} |', '', '## 3. 段の割り当て（決定）', '',
        '> 直したい語は、別の段の行に移すだけでいい。章・節の分け方は `rarity-list.md` と同じ（細かい節はまとめた）。', '']
for sec, (title, note_, d) in T.items():
    out += [f'### {sec}. {title}', '']
    if note_:
        out += [f'> {note_}', '']
    for k in sorted(d):
        out.append(f'- **段{k}**：' + '、'.join(d[k]))
    out.append('')
import part_tiers as PT
def chips(d):
    by = {}
    for w, k in d.items():
        by.setdefault(k, []).append(w + ('' if w in PT.FROM_LIST else '*'))
    return [f'- **段{k}**：' + '、'.join(by[k]) for k in sorted(by)]
EX = [([], 'コモン', ['＋']), (['ゴッド'], 'コモン', []), (['ネオ'], 'レア', ['（真）']),
      (['ギガ', 'ネオ'], 'レア', ['（真）']), (['クエタ'], 'レジェンド', ['∞']), (['ブラック'], 'ノーマル', ['II'])]
out += ['## 4. 組み合わせ用パーツの段（新規上場用・決定）', '',
        '> `rarity-list.md` の最後の章（組み合わせ用パーツ）に振った段。新規上場（game-spec.md 6.8）で作られるレアリティ（系統は「新進気鋭系」）の段を決めるのに使う。データは `tools/part_tiers.py`。',
        '> 単語集に同じ語（または「◦◦レア」）があるものは、その語の段をそのまま使った。`*` 付きは単語集にないので手で振ったもの。', '',
        '- **名前の作り方（決定）**：本体に、接頭辞・接尾辞をランダムに1〜3個付ける（接頭辞は前、接尾辞は後ろ。同じパーツは重ねない）。',
        '  - 例：ネオコモン、ギガネオレア（真）、シークレット＋',
        '  - できる組み合わせは、ぜんぶで約115万通り（1,153,200通り）。',
        '  - すでにあるレアリティと同じ名前になったら、作り直す（仮）。',
        '- **段の決め方（決定）**：使ったパーツの段の**平均**。端数は四捨五入（.5 はありふれた側＝数字の大きいほうへ）（仮）。',
        '- 最初の数値は、決まった段の範囲（2章）の中でランダムに付け、ぶつかったら -1（2章と同じ）。', '',
        '### 接頭辞（40）', ''] + chips(PT.PRE) + ['', '### 本体（10）', ''] + chips(PT.BODY) + ['', '### 接尾辞（20）', ''] + chips(PT.SUF) + ['', '### 計算の例', '',
        '| できたレアリティ | 使ったパーツの段 | 平均 | 段 |', '| --- | --- | --- | --- |']
for pre, body, suf in EX:
    vals = [PT.PRE[x] for x in pre] + [PT.BODY[body]] + [PT.SUF[x] for x in suf]
    k, avg = PT.tier_of(pre, body, suf)
    name = ''.join(pre) + body + ''.join(suf)
    parts = ' ＋ '.join(f'{w}（{v}）' for w, v in zip(pre + [body] + suf, vals))
    out.append(f'| {name} | {parts} | {avg:.2f}'.rstrip('0').rstrip('.') + f' | 段{k} |')
out += ['']
out += ['## 5. 次の作業', '',
        '- [x] 基準を決める → 珍しさ',
        '- [x] 並び方を決める → 段は固定、段の中はリセットのたびにランダム',
        f"- [x] {n}語それぞれに段を振る",
        "- [x] 割り当てを見直す → このファイルのとおりに決定",
        '- [x] 段の数と、各段の数値の範囲を決める → 7段。段1が9000〜10000、段7が0〜1499',
        '- [x] 段の中の数値の付け方 → なるべくランダム。まったく同じ数値になったら、何か処理をしてずらす',
        '- [x] 同じ数値になったときのずらし方 → あとから付けたほうを -1。段の下限を割るときは引き直す',
        '- [ ] 単語集に語を足したら、ここにも段を振る',
        '- [x] 単語集の組み合わせ用パーツにも段を振る（→ 4章）',
        '- [x] パーツの段の組み合わせ方 → 平均（端数は四捨五入）',
        '- [x] パーツの段のたたき台を見直す → 4章のとおりに決定',
        '- [ ] 単語集のパーツの章にパーツを足したら、ここにも段を振る', '',
        '## 6. 変更履歴', '', f'- {version}（{TODAY}）{note}'] + old_log + ['']
open('standard-ranking.md', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', dict(sorted(tc.items())))
