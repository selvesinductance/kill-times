# 相場の画面（PC・スマホの相場・スマホの理想の並び）を作る
import json, re
from build_log import HEAD, tail, side, foot
OUT = '/home/claude/lobby-design/project/'
GL = 'backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: 0 8px 24px rgba(0,0,0,.14)'
WHITE = f'background: rgba(255,255,255,.88); {GL}; border-radius: 12px'
log_pc = open(OUT + 'Log.dc.html', encoding='utf-8').read()
log_ph = open(OUT + 'Log-phone.dc.html', encoding='utf-8').read()
def cut(s, start, end):
    i = s.index(start); j = s.index(end, i) + len(end); return s[i:j]
SIDE = cut(log_pc, '  <nav aria-label="ロビーの画面" style="flex: 1 1 200px', '</nav>')
PH_HEAD = cut(log_ph, '  <div style="display: flex; gap: 8px; margin: 12px 12px 0">', '    </button>\n  </div>')
PH_NAV = cut(log_ph, '  <nav aria-label="ロビーの画面" style="display: grid;', '</nav>')
# 順位表の行（ゲームの上位の並びから）
R = [  # 順位, 略号, 名前, 色, 系統, 価値, 動き, 過熱度, 持っている(0なし 1持っている 2デッキ), 理想に入っている
 (1, 'Bk', 'バークリウム', '#2A9D8F', '元素', 9992, 0, 72, 0, False), (2, 'GF', 'グリーンフラッシュ', '#4CBB17', '気象', 9978, 1, 64, 0, False),
 (3, 'KJN', '賢者の石', '#B3001B', 'マテリアル', 9960, 2, 58, 2, False), (4, 'SNL', 'シンギュラリティ', '#7E57C2', 'マジカル', 9953, -1, 49, 0, False),
 (5, 'Ts', 'テネシン', '#2A9D8F', '元素', 9950, 0, 81, 0, False), (6, 'Og', 'オガネソン', '#2A9D8F', '元素', 9937, 3, 66, 2, False),
 (7, 'MHT', '未発売', '#C0392B', '限定', 9901, -2, 40, 1, False), (8, 'PND', 'ピンクダイヤモンド', '#F7A8C8', 'マテリアル', 9900, -5, 8, 2, False),
 (9, 'KWM', '極', '#F4C430', '等級', 9891, 1, 35, 0, False), (10, 'HHK', 'ヒヒイロカネ', '#D3381C', 'マテリアル', 9888, 0, 52, 0, False),
 (11, 'Md', 'メンデレビウム', '#2A9D8F', '元素', 9868, -1, 60, 0, False), (12, 'DVS', '開発者サイン', '#C0392B', '限定', 9860, 4, 77, 1, False),
 (13, 'Rg', 'レントゲニウム', '#2A9D8F', '元素', 9825, 0, 44, 0, False), (14, 'GR', 'ゴッドレア', '#4169E1', 'レア', 9815, -2, 30, 0, False)]
def rows(n=None):
    out = []
    for rk, ab, nm, col, grp, v, d, heat, own, ideal in R[:n]:
        out.append(dict(rk=f'{rk}位', ab=ab, name=nm, color=col, grp=grp, v=f'{v:,}',
                        d=('▲' + str(d)) if d > 0 else ('▼' + str(-d)) if d < 0 else '―', dc='#178A4E' if d > 0 else '#C73A3A' if d < 0 else '#9A9DA5',
                        heat=f'{heat}%', hc='#C73A3A' if heat >= 75 else '#D9622B',
                        own='display: block; background: #7A4A00' if own == 2 else 'display: block; background: transparent; box-shadow: inset 0 0 0 2px #7A4A00' if own == 1 else 'display: block; background: transparent',
                        ownt='デッキに入っている' if own == 2 else '持っている' if own == 1 else ''))
    return out
IDEAL = [(1, 'TCG', 'TCG、でもレアリティが多すぎる', '#FF69B4', 74), (2, '1E-3', '毛', '#34495E', 711), (3, 'KHS', 'ハラショー', '#7E57C2', 664),
         (4, 'Yi', 'ヨビ', '#34495E', 82), (5, 'OCU', 'お茶の水女子大学', '#8A3B9A', 323), (6, 'CLE', 'クリア', '#A9B7C0', 489),
         (7, 'THD', 'サンダー', '#FFD300', 402), (8, 'SEK', '世界遺産', '#C49A6C', 905)]
