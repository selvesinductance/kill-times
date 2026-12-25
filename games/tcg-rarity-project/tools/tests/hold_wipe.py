import sys; sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
# 長押しで完全に最初から・一致度95%を対戦3回（v3.02）
import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
R=[]
def ok(n,c,i=''): R.append(bool(c)); print(('OK  ' if c else 'NG  ')+n, i if (i or not c) else '')
SAVE=json.loads(open('/tmp/lobby_save.json').read())
SAVE.update({'ach':{'b1':{'m':1,'g':1}},'gpack':2,'ideal':[1,2,3],'dex':list(range(60))}); SAVE['settings']={'theme':'dark','freq':'カオス','fold':True,'fold2':1}
CSS={'three':'/tmp/three/package/build/three.min.js'}
async def tab(cx, first=None):
    q=await cx.new_page()
    async def route(r):
        if 'three.min.js' in r.request.url: await r.fulfill(path=CSS['three'], content_type='application/javascript')
        else: await r.continue_()
    await q.route('**/*', route); q.errs=[]; q.on('pageerror', lambda e: q.errs.append(str(e)))
    await q.goto('file:///home/claude/battle/index.html')
    if first: await q.evaluate("s=>localStorage.setItem('tcg-rarity-battle-v1',s)", json.dumps(first)); await q.reload()
    await q.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=30000); await q.wait_for_timeout(500); return q
vis=lambda q,s: q.evaluate("s=>{const e=document.querySelector(s);return !!e&&!e.classList.contains('hide')}", s)
async def press(q, sel, ms, shot=None, move=0):
    b=await q.locator(sel).bounding_box(); x,y=b['x']+b['width']/2,b['y']+b['height']/2; await q.mouse.move(x,y); await q.mouse.down()
    if shot: await q.wait_for_timeout(1300); await q.screenshot(path=shot); ms-=1300
    if move: await q.wait_for_timeout(500); await q.mouse.move(x+move,y); ms-=500
    await q.wait_for_timeout(max(0,ms)); await q.mouse.up(); await q.wait_for_timeout(200)
