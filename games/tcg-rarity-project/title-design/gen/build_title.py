# タイトル画面の案（案2〜5）のボードを作る。題の各行は、字の実際の幅（em。palt、Noto Sans JP 900）で割って、どの行もボタンと同じ横幅にそろえる
import json, os
P='/home/claude/title-design/project/'
INK={'トレーディングカードゲーム、':(12.04,.18),'でもレアリティが多すぎる':(10.91,.02),'トレーディング':(6.13,.18),'カードゲーム、':(5.91,.04),'でもレアリティが':(7.23,.02),'多すぎる':(3.62,.05),'レアリティが多すぎる':(8.92,.14),'トレーディングカードゲーム、でも':(13.98,.18)}
IMG=dict(board_pc='d9f6006ac7bfe5ba68caedcb83cdfec8',board_ph='32bde74b8d1c83b2e9d2770630b6d928',wall_pc='eb7519dd41d23e4b39ab012c955678ee',wall_ph='d5e93455ec76e5bf807d772de965b298',foil_pc='2dcf88ceff6844e5ddd2866036e18f44',foil_ph='388131a0308409d1cf091e5c32523fea',seat_pc='8661c2c6c516a901ddd28c15102eed42',seat_ph='97d9487322178c36e73ce57a81ee902e')
def h1(lines,w,shadow=True,extra=''):
    o=[]
    for t,lh,c in lines:
        ink,l=INK[t]; fs=w/ink; o.append(f'<span style="display: block; margin-left: {-l*fs:.1f}px; font-size: {fs:.1f}px; line-height: {lh}{"; color: "+c if c else ""}">{t}</span>')
    return f'<h1 style="margin: 0; color: #FFFFFF; font-weight: 900; font-feature-settings: \'palt\'; white-space: nowrap{"; text-shadow: 0 2px 16px rgba(0,0,0,.45)" if shadow else ""}{extra}">{"".join(o)}</h1>'
