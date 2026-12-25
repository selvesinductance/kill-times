# 影を休ませたコマで、もし描き直していたら同じ影だったかを、影の絵（2048x2048）を読んで直接くらべる（v3.60）
# 使い方：shadow_rest.py [幅 高さ] [セーブ]。replay.py と同じ操作（合間・対戦2回・パック・対人）を時計を止めながら流す
import asyncio,sys,json
from playwright.async_api import async_playwright
W,H=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (400,300)
SV=sys.argv[3] if len(sys.argv)>3 else '/tmp/lobby_save.json'
src=open('/home/claude/tools/build/replay.py',encoding='utf-8').read(); INIT=src.split('INIT = r"""')[1].split('"""')[0]; SCENE=src.split('SCENE = r"""')[1].split('"""')[0]
s=open('/home/claude/battle/index.html',encoding='utf-8').read(); a='if(shadowMoved())renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera)'; assert s.count(a)==1
s=s.replace(a,"""const mv=shadowMoved();window.__fr=(window.__fr||0)+1;if(mv)renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);
if(!mv){window.__rest=(window.__rest||0)+1;if(__rest%4===0||window.__last){const t=sun.shadow.map,n=t.width,A=new Uint8Array(n*n*4),B2=new Uint8Array(n*n*4),old=renderer.getRenderTarget();renderer.readRenderTargetPixels(t,0,0,n,n,A);renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);renderer.readRenderTargetPixels(sun.shadow.map,0,0,n,n,B2);const x=new Uint32Array(A.buffer),y=new Uint32Array(B2.buffer);let d=0,nz=0;for(let i=0;i<x.length;i++){if(x[i]!==y[i])d++;if(x[i]!==0xffffffff)nz++}window.__chk=(window.__chk||0)+1;window.__nz=nz;if(d)(window.__bad=window.__bad||[]).push([__fr,d])}window.__last=0}else window.__last=1""")
open('/tmp/shadow_rest.html','w',encoding='utf-8').write(s)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        cx=await b.new_context(viewport={'width':W,'height':H}); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js',content_type='application/javascript')
            elif 'fonts.g' in r.request.url: await r.abort()
            else: await r.continue_()
        await cx.route('**/*',route); await pg.add_init_script('window.__all=1;'+INIT+f";localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(open(SV).read())})"); await pg.goto('file:///tmp/shadow_rest.html'); await pg.evaluate('__run(20)')
        pg.set_default_timeout(0); await pg.evaluate(SCENE)
        r=await pg.evaluate("({コマ:__fr,休んだ:__rest,くらべた:__chk,影のある画素:__nz,ちがった:(window.__bad||[]).length,例:(window.__bad||[]).slice(0,8)})"); print('OK' if not r['ちがった'] and not er and r['くらべた']>50 else 'NG',r,er); await b.close()
asyncio.run(main())
