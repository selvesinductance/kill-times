# 文字のデータの量の見積もり：Google Fonts と同じ区切り（@fontsource/noto-sans-jp）で、どの区切りが要るかを数える
import re,json,glob,os
D='/tmp/fonts2/x_fontsource-noto-sans-jp-5.3.2/package/'
data=open('/home/claude/battle/data.js',encoding='utf-8').read(); game=''.join(open(f,encoding='utf-8').read() for f in glob.glob('/home/claude/battle/src/*.js')); head=open('/home/claude/battle/page.html',encoding='utf-8').read()+''.join(open(f,encoding='utf-8').read() for f in glob.glob('/home/claude/battle/css/*.css'))
names=re.findall(r'\["[^"]*","([^"]*)"',data); names=names[:1111]
def subs(w):
    css=open(D+f'{w}.css').read(); out=[]
    for b in re.findall(r'@font-face\s*\{(.*?)\}',css,re.S):
        f=re.search(r'url\(\./(files/[^)]*woff2)\)',b).group(1); ur=re.search(r'unicode-range:\s*([^;]+);',b); rg=[]
        for t in ur.group(1).split(','):
            t=t.strip()[2:]
            if '?' in t: rg.append((int(t.replace('?','0'),16),int(t.replace('?','F'),16)))
            elif '-' in t: a,c=t.split('-'); rg.append((int(a,16),int(c,16)))
            else: rg.append((int(t,16),)*2)
        out.append((rg,os.path.getsize(D+f)))
    return out
def need(txt,w):
    cs={ord(c) for c in txt}; S=[(r,z) for r,z in subs(w) if any(a<=c<=b for a,b in r for c in cs)]; return len(S),sum(z for _,z in S)
ui=''.join(re.findall(r'[\u3000-\u9fff！-～]+',re.sub(r'//.*','',game)+re.sub(r'/\*.*?\*/','',head,flags=re.S)))
print('カードの名前の字の種類',len(set(''.join(names))),'画面の文の字の種類',len(set(ui)))
tot=0
for n,t,w in (('カード全部の名前',''.join(names),900),('画面の文',ui,400),('画面の文',ui,700),('画面の文',ui,900),('画面の文＋カードの名前',ui+''.join(names),700)):
    c,z=need(t,w); print(f'{n} 太さ{w}: {c}ファイル {z/1e3:.0f}KB')
a=[need(ui+''.join(names),w) for w in (400,700,900)]; print('全部を見たときの合計',sum(x[0] for x in a),'ファイル',round(sum(x[1] for x in a)/1e6,2),'MB')
import random; random.seed(1)
for n in (40,100,200): t=''.join(random.sample(names,n)); c,z=need(t,900); print(f'タイトルの壁で{n}枚出たとき: 太さ900 {c}ファイル {z/1e3:.0f}KB')
import subprocess
open('/tmp/fonts2/names.txt','w',encoding='utf-8').write(''.join(sorted(set(''.join(names)+ui))))
print('使う字だけにしたとき（字の種類）',len(set(''.join(names)+ui)))