def ideal(lift=3):
    return [dict(n=str(n), ab=ab, name=nm, color=col, now=f'今 {now}位',
                 bg='#FFFFFF' if n == lift else 'rgba(244,243,239,.9)', sh='0 10px 24px rgba(0,0,0,.22)' if n == lift else 'none',
                 tr='translateX(6px) rotate(-1deg)' if n == lift else 'none') for n, ab, nm, col, now in IDEAL]
SEL = lambda label: f'<button style="height: 44px; border: 0; border-radius: 12px; padding: 0 12px; background: #EEECE7; color: #1B1B1F; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap">{label}<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"></path></svg></button>'
TOGGLE = lambda on, label: f'<button role="switch" aria-checked="{"true" if on else "false"}" style="height: 44px; border: 0; border-radius: 12px; padding: 0 12px; background: {"#1B1B1F" if on else "#EEECE7"}; color: {"#FFFFFF" if on else "#1B1B1F"}; font-size: 14px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px; white-space: nowrap"><span aria-hidden="true" style="width: 10px; height: 10px; border-radius: 5px; background: #7A4A00; box-shadow: 0 0 0 2px {"#FFFFFF" if on else "transparent"}"></span>{label}</button>'
SEARCH = lambda w: f'<label style="flex: {w}; min-width: 0; height: 44px; border-radius: 12px; background: #FFFFFF; box-shadow: inset 0 0 0 1.5px #DEDCD5; display: flex; align-items: center; gap: 8px; padding: 0 12px; font-size: 14px; color: #66666E"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#66666E" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4"></path></svg>名前か略号で探す</label>'
PLUS = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"></path></svg>'
GRIP = '<svg width="18" height="18" viewBox="0 0 24 24" fill="#9A9DA5" aria-hidden="true"><circle cx="9" cy="6" r="1.6"></circle><circle cx="15" cy="6" r="1.6"></circle><circle cx="9" cy="12" r="1.6"></circle><circle cx="15" cy="12" r="1.6"></circle><circle cx="9" cy="18" r="1.6"></circle><circle cx="15" cy="18" r="1.6"></circle></svg>'
GAUGE = lambda: '<span aria-hidden="true" style="flex: 1; height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><span style="display: block; width: 34%; height: 100%; border-radius: 3px; background: #7A4A00"></span></span>'
LEGEND = '<span style="display: inline-flex; align-items: center; gap: 4px"><span style="width: 10px; height: 10px; border-radius: 5px; background: #7A4A00"></span>デッキ</span><span style="display: inline-flex; align-items: center; gap: 4px"><span style="width: 10px; height: 10px; border-radius: 5px; box-shadow: inset 0 0 0 2px #7A4A00"></span>持っている</span>'
FADE = '-webkit-mask-image: linear-gradient(180deg, #000 calc(100% - 32px), transparent); mask-image: linear-gradient(180deg, #000 calc(100% - 32px), transparent)'

