# 案2の直し（ユーザーの指定：すぐ上とすぐ下はなし、過熱度の最低を書く。価値とつながって見える形）。2つの見せ方 A・B
# 最低＝(価値−5000)÷5000×50（0〜50）。価値だけで決まる（game-spec 6.8）
import json
src=open('/home/claude/card-design/gen/build_card.py',encoding='utf-8').read(); exec(src[:src.index('# 案1 ことばの解説')])
B['card']='c3ee4722bb4566d0fd3efbc03004d977'
V,HEAT,GI,OR,GR=9290,61,'#7A4A00','#D9622B','#4A4A52'; FL=round((V-5000)/5000*50)
R=[84,79,90,71,66,73,61,64,57,56]
def at(x,y,w,h,st,inner=''): return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; height: {h}px; {st}">{inner}</div>'
def tx(x,y,t,st=''): return f'<div style="position: absolute; left: {x}px; top: {y}px; white-space: nowrap; {st}">{t}</div>'
BIG='font-size: 24px; font-weight: 900; line-height: 32px'; LAB=f'color: {MUT}; line-height: 21px'
def rank(L,G,W,h):   # 左に今の順位、右に推移
    lo,hi=min(R),max(R); px=44; pts=[(round(px+i*(W-px-12)/(len(R)-1),1),round(12+(r-lo)/(hi-lo)*(h-24),1)) for i,r in enumerate(R)]
    svg=f'<svg width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="順位の推移。第3戦後の84位から、第12戦後の56位まで" style="display: block; border-radius: 8px; background: #FFFFFF"><text x="8" y="16" font-size="12" fill="{MUT}">{lo}位</text><text x="8" y="{h-8}" font-size="12" fill="{MUT}">{hi}位</text><polyline points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="none" stroke="{GR}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"></polyline><circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="5" fill="{GR}"></circle></svg>'
    return f'<div style="display: flex; gap: {G}px; align-items: center">\n<div style="width: {L}px; flex: none">{stat("順位","56位",d="▲1")}</div>\n<div style="width: {W}px; flex: none">\n{svg}\n<div style="display: flex; justify-content: space-between; padding-left: 36px; font-size: 12px; color: {MUT}"><span>第3戦後</span><span>第12戦後</span></div>\n</div>\n</div>'
def heatA(L,G,W):    # 価値の数字から線を引いて、過熱度のゲージの「最低」の印までつなぐ
    x0=L+G; t=round(x0+W*FL/100); vw=70
    return f'<div role="img" aria-label="過熱度61。カードの価値が9,290なので、最低は43" style="position: relative; height: 92px">\n'+'\n'.join([
        tx(x0,0,f'過熱度 <span style="margin-left: 4px; color: #1B1B1F; {BIG}">{HEAT}</span>',f'color: {MUT}; line-height: 32px'),
        at(x0,40,W,8,f'border-radius: 4px; background: {LINE}; overflow: hidden',f'<div style="display: flex; height: 8px"><div style="width: {FL}%; background: {GI}"></div><div style="width: {HEAT-FL}%; background: {OR}"></div></div>'),
        tx(0,39,'カードの価値',LAB), tx(0,60,'9,290',BIG+f'; color: {GI}'),
        at(vw+6,75,t-vw-6+2,2,f'background: {GI}'), at(t,35,2,42,f'background: {GI}'),
        tx(t+10,65,f'最低 <b>{FL}</b>',f'color: {GI}; line-height: 21px')])+'\n</div>'
def heatB(W):        # 2本のものさしの1目もりを同じ長さにそろえる（価値100＝過熱度1）。価値の先からまっすぐ下ろしたところが、過熱度の最低
    u=W/150; vx=round(u*V/100); hx=round(u*50); hw=W-hx
    return f'<div role="img" aria-label="カードの価値が9,290なので、過熱度の最低は43。今の過熱度は61" style="position: relative; height: 134px">\n'+'\n'.join([
        tx(0,0,f'カードの価値 <span style="margin-left: 4px; color: {GI}; {BIG}">9,290</span>',f'color: {MUT}; line-height: 32px'),
        at(0,38,round(u*100),8,f'border-radius: 4px; background: {LINE}; overflow: hidden',f'<div style="width: {V/100}%; height: 8px; background: {GI}"></div>'),
        at(vx-2,38,2,52,f'background: {GI}'), tx(vx+8,56,f'最低 <b>{FL}</b>',f'color: {GI}; line-height: 21px'),
        at(hx,86,hw,8,f'border-radius: 4px; background: {LINE}; overflow: hidden',f'<div style="display: flex; height: 8px"><div style="width: {FL}%; background: {GI}"></div><div style="width: {HEAT-FL}%; background: {OR}"></div></div>'),
        tx(hx,100,f'過熱度 <span style="margin-left: 4px; color: #1B1B1F; {BIG}">{HEAT}</span>',f'color: {MUT}; line-height: 32px')])+'\n</div>'
def rec(lh=1.8): return '\n'.join(f'<div style="display: flex; justify-content: space-between; line-height: {lh}"><span style="color: {MUT}">{k}</span><b>{v}</b></div>' for k,v in (('手に入れた','第1戦後'),('場に出した','7回'),('そのうち勝った','4回')))
def pc(f,t,heat,hh,y):
    page(f,t,1280,800,'pc',1,win(272,y,736,24,24,f'<div style="display: flex; gap: 28px; align-items: stretch">\n<div style="width: 230px; flex: none; display: flex; flex-direction: column; gap: 16px">\n{card(230)}\n<div>\n{rec()}\n</div>\n</div>\n<div style="width: 430px; flex: none; display: flex; flex-direction: column; justify-content: space-between; gap: 20px">\n<div>\n{NAME}\n</div>\n{rank(100,16,314,hh)}\n{RULE}\n{heat}\n</div>\n</div>\n{btns(0)}'))
def ph(f,t,heat,y): page(f,t,390,844,'ph',1,win(16,y,358,20,16,f'<div style="display: flex; gap: 16px; align-items: stretch">\n{card(120)}\n<div style="flex: 1; min-width: 0; display: flex; flex-direction: column; justify-content: space-between">\n<div>\n{NAME}\n</div>\n<div>\n{rec(1.7)}\n</div>\n</div>\n</div>\n{rank(88,10,220,104)}\n{RULE}\n{heat}\n{btns(1)}'))
pc('A2a-pc.dc.html','案2-A 線でつなぐ（PC）',heatA(100,16,314),170,126); ph('A2a-phone.dc.html','案2-A（スマホ）',heatA(88,10,220),146)
pc('A2b-pc.dc.html','案2-B ものさしをそろえる（PC）',heatB(430),130,126); ph('A2b-phone.dc.html','案2-B（スマホ）',heatB(318),126)
c=json.load(open(P+'canvas.json',encoding='utf-8'))
for f,x,y,w,h,n in (('A2a-pc',1830,964,1280,800,'案2-A 線でつなぐ（PC）'),('A2a-phone',3190,964,390,844,'案2-A（スマホ）'),('A2b-pc',1830,1928,1280,800,'案2-B ものさしをそろえる（PC）'),('A2b-phone',3190,1928,390,844,'案2-B（スマホ）')):
    c['boards'][f+'.dc.html']={'x':x,'y':y,'w':w,'h':h,'title':n}
    if f+'.dc.html' not in c['order']: c['order'].append(f+'.dc.html')
json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
