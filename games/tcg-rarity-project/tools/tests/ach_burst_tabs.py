import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
R=[]
def ok(name, c, info=''):
    R.append(bool(c)); print(('OK  ' if c else 'NG  ')+name, info if (info or not c) else '')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await newpage(b, 1280, 900, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); E=pg.evaluate
        async def has(k): return k in await E('__dbg.ach()')
        sim=lambda w: E(f"__dbg.sim('{w}')")
        # 指定したカードだけが崩れるように、ほかを全部取引停止にする
        BURST="(ids)=>{const S=__dbg.S; S.halt={}; S.v.map((v,i)=>[v,i]).sort((a,b)=>b[0]-a[0]).forEach(([v,i],k)=>{S.v[i]=4990-k*4}); S.heat.fill(0); ids.forEach(i=>S.heat[i]=100); S.next={burst:true,ev:null}}"
        CALM="()=>{const S=__dbg.S; S.halt={}; S.next={burst:false,ev:null}}"
        low=await E("(()=>{const S=__dbg.S; const L=[...Array(1111).keys()].filter(i=>S.v[i]>1800&&S.v[i]<2900).slice(0,14); L.forEach(i=>{if(!S.ownedSet.has(i)){S.ownedSet.add(i);S.owned.push(i)}}); S.deck=L.slice(0,10); S.hotD=[]; S.heat.fill(0); return L})()")
        # n8：崩れたら達成しない
        await E("([a])=>{__dbg.S.heat[a]=74}", [low[0]]); await E(CALM); await sim('p'); print('   ', await E("JSON.stringify([__dbg.S.stats.cooled,__dbg.S.hotD])")); ok('勝って79になったカードを覚える', await E('__dbg.S.hotD')==[low[0]], await E('__dbg.S.hotD'))
        await E("a=>{__dbg.S.deck=__dbg.S.deck.filter(i=>i!==a)}", low[0]); await E(BURST, [low[0]]); await sim('x'); print('   ', await E("JSON.stringify([__dbg.S.stats.cooled,__dbg.S.hotD,__dbg.S.last.news.map(n=>[n.ev,(n.ids||[]).length>3?'…':n.ids]),__dbg.S.heat[0],__dbg.S.ach])")); ok('外したカードが崩れたら n8 にならない', not await has('n8') and await E('__dbg.S.hotD.length')==0); ok('デッキの外のカードが崩れても g10 にならない', not await has('g10'))
        # n8：外して冷ます
        await E("([a])=>{const S=__dbg.S; S.heat.fill(0); S.heat[a]=74; S.cool[a]=0}", [low[1]]); await E(CALM); await sim('p'); await E("a=>{__dbg.S.deck=__dbg.S.deck.filter(i=>i!==a)}", low[1]); h=[]
        for i in range(4):
            await E(CALM); await sim('x'); h.append((await E("a=>__dbg.S.heat[a]", low[1]), await has('n8')))
        ok('n8 外して75を下回ったときに達成', all((x<75)==y for x,y in h) and h[-1][1], h)
        # n8：外してまた入れたら、もう一度デッキの中のカードとして扱う
        await E("([a])=>{const S=__dbg.S; delete S.ach.n8; S.stats.cooled=0; S.heat[a]=74; S.cool[a]=0; if(!S.deck.includes(a)) S.deck.push(a)}", [low[2]]); await E(CALM); await sim('p')
        for i in range(4): await E(CALM); await sim('x')
        ok('入れたまま冷めても n8 にならない', not await has('n8'), await E("a=>__dbg.S.heat[a]", low[2]))
        # g10・c4
        await E("()=>{__dbg.S.stats.top8ok=0; delete __dbg.S.ach.c4; __dbg.S.halt={}; __dbg.S.heat.fill(0)}")
        T="(()=>{const S=__dbg.S; S.halt={}; __dbg.order(); return null})()"; await E(CALM); await sim('x')
        top=await E("(()=>{const S=__dbg.S; const t=__dbg.order().slice(0,8); t.forEach(i=>{if(!S.ownedSet.has(i)){S.ownedSet.add(i);S.owned.push(i)}}); S.deck=t; return t})()")
        # 上位8枚のうち1枚だけが崩れる：上位8枚のまま始めたい（ほかを停止すると順位が変わらないよう、top8 は停止前に決めて B に入れる）
        r=await E("(t)=>{const S=__dbg.S; S.next={burst:true,ev:null}; S.heat.fill(0); S.v.forEach((v,i)=>{if(!t.includes(i)&&v>5000)S.v[i]=5000-(i%4999)}); const s=new Set();S.v.forEach((v,i)=>{while(s.has(S.v[i]))S.v[i]--;s.add(S.v[i])}); S.heat[t[0]]=100; S.cool[t[0]]=0; return [__dbg.S.deck.length]}", top)
        d=await sim('x'); print('   ', d); a=await E('__dbg.ach()'); ok('g10 デッキのカードがバブル崩壊', 'g10' in a); ok('上位8枚でも、崩れたら c4 にならない', 'c4' not in a)
        await E("()=>{const S=__dbg.S; const t=__dbg.order().slice(0,8); t.forEach(i=>{if(!S.ownedSet.has(i)){S.ownedSet.add(i);S.owned.push(i)}}); S.deck=t; S.next={burst:false,ev:null}}"); await sim('x'); ok('c4 崩れなければ達成', await has('c4'))
        ok('g12 はまだ', not await has('g12') , await E("__dbg.S.owned.reduce((a,i)=>a+__dbg.S.v[i],0)")); await E("()=>{const S=__dbg.S; for(let i=0;i<400;i++) if(!S.ownedSet.has(i)){S.ownedSet.add(i);S.owned.push(i)}}"); ok('g12 評価額50万超', await has('g12'), await E("__dbg.S.owned.reduce((a,i)=>a+__dbg.S.v[i],0)"))
        print('errs', errs); print(sum(R),'/',len(R)); await pg.close()
        # 2つのタブ：クリックの数だけではお知らせしない／受け取りは伝わる
        cx=await b.new_context(viewport={'width':1280,'height':800})
        async def tabp():
            q=await cx.new_page()
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                else: await r.continue_()
            await q.route('**/*', route); await q.goto('file:///home/claude/battle/index.html'); await q.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=30000); await q.wait_for_timeout(800); return q
        q0=await cx.new_page(); await q0.goto('file:///home/claude/battle/index.html'); await q0.evaluate("s=>localStorage.setItem('tcg-rarity-battle-v1',s)", open('/tmp/lobby_save.json').read()); await q0.close()
        q1=await tabp(); await q1.click('#bCont'); await q1.wait_for_timeout(4500); q2=await tabp(); await q2.click('#bCont'); await q2.wait_for_timeout(500); await q1.evaluate("go('settings')"); await q2.evaluate("go('settings')"); await q1.wait_for_timeout(5500)
        for i in range(6): await q1.mouse.click(700,400)
        await q1.wait_for_timeout(2600); print('   ', await q2.inner_text('#lToast')); ok('クリックだけでは、別のタブにお知らせを出さない', 'on' not in (await q2.get_attribute('#lToast','class') or '').split()); ok('クリックの数は別のタブにも伝わる', await q2.evaluate('__dbg.S.rep.r3.n')>=6, await q2.evaluate('__dbg.S.rep.r3.n'))
        await q1.evaluate("go('home')"); await q1.click('#lAch .achgo'); await q1.wait_for_timeout(300); await q1.click('[data-claim=b1]'); await q1.wait_for_timeout(1800); ok('受け取りは別のタブに伝わる', await q2.evaluate('__dbg.S.gpack')==1 and 'on' in (await q2.get_attribute('#lToast','class')).split(), await q2.inner_text('#lToast'))
        # 閉じる直前のクリックも残る
        n=await q1.evaluate('__dbg.S.rep.r3.n'); await q1.mouse.click(700,400); await q1.reload(); await q1.wait_for_timeout(1500); ok('閉じる直前のクリックも残る', await q1.evaluate('__dbg.S.rep.r3.n')>=n+1)
        print(sum(R),'/',len(R)); await b.close()
asyncio.run(main())
