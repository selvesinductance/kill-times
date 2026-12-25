import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image
tag=sys.argv[1]
V=[('none',(0,-1,46),(0,-1,0)),('none',(0,-1,-46),(0,-1,0)),('none',(46,-1,0),(0,-1,0)),
   ('single',(0,1,46),(0,1,0)),('single',(-18,8,-40),(0,1,0)),('none',(-30,-14,-30),(0,-1,0)),
   ('fan',(0,4,48),(0,3,0)),('fan',(0,9,-52),(0,3,0)),('fan',(22,4,-44),(0,3,0))]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1000,'height':1000}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path='/tmp/three/package/build/three.min.js'))
        await pg.goto('file:///tmp/gtest/t3.html'); await pg.wait_for_timeout(2500)
        print('ms',round(await pg.evaluate('ms')),'info',await pg.evaluate('info'),'poke',await pg.evaluate('poke'),errs)
        ims=[]
        for i,(c,cp,tp) in enumerate(V):
            await pg.evaluate(f'shot("{c}",{cp[0]},{cp[1]},{cp[2]},{tp[0]},{tp[1]},{tp[2]})'); f=f'/tmp/gtest/{tag}_{i}.png'; await pg.screenshot(path=f); ims.append(Image.open(f).resize((440,440)))
        W=Image.new('RGB',(1320,1320),'white')
        for i,im in enumerate(ims): W.paste(im,((i%3)*440,(i//3)*440))
        W.save(f'/tmp/gtest/{tag}_sheet.png')
        await b.close()
asyncio.run(main())
