# 市場の確認：今日の5枚を買う→編成、インサイダー情報、パック、相場当て（PCとスマホ）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage, OUT
from playwright.async_api import async_playwright
async def run(b, W, H, tag):
    save=open('/tmp/shop_save.json').read()
    pg, errs = await newpage(b, W, H, save)
    S = lambda e: pg.evaluate(e)
    st = lambda: S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1'))")
    await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1200)
    await pg.click('[data-tab=shop]:visible'); await pg.wait_for_timeout(600)
    print(tag, 'shop visible current:', await S("document.querySelector('[aria-current=page]')?.dataset.tab"), 'next', await S("JSON.stringify(__dbg.next)"), 'news', await S("JSON.stringify(__dbg.mnews)"))
    await pg.screenshot(path=f'{OUT}/{tag}_shop.png', full_page=False)
    s0 = await st()
    bt = await pg.query_selector('[data-buy]:not([disabled])')
    if bt:
        await bt.click(); await pg.wait_for_timeout(400)
        s1 = await st(); print(tag, 'buy: money', s0['money'], '->', s1['money'], 'owned', len(s0['owned']), '->', len(s1['owned']), 'bought', s1['bought'])
        await pg.click('[data-bdeck]'); await pg.wait_for_timeout(300)
        print(tag, 'deck has bought', s1['bought'][0] in (await st())['deck'])
    await pg.click('[data-insbuy]'); await pg.wait_for_timeout(500)
    await pg.screenshot(path=f'{OUT}/{tag}_insider.png'); await pg.click('#insOk'); await pg.wait_for_timeout(300)
    await pg.screenshot(path=f'{OUT}/{tag}_shop2.png')
    await pg.click('[data-pack]'); await pg.wait_for_timeout(1100); await pg.screenshot(path=f'{OUT}/{tag}_pack_mid.png')
    await pg.wait_for_timeout(2600); await pg.screenshot(path=f'{OUT}/{tag}_pack_done.png')
    d0 = len((await st())['deck'])
    sa = await pg.query_selector('#pkSelAll')
    if sa: await sa.click(); await pg.wait_for_timeout(200)
    await pg.click('#pkClose'); await pg.wait_for_timeout(400)
    s2 = await st(); print(tag, 'pack: deck', d0, '->', len(s2['deck']), 'money', s2['money'], 'dex', len(s2['dex']))
    await pg.click('[data-tab=home]:visible'); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/{tag}_home.png')
    await pg.click('[data-tab=shop]:visible'); await pg.wait_for_timeout(300)
    await pg.click('[data-quiz]'); await pg.wait_for_timeout(800); await pg.screenshot(path=f'{OUT}/{tag}_quiz.png')
    m0 = (await st())['money']
    for k in range(3):
        a = await S('__dbg.qz'); await pg.click(f'[data-qz="{a}"]'); await pg.wait_for_timeout(300)
        if k == 2: await pg.screenshot(path=f'{OUT}/{tag}_quiz_ok.png')
        await pg.wait_for_timeout(1000)
    a = await S('__dbg.qz'); await pg.click(f'[data-qz="{1-a}"]'); await pg.wait_for_timeout(1700)
    await pg.screenshot(path=f'{OUT}/{tag}_quiz_end.png')
    s3 = await st(); print(tag, 'quiz money', m0, '->', s3['money'], 'best', s3['stats'].get('quizBest'))
    await pg.click('#qzBack'); await pg.wait_for_timeout(500)
    print(tag, 'back in lobby', await pg.is_visible('#lobby'), 'errors', errs[:8])
    await pg.close()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        await run(b, 1280, 800, 'spc'); await run(b, 390, 844, 'sph')
        await b.close()
asyncio.run(main())
