# デッキの画面（PC：左右に分けて移す／スマホ：行ごとの切り替え）と図鑑（PC・スマホ）を作る
import json
from build_log import HEAD, tail, side, foot
from build_soba import SIDE, PH_HEAD, PH_NAV, SEARCH, SEL, TOGGLE, GL, WHITE, FADE, GAUGE, OUT
def fmt(v): return f'{v:,}'
C = {  # 略号: (名前, 色, 系統, 順位, 価値, 動き)
 'KJN': ('賢者の石', '#B3001B', 'マテリアル', 3, 9960, 2), 'Og': ('オガネソン', '#2A9D8F', '元素', 6, 9937, 3), 'PND': ('ピンクダイヤモンド', '#F7A8C8', 'マテリアル', 8, 9900, -5),
 'TCG': ('TCG、でもレアリティが多すぎる', '#FF69B4', '変なレア', 74, 8874, 33), 'Yi': ('ヨビ', '#34495E', '大きい概念', 82, 8807, 30), 'SSRK': ('SSランク', '#F4C430', '等級', 95, 8701, 22),
 'ST7': ('★7', '#F4C430', '等級', 243, 7301, 15), 'EC': ('エラーカード', '#C0392B', '限定', 271, 7109, 15), 'OCU': ('お茶の水女子大学', '#8A3B9A', '大学', 323, 6667, 27),
 'THD': ('サンダー', '#FFD300', '気象', 402, 6120, 4), 'CLE': ('クリア', '#A9B7C0', '特別仕様', 489, 5512, -3), 'TRP': ('トランスペアレント', '#A9B7C0', '色', 512, 5445, 20),
 'KHS': ('ハラショー', '#7E57C2', 'コンプリメント', 664, 4615, 140), '1E-3': ('毛', '#34495E', '小さい概念', 711, 4334, -17),
 'MHT': ('未発売', '#C0392B', '限定', 7, 9901, -2), 'DVS': ('開発者サイン', '#C0392B', '限定', 12, 9860, 4), 'OKO6': ('激おこスティックファイナリアリティぷんぷんドリーム', '#2ECC71', 'ネットミーム', 233, 7388, 0),
 'HTB': ('発売中止', '#C0392B', '限定', 640, 4702, -8)}
def row(ab, on=None, hi=False):
    nm, col, grp, rk, v, d = C[ab]
    return dict(ab=ab, name=nm, color=col, grp=grp, rk=f'{rk}位', v=fmt(v),
                d=('▲' + str(d)) if d > 0 else ('▼' + str(-d)) if d < 0 else '―', dc='#178A4E' if d > 0 else '#C73A3A' if d < 0 else '#9A9DA5',
                tr='#7A4A00' if on else '#C9C9CE', kx='20px' if on else '2px', on='true' if on else 'false',
                bg='#FFFFFF' if hi else 'transparent', sh='0 10px 24px rgba(0,0,0,.22)' if hi else 'none', tf='translateX(-8px) rotate(-1deg)' if hi else 'none')
DECK = ['KJN', 'Og', 'PND', 'TCG', 'Yi', 'SSRK', 'ST7', 'EC', 'OCU', 'THD', 'CLE', 'TRP', 'KHS', '1E-3']
OUTS = ['MHT', 'DVS', 'OKO6', 'HTB']
ARROW = lambda d: f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="{"M12 5v14M5 12h14" if d == "r" else "M5 12h14"}"></path></svg>'  # ＋で入れる、−で外す
def segm(on, phone=False):
    h = 44
    b = lambda l, sel: f'<button role="tab" aria-selected="{"true" if sel else "false"}" style="height: {h}px; border: 0; border-radius: 9px; font-size: 16px; font-weight: 700; background: {"#1B1B1F" if sel else "transparent"}; color: {"#FFFFFF" if sel else "#1B1B1F"}">{l}</button>'
    w = '' if phone else 'width: 360px; '
    return f'<div role="tablist" style="{w}display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4px; background: rgba(255,255,255,.88); {GL}; border-radius: 12px; padding: 4px">{b("デッキ", on == "deck")}{b("図鑑", on == "zukan")}</div>'
