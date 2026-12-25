# ロビーの操作の確認（セーブを読み込んで、対戦はしない）
import asyncio, json, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage, OUT
from playwright.async_api import async_playwright
async def main():
    save=open('/tmp/lobby_save.json').read()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await newpage(b, 1280, 800, save)
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1200)
        S = lambda e: pg.evaluate(e)
        # 理想の並び：つまみで1番目を3番目へ
        await pg.click('[data-tab=market]:visible'); await pg.wait_for_timeout(300)
        before = await S("[...document.querySelectorAll('#idList .irow .ab')].map(x=>x.textContent)")
        g = await pg.query_selector('[data-grip="0"]'); bb = await g.bounding_box()
        await pg.mouse.move(bb['x']+bb['width']/2, bb['y']+bb['height']/2); await pg.mouse.down()
        for k in range(10): await pg.mouse.move(bb['x']+bb['width']/2, bb['y']+bb['height']/2 + k*11); await pg.wait_for_timeout(20)
        await pg.screenshot(path=f'{OUT}/t_drag.png'); await pg.mouse.up(); await pg.wait_for_timeout(300)
        after = await S("[...document.querySelectorAll('#idList .irow .ab')].map(x=>x.textContent)")
        print('ideal', before, '->', after)
        # 検索
        await pg.fill('#mkQ', 'レア'); await pg.wait_for_timeout(300); print('search rows', await S("document.querySelectorAll('#mkList .mrow').length"), await S("document.querySelector('#mkInfo').textContent"))
        # デッキ：＋と−、保存
        await pg.click('[data-tab=deck]:visible'); await pg.wait_for_timeout(300)
        n0 = await S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1')).deck.length")
        await pg.click('[data-dadd]'); await pg.wait_for_timeout(200); await pg.click('[data-ddel]'); await pg.wait_for_timeout(200); await pg.click('[data-ddel]'); await pg.wait_for_timeout(200)
        n1 = await S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1')).deck.length"); print('deck', n0, '->', n1)
        await pg.click('[data-csave]'); await pg.wait_for_timeout(300); await pg.click('#cOk'); await pg.wait_for_timeout(500)
        await pg.screenshot(path=f'{OUT}/t_combo.png')
        await pg.click('[data-dall]'); await pg.wait_for_timeout(200); await pg.click('[data-dall]'); await pg.wait_for_timeout(200)
        print('after すべて x2 deck', await S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1')).deck.length"), 'btn', await S("document.querySelector('[data-dall]').textContent"))
        await pg.click('[data-combo="0"]'); await pg.wait_for_timeout(300); print('combo applied deck', await S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1')).deck.length"))
        # 8枚未満で対戦できない
        await pg.click('[data-dall]'); await pg.wait_for_timeout(200)
        if (await S("document.querySelector('[data-dall]').textContent")) == 'すべて解除': await pg.click('[data-dall]'); await pg.wait_for_timeout(200)
        await pg.click('[data-tab=home]:visible'); await pg.wait_for_timeout(400)
        print('lGo disabled', await S("document.querySelector('#lGo').disabled"), 'warn', await S("document.querySelector('#lWarn').textContent"))
        await pg.screenshot(path=f'{OUT}/t_home_empty.png')
        await pg.click('[data-tab=deck]:visible'); await pg.wait_for_timeout(200); await pg.click('[data-combo="0"]'); await pg.wait_for_timeout(200)
        # 設定：頻度を変える → リセット
        await pg.click('[data-tab=settings]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-freq="カオス"]'); await pg.wait_for_timeout(200)
        print('freq', await S("JSON.parse(localStorage.getItem('tcg-rarity-battle-v1')).settings.freq"))
        await pg.click('[data-reset]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'{OUT}/t_reset_confirm.png'); await pg.click('#cYes'); await pg.wait_for_timeout(800)
        st = await S("(()=>{const o=JSON.parse(localStorage.getItem('tcg-rarity-battle-v1'));return {phase:o.phase,owned:o.owned.length,dex:o.dex.length,ach:Object.keys(o.ach).length,ideal:o.ideal.length,freq:o.settings.freq,log:(o.log||[]).length,money:o.money,combos:(o.combos||[]).length}})()")
        print('after reset', st, 'draft visible', await pg.is_visible('#draft'))
        print('errors', errs[:10])
        await b.close()
asyncio.run(main())
