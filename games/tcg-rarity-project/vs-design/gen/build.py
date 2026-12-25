# 対人モードのイメージ（キャンバス）の板を作る。1枚目 Main.dc.html は手で書いたもの
import json
P='/home/claude/vs-design/project/'
B=dict(sideb_pc='719e23aa445d1ff1c91ff34cd69dc472',sideb_ph='f8a7fc707d15d43143f5b17556986fe6',top_pc='87ccf0e991ca0b6cd9e0ab0db343c88b',top_ph='dceee26cc6b15e5741c0e0ae37e2b642',topz_ph='a791577c410f876c04154a0e319a8626',wall_pc='7fbc1adab37f3fb97c0ed07aa7892d45',wall_ph='1bb52eef789ad13c79e12876dd96060c',p1='8cba03c783678b275130a938adf7e8d0',p2='9d6e36abba4d3fb8645662424accd301',
 c0='a1491cdd0d3b32cb3e7bef1543bb7613',c1='1c0598366a9b7727ceb1bd64028b45d3',c2='e45c02584bdbc518502a90ddab62acb8',c3='d149d5797f63079993c1578d5abfdef6',c4='56b05820fbc969ae4623e4536bd23f0b',c5='ced1aa1ab39376fa34687eb6db9b8c65',c6='f669ad06cb34f7f6444c47cf4f68bae3',c7='5b804aad897a7dc3e4c2c76c16b7b272',r3='@r3',r1='@r1')