CHIP = lambda l, sel: f'<button style="height: 40px; border: 0; border-radius: 12px; padding: 0 12px; font-size: 14px; font-weight: 700; white-space: nowrap; background: {"#1B1B1F" if sel else "#EEECE7"}; color: {"#FFFFFF" if sel else "#1B1B1F"}">{l}</button>'
SAVE = '<button style="height: 40px; border: 0; border-radius: 12px; padding: 0 12px; font-size: 14px; font-weight: 700; white-space: nowrap; background: transparent; color: #7A4A00; box-shadow: inset 0 0 0 1.5px #7A4A00">＋ 今の組み合わせを保存</button>'
ALLBTN = '<button style="height: 40px; border: 0; border-radius: 12px; padding: 0 14px; font-size: 14px; font-weight: 700; white-space: nowrap; background: #EEECE7; color: #1B1B1F">すべて編成</button>'
COUNT = lambda big: f'<div style="display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap"><b style="font-size: {big}px; font-weight: 900">デッキ 37枚</b><span style="font-size: 14px; color: #66666E">8〜100枚</span><span style="font-size: 14px; color: #66666E">・ 価値の合計 <b style="color: #1B1B1F; font-size: 16px">224,310</b></span></div>'

def deck_pc():
    rowtpl = lambda lst, dir: f'''<sc-for list="{{{{{lst}}}}}" as="r" hint-placeholder-count="8">
          <div style="display: flex; align-items: center; gap: 8px; height: 44px; padding: 0 8px; border-radius: 12px; background: {{{{r.bg}}}}; box-shadow: {{{{r.sh}}}}; transform: {{{{r.tf}}}}; border-bottom: 1px solid #E4E2DC; font-size: 14px">
            <span style="width: 6px; height: 22px; border-radius: 3px; background: {{{{r.color}}}}; flex: none"></span>
            <b style="width: 44px; flex: none">{{{{r.ab}}}}</b>
            <span style="flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{{{r.name}}}}</span>
            <span style="width: 92px; display: flex; gap: 6px; justify-content: flex-end; align-items: baseline"><b>{{{{r.rk}}}}</b><b style="color: {{{{r.dc}}}}">{{{{r.d}}}}</b></span>
            <b style="width: 52px; text-align: right">{{{{r.v}}}}</b>
            <button aria-label="{"デッキに入れる" if dir == "r" else "デッキから外す"}" style="width: 36px; height: 32px; border: 0; border-radius: 8px; background: #EEECE7; color: #1B1B1F; display: grid; place-items: center">{ARROW(dir)}</button>
          </div>
        </sc-for>'''
    html = HEAD.format(title='デッキ（PC）') + f'''<div style="min-height: 880px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
{SIDE}

  <main style="flex: 999 1 640px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 14px">
    {segm('deck')}
    <section aria-label="デッキの枚数と組み合わせ" style="{WHITE}; padding: 14px 16px; display: flex; flex-direction: column; gap: 10px">
      <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap">{COUNT(24)}<span style="margin-left: auto"></span>{ALLBTN}</div>
      <div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap"><span style="font-size: 14px; color: #66666E; margin-right: 4px">保存した組み合わせ</span>{CHIP('戦う用', True)}{CHIP('値上がり待ち', False)}{SAVE}</div>
    </section>
    <section aria-label="探す" style="{WHITE}; padding: 12px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap">
      {SEARCH(1)}
      {SEL('すべての系統')}
      {SEL('順位の順')}
    </section>
    <div style="display: flex; gap: 16px; align-items: flex-start; flex-wrap: wrap">
      <section aria-label="持っているだけのカード" style="flex: 1 1 380px; min-width: 0; {WHITE}; padding: 12px; display: flex; flex-direction: column; gap: 2px">
        <div style="display: flex; align-items: baseline; gap: 8px; padding: 4px 8px 6px"><b style="font-size: 16px">持っているだけ</b><span style="font-size: 14px; color: #66666E">4枚 ・ ＋でデッキに入れる（ドラッグでも）</span></div>
        {rowtpl('outs', 'r')}
      </section>
      <section aria-label="デッキ" style="flex: 1 1 380px; min-width: 0; {WHITE}; padding: 12px; display: flex; flex-direction: column; gap: 2px; max-height: 520px; overflow: hidden; {FADE}">
        <div style="display: flex; align-items: baseline; gap: 8px; padding: 4px 8px 6px"><b style="font-size: 16px">デッキ</b><span style="font-size: 14px; color: #66666E">37枚 ・ −で外す</span></div>
        {rowtpl('deck', 'l')}
      </section>
    </div>
  </main>
</div>
'''
    outs = [row(a, hi=(a == 'DVS')) for a in OUTS]
    vals = dict(side=side('デッキ'), outs=outs, deck=[row(a, True) for a in DECK[:11]])
    open(OUT + 'Deck.dc.html', 'w', encoding='utf-8').write(html + tail(1280, 880, vals))

