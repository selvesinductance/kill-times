import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
import asyncio, sys
from playwright.async_api import async_playwright
W,H = (int(sys.argv[1]), int(sys.argv[2])); tag=sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':W,'height':H}, has_touch=True)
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
        async def wait_choose():
            for i in range(160):
                await pg.wait_for_timeout(250)
                if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
                if await pg.evaluate('__dbg.choosing'): break
            await pg.wait_for_timeout(700)
        await wait_choose()
        hand = await pg.evaluate('__dbg.hand'); x0,y0 = hand[0][0]-W*.1, H-60
        await pg.mouse.move(x0,y0); await pg.mouse.down(); await pg.wait_for_timeout(400)
        print('press -> sel', await pg.evaluate('__dbg.sel')); await pg.screenshot(path=f'/tmp/shots2/{tag}_s1_press.png')
        for k in range(1,11): await pg.mouse.move(x0+(W*.8-x0)*k/10, y0); await pg.wait_for_timeout(50)
        await pg.wait_for_timeout(400); print('scrub -> sel', await pg.evaluate('__dbg.sel')); await pg.screenshot(path=f'/tmp/shots2/{tag}_s2_scrub.png')
        await pg.mouse.up(); await pg.wait_for_timeout(400); print('release -> sel', await pg.evaluate('__dbg.sel'), 'btn', await pg.is_visible('#selBtn'))
        await pg.mouse.click(W/2, H*.55); await pg.wait_for_timeout(300); print('tap big -> msg', await pg.inner_text('#msg'))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_s3_played.png')
        await wait_choose()
        hand = await pg.evaluate('__dbg.hand'); x0,y0 = hand[1][0]-W*.08, H-60
        await pg.mouse.move(x0,y0); await pg.mouse.down()
        for k in range(1,13): await pg.mouse.move(x0+(W/2-x0)*k/12, y0+(H*.42-y0)*k/12); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(200); await pg.screenshot(path=f'/tmp/shots2/{tag}_s4_swipe.png')
        await pg.mouse.up(); await pg.wait_for_timeout(500); print('swipe -> msg', await pg.inner_text('#msg'), errs)
        await pg.screenshot(path=f'/tmp/shots2/{tag}_s5_after.png')
        await b.close()
asyncio.run(main())
