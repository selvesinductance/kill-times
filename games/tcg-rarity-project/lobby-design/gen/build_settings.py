# 設定の画面（PC・スマホ・スマホのダーク）を作る
import json
from build_log import HEAD, tail, ICON, GEAR, side
OUT = '/home/claude/lobby-design/project/'
T = {
 'light': dict(panel='rgba(255,255,255,.88)', text='#1B1B1F', sub='#66666E', seg='#EEECE7', segOn='#FFFFFF', segOnFg='#1B1B1F', segFg='#66666E', line='#E4E2DC',
               danger='#C73A3A', dangerBg='rgba(255,255,255,.6)', keep='#F4F3EF', lose='#FBE3E0', loseFg='#1B1B1F', foot='rgba(255,255,255,.90)', over='', btn='#EEECE7', btnFg='#1B1B1F'),
 'dark': dict(panel='rgba(27,27,31,.84)', text='#FFFFFF', sub='#C9C9CE', seg='#34343B', segOn='#F4F3EF', segOnFg='#1B1B1F', segFg='#C9C9CE', line='#3A3A42',
              danger='#FF8A80', dangerBg='rgba(255,255,255,.04)', keep='#2E3138', lose='#4A3033', loseFg='#FFFFFF', foot='rgba(27,27,31,.90)', over='linear-gradient(rgba(10,10,14,.45), rgba(10,10,14,.45)), ', btn='#34343B', btnFg='#FFFFFF'),
}
GL = 'backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: 0 8px 24px rgba(0,0,0,.14)'
FREQ = ['なし', '少なめ', 'ふつう', '多め', 'カオス']
def seg(t, items, on, h):
    out = []
    for it in items:
        sel = it == on
        out.append(f'<button role="radio" aria-checked="{"true" if sel else "false"}" style="height: {h}px; border: 0; border-radius: 9px; font-size: {14 if h < 44 else 16}px; font-weight: 700; '
                   f'background: {t["segOn"] if sel else "transparent"}; color: {t["segOnFg"] if sel else t["segFg"]}; box-shadow: {"0 1px 4px rgba(0,0,0,.18)" if sel else "none"}">{it}</button>')
    return f'<div role="radiogroup" style="display: grid; grid-template-columns: repeat({len(items)}, minmax(0, 1fr)); gap: 4px; background: {t["seg"]}; border-radius: 12px; padding: 4px">' + ''.join(out) + '</div>'
def sections(t, theme, phone):
    h = 40 if phone else 44
    P = f'background: {t["panel"]}; {GL}; border-radius: 12px; padding: {"14px 16px" if phone else "20px 24px"}; display: flex; flex-direction: column; gap: 10px'
    lose = ['持っているカードとデッキ', '相場（順位は最初から）', 'ログ']
    keep = ['お金', '図鑑', '実績', '理想の並び', 'この設定']
    chips = lambda xs, bg, fg: ''.join(f'<span style="border-radius: 12px; padding: 3px 10px; background: {bg}; color: {fg}; font-size: 14px; white-space: nowrap">{x}</span>' for x in xs)
    return f'''
    <section aria-label="見た目" style="{P}">
      <b style="font-size: 16px">見た目</b>
      {seg(t, ['ライト', 'ダーク'], 'ダーク' if theme == 'dark' else 'ライト', h)}
    </section>
    <section aria-label="急変の頻度" style="{P}">
      <div style="display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap"><b style="font-size: 16px">急変の頻度</b><span style="font-size: 14px; color: {t["sub"]}">変えると次の対戦から</span></div>
      {seg(t, FREQ, 'ふつう', h)}
      <div style="font-size: 14px; color: {t["text"]}"><b>ふつう</b>：対戦3回に1回くらい、相場に急変が起きる（バブル崩壊・急騰・系統の暴落と高騰）。</div>
    </section>
    <section aria-label="リセット" style="{P}">
      <b style="font-size: 16px">リセット</b>
      <div style="font-size: 14px; color: {t["text"]}">ドラフトからやり直す。</div>
      <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 6px"><span style="font-size: 14px; color: {t["sub"]}; width: 56px">消える</span>{chips(lose, t["lose"], t["loseFg"])}</div>
      <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 6px"><span style="font-size: 14px; color: {t["sub"]}; width: 56px">残る</span>{chips(keep, t["keep"], t["text"])}</div>
      <button style="align-self: {"stretch" if phone else "flex-start"}; margin-top: 4px; height: 48px; padding: 0 24px; border-radius: 12px; border: 2px solid {t["danger"]}; background: {t["dangerBg"]}; color: {t["danger"]}; font-size: 16px; font-weight: 700">リセットする</button>
      <div style="font-size: 14px; color: {t["sub"]}">押すと、本当にやり直すか確かめる窓が出る。</div>
    </section>'''
def pc():
    t = T['light']
    html = HEAD.format(title='設定（PC）') + f'''<div style="min-height: 720px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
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
  <main style="flex: 999 1 640px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 16px; max-width: 760px">
    <b style="font-size: 24px; font-weight: 900; color: #FFFFFF; text-shadow: 0 2px 8px rgba(0,0,0,.45)">設定</b>
    {sections(t, 'light', False)}
  </main>
</div>
'''
    open(OUT + 'Settings.dc.html', 'w', encoding='utf-8').write(html + tail(1280, 720, dict(side=side('設定'))))
def phone(theme):
    t = T[theme]
    nav = []
    for l in ('ログ', '相場', 'ホーム', 'デッキ', '市場'):
        home = l == 'ホーム'
        nav.append(f'''<button style="height: {68 if home else 56}px; margin-top: {-22 if home else 0}px; border: 0; border-radius: 12px; background: {t["panel"] if not home else ("#FFFFFF" if theme == "light" else "#34343B")}; color: {t["text"]}; box-shadow: {"0 8px 20px rgba(0,0,0,.30), inset 0 0 0 1.5px " + ("#1B1B1F" if theme == "light" else "#6A6A74") if home else "none"}; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; font-size: 14px; font-weight: {900 if home else 700}{"; background: transparent" if not home else ""}">
        <svg width="{26 if home else 22}" height="{26 if home else 22}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ICON[l]}"></path></svg>{l}
      </button>''')
    html = HEAD.format(title=f'設定（スマホ・{"ダーク" if theme == "dark" else "ライト"}）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: {t["text"]}; display: flex; flex-direction: column; overflow: hidden; background: {t["over"]}url('./bg-exchange-phone.jpg') center / cover no-repeat #C9C3B8">
  <div style="display: flex; gap: 8px; margin: 12px 12px 0">
    <header style="flex: 1; min-width: 0; min-height: 84px; box-sizing: border-box; display: flex; align-items: center; padding: 8px 16px; background: {t["panel"]}; {GL}; border-radius: 12px">
      <b style="font-size: 24px; font-weight: 900">設定</b>
    </header>
    <button aria-label="設定を閉じる" style="width: 84px; flex: none; border: 0; border-radius: 12px; background: {t["panel"]}; {GL}; color: {t["text"]}; display: grid; place-items: center">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg>
    </button>
  </div>
  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    {sections(t, theme, True)}
  </div>
  <nav aria-label="ロビーの画面" style="display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 4px; align-items: end; background: {t["foot"]}; backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); padding: 6px 8px 18px">
      {''.join(nav)}
  </nav>
</div>
'''
    name = 'Settings-phone.dc.html' if theme == 'light' else 'Settings-phone-dark.dc.html'
    open(OUT + name, 'w', encoding='utf-8').write(html + tail(390, 844, {}))
pc(); phone('light'); phone('dark'); print('ok')
