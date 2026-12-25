# 手袋の計算をタイトルのあとに回した版（v3.60）：形が前の版とまったく同じか／終わる前に対戦を始めても出るか／計算中に画面が長く止まらないか
import asyncio,sys,json
from playwright.async_api import async_playwright
OLD,NEW='/home/claude/old/battle-124/index.html','/home/claude/battle/index.html'
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
HOOK="""(()=>{window.__geo=[];const t=setInterval(()=>{if(!window.THREE)return;clearInterval(t);const O=THREE.Mesh;THREE.Mesh=class extends O{constructor(g,m){super(g,m);if(g&&g.attributes&&g.attributes.color&&g.attributes.position.count>3000)window.__geo.push([performance.now(),g,this])}}},0)})()"""
SUM="""()=>{const f=a=>{const u=new Uint32Array(a.buffer,a.byteOffset,a.byteLength>>2);let h=2166136261;for(let i=0;i<u.length;i++){h^=u[i];h=Math.imul(h,16777619)}return [a.length,h>>>0]};return __geo.map(([t,g])=>{const o={};for(const k in g.attributes)o[k]=f(g.attributes[k].array);if(g.index)o.index=[g.index.count,f(g.index.array.constructor===Uint32Array?g.index.array:new Uint32Array(g.index.array))[1]];return o})}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        async def opn(f,W=1280,H=800):
            cx=await b.new_context(viewport={'width':W,'height':H}); pg=await cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
            async def route(r):
                if 'three.min.js' in r.request.url:
                    s=open('/tmp/three/package/build/three.min.js',encoding='utf-8').read()+"\n;(()=>{window.__geo=[];const O=THREE.Mesh;THREE.Mesh=class extends O{constructor(g,m){super(g,m);if(g&&g.attributes&&g.attributes.color&&g.attributes.position.count>3000)window.__geo.push([performance.now(),g,this])}}})();"
                    await r.fulfill(body=s,content_type='application/javascript')
                elif 'fonts.g' in r.request.url: await r.abort()
                else: await r.continue_()
            await cx.route('**/*',route); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(open('/tmp/lobby_save.json').read())});window.__gap=[];(()=>{{let l=performance.now();const f=()=>{{const t=performance.now();__gap.push([Math.round(l),Math.round(t-l)]);l=t;setTimeout(f,0)}};f()}})()")
            await pg.goto('file://'+f); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000); return cx,pg,errs
        G={}
        for n,f in (('前',OLD),('後',NEW)):
            cx,pg,errs=await opn(f); t=await pg.evaluate("performance.now()"); await pg.wait_for_function("__geo.length>0",timeout=120000); G[n]=await pg.evaluate(SUM); g=await pg.evaluate("__geo[0][0]"); print('  ',n,'タイトルが出た',round(t),'ms 手袋ができた',round(g),'ms',G[n][:1])
            if n=='後':
                await pg.wait_for_timeout(500); r=await pg.evaluate("([a,b])=>{const L=__gap.filter(x=>x[0]>=a&&x[0]<=b).map(x=>x[1]).sort((p,q)=>q-p);return L.slice(0,8)}",[t+700,g+100]); print('   計算しているあいだの、長く止まった時間(ms・上から8つ)',r)
            ok(n+' エラーなし',not errs,errs); await cx.close()
        ok('手袋の形（点・向き・色・面）が前とまったく同じ',G['前'][0]==G['後'][0])
        # タイトルが出た直後に対戦を始める
        cx,pg,errs=await opn(NEW); n0=await pg.evaluate("__geo.length"); await pg.click('#bCont'); await pg.evaluate("(()=>{__dbg.S.stats.tut={battle:1,after:1};void startMatch();return 0})()"); await pg.wait_for_function("!!__dbg.choosing",timeout=180000)
        r=await pg.evaluate("({n:__geo.length,shown:__geo.map(([t,g,m])=>{let p=m,v=true;while(p){v=v&&p.visible;if(!p.parent&&p.type!=='Scene')v=false;p=p.parent}return v})})"); ok('計算が終わる前に対戦を始めても手袋が出る',n0==0 and r['n']>0 and any(r['shown']),n0,r); ok('形は同じ',(await pg.evaluate(SUM))[0]==G['前'][0]); await pg.screenshot(path='/tmp/glove_now.png'); ok('エラーなし',not errs,errs); await cx.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
