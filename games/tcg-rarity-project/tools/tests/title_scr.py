# タイトル画面（v3.16）：字の大きさと比率、端のそろい、カードの壁の動き、消えかた
import asyncio, sys, io
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
from PIL import Image; import numpy as np
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
SZ=[(1280,800,'pc'),(1920,945,'fhd'),(1000,700,'win'),(700,900,'tab'),(390,844,'ph'),(360,640,'phs'),(320,568,'phx'),(844,390,'land')]
async def main(only):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        raw=open('/tmp/lobby_save.json').read()
        for W,H,t in SZ:
            if only and t not in only: continue
            pg, errs = await newpage(b, W, H, raw); E=pg.evaluate; await pg.wait_for_timeout(5000); await pg.screenshot(path=f'/tmp/shots4/tt2_{t}.png')
            F=await E("[...document.querySelectorAll('#title h1 span')].map(e=>+parseFloat(getComputedStyle(e).fontSize).toFixed(2))"); G=await E("(()=>{const r=e=>{const x=document.querySelector(e).getBoundingClientRect();return [x.left,x.right,x.top,x.bottom].map(v=>+v.toFixed(1))};return {c:r('#bCont'),n:r('#bNew'),h:r('#title h1'),bf:getComputedStyle(document.querySelector('#bCont')).fontSize}})()")
            bw=G['c'][1]-G['c'][0]; print(t,'ボタン幅',bw,'字',F,'題',G['h'],G['bf'])
            if W>=1000: ck('PC：512px、字は整数', abs(bw-512)<.01 and F==[16,80,29,44,80,141])
            else: ck('比率は同じ', all(abs(f/bw-q/512)<.001 for f,q in zip(F[1:],[80,29,44,80,141])))
            ck('画面に収まる', G['h'][2]>=0 and G['n'][3]<=H and G['c'][0]>=0 and G['c'][1]<=W and G['c'][0]==G['h'][0])
            # 端：背景を消して、白・金の字の左右の端を測る
            await pg.add_style_tag(content='#tWall,#title .tsc{visibility:hidden}#title{background:#000!important}#title h1{text-shadow:none!important}#title h1 span{visibility:hidden}'); L,R=G['c'][0],G['c'][1]; o=[]
            for g in (['.t0'],['.t1','.t2'],['.t3','.t4'],['.t5']):
                st=await pg.add_style_tag(content=','.join('#title h1 '+x for x in g)+'{visibility:visible!important}'); a=np.array(Image.open(io.BytesIO(await pg.screenshot(clip={'x':0,'y':0,'width':W,'height':G['h'][3]+2}))).convert('L')); xs=np.where((a>110).any(0))[0]; o.append((int(xs[0]-L),int(xs[-1]+1-R))); await st.evaluate("e=>e.remove()")
            ck('字の端がボタンの端にそろう', all(abs(x[0])<=1 and abs(x[1])<=1 for x in o[1:]) and abs(o[0][0])<=1 and .75<=(bw+o[0][1])/bw<=.96, o); print('  英語の幅', round((bw+o[0][1])/bw*100),'%')
            print(t,'errs',errs); await pg.close()
        if not only or 'move' in only:
            pg, errs = await newpage(b, 1280, 800, raw); E=pg.evaluate; await pg.wait_for_timeout(4000)
            ck('はじめは枠が出ない、Tabを押すと出る', await E("getComputedStyle(document.activeElement).outlineStyle")=='none' and await E('document.activeElement.id')=='bCont')
            # 画面を12度まわして列をまっすぐにし、列ごとに、2枚の絵のずれを測る
            st=await pg.add_style_tag(content='#title .tsc,#title .tbox{visibility:hidden}'); import math; PX=176; cols=math.ceil(2*(math.hypot(1280,800)/2+160)/PX)+1; h0=0 if cols%2 else .5; g=lambda: pg.screenshot(); t0=await E('performance.now()'); A=Image.open(io.BytesIO(await g())).convert('L').rotate(-12,Image.BICUBIC); await pg.wait_for_timeout(4500); dt=(await E('performance.now()')-t0)/1000; C=Image.open(io.BytesIO(await g())).convert('L').rotate(-12,Image.BICUBIC); a,c=np.array(A).astype(int),np.array(C).astype(int); o=[]; await st.evaluate('e=>e.remove()'); A.save('/tmp/shots4/rotA.png')
            for i in range(-3,3):
                cx=round(640+(i+h0)*PX); x0,x1=cx-74,cx+74; o.append(min((np.abs(a[260:540,x0:x1]-c[260+d:540+d,x0:x1]).mean(),d) for d in range(-70,71))[1])
            ck('列ごとに上・下と交互に流れる', all(abs(v)>=6 for v in o) and all(o[k]*o[k+1]<0 for k in range(5)), (o,'px /',round(dt,1),'秒'))
            # 速さ：ふだん6px、ボタン以外を押しているあいだ60px
            V="(async ms=>{const a=__dbg.wall.off,t=performance.now();await new Promise(r=>setTimeout(r,ms));const b=__dbg.wall.off;return +((b-a)/((performance.now()-t)/1000)).toFixed(1)})"
            v0=await E(V+'(2500)'); await pg.mouse.move(900,300); await pg.mouse.down(); await pg.wait_for_timeout(900); v1=await E(V+'(2500)'); await pg.mouse.move(980,360); v1b=await E(V+'(1000)'); await pg.mouse.up(); await pg.wait_for_timeout(1000); v2=await E(V+'(2500)'); ck('ふだん6px、押しているあいだ60px、離すと戻る', abs(v0-6)<.7 and abs(v1-60)<5 and abs(v1b-60)<7 and abs(v2-6)<.8, (v0,v1,v1b,v2)); ck('　押してもどこにも進まない', not await E("document.querySelector('#title').classList.contains('hide')"))
            await pg.mouse.move(300,300); await pg.mouse.down(); await pg.wait_for_timeout(900); v3=await E(V+'(1500)'); await pg.mouse.up(); ck('題の文字の上を押しても速くなる', abs(v3-60)<5, v3)
            q=await pg.query_selector('#bNew'); bx=await q.bounding_box(); await pg.wait_for_timeout(900); await pg.mouse.move(bx['x']+60,bx['y']+30); await pg.mouse.down(); await pg.wait_for_timeout(700); v4=await E(V+'(700)'); await pg.mouse.move(bx['x']+60,bx['y']+140); await pg.mouse.up(); ck('ボタンの上では速くならない', abs(v4-6)<1.2 and not await pg.is_visible('#modal'), v4)
            f=await E("new Promise(r=>{let n=0,t=performance.now();(function q(){n++;performance.now()-t<3000?requestAnimationFrame(q):r(Math.round(n/3))})()})"); print('  1秒のコマ数（ソフト描画）', f)
            await pg.focus('#bCont'); await pg.keyboard.press('Tab'); ck('　Tabのあと', await E("getComputedStyle(document.activeElement).outlineStyle")=='solid' and await E('document.activeElement.id')=='bNew')
            await pg.click('#bCont'); await pg.wait_for_timeout(100); o=await E("+getComputedStyle(document.querySelector('#title')).opacity"); await pg.wait_for_timeout(1500); ck('押すとフェードして消え、壁も片付く', await E("getComputedStyle(document.querySelector('#title')).visibility")=='hidden' and await E("document.querySelector('#tWall').width")==0, round(o,2)); await pg.screenshot(path='/tmp/shots4/tt2_lobby.png'); print('errs',errs); await pg.close()
            pg, errs = await newpage(b, 390, 844); E=pg.evaluate; await pg.wait_for_timeout(3500); await pg.screenshot(path='/tmp/shots4/tt2_new.png'); ck('はじめての人は「はじめから」だけ、金色', not await pg.is_visible('#bCont') and 'pri' in await pg.get_attribute('#bNew','class')); await pg.click('#bNew'); await pg.wait_for_timeout(1500); ck('ドラフトが始まる', await pg.is_visible('#pack .dTtl')); print('errs',errs); await pg.close()
        await b.close()
asyncio.run(main(sys.argv[1:]))
