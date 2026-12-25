# 開くまでの時間の内わけ（CDP の Profiler）。関数ごとの合計（中で呼んだ分も含む）
import asyncio,sys,json,collections
sys.path.insert(0,'/home/claude/tools')
from playwright.async_api import async_playwright
def summ(p,top=22):
    N={n['id']:n for n in p['nodes']}; par={c:n['id'] for n in p['nodes'] for c in n.get('children',[])}; self_=collections.Counter()
    for s,d in zip(p['samples'],p['timeDeltas']): self_[s]+=d
    tot=collections.Counter(); se=collections.Counter()
    for i,t in self_.items():
        f=N[i]['callFrame']; se[(f['functionName'] or '(名前なし)',f['lineNumber']+1)]+=t; seen=set(); j=i
        while j is not None:
            f=N[j]['callFrame']; key=(f['functionName'] or '(名前なし)',f['lineNumber']+1)
            if key not in seen: seen.add(key); tot[key]+=t
            j=par.get(j)
    print(' 合計(中も含む):',', '.join(f"{a}:{l} {t/1000:.0f}ms" for (a,l),t in tot.most_common(top) if a not in('(root)',))); print(' その関数だけ:',', '.join(f"{a}:{l} {t/1000:.0f}ms" for (a,l),t in se.most_common(12)))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,W,H,D in (('pc',1280,800,1),('ph',390,844,3)):
            cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=D); pg=await cx.new_page()
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                elif 'fonts.g' in r.request.url: await r.abort()
                else: await r.continue_()
            await cx.route('**/*',route); sv=open('/tmp/lobby_save.json').read(); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(sv)});window.__t0=performance.now()")
            c=await cx.new_cdp_session(pg); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval',{'interval':500}); await c.send('Profiler.start'); await pg.goto('file:///tmp/perf/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000); t=await pg.evaluate("Math.round(performance.now())"); r=await c.send('Profiler.stop'); print(k,'タイトルが出るまで',t,'ms'); summ(r['profile']); 
            await pg.wait_for_timeout(300); await c.send('Profiler.start'); await pg.wait_for_timeout(8000); r=await c.send('Profiler.stop'); print(k,'タイトルが出てから8秒'); summ(r['profile'],14); print(' ヒープ',await pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)"),'MB'); await cx.close()
        await b.close()
asyncio.run(main())
