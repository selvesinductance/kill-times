# ログの「もっと見る」（v3.60）：新しい200戦だけ先に出す。数・押したあと・古い対戦を選んだとき・スクロール・速さ
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
MK="""n=>{const S=__dbg.S,e=S.log[0];S.log=[];for(let i=1;i<=n;i++)S.log.push({...e,n:i,winner:i%3?'p':'c',assetAfter:98000+i*37%5000,idx:8700+i%90});S.match=n;go('home');go('log');document.querySelector('#lMain [data-log]').click();go('home');go('log');return 0}"""
CNT="()=>({row:document.querySelectorAll('#lMain .lgr,#lMain .lgdet .lk').length,btn:(document.querySelector('[data-logmore]')||{}).textContent||'',first:(document.querySelector('.lglist').innerText.match(/第([0-9]+)戦/)||[])[1],sel:[...document.querySelectorAll('#lMain [data-log][aria-pressed=true],#lMain [data-log][aria-selected=true],#lMain [data-log][aria-current=true],#lMain [data-log][aria-expanded=true]')].map(e=>e.dataset.log)})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,W,H in (('pc',1280,800),('ph',390,844)):
            pg,errs=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800)
            for n,want in ((1,1),(199,199),(200,200),(201,200),(1200,200)):
                await E(MK,n); r=await E(CNT); ok(f'{k} {n}戦のとき {want}行',r['row']==want and (r['btn']=='')==(n<=200) and int(r['first'])==n,r)
            await pg.wait_for_timeout(300); await E("document.querySelector('[data-logmore]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/logmore_{k}.png')
            q="()=>{const e=document.querySelector('#lMain [data-log=\"1010\"]');return Math.round(e.getBoundingClientRect().top)}"
            y0=await E(q); await pg.click('[data-logmore]'); await pg.wait_for_timeout(300); y1=await E(q); r=await E(CNT); ok(k+' 押すと600行',r['row']==600 and '600' in r['btn'],r); ok(k+' 押しても位置が動かない',abs(y0-y1)<=1,y0,y1)
            await pg.click('[data-logmore]'); await pg.wait_for_timeout(200); await pg.click('[data-logmore]') if (await E(CNT))['btn'] else None; await pg.wait_for_timeout(200); r=await E(CNT); ok(k+' 全部出たらボタンが消える',r['row']==1200 and r['btn']=='',r)
            await E("document.querySelector('#lMain [data-log=\"40\"]').scrollIntoView({block:'center'})"); await pg.click('#lMain [data-log="40"]'); await pg.wait_for_timeout(300); y=await E("document.querySelector('#lMain').innerText.includes('第40戦')"); ok(k+' 古い対戦を開ける',y)
            await E("(()=>{go('home');go('log');return 0})()"); r=await E(CNT); s=await E("(()=>{const e=document.querySelector('#lMain [data-log=\"40\"]');return !!e})()"); print('  ',k,'開き直したあと',r['row'],r['btn'],'選んだ40戦が出ている',s)
            t=await E("(()=>{const a=[];for(let i=0;i<4;i++){go('home');const t=performance.now();go('log');document.body.offsetHeight;a.push(Math.round(performance.now()-t))}return a})()"); print('  ',k,'ログを開く時間(ms)',t)
            ok(k+' エラーなし',not errs,errs); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
