# シンクロの文字（v3.56）：両方の山札を同じ1枚だけにして、本当の対戦でシンクロを起こして撮る。引数：pc ph land sm のどれか1つ
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,w,h in [x for x in (('pc',1280,800),('ph',390,844),('land',844,390),('sm',320,568)) if x[0]==sys.argv[1]]:
            pg,errs=await newpage(b,w,h,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1000)
            # 同じカード1枚だけがぶつかるように：両方のデッキを同じ8枚にして、手札の同じ位置のカードを選ぶ
            await E("(()=>{const S=__dbg.S;S.stats.tut={battle:1,after:1};S.stats.matches=5;S.deck=S.deck.slice(0,8);S.cpu.deck=S.deck.slice();S.deck.slice(1).forEach(i=>S.halt[i]=9);S.cpu.smart=1;return 0})()")
            await E("(()=>{window.__big=null;new MutationObserver(()=>{const e=document.querySelector('#big');if(e.classList.contains('sync')&&!window.__big)window.__big=performance.now()}).observe(document.querySelector('#big'),{attributes:true});return 0})()")
            await E("""(()=>{const S=__dbg.S;S.halt={};const X=S.deck.find(i=>__dbg.card(i)[1].length>3)||S.deck[0],d=S.deck.slice(0,12);let on=0;d.filter=f=>{if(String(f).includes('ownedSet')){on=1;return d}if(on&&String(f).includes('isHalt'))return [X];return Array.prototype.filter.call(d,f)};S.deck=d;S.cpu.deck=[X];return 0})()""")
            await E("void startMatch()"); got=False
            for _ in range(500):
                if await E("!!window.__big"): got=True; break
                if await E("!!__dbg.choosing"): await pg.keyboard.press('1'); await pg.wait_for_timeout(100); await pg.keyboard.press('1')
                await pg.wait_for_timeout(100)
            print(k,'シンクロ',got)
            if got:
                await pg.wait_for_timeout(100)
                await E("(()=>{const e=document.querySelector('#big');e.style.animation='none';document.querySelector('#pauseBtn')&&0;e.style.opacity=1;e.style.transform='none';return 0})()"); await pg.screenshot(path=f'/tmp/sync_{k}.png'); print(await E("(()=>{const r=e=>{const q=document.querySelector(e).getBoundingClientRect();return [q.left,q.top,q.right,q.bottom].map(Math.round)};return {big:r('#big'),msg:r('#msg'),font:getComputedStyle(document.querySelector('#big')).fontFamily}})()"))
            await pg.close()
        await b.close()
asyncio.run(main())
