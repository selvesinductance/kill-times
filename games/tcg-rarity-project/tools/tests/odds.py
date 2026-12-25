# 封入率表（パックの i の中。v3.31）
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ',n,x,flush=True)
G="""()=>{const t=document.querySelector('.tipw .tip'),r=t.getBoundingClientRect(),l=t.querySelector('.ls'),c=getComputedStyle(t),n=t.querySelector('.info')||document.querySelector('.tipw .info');const R=[...l.children];const hit=document.elementFromPoint(r.left+4,r.top+14);const hit2=document.elementFromPoint(r.right-5,r.bottom-14);return {vis:c.visibility==='visible'&&+c.opacity>.9,box:[r.left,r.top,r.right,r.bottom].map(Math.round),rows:R.length,one:new Set(R.map(d=>d.lastChild.textContent)).size,val:R[0]&&R[0].lastChild.textContent,first:R[0]&&R[0].firstChild.textContent,last:R.length&&R[R.length-1].firstChild.textContent,st:Math.round(l.scrollTop),top:!!(hit&&t.contains(hit)),bot:!!(hit2&&t.contains(hit2)),over:R.filter(d=>d.scrollWidth>d.clientWidth+1).length}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,t,touch in ((1280,800,'pc',0),(1920,945,'fhd',0),(1000,560,'low',0),(800,700,'sm',0),(390,844,'ph',1),(320,568,'phx',1)):
            sv=json.load(open('/tmp/lobby_save.json')); sv['settings']['theme']='dark' if t=='fhd' else 'light'
            pg,e=await newpage(b,W,H,json.dumps(sv)); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await E("go('shop')"); await pg.wait_for_timeout(9000)
            await E("document.querySelector('.tipw .info').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300)
            ck(t+' 開くまでは作らない', (await E(G))['rows']==0)
            if not touch:
                await pg.hover('.tipw .info'); await pg.wait_for_timeout(400); g=await E(G); ck(t+' カーソルで出る', g['vis'] and g['top'] and g['bot'] and g['box'][0]>=0 and g['box'][1]>=0 and g['box'][2]<=W, g)
                await pg.screenshot(path=f'/tmp/survey/od_{t}.png'); b0=await pg.evaluate("(()=>{const r=document.querySelector('.tipw .ls').getBoundingClientRect();return [r.left+80,r.top+90]})()")
                await pg.mouse.move(*b0,steps=14); await pg.wait_for_timeout(300); await pg.mouse.wheel(0,600); await pg.wait_for_timeout(500); g=await E(G); ck(t+' 中へ移っても消えず、スクロールできる', g['vis'] and g['st']>300, g['st']); await pg.mouse.click(*b0); await pg.wait_for_timeout(200); ck(t+' 中を押しても消えない', (await E(G))['vis'])
                await pg.mouse.move(5,5); await pg.wait_for_timeout(1500); ck(t+' 離れると消える', not (await E(G))['vis'])
                await E("(()=>{const f=[...document.querySelectorAll('#lobby button:not(:disabled)')].filter(e=>e.offsetWidth),k=f.indexOf(document.querySelector('.tipw .info'));f[k-1].focus()})()"); await pg.keyboard.press('Tab'); await pg.wait_for_timeout(500); await pg.keyboard.press('Tab'); await pg.wait_for_timeout(300); s0=(await E(G)); await pg.keyboard.press('End'); await pg.wait_for_timeout(700); s1=await E(G); ck(t+' キーボードでも出て、いちばん下まで行ける', s1['vis'] and s1['st']>20000, (s0['vis'],s1['st']))
            else:
                await pg.mouse.move(1,1); await E("document.querySelector('.tipw .info').click()"); await pg.wait_for_timeout(1800); g=await E(G); ck(t+' 押すと出る', g['vis'] and g['top'] and g['bot'] and g['box'][0]>=0 and g['box'][1]>=0 and g['box'][2]<=W, g); await pg.screenshot(path=f'/tmp/survey/od_{t}.png')
                await E("document.querySelector('.tipw .ls').scrollTop=9000"); await E("document.querySelector('.tipw .ls div:nth-child(380)').click()"); await pg.wait_for_timeout(200); ck(t+' 中を押しても消えない', (await E(G))['vis']); await E("document.querySelector('.tipw .info').click()"); await pg.wait_for_timeout(1200); ck(t+' もう一度押すと消える', not (await E(G))['vis'])
                await E("document.querySelector('.tipw .info').click()"); await pg.wait_for_timeout(200); await E("document.querySelector('#lMain').firstElementChild.click()"); await pg.wait_for_timeout(1200); ck(t+' 外を押すと消える', not (await E(G))['vis'])
            g=await E(G); ck(t+' 1,111行すべて同じ数字', g['rows']==1111 and g['one']==1 and g['val']=='0.0900%' and g['over']==0, g)
            print(t,'errs',e,flush=True); await pg.close()
        await b.close()
asyncio.run(main())
