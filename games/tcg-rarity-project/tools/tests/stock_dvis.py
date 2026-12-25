# 市場の吹き出しと、デッキの「出ているカードだけ」をまとめて編成・解除（v3.10）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        raw = open('/tmp/lobby_save.json').read()
        for W,H,tag in [(1280,800,'pc'),(390,844,'ph'),(360,640,'phs'),(320,568,'phx')]:
            pg, errs = await newpage(b, W, H, raw); E=pg.evaluate; ph=W<500
            on=lambda: E("document.querySelector('#lStock').classList.contains('on')"); op=lambda: E("+getComputedStyle(document.querySelector('#lStock')).opacity")
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1200); ck(tag+' 続きからでは出ない', not await on())
            sim=lambda: E("__dbg.sim('x')")
            await sim(); await pg.wait_for_timeout(1900); ck('対戦のあとに出る', await on() and await op()>.95)
            R=await E("""(()=>{const r=q=>{const x=document.querySelector(q).getBoundingClientRect();return [x.left,x.top,x.right,x.bottom].map(Math.round)};return {b:r('#lStock'),h:r('[data-hush]'),s:r('#lStock span')}})()"""); 
            go=await E("(()=>{const x=[...document.querySelectorAll('#lobby button')].find(e=>e.textContent.trim()==='対戦する'&&e.offsetWidth).getBoundingClientRect();return [x.left,x.top,x.right,x.bottom].map(Math.round)})()"); print('  吹き出し',R,'対戦する',go)
            ov=not(R['b'][2]<=go[0] or R['b'][0]>=go[2] or R['b'][3]<=go[1] or R['b'][1]>=go[3]); ck('「対戦する」に重ならず、画面に収まる', not ov and R['b'][0]>=0 and R['b'][2]<=W); await pg.screenshot(path=f'/tmp/shots4/bb_{tag}.png')
            await pg.wait_for_timeout(1500); ck('何もしなければ残る', await on()); await pg.mouse.move(W/2,200); await pg.wait_for_timeout(300); ck('マウスを動かしただけでは消えない', await on())
            await pg.mouse.click(W-6 if ph else W/2, H*.2 if ph else 420); os=await E("(async()=>{const e=document.querySelector('#lStock'),o=[],t=performance.now();while(performance.now()-t<1200){o.push(+(+getComputedStyle(e).opacity).toFixed(2));await new Promise(r=>requestAnimationFrame(r))}return o})()"); ck('押すとフェードアウト', any(0<x<1 for x in os) and os[-1]==0, os[:9])
            for nm,act in [('キー',lambda: pg.keyboard.press('Shift')),('ホイール',lambda: pg.mouse.wheel(0,50))]:
                await sim(); await pg.wait_for_timeout(1300); a=await on(); await act(); await pg.wait_for_timeout(700); ck(nm+'でも消える', a and not await on())
            await sim(); await pg.wait_for_timeout(1300); await pg.click('#lStock span'); await pg.wait_for_timeout(700); ck('吹き出しを押すと市場へ', not await on() and await E("!!document.querySelector('[data-insbuy]')"))
            await sim(); await E("go('deck')"); await pg.wait_for_timeout(1200); ck('出る前に別の画面へ行ったら出ない', not await on()); await E("go('home')")
            await sim(); await pg.wait_for_timeout(1300); await pg.click('[data-hush]'); await pg.wait_for_timeout(100); t=await pg.inner_text('#lToast'); await pg.wait_for_timeout(700); ck('しばらく表示しない', not await on() and await E("!document.querySelector('[data-insbuy]')"), t); ck('セーブには残さない', await E("__dbg.S.hush===undefined"))
            seen=[]
            for i in range(12): await sim(); await pg.wait_for_timeout(700); seen.append(await on())
            ck('同じあいだは12戦しても出ない', not any(seen)); await pg.wait_for_timeout(300)
            await pg.reload(); await pg.wait_for_selector('#bCont:not(.hide)', timeout=60000); await pg.wait_for_timeout(500); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); m=await E("__dbg.S.match"); await sim(); await pg.wait_for_timeout(1900); ck('開き直すと、また出る', await on(), m); await pg.keyboard.press('Shift'); await pg.wait_for_timeout(700)
            await E("__dbg.S.settings.theme='dark'"); await sim(); await pg.wait_for_timeout(1300); await pg.screenshot(path=f'/tmp/shots4/bbd_{tag}.png'); await pg.keyboard.press('Shift')
            # デッキ
            await E("""(()=>{const S=__dbg.S; S.settings.theme='light'; for(let i=0;i<60;i++){const id=(i*37)%1111; if(!S.owned.includes(id)) S.owned.push(id);} S.owned.forEach((id,i)=>{S.heat[id]=[10,74,75,90,40][i%5]}); go('deck')})()""")
            async def pick(dd,v): await pg.click(f'#{dd} .ddb'); await pg.click(f'#{dd} [data-ddv="{v}"]')
            ck('絞り込んでいないと今まで通り', await pg.inner_text('.dallw')=='すべて編成'); d0=await E("__dbg.S.deck.length"); o0=await E("__dbg.S.owned.length")
            await pick('dkH','hot'); tx=(await pg.inner_text('.dallw')).split('\n'); await pg.screenshot(path=f'/tmp/shots4/dv_{tag}.png'); inn=await E("document.querySelectorAll('.dkc [data-ddel],.dkc [data-dsw][aria-checked=true]').length"); ck('枚数が一覧と合う', f'出ている{inn}枚を解除' in ''.join(tx), tx)
            await pg.click('[data-dvis=out]'); ck('75%以上だけ外れる', await E("__dbg.S.deck.length")==d0-inn and await E("__dbg.S.deck.every(id=>!(__dbg.S.heat[id]>=75))"), (d0,await E("__dbg.S.deck.length"))); ck('0枚のほうは押せない', await pg.is_disabled('[data-dvis=out]'))
            k=await E("document.querySelectorAll('.dkc [data-card]').length"); await pg.click('[data-dvis=in]'); ck('出ているカードを編成', await E("__dbg.S.deck.length")==d0-inn+k)
            if ph: await pick('dkH','all'); await pick('dkF','in'); ck('デッキだけ：編成は0枚', await pg.is_disabled('[data-dvis=in]')); await pick('dkF','all'); await pick('dkH','hot')
            await E("(()=>{const S=__dbg.S;for(let i=0;i<1111&&S.owned.length<220;i++){if(!S.owned.includes(i)){S.owned.push(i);S.heat[i]=90}} go('deck')})()"); await pg.click('[data-dvis=in]'); ck('100枚をこえない', await E("__dbg.S.deck.length")==100, await pg.inner_text('#lToast')); await pg.click('[data-dvis=in]'); ck('いっぱいのとき', await E("__dbg.S.deck.length")==100, await pg.inner_text('#lToast'))
            print(tag,'errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
