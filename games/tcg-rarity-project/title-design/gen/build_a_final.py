# 案3-A（決定）：ゲームのタイトル画面（試作97）と同じ数字で、キャンバスのボードを作り直す
import re, json
exec(open('/home/claude/title-design/gen/build_t3.py',encoding='utf-8').read().split("\nP='/home/claude/title-design/project/'")[0])
P='/home/claude/title-design/project/'
IMG.update(wall2_pc='59c4ebc3212638a0e11a7ea4e6614846',wall2_ph='ae88bdd97a10563c88222f211dcd4eac') # 試作97の壁（gen/cap_wall2.py で撮った）
def h(W):
    u=W/512; sp=lambda t,fs,l,b,w=900,c='': f'<span style="position: absolute; left: {l*u:.1f}px; top: {(b-.935*fs)*u:.1f}px; font-size: {fs*u:g}px; line-height: 1; font-weight: {w}{"; color: "+c if c else ""}">{t}</span>' if u==1 else f'<span style="position: absolute; left: {l*u:.1f}px; top: {(b-.935*fs)*u:.1f}px; font-size: {fs*u:.2f}px; line-height: 1; font-weight: {w}{"; color: "+c if c else ""}">{t}</span>'
    o=[sp('A Trading Card Game, But There Are Way Too Many Rarities',16,0,13,700,'#D7D7DC'),sp('TCG',80,-2.4,92),sp('トレーディングカードゲーム、',29,157.5,92),sp('でも',44,-.9,180),sp('レアリティが',80,81.4,180),sp('多すぎる',141,-6.3,322,900,G)]
    return f'<h1 style="position: relative; margin: 0; width: {W}px; height: {335*u:.0f}px; color: #FFFFFF; font-weight: 900; font-feature-settings: \'palt\'; white-space: nowrap; text-shadow: 0 2px 16px rgba(0,0,0,.45)">{"".join(o)}</h1>'
page('A3a-wall.dc.html','案3-A 決定 PC',1280,800,'wall2_pc',['linear-gradient(90deg, rgba(12,12,16,.94) 0px, rgba(12,12,16,.9) 520px, rgba(12,12,16,.42) 830px, rgba(12,12,16,.18) 1280px)'],box(88,146,512,34,h(512)+'\n'+btns(512,62,19,14)))
page('A3a-phone.dc.html','案3-A 決定 スマホ',390,844,'wall2_ph',['rgba(12,12,16,.74)'],box(24,217,342,30,h(342)+'\n'+btns(342,56,17,12)))
c=json.load(open(P+'canvas.json',encoding='utf-8')); c['boards']['A3a-wall.dc.html']['title']='案3-A 決定（PC・幅512px）'; c['boards']['A3a-phone.dc.html']['title']='案3-A 決定（スマホ）'; json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