try: B.update(json.load(open('/home/claude/vs-design/gen/extra.json')))
except FileNotFoundError: pass
NM=['発売中止','神戸大学','トレンド1位','大吉','卵かけご飯','ヘビーレイン','激レア','賢者の石']
H1,H2=[0,3,4,2],[1,6,5,7]
def page(f,t,W,H,bg,body,js='return {};',state=''):
    open(P+f+'.dc.html','w',encoding='utf-8').write(f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{t}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#7A4A00}}a:hover{{color:#1B1B1F}}
</style>
</helmet>
<div style="position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #1B1B1F; font-family: 'Noto Sans JP', sans-serif; font-size: 14px; line-height: 1.5; color: #1B1B1F; font-variant-numeric: tabular-nums; word-break: auto-phrase">
{bgi(bg,W,H) if bg else ''}{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
{state}renderVals() {{ {js} }}
}}
</script>
</body>
</html>
''')
def bgi(k,W,H,x=0): return f'<img src="/_blob/{B[k]}" alt="" style="position: absolute; left: {x}px; top: 0; width: {W}px; height: {H}px; object-fit: cover">\n'
DK='background: rgba(27,27,31,.82); color: #FFFFFF; border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,.25)'
def btn(t,kind,style,fs=16,extra=''):
    c={'pri':'border: 0; background: #FFC857; color: #1B1B1F','dark':'border: 0; background: rgba(27,27,31,.82); color: #FFFFFF','line':'border: 1.5px solid #1B1B1F; background: transparent; color: #1B1B1F','wline':'border: 1.5px solid #FFFFFF; background: rgba(27,27,31,.72); color: #FFFFFF'}[kind]
    return f'<button type="button" style="box-sizing: border-box; padding: 0; border-radius: 12px; {c}; font-family: inherit; font-size: {fs}px; font-weight: {900 if fs>=24 else 700}; cursor: pointer; white-space: nowrap; {style}"{extra}>{t}</button>\n'
GEAR='<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3.2"/><path d="M10.3 3h3.4l.5 2.4 1.9.8 2-1.3 2.4 2.4-1.3 2 .8 1.9 2.4.5v.6l-2.4.5-.8 1.9 1.3 2-2.4 2.4-2-1.3-1.9.8-.5 2.4h-3.4l-.5-2.4-1.9-.8-2 1.3-2.4-2.4 1.3-2-.8-1.9L1.600 12.300v-.6l2.400-.5.8-1.900-1.300-2 2.400-2.400 2 1.300 1.900-.8z"/></svg>'
PAUSE='<svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><rect x="4" y="3" width="4" height="14" rx="1.5"/><rect x="12" y="3" width="4" height="14" rx="1.5"/></svg>'
def pause(x,y): return f'<button type="button" aria-label="一時停止" style="position: absolute; left: {x}px; top: {y}px; width: 44px; height: 44px; box-sizing: border-box; border: 0; padding: 0; display: flex; align-items: center; justify-content: center; cursor: pointer; {DK}">{PAUSE}</button>\n'
def score(a,b,style,me=0):
    dots=lambda n:'●'*n+'○'*(3-n)
    s=lambda t,on:f'<span style="color: {"#FFC857" if on else "#FFFFFF"}">{t}</span>' if 0 else f'<span>{t}</span>'
    return f'<div style="position: absolute; box-sizing: border-box; display: flex; align-items: center; justify-content: center; gap: 12px; height: 40px; padding: 0 16px; background: #1B1B1F; color: #FFFFFF; border-radius: 12px; box-shadow: 0 6px 20px rgba(0,0,0,.4); font-size: 16px; font-weight: 700; white-space: nowrap; {style}"><span>1P</span><span style="letter-spacing: 2px; color: #FFC857">{dots(a)}</span><span style="font-weight: 400; color: #A8A8AE">対</span><span style="letter-spacing: 2px; color: #FFC857">{dots(b)}</span><span>2P</span></div>\n'
def msg(t,style): return f'<div style="position: absolute; {DK}; padding: 7px 16px; font-size: 16px; font-weight: 700; white-space: nowrap; {style}">{t}</div>\n'
ARW='<svg width="22" height="16" viewBox="0 0 30 22" aria-hidden="true"><path d="M3 3 L15 18 L27 3" fill="none" stroke="#B87A00" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def hand(ids,w,gap,x,y,fs,keys=None):
    s=f'<div style="position: absolute; left: {x}px; top: {y}px; display: flex; gap: {gap}px; align-items: flex-end">\n'
    for k,i in enumerate(ids):
        key=f'<span style="min-width: 32px; height: 32px; box-sizing: border-box; display: flex; align-items: center; justify-content: center; background: #FFC857; border-radius: 8px; font-size: 16px; font-weight: 700">{keys[k]}</span>' if keys else ARW
        s+=f'<div style="width: {w}px; display: flex; flex-direction: column; align-items: center; gap: {8 if keys else 6}px">{key}<img src="/_blob/{B["c%d"%i]}" alt="{NM[i]}" style="display: block; width: {w}px; height: {round(w*1.4)}px; border-radius: {round(w*.056)}px; box-shadow: 0 6px 16px rgba(0,0,0,.28)"><span style="font-size: {fs}px; line-height: 1.5; font-weight: 700; white-space: nowrap">{NM[i]}</span></div>\n'
    return s+'</div>\n'
def turn(H,body): return f'<div style="position: absolute; left: 0; top: 0; width: 390px; height: {H}px; transform: rotate(180deg)">\n{body}</div>\n'
def tcard(k,w,x,y,win,al): 
    g='0 0 0 5px #FFC857, 0 14px 34px rgba(0,0,0,.35)' if win else '0 10px 26px rgba(0,0,0,.28)'
    return f'<img src="/_blob/{B[k]}" alt="{al}" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {round(w*1.4)}px; border-radius: {round(w*.056)}px; box-shadow: {g}{"" if win else "; filter: brightness(.72)"}">\n'
def seg(n,opts,note,w):
    s=f'<div style="display: flex; flex-direction: column; gap: 6px; text-align: left"><div style="display: flex; align-items: center; justify-content: space-between; gap: 12px"><span style="font-size: 16px; font-weight: 700">{n}</span><div role="radiogroup" aria-label="{n}" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 4px; width: {w}px; box-sizing: border-box; padding: 4px; border-radius: 12px; background: #E4E2DB">'
    for t,h,c,sh,ac in opts: s+=f'<button type="button" role="radio" aria-checked="{ac}" onClick="{h}" style="height: 44px; border: 0; padding: 0; border-radius: 8px; background: {c}; box-shadow: {sh}; color: #1B1B1F; font-family: inherit; font-size: 14px; font-weight: 700; cursor: pointer; white-space: nowrap">{t}</button>'
    return s+f'</div></div><span style="font-size: 14px; color: #66666E">{note}</span></div>\n'
def seg2(n,k,w): return seg(n,[('そのまま',f'{{{{{k}.keep}}}}',f'{{{{{k}.a}}}}',f'{{{{{k}.as}}}}',f'{{{{{k}.ax}}}}'),('シャッフル',f'{{{{{k}.mix}}}}',f'{{{{{k}.b}}}}',f'{{{{{k}.bs}}}}',f'{{{{{k}.bx}}}}')],f'{{{{{k}.note}}}}',w)
ST='state = { r: false, h: true };\n'
JS='''const seg = (k, keep, mix) => { const on = this.state[k], S = '0 1px 4px rgba(0,0,0,.18)'; return { keep: () => this.setState({ [k]: false }), mix: () => this.setState({ [k]: true }), a: on ? 'transparent' : '#FFFFFF', b: on ? '#FFFFFF' : 'transparent', as: on ? 'none' : S, bs: on ? S : 'none', ax: String(!on), bx: String(on), note: on ? mix : keep }; };
return { r: seg('r', '相場が動いた順位のまま続ける', '標準の並びに戻して、混ぜ直す'), h: seg('h', '同じ100枚で戦う', '100枚ずつ配り直す') };'''
def win(w,x,y,pad,body): return f'<section style="position: absolute; left: {x}px; top: {y}px; width: {w}px; box-sizing: border-box; padding: {pad}; background: #F4F3EF; border-radius: 12px; box-shadow: 0 24px 70px rgba(0,0,0,.55); text-align: center">\n{body}</section>\n'
def acts(a,wa,b,wb,h=52): return f'<div style="display: grid; grid-template-columns: 1fr auto 1fr; gap: 10px; align-items: center"><span></span>{btn(a,"pri",f"width: {wa}px; height: {h}px")}{btn(b,"line",f"width: {wb}px; height: {h}px; justify-self: start")}</div>\n'
scrim=lambda W,H:f'<div style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: rgba(5,6,9,.45)"></div>\n'
BD={'Main':(0,0,'1 タイトル（PC）')}
def add(f,row,ph,t,*a,**k): BD[f]=(row,ph,t); page(f,t,390 if ph else 1280,844 if ph else 800,*a,**k)
# 1 タイトル（スマホ）
T='<h1 style="position: relative; margin: 0; width: 342px; height: 224px; color: #FFFFFF; font-weight: 900; font-feature-settings: \'palt\'; white-space: nowrap; text-shadow: 0 2px 16px rgba(0,0,0,.45)">'
for l,t,z,s in ((0,-1.3,10.69,'A Trading Card Game, But There Are Way Too Many Rarities'),(-1.6,11.5,53.44,'TCG'),(105.2,43.3,19.37,'トレーディングカードゲーム、'),(-.6,92.8,29.39,'でも'),(54.4,70.3,53.44,'レアリティが'),(-4.2,127,94.18,'多すぎる')):
    T+=f'<span style="position: absolute; left: {l}px; top: {t}px; font-size: {z}px; line-height: 1{"; font-weight: 700; color: #D7D7DC" if z<11 else "; color: #FFC857" if z>90 else ""}">{s}</span>'
b3=''.join(btn(t,k,'width: 342px; height: 56px',24) for t,k in (('つづきから','pri'),('はじめから','wline'),('対人モード','wline')))
add('Title-phone',0,1,'1 タイトル（スマホ）','wall_ph',f'<div style="position: absolute; left: 24px; top: 183px; width: 342px; display: flex; flex-direction: column; gap: 30px">\n{T}</h1>\n<div style="display: flex; flex-direction: column; gap: 12px">\n{b3}</div>\n</div>')
# 2 対人のホーム
HB=(btn('対戦する','pri','position: absolute; left: 500px; top: 700px; width: 280px; height: 60px; box-shadow: 0 6px 20px rgba(0,0,0,.35)',24)+btn('設定','dark','position: absolute; left: 792px; top: 700px; width: 88px; height: 60px'),btn('対戦する','pri','position: absolute; left: 85px; top: 752px; width: 220px; height: 60px; box-shadow: 0 6px 20px rgba(0,0,0,.35)',24)+btn(GEAR,'dark','position: absolute; left: 317px; top: 752px; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center',16,' aria-label="設定"'))
add('Home',1,0,'2 対人のホーム（PC）','mon_pc',HB[0]); add('Home-phone',1,1,'2 対人のホーム（スマホ）','mon_ph',HB[1])
AT={} # 背景の4案（カードの看板・山・相手・壁）は没。板は old/bg4/
# スマホの点は、一時停止の反対側（右）のまん中に、横向きで1つ。1Pの側が下
# 文字（1P・対・2P）だけは、さらに180度回す（ユーザーの指定）
SIDE=lambda a,b:score(a,b,'left: 358px; top: 422px; transform: translate(-50%, -50%) rotate(-90deg)').replace('<span>','<span style="transform: rotate(180deg)">').replace('<span style="font-weight: 400; color: #A8A8AE">','<span style="font-weight: 400; color: #A8A8AE; transform: rotate(180deg)">')
# 3 カードを選ぶ
cw=142
half=lambda x,ids,keys:msg('出したいカードを選べ！',f'left: {x+318}px; top: 436px; transform: translateX(-50%)')+hand(ids,cw,10,x+319-(cw*4+30)//2,506,14,keys)
add('Choose',2,0,'3 カードを選ぶ（PC）',None,bgi('p1',638,800)+bgi('p2',638,800,642)+half(0,H1,'1234')+half(642,H2,'7890')+score(1,1,'left: 640px; top: 12px; transform: translateX(-50%)')+pause(12,12))
ph=lambda ids:'<div style="position: absolute; left: 0; top: 668px; width: 390px; height: 176px; background: rgba(27,27,31,.82)"></div>\n'+msg('出したいカードを選べ！','left: 195px; top: 598px; transform: translateX(-50%)')+hand(ids,86,6,14,646,12).replace('font-size: 12px;','font-size: 12px; color: #FFFFFF;')
add('Choose-phone',2,1,'3 カードを選ぶ（スマホ）','top_ph',ph(H1)+turn(844,ph(H2))+pause(12,400)+SIDE(1,1))
# 4 めくったところ
def cmpb(style,me=None): # me＝自分のカード。1人用と同じく名前を金色に
    g=lambda n:f'<span style="color: #FFC857">{n}</span>' if n==me else n
    return f'<div style="position: absolute; {DK}; padding: 7px 16px; font-size: 16px; font-weight: 700; white-space: nowrap; {style}">{g("神戸大学")} ＞ {g("大吉")}</div>\n'
def tag(t,x,y): return f'<div style="position: absolute; left: {x}px; top: {y}px; transform: translateX(-50%); font-size: 24px; font-weight: 900; line-height: 1.35">{t}</div>\n'
add('Reveal',3,0,'4 めくったところ（PC）','top_pc',tag('1P',384,142)+tag('2P',896,142)+tcard('r3',300,234,190,False,'大吉 550位')+tcard('r1',300,746,190,True,'神戸大学 291位')+cmpb('left: 640px; top: 400px; transform: translate(-50%, -50%)')+msg('2Pに1点','left: 640px; top: 64px; transform: translateX(-50%)')+score(1,2,'left: 640px; top: 12px; transform: translateX(-50%)')+pause(12,12))
rh=lambda w,wa,ww:tcard(w,230,80,438,ww,wa)+cmpb('left: 195px; top: 780px; transform: translateX(-50%)',wa.split()[0])
add('Reveal-phone',3,1,'4 めくったところ（スマホ）','topz_ph',rh('r3','大吉 550位',False)+turn(844,rh('r1','神戸大学 291位',True))+pause(12,400)+SIDE(1,2))
# 5 対戦のあと
res=lambda a,b:f'<h2 style="margin: 0; font-size: 40px; font-weight: 900; line-height: 1.1">{a}</h2><p style="margin: 0; font-size: 16px; color: #66666E">{b}</p>\n'
wb=lambda w,wa,wb_:f'<div style="display: flex; flex-direction: column; gap: 4px; margin-bottom: 20px">{res("1Pの勝ち！","3 対 2")}</div><div style="display: flex; flex-direction: column; gap: 16px; margin-bottom: 22px">{seg2("標準順位","r",w)}{seg2("手札","h",w)}</div>{acts("次の対戦",wa,"ホームへ",wb_)}'
add('After',4,0,'5 対戦のあと（PC）','mon_pc',scrim(1280,800)+win(520,380,316,'26px 28px',wb(250,160,96)),js=JS,state=ST)
add('After-phone',4,1,'5 対戦のあと（スマホ）','mon_ph',scrim(390,844)+turn(844,f'<div style="position: absolute; left: 195px; top: 704px; transform: translateX(-50%); padding: 14px 26px 16px; background: #F4F3EF; border-radius: 12px; box-shadow: 0 24px 70px rgba(0,0,0,.55); text-align: center; white-space: nowrap">{res("1Pの勝ち！","3 対 2")}</div>\n')+win(358,16,246,'22px 18px',wb(200,138,80)),js=JS,state=ST)
# 6 設定
SG=lambda w:seg('見た目',[('ライト','{{t.keep}}','{{t.a}}','{{t.as}}','{{t.ax}}'),('ダーク','{{t.mix}}','{{t.b}}','{{t.bs}}','{{t.bx}}')],'',w).replace('<span style="font-size: 14px; color: #66666E"></span>','')
J6="const on = this.state.t, S = '0 1px 4px rgba(0,0,0,.18)'; return { t: { keep: () => this.setState({ t: false }), mix: () => this.setState({ t: true }), a: on ? 'transparent' : '#FFFFFF', b: on ? '#FFFFFF' : 'transparent', as: on ? 'none' : S, bs: on ? S : 'none', ax: String(!on), bx: String(on) } };"
sb=lambda w,a,b:f'<h2 style="margin: 0 0 18px; font-size: 24px; font-weight: 900; line-height: 1.35">設定</h2><div style="margin-bottom: 22px">{SG(w)}</div>{acts("閉じる",a,"タイトルへ",b)}'
add('Settings',5,0,'6 設定（PC）','mon_pc',scrim(1280,800)+win(460,410,316,'24px 28px',sb(230,140,104)),js=J6,state='state = { t: false };\n')
add('Settings-phone',5,1,'6 設定（スマホ）','mon_ph',scrim(390,844)+win(358,16,424,'22px 18px',sb(200,110,96)),js=J6,state='state = { t: false };\n')
c=json.load(open(P+'canvas.json')); c['boards']={}; c['order']=[]
for f,(r,p,t) in BD.items():
    k=f+'.dc.html'; c['boards'][k]={'x':(1360 if p else 0)+AT.get(f,0),'y':r*964,'w':390 if p else 1280,'h':844 if p else 800,'title':t}; c['order'].append(k)
    if f[:3] in('Aft','Set'): c['boards'][k]['is_interactive']=True
c['notes'].pop('bgT',None)
json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump(B,open('/home/claude/vs-design/gen/blobs.json','w'))
