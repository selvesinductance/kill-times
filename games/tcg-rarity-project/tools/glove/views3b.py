import asyncio, sys, json
from playwright.async_api import async_playwright
from PIL import Image
tag=sys.argv[1]; V=json.loads(sys.argv[2]); cols=int(sys.argv[3]) if len(sys.argv)>3 else 3
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1000,'height':1000}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('**/three.min.js',lambda r:r.fulfill(path='/tmp/three/package/build/three.min.js'))
        await pg.goto('file:///tmp/gtest/t3.html'); await pg.wait_for_timeout(2500)
        print('info',await pg.evaluate('info'),'poke',await pg.evaluate('poke'),errs)
        ims=[]
        for i,(c,cp,tp) in enumerate(V):
            await pg.evaluate(f'shot("{c}",{cp[0]},{cp[1]},{cp[2]},{tp[0]},{tp[1]},{tp[2]})'); f=f'/tmp/gtest/{tag}_{i}.png'; await pg.screenshot(path=f); ims.append(Image.open(f).resize((500,500)))
        rows=(len(ims)+cols-1)//cols; W=Image.new('RGB',(500*cols,500*rows),'white')
        for i,im in enumerate(ims): W.paste(im,((i%cols)*500,(i//cols)*500))
        W.save(f'/tmp/gtest/{tag}_sheet.png')
        await b.close()
asyncio.run(main())
