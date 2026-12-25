# ログ画面（PC・スマホ）のボードを作る
import json
from log_charts import chart, ASSET, INDEX
OUT = '/home/claude/lobby-design/project/'
GL = 'backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: 0 8px 24px rgba(0,0,0,.14)'
WHITE = f'background: rgba(255,255,255,.88); {GL}; border-radius: 12px'
GEAR = 'M10.08 4.85L10.49 1.91L13.51 1.91L13.92 4.85L15.70 5.59L18.07 3.80L20.20 5.93L18.41 8.30L19.15 10.08L22.09 10.49L22.09 13.51L19.15 13.92L18.41 15.70L20.20 18.07L18.07 20.20L15.70 18.41L13.92 19.15L13.51 22.09L10.49 22.09L10.08 19.15L8.30 18.41L5.93 20.20L3.80 18.07L5.59 15.70L4.85 13.92L1.91 13.51L1.91 10.49L4.85 10.08L5.59 8.30L3.80 5.93L5.93 3.80L8.30 5.59ZM15.2 12a3.2 3.2 0 1 1-6.4 0 3.2 3.2 0 0 1 6.4 0z'
ICON = {'設定': GEAR, 'ログ': 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z', '相場': 'M4 18l5-6 4 3 7-9', 'ホーム': 'M4 11l8-7 8 7v9H4v-9z',
        'デッキ': 'M8 3h11v15H8zM5 7v14h11', '市場': 'M5 8h14l-1 12H6L5 8zM9 8V6a3 3 0 0 1 6 0v2'}
rows = [  # 第n戦, 相手, 頭文字, 勝ち負け, 点数, お金, もらったカード, 自分のカードが動いたか
 (12, 'ゴッドレア小林', 'ゴ', '負け', '0 対 3', '+900', 3, True), (11, 'サンダー田中', 'サ', '勝ち', '3 対 1', '+14,600', 2, False),
 (10, 'クリア伊藤', 'ク', '勝ち', '3 対 2', '+9,800', 2, True), (9, '傑作鈴木', '傑', '負け', '1 対 3', '+2,100', 1, False),
 (8, 'テネシン松本', 'テ', '勝ち', '3 対 0', '+18,200', 3, True), (7, '毛木村', '毛', '負け', '2 対 3', '+3,400', 2, False),
 (6, 'SSランク林', 'S', '勝ち', '3 対 1', '+7,700', 1, False), (5, 'エクストラ高橋', 'エ', '勝ち', '3 対 2', '+6,300', 2, True),
 (4, 'ハッシュ渡辺', 'ハ', '負け', '0 対 3', '+600', 3, False), (3, 'プラチナ井上', 'プ', '勝ち', '3 対 1', '+11,900', 1, False),
 (2, 'ヨビ斎藤', 'ヨ', '負け', '1 対 3', '+1,500', 2, False), (1, 'シーボーギウム清水', 'シ', '勝ち', '3 対 2', '+5,200', 2, False)]
def rowvals(sel):
    return [dict(n=f'第{n}戦', name=nm, ic=ic, res=r, rc='#7A4A00' if r == '勝ち' else '#C73A3A', score=sc, money=m, got=f'{g}枚',
                 mine='display: inline-block' if mine else 'display: none',
                 bg='#EEECE7' if n == sel else 'transparent', bd='#1B1B1F' if n == sel else 'transparent') for n, nm, ic, r, sc, m, g, mine in rows]
rounds = [dict(k='1回目', win='OCU', lose='TRP', wc='#1B1B1F', lc='#7A4A00', pt='相手に1点', pc='#66666E'),
          dict(k='2回目', win='TCG', lose='KHS', wc='#1B1B1F', lc='#7A4A00', pt='相手に1点', pc='#66666E'),
          dict(k='3回目', win='Yi', lose='1E-3', wc='#1B1B1F', lc='#7A4A00', pt='相手に1点', pc='#66666E')]