def deck_phone():
    html = HEAD.format(title='デッキ（スマホ）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: #1B1B1F; display: flex; flex-direction: column; overflow: hidden; background: #C9C3B8 url('./bg-exchange-phone.jpg') center / cover no-repeat">
{PH_HEAD}
  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    {segm('deck', True)}
    <section aria-label="デッキの枚数と組み合わせ" style="{WHITE}; padding: 10px 12px; display: flex; flex-direction: column; gap: 8px">
      <div style="display: flex; align-items: center; gap: 8px"><div style="display: flex; flex-direction: column"><span style="white-space: nowrap"><b style="font-size: 16px">デッキ 37枚</b> <span style="font-size: 14px; color: #66666E">8〜100枚</span></span><span style="font-size: 14px; color: #66666E; white-space: nowrap">価値の合計 <b style="color: #1B1B1F; font-size: 16px">224,310</b></span></div><span style="margin-left: auto"></span>{ALLBTN}</div>
      <div style="display: flex; gap: 6px; overflow: hidden">{CHIP('戦う用', True)}{CHIP('値上がり待ち', False)}{SAVE.replace('＋ 今の組み合わせを保存', '＋ 保存')}</div>
    </section>
    <section aria-label="探す" style="{WHITE}; padding: 10px; display: flex; flex-direction: column; gap: 8px">
      <div style="display: flex">{SEARCH(1)}</div>
      <div style="display: flex; gap: 6px; overflow: hidden">{SEL('すべて')}{SEL('系統')}{SEL('順位の順')}</div>
    </section>
    <section aria-label="持っているカード" style="flex: 1; min-height: 0; overflow: hidden; {WHITE}; padding: 4px 10px; {FADE}">
      <sc-for list="{{{{rows}}}}" as="r" hint-placeholder-count="8">
        <div style="display: flex; align-items: center; gap: 8px; height: 52px; border-bottom: 1px solid #E4E2DC; font-size: 14px">
          <span style="width: 6px; height: 30px; border-radius: 3px; background: {{{{r.color}}}}; flex: none"></span>
          <span style="flex: 1; min-width: 0; display: flex; flex-direction: column; line-height: 1.3">
            <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap"><b>{{{{r.ab}}}}</b> {{{{r.name}}}}</span>
            <span style="color: #66666E; white-space: nowrap"><b style="color: #1B1B1F">{{{{r.rk}}}}</b> <b style="color: {{{{r.dc}}}}">{{{{r.d}}}}</b> ・ {{{{r.v}}}}</span>
          </span>
          <button role="switch" aria-checked="{{{{r.on}}}}" aria-label="デッキに入れる" style="width: 52px; height: 32px; border: 0; border-radius: 16px; background: {{{{r.tr}}}}; position: relative; flex: none"><span style="position: absolute; top: 2px; left: {{{{r.kx}}}}; width: 28px; height: 28px; border-radius: 14px; background: #FFFFFF; box-shadow: 0 1px 4px rgba(0,0,0,.25)"></span></button>
        </div>
      </sc-for>
    </section>
  </div>
{PH_NAV}
</div>
'''
    order = ['KJN', 'Og', 'MHT', 'PND', 'DVS', 'TCG', 'Yi', 'SSRK']
    f = foot('デッキ')
    for t in f:
        if t['sh'] == 'none': t['sh'] = '0 0 0 0 transparent'
    vals = dict(rows=[row(a, a in DECK) for a in order], nav=f)
    open(OUT + 'Deck-phone.dc.html', 'w', encoding='utf-8').write(html + tail(390, 844, vals))

# 図鑑：元素と気象の一部を見本に。持ったことのあるものは表、ないものは裏で「？？？」
EL = [('H1', 'ハイドロゲン'), ('He', 'ヘリウム'), ('Li', 'リチウム'), ('Be', 'ベリリウム'), ('B', 'ボロン'), ('C6', 'カーボン'), ('N7', 'ナイトロジェン'), ('O8', 'オキシジェン'),
      ('F9', 'フルオリン'), ('Ne', 'ネオン'), ('Na', 'ナトリウム'), ('Mg', 'マグネシウム'), ('Al', 'アルミニウム'), ('Si', 'シリコン'), ('P15', 'リン'), ('S16', 'サルファー')]
EL_OWN = {'He', 'C6', 'Ne', 'Na', 'Si'}
WE = [('CSY', 'クリアスカイ', '#87CEEB'), ('USG', '薄曇り', '#87CEEB'), ('LRN', 'ライトレイン', '#87CEEB'), ('HRN', 'ヘビーレイン', '#87CEEB'),
      ('THS', 'サンダーストーム', '#FFD300'), ('HVS', 'ヘビースノー', '#F5F8FA'), ('SLE', 'スリート', '#87CEEB'), ('ARA', 'あられ', '#87CEEB')]
WE_OWN = {'CSY', 'THS', 'ARA'}
def cards(items, owned, col=None):
    out = []
    for it in items:
        ab, nm = it[0], it[1]; c = col or it[2]
        if ab in owned:
            out.append(dict(face='display: flex', back='display: none', ab=ab, name=nm, color=c))
        else:
            out.append(dict(face='display: none', back='display: block', ab='', name='？？？', color=c))
    return out
CARD = lambda lst, w, h: f'''<sc-for list="{{{{{lst}}}}}" as="c" hint-placeholder-count="8">
          <div style="display: flex; flex-direction: column; align-items: center; gap: 4px; min-width: 0">
            <div style="{{{{c.face}}}}; width: {w}px; height: {h}px; background: #FFFFFF; border: 1px solid #DEDCD5; border-radius: 5px; flex-direction: column; overflow: hidden; box-sizing: border-box">
              <div style="height: 5px; background: {{{{c.color}}}}"></div>
              <div style="flex: 1; display: grid; place-items: center; font-size: 15px; font-weight: 900; color: {{{{c.color}}}}; -webkit-text-stroke: .8px #8A8A90">{{{{c.ab}}}}</div>
            </div>
            <div style="{{{{c.back}}}}; width: {w}px; height: {h}px; border-radius: 5px; background: #1B1B1F url('./card-back.png') center / 100% 100% no-repeat; opacity: .9"></div>
            <span style="width: 100%; font-size: 14px; text-align: center; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{{{{c.name}}}}</span>
          </div>
        </sc-for>'''
PROG = lambda: f'''<div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">図鑑</b><b style="font-size: 24px; font-weight: 900">183</b><span style="font-size: 14px; color: #66666E">/ 1,111 ・ 16%</span></div>
      <div aria-hidden="true" style="height: 6px; border-radius: 3px; background: #E4E2DC; overflow: hidden"><div style="width: 16%; height: 100%; border-radius: 3px; background: #7A4A00"></div></div>'''
def zukan_pc():
    sec = lambda title, cnt, lst, cols: f'''<section style="{WHITE}; padding: 14px 16px; display: flex; flex-direction: column; gap: 10px">
      <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">{title}</b><span style="font-size: 14px; color: #66666E">{cnt}</span></div>
      <div style="display: grid; grid-template-columns: repeat({cols}, minmax(0, 1fr)); gap: 10px 8px">
        {CARD(lst, 60, 84)}
      </div>
    </section>'''
    html = HEAD.format(title='図鑑（PC）') + f'''<div style="min-height: 780px; color: #1B1B1F; display: flex; flex-wrap: wrap; background: #C9C3B8 url('./bg-exchange-pc.jpg') center / cover no-repeat">
{SIDE}

  <main style="flex: 999 1 640px; min-width: 0; padding: 24px; display: flex; flex-direction: column; gap: 14px">
    {segm('zukan')}
    <section aria-label="図鑑の進みぐあい" style="{WHITE}; padding: 14px 16px; display: flex; flex-direction: column; gap: 8px">
      {PROG()}
    </section>
    <section aria-label="探す" style="{WHITE}; padding: 12px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap">
      {SEARCH(1)}
      {SEL('すべての系統')}
      {TOGGLE(False, '持ったことのあるものだけ')}
    </section>
    {sec('元素', '23 / 118', 'el', 8)}
    {sec('気象', '9 / 59', 'we', 8)}
  </main>
</div>
'''
    vals = dict(side=side('デッキ'), el=cards(EL, EL_OWN, '#2A9D8F'), we=cards(WE, WE_OWN))
    open(OUT + 'Zukan.dc.html', 'w', encoding='utf-8').write(html + tail(1280, 780, vals))
def zukan_phone():
    html = HEAD.format(title='図鑑（スマホ）') + f'''<div style="width: 390px; height: 844px; box-sizing: border-box; color: #1B1B1F; display: flex; flex-direction: column; overflow: hidden; background: #C9C3B8 url('./bg-exchange-phone.jpg') center / cover no-repeat">
{PH_HEAD}
  <div style="flex: 1; min-height: 0; overflow: hidden; padding: 10px 12px; display: flex; flex-direction: column; gap: 10px">
    {segm('zukan', True)}
    <section aria-label="図鑑の進みぐあい" style="{WHITE}; padding: 10px 12px; display: flex; flex-direction: column; gap: 8px">
      {PROG()}
      <div style="display: flex; gap: 6px; overflow: hidden">{SEL('すべての系統')}{TOGGLE(False, '持ったことのあるものだけ')}</div>
    </section>
    <section style="flex: 1; min-height: 0; overflow: hidden; {WHITE}; padding: 12px; display: flex; flex-direction: column; gap: 10px; {FADE}">
      <div style="display: flex; align-items: baseline; gap: 8px"><b style="font-size: 16px">元素</b><span style="font-size: 14px; color: #66666E">23 / 118</span></div>
      <div style="display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px 6px">
        {CARD('el', 62, 87)}
      </div>
    </section>
  </div>
{PH_NAV}
</div>
'''
    f = foot('デッキ')
    for t in f:
        if t['sh'] == 'none': t['sh'] = '0 0 0 0 transparent'
    vals = dict(el=cards(EL[:16], EL_OWN, '#2A9D8F'), nav=f)
    open(OUT + 'Zukan-phone.dc.html', 'w', encoding='utf-8').write(html + tail(390, 844, vals))
deck_pc(); deck_phone(); zukan_pc(); zukan_phone(); print('deck ok')
