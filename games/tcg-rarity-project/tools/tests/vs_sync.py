# 対人モード：同じカードがぶつかったとき（シンクロ）、長い名前、画面の向きを変えたとき、シャッフル
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
PICK="!!(__dbg.VS.m&&__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1])"; REV="!document.querySelector('#vR').classList.contains('hide')"
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,W,H in (('pc',1280,800),('ph',390,844)):
            pg,e=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            async def play(i,j):
                for s,x in ((0,i),(1,j)): await E("([s,x])=>{__dbg.vsPress(s,x);__dbg.vsPress(s,x)}",[s,x])
            await E("document.querySelector('#bVs').click()"); await pg.wait_for_timeout(600); await E("document.querySelector('#vGo').click()"); await pg.wait_for_function(PICK,timeout=120000)
            await E("(()=>{const M=__dbg.VS.m;M.hand[1][2].id=M.hand[0][1].id})()"); await play(1,2); await pg.wait_for_function(REV,timeout=60000); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/survey/s_{k}_sync.png',timeout=120000)
            ok(k+' 同じカードはシンクロで0点',await E("__dbg.VS.m.sc+''")=='0,0',await E("document.querySelector('#vR').innerText.replace(/\\n+/g,' / ')")); sid=await E("__dbg.VS.m.draws[0]")
            await pg.wait_for_function(PICK,timeout=60000); await E("(()=>{const f=n=>CARDS.findIndex(c=>c[1]===n),L=CARDS.map((c,i)=>[c[1].length,i]).sort((a,b)=>b[0]-a[0]),M=__dbg.VS.m;M.hand[0][0].id=f('TCG、でもレアリティが多すぎる');M.hand[1][0].id=L[0][1]})()"); await play(0,0); await pg.wait_for_function(REV,timeout=60000); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/survey/s_{k}_long.png',timeout=120000)
            ov=await E("[...document.querySelectorAll('#vR *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight)}).map(e=>e.textContent)"); ok(k+' 長い名前がはみ出さない',not ov,ov)
            await pg.wait_for_function(PICK,timeout=60000); await pg.set_viewport_size({'width':H,'height':W}); await pg.wait_for_timeout(1500); await pg.screenshot(path=f'/tmp/survey/s_{k}_turn.png',timeout=120000)
            ok(k+' 向きを変えると並べ方が変わる',await E("document.querySelector('#vs').classList.contains('face')")==(W>H)); await play(3,3); await pg.wait_for_function(REV,timeout=60000); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/survey/s_{k}_turnrev.png',timeout=120000); await pg.set_viewport_size({'width':W,'height':H})
            for _ in range(8):
                await pg.wait_for_timeout(300)
                await pg.wait_for_function("(!!(__dbg.VS.m&&__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1]))||!document.querySelector('#vW').classList.contains('hide')",timeout=60000)
                if await E("!document.querySelector('#vW').classList.contains('hide')"): break
                j=await E("[0,1].map(s=>__dbg.VS.m.hand[s].findIndex(Boolean))"); await play(*j)
                await pg.wait_for_function("!(__dbg.VS.m&&__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1])")
            await pg.wait_for_timeout(500); await E("document.querySelector('[data-va=home]').click()"); await pg.wait_for_timeout(500); t=await E("(document.querySelector('.place')||{}).innerText||''"); await pg.screenshot(path=f'/tmp/survey/s_{k}_place.png',timeout=120000); ok(k+' 順位を決めてください','順位を決めてください' in t,t[:70].replace('\n',' / '))
            await E("(()=>{const n=document.querySelector('#pNum');n.value=7;n.oninput();document.querySelector('#pOk').click()})()"); await pg.wait_for_timeout(600); ok(k+' 決めた順位になる',await E("i=>__dbg.rank(i)",sid)==7); ok(k+' ホームに戻る',await E("!document.querySelector('#vHome').classList.contains('hide')"))
            await E("document.querySelector('#vGo').click()"); await pg.wait_for_function(PICK,timeout=120000); ok(k+' ホームからでも動いた順位のまま',await E("i=>__dbg.rank(i)",sid)==7); ok(k+' エラーなし',not e,e); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(m())
