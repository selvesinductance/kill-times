# 2つの版の1フレームの時間をくらべる（ソフトウェア描画なので割合の目安）。使い方：frame_time.py 前.html 後.html [幅 高さ 細かさ]
import asyncio,sys,json
from playwright.async_api import async_playwright
W,H,D=(int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (1280,800,1)
G="async()=>{const a=[];let l=performance.now();for(let i=0;i<30;i++){await new Promise(r=>requestAnimationFrame(r));const t=performance.now();a.push(t-l);l=t}a.sort((x,y)=>x-y);return Math.round(a[15])}"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for f in sys.argv[1:3]*2:
            cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D); pg=await cx.new_page()
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                elif 'fonts.g' in r.request.url: await r.abort()
                else: await r.continue_()
            await cx.route('**/*',route); sv=open('/tmp/lobby_save.json').read(); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(sv)})")
            await pg.goto('file://'+f); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000); t=await pg.evaluate("Math.round(performance.now())"); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(5000); a=await pg.evaluate(G)
            await pg.evaluate("(()=>{__dbg.S.stats.tut={battle:1,after:1};void startMatch();return 0})()"); await pg.wait_for_function("!!__dbg.choosing",timeout=180000); await pg.wait_for_timeout(8000); c=await pg.evaluate(G); print(f.split('/')[-2],'タイトルまで',t,'合間',a,'対戦',c,flush=True); await cx.close()
        await b.close()
asyncio.run(main())
