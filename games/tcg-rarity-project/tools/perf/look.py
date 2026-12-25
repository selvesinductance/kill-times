# 前の版と後の版の「見た目の差」を、決まった時計で同じ場面にして数字で比べる（replay.py のしかけを使う）。使い方：look.py 前.html 後.html [幅 高さ 細かさ]
import asyncio,sys,json,io,base64
sys.path.insert(0,'/home/claude/tools/build'); A,B=sys.argv[1:3]; W,H,D=(int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (1280,800,1)
src=open('/home/claude/tools/build/replay.py',encoding='utf-8').read(); INIT=src.split('INIT = r"""')[1].split('"""')[0]
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
import numpy as np
INIT=INIT.replace("i>=n-3","true")  # 毎コマ本当に描く
CAP="async t=>{let u;const o=window.requestAnimationFrame;window.__want=t;await __run(1);u=window.__png;return u}"
INIT=INIT.replace("__log.push([__want,'3D',h(document.querySelector('#gl').toDataURL())])","window.__png=document.querySelector('#gl').toDataURL()")
async def run(b,f):
    cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D); pg=await cx.new_page()
    async def route(r):
        if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
        elif 'fonts.g' in r.request.url: await r.abort()
        else: await r.continue_()
    await cx.route('**/*',route); await pg.add_init_script(INIT+f";localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(open('/tmp/lobby_save.json').read())})")
    await pg.goto('file://'+f); E=pg.evaluate; await E('__run(12)'); O={}
    async def cap(n): O[n]=Image.open(io.BytesIO(base64.b64decode((await E(CAP,'x')).split(',')[1]))).convert('RGB')
    await E("__click('#bCont')")
    for n in (4,8,12,20,30,60,120): await E(f'__run({n})'); await cap(f'合間 +{n}')
    await E("(()=>{__dbg.S.stats.tut={battle:1,after:1};__seed(77);startMatch();return 0})()")
    for i in range(6): await E('__run(25)'); await cap(f'配る{i}')
    await E("(async()=>{for(let i=0;i<60&&!__dbg.choosing;i++)await __run(10)})()"); await E('__run(30)'); await cap('手札を選ぶ'); await E("__key('1');__run(6)"); await E("__key('1')")
    for i in range(10): await E('__run(22)'); await cap(f'出す・めくる{i}')
    await cx.close(); return O
async def main():
    async with async_playwright() as p:
        ar=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']; bs=[await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ar) for _ in range(2)]
        a,b=await asyncio.gather(run(bs[0],A),run(bs[1],B))
        for k in a:
            d=np.abs(np.asarray(a[k]).astype(int)-np.asarray(b[k]).astype(int)); print(f'{k:<12} 平均の差 {d.mean():.2f}  いちばん大きい差 {d.max()}  差が8より大きい画素 {(d.max(2)>8).mean()*100:.2f}%',flush=True)
        for k in ('合間 +120','合間 +12'): x=Image.new('RGB',(a[k].width*2+10,a[k].height)); x.paste(a[k],(0,0)); x.paste(b[k],(a[k].width+10,0)); x.save('/tmp/look_%s_%d.png'%('a' if '120' in k else 'b',W))
        for x in bs: await x.close()
asyncio.run(main())
