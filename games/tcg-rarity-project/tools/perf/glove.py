import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=await b.new_page()
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            elif 'fonts.g' in r.request.url: await r.abort()
            else: await r.continue_()
        await pg.route('**/*',route); await pg.goto('file:///tmp/perf/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000)
        print(await pg.evaluate("(()=>{const t=performance.now(),g=buildGloveGeometry(),e=performance.now()-t;return {ms:Math.round(e),点:g.attributes&&g.attributes.position.count,面:g.index?g.index.count/3:0}})()"))
        L=await pg.evaluate("(()=>{const o=[];__M.scene.traverse(m=>{if(m.geometry){const g=m.geometry,n=(g.index?g.index.count:g.attributes.position.count)/3*(m.count||1);o.push([Math.round(n),m.name||m.type,m.castShadow])}});o.sort((a,b)=>b[0]-a[0]);return o.slice(0,6)})()"); print('面の多い物',L); print('絵の大きさの合計(MB)',await pg.evaluate("(()=>{const s=new Set();let b=0;const add=t=>{if(!t||s.has(t)||!t.image)return;s.add(t);b+=t.image.width*t.image.height*4*(t.generateMipmaps?1.33:1)};__M.scene.traverse(m=>{for(const x of [].concat(m.material||[]))for(const k of ['map','emissiveMap','bumpMap','normalMap','alphaMap','roughnessMap'])add(x[k])});return [Math.round(b/1e6),s.size,[...s].map(t=>t.image.width+'x'+t.image.height).sort((a,b)=>eval(b.replace('x','*'))-eval(a.replace('x','*'))).slice(0,8)]})()"))
        await b.close()
asyncio.run(main())
