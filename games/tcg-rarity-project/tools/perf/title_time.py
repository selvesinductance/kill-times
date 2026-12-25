# タイトルが画面に出た時刻と、ボタンが押せるようになった時刻、そのあいだと押したあとに長く止まった時間（ms）。使い方：title_time.py ゲーム.html [幅 高さ 細かさ [3Dの部品を遅らせる秒]]
import asyncio,json,sys
from playwright.async_api import async_playwright
f=sys.argv[1]; W,H,D=(int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (1280,800,1)
DL=float(sys.argv[5]) if len(sys.argv)>5 else 0
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k in range(5):
            cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.on('console',lambda m:m.type=='error' and 'Failed to load' not in m.text and er.append(m.text))
            async def route(r):
                if 'three.min.js' in r.request.url: await asyncio.sleep(DL); await r.fulfill(path='/tmp/three/package/build/three.min.js',content_type='application/javascript')
                elif 'fonts.g' in r.request.url: await r.abort()
                else: await r.continue_()
            await cx.route('**/*',route); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(open('/tmp/lobby_save.json').read())});window.__m={{}};window.__g=[];(()=>{{let l=performance.now();const f=()=>{{const t=performance.now();__g.push([Math.round(l),Math.round(t-l)]);l=t;const T=document.querySelector('#title'),b=document.querySelector('#bCont');if(__m.w&&!__m.t)__m.t=Math.round(t);if(T&&!__m.w&&!T.classList.contains('hide')&&!document.querySelector('#loading'))__m.w=1;if(__m.t&&!__m.r&&!b.disabled)__m.r=Math.round(t);requestAnimationFrame(f)}};requestAnimationFrame(f)}})()")
            await pg.goto('file://'+f); await pg.wait_for_function("__m.r",timeout=60000); await pg.wait_for_timeout(300)
            await pg.evaluate("()=>{const t=performance.now();window.__c=t;document.querySelector('#bCont').click()}"); await pg.wait_for_timeout(2500); print(await pg.evaluate("JSON.stringify({タイトル:__m.t,押せる:__m.r,止まり:__g.filter(x=>x[0]>=__m.t&&x[0]<__m.r).map(x=>x[1]).sort((a,b)=>b-a).slice(0,8),押したあとの止まり:__g.filter(x=>x[0]>=__c&&x[0]<__c+1500).map(x=>x[1]).sort((a,b)=>b-a).slice(0,3),コマ:__g.filter(x=>x[0]>=__m.t&&x[0]<__m.r).length})"),er,flush=True); await cx.close()
        await b.close()
asyncio.run(main())
