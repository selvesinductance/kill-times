import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await newpage(b, int(sys.argv[1]), 844, open(sys.argv[2]).read()); E=pg.evaluate
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(4500); await E("go('shop')"); await E("__dbg.S.gpack=3; renderLobby()"); await pg.wait_for_timeout(4500)
        on=lambda: E("document.querySelector('#lToast').classList.contains('on')")
        await pg.screenshot(path='/tmp/shots4/ph_shop.png'); await pg.click('[data-pack]'); await pg.wait_for_timeout(700); a=await on(); await pg.click('#pkBtnOpen'); await pg.wait_for_timeout(2400); await pg.click('#pkAll'); await pg.wait_for_timeout(1500); c=await on(); await pg.screenshot(path='/tmp/shots4/ph_pack.png'); print(sys.argv[1], await E("JSON.stringify([...document.querySelectorAll('#pkFoot .btn')].map(b=>{const r=b.getBoundingClientRect();return [b.innerText.replace('\\n','/'),Math.round(r.left),Math.round(r.right)]}))")); await pg.click('#pkClose'); await pg.wait_for_timeout(200); print('開ける前', a, 'めくったあと', c, '閉じたあと', await on(), await pg.inner_text('#lToast'), errs); await b.close()
asyncio.run(main())
