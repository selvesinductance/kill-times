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
        async def wait_choose():
            for i in range(160):
                await pg.wait_for_timeout(250)
                if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
                if await pg.evaluate('__dbg.choosing'): break
            await pg.wait_for_timeout(2200)
        await wait_choose()
        print('guide', await pg.is_visible('#guide'), 'msg', repr(await pg.inner_text('#msg')))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_g1_guide.png')
        hand = await pg.evaluate('__dbg.hand'); off = W*.1 if W<600 else 0
        x,y = hand[1][0]-off, min(H-10, hand[1][1]-20)
        await pg.mouse.click(x,y); await pg.wait_for_timeout(600)
        print('sel', await pg.evaluate('__dbg.sel'), 'guide', await pg.is_visible('#guide'), 'selHint', await pg.is_visible('#selHint'), await pg.inner_text('#selHint'))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_g2_sel.png')
        await pg.mouse.click(W*.1, H*.4); await pg.wait_for_timeout(500)  # 選ぶのをやめる
        hand = await pg.evaluate('__dbg.hand'); x,y = hand[0][0]-off, min(H-10, hand[0][1]-20)
        await pg.mouse.move(x,y); await pg.mouse.down()
        for k in range(1,11): await pg.mouse.move(x+(W/2-x)*k/10, y+(H*.4-y)*k/10); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(200); await pg.screenshot(path=f'/tmp/shots2/{tag}_g3_dragup.png')
        for k in range(1,11): await pg.mouse.move(W/2+(x-W/2)*k/10, H*.4+(y-H*.4)*k/10); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(200); await pg.screenshot(path=f'/tmp/shots2/{tag}_g4_dragback.png')
        await pg.mouse.up(); await pg.wait_for_timeout(700)
        print('after cancel: choosing', await pg.evaluate('__dbg.choosing'), 'hand', len(await pg.evaluate('__dbg.hand')), 'guide', await pg.is_visible('#guide'))
        await pg.screenshot(path=f'/tmp/shots2/{tag}_g5_cancel.png')
        print(errs); await b.close()
asyncio.run(main())
