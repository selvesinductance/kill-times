# 長く遊んだとき：セーブの大きさと書く時間、画面を描き直す時間、対戦をくり返したときのメモリ
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--js-flags=--expose-gc'])
        cx=await b.new_context(viewport={'width':1280,'height':800}); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:150]))
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await cx.route('**/*',route); sv=open('/tmp/lobby_save.json').read(); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(sv)})")
        E=pg.evaluate; await pg.goto('file:///tmp/perf/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=90000); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1500)
        await E("(()=>{__dbg.S.stats.tut={battle:1,after:1};window.T=(f,n=5)=>{const a=[];for(let i=0;i<n;i++){const t=performance.now();f();a.push(performance.now()-t)}a.sort((x,y)=>x-y);return +a[a.length>>1].toFixed(1)};return 0})()")
        async def rep(tag):
            r=await E("(()=>{const L=localStorage,k='tcg-rarity-battle-v1',o={save:Math.round(L.getItem(k).length/1000)+'K字',rank:Math.round((L.getItem(k+'-rank')||'').length/1000)+'K字','save()':T(save),'rhSave()':T(rhSave,3),'load()':T(load,3)};for(const t of ['home','log','market','deck','shop','settings'])o[t]=T(()=>{go(t);document.body.offsetHeight},3);go('home');return o})()"); print(tag,r,flush=True)
        await rep('対戦1回')
        for n in (100,400,500):
            await E("async n=>{for(let i=0;i<n;i++){await __dbg.sim(i%2?'p':'c')}}",n); m=await E("__dbg.S.match"); await rep(f'対戦{m}回')
        await E("(()=>{for(let i=0;i<1111;i++)if(!__dbg.S.ownedSet.has(i))addOwned(i);__dbg.S.deck=__dbg.S.owned.slice(0,100);save();return 0})()"); await rep('　＋カード全部')
        print(' デッキの＋を1回押す(ms)',await E("(()=>{go('deck');const a=[];for(let i=0;i<5;i++){const b=document.querySelector('.drow [data-ddel],.drow [data-dadd]');const t=performance.now();b.click();document.body.offsetHeight;a.push(Math.round(performance.now()-t))}return a})()"))
        print(' 検索らんに1字入れる(ms) 相場',await E("(()=>{go('market');const q=document.querySelector('#lMain input[type=search]'),a=[];for(const v of ['レ','レア','レアリ','']){q.isConnected;const i=document.querySelector('#lMain input[type=search]');i.value=v;const t=performance.now();i.dispatchEvent(new Event('input',{bubbles:true}));document.body.offsetHeight;a.push(Math.round(performance.now()-t))}return a})()"))
        print(' カードの説明を開く(ms)',await E("(()=>{const a=[];for(let i=0;i<4;i++){const t=performance.now();showCard(i*100);document.body.offsetHeight;a.push(Math.round(performance.now()-t));closeModal()}return a})()"))
        # 対戦の始め→やめるをくり返す
        await E("(()=>{__dbg.S.deck=__dbg.S.owned.slice(0,40);go('home');return 0})()"); mem="(()=>{gc&&gc();return [__M.r.info.memory.textures,__M.r.info.memory.geometries,__M.r.info.programs.length,Math.round(performance.memory.usedJSHeapSize/1e5)/10]})()"
        print(' [テクスチャ, 形, シェーダー, ヒープMB]',await E(mem))
        for i in range(8):
            await E("void startMatch()"); await pg.wait_for_function("!!__dbg.choosing",timeout=120000); await pg.wait_for_timeout(500); a=await E(mem); await E("(()=>{document.querySelector('#pauseQuit').click();return 0})()"); await pg.wait_for_selector('#lobby:not(.hide)',timeout=60000); await pg.wait_for_timeout(1500); print('  ',i+1,'回目 対戦中',a,'戻ったあと',await E(mem),flush=True)
        print('エラー',er); await b.close()
asyncio.run(main())
