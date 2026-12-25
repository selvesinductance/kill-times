# ドラフト（v3.12）：ドラフト！ → 20枚入りの袋 → 裏向きに並ぶ → 説明の窓 → めくれて選ぶ → 決定
import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
SZ=[(1280,800,'pc'),(1920,945,'fhd'),(390,844,'ph'),(360,640,'phs'),(320,568,'phx'),(844,390,'land'),(700,900,'tab')]
async def main(only=None):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,tag in SZ:
            if only and tag not in only: continue
            pg, errs = await newpage(b, W, H); E=pg.evaluate; shot=lambda n: pg.screenshot(path=f'/tmp/shots4/dr_{tag}_{n}.png')
            vis=lambda q: E(f"(()=>{{const e=document.querySelector('{q}');if(!e||!e.offsetWidth)return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0}})()")
            await E("(()=>{window.T={};const v=q=>{const e=document.querySelector(q);return e&&e.offsetWidth>0};const f=()=>{const n=performance.now();if(!T.t&&v('#pack .dTtl'))T.t=n;if(!T.p&&v('#pkCv'))T.p=n;if(!T.d&&v('#dGrid'))T.d=n;if(!T.w&&v('#ibOk'))T.w=n;requestAnimationFrame(f)};f()})()"); await pg.click('#bNew'); 
            await pg.wait_for_selector('#pkBtnOpen', timeout=30000); await pg.wait_for_timeout(2500); await shot('1pack'); ck('所持金と「パックを開ける」は出ない', not await vis('#pkMoney') and not await vis('#pack .ovh'))
            r=await E("(()=>{const r=q=>{const x=document.querySelector(q).getBoundingClientRect();return [x.left,x.top,x.right,x.bottom].map(Math.round)};return [r('#pack .dTtl'),r('#pkCv'),r('#pkFoot')]})()"); T=await E('T'); ck(tag+' 「ドラフト！」が先に出て、あとから袋', T['p']-T['t']>300 and await pg.inner_text('#pack .dTtl')=='ドラフト！', round(T['p']-T['t'])); print('  題・袋・ボタン', r)
            if tag=='pc': # なぞって開ける
                c=r[1]; x0=(c[0]+c[2])/2; pw=230; ty=c[3]-14-368+40; await pg.mouse.move(x0-pw/2+8,ty); await pg.mouse.down()
                for i in range(12): await pg.mouse.move(x0-pw/2+8+i*18,ty); await pg.wait_for_timeout(16)
                await pg.mouse.up()
            else: await pg.click('#pkBtnOpen')
            await pg.wait_for_timeout(1100); await shot('2open')
            await pg.wait_for_selector('#draft:not(.hide)', timeout=30000); await pg.wait_for_timeout(330); await shot('3deal')
            await pg.wait_for_selector('#ibOk', timeout=30000); await pg.wait_for_timeout(300); await shot('4win'); t=(await pg.inner_text('#mBox')); t=[t.split('\n')[0],t.split('\n',1)[1].replace('\n','')]; ck('窓の文', 'レアリティドラフト'==t[0] and '20枚の中から、なんとなく気に入ったカードを8枚以上えらぼう！' in t[1], t)
            ck('窓が出ている間は裏向きで、選べない', await E("document.querySelectorAll('.pick.open').length")==0); await E("document.querySelector('.pick .pkc').click()"); ck('　押しても0枚', await E("document.querySelectorAll('.pick.sel').length")==0); ck('まだセーブに印なし', not await E("!!__dbg.S.draftOpen"))
            if tag=='ph': await pg.mouse.click(20, 60)
            else: await pg.click('#ibOk')
            await pg.wait_for_function("document.querySelectorAll('.pick.open').length===20", timeout=20000); await pg.wait_for_timeout(1500)
            g=await E("""(()=>{const c=[...document.querySelectorAll('.pick .pkc')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.right)]});const rows={};c.forEach(x=>{rows[x[1]]=(rows[x[1]]||0)+1});const bd=document.querySelector('#dBody');const q=s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.right].map(Math.round)};
              return {rows:Object.values(rows),w:c[0][2],l:Math.min(...c.map(x=>x[0])),r:Math.max(...c.map(x=>x[3])),scr:bd.scrollHeight-bd.clientHeight,go:q('#dGo'),all:q('#dAll'),ov:document.documentElement.scrollWidth}})()""")
            ck('1行に5枚×4行', g['rows']==[5,5,5,5], (f"カード幅{g['w']}",f"縦スクロール{g['scr']}")); ck('横に収まる', g['l']>=0 and g['r']<=W and g['ov']<=W); ck('決定がまん中、すべて選択が右', abs(sum(g['go'])/2-W/2)<=1.5 and g['all'][0]>=g['go'][1] and g['all'][1]<=W, (g['go'],g['all']))
            ck('はじめは決められない', await pg.is_disabled('#dGo') and await pg.inner_text('#dAll')=='すべて選択', (await pg.inner_text('#dGo'),await pg.inner_text('#dAll')))
            C='#dGrid .pick:nth-child(%d) .pkc'
            for i in range(1,8): await pg.click(C%i)
            ck('7枚', await pg.is_disabled('#dGo'), await pg.inner_text('#dGo')); await pg.click(C%13); ck('8枚で決められる', not await pg.is_disabled('#dGo'), await pg.inner_text('#dGo')); await pg.wait_for_timeout(300); await E("document.querySelector('#dBody').scrollTop=0"); await shot('5pick')
            await pg.click(C%13); ck('もう一度押すと外れる', await pg.is_disabled('#dGo')); await pg.focus(C%14); await pg.keyboard.press('Enter'); ck('キーボードでも選べる', await pg.inner_text('#dGo')=='この8枚で決定')
            await pg.click('#dAll'); ck('すべて選択で20枚', await pg.inner_text('#dGo')=='この20枚で決定' and await pg.inner_text('#dAll')=='すべて解除'); await pg.wait_for_timeout(250); await shot('6all')
            z=await E("(()=>{const r=q=>{const x=document.querySelector(q).getBoundingClientRect();return [Math.round(x.left),Math.round(x.right)]};return [r('#dGo'),r('#dAll')]})()"); ck('20枚でもボタンが収まる', z[1][0]>=z[0][1] and z[1][1]<=W, z)
            await pg.click('#dAll'); ck('すべて解除で0枚', await pg.inner_text('#dGo')=='あと8枚えらぶ')
            n=20 if tag in ('pc','ph') else 8
            if n==20: await pg.click('#dAll')
            else:
                for i in range(1,9): await pg.click(C%i)
            d=await E("__dbg.S.draft.slice()"); ck('印がつく', await E("__dbg.S.draftOpen")==1); await pg.click('#dGo'); await pg.wait_for_selector('#lobby:not(.hide)'); S=await E("({o:__dbg.S.owned.length,d:__dbg.S.deck.length,dex:__dbg.S.dex.length,p:__dbg.S.phase,dr:__dbg.S.draft,op:__dbg.S.draftOpen,pk:__dbg.S.stats.packs||0,m:__dbg.S.money})"); ck(f'{n}枚を持ってロビーへ', S['o']==n and S['d']==n and S['p']=='lobby' and S['dr'] is None and S.get('op') is None, S)
            if tag in('pc','ph'): # いつものパックに影響がない
                await E("__dbg.S.gpack=1; go('shop')"); await pg.click('[data-pack]') if await pg.query_selector('[data-pack]') else await E("buyPack()"); await pg.wait_for_selector('#pkBtnOpen'); await pg.wait_for_timeout(1500); ck('いつものパック：見出しは「パックを開ける」', await vis('#pack .ovh') and not await vis('#pack .dTtl')); await shot('7buy')
            print(tag,'errs',errs); await pg.close()
        # 途中で開き直す
        if not only:
            pg, errs = await newpage(b, 1280, 800); E=pg.evaluate; sys.path.insert(0,'/home/claude/tools'); from draftstep import do_draft
            await pg.click('#bNew'); await do_draft(pg, 3, go=False); d=await E("JSON.stringify(__dbg.S.draft)"); await pg.reload(); await pg.wait_for_selector('#bCont:not(.hide)', timeout=60000); await pg.wait_for_timeout(1500); await pg.click('#bCont'); await pg.wait_for_function("document.querySelectorAll('.pick.open').length===20", timeout=30000)
            ck('選ぶ途中で開き直すと、同じ20枚で選ぶところから', await E("JSON.stringify(__dbg.S.draft)")==d and not await pg.query_selector('#ibOk')); print('errs',errs); await pg.close()
        await b.close()
asyncio.run(main(sys.argv[1:]))
