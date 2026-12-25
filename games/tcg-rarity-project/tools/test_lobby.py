import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
# ロビーの確認：PCで ドラフト → ロビーの各画面 → 対戦1回 → ホームとログ。セーブを書き出してスマホでも各画面を撮る
import asyncio, sys, json
from playwright.async_api import async_playwright
OUT='/tmp/shots3'
async def newpage(b, W, H, save=None):
    pg = await b.new_page(viewport={'width':W,'height':H}, device_scale_factor=1)
    errs=[]
    pg.on('console', lambda m: errs.append(f'{m.type}: {m.text}') if m.type in ('error',) else None)
    pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
    async def route(r):
        u=r.request.url
        if 'three.min.js' in u: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
        else: await r.continue_()
    await pg.route('**/*', route)
    if save: await pg.add_init_script(f"try{{localStorage.setItem('tcg-rarity-battle-v1', {json.dumps(save)});}}catch(e){{}}")
    await pg.goto('file:///home/claude/battle/index.html')
    await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=30000)
    await pg.wait_for_timeout(1500)
    return pg, errs
async def tabs(pg, tag, extra=True):
    for t in ['home','log','market','deck','settings']:
        sel = f'#lGear' if t=='settings' and await pg.is_visible('#lGear') else f'[data-tab={t}]:visible'
        await pg.click(sel); await pg.wait_for_timeout(700)
        await pg.screenshot(path=f'{OUT}/{tag}_{t}.png')
        if t=='settings' and await pg.is_visible('#lGear'): await pg.click('#lGear'); await pg.wait_for_timeout(300)
    # 市場は押しても反応しない
    before = await pg.evaluate("document.querySelector('[aria-current=page]')?.dataset.tab")
    await pg.click('[data-tab=shop]:visible'); await pg.wait_for_timeout(300)
    after = await pg.evaluate("document.querySelector('[aria-current=page]')?.dataset.tab")
    print(tag, 'shop click: before', before, 'after', after)
async def play(pg):
    await pg.click('[data-tab=home]:visible'); await pg.wait_for_timeout(300)
    await pg.click('#lGo')
    for i in range(600):
        await pg.wait_for_timeout(250)
        if await pg.is_visible('#endBox'): break
        if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk'); continue
        if await pg.evaluate('__dbg.choosing'):
            await pg.keyboard.press('1'); await pg.wait_for_timeout(200); await pg.keyboard.press('1')
    for k in range(40):
        if await pg.is_visible('#lobby'): break
        if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
        nx = await pg.query_selector('#endBox:not(.hide) .btn.pri')
        if nx and await nx.is_visible(): 
            try: await nx.click()
            except Exception: pass
        await pg.wait_for_timeout(600)
    await pg.wait_for_timeout(1500)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await newpage(b, 1280, 800)
        await pg.click('#bNew')
        await do_draft(pg, 12); await pg.wait_for_timeout(1800)
        await tabs(pg, 'pc0')
        # 理想の並びに3つ入れる
        await pg.click('[data-tab=market]:visible'); await pg.wait_for_timeout(400)
        for k in range(3):
            bt = (await pg.query_selector_all('[data-iadd]:not([disabled])'))[k*3]; await bt.click(); await pg.wait_for_timeout(250)
        await pg.screenshot(path=f'{OUT}/pc0_market_ideal.png')
        n_matches = int(sys.argv[1]) if len(sys.argv)>1 else 1
        for m in range(n_matches):
            await play(pg); print('match', m+1, 'done; lobby visible', await pg.is_visible('#lobby'))
        await tabs(pg, 'pc1')
        await pg.click('[data-tab=deck]:visible'); await pg.wait_for_timeout(400)
        await pg.click('[data-dksub=dex]'); await pg.wait_for_timeout(600); await pg.screenshot(path=f'{OUT}/pc1_dex.png')
        await pg.click('[data-tab=log]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-logsub=ach]'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'{OUT}/pc1_ach.png')
        save = await pg.evaluate("localStorage.getItem('tcg-rarity-battle-v1')")
        print('PC errors:', errs[:10])
        open('/tmp/lobby_save.json','w').write(save)
        await pg.close()
        pg, errs = await newpage(b, 390, 844, save)
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1800)
        await tabs(pg, 'ph')
        await pg.click('[data-tab=market]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-mksub=ideal]'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'{OUT}/ph_market_ideal.png')
        await pg.click('[data-tab=deck]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-dksub=dex]'); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/ph_dex.png')
        await pg.click('[data-tab=home]:visible'); await pg.wait_for_timeout(300)
        await pg.click('[data-fold]'); await pg.wait_for_timeout(400); await pg.screenshot(path=f'{OUT}/ph_home_folded.png'); await pg.click('[data-fold]')
        # ダーク
        await pg.click('#lGear'); await pg.wait_for_timeout(300); await pg.click('[data-theme=dark]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'{OUT}/ph_settings_dark.png')
        await pg.click('#lGear'); await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/ph_home_dark.png')
        print('phone errors:', errs[:10])
        await b.close()
if __name__ == '__main__': asyncio.run(main())
