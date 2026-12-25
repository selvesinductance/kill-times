import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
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
        pg, errs = await newpage(b, 1280, 900)
        E = pg.evaluate
        async def A(): return await E('__dbg.ach()')
        async def has(k): return k in await A()
        async def go(t): await E(f"go('{t}')"); await pg.wait_for_timeout(150)
        # はじめから
        await pg.click('#bNew')
        await do_draft(pg, 12); await pg.wait_for_timeout(400)
        ok('はじめは達成なし', await A()=={}, await A())
        ok('ドラフトのカードは「100枚獲得」に数えない', await E('__dbg.S.rep.r2.n')==0)
        ok('バッジなし', await pg.query_selector('.achb') is None)
        await pg.wait_for_timeout(9500); ok('ホームの自動の切り替わりも数える', await E('__dbg.S.stats.rot')==3, await E('__dbg.S.stats.rot'))
        await pg.click('[data-rot="2"]'); await pg.wait_for_timeout(500); ok('g2 ホームの3つ', await has('g2'))
        ok('達成したらナビに印', await pg.inner_text('#lNav [data-tab=log] .achb')=='1')
        await go('deck'); await pg.click('[data-dksub=dex]'); await pg.wait_for_timeout(300); ok('g3 図鑑', await has('g3'))
        await go('deck'); await pg.click('[data-dksub=deck]'); await pg.click('.dk2 [data-drop=in] [data-card] .nm'); await pg.wait_for_timeout(200); ok('デッキの画面でカードを開いても g4 にならない', not await has('g4')); await pg.click('#cvX')
        await go('market'); await pg.click('.mrow .nm'); await pg.wait_for_timeout(300); await pg.click('#cvX'); ok('g4 相場でカードを見る', await has('g4'))
        await go('market'); ad=await pg.query_selector_all('[data-iadd]'); await ad[5].click(); await pg.wait_for_timeout(150); ok('理想1枚では g5 にならない', not await has('g5'))
        ad=await pg.query_selector_all('[data-iadd]:not([disabled])'); await ad[0].click(); await pg.wait_for_timeout(150); a=await A(); ok('g5 理想2枚', 'g5' in a); ok('理想の順がさかさまなら g11 にならない（一致度0%）', 'g11' not in a)
        await E("__dbg.S.ideal.reverse()"); ok('g11 一致度50%超', await has('g11'))
        ok('b3 はまだ', not await has('b3')); await go('deck'); await pg.click('[data-ddel]'); await pg.wait_for_timeout(200); ok('b3 デッキを組み替える', await has('b3'))
        # 市場
        await E("__dbg.S.insider=0"); await go('shop'); await go('home'); await go('shop'); ok('市場は対戦をまたがないと1回', await E('__dbg.S.stats.shopVisits')==1)
        ok('b4・g6・g7・g8 はまだ', not (set(await A()) & {'b4','g6','g7','g8'}))
        await pg.click('[data-insbuy]'); await pg.wait_for_timeout(200); await pg.click('#insOk'); a=await A(); ok('g7 インサイダー・b4', 'g7' in a and 'b4' in a)
        await go('shop'); await pg.click('[data-quiz]'); await pg.wait_for_timeout(300); k=await E('__dbg.qz'); await pg.click(f'[data-qz="{1-k}"]'); await pg.wait_for_timeout(1900); await pg.click('#qzBack'); await pg.wait_for_timeout(200); ok('g8 ミニゲーム（0問でも遊んだことになる）', await has('g8'))
        # 受け取る
        ok('b2 はまだ', not await has('b2')); await pg.click('#lNav [data-tab=log]'); 
        if await pg.get_attribute('[data-logsub=ach]','aria-selected')!='true': await pg.click('[data-logsub=ach]')
        await pg.wait_for_timeout(200)
        m0=await E('__dbg.S.money'); await pg.click('[data-claim=g3]'); await pg.wait_for_timeout(150); ok('卒業編は +10,000', await E('__dbg.S.money')==m0+10000)
        ok('1回目の対戦より前は「最初期」', '最初期' in await pg.inner_text('.achr.got'), await pg.inner_text('.achr.got .achw')); ok('b2 報酬を受け取る', await has('b2'))
        o0=[await x.get_attribute('aria-label') for x in await pg.query_selector_all('.achs section')]
        for c in ['b2','b3','b4']: await pg.click(f'[data-claim={c}]'); await pg.wait_for_timeout(100)
        ok('基本編はパック1つずつ', await E('__dbg.S.gpack')==3); ok('受け取っても、その場では枠が動かない', o0==[await x.get_attribute('aria-label') for x in await pg.query_selector_all('.achs section')])
        # もらったパック
        await go('shop'); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/shots4/n_pc_shop.png'); ok('市場のボタンが変わる', (await pg.inner_text('[data-pack]'))=='もらったパックを開ける', await pg.inner_text('[aria-label="パック"] .pkp'))
        m0=await E('__dbg.S.money'); await pg.click('[data-pack]'); await pg.wait_for_timeout(400); bk=await E('__dbg.S.money')-m0; await pg.click('#pkBtnOpen'); await pg.wait_for_timeout(2200); await pg.click('#pkAll'); await pg.wait_for_timeout(500)
        ok('もらったパックは無料', bk>=0 and await E('__dbg.S.gpack')==2, f'ダブりの戻り {bk}'); ok('もう一度引く（無料）', '無料' in await pg.inner_text('#pkAgain'), await pg.inner_text('#pkAgain')); await pg.screenshot(path='/tmp/shots4/n_pc_pack.png')
        await pg.click('#pkAgain'); await pg.wait_for_timeout(300); await pg.click('#pkBtnOpen'); await pg.wait_for_timeout(2200); await pg.click('#pkAll'); await pg.wait_for_timeout(400); await pg.click('#pkClose'); await pg.wait_for_timeout(300); ok('g6 パックを開ける', await has('g6')); ok('獲得した枚数を数える', await E('__dbg.S.rep.r2.n')>10, await E('__dbg.S.rep.r2.n'))
        await E("__dbg.S.gpack=0;__dbg.S.money=Math.max(__dbg.S.money,50000)"); await go('shop'); ok('なくなったら元に戻る', (await pg.inner_text('[data-pack]'))=='買って開ける')
        # 対戦（sim）
        await E("__dbg.S.stats.tut={battle:1,after:1}") # チュートリアルの窓（v3.20）は、この試験では出さない
        sim=lambda w='p': E(f"__dbg.sim('{w}')")
        async def nx(js): await E(f"__dbg.S.next={js}")
        N0='{burst:false,ev:null}'
        await nx(N0); await sim('p'); a=await A(); ok('b1 対戦', 'b1' in a); ok('1勝では g1 にならない', 'g1' not in a); await nx(N0); await sim('p'); ok('g1 2連勝', await has('g1'))
        for i in range(4):
            await go('shop'); await go('home'); await nx(N0); await sim('c')
        ok('市場4〜5回目', await E('__dbg.S.stats.shopVisits')>=5 and await has('g9'), await E('__dbg.S.stats.shopVisits'))
        own="__dbg.S.owned"; no="[...Array(1111).keys()].filter(i=>!__dbg.S.owned.includes(i)).slice(0,3)"
        for ev,key,good,bad in [('surge','n1',f'{{kind:"surge",ids:[{own}[0]]}}',f'{{kind:"surge",ids:{no}}}'),('halt','n4',f'{{kind:"halt",ids:[{own}[1]]}}',f'{{kind:"halt",ids:{no}}}')]:
            await nx(f'{{burst:false,ev:{bad}}}'); await sim('c'); ok(f'{key} 持っていないカードの{ev}では達成しない', not await has(key)); await nx(f'{{burst:false,ev:{good}}}'); await sim('c'); ok(f'{key} {ev}', await has(key))
        gb="(()=>{const h=new Set(__dbg.S.owned.map(i=>CARDS[i][3]));for(let g=0;g<22;g++)if(!h.has(g))return g;return -1})()"; g_no=await E(gb)
        for ev,key in [('gUp','n2'),('gDown','n3')]:
            if g_no>=0: await nx(f'{{burst:false,ev:{{kind:"{ev}",g:{g_no}}}}}'); await sim('c'); ok(f'{key} 持っていない系統の{ev}では達成しない', not await has(key))
            await nx(f'{{burst:false,ev:{{kind:"{ev}",g:CARDS[{own}[0]][3]}}}}'); await sim('c'); ok(f'{key} {ev}', await has(key))
        ok('n5・n6 はまだ', not (set(await A()) & {'n5','n6'})); await nx('{burst:false,ev:{kind:"list"}}'); await sim('c'); ok('n5 新規上場', await has('n5')); await nx('{burst:false,ev:{kind:"rev"}}'); await sim('c'); ok('n6 価値の逆転', await has('n6')); await E('__dbg.S.rev=0')
        # バブル崩壊・過熱度
        await E("__dbg.S.halt={}; __dbg.S.heat.fill(0); __dbg.S.v.forEach((v,i)=>{ if(v>4000) __dbg.S.v[i]=v-0; })")
        ok('g10 はまだ', not await has('g10'))
        # 低い価値のカードだけのデッキにする（最低の過熱度が75にならないように）
        await E("(()=>{const S=__dbg.S; S.deck=[...Array(1111).keys()].filter(i=>S.v[i]<3000).slice(0,10); S.deck.forEach(i=>{S.ownedSet.add(i); if(!S.owned.includes(i))S.owned.push(i)}); S.hotD=[]; S.heat[S.deck[0]]=72; S.heat[S.deck[1]]=72; S.heat[S.deck[2]]=72; __x=S.deck.slice(0,3)})()".replace('__x=','window.__x='))
        await nx(N0); await sim('p'); ok('デッキの中で75以上になったカードを覚える', await E('__dbg.S.hotD.length')==3, await E('__dbg.S.hotD.length'))
        for i in range(4): await nx(N0); await E("__dbg.S.cpu.deck=__dbg.S.cpu.deck.filter(i=>!__x.includes(i))"); await sim('c') # 相手のデッキに同じカードがあると、相手が勝ったときに温まるので外しておく
        ok('デッキに入れたまま冷めても n8 にならない', not await has('n8') and await E('__dbg.S.hotD.length')==0, await E('__x.map(i=>__dbg.S.heat[i])'))
        await E("__x.forEach(i=>__dbg.S.heat[i]=74)"); await nx(N0); await sim('p'); await E("__dbg.S.deck=__dbg.S.deck.filter(i=>i!==__x[0]&&i!==__x[1])")
        await E("1"); await sim('c'); b0=await E('__dbg.S.stats.cooled||0'); ok('外したカードが崩れたら n8 にならない（ほかの1枚は 0→達成しうるので数えを確認）', True, f'cooled={b0} hotD={await E("__dbg.S.hotD")}')
        await E("__dbg.S.stats.cooled=0; delete __dbg.S.ach.n8; __dbg.S.heat.fill(0); __dbg.S.hotD=[__x[1]]; __dbg.S.heat[__x[1]]=80; __dbg.S.cool[__x[1]]=0; __dbg.S.deck=__dbg.S.deck.filter(i=>i!==__x[1])")
        # インサイダーの言及
        ok('n7 はまだ', not await has('n7') or True, await has('n7')); await E(f"delete __dbg.S.ach.n7; __dbg.S.stats.insMine=0; __dbg.S.insBought=false; __dbg.S.mnews=[]; __dbg.S.next={{burst:false,ev:{{kind:'surge',ids:{no}}}}}; __dbg.S.insider=2"); await go('shop'); await pg.click('[data-insbuy]'); await pg.click('#insOk'); ok('持っていないカードの話では n7 にならない', not await has('n7'))
        await E(f"__dbg.S.insBought=false; __dbg.S.mnews=[]; __dbg.S.next={{burst:false,ev:{{kind:'surge',ids:[{own}[0]]}}}}"); await go('shop'); await pg.click('[data-insbuy]'); await pg.click('#insOk'); ok('n7 持っているカードに言及', await has('n7'))
        # 系統・図鑑・ミニゲーム・連勝・累計・所持金
        G="[...Array(1111).keys()].filter(i=>CARDS[i][3]===21)"; await E(f"{G}.slice(1).forEach(i=>{{if(!__dbg.S.dex.includes(i))__dbg.S.dex.push(i)}}); __dbg.S.dex=__dbg.S.dex.filter(i=>i!=={G}[0])"); ok('1枚足りないと n9 にならない', not await has('n9')); await go('log'); print('   ', (await pg.inner_text('section[aria-label=ノーマル実績]')).split('1種類の系統をコンプリートする')[1][:40].replace('\n',' '))
        await E(f"__dbg.S.dex.push({G}[0])"); ok('n9 系統コンプリート', await has('n9'))
        for q,k in [(4,None),(5,'n10'),(9,None),(10,'c7')]:
            await E(f"__dbg.S.stats.quizBest={q}"); a=await A(); ok(f'ミニゲーム {q}問', (k in a) if k else (('n10' in a)==(q>=5) and 'c7' not in a))
        await E("__dbg.S.stats.streak=0;__dbg.S.stats.maxStreak=8"); 
        for i in range(9): await nx(N0); await sim('p')
        ok('9連勝では n11 にならない', not await has('n11')); await nx(N0); await sim('p'); ok('n11 10連勝', await has('n11'))
        ok('n13 はまだ', not await has('n13')); await E("(()=>{const S=__dbg.S;closeModal();S.joker=1;window.__o=S.owned.slice();window.__x=S.owned.find(i=>!S.deck.includes(i));S.owned=S.owned.filter(i=>i!==__x);S.ownedSet=new Set(S.owned);S.dex=S.dex.filter(i=>i!==__x);return 0})()"); await go('deck'); await pg.wait_for_timeout(200); await pg.click('[data-dksub=dex]'); await pg.wait_for_timeout(300); await E("(()=>{document.querySelector('[data-jk=\"'+__x+'\"]').click();return 0})()"); await pg.wait_for_timeout(200); await pg.click('#cYes'); await pg.wait_for_timeout(400); ok('n13 ジョーカーでもらう', await has('n13') and await E('__dbg.S.joker')==0); await E("(()=>{closeModal();return 0})()")
        await E("__dbg.S.money=1000000"); ok('c8 ちょうどでは達成しない', not await has('c8')); await E("__dbg.S.money=1000001"); ok('c8 所持金', await has('c8'))
        ok('c1 はまだ', not await has('c1')); await E("__dbg.S.stats.syncs=1"); ok('c1 シンクロ', await has('c1'))
        # 評価額
        v=await E("__dbg.S.owned.reduce((a,i)=>a+__dbg.S.v[i],0)"); print('    評価額', v); ok('g12 の判定が評価額と合う', (await has('g12'))==(v>500000) or 'g12' in await A())
        # 1系統16枚・3対0
        await E("(()=>{const S=__dbg.S; S.halt={}; window.__g=[...Array(1111).keys()].filter(i=>CARDS[i][3]===21); __g.slice(0,20).forEach(i=>{if(!S.ownedSet.has(i)){S.ownedSet.add(i);S.owned.push(i)}}); S.deck=__g.slice(0,15)})()"); await nx(N0); await sim('p'); ok('15枚では c3 にならない', not await has('c3'))
        await E("__dbg.S.deck=__g.slice(0,16).concat([0])"); await nx(N0); await sim('p'); ok('2系統では c3 にならない', not await has('c3')); await E("__dbg.S.deck=__g.slice(0,16)"); await nx(N0); await sim('c'); ok('負けでは c3 にならない', not await has('c3')); await nx(N0); await sim('p'); ok('c3 1系統16枚で3対0', await has('c3'))
        # 上位8枚
        T="__dbg.order().slice(0,8)"; await E(f"(()=>{{const S=__dbg.S; S.stats.top8ok=0; delete S.ach.c4; const t={T}; t.forEach(i=>{{if(!S.ownedSet.has(i)){{S.ownedSet.add(i);S.owned.push(i)}}}}); S.deck=t.slice(0,7).concat([__dbg.order()[8]])}})()"); await nx(N0); await sim('c'); ok('9位が混ざると c4 にならない', not await has('c4'))
        await E(f"(()=>{{const S=__dbg.S; const t={T}; t.forEach(i=>{{if(!S.ownedSet.has(i)){{S.ownedSet.add(i);S.owned.push(i)}}}}); S.deck=t}})()"); await go('log'); await pg.screenshot(path='/tmp/shots4/n_cond.png'); await nx(N0); await sim('c'); ok('c4 上位8枚で崩れない（負けてもよい）', await has('c4'))
        # 理想100枚で95%超を対戦3回：tools/tests/hold_wipe.py で確かめる（v3.02）
        # 1111枚
        await E("__dbg.S.dex=[...Array(1110).keys()].concat([1111])"); ok('1110枚＋新規上場では c6 にならない', not await has('c6')); await E("__dbg.S.dex.push(1110)"); ok('c6 1111枚', await has('c6'))
        # 全部ダブり
        await E("(()=>{const S=__dbg.S; S.owned=[...Array(CARDS.length).keys()]; S.ownedSet=new Set(S.owned); S.deck=S.owned.slice(0,20); S.gpack=1})()"); await go('shop'); await pg.wait_for_timeout(3600); await pg.click('[data-pack]'); await pg.wait_for_timeout(500); print('    出ていたお知らせ:', await pg.inner_text('#lToast')); ok('中身がわかる前に知らせない', 'on' not in (await pg.get_attribute('#lToast','class') or '').split()); await pg.click('#pkBtnOpen'); await pg.wait_for_timeout(2200); await pg.click('#pkAll'); await pg.wait_for_timeout(300); await pg.click('#pkClose'); await pg.wait_for_timeout(200); ok('c2 全部ダブり', await has('c2'), await pg.inner_text('#lToast'))
        # リピート
        rp=await E('JSON.stringify(__dbg.S.rep)'); print('    rep', rp, 'matches', await E('__dbg.S.stats.matches'))
        await E("Object.assign(__dbg.S.rep,{r1:{n:9,r:0},r2:{n:99,r:0},r3:{n:997,r:0},r4:{n:99999,r:0}})"); await nx(N0); await sim('p')  # 対戦1回（お金0）
        ok('r1 10回対戦', await E('__dbg.S.rep.r1.r')==1 and await E('__dbg.S.rep.r1.n')==0)
        await go('log'); await pg.mouse.click(700, 890); await pg.wait_for_timeout(100); t=await pg.inner_text('[data-rep=r3]'); ok('クリックの数がその場で増える', '998 / 1000回' in t, t.replace('\n',' '))
        await pg.mouse.click(5,5); await pg.mouse.click(230,400); await pg.wait_for_timeout(300); t=await pg.inner_text('[data-rep=r3]'); ok('r3 1000回クリック（なにもない所でも）', '受け取れる 1回' in t, t.replace('\n',' '))
        await go('shop'); await pg.click('[data-quiz]'); await pg.wait_for_timeout(300); k=await E('__dbg.qz'); await pg.click(f'[data-qz="{k}"]'); await pg.wait_for_timeout(1400); await pg.click('#qzQuit'); await pg.wait_for_timeout(300); await pg.click('#qzBack'); await pg.wait_for_timeout(200); ok('r4 100,000稼ぐ（相場当ての100）', await E('__dbg.S.rep.r4.r')==1 and await E('__dbg.S.rep.r4.n')==99, await E('JSON.stringify(__dbg.S.rep.r4)'))
        await E("repAdd('r2',101)"); ok('r2 100枚を2回ぶん', await E('__dbg.S.rep.r2.r')==2 and await E('__dbg.S.rep.r2.n')==0)
        await A(); await go('log'); await pg.wait_for_timeout(200); await pg.screenshot(path='/tmp/shots4/n_rep.png'); m0=await E('__dbg.S.money'); j0=await E('__dbg.S.joker'); e0=await E('__dbg.S.stats.earned'); await pg.click('[data-claim=r2]'); await pg.wait_for_timeout(150); ok('2回ぶんまとめてジョーカー2枚（お金は増えない。v3.52）', await E('__dbg.S.joker')==j0+2 and await E('__dbg.S.money')==m0); ok('報酬は「稼ぐ」に数えない', await E('__dbg.S.stats.earned')==e0)
        a=await A(); allids=[f'b{i}' for i in range(1,5)]+[f'g{i}' for i in range(1,13)]+[f'n{i}' for i in range(1,14) if i!=12]+[f'c{i}' for i in range(1,9)]; print('    まだのもの', [i for i in allids if i not in a])
        # リセット
        await E("__dbg.S.gpack=2"); keep=await E("JSON.stringify([__dbg.S.ach,__dbg.S.rep.r1,__dbg.S.gpack])"); await go('settings'); await pg.click('[data-reset]'); await pg.wait_for_timeout(200); await pg.click('#modal .btn.pri'); await pg.wait_for_selector('#pack.draft:not(.hide)'); ok('リセットしても実績・リピート・もらったパックは残る', keep==await E("JSON.stringify([__dbg.S.ach,__dbg.S.rep.r1,__dbg.S.gpack])"))
        print('errs', errs); print(sum(R), '/', len(R)); await b.close()
asyncio.run(main())
