# 編成・理想の並び・ログで、描き直しても一覧のスクロールの位置が変わらない（v3.15）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,tag in [z for z in [(1280,800,'pc'),(1920,945,'fhd'),(390,844,'ph')] if len(sys.argv)<2 or z[2] in sys.argv]:
            pg, errs = await newpage(b, W, H, open('/tmp/lobby_save.json').read()); E=pg.evaluate; ph=W<500
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
            await E("(()=>{const S=__dbg.S;for(let i=0;i<120;i++){const id=(i*9+4)%1111;addOwned(id)} S.deck=S.owned.slice(0,45); S.ideal=__dbg.order().slice(0,60); go('deck')})()")
            top=lambda q: E(f"Math.round(document.querySelector('{q}').scrollTop)")
            # 一覧の中ほど（画面の中央に近い行）のボタンを押す
            mid=lambda box,btn: E(f"""(()=>{{const c=document.querySelector('{box}'),R=c.getBoundingClientRect(),m=(Math.max(R.top,0)+Math.min(R.bottom,innerHeight))/2;const L=[...c.querySelectorAll('{btn}')];const e=L.reduce((a,x)=>Math.abs(x.getBoundingClientRect().top-m)<Math.abs(a.getBoundingClientRect().top-m)?x:a);const q=e.getBoundingClientRect();return [q.left+q.width/2,q.top+q.height/2]}})()""")
            if not ph:
                O='.dkc[data-drop="out"]'; I='.dkc[data-drop="in"]'
                await E(f"document.querySelector('{O}').scrollTop=1400; document.querySelector('{I}').scrollTop=700"); a,c=await top(O),await top(I); n=await E("__dbg.S.deck.length")
                for k in range(4): x,y=await mid(O,'[data-dadd]'); await pg.mouse.click(x,y)
                ck(tag+' 編成（＋）を4回：両方の列の位置がそのまま', (await top(O),await top(I))==(a,c) and await E("__dbg.S.deck.length")==n+4, (a,c,await top(O),await top(I)))
                for k in range(3): x,y=await mid(I,'[data-ddel]'); await pg.mouse.click(x,y)
                ck('外す（−）を3回：そのまま', (await top(O),await top(I))==(a,c) and await E("__dbg.S.deck.length")==n+1)
                await pg.evaluate(f"(()=>{{const id=[...document.querySelectorAll('{O} [data-dadd]')][30].dataset.dadd,d=new DataTransfer();d.setData('text/plain',id);document.querySelector('{I}').dispatchEvent(new DragEvent('drop',{{bubbles:true,cancelable:true,dataTransfer:d}}))}})()"); ck('ドラッグで入れても、そのまま', (await top(O),await top(I))==(a,c) and await E("__dbg.S.deck.length")==n+2, (await top(O),await top(I),await E("__dbg.S.deck.length")-n))
                await E(f"document.querySelector('{O}').scrollTop=99999"); a=await top(O); n=await E('__dbg.S.deck.length'); x,y=await E(f"(()=>{{const l=[...document.querySelectorAll('{O} [data-dadd]')].at(-1);l.scrollIntoView({{block:'nearest'}});const e=[...document.querySelectorAll('{O} [data-dadd]')].at(-1).getBoundingClientRect();return [e.left+e.width/2,e.top+e.height/2]}})()"); await pg.mouse.click(x,y); z=await top(O); ck('いちばん下のカードを入れても、下のほうのまま', 0<=a-z<=60 and await E('__dbg.S.deck.length')==n+1, (a,z))
                await pg.click('#dkSort .ddb'); await pg.click('#dkSort [data-ddv="low"]'); ck('並べ替えたら上から', await top(O)==0 and await top(I)==0)
                await E(f"document.querySelector('{O}').scrollTop=500; go('deck')"); ck('ナビでデッキを押し直したら上から', await top(O)==0)
            else:
                await E("document.querySelector('#lMain').scrollTop=2200"); a=await top('#lMain'); n=await E("__dbg.S.deck.length")
                for k in range(4): x,y=await mid('.dkc','[data-dsw]'); await pg.mouse.click(x,y)
                ck(tag+' 編成を4回：位置がそのまま', await top('#lMain')==a, (a,await top('#lMain')))
                # 8枚を下回って「あと◦枚」が出ても、押した行の場所が動かない
                await E("__dbg.S.deck=__dbg.S.deck.slice(0,8); go('deck'); document.querySelector('#dkF .ddb').click(); document.querySelector('#dkF [data-ddv=\"all\"]').click(); document.querySelector('#lMain').scrollTop=600")
                q=await E("(()=>{const e=document.querySelector('[data-dsw][aria-checked=true]');e.scrollIntoView({block:'center'});const l=document.querySelector('#lMain').scrollTop;const t=e.getBoundingClientRect();return [e.dataset.dsw,t.left+t.width/2,t.top+t.height/2,t.top,l]})()"); await pg.mouse.click(q[1],q[2]); t=await E(f"document.querySelector('[data-dsw=\"{q[0]}\"]').getBoundingClientRect().top"); ck('「あと1枚」が出ても、押した行は動かない', abs(t-q[3])<=1 or q[4]==0, (q[3:],t,await E("__dbg.S.deck.length")))
            # 理想の並び（相場）
            await E("go('market')")
            if ph: await pg.click('[data-mksub=ideal]')
            if ph:
                sc=await E("(()=>{for(const q of ['.idlist','#lMain']){const e=document.querySelector(q);e.scrollTop=600;if(e.scrollTop>0)return q}})()"); a=await top(sc); x,y=await mid('.idlist','[data-idel]'); await pg.mouse.click(x,y); ck('理想の並びから外しても、そのまま', await top(sc)==a and a>0, (sc,a))
            else:
                await E("document.querySelector('.idlist').scrollTop=600; document.querySelector('.mklist').scrollTop=5000"); a=(await top('.idlist'),await top('.mklist')); x,y=await mid('.mklist','[data-iadd]'); n=await E("__dbg.S.ideal.length"); await pg.mouse.click(x,y); ck('理想の並びに足しても、そのまま', (await top('.idlist'),await top('.mklist'))==a and await E("__dbg.S.ideal.length")==n+1, a)
                x,y=await mid('.idlist','[data-idel]'); await pg.mouse.click(x,y); ck('外しても、そのまま', (await top('.idlist'),await top('.mklist'))==a)
                await pg.fill('#mkQ','レア'); await E("document.querySelector('.mklist').scrollTop=1200"); a=await top('.mklist'); x,y=await mid('.mklist','[data-iadd]'); await pg.mouse.click(x,y); ck('探したあとに足しても、そのまま', await top('.mklist')==a and a>0 and await E("document.querySelector('#mkQ').value")=='レア', a); await E("(()=>{const q=document.querySelector('#mkQ');q.value='';q.dispatchEvent(new Event('input'))})()")
            # ログ
            await E("(async()=>{for(let i=0;i<30;i++)await __dbg.sim('x')})()"); await E("go('log')")
            if await pg.get_attribute('[data-logsub=rec]','aria-selected')!='true': await pg.click('[data-logsub=rec]')
            S0='.lglist' if not ph else '#lMain'; await E(f"document.querySelector('{S0}').scrollTop=500"); a=await top(S0); x,y=await mid('.lglist' if not ph else '#lMain','[data-log]'); await pg.mouse.click(x,y); z=await top(S0); ck('ログの行を選んでも、そのまま', abs(z-a)<=1 and a>0, (a,z))
            await E("go('home')"); print(tag,'errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
