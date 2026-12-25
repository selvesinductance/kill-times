import asyncio, sys, json
from playwright.async_api import async_playwright
from PIL import Image
tag=sys.argv[1]; SETUPS=json.loads(sys.argv[2])
V=[((0,4,-60),(0,1,0)),((0,4,60),(0,1,0)),((40,0,-30),(0,0,0))]   # 相手（プレイヤー）側、持つ人の側、斜め後ろ
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1000,'height':1000}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path='/tmp/three/package/build/three.min.js'))
        await pg.goto('file:///tmp/gtest/t4.html'); await pg.wait_for_timeout(2500)
        rows=[]
        for s in SETUPS:
            poke=await pg.evaluate(f'setup({",".join(map(str,s))})'); print(s,'poke',poke,errs)
            ims=[]
            for i,(cp,tp) in enumerate(V):
                await pg.evaluate(f'shot({cp[0]},{cp[1]},{cp[2]},{tp[0]},{tp[1]},{tp[2]})'); f=f'/tmp/gtest/_v.png'; await pg.screenshot(path=f); ims.append(Image.open(f).resize((420,420)))
            rows.append(ims)
        W=Image.new('RGB',(1260,420*len(rows)),'white')
        for r,ims in enumerate(rows):
            for c,im in enumerate(ims): W.paste(im,(c*420,r*420))
        W.save(f'/tmp/gtest/{tag}_sheet.png'); await b.close()
asyncio.run(main())
