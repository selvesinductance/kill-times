# 条件が多い実績（c3・c4）のチェック（v3.50）：デッキの条件がそろっても、達成するまでは最後の1つが「まだ」のまま
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
ROW="""t=>{const e=[...document.querySelectorAll('.achl .achr')].find(x=>x.querySelector('.t')&&x.querySelector('.t').textContent.startsWith(t));return e&&{c:[...e.querySelectorAll('.achc span')].map(s=>[s.className,s.textContent]),g:e.innerText.includes('達成'),r:(b=>[b.left,b.right,Math.round(b.height)])(e.getBoundingClientRect()),o:[...e.querySelectorAll('.achc span')].some(s=>s.getBoundingClientRect().right>e.getBoundingClientRect().right)}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,w,h,dk in (('pc',1280,800,0),('ph',390,844,1),('sm',320,568,0)):
            pg,errs=await newpage(b,w,h,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1500)
            if dk: await E("(()=>{__dbg.S.settings.theme='dark';document.querySelector('#lobby').classList.add('dark');document.body.classList.add('dk')})()")
            show="logSub='ach'; go('log')"
            async def deck(js): await E(f"(()=>{{const S=__dbg.S,N=__dbg.st.N;const L={js};L.forEach(id=>{{if(!S.ownedSet.has(id))addOwned(id)}});S.deck=L;}})()"); await E("go('home')"); await pg.click('[data-tab=log]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-logsub=ach]'); await pg.wait_for_timeout(500)
            async def shot(t,n): 
                await E("t=>[...document.querySelectorAll('.achl .achr .t')].find(x=>x.textContent.startsWith(t)).scrollIntoView({block:'center'})",t); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/chk_{k}_{n}.png')
            await deck("(()=>{const a=[...Array(N).keys()],g=__dbg.card(a[5])[3];return a.filter(i=>__dbg.card(i)[3]===g).slice(0,20)})()")
            r=await E(ROW,'1種類の系統で構成され'); ok(k+' 系統と枚数がそろっても、3対0は「まだ」',[x[0] for x in r['c']]==['ok','ok','no'] and r['c'][2][1]=='3対0で勝利する' and not r['o'],r['c'],r['r']); await shot('1種類の系統で構成され','c3')
            await deck("__dbg.order().slice(0,8)")
            r=await E(ROW,'相場の上位8枚'); ok(k+' 上位8枚がそろっても、バブル崩壊しないは「まだ」',[x[0] for x in r['c']]==['ok','no'] and not r['o'],r['c'],r['r']); await shot('相場の上位8枚','c4')
            await E("(()=>{__dbg.S.stats.mono=1;__dbg.S.stats.top8ok=1;__dbg.ach()})()"); await E("go('log')"); await pg.wait_for_timeout(400)
            for t in ('1種類の系統で構成され','相場の上位8枚'): r=await E(ROW,t); ok(k+' 達成すると「達成」だけになる',r['g'] and not r['c'])
            ok(k+' エラーなし',not errs,errs); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
