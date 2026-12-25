# 本当の対戦：途中でやめたら数えない／最後まで遊ぶと数える。暗い見た目・スマホの見た目
import asyncio, sys, json, time
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        s=json.loads(open('/tmp/lobby_save.json').read())
        pg, errs = await newpage(b, 1280, 800, json.dumps(s)); E=pg.evaluate
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(300)
        q="JSON.stringify([__dbg.S.stats.matches,__dbg.S.rep.r1.n,__dbg.S.rep.r2.n,__dbg.S.rep.r4.n,__dbg.S.stats.streak,__dbg.S.stats.earned||0])"
        print('前', await E(q)); await pg.click('#lGo')
        for i in range(60):
            await pg.wait_for_timeout(300)
            if await E('__dbg.choosing'): break
        c0=await E('__dbg.S.rep.r3.n'); await pg.mouse.click(640,300); await pg.wait_for_timeout(100); print('対戦中のクリックも数える', await E('__dbg.S.rep.r3.n')-c0)
        await pg.click('#pauseBtn'); await pg.click('#pauseQuit'); await pg.wait_for_selector('#lobby:not(.hide)'); print('途中でやめた', await E(q))
        await pg.wait_for_timeout(300); await pg.click('#lGo'); t0=time.time(); n=0
        while time.time()-t0<900:
            await pg.wait_for_timeout(400)
            if await pg.is_visible('#toClose'): await pg.wait_for_timeout(600); await pg.click('#toClose'); continue
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk'); continue
            if not await pg.evaluate("document.querySelector('#lobby').classList.contains('hide')") and n: break
            if await E('__dbg.choosing'):
                h=await E('__dbg.hand')
                if h: x,y=h[n%len(h)]; await pg.mouse.click(x,y); await pg.wait_for_timeout(300); await pg.mouse.click(x,y); n+=1
        print('最後まで', await E(q), 'log', await E("JSON.stringify([__dbg.S.last.score,__dbg.S.last.money,__dbg.S.last.got.length])"), 'errs', errs); await pg.close()
        await b.close()
asyncio.run(main())
