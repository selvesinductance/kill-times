import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
import asyncio, sys
from playwright.async_api import async_playwright
W,H = 1280, 800
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':W,'height':H}); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        async def route(r):
            u=r.request.url
            if 'three.min.js' in u: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            elif 'fonts.g' in u: await r.abort()
            else: await r.continue_()
        await pg.route('**/*', route)
        await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=20000); await pg.wait_for_timeout(2000)
        await pg.click('#bNew')
        await do_draft(pg, 9); await pg.wait_for_timeout(800)
        await pg.click('#lGo')
        for i in range(700):
            await pg.wait_for_timeout(200)
            if await pg.evaluate('__dbg.choosing'):
                await pg.keyboard.press('1'); await pg.wait_for_timeout(100); await pg.keyboard.press('1')
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#endBox'): break
        print('end big text', repr(await pg.inner_text('#big')))
        for k in range(3):
            await pg.wait_for_timeout(700)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#toClose'): await pg.click('#toClose')
        await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800)
        await pg.click('#lGo'); await pg.wait_for_timeout(500)
        st = await pg.evaluate("(()=>{const e=document.getElementById('big');return [e.textContent,e.className,getComputedStyle(e).opacity]})()")
        print('new match big', st); await pg.screenshot(path='/tmp/shots2/big_newmatch.png')
        print(errs); await b.close()
asyncio.run(main())
