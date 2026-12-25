# 案3のタイトルの組み方（英語の極小 → TCG＋トレーディングカードゲーム、→ でも＋レアリティが → 多すぎる）。どの行も、字の実際の左右の端をボタンの幅にぴったりそろえる
import re, json
exec(re.sub(r"page\('A2-board.*","",open('/home/claude/title-design/gen/build_title.py',encoding='utf-8').read(),flags=re.S))
G='#FFC857'; NO,SG="'Noto Sans JP'","'Space Grotesk'"
BASE={NO:.936,SG:.846} # line-height:1 の箱の上から基線まで（em）
def span(t,f,w,fs,x,y,l,c=''): return f'<span style="position: absolute; left: {x-l*fs:.1f}px; top: {y-BASE[f]*fs:.1f}px; font-family: {f}, sans-serif; font-weight: {w}; font-size: {fs:.1f}px; line-height: 1{"; color: "+c if c else ""}">{t}</span>'
def title(W,kind,tf=NO,k=None):
    ph=W<400; g=.026*W; o=[]; tw,tl,tc=(1.79,.02,.71) if tf==SG else (1.86,.03,.76); tweight=700 if tf==SG else 900
    e=W/28.65; y=.81*e; o.append(span('A Trading Card Game, But There Are Way Too Many Rarities',NO,700,e,0,y,0,'#D7D7DC')); y+=.2*e+.034*W
    if kind=='A': # 1行で横に続ける
        F=.205*W*(.76/tc)**.6; s=(W-tw*F-g)/12.04; y+=tc*F; o+= [span('TCG',tf,tweight,F,0,y,tl), span('トレーディングカードゲーム、',NO,900,s,tw*F+g,y,.18)]
    else: # TCG の右に2段で積む
        r=tc/2.02; F=(W-g)/(tw+6.13*r); s=r*F; y+=tc*F; x=tw*F+g; s2=6.13*s/5.91; o+=[span('TCG',tf,tweight,F,0,y,tl), span('トレーディング',NO,900,s,x,y-1.14*s2,.18), span('カードゲーム、',NO,900,s2,x,y,.04)]
    L=.158*W; m=(W-5.24*L-.026*W)/1.78; y+=.036*W+.88*L; o+=[span('でも',NO,900,m,0,y,.02), span('レアリティが',NO,900,L,W-5.24*L,y,.14)]
    B=W/3.62; y+=.09*L+.024*W+.87*B; o.append(span('多すぎる',NO,900,B,0,y,.05,G)); H=y+.07*B
    return f'<h1 style="position: relative; margin: 0; width: {W}px; height: {H:.0f}px; color: #FFFFFF; font-weight: 900; font-feature-settings: \'palt\'; white-space: nowrap; text-shadow: 0 2px 16px rgba(0,0,0,.45)">{"".join(o)}</h1>',H
def boards(kind,tf,pc,phn,label):
    W=460; t,H=title(W,kind,tf); top=(800-(H+34+62*2+14))/2
    page(pc,f'{label} PC',1280,800,'wall_pc',['linear-gradient(90deg, rgba(12,12,16,.94) 0%, rgba(12,12,16,.9) 37%, rgba(12,12,16,.42) 60%, rgba(12,12,16,.18) 100%)'],box(88,round(top),W,34,t+'\n'+btns(W,62,19,14)))
    W=342; t,H=title(W,kind,tf); top=(844-(H+30+56*2+12))/2-16
    page(phn,f'{label} スマホ',390,844,'wall_ph',['rgba(12,12,16,.74)'],box(24,round(top),W,30,t+'\n'+btns(W,56,17,12)))

P='/home/claude/title-design/project/'
boards('A',NO,'A3a-wall.dc.html','A3a-phone.dc.html','案3-A'); boards('B',NO,'A3b-wall.dc.html','A3b-phone.dc.html','案3-B')
c=json.load(open(P+'canvas.json',encoding='utf-8')); new=[]
for i,(k,t) in enumerate([('a','案3-A 横に続ける'),('b','案3-B 2段に積む')]):
    for f,x,w,h,n in ((f'A3{k}-wall.dc.html',0,1280,800,t+'（PC）'),(f'A3{k}-phone.dc.html',1360,390,844,t[:4]+'（スマホ）')): c['boards'][f]={'x':i*1950+x,'y':-1010,'w':w,'h':h,'title':n}; new.append(f)
c['order']=[f for f in c['order'] if f not in new]+new; json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
