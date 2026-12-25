# 過熱度61（最低43）のときのカードの絵
import asyncio,sys,json,base64
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg,e=await newpage(b,1280,800,open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
        u=await E("async(id)=>{__dbg.S.heat[id]=61;const c=cardCanvas(id,false,460);document.body.appendChild(c);await new Promise(r=>setTimeout(r,1500));return c.toDataURL('image/png')}",213); open('/home/claude/card-design/img/card61.png','wb').write(base64.b64decode(u.split(',')[1])); await b.close()
asyncio.run(m())