def btns(w,h,fs,gap,second='border: 1.5px solid #FFFFFF; background: rgba(27,27,31,.72)'):
    b=lambda t,s: f'<button type="button" style="width: {w}px; height: {h}px; box-sizing: border-box; border-radius: 12px; {s}; font-family: inherit; font-size: {fs}px; font-weight: 700; cursor: pointer">{t}</button>'
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px">\n{b("つづきから","border: 0; background: #FFC857; color: #1B1B1F")}\n{b("はじめから",second+"; color: #FFFFFF")}\n</div>'
def page(name,title,W,H,img,scrim,body,alt='',fonts=''):
    s=''.join(f'<div style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; background: {c}"></div>\n' for c in scrim)
    open(P+name,'w',encoding='utf-8').write(f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700;900{fonts}&display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#FFC857}}a:hover{{color:#fff}}
</style>
</helmet>
<div style="position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #14151A; font-family: 'Noto Sans JP', sans-serif">
<img src="/_blob/{IMG[img]}" alt="{alt}" style="position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover">
{s}{body}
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
def box(x,y,w,gap,inner): return f'<div style="position: absolute; left: {x}px; top: {y}px; width: {w}px; display: flex; flex-direction: column; gap: {gap}px">\n{inner}\n</div>'
T='トレーディングカードゲーム、でもレアリティが多すぎる'
# 案2 取引所の電光ボード（題はボードの絵の中に入っている）
page('A2-board.dc.html','案2 電光ボード',1280,800,'board_pc',[],box(288,366,704,0,btns(704,68,20,14,'border: 1.5px solid #8A8F9A; background: #1B1D23')),alt=T)
page('A2-phone.dc.html','案2 スマホ',390,844,'board_ph',[],box(26,474,340,0,btns(340,58,17,12,'border: 1.5px solid #FFFFFF; background: #1B1B1F')),alt=T)
# 案3 カードの壁＋4行の題
G='#FFC857'; four=lambda lh:[('トレーディング',lh,''),('カードゲーム、',lh,''),('でもレアリティが',lh,''),('多すぎる',1.12,G)]
page('A3-wall.dc.html','案3 カードの壁',1280,800,'wall_pc',['linear-gradient(90deg, rgba(12,12,16,.94) 0%, rgba(12,12,16,.9) 34%, rgba(12,12,16,.42) 58%, rgba(12,12,16,.18) 100%)'],box(88,132,420,34,h1(four(1.18),420)+'\n'+btns(420,62,19,14)))
page('A3-phone.dc.html','案3 スマホ',390,844,'wall_ph',['rgba(12,12,16,.74)'],box(24,186,342,30,h1(four(1.18),342)+'\n'+btns(342,56,17,12)))
# 案4 パックの袋の柄＋黒い札
two=[('トレーディングカードゲーム、',1.3,''),('でもレアリティが多すぎる',1.3,G)]
en=lambda fs,ls: ''.join(f'<span style="display: block; font-size: {fs}px; line-height: 1.4; white-space: nowrap; text-align: justify; text-align-last: justify">{l}</span>' for l in ls)
def plate(w,px,py,t,e): return f'<div style="width: {w}px; box-sizing: border-box; padding: {py}px {px}px; border-radius: 12px; background: #1B1B1F; box-shadow: 0 10px 28px rgba(0,0,0,.35); display: flex; flex-direction: column; gap: 10px">\n{t}\n<p lang="en" style="margin: 0; color: #C9C9CE; font-family: \'Space Grotesk\', sans-serif; font-weight: 700">{e}</p>\n</div>'
SGF='&family=Space+Grotesk:wght@700'
page('A4-foil.dc.html','案4 パックの袋',1280,800,'foil_pc',[],box(320,204,640,14,plate(640,40,30,h1(two,560,False),en(19.4,['A Trading Card Game, But There Are Way Too Many Rarities']))+'\n'+btns(640,64,20,14,'border: 0; background: #1B1B1F')),fonts=SGF)
page('A4-phone.dc.html','案4 スマホ',390,844,'foil_ph',[],box(24,254,342,12,plate(342,20,22,h1(two,302,False),'<span style="display: block; font-size: 16.4px; line-height: 1.4; white-space: nowrap">A Trading Card Game,</span>'+en(16.4,['But There Are Way Too Many Rarities']))+'\n'+btns(342,56,17,12,'border: 0; background: #1B1B1F')),fonts=SGF)
# 案5 対戦の席＋「レアリティが多すぎる」を大きく
big=[('トレーディングカードゲーム、でも',1.3,''),('レアリティが多すぎる',1.22,'')]
page('A5-seat.dc.html','案5 対戦の席',1280,800,'seat_pc',['linear-gradient(180deg, rgba(12,12,16,.72) 0%, rgba(12,12,16,.6) 38%, rgba(12,12,16,.3) 64%, rgba(12,12,16,0) 80%)'],box(320,120,640,34,h1(big,640)+'\n'+btns(640,64,20,14)))
page('A5-phone.dc.html','案5 スマホ',390,844,'seat_ph',['linear-gradient(180deg, rgba(12,12,16,.66) 0%, rgba(12,12,16,.6) 45%, rgba(12,12,16,.3) 66%, rgba(12,12,16,0) 80%)'],box(24,236,342,30,h1(big,342)+'\n'+btns(342,56,17,12)))
B={}; O=[]
def add(f,k,ph,t):
    col,row=k%2,k//2; B[f]={'x':col*1950+(1360 if ph else 0),'y':row*1010,'w':390 if ph else 1280,'h':844 if ph else 800,'title':t}; O.append(f)
for k,(a,b,t) in enumerate([('Main','A1-phone','取引所のまん中'),('A2-board','A2-phone','取引所の電光ボード'),('A3-wall','A3-phone','カードの壁'),('A4-foil','A4-phone','パックの袋'),('A5-seat','A5-phone','対戦の席')]): add(a+'.dc.html',k,0,f'案{k+1} {t}（PC）'); add(b+'.dc.html',k,1,f'案{k+1}（スマホ）')
c=json.load(open(P+'canvas.json',encoding='utf-8')); c['boards']=B; c['order']=O; json.dump(c,open(P+'canvas.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(len(O))