news = [dict(text='ゴッドレア小林 のデッキのカードの価値が、相場で +100 上がりました', bg='rgba(244,243,239,.9)', kind='', kc='#66666E'),
        dict(text='場に出したカードの価値が、1回出すごとに 20 下がりました', bg='#FBE3E0', kind='', kc='#66666E'),
        dict(text='急騰：「ハラショー」「毛」', bg='#FBE3E0', kind='速報', kc='#178A4E'),
        dict(text='「ピンクダイヤモンド」がバブル崩壊', bg='rgba(244,243,239,.9)', kind='速報', kc='#C73A3A')]
got = [dict(ab='OCU', color='#8A3B9A'), dict(ab='TCG', color='#FF69B4'), dict(ab='Yi', color='#34495E')]
def side(cur):
    return [dict(label=l, icon=ICON[l], bg='rgba(255,255,255,.16)' if l == cur else 'transparent', cur='page' if l == cur else 'false') for l in ('ホーム', 'ログ', '相場', 'デッキ', '市場', '設定')]
def foot(cur):
    out = []
    for l in ('ログ', '相場', 'ホーム', 'デッキ', '市場'):
        on = l == cur
        if l == 'ホーム':
            out.append(dict(label=l, icon=ICON[l], bg='#1B1B1F' if on else '#FFFFFF', fg='#FFFFFF' if on else '#1B1B1F', cur='page' if on else 'false', h=68, mt=-22,
                            sh='0 8px 20px rgba(0,0,0,.30)', bd='transparent' if on else '#1B1B1F', fw=900, ic=26))
        else:
            out.append(dict(label=l, icon=ICON[l], bg='#1B1B1F' if on else 'transparent', fg='#FFFFFF' if on else '#1B1B1F', cur='page' if on else 'false', h=56, mt=0,
                            sh='none', bd='transparent', fw=700, ic=22))
    return out
HEAD = '''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0;font-family:"Noto Sans JP",system-ui,sans-serif;font-variant-numeric:tabular-nums}}
button{{font:inherit;cursor:pointer}}
a{{color:#7A4A00}}
svg text{{font-family:"Noto Sans JP",system-ui,sans-serif}}
</style>
</helmet>
'''
def tail(w, h, vals):
    return f'''</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
  renderVals() {{
    return {json.dumps(vals, ensure_ascii=False)};
  }}
}}
</script>
</body>
</html>
'''
ROW = '''<sc-for list="{{rows}}" as="r" hint-placeholder-count="12">
          <div style="display: flex; align-items: center; gap: 10px; padding: 0 10px; height: 46px; border-radius: 12px; background: {{r.bg}}; box-shadow: inset 0 0 0 2px {{r.bd}}; font-size: 14px">
            <b style="width: 48px; color: #66666E">{{r.n}}</b>
            <span style="width: 28px; height: 28px; border-radius: 8px; background: #FFC857; display: grid; place-items: center; font-size: 14px; font-weight: 900; flex: none">{{r.ic}}</span>
            <span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 700">{{r.name}}</span>
            <span style="%s; width: 8px; height: 8px; border-radius: 4px; background: #C73A3A; flex: none" title="あなたのカードが動いた"></span>
            <b style="width: 32px; color: {{r.rc}}">{{r.res}}</b>
            <b style="width: 52px; text-align: right">{{r.score}}</b>
            <b style="width: 64px; text-align: right; color: #7A4A00">{{r.money}}</b>
            <span style="width: 32px; text-align: right; color: #66666E">{{r.got}}</span>
          </div>
        </sc-for>'''
MINI = '''<sc-for list="{{got}}" as="g" hint-placeholder-count="3">
            <div style="width: %dpx; height: %dpx; background: #FFFFFF; border: 1px solid #DEDCD5; border-radius: 4px; display: flex; flex-direction: column; overflow: hidden">
              <div style="height: 4px; background: {{g.color}}"></div>
              <div style="flex: 1; display: grid; place-items: center; font-size: %dpx; font-weight: 900; color: {{g.color}}; -webkit-text-stroke: .6px #8A8A90">{{g.ab}}</div>
            </div>
          </sc-for>'''
ROUNDS = '''<sc-for list="{{rounds}}" as="k" hint-placeholder-count="3">
            <div style="display: flex; align-items: center; gap: 10px; padding: 5px 0; border-bottom: 1px solid #E4E2DC; font-size: 14px">
              <span style="width: 44px; color: #66666E">{{k.k}}</span>
              <b style="flex: 1">「<span style="color: {{k.wc}}">{{k.win}}</span>」＞「<span style="color: {{k.lc}}">{{k.lose}}</span>」</b>
              <span style="color: {{k.pc}}">{{k.pt}}</span>
            </div>
          </sc-for>'''
