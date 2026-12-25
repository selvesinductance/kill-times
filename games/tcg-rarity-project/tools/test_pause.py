import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
import asyncio, sys
from playwright.async_api import async_playwright
W,H = (int(sys.argv[1]), int(sys.argv[2])); tag=sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':W,'height':H}, has_touch=(W<600))
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        pg.on('console', lambda m: errs.append('CONSOLE '+m.text) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
        async def route(r):
            u=r.request.url
            if 'three.min.js' in u: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            elif 'fonts.g' in u: await r.abort()
            else: await r.continue_()
        await pg.route('**/*', route)
        await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=20000); await pg.wait_for_timeout(2000)
        await pg.click('#bNew')
        await do_draft(pg, 9); await pg.wait_for_timeout(800)
        m0, n0 = await pg.evaluate('__dbg.money'), await pg.evaluate('__dbg.match')
        await pg.click('#lGo')
        async def wait_choose():
            for i in range(200):
                await pg.wait_for_timeout(200)
                if await pg.evaluate('__dbg.choosing'): return True
            return False
        await wait_choose()
        # 1回出して、相手を待つ前に一時停止
        await pg.keyboard.press('1'); await pg.wait_for_timeout(100); await pg.keyboard.press('1'); await pg.wait_for_timeout(300)
        await pg.click('#pauseBtn'); await pg.wait_for_timeout(400)
        g1 = await pg.evaluate('__dbg.gameNow'); await pg.wait_for_timeout(1500); g2 = await pg.evaluate('__dbg.gameNow')
        print('paused', await pg.evaluate('__dbg.paused'), 'clock frozen', g1 == g2, 'text', await pg.inner_text('#pauseBox'))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_p1_pause.png')
        await pg.click('#pauseGo'); await pg.wait_for_timeout(300); print('resumed', not await pg.evaluate('__dbg.paused'))
        ok = await wait_choose(); print('flow continues', ok)
        # 対戦の途中でやめる
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300); print('esc paused', await pg.evaluate('__dbg.paused'))
        await pg.click('#pauseQuit'); await pg.wait_for_timeout(2500)
        print('back to lobby', await pg.is_visible('#lobby'), 'hud hidden', not await pg.is_visible('#hud'), 'money same', await pg.evaluate('__dbg.money') == m0, 'match same', await pg.evaluate('__dbg.match') == n0)
        await pg.screenshot(path=f'/tmp/shots2/{tag}_p2_quit.png')
        # もう一度対戦して、リザルトの1段目でやめる
        await pg.click('#lGo')
        for i in range(700):
            await pg.wait_for_timeout(200)
            if await pg.evaluate('__dbg.choosing'):
                await pg.keyboard.press('1'); await pg.wait_for_timeout(100); await pg.keyboard.press('1')
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#endBox'): break
        await pg.wait_for_timeout(600); await pg.click('#pauseBtn'); await pg.wait_for_timeout(300)
        print('result pause text', await pg.inner_text('#pauseText'), '/', await pg.inner_text('#pauseQuit'))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_p3_rpause.png')
        await pg.click('#pauseQuit')
        for i in range(20):
            await pg.wait_for_timeout(300)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#lobby'): break
        print('lobby after result quit', await pg.is_visible('#lobby'), 'money up', await pg.evaluate('__dbg.money') > m0, 'match +1', await pg.evaluate('__dbg.match') == n0 + 1)
        print(errs); await b.close()
asyncio.run(main())
