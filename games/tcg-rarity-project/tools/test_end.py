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
        async def route(r):
            u=r.request.url
            if 'three.min.js' in u: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            elif 'fonts.g' in u: await r.abort()
            else: await r.continue_()
        await pg.route('**/*', route)
        await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=20000); await pg.wait_for_timeout(2000)
        await pg.click('#bNew')
        await do_draft(pg, 9); await pg.wait_for_timeout(800); await pg.click('#lGo')
        gold=None
        for i in range(600):
            await pg.wait_for_timeout(200)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.evaluate('__dbg.choosing'):
                await pg.keyboard.press('1'); await pg.wait_for_timeout(120); await pg.keyboard.press('1')
            if gold is None and await pg.evaluate("document.getElementById('msg').classList.contains('me')"):
                gold = await pg.inner_text('#msg'); await pg.screenshot(path=f'/tmp/shots2/{tag}_e0_goldmsg.png')
            if await pg.is_visible('#endBox'): break
        print('gold msg', repr(gold))
        await pg.wait_for_timeout(1300); print('step1 mid', repr(await pg.inner_text('#endSub'))); await pg.screenshot(path=f'/tmp/shots2/{tag}_e1a.png')
        await pg.wait_for_timeout(1500); print('step1 end', repr(await pg.inner_text('#endSub'))); await pg.screenshot(path=f'/tmp/shots2/{tag}_e1.png')
        await pg.click('#toClose'); await pg.wait_for_timeout(900); print('step2', repr(await pg.inner_text('#endBox')))
        figs = await pg.query_selector_all('.endCards figure')
        if figs: await figs[0].click(); await pg.wait_for_timeout(200); print('sel', await figs[0].get_attribute('class'))
        bb = await (await pg.query_selector('#toClose')).bounding_box(); bx = await (await pg.query_selector('#endBox')).bounding_box()
        print('next center', round(bb['x']+bb['width']/2), 'box center', round(bx['x']+bx['width']/2))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_e2.png')
        await pg.click('#toClose')
        for i in range(20):
            await pg.wait_for_timeout(300)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#endBox'): break
        await pg.wait_for_timeout(900); print('step3', repr(await pg.inner_text('#endBox'))); await pg.screenshot(path=f'/tmp/shots2/{tag}_e3.png')
        await pg.click('#toClose'); await pg.wait_for_timeout(1500); print('lobby', await pg.is_visible('#lobby'), 'deck', await pg.inner_text('#lWarn')); await pg.screenshot(path=f'/tmp/shots2/{tag}_e4.png')
        # 相手の席の紙吹雪
        print(errs); await b.close()
asyncio.run(main())
