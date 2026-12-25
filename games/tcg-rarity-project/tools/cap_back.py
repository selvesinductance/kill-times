import asyncio, base64
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':800,'height':600})
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js',content_type='application/javascript')
            else: await r.continue_()
        await pg.route('**/*',route)
        await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=30000)
        url=await pg.evaluate('''async () => {
          await Promise.all([document.fonts.load('700 40px "Space Grotesk"','TCG'), document.fonts.load('700 11px "Space Grotesk"','ABC'), document.fonts.load('900 11.5px "Noto Sans JP"','でもレアリティが多すぎる')]);
          const c = document.createElement('canvas'); c.width = 500; c.height = 700;
          drawBack(c.getContext('2d'), 2);
          return [c.toDataURL('image/png'), document.fonts.check('700 40px "Space Grotesk"'), document.fonts.check('900 11.5px "Noto Sans JP"','でも')];
        }''')
        print('fonts', url[1], url[2])
        open('/tmp/card-back-500.png','wb').write(base64.b64decode(url[0].split(',')[1]))
        await b.close()
asyncio.run(main())
