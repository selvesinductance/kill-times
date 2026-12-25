# インサイダー情報の値段（1000〜3000）と、急変の頻度「なし」のとき（v3.06）
import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        raw = open('/tmp/lobby_save.json').read()
        for W,H,tag in [(1280,900,'pc'),(390,844,'ph')]:
            pg, errs = await newpage(b, W, H, raw); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); E=pg.evaluate
            pr=await E("__dbg.S.insPrice"); ck(tag+' 前のセーブの値段が範囲に入る', 1000<=pr<=3000 and pr%100==0, pr)
            ps=await E("(async()=>{const o=[];for(let i=0;i<150;i++){await __dbg.sim('x');o.push(__dbg.S.insPrice)}return o})()"); ck('150戦の値段', min(ps)>=1000 and max(ps)<=3000 and len(set(ps))>12, (min(ps),max(ps),round(sum(ps)/len(ps)),len(set(ps))))
            await E("__dbg.S.insider=0; go('shop')"); m0=await E("__dbg.S.money"); pr=await E("__dbg.S.insPrice"); await pg.click('[data-insbuy]'); await pg.click('#insOk'); ck('買うと値段ぶん減る', await E("__dbg.S.money")==m0-pr, pr); ck('2つ目は買えない', await pg.is_disabled('[data-insbuy]'))
            await E("__dbg.sim('x')"); await E("__dbg.S.insider=1; go('settings')"); 
            if not await pg.query_selector('[data-freq="なし"]'): print('set画面', await E("document.querySelector('#lobby').innerText.slice(0,80)"))
            await pg.click('[data-freq="なし"]'); print('  設定の文:', await E("document.querySelector('[data-freq]').closest('section').innerText.split('\\n').slice(-1)[0]")); await pg.screenshot(path=f'/tmp/shots4/ins_set_{tag}.png')
            await E("go('shop')"); m0=await E("__dbg.S.money"); ck('なし：買えない', await pg.is_disabled('[data-insbuy]'), await pg.inner_text('[data-insbuy]')); ck('なし：もらった分は残っている', (await pg.inner_text('section[aria-label="インサイダー情報"] .pkp')).startswith('1つ'))
            await E("document.querySelector('[data-insbuy]').disabled=false; document.querySelector('[data-insbuy]').click()"); ck('なし：無理に押してもお金は減らない', await E("__dbg.S.money")==m0 and await E("__dbg.S.insider")==1 and not await pg.query_selector('#insOk'))
            await E("go('shop')"); el=await pg.query_selector('section[aria-label="インサイダー情報"]'); await el.scroll_into_view_if_needed(); await el.screenshot(path=f'/tmp/shots4/ins_none_{tag}.png'); ck('ボタンの文字がはみ出さない', await E("(()=>{const b=document.querySelector('[data-insbuy]');return b.scrollWidth<=b.clientWidth+1})()"))
            g=await E("(async()=>{for(let i=0;i<200;i++)await __dbg.sim('x');return __dbg.S.insider})()"); ck('なし：200戦でもらえない', g==1, g)
            if W>500:
                await E("go('home')"); await pg.wait_for_timeout(200); d=await pg.query_selector('[data-rot="2"]')
                if d: await d.click()
                await pg.wait_for_timeout(300); print('  ホーム:', await E("[...document.querySelectorAll('.shop6>div')].at(-1)?.innerText")); await pg.screenshot(path='/tmp/shots4/ins_home.png')
            await E("go('settings')"); await pg.click('[data-freq="ふつう"]'); await E("go('shop')"); ck('ふつうに戻すと買える・開けられる', not await pg.is_disabled('[data-insbuy]')); el=await pg.query_selector('section[aria-label="インサイダー情報"]'); await el.screenshot(path=f'/tmp/shots4/ins_ok_{tag}.png')
            # もらった情報があるときは、同じ金色のボタンで開ける（v3.07）
            await E("__dbg.S.insider=2; go('shop')"); m0=await E("__dbg.S.money"); T='section[aria-label="インサイダー情報"]'
            ck('もらった：ボタンの文字と個数', await pg.inner_text('[data-insbuy]')=='もらったインサイダー情報を開ける' and '2つ' in await pg.inner_text(T+' .pkp'), (await pg.inner_text(T+' .pkp')).replace('\n',' ')); ck('ボタンは1つだけ', await E("document.querySelectorAll('section[aria-label=\"インサイダー情報\"] button').length")==1)
            await (await pg.query_selector(T)).screenshot(path=f'/tmp/shots4/ins_gift_{tag}.png')
            if W>500: await E("go('home')"); d=await pg.query_selector('[data-rot="2"]'); await d.click(); await pg.wait_for_timeout(300); print('  ホーム:', await E("[...document.querySelectorAll('.shop6>div')].at(-1)?.innerText")); await (await pg.query_selector('.shop6')).screenshot(path='/tmp/shots4/ins_home.png'); await E("go('shop')")
            await E("__dbg.S.money=500; go('shop')"); ck('お金が足りなくても開けられる', not await pg.is_disabled('[data-insbuy]')); await E(f"__dbg.S.money={m0}")
            # もらった分も買った分も合わせて、1回の合間に1つだけ（v3.08）
            for k in (1,0):
                await pg.click('[data-insbuy]'); await pg.click('#insOk'); ck(f'開けると残り{k}つ、お金は減らない', await E("__dbg.S.insider")==k and await E("__dbg.S.money")==m0)
                ck('同じ合間では、もう開けられない・買えない', await pg.is_disabled('[data-insbuy]'), (await pg.inner_text('[data-insbuy]')).replace('\n',''))
                await (await pg.query_selector(T)).screenshot(path=f'/tmp/shots4/ins_used{k}_{tag}.png')
                await E("document.querySelector('[data-insbuy]').disabled=false; document.querySelector('[data-insbuy]').click()"); ck('無理に押しても変わらない', await E("__dbg.S.insider")==k and await E("__dbg.S.money")==m0 and await E("__dbg.S.intel.length")==1)
                await E("(async()=>{const g=__dbg.S.insider;await __dbg.sim('x');__dbg.S.insider=g})()"); await E("go('shop')"); m0=await E("__dbg.S.money"); ck('次の対戦のあとは、また押せる', not await pg.is_disabled('[data-insbuy]'), await pg.inner_text('[data-insbuy]'))
            pr=await E("__dbg.S.insPrice"); await pg.click('[data-insbuy]'); await pg.click('#insOk'); ck('もらった分がなくなると、いつも通り1つ買える', await E("__dbg.S.money")==m0-pr and await pg.is_disabled('[data-insbuy]')); await E("__dbg.S.insider=1; go('shop')"); ck('買ったあとは、もらった分も次の合間まで待つ', await pg.is_disabled('[data-insbuy]'))
            await (await pg.query_selector(T)).screenshot(path=f'/tmp/shots4/ins_after_{tag}.png'); print(tag,'errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
