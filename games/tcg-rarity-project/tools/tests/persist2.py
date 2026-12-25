# 保存まわりの直し（v3.46）：終わりの窓で閉じる／2つのタブ／保存できないブラウザ／容量いっぱい
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from draftstep import do_draft
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
SV=open('/tmp/lobby_save.json').read(); K='tcg-rarity-battle-v1'
ST="({m:__dbg.S.match,y:__dbg.S.money,o:__dbg.S.owned.length,l:__dbg.S.log.length,f:!!__dbg.S.fin,p:__dbg.S.phase,w:(__dbg.S.last||{}).winner})"
RAW="(()=>{const o=JSON.parse(localStorage.getItem('%s'));return o&&{m:o.match,y:o.money,o:o.owned.length,l:o.log.length,f:!!o.fin}})()"%K
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        err=[]
        async def ctx(init=None,save=True):
            cx=await b.new_context(viewport={'width':1280,'height':800})
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                else: await r.continue_()
            await cx.route('**/*',route)
            if init: await cx.add_init_script(init)
            if save:
                pg=await opn(cx); d=json.loads(SV); d.setdefault('stats',{})['tut']={'battle':1,'after':1}; d['stats']['matches']=max(3,d['stats'].get('matches',0)); await pg.evaluate("([k,s])=>localStorage.setItem(k,s)",[K,json.dumps(d,ensure_ascii=False)]); await pg.close()
            return cx
        async def opn(cx):
            pg=await cx.new_page(); pg.on('pageerror',lambda e: err.append(str(e)[:200])); pg.on('console',lambda m: m.type=='error' and 'ERR_' not in m.text and err.append(m.text[:200])); await pg.goto('file:///home/claude/battle/index.html'); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=60000); await pg.wait_for_timeout(900); return pg
        async def cont(pg): await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)',timeout=30000); await pg.wait_for_timeout(900)
        async def play(pg): # 終わりの窓が出るまで自動で出す
            await pg.evaluate("void startMatch()")
            for _ in range(400):
                if await pg.is_visible('#endBox'): return
                if await pg.evaluate("!!(__dbg.choosing)"): await pg.keyboard.press('1'); await pg.wait_for_timeout(120); await pg.keyboard.press('1')
                await pg.wait_for_timeout(300)
        which=sys.argv[1:] or ['end','two','ng']
        if 'end' in which:
            cx=await ctx()
            for step in (1,2,3):
                pg=await opn(cx); await cont(pg); a=await pg.evaluate(ST); await play(pg)
                for _ in range(step-1):
                    t=await pg.inner_text('#endTitle'); await pg.click('#toClose')
                    for _ in range(100):
                        if await pg.is_visible('#modal') and await pg.is_visible('#pOk'): await pg.click('#pOk')
                        if await pg.is_visible('#endBox') and await pg.inner_text('#endTitle')!=t: break
                        await pg.wait_for_timeout(100)
                t=await pg.inner_text('#endTitle'); raw=await pg.evaluate(RAW); await pg.close()
                pg=await opn(cx); await pg.click('#bCont'); 
                for _ in range(80):
                    if await pg.is_visible('#pOk'): await pg.click('#pOk')
                    if await pg.is_visible('#lobby'): break
                    await pg.wait_for_timeout(100)
                await pg.wait_for_timeout(600); toast=await pg.inner_text('#lToast'); c=await pg.evaluate(ST); r2=await pg.evaluate(RAW)
                ok(f'「{t}」の窓で閉じても結果が残る',c['m']==a['m']+1 and c['l']==a['l']+1 and c['y']>a['y'] and not c['f'] and not r2['f'] and r2['m']==c['m'],a,c,'閉じたときのセーブ',raw,toast); await pg.close()
            await cx.close()
        if 'two' in which:
            cx=await ctx(); A=await opn(cx); await cont(A); Q=await opn(cx); await cont(Q); m=await A.evaluate("__dbg.S.match")
            await A.bring_to_front(); await A.evaluate("void startMatch()"); await A.wait_for_function("!!(__dbg.choosing)",timeout=120000)
            await Q.bring_to_front(); await Q.evaluate("void __dbg.sim('p')"); await Q.wait_for_timeout(900); await A.bring_to_front(); await A.wait_for_timeout(500)
            ok('対戦中に別のタブが進むと、知らせて止まる',await A.is_visible('#pauseBox'),await A.inner_text('#pauseText')); await A.screenshot(path='/tmp/p2_pause.png')
            await A.click('#pauseGo')
            for _ in range(400):
                if await A.is_visible('#endBox'): break
                if await A.evaluate("!!(__dbg.choosing)"): await A.keyboard.press('1'); await A.wait_for_timeout(120); await A.keyboard.press('1')
                await A.wait_for_timeout(300)
            for _ in range(200):
                if await A.is_visible('#pOk'): await A.click('#pOk')
                if await A.is_visible('#lobby'): break
                if await A.is_visible('#endBox'): await A.click('#toClose')
                await A.wait_for_timeout(200)
            await A.wait_for_timeout(2500); r=await A.evaluate(RAW); ok('続けても、別のタブの進みは消えない',r['m']==m+1 and (await A.evaluate("__dbg.S.match"))==m+1,m,r,await A.inner_text('#lToast'))
            await A.evaluate("void __dbg.sim('c')"); await A.wait_for_timeout(900); r=await A.evaluate(RAW); ok('そのあとは、ふつうにセーブできる',r['m']==m+2,r)
            await Q.bring_to_front(); await Q.wait_for_timeout(2000); await Q.click('[data-tab=settings]:visible'); await Q.wait_for_timeout(400); await Q.click('[data-reset]'); await Q.wait_for_timeout(400); await Q.click('#cYes'); await Q.wait_for_timeout(900); ok('リセットはできる',(await Q.evaluate(RAW))['m']==0)
            await cx.close()
            cx=await ctx(save=False); A=await opn(cx); Q=await opn(cx); await A.bring_to_front(); await A.click('#bNew'); await do_draft(A,9); await A.wait_for_selector('#lobby:not(.hide)',timeout=30000); await A.wait_for_timeout(700)
            await Q.bring_to_front(); await Q.wait_for_timeout(600); ok('先に開いてあったタイトルにも「つづきから」が出る',await Q.is_visible('#bCont')); await cont(Q); ok('　同じ中身',(await Q.evaluate("__dbg.S.owned.length"))==9)
            await cx.close()
        if 'ng' in which:
            cx=await ctx("Object.defineProperty(window,'localStorage',{get(){throw new DOMException('denied','SecurityError')}})",save=False)
            for n,w,hh in (('pc',1280,800),('ph',390,844),('land',844,390),('sm',320,568)):
                pg=await opn(cx); await pg.set_viewport_size({'width':w,'height':hh}); await pg.wait_for_timeout(700); q=await pg.evaluate("(()=>{const r=document.querySelector('#tNg').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)})()"); ok('保存できないとき、タイトルに知らせが出る '+n,await pg.is_visible('#tNg') and q[3]<=hh and q[2]<=w,q); await pg.screenshot(path=f'/tmp/p2_ng_{n}.png'); await pg.close()
            await cx.close()
            cx=await ctx(); pg=await opn(cx); ok('保存できるときは出ない',not await pg.is_visible('#tNg')); await cont(pg); m=await pg.evaluate("__dbg.S.match")
            await pg.evaluate("void (Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')})"); await pg.evaluate("void __dbg.sim('p')"); await pg.wait_for_timeout(700); t=''
            for _ in range(30):
                t=await pg.inner_text('#lToast')
                if t.startswith('セーブできません'): break
                await pg.wait_for_timeout(300)
            await pg.wait_for_timeout(400); await pg.screenshot(path='/tmp/p2_full.png')
            await pg.evaluate("dispatchEvent(new Event('focus'))"); await pg.wait_for_timeout(2000); ok('書けなかったときに知らせて、進みも戻らない',t.startswith('セーブできません') and await pg.evaluate("__dbg.S.match")==m+1,t,m,await pg.evaluate("__dbg.S.match")); await cx.close()
        await b.close(); print('エラー',err,'NG',ng)
asyncio.run(main())
