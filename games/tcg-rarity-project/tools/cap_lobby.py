import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
import asyncio, sys
from playwright.async_api import async_playwright
async def shot(p, W, H, tag):
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=await b.new_page(viewport={'width':W,'height':H}, device_scale_factor=2)
    async def route(r):
        if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js',content_type='application/javascript')
        elif 'fonts.g' in r.request.url: await r.abort()
        else: await r.continue_()
    await pg.route('**/*',route)
    await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=20000)
    await pg.click('#bNew')
    await do_draft(pg, 9); 
    await pg.wait_for_timeout(3000)
    print(tag, await pg.evaluate('window.__dbg.cam.mode'))
    await pg.add_style_tag(content='body > *:not(canvas){visibility:hidden !important}')
    await pg.wait_for_timeout(1500)
    await pg.screenshot(path=f'/tmp/bgshots/{tag}.png')
    await b.close()
async def main():
    async with async_playwright() as p:
        await shot(p,1280,800,'pc'); await shot(p,390,844,'phone')
asyncio.run(main())