NEWS = '''<sc-for list="{{news}}" as="e" hint-placeholder-count="4">
            <div style="font-size: 14px; border-radius: 12px; padding: 7px 10px; background: {{e.bg}}"><b style="color: {{e.kc}}; margin-right: 6px">{{e.kind}}</b>{{e.text}}</div>
          </sc-for>'''
ROW_CELL = 'display: {{r.mine}}'  # placeholder (replaced below)

def pc():
    c1 = chart(ASSET, 470, 150, [180000, 220000, 260000], 0, '#7A4A00', 11).replace('{label}', '評価額の推移')
    c2 = chart(INDEX, 470, 150, [8620, 8670, 8720], 0, '#4A4A52', 11).replace('{label}', '多すぎ平均の推移')
    row = ROW % '{{r.mine}}'
    html = HEAD.format(title='ログ（PC）') + f'''<div style="min-height: 920px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
  <nav aria-label="ロビーの画面" style="flex: 1 1 200px; max-width: 220px; background: rgba(27,27,31,.80); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); color: #FFFFFF; padding: 20px 14px; display: flex; flex-direction: column; gap: 6px; box-sizing: border-box">
    <b style="font-size: 16px; font-weight: 900; padding: 0 10px 14px">レアリティ取引所</b>
    <sc-for list="{{{{side}}}}" as="t" hint-placeholder-count="6">
      <button aria-current="{{{{t.cur}}}}" style="height: 48px; border: 0; border-radius: 12px; padding: 0 12px; display: flex; align-items: center; gap: 12px; font-size: 16px; font-weight: 700; background: {{{{t.bg}}}}; color: #FFFFFF; text-align: left">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{{{{t.icon}}}}"></path></svg>{{{{t.label}}}}
      </button>
    </sc-for>
    <div style="margin-top: auto; display: flex; flex-direction: column; gap: 10px; padding: 14px 10px 0; border-top: 1px solid rgba(255,255,255,.16)">
      <div><div style="font-size: 14px; color: #C9C9CE">所持金</div><div style="font-size: 24px; font-weight: 700">10,900</div></div>
      <div><div style="font-size: 14px; color: #C9C9CE">評価額</div><div style="font-size: 24px; font-weight: 700">251,372 <span style="font-size: 14px; color: #7FD6A4">▲3,210</span></div></div>
      <div><div style="font-size: 14px; color: #C9C9CE">理想との一致度</div><div style="font-size: 24px; font-weight: 700">34% <span style="font-size: 14px; color: #7FD6A4">▲2</span></div></div>
      <div style="font-size: 14px; color: #C9C9CE">対戦 12回</div>
    </div>
  </nav>

  <main style="flex: 999 1 640px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 16px">
    <section aria-label="推移" style="{WHITE}; padding: 16px 20px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px">
      <div>
        <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">評価額</b><b style="font-size: 24px; font-weight: 900; margin-left: auto">251,372</b><b style="font-size: 14px; color: #178A4E">▲3,210</b></div>
        {c1}
      </div>
      <div>
        <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">多すぎ平均</b><b style="font-size: 24px; font-weight: 900; margin-left: auto">8,713.33</b><b style="font-size: 14px; color: #178A4E">▲12.40</b></div>
        {c2}
      </div>
    </section>

    <div style="display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap">
      <section aria-label="対戦の記録" style="flex: 6 1 420px; min-width: 0; {WHITE}; padding: 14px 12px; display: flex; flex-direction: column; gap: 2px; max-height: 470px; overflow: hidden">
        <div style="display: flex; align-items: baseline; padding: 0 10px 8px"><b style="font-size: 16px">対戦の記録</b><span style="margin-left: auto; font-size: 14px; color: #66666E"><span style="display: inline-block; width: 8px; height: 8px; border-radius: 4px; background: #C73A3A; margin-right: 6px"></span>あなたのカードが動いた ・ 新しい順 ・ 全12戦</span></div>
        {row}
      </section>

      <section aria-label="第12戦のくわしい中身" style="flex: 5 1 340px; min-width: 0; {WHITE}; padding: 18px 20px; display: flex; flex-direction: column; gap: 8px">
        <div style="font-size: 14px; color: #66666E">第12戦 ・ ゴッドレア小林（資産 412,300）</div>
        <div style="font-size: 40px; font-weight: 900; line-height: 1.15"><span style="color: #C73A3A">負け</span> 0 対 3</div>
        <div style="font-size: 16px">所持金 <b style="color: #7A4A00">(+900)</b></div>
        <b style="font-size: 16px; margin-top: 6px">出したカード</b>
        <div>{ROUNDS}</div>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 6px"><b style="font-size: 16px">もらったカード 3枚</b></div>
        <div style="display: flex; gap: 8px">{MINI % (48, 67, 12)}</div>
        <b style="font-size: 16px; margin-top: 6px">大引け</b>
        <div style="display: flex; flex-direction: column; gap: 6px">{NEWS}</div>
      </section>
    </div>
  </main>
</div>
'''
    vals = dict(side=side('ログ'), rows=rowvals(12), rounds=rounds, news=news, got=got)
    open(OUT + 'Log.dc.html', 'w', encoding='utf-8').write(html + tail(1280, 920, vals))

