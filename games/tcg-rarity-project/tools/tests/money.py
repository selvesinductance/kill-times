# 所持金を本番の額に戻したあと（v3.57）：前のセーブから試作の 1,000,000 を1回だけ引く。はじめての人は 10,000。実績の名前のナビのアイコン
import asyncio,json,sys
sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
from playwright.async_api import async_playwright
K='tcg-rarity-battle-v1'; ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); err=[]
        async def ctx(vp={'width':1280,'height':800}):
            cx=await b.new_context(viewport=vp)
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                else: await r.continue_()
            await cx.route('**/*',route); return cx
        async def opn(cx): pg=await cx.new_page(); pg.on('pageerror',lambda e: err.append(str(e)[:200])); await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=60000); await pg.wait_for_timeout(700); return pg
        async def cont(pg): await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(700)
        M="__dbg.S.money"
        for m,w in ((1000000,10000),(1234567,234567),(980000,10000)):
            cx=await ctx(); pg=await opn(cx); d=json.loads(open('/tmp/lobby_save.json').read()); d['money']=m; d.pop('m0',None); await pg.evaluate("([k,s])=>localStorage.setItem(k,s)",[K,json.dumps(d,ensure_ascii=False)]); await pg.close()
            pg=await opn(cx); await cont(pg); a=await pg.evaluate(M); ok(f'前のセーブ {m:,} → {w:,}',a==w,a); await pg.evaluate("void __dbg.sim('c')"); await pg.wait_for_timeout(700); await pg.close(); pg=await opn(cx); await cont(pg); c=await pg.evaluate(M); ok('　開き直しても、もう引かれない',c==w,c)
            if m==1234567:
                await pg.click('[data-tab=settings]:visible'); await pg.wait_for_timeout(300); await pg.check('#rstKeep'); await pg.click('[data-reset]'); await pg.wait_for_timeout(200); await pg.click('#cYes'); await pg.wait_for_timeout(600); ok('　「所持金を残す」でリセット',await pg.evaluate(M)==w,await pg.evaluate(M))
            await cx.close()
        cx=await ctx(); pg=await opn(cx); await pg.click('#bNew'); await do_draft(pg,9); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(700); ok('はじめての人は 10,000',await pg.evaluate(M)==10000); await pg.close(); pg=await opn(cx); await cont(pg); ok('　開き直しても 10,000',await pg.evaluate(M)==10000)
        await pg.click('[data-tab=log]:visible'); await pg.click('[data-logsub=ach]'); await pg.wait_for_timeout(400)
        L=await pg.evaluate("[...document.querySelectorAll('.achr .t')].filter(e=>e.querySelector('svg')).map(e=>[e.textContent,e.querySelectorAll('svg').length])"); print(*L,sep='\n')
        ok('c8 のゲージ',await pg.evaluate("[...document.querySelectorAll('.achr')].find(e=>e.textContent.includes('所持金が1,000,000')).innerText.includes('10,000 / 1,000,000')")); await pg.evaluate("document.querySelector('#lMain').scrollTop=0"); await pg.screenshot(path='/tmp/nav_pc.png',full_page=False)
        await pg.evaluate("document.querySelectorAll('.achl')[1].scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path='/tmp/nav_pc2.png'); await pg.click('[data-tab=shop]:visible'); await pg.wait_for_timeout(700); await pg.screenshot(path='/tmp/nav_shop.png'); await pg.click('[data-tab=home]:visible'); await pg.wait_for_timeout(700); await pg.screenshot(path='/tmp/nav_home.png')
        await pg.set_viewport_size({'width':390,'height':844}); await pg.wait_for_timeout(500); await pg.click('[data-tab=log]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-logsub=ach]'); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('.achl')[1].scrollIntoView()"); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/nav_ph.png')
        await b.close(); print('エラー',err,'NG',ng)
asyncio.run(main())
