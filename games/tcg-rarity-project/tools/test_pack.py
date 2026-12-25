# パックの絵と、上の端をなぞって開ける確認（PCとスマホ）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage, OUT
from playwright.async_api import async_playwright
async def run(b, W, H, tag, touch=False):
    save=open('/tmp/shop_save.json').read()
    pg, errs = await newpage(b, W, H, save)
    await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800)
    await pg.click('[data-tab=shop]:visible'); await pg.wait_for_timeout(1500)
    await pg.screenshot(path=f'{OUT}/{tag}_shoppack.png')
    await pg.click('[data-pack]'); await pg.wait_for_timeout(1500)
    await pg.screenshot(path=f'{OUT}/{tag}_tear0.png')
    bb = await pg.eval_on_selector('#pkCv', 'c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }')
    st = await pg.evaluate("(() => ({}))()")
    # 袋の位置（ptの値は外から見えないので、計算で出す）
    PWd = 190 if W <= 760 else 230; PHd = PWd*480/300; CW, CH = bb[2], bb[3]
    ox = bb[0] + (CW-PWd)/2; oy = bb[1] + CH - PHd - 14; ty = oy + 52*PWd/300
    x0 = ox + 6; await pg.mouse.move(x0, ty - 6); await pg.mouse.down()
    for i in range(1, 9): await pg.mouse.move(x0 + i*PWd*0.05, ty - 6 + i*0.5); await pg.wait_for_timeout(40)
    await pg.wait_for_timeout(120); await pg.screenshot(path=f'{OUT}/{tag}_tear_mid.png')
    for i in range(9, 20): await pg.mouse.move(x0 + i*PWd*0.05, ty - 6); await pg.wait_for_timeout(15)
    await pg.mouse.up(); await pg.wait_for_timeout(350); await pg.screenshot(path=f'{OUT}/{tag}_tear_fly.png')
    await pg.wait_for_timeout(700); await pg.screenshot(path=f'{OUT}/{tag}_tear_rise.png')
    await pg.wait_for_timeout(1400); await pg.screenshot(path=f'{OUT}/{tag}_tear_grid.png')
    await pg.wait_for_timeout(3000)
    print(tag, 'grid cards', await pg.evaluate("document.querySelectorAll('#pkGrid .pk.open').length"), 'errors', errs[:6])
    await pg.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        await run(b, 1280, 800, 'kpc'); await run(b, 390, 844, 'kph')
        await b.close()
asyncio.run(main())