def pc():
    html = HEAD.format(title='相場（PC）') + f'''<div style="min-height: 860px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
{SIDE}

  <main style="flex: 999 1 640px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; align-items: baseline; gap: 12px; color: #FFFFFF; text-shadow: 0 2px 8px rgba(0,0,0,.45)"><b style="font-size: 24px; font-weight: 900">相場</b><span style="font-size: 14px">上場 1,111銘柄 ・ 第12戦のあと</span></div>
    <section aria-label="探す" style="{WHITE}; padding: 12px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap">
      {SEARCH(1)}
      {SEL('すべての系統')}
      {TOGGLE(False, '持っているカードだけ')}
      {SEL('順位の順')}
    </section>
    <div style="display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap">
      <section aria-label="順位表" style="flex: 3 1 520px; min-width: 0; {WHITE}; padding: 12px; display: flex; flex-direction: column; gap: 2px; max-height: 640px; overflow: hidden; {FADE}">
        <div style="display: flex; align-items: center; gap: 10px; padding: 4px 8px 8px; font-size: 14px; color: #66666E">
          <span style="width: 10px"></span><span style="width: 76px">順位</span><span style="flex: 1">レアリティ</span><span style="width: 72px">系統</span><span style="width: 56px; text-align: right">価値</span><span style="width: 72px">過熱度</span><span style="width: 36px"></span>
        </div>
        <sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="14">
          <div style="display: flex; align-items: center; gap: 10px; padding: 0 8px; height: 42px; border-bottom: 1px solid #E4E2DC; font-size: 14px">
            <span title="{{{{r.ownt}}}}" style="{{{{r.own}}}}; width: 10px; height: 10px; border-radius: 5px; flex: none"></span>
            <span style="width: 76px; display: flex; gap: 6px; align-items: baseline"><b style="font-size: 16px">{{{{r.rk}}}}</b><b style="font-size: 14px; color: {{{{r.dc}}}}">{{{{r.d}}}}</b></span>
            <span style="flex: 1; min-width: 0; display: flex; align-items: center; gap: 8px"><span style="width: 6px; height: 22px; border-radius: 3px; background: {{{{r.color}}}}; flex: none"></span><b style="width: 44px; flex: none">{{{{r.ab}}}}</b><span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{{{r.name}}}}</span></span>
            <span style="width: 72px; color: #66666E; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{{{r.grp}}}}</span>
            <b style="width: 56px; text-align: right">{{{{r.v}}}}</b>
            <span style="width: 72px; display: flex; align-items: center; gap: 6px"><span aria-hidden="true" style="flex: 1; height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><span style="display: block; width: {{{{r.heat}}}}; height: 100%; background: {{{{r.hc}}}}"></span></span></span>
            <button aria-label="理想の並びに入れる" style="width: 36px; height: 32px; border: 0; border-radius: 8px; background: #EEECE7; color: #1B1B1F; display: grid; place-items: center">{PLUS}</button>
          </div>
        </sc-for>
        <div style="display: flex; gap: 14px; padding: 8px; font-size: 14px; color: #66666E">{LEGEND}<span style="margin-left: auto">1〜14位 ・ 全1,111銘柄</span></div>
      </section>

      <section aria-label="理想の並び" style="flex: 2 1 340px; min-width: 0; {WHITE}; padding: 16px; display: flex; flex-direction: column; gap: 8px">
        <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">理想の並び</b><span style="font-size: 14px; color: #66666E">8種類を登録</span></div>
        <div style="display: flex; align-items: center; gap: 8px; font-size: 14px; color: #66666E">一致度{GAUGE()}<b style="color: #1B1B1F; font-size: 16px">34%</b><b style="color: #178A4E">▲2</b></div>
        <div style="font-size: 14px; color: #66666E">順位表の ＋ で入れて、左のつまみを持って並べ替える。</div>
        <sc-for list="{{{{ideal}}}}" as="i" hint-placeholder-count="8">
          <div style="display: flex; align-items: center; gap: 8px; height: 44px; padding: 0 8px; border-radius: 12px; background: {{{{i.bg}}}}; box-shadow: {{{{i.sh}}}}; transform: {{{{i.tr}}}}; font-size: 14px">
            {GRIP}
            <b style="width: 22px; text-align: right; color: #7A4A00">{{{{i.n}}}}</b>
            <span style="width: 6px; height: 22px; border-radius: 3px; background: {{{{i.color}}}}; flex: none"></span>
            <b style="width: 40px; flex: none">{{{{i.ab}}}}</b>
            <span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{{{i.name}}}}</span>
            <span style="color: #66666E; white-space: nowrap">{{{{i.now}}}}</span>
          </div>
        </sc-for>
        <div style="border-radius: 12px; border: 2px dashed #C9C9CE; height: 40px; display: grid; place-items: center; font-size: 14px; color: #66666E">ここに入れると9番目</div>
      </section>
    </div>
  </main>
</div>
'''
    vals = dict(side=side('相場'), rows=rows(), ideal=ideal(3))
    open(OUT + 'Soba.dc.html', 'w', encoding='utf-8').write(html + tail(1280, 860, vals))

