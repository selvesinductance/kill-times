# はじめて遊ぶ人（完全リセットのあとも同じ）が、ドラフト → タイトルへ と進んだとき、「つづきから」が出るか
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
from playwright.async_api import async_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/battle/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        cx=await b.new_context(viewport={'width':1280,'height':800}); err=[]
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await cx.route('**/*',route); pg=await cx.new_page(); pg.on('pageerror',lambda e: err.append(str(e)[:200]))
        await pg.goto('file://'+F); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=60000); await pg.wait_for_timeout(1000); await pg.click('#bNew'); await do_draft(pg,9); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(1000)
        n=await pg.evaluate("__dbg.S.owned.length"); await pg.click('[data-tab=settings]:visible'); await pg.wait_for_timeout(500); await pg.click('[data-title]'); await pg.wait_for_timeout(900)
        v=await pg.is_visible('#bCont'); print('持っているカード',n,'タイトルに「つづきから」が出る',v)
        if not v: await pg.click('#bNew'); await pg.wait_for_timeout(900); print('「はじめから」を押すと 確かめる窓',await pg.is_visible('#modal'),'状態',await pg.evaluate("__dbg.S.phase+' '+__dbg.S.owned.length"))
        print('エラー',err); await b.close()
asyncio.run(main())
