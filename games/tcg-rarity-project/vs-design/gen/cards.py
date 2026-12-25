import asyncio,json,base64,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
O='/home/claude/vs-design/img/'
NM=['発売中止','神戸大学','トレンド1位','大吉','卵かけご飯','ヘビーレイン','激レア','賢者の石']
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg,e=await newpage(b,1280,800,open('/tmp/lobby_save.json').read()); E=pg.evaluate
        for d,W,H in (('pc',1280,800),('ph',390,844)):
            await pg.set_viewport_size({'width':W,'height':H}); await pg.wait_for_timeout(1500); await E("document.querySelector('.tbox').style.visibility='hidden'"); await pg.wait_for_timeout(300); await pg.screenshot(path=O+f'wall_{d}.jpg',type='jpeg',quality=84); await E("document.querySelector('.tbox').style.visibility=''")
        await E("document.querySelector('#bCont').click()"); await pg.wait_for_selector('#lobby:not(.hide)')
        r=await E("""async N=>{const S=__dbg.S,by=S.v.map((_,i)=>i).sort((a,b)=>S.v[b]-S.v[a]),o={};for(const n of N){const i=CARDS.findIndex(c=>c[1]===n);if(i<0){o[n]=null;continue}const c=cardCanvas(i,true,320);document.body.appendChild(c);await new Promise(r=>setTimeout(r,900));o[n]=[by.indexOf(i)+1,CARDS[i][0],c.toDataURL('image/png')];c.remove()}return o}""",NM)
        D={}
        for k,(n,v) in enumerate(r.items()):
            if not v: print('なし',n); continue
            open(O+f'c{k}.png','wb').write(base64.b64decode(v[2].split(',')[1])); D[n]=[f'c{k}',v[0],v[1]]
        json.dump(D,open(O+'cards.json','w'),ensure_ascii=False); print(D); await b.close()
asyncio.run(m())
