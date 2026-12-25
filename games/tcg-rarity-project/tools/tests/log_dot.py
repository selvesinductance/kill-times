# ログの赤い点：デッキのカードに急変があった対戦だけ（v3.04）
import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,tag in [(1280,900,'pc'),(390,844,'ph')]:
            pg, errs = await newpage(b, W, H, open('/tmp/lobby_save.json').read()); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); E=pg.evaluate
            old=await E("JSON.stringify((__dbg.S.log[0]||{}).news||null)"); print(tag,'前のセーブの記録', old)
            for ev,want in [('{burst:false,ev:null}',False),('{burst:false,ev:{kind:"surge",ids:[__dbg.S.deck[0]]}}',True),('{burst:false,ev:{kind:"surge",ids:[...Array(1111).keys()].filter(i=>!__dbg.S.deck.includes(i)).slice(0,3)}}',False),('{burst:false,ev:{kind:"gUp",g:CARDS[__dbg.S.deck[1]][3]}}',True),('{burst:false,ev:{kind:"list"}}',False)]:
                await E(f"__dbg.S.next={ev}"); await E("__dbg.sim('p')"); await E("go('log')")
                if await pg.get_attribute('[data-logsub=rec]','aria-selected')!='true': await pg.click('[data-logsub=rec]')
                if W<500 and await pg.query_selector('.lgdet [data-log="-1"]'): await pg.click('.lgdet [data-log="-1"]')
                n=await E("__dbg.S.log.at(-1).n"); d=await E(f"(()=>{{const r=document.querySelector('[data-log=\"{n}\"] .dot');return r?r.title:null}})()"); print('OK ' if (d is not None)==want else 'NG ', ev[:60], '→', d)
            await pg.wait_for_timeout(200); await pg.screenshot(path=f'/tmp/shots4/log_{tag}.png'); print('errs', errs); await pg.close()
        await b.close()
asyncio.run(main())
