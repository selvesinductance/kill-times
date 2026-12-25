# 1人用の設定からタイトルへ戻る → つづきからで同じ状態に戻る → 対人モードにも入れる。対人のホームだけ、ぼかしが弱い
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,W,H in (('pc',1280,800),('ph',390,844)):
            pg,e=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800); await pg.click('#lGear' if k=='ph' else '[data-tab=settings]:visible'); await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'/tmp/survey/tt_{k}_set.png',timeout=120000); await E("document.querySelector('[data-thm=dark]').click()"); await pg.wait_for_timeout(400); await pg.screenshot(path=f'/tmp/survey/tt_{k}_dark.png',timeout=120000); await E("document.querySelector('[data-thm=light]').click()")
            a=await E("JSON.stringify([__dbg.S.match,__dbg.S.money,__dbg.S.deck,__dbg.S.v])"); await pg.locator('[data-title]').scroll_into_view_if_needed(); await pg.click('[data-title]'); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/survey/tt_{k}_title.png',timeout=120000)
            ok(k+' タイトルに戻る',await E("document.querySelector('#lobby').classList.contains('hide')&&!document.querySelector('#title').classList.contains('hide')&&getComputedStyle(document.querySelector('#title')).opacity==='1'")); ok(k+' お知らせや吹き出しが残らない',await E("!document.querySelector('#lToast').classList.contains('on')&&!document.querySelector('#lStock').classList.contains('on')"))
            await pg.click('#bVs'); await pg.wait_for_timeout(2500); ok(k+' 対人のホームのぼかし',abs(await E("__dbg.blur")-(.3 if k=='ph' else .45))<.03,await E("__dbg.blur")); await pg.screenshot(path=f'/tmp/survey/tt_{k}_vs.png',timeout=120000)
            await pg.click('#vGo'); await pg.wait_for_function("!!(__dbg.VS.m&&__dbg.VS.m.pick[0])",timeout=120000); await pg.wait_for_timeout(2500); ok(k+' 対戦中のぼかしは前と同じ',await E("__dbg.blur")>.95,await E("__dbg.blur")); await pg.click('#vPause'); await pg.click('[data-va=quit]'); await pg.wait_for_timeout(500); await pg.click('#vSet'); await pg.click('[data-va=title]'); await pg.wait_for_timeout(900)
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1500); ok(k+' つづきからで同じ状態',a==await E("JSON.stringify([__dbg.S.match,__dbg.S.money,__dbg.S.deck,__dbg.S.v])")); ok(k+' ホームから始まる',await E("!!document.querySelector('#lGo')&&document.querySelector('#lGo').offsetWidth>0")); ok(k+' エラーなし',not e,e); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(m())
