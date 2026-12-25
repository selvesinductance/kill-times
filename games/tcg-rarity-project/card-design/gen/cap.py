# カードのくわしい説明の案に使う絵とデータを、ゲームから書き出す
import asyncio,sys,json,base64
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
O='/home/claude/card-design/img/'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,d in ((1280,800,'pc'),(390,844,'ph')):
            pg,e=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await E("go('deck')"); await pg.wait_for_timeout(1800); await pg.screenshot(path=O+f'deck_{d}.jpg',type='jpeg',quality=88)
            if d=='pc':
                D=await E("""()=>{const o={},S=__dbg.S,v=S.v,by=v.map((_,i)=>i).sort((a,b)=>v[b]-v[a]),rk=i=>by.indexOf(i)+1,id=CARDS.findIndex(c=>c[1]==='発売中止'),k=by.indexOf(id);
                 const one=i=>[i,CARDS[i][0],CARDS[i][1],GROUPS[CARDS[i][3]],rk(i),deltaText(i),v[i],CARDS[i][2],S.owned.includes(i),S.deck.includes(i)];
                 o.id=id;o.owned=S.owned.map(one);o.near=by.slice(k-3,k+4).map(one);const g=by.filter(i=>CARDS[i][3]===CARDS[id][3]);o.group=g.indexOf(id)+1;o.gn=g.length;showCard(id);o.dl=document.querySelector('.cardview dl').innerText;closeModal();return o}""")
                json.dump(D,open(O+'data.json','w'),ensure_ascii=False,indent=0); print(json.dumps(D,ensure_ascii=False))
                await E("document.body.style.zoom=1"); u=await E("async(id)=>{const c=cardCanvas(id,false,460);document.body.appendChild(c);await new Promise(r=>setTimeout(r,1500));const o=[c.width,c.height,c.toDataURL('image/png')];c.remove();return o}",D['id']); print(u[:2]); open(O+'card.png','wb').write(base64.b64decode(u[2].split(',')[1]))
                await E("(id)=>showCard(id)",D['id']); await pg.wait_for_timeout(500); await pg.screenshot(path=O+'now_pc.png'); print(await E("document.querySelector('#lobby').className"))
            else:
                await E("(id)=>showCard(id)",D['id']); await pg.wait_for_timeout(500); await pg.screenshot(path=O+'now_ph.png')
            await pg.close()
        await b.close()
asyncio.run(m())
