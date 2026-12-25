import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
src=open('/home/claude/tools/test_lobby.py',encoding='utf-8').read().split('async def main')[0]
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,t,k in ((1280,800,'pc',1.5),(390,844,'ph',2)):
            cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=k); pg=await cx.new_page(); ns={}; exec(src,ns)
            class B:
                async def new_page(self,**a): return pg
            await ns['newpage'](B(),W,H,open('/tmp/lobby_save.json').read()); await pg.wait_for_timeout(6000); await pg.add_style_tag(content='#title .tsc,#title .tbox{visibility:hidden}'); await pg.wait_for_timeout(500); await pg.screenshot(path=f'/home/claude/title-design/img/wall2_{t}.jpg',type='jpeg',quality=86); await cx.close()
        await b.close()
asyncio.run(main())