def phone():
    c1 = chart(ASSET, 340, 130, [180000, 220000, 260000], 0, '#7A4A00', 11, left=60).replace('{label}', '評価額の推移')
    html = HEAD.format(title='ログ（スマホ）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: #1B1B1F; display: flex; flex-direction: column; overflow: hidden; background: #C9C3B8 url('./bg-exchange-phone.jpg') center / cover no-repeat">
  <div style="display: flex; gap: 8px; margin: 12px 12px 0">
    <header style="flex: 1; min-width: 0; min-height: 84px; box-sizing: border-box; display: grid; grid-template-columns: auto auto; justify-content: space-between; align-items: center; column-gap: 8px; padding: 6px 12px; {WHITE}">
      <div style="min-width: 0"><div style="font-size: 14px; color: #66666E; white-space: nowrap">評価額 <b style="color: #178A4E">▲3,210</b></div><div style="font-size: 24px; font-weight: 900; line-height: 1.25">251,372</div></div>
      <div style="text-align: right"><div style="font-size: 14px; color: #66666E">所持金</div><div style="font-size: 24px; font-weight: 900; line-height: 1.25">10,900</div></div>
      <div title="理想の並びとの一致度" style="grid-column: 1 / -1; display: flex; align-items: center; gap: 8px; margin-top: 2px; line-height: 1.4; font-size: 14px; color: #66666E; white-space: nowrap">一致度<span aria-hidden="true" style="flex: 1; height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><span style="display: block; width: 34%; height: 100%; border-radius: 3px; background: #7A4A00"></span></span><b style="color: #1B1B1F">34%</b></div>
    </header>
    <button aria-label="設定" style="width: 84px; flex: none; border: 0; {WHITE}; color: #1B1B1F; display: grid; place-items: center">
      <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{GEAR}"></path></svg>
    </button>
  </div>
  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    <section aria-label="推移" style="{WHITE}; padding: 12px 14px">
      <div role="tablist" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4px; background: #EEECE7; border-radius: 12px; padding: 4px">
        <button role="tab" aria-selected="true" style="height: 36px; border: 0; border-radius: 9px; background: #FFFFFF; font-size: 14px; font-weight: 700; box-shadow: 0 1px 4px rgba(0,0,0,.12)">評価額</button>
        <button role="tab" aria-selected="false" style="height: 36px; border: 0; border-radius: 9px; background: transparent; font-size: 14px; font-weight: 700; color: #66666E">多すぎ平均</button>
      </div>
      <div style="display: flex; align-items: baseline; gap: 8px; margin-top: 8px"><span style="font-size: 14px; color: #66666E">第12戦のあと</span><b style="font-size: 16px; margin-left: auto">251,372</b><b style="font-size: 14px; color: #178A4E">▲3,210</b></div>
      {c1}
    </section>

    <section aria-label="対戦の記録" style="{WHITE}; padding: 12px 10px; display: flex; flex-direction: column; gap: 4px; flex: 1; min-height: 0; overflow: hidden; position: relative">
      <div aria-hidden="true" style="position: absolute; left: 0; right: 0; bottom: 0; height: 40px; border-radius: 0 0 12px 12px; background: linear-gradient(180deg, rgba(255,255,255,0), rgba(255,255,255,.95)); z-index: 1"></div>
      <div style="display: flex; align-items: baseline; padding: 0 6px 4px"><b style="font-size: 16px">対戦の記録</b><span style="margin-left: auto; font-size: 14px; color: #66666E"><span style="display: inline-block; width: 8px; height: 8px; border-radius: 4px; background: #C73A3A; margin-right: 6px"></span>あなたのカードが動いた</span></div>
      <div style="border-radius: 12px; background: #EEECE7; box-shadow: inset 0 0 0 2px #1B1B1F; padding: 10px 12px; display: flex; flex-direction: column; gap: 6px">
        <div style="display: flex; align-items: center; gap: 8px; font-size: 14px">
          <b style="color: #66666E">第12戦</b><span style="width: 24px; height: 24px; border-radius: 7px; background: #FFC857; display: grid; place-items: center; font-weight: 900">ゴ</span><b style="flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">ゴッドレア小林</b>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M6 15l6-6 6 6"></path></svg>
        </div>
        <div style="display: flex; align-items: baseline; gap: 10px"><b style="font-size: 24px; font-weight: 900"><span style="color: #C73A3A">負け</span> 0 対 3</b><b style="font-size: 14px; color: #7A4A00">(+900)</b></div>
        <div>{ROUNDS}</div>
        <div style="display: flex; align-items: center; gap: 6px"><span style="font-size: 14px; color: #66666E; margin-right: 4px">もらったカード</span>{MINI % (34, 48, 10)}</div>
        <div style="display: flex; flex-direction: column; gap: 4px">{NEWS}</div>
      </div>
      <sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="6">
        <div style="display: flex; align-items: center; gap: 8px; padding: 0 8px; height: 44px; border-bottom: 1px solid #E4E2DC; font-size: 14px">
          <b style="width: 54px; color: #66666E; white-space: nowrap">{{{{r.n}}}}</b>
          <span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 700">{{{{r.name}}}}</span>
          <span style="{{{{r.mine}}}}; width: 8px; height: 8px; border-radius: 4px; background: #C73A3A" title="あなたのカードが動いた"></span>
          <b style="color: {{{{r.rc}}}}">{{{{r.res}}}}</b>
          <b style="width: 44px; text-align: right">{{{{r.score}}}}</b>
          <b style="width: 64px; text-align: right; color: #7A4A00">{{{{r.money}}}}</b>
        </div>
      </sc-for>
    </section>
  </div>

  <nav aria-label="ロビーの画面" style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 4px; align-items: end; background: rgba(255,255,255,.90); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); padding: 6px 8px 18px">
    <sc-for list="{{{{nav}}}}" as="t" hint-placeholder-count="5">
      <button aria-current="{{{{t.cur}}}}" style="height: {{{{t.h}}}}px; margin-top: {{{{t.mt}}}}px; border: 0; border-radius: 12px; background: {{{{t.bg}}}}; color: {{{{t.fg}}}}; box-shadow: {{{{t.sh}}}}, inset 0 0 0 1.5px {{{{t.bd}}}}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; font-size: 14px; font-weight: {{{{t.fw}}}}">
        <svg width="{{{{t.ic}}}}" height="{{{{t.ic}}}}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{{{{t.icon}}}}"></path></svg>{{{{t.label}}}}
      </button>
    </sc-for>
  </nav>
</div>
'''
    rv = [r for r in rowvals(None) if r['n'] != '第12戦']
    f = foot('ログ')
    for t in f:
        if t['sh'] == 'none': t['sh'] = '0 0 0 0 transparent'
    vals = dict(rows=rv, rounds=rounds, news=news[2:], got=got, nav=f)
    open(OUT + 'Log-phone.dc.html', 'w', encoding='utf-8').write(html + tail(390, 844, vals))
pc(); phone(); print('ok')
