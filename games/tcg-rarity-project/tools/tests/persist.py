# 本当に閉じて開き直しても残るか（localStorage を書きかえる仕掛けは使わない）。同じブラウザの中で、ページを開き直しながら確かめる
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
KEY="JSON.stringify([__dbg.S.phase,__dbg.S.match,__dbg.S.money,__dbg.S.owned.length,__dbg.S.deck,__dbg.S.settings.theme,__dbg.S.log.length,Object.keys(__dbg.S.ach).length])"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files'])
        cx=await b.new_context(viewport={'width':1280,'height':800}); err=[]
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await cx.route('**/*',route)
        async def opn():
            pg=await cx.new_page(); pg.on('pageerror',lambda e: err.append(str(e)[:200])); await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=60000); await pg.wait_for_timeout(1200); return pg
        async def cont(pg): await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(1200)
        pg=await opn(); ok('はじめは「つづきから」がない',not await pg.is_visible('#bCont')); await pg.click('#bNew'); await do_draft(pg,9); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(1500); a=await pg.evaluate(KEY); await pg.close()
        pg=await opn(); ok('ドラフトのあと、開き直すと「つづきから」が出る',await pg.is_visible('#bCont')); await cont(pg); c=await pg.evaluate(KEY); ok('　同じ状態',a==c,a[:90],c[:90])
        await pg.evaluate("__dbg.S.stats.tut={battle:1,after:1};void __dbg.sim('p')"); await pg.wait_for_timeout(1500); a=await pg.evaluate(KEY); await pg.close()
        pg=await opn(); await cont(pg); c=await pg.evaluate(KEY); ok('対戦のあと',a==c,a[:60],c[:60])
        await pg.click('[data-tab=settings]:visible'); await pg.wait_for_timeout(500); await pg.click('[data-thm=dark]'); await pg.wait_for_timeout(300); a=await pg.evaluate(KEY); await pg.close()
        pg=await opn(); await cont(pg); c=await pg.evaluate(KEY); ok('設定を変えたあと',a==c)
        await pg.click('[data-tab=settings]:visible'); await pg.wait_for_timeout(400); await pg.click('[data-title]'); await pg.wait_for_timeout(700); await pg.click('#bVs'); await pg.wait_for_timeout(800); await pg.click('#vSet'); await pg.click('[data-vk=t][data-vi="0"]'); await pg.close()
        pg=await opn(); await cont(pg); c2=await pg.evaluate(KEY); x,y=json.loads(c),json.loads(c2); ok('対人モードに入ったまま閉じたあと',x[:5]==y[:5] and x[6:]==y[6:] and y[5]=='light',c2[:70])
        # 2つのタブ：片方で遊んでから、もう片方で遊ぶ
        q=await opn(); await pg.bring_to_front(); await pg.evaluate("void __dbg.sim('p')"); await pg.wait_for_timeout(1200); m1=await pg.evaluate("__dbg.S.match"); await q.bring_to_front(); await cont(q); ok('別のタブで進めた分が、もう片方の「つづきから」に出る',await q.evaluate("__dbg.S.match")==m1)
        await q.evaluate("void __dbg.sim('c')"); await q.wait_for_timeout(1500); await pg.bring_to_front(); await pg.wait_for_timeout(2500); ok('開いたままのタブも追いつく',await pg.evaluate("__dbg.S.match")==m1+1,await pg.evaluate("__dbg.S.match"),m1+1)
        # 片方が対戦中に、もう片方が進んだ
        await pg.evaluate("void startMatch()"); await pg.wait_for_function("__dbg.choosing",timeout=120000); await q.bring_to_front(); await q.evaluate("void __dbg.sim('p')"); await q.wait_for_timeout(1200); mq=await q.evaluate("__dbg.S.match"); print('   対戦中のタブ',await pg.evaluate("__dbg.S.match"),'もう片方',mq)
        await cx.close(); await b.close(); print('エラー',err,'NG',ng)
asyncio.run(main())
