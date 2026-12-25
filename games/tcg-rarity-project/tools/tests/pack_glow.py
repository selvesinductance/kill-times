# パックの開封演出（v3.47）：順位ごとの光。10位まで＝ゲーミング色、100位まで＝金色、300位まで＝銀色。引数：pc / ph / sm / land、dark
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
SZ={'pc':(1280,800),'ph':(390,844),'sm':(320,568),'land':(844,390)}
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k in (sys.argv[1:] or ['pc','ph']):
            pg,errs=await newpage(b,*SZ[k],open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(2500); await E("go('shop')"); await E("__dbg.S.gpack=3; renderLobby()"); await pg.wait_for_timeout(1500)
            R=[1,10,11,100,101,300,301,5,50,900] # この順位のカードを出す
            await pg.evaluate("""R=>{const o=__dbg.order(),N=__dbg.st.N,q=R.map(r=>(o[r-1]+.5)/N),m=Math.random;window.__rk=R.map(r=>o[r-1]);let n=0;Math.random=()=>n<q.length?q[n++]:m();document.querySelector('[data-pack]').click();Math.random=m}""",R)
            await pg.wait_for_timeout(900); await pg.click('#pkBtnOpen'); await pg.wait_for_selector('#pkGrid:not(.hide)',timeout=15000); await pg.wait_for_timeout(300)
            pre=await E("[...document.querySelectorAll('.pgl')].filter(e=>getComputedStyle(e).opacity>0&&!e.closest('.pk').classList.contains('open')).length"); ok(k+' めくる前は光らない',pre==0,pre)
            await pg.click('#pkAll'); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'/tmp/glow_{k}.png')
            g=await E("[...document.querySelectorAll('#pkGrid .pk')].map(e=>(e.querySelector('.pgl')||{className:'-'}).className.replace('pgl ',''))"); rk=await E("__rk.map(i=>__dbg.rank(i))")
            ok(k+' 順位と光',g==['g1' if r<=10 else 'g2' if r<=100 else 'g3' if r<=300 else '-' for r in rk],list(zip(rk,g)))
            ok(k+' 横にはみ出さない',not (o:=await E("[...document.querySelectorAll('#pack *')].filter(e=>!e.closest('.pgl')&&e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.right>innerWidth+1}).map(e=>e.className||e.tagName).slice(0,5)")),o)
            xs=await pg.query_selector_all('.pk.new .pkc')
            for x in xs[1:4]: await x.click()
            await pg.mouse.move(2,2); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/glow_{k}_sel.png')
            ok(k+' 閉じられる',await pg.is_visible('#pkClose')); await pg.click('#pkClose'); await pg.wait_for_timeout(400); ok(k+' エラーなし',not errs,errs); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