def phone(tab):
    seg = f'''<div role="tablist" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4px; background: rgba(255,255,255,.88); {GL}; border-radius: 12px; padding: 4px">
      <button role="tab" aria-selected="{"true" if tab == "soba" else "false"}" style="height: 44px; border: 0; border-radius: 9px; font-size: 16px; font-weight: 700; background: {"#1B1B1F" if tab == "soba" else "transparent"}; color: {"#FFFFFF" if tab == "soba" else "#1B1B1F"}">相場</button>
      <button role="tab" aria-selected="{"true" if tab == "ideal" else "false"}" style="height: 44px; border: 0; border-radius: 9px; font-size: 16px; font-weight: 700; background: {"#1B1B1F" if tab == "ideal" else "transparent"}; color: {"#FFFFFF" if tab == "ideal" else "#1B1B1F"}">理想の並び</button>
    </div>'''
    if tab == 'soba':
        body = f'''    <section aria-label="探す" style="{WHITE}; padding: 10px; display: flex; flex-direction: column; gap: 8px">
      <div style="display: flex">{SEARCH(1)}</div>
      <div style="display: flex; gap: 6px; overflow: hidden">{TOGGLE(False, '持っているだけ')}{SEL('系統')}{SEL('順位の順')}</div>
    </section>
    <section aria-label="順位表" style="flex: 1; min-height: 0; overflow: hidden; {WHITE}; padding: 6px 10px; {FADE}">
      <sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="9">
        <div style="display: flex; align-items: center; gap: 8px; height: 54px; border-bottom: 1px solid #E4E2DC; font-size: 14px">
          <span title="{{{{r.ownt}}}}" style="{{{{r.own}}}}; width: 10px; height: 10px; border-radius: 5px; flex: none"></span>
          <span style="width: 40px; flex: none; display: flex; flex-direction: column; line-height: 1.25"><b style="font-size: 16px">{{{{r.rk}}}}</b><b style="font-size: 14px; color: {{{{r.dc}}}}">{{{{r.d}}}}</b></span>
          <span style="width: 6px; height: 34px; border-radius: 3px; background: {{{{r.color}}}}; flex: none"></span>
          <span style="flex: 1; min-width: 0; display: flex; flex-direction: column; line-height: 1.3">
            <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap"><b>{{{{r.ab}}}}</b> {{{{r.name}}}}</span>
            <span style="display: flex; align-items: center; gap: 6px; color: #66666E; white-space: nowrap">{{{{r.grp}}}}<span aria-hidden="true" style="width: 48px; height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><span style="display: block; width: {{{{r.heat}}}}; height: 100%; background: {{{{r.hc}}}}"></span></span></span>
          </span>
          <b style="width: 48px; text-align: right">{{{{r.v}}}}</b>
          <button aria-label="理想の並びに入れる" style="width: 40px; height: 40px; border: 0; border-radius: 10px; background: #EEECE7; color: #1B1B1F; display: grid; place-items: center; flex: none">{PLUS}</button>
        </div>
      </sc-for>
    </section>'''
    else:
        body = f'''    <section aria-label="理想の並び" style="flex: 1; min-height: 0; overflow: hidden; {WHITE}; padding: 14px 12px; display: flex; flex-direction: column; gap: 8px; {FADE}">
      <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">理想の並び</b><span style="font-size: 14px; color: #66666E">8種類を登録</span></div>
      <div style="display: flex; align-items: center; gap: 8px; font-size: 14px; color: #66666E">一致度{GAUGE()}<b style="color: #1B1B1F; font-size: 16px">34%</b><b style="color: #178A4E">▲2</b></div>
      <div style="font-size: 14px; color: #66666E">相場の ＋ で入れて、左のつまみを長押しして並べ替える。</div>
      <sc-for list="{{{{ideal}}}}" as="i" hint-placeholder-count="8">
        <div style="display: flex; align-items: center; gap: 8px; height: 48px; padding: 0 8px; border-radius: 12px; background: {{{{i.bg}}}}; box-shadow: {{{{i.sh}}}}; transform: {{{{i.tr}}}}; font-size: 14px">
          {GRIP}
          <b style="width: 20px; text-align: right; color: #7A4A00">{{{{i.n}}}}</b>
          <span style="width: 6px; height: 24px; border-radius: 3px; background: {{{{i.color}}}}; flex: none"></span>
          <span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap"><b>{{{{i.ab}}}}</b> {{{{i.name}}}}</span>
          <span style="color: #66666E; white-space: nowrap">{{{{i.now}}}}</span>
        </div>
      </sc-for>
    </section>'''
    html = HEAD.format(title='相場（スマホ・' + ('相場' if tab == 'soba' else '理想の並び') + '）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: #1B1B1F; display: flex; flex-direction: column; overflow: hidden; background: #C9C3B8 url('./bg-exchange-phone.jpg') center / cover no-repeat">
{PH_HEAD}
  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    {seg}
{body}
  </div>
{PH_NAV}
</div>
'''
    f = foot('相場')
    for t in f:
        if t['sh'] == 'none': t['sh'] = '0 0 0 0 transparent'
    vals = dict(rows=rows(9), ideal=ideal(3), nav=f)
    name = 'Soba-phone.dc.html' if tab == 'soba' else 'Soba-phone-ideal.dc.html'
    open(OUT + name, 'w', encoding='utf-8').write(html + tail(390, 844, vals))
pc(); phone('soba'); phone('ideal'); print('soba ok')
