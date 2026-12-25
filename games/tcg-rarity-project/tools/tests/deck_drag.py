# PCのデッキのドラッグ：落としたあと、枠の目印（.over）が残らない。中身が正しい。スマホのスイッチは、すべらずすぐ切り替わる（v3.60）
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg,errs=await newpage(b,1280,800,open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800)
        await E("(()=>{const S=__dbg.S;for(let i=0;i<60;i++)if(!S.ownedSet.has(i*5))addOwned(i*5);S.deck=S.owned.slice(0,20);go('home');go('deck');return 0})()"); await pg.wait_for_timeout(400)
        for a,z in (('out','in'),('in','out'),('out','in')):
            c=await E(f"+document.querySelector('.dkc[data-drop={a}] .drow').dataset.card"); await pg.drag_and_drop(f'.dkc[data-drop={a}] .drow',f'.dkc[data-drop={z}]',target_position={'x':200,'y':200}); await pg.wait_for_timeout(200)
            r=await E(f"({{over:document.querySelectorAll('.over').length,here:!!document.querySelector('.dkc[data-drop={z}] .drow[data-card=\"{c}\"]'),there:!!document.querySelector('.dkc[data-drop={a}] .drow[data-card=\"{c}\"]'),deck:__dbg.S.deck.includes({c})}})"); ok(f'{a}→{z}',r=={'over':0,'here':True,'there':False,'deck':z=='in'},r)
        ok('エラーなし',not errs,errs); await pg.close()
        pg,errs=await newpage(b,390,844,open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800); await E("(()=>{go('deck');return 0})()")
        r=await E("(()=>{const e=document.querySelector('[data-dsw]'),q=()=>getComputedStyle(e,'::after').left,a=q();e.click();return [a,q(),e.isConnected]})()"); ok('スイッチはすぐ切り替わる',r[2] and set(r[:2])=={'2px','22px'},r); ok('エラーなし',not errs,errs)
        await b.close(); print('NG',ng)
asyncio.run(main())
