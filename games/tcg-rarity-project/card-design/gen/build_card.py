# カードのくわしい説明の案（4案×PC・スマホ）のボードを作る。色と文字と角丸は head.html の決まり（40・24・16・14・12px、12px・8px・カードは幅の5.6%）
import json
P='/home/claude/card-design/project/'
B=dict(pc='57f869d02876e126455ca9383277551f',ph='343d8e4014d935e144fe12f5b64722d3',card='ff559bfd5dd1150f934656ea7202927c',pcn='a215d148bcafa9ab47e8236e6e3d2786',phs='eb426fbac183c9ea01a4a96f34731669')
MUT,UP,LINE='#66666E','#178A4E','#DEDCD5'
BTN="font: 700 16px 'Noto Sans JP', sans-serif; cursor: pointer; border: 0; border-radius: 12px; height: 44px"
def page(f,t,W,H,bg,scrim,body):
    sc=f'<div style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: rgba(5,6,9,.6)"></div>\n' if scrim else ''
    open(P+f,'w',encoding='utf-8').write(f'''<!doctype html>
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
<div style="position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #C9C3B8; font-family: 'Noto Sans JP', sans-serif; font-size: 14px; line-height: 1.5; color: #1B1B1F; font-variant-numeric: tabular-nums; word-break: auto-phrase">
<img src="/_blob/{B[bg]}" alt="" style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px">
{sc}{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
''')
def win(x,y,w,pad,gap,inner): return f'<section aria-label="発売中止" style="position: absolute; left: {x}px; top: {y}px; width: {w}px; box-sizing: border-box; padding: {pad}px; border-radius: 12px; background: #F4F3EF; box-shadow: 0 24px 70px rgba(0,0,0,.4); display: flex; flex-direction: column; gap: {gap}px">\n{inner}\n</section>'
def card(w,tag=True):
    h=round(w*1.4); s=f'\n<span style="position: absolute; left: 0; right: 0; bottom: {round(h*.162)}px; margin: 0 auto; width: fit-content; padding: 2px 8px; border-radius: 8px; background: #7A4A00; color: #FFFFFF; font-size: 12px; font-weight: 700; white-space: nowrap">編成済み</span>' if tag else ''
    return f'<div style="position: relative; width: {w}px; height: {h}px; flex: none">\n<img src="/_blob/{B["card"]}" alt="発売中止のカード" style="display: block; width: {w}px; height: {h}px; border-radius: 5.6%/4%; box-shadow: 0 1px 3px rgba(0,0,0,.2)">{s}\n</div>'
NAME=f'<h2 style="margin: 0; font-size: 24px; font-weight: 900; line-height: 1.35">発売中止</h2>\n<p style="margin: 0; color: {MUT}">限定系</p>'
def gauge(mark=False,h=6): return f'<div style="margin-top: 6px; height: {h}px; border-radius: {h//2}px; background: {LINE}; overflow: hidden"><div style="width: 43%; height: {h}px; background: #D9622B"></div></div>'
def stat(k,v,x='',d='',big=24): return f'<div><div style="color: {MUT}; white-space: nowrap">{k}{" <b style=%scolor: %s%s>%s</b>"%(chr(34),UP,chr(34),d) if d else ""}</div><div style="font-size: {big}px; font-weight: 900; line-height: {1.35 if big==24 else 1.2}; white-space: nowrap">{v}</div>{x}</div>'
S3=lambda gap=16: f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: {gap}px">\n{stat("順位","56位",d="▲1")}\n{stat("カードの価値","9,290")}\n{stat("過熱度","43",gauge())}\n</div>'
PH=lambda t: ''.join(f'<span style="display: inline-block">{x}</span>' for x in t.split('|'))
def words(top): return f'<p style="margin: {top}px 0 0; font-size: 16px; line-height: 1.7">{PH("売り出す前に、|取りやめになったレア。")}</p>\n<p style="margin: 0; font-size: 16px; line-height: 1.7">{PH("世の中に1枚も|出ていないはずなのに、|なぜか手元にある。")}</p>'
def btns(ph): 
    t='デッキ<wbr>から外す' if ph else 'デッキから外す'
    return f'<div style="display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 10px; align-items: center">\n<button type="button" style="{BTN}; grid-column: 2; padding: 0 {20 if ph else 24}px; background: #FFC857; color: #1B1B1F">閉じる</button>\n<button type="button" style="{BTN}; grid-column: 3; justify-self: start; padding: 0 {10 if ph else 18}px; background: #1B1B1F; color: #FFFFFF; word-break: keep-all; line-height: 1.25">{t}</button>\n</div>'
