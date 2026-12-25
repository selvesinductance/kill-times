# 場面ごとに、1フレームのJSの時間・描く命令の数・三角形・描き直す面の数と画素の量を測る。使い方：frames.py pc|ph
import asyncio,sys,json,statistics as st
sys.path.insert(0,'/home/claude/tools')
from playwright.async_api import async_playwright
SZ={'pc':(1920,945,1),'ph':(390,844,3)}
async def main():
    k=sys.argv[1]; W,H,D=SZ[k]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:150]))
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await cx.route('**/*',route); sv=open('/tmp/lobby_save.json').read(); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(sv)})")
        E=pg.evaluate; await pg.goto('file:///tmp/perf/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000)
        async def m(n,sec=4):
            await E("(()=>{Object.assign(__M,{on:1,js:[],calls:[],tri:[],passes:[],gap:[]});return 0})()"); await pg.wait_for_timeout(sec*1000)
            r=await E("(()=>{__M.on=0;const md=a=>{a=a.slice().sort((x,y)=>x-y);return a.length?a[a.length>>1]:0};return {n:__M.js.length,js:+md(__M.js).toFixed(1),mx:+Math.max(...__M.js).toFixed(0),calls:md(__M.calls),tri:md(__M.tri),pass:md(__M.passes),px:+(__M.pxl/(__M.r.domElement.width*__M.r.domElement.height)).toFixed(2),tex:__M.r.info.memory.textures,geo:__M.r.info.memory.geometries,prog:__M.r.info.programs.length,cv:[__M.r.domElement.width,__M.r.domElement.height]}})()"); print(f"{n:<18}",r,flush=True)
        await pg.wait_for_timeout(6000); await m('タイトル'); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(4000); await m('ホーム'); await E("go('deck')"); await m('デッキの画面')
        await E("(()=>{__dbg.S.stats.tut={battle:1,after:1};return 0})()"); await E("void startMatch()"); await pg.wait_for_function("!!__dbg.choosing",timeout=120000); await pg.wait_for_timeout(3000); await m('対戦：手札を選ぶ')
        await E("setPause(true)"); await m('対戦：一時停止中'); await E("setPause(false)"); await E("void setCam('top')"); await pg.wait_for_timeout(4000); await m('対戦：上から'); await E("(()=>{document.querySelector('#pauseQuit').click();return 0})()"); await pg.wait_for_selector('#lobby:not(.hide)',timeout=60000); await pg.wait_for_timeout(3000)
        await E("(()=>{__dbg.S.gpack=1;return 0})()"); await E("go('shop')"); await pg.wait_for_timeout(500); await pg.click('[data-pack]'); await pg.wait_for_timeout(2500); await m('パックを開ける窓'); print('エラー',er); await b.close()
asyncio.run(main())
