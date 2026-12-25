# 並べ替え「順位の高い順／低い順」と、デッキの過熱度75%の絞り込み（v3.09）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        raw = open('/tmp/lobby_save.json').read()
        for W,H,tag in [(1280,900,'pc'),(390,844,'ph'),(360,740,'ph360')]:
            pg, errs = await newpage(b, W, H, raw); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); E=pg.evaluate; ph=W<500
            # 持っているカードを増やし、過熱度をばらけさせ、2枚を取引停止にする
            await E("""(async()=>{const S=__dbg.S; for(let i=0;i<60;i++){const id=(i*37)%1111; if(!S.owned.includes(id)) S.owned.push(id);} S.next={burst:false,ev:{kind:'halt',ids:[S.owned[3],S.deck[0]]}}; await __dbg.sim('x'); S.owned.forEach((id,i)=>{S.heat[id]=[10,74,75,90,40][i%5]});})()"""); print('  取引停止', await E("Object.keys(__dbg.S.halt).length"))
            RK="(x=>{const t=(x.querySelector('.rk b')||x.querySelector('.dsub b')).textContent; return /位/.test(t)?+t.replace(/[^0-9]/g,''):0})"; HT="(x=>Math.round(parseFloat(x.querySelector('.hb i').style.width)))"
            async def pick(dd,v): await pg.click(f'#{dd} .ddb'); await pg.click(f'#{dd} [data-ddv="{v}"]')
            await E("go('market')"); ck(tag+' 相場の選択肢', True, await E("[...document.querySelectorAll('#mkSort [data-ddv]')].map(x=>x.textContent).join('／')"))
            rk=f"[...document.querySelectorAll('#mkList [data-card]')].map({RK})"
            a=await E(rk); ck('相場：高い順', a==sorted(a) and a[0]==1, a[:4]); await pick('mkSort','low'); a=await E(rk); ck('相場：低い順', a==sorted(a,reverse=True) and a[0]==1111-len(await E("Object.keys(__dbg.S.halt)")) and len(a)==200, a[:4]); ck('ボタンの文字', await pg.inner_text('#mkSort .ddb')=='順位の低い順')
            ck('順位が色の印に重ならない', await E("[...document.querySelectorAll('#mkList .mrow')].slice(0,60).every(r=>{const g=document.createRange();g.selectNodeContents(r.querySelector('.rk b'));return g.getBoundingClientRect().right<=r.querySelector('.cp').getBoundingClientRect().left-2})"))
            await pg.click('[data-mkmore]'); a=await E(rk); ck('もっと見るでも続く', len(a)>200 and a==sorted(a,reverse=True), len(a)); await E("document.querySelector('#lMain').scrollTop=0"); await pg.screenshot(path=f'/tmp/shots4/st_mk_{tag}.png')
            await E("go('deck')"); cols=['[data-drop=in]','[data-drop=out]'] if not ph else ['.dkc']
            for v in ('rank','low'):
                await pick('dkSort',v)
                for c in cols:
                    a=await E(f"[...document.querySelectorAll('{c} [data-card]')].map({RK})"); q=[x for x in a if x]; ck(f'デッキ {v} {c}', q==sorted(q,reverse=v=='low') and a[:len(q)]==q, (a[:3],a[-3:]))
            hs=f"[...document.querySelectorAll('.dkc [data-card]')].map({HT})"; allh=await E(hs); 
            await pick('dkH','hot'); h1=await E(hs); ck('75%以上', len(h1)>0 and min(h1)>=75, (len(h1),sorted(set(h1)))); ck('赤いゲージと同じ', await E("document.querySelectorAll('.dkc .hb i:not(.hot)').length")==0); await pg.screenshot(path=f'/tmp/shots4/st_hot_{tag}.png')
            await pick('dkH','cool'); h2=await E(hs); ck('75%未満', len(h2)>0 and max(h2)<75, (len(h2),sorted(set(h2))[-3:])); ck('合わせると全部', len(h1)+len(h2)==len(allh), len(allh))
            await pick('dkH','hot'); d0=await E("__dbg.S.deck.length"); sel='[data-dsw][aria-checked=true]' if ph else '[data-ddel]'
            await pg.click(sel); ck('絞り込んだまま外せる', await E("__dbg.S.deck.length")==d0-1 and await pg.inner_text('#dkH .ddb')=='過熱度75%以上')
            await pick('dkSort','heat'); await pick('dkH','all'); ck('全部に戻る', len(await E(hs))==len(allh)); ck('横にはみ出さない', await E("[...document.querySelectorAll('.tools *')].every(x=>{const r=x.getBoundingClientRect();return !r.width||r.right<=innerWidth})")); await pg.click('#dkH .ddb'); await pg.wait_for_timeout(150); await pg.screenshot(path=f'/tmp/shots4/st_dd_{tag}.png'); print(tag,'errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