RULE=f'<div style="height: 1px; background: {LINE}"></div>'
# 案1 ことばの解説
page('Main.dc.html','案1 ことばの解説（PC）',1280,800,'pc',1,win(290,178,700,24,24,f'<div style="display: flex; gap: 24px; align-items: stretch">\n{card(230)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column">\n{NAME}\n{words(16)}\n<div style="margin-top: auto; padding-top: 16px; border-top: 1px solid {LINE}">\n{S3()}\n</div>\n</div>\n</div>\n{btns(0)}'))
page('A1-phone.dc.html','案1 ことばの解説（スマホ）',390,844,'ph',1,win(16,186,358,20,16,f'<div style="display: flex; gap: 16px; align-items: center">\n{card(130)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 8px">\n<div>\n{NAME}\n</div>\n{stat("順位","56位",d="▲1")}\n{stat("カードの価値","9,290")}\n</div>\n</div>\n<div>\n{words(0)}\n</div>\n{RULE}\n<div style="display: flex; align-items: center; gap: 10px"><span style="color: {MUT}">過熱度</span><b>43</b><div style="flex: 1; height: 6px; border-radius: 3px; background: {LINE}; overflow: hidden"><div style="width: 43%; height: 6px; background: #D9622B"></div></div></div>\n{btns(1)}'))
# 案2 銘柄のページ
R=[84,79,90,71,66,73,61,64,57,56]
def chart(w,h):
    lo,hi=min(R),max(R); pts=[(round(6+i*(w-12)/(len(R)-1),1),round(8+(r-lo)/(hi-lo)*(h-16),1)) for i,r in enumerate(R)]; l=' '.join(f'{x},{y}' for x,y in pts)
    return f'''<div>
<div style="display: flex; gap: 8px">
<div style="display: flex; flex-direction: column; justify-content: space-between; font-size: 12px; color: {MUT}; text-align: right"><span>{lo}位</span><span>{hi}位</span></div>
<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="順位の推移。第3戦後の84位から、第12戦後の56位まで" style="display: block; border-radius: 8px; background: #FFFFFF"><polyline points="{l}" fill="none" stroke="#7A4A00" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"></polyline><circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="5" fill="#7A4A00"></circle></svg>
</div>
<div style="display: flex; justify-content: space-between; padding-left: 38px; font-size: 12px; color: {MUT}"><span>第3戦後</span><span>第12戦後</span></div>
</div>'''
N=[(54,'Cf','カリホルニウム','#2A9D8F'),(55,'1OF1','1of1','#A9B4C2'),(56,'HTB','発売中止','#C0392B'),(57,'ZDM','前代未聞','#7E57C2'),(58,'KJN','賢者の石','#B3001B')]
H4=lambda t: f'<h3 style="margin: 0 0 4px; font-size: 16px; font-weight: 700">{t}</h3>'
def near(h): return H4('すぐ上とすぐ下')+'\n<div style="border-radius: 12px; border: 1px solid '+LINE+'; background: #FFFFFF; overflow: hidden">\n'+'\n'.join(f'<div style="box-sizing: border-box; height: {h}px; padding: 0 12px; display: grid; grid-template-columns: 44px 6px 46px minmax(0, 1fr); gap: 8px; align-items: center{"; background: #FFF4D6" if r==56 else ""}{"; border-top: 1px solid #EEECE7" if k else ""}"><b>{r}位</b><span style="width: 6px; height: 20px; border-radius: 3px; background: {c}"></span><b>{a}</b><span style="white-space: nowrap">{n}</span></div>' for k,(r,a,n,c) in enumerate(N))+'\n</div>'
def rec(): return H4('このカードの記録')+'\n'+'\n'.join(f'<div style="display: flex; justify-content: space-between; line-height: 1.8"><span style="color: {MUT}">{k}</span><b>{v}</b></div>' for k,v in (('手に入れた','第1戦後'),('場に出した','7回'),('そのうち勝った','4回')))
page('A2-pc.dc.html','案2 銘柄のページ（PC）',1280,800,'pc',1,win(170,160,940,24,24,f'<div style="display: flex; gap: 24px; align-items: stretch">\n{card(230)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between; gap: 16px">\n<div>\n{NAME}\n</div>\n{chart(302,150)}\n{S3()}\n</div>\n<div style="width: 284px; flex: none; display: flex; flex-direction: column; justify-content: space-between; gap: 12px">\n<div>\n{near(36)}\n</div>\n<div>\n{rec()}\n</div>\n</div>\n</div>\n{btns(0)}'))
page('A2-phone.dc.html','案2 銘柄のページ（スマホ）',390,844,'ph',1,win(16,30,358,20,16,f'<div style="display: flex; gap: 16px; align-items: center">\n{card(96)}\n<div style="flex: 1; min-width: 0">\n{NAME}\n<div style="margin-top: 8px">{stat("順位","56位",d="▲1")}</div>\n</div>\n</div>\n{chart(280,110)}\n<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px">\n{stat("カードの価値","9,290")}\n{stat("過熱度","43",gauge())}\n</div>\n<div>\n{near(32)}\n</div>\n<div>\n{rec()}\n</div>\n{btns(1)}'))
# 案3 数字だけ
HEAT=lambda: f'<div><div style="display: flex; justify-content: space-between; color: {MUT}"><span>過熱度</span><span style="font-size: 12px; align-self: center">これより下がらない 43</span></div><div style="font-size: 24px; font-weight: 900; line-height: 1.35">43</div>{gauge(h=8)}</div>'
page('A3-pc.dc.html','案3 数字だけ（PC）',1280,800,'pc',1,win(360,178,560,24,24,f'<div style="display: flex; gap: 24px; align-items: stretch">\n{card(230)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between">\n<div>\n{NAME}\n</div>\n{stat("順位","56位",d="▲1",big=40)}\n{stat("カードの価値","9,290")}\n{HEAT()}\n</div>\n</div>\n{btns(0)}'))
page('A3-phone.dc.html','案3 数字だけ（スマホ）',390,844,'ph',1,win(16,240,358,20,16,f'<div style="display: flex; gap: 16px; align-items: stretch">\n{card(150)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between">\n<div>\n{NAME}\n</div>\n{stat("順位","56位",d="▲1",big=40)}\n{stat("カードの価値","9,290")}\n</div>\n</div>\n{HEAT()}\n{btns(1)}'))
# 案4 横に出る（スマホは下から）
SEL=lambda x,y,w,h: f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; box-sizing: border-box; border: 2px solid #1B1B1F; border-radius: 12px"></div>'
X='<button type="button" aria-label="閉じる" style="position: absolute; right: 8px; top: 8px; width: 44px; height: 44px; border: 0; border-radius: 12px; background: none; color: #1B1B1F; cursor: pointer; display: grid; place-items: center"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"></path></svg></button>'
OUT=lambda w: f'<button type="button" style="{BTN}; width: {w}; background: #1B1B1F; color: #FFFFFF">デッキから外す</button>'
page('A4-pc.dc.html','案4 横に出る（PC）',1280,800,'pcn',0,SEL(250,609,636,46)+f'\n<section aria-label="発売中止" style="position: absolute; left: 908px; top: 24px; width: 348px; height: 752px; box-sizing: border-box; padding: 24px; border-radius: 12px; background: #F4F3EF; box-shadow: 0 10px 28px rgba(0,0,0,.22); display: flex; flex-direction: column; gap: 16px">\n{X}\n<div style="align-self: center">{card(230)}</div>\n<div>\n{NAME}\n{words(10)}\n</div>\n{RULE}\n{S3(12)}\n<div style="margin-top: auto">{OUT("100%")}</div>\n</section>')
page('A4-phone.dc.html','案4 下から出る（スマホ）',390,844,'phs',0,SEL(18,227,354,52)+f'\n<section aria-label="発売中止" style="position: absolute; left: 12px; top: 370px; width: 366px; height: 384px; box-sizing: border-box; padding: 10px 16px 16px; border-radius: 12px; background: #F4F3EF; box-shadow: 0 -6px 28px rgba(0,0,0,.3); display: flex; flex-direction: column; gap: 12px">\n<div style="align-self: center; width: 44px; height: 5px; border-radius: 3px; background: #B9B6AE"></div>\n<div style="display: flex; gap: 16px; align-items: center">\n{card(110)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 10px">\n<div>\n{NAME}\n</div>\n<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px">\n{stat("順位","56位",d="▲1")}\n{stat("カードの価値","9,290")}\n</div>\n<div style="display: flex; align-items: center; gap: 8px"><span style="color: {MUT}">過熱度</span><b>43</b><div style="flex: 1; height: 6px; border-radius: 3px; background: {LINE}; overflow: hidden"><div style="width: 43%; height: 6px; background: #D9622B"></div></div></div>\n</div>\n</div>\n<div>\n{words(0)}\n</div>\n<div style="margin-top: auto">{OUT("100%")}</div>\n</section>')
c=json.load(open(P+'canvas.json',encoding='utf-8')); c['boards']={}; c['order']=[]
for k,(a,b,t,u) in enumerate([('Main','A1-phone','案1 ことばの解説（PC）','案1（スマホ）'),('A2-pc','A2-phone','案2 銘柄のページ（PC）','案2（スマホ）'),('A3-pc','A3-phone','案3 数字だけ（PC）','案3（スマホ）'),('A4-pc','A4-phone','案4 横に出る（PC）','案4 下から出る（スマホ）')]):
    for f,x,w,h,n in ((a,0,1280,800,t),(b,1360,390,844,u)): c['boards'][f+'.dc.html']={'x':x,'y':k*964,'w':w,'h':h,'title':n}; c['order'].append(f+'.dc.html')
json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
