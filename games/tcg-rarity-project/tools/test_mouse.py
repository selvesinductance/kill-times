import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
import asyncio, sys
from playwright.async_api import async_playwright
W,H = (int(sys.argv[1]), int(sys.argv[2])); tag=sys.argv[3]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':W,'height':H}, has_touch=(W<600), device_scale_factor=1)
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
        await do_draft(pg, 9); await pg.wait_for_timeout(800)
        await pg.click('#lGo')
        # 配る途中（山札から画面へ）
        await pg.wait_for_timeout(1700); await pg.screenshot(path=f'/tmp/shots2/{tag}_m0_dealing.png')
        for i in range(120):
            await pg.wait_for_timeout(250)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.evaluate('__dbg.choosing'): break
        await pg.wait_for_timeout(600)
        hand = await pg.evaluate('__dbg.hand'); print('hand', [[round(a),round(b)] for a,b in hand])
        x,y = hand[1]; y = min(H-10, y-20); x -= (W*.1 if W<600 else 0)
        await pg.mouse.move(x, y); await pg.wait_for_timeout(500); await pg.screenshot(path=f'/tmp/shots2/{tag}_m1_hover.png')
        await pg.mouse.click(x, y); await pg.wait_for_timeout(600); await pg.screenshot(path=f'/tmp/shots2/{tag}_m2_sel.png')
        sel = (await pg.evaluate('__dbg.hand'))[1]
        if W<600:
            bb = await pg.query_selector('#selHint'); print('btn visible', await bb.is_visible(), await bb.bounding_box()); await pg.screenshot(path=f'/tmp/shots2/{tag}_m2b_btn.png'); await bb.click()
        else: await pg.mouse.click(sel[0], sel[1])
        await pg.wait_for_timeout(120); await pg.screenshot(path=f'/tmp/shots2/{tag}_m3_fly.png')
        # 次の手番：ドラッグで出す
        for i in range(160):
            await pg.wait_for_timeout(250)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.evaluate('__dbg.choosing'): break
        await pg.wait_for_timeout(700)
        hand = await pg.evaluate('__dbg.hand'); x,y = hand[0]; y=min(H-10,y-20); x -= (W*.1 if W<600 else 0)
        await pg.mouse.move(x,y); await pg.mouse.down()
        for k in range(1,13): await pg.mouse.move(x+(W/2-x)*k/12, y+(H*.45-y)*k/12); await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(200); await pg.screenshot(path=f'/tmp/shots2/{tag}_m4_drag.png')
        await pg.mouse.up(); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/shots2/{tag}_m5_dropped.png')
        print('played?', await pg.inner_text('#msg'), errs)
        await b.close()
asyncio.run(main())
