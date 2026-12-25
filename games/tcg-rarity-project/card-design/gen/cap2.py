import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
O='/home/claude/card-design/img/'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,d in ((1280,800,'pc'),(390,844,'ph')):
            pg,e=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await E("go('deck')"); await pg.wait_for_timeout(9000); await E("document.querySelector('#lToast').style.display='none'")
            await pg.screenshot(path=O+f'deck_{d}.jpg',type='jpeg',quality=88)
            if d=='pc':
                await pg.add_style_tag(content='#lMain{padding-right:380px!important}'); await E("renderLobby()"); await pg.wait_for_timeout(700); await pg.screenshot(path=O+'deckn_pc.jpg',type='jpeg',quality=88)
                await E("document.querySelector('[data-dksub=dex]').click()"); await pg.wait_for_timeout(700); await pg.screenshot(path=O+'dexn_pc.jpg',type='jpeg',quality=88)
            await pg.close()
        await b.close()
asyncio.run(m())