ST="(()=>{const S=__dbg.S;return JSON.stringify([Object.keys(S.ach).length,S.gpack,S.ideal.length,S.dex.length,S.settings.theme,S.settings.freq,S.stats.matches,S.phase,S.match])})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        # タイトル
        cx=await b.new_context(viewport={'width':1280,'height':800}); q=await tab(cx, SAVE); print('前', await q.evaluate(ST))
        await press(q,'#bNew',300); ok('ふつうに押すと、今までの確認の窓', 'はじめから遊びますか' in await q.inner_text('#mBox')); await q.click('#cNo')
        await press(q,'#bNew',1500); t=await q.inner_text('#mBox'); ok('1.5秒では長押しにならない', 'はじめから遊びますか' in t); await q.click('#cNo')
        await press(q,'#bNew',2400,move=60); ok('指がずれたらやめる', not await vis(q,'#modal'))
        await press(q,'#bNew',2800,shot='/tmp/shots4/h_title.png'); t=await q.inner_text('#mBox'); ok('2秒長押しで、全部消す窓', '完全リセットしますか' in t and await vis(q,'#modal'), t.replace('\n',' ')); await q.screenshot(path='/tmp/shots4/h_modal.png')
        await q.click('#cNo'); ok('やめると何も変わらない', json.loads(await q.evaluate(ST))[:3]==[1,2,3] and await vis(q,'#title'))
        await press(q,'#bNew',2800); await q.click('#cYes'); await q.wait_for_timeout(500); r=json.loads(await q.evaluate(ST)); ok('全部消えてドラフトから', r==[0,0,0,0,'light','ふつう',0,'draft',0] and await vis(q,'#pack.draft'), r)
        await do_draft(q, 12); ok('ロビーまで進める・ライト', not await q.evaluate("document.querySelector('#lobby').classList.contains('dark')")); ok('エラーなし', not q.errs, q.errs)
        # 設定
        await q.evaluate("go('settings')"); await q.wait_for_timeout(200); await q.screenshot(path='/tmp/shots4/h_set.png'); await press(q,'[data-reset]',200); ok('設定：ふつうに押すとリセットの窓', 'リセットしますか' in await q.inner_text('#mBox')); await q.click('#cNo')
        await press(q,'[data-reset]',2800,shot='/tmp/shots4/h_set2.png'); ok('設定：長押しで全部消す窓', '完全リセットしますか' in await q.inner_text('#mBox')); await q.click('#cYes'); await q.wait_for_timeout(400); ok('設定から：ドラフトへ', await vis(q,'#pack.draft') and not await vis(q,'#lobby') and json.loads(await q.evaluate(ST))[7]=='draft')
        await q.reload(); await q.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=30000); ok('ドラフトの途中で開き直すと、つづきからがある', await vis(q,'#bCont')); await cx.close()
        # キーボード
        cx=await b.new_context(viewport={'width':1280,'height':800}); q=await tab(cx, SAVE); await q.focus('#bNew'); await q.keyboard.press('Enter'); await q.wait_for_timeout(150); ok('Enter：ふつうの窓', 'はじめから遊びますか' in await q.inner_text('#mBox')); await q.click('#cNo'); await q.focus('#bNew')
        await q.keyboard.down('Enter'); await q.wait_for_timeout(2200); 
        for i in range(4): await q.keyboard.down('Enter'); await q.wait_for_timeout(40)
        ok('Enter長押し：窓が出たまま', '完全リセットしますか' in await q.inner_text('#mBox') and await vis(q,'#modal')); await q.keyboard.up('Enter'); await q.wait_for_timeout(100); ok('離しても閉じない', await vis(q,'#modal')); await q.keyboard.press('Enter'); await q.wait_for_timeout(150); ok('次のEnterは「やめる」', not await vis(q,'#modal'))
        # 2つのタブ
        q2=await tab(cx); await q2.click('#bCont'); await q2.wait_for_selector('#lobby:not(.hide)'); await press(q,'#bNew',2800); await q.click('#cYes'); await q2.wait_for_timeout(1800); ok('別のタブで全部消えたら、タイトルに戻る', await vis(q2,'#title') and not await vis(q2,'#lobby'))
        await do_draft(q, 12); await q.wait_for_timeout(300); await q2.click('#bCont'); await q2.wait_for_timeout(500); ok('つづきからは、いちばん新しい内容から', json.loads(await q2.evaluate(ST))[7]=='lobby' and await vis(q2,'#lobby')); ok('エラーなし', not q.errs+q2.errs, q.errs+q2.errs); await cx.close()
        # はじめての人
        cx=await b.new_context(viewport={'width':1280,'height':800}); q=await tab(cx); await press(q,'#bNew',2800); ok('セーブがないときの長押しは、ふつうに始まる', await vis(q,'#pack.draft') and not await vis(q,'#modal')); await cx.close()
        # スマホ（タッチ）
        cx=await b.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True, device_scale_factor=2); q=await tab(cx, SAVE); c=await cx.new_cdp_session(q); bb=await q.locator('#bNew').bounding_box(); pt=[{'x':bb['x']+30,'y':bb['y']+20}]
        await c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':pt}); await q.wait_for_timeout(1300); await q.screenshot(path='/tmp/shots4/h_ph.png'); await q.wait_for_timeout(1000); await c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); await q.wait_for_timeout(300)
        ok('スマホの長押し', '完全リセットしますか' in await q.inner_text('#mBox') and await vis(q,'#modal')); await q.tap('#cYes'); await q.wait_for_timeout(500); ok('スマホで「完全リセットする」が押せる', await vis(q,'#pack.draft') and json.loads(await q.evaluate(ST))[0]==0); await cx.close()
        # 一致度95%を対戦3回
        S2=json.loads(open('/tmp/lobby_save.json').read()); cx=await b.new_context(viewport={'width':1280,'height':900}); q=await tab(cx, S2); await q.click('#bCont'); await q.wait_for_selector('#lobby:not(.hide)'); E=q.evaluate
        N="()=>{__dbg.S.next={burst:false,ev:null}; __dbg.S.heat.fill(0)}"; has=lambda: E("'c5' in __dbg.ach()"); i95=lambda: E("__dbg.S.stats.i95||0")
        async def m(): await E(N); await E("__dbg.sim('x')")
        await E("()=>{__dbg.S.ideal=__dbg.order().slice(0,99)}"); await m(); ok('99枚では数えない', await i95()==0); await E("()=>{__dbg.S.ideal=__dbg.order().slice(0,100)}"); ok('登録しただけでは達成しない', not await has()); await m(); await m(); ok('2回では達成しない', await i95()==2 and not await has(), await i95())
        await E("()=>{__dbg.S.stats.syncs=1; go('log')}"); await q.wait_for_timeout(100); 
        if await q.get_attribute('[data-logsub=ach]','aria-selected')!='true': await q.click('[data-logsub=ach]')
        await E("document.querySelector('[aria-label=チャレンジ実績]').scrollIntoView()"); await q.wait_for_timeout(300); await q.screenshot(path='/tmp/shots4/h_c5.png')
        row=lambda: E("(()=>{const t=[...document.querySelectorAll('.achr')].find(e=>e.innerText.includes('対戦3回のあいだ'));return JSON.stringify([t.innerText.replace(/\\n/g,' '),t.querySelector('.gauge i').style.width,[...t.querySelectorAll('.achc:last-child span')].map(x=>x.className)])})()")
        print('   ', await row()); await E("()=>{__dbg.S.ideal=__dbg.S.ideal.slice(0,99); renderLobby()}"); t=json.loads(await row()); ok('99枚になったら一致度のゲージは0%・チェックも消える', t[1] in ('0%','0.0%') and t[2]==['no']*3, t)
        await E("()=>{const o=__dbg.order(); __dbg.S.ideal=o.slice(0,60).concat(o.slice(60,100).reverse()); renderLobby()}"); t=json.loads(await row()); ok('95%以下のときはゲージが途中まで', 0<float(t[1][:-1])<100, t); await E("document.querySelector('[aria-label=チャレンジ実績]').scrollIntoView()"); await q.screenshot(path='/tmp/shots4/h_c5b.png')
        await E("()=>{__dbg.S.ideal.reverse()}"); await m(); ok('途切れたら0に戻る', await i95()==0); await E("()=>{__dbg.S.ideal=__dbg.order().slice(0,100)}"); 
        for k in range(3): await m()
        ok('3回維持したら達成', await i95()==3 and await has(), await i95()); ok('エラーなし', not q.errs, q.errs)
        await q.wait_for_timeout(7500); await E("__dbg.S.stats.allDup=1; checkAch()"); await q.wait_for_timeout(200); t=await q.inner_text('#lToast'); ok('お知らせは名前だけ', 'ログで' not in t and '実績' in t, t); await E("go('home')"); await q.wait_for_timeout(4000); await E("__dbg.S.stats.mono=1; checkAch()"); await q.wait_for_timeout(300); await q.screenshot(path='/tmp/shots4/h_toast.png'); print('   ', await q.inner_text('#lToast')); await E("go('settings')"); await q.wait_for_timeout(200); await q.screenshot(path='/tmp/shots4/h_set3.png')
        print(sum(R),'/',len(R)); await b.close()
asyncio.run(main())
