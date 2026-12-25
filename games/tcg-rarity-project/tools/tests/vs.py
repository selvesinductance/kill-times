# 対人モード：タイトル→ホーム→対戦→対戦のあと→設定→タイトル。使い方：python3 vs.py [pc|ph|land|sm|fhd ...]
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
SZ={'pc':(1280,800),'ph':(390,844),'land':(844,390),'sm':(320,568),'fhd':(1920,1080),'tab':(768,1024)}
OUT='/tmp/survey/'; ng=0
def ok(n,v,*a):
    global ng
    if not v: ng+=1
    print(('OK ' if v else 'NG ')+n,*a,flush=True)
OV="""()=>{const W=innerWidth,H=innerHeight;return [...document.querySelectorAll('#vs *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('svg')&&!e.closest('.hide')&&(r.left<-1||r.top<-1||r.right>W+1||r.bottom>H+1)}).map(e=>(e.id||e.className)+':'+e.textContent.slice(0,12))}"""
async def run(b,k):
    W,H=SZ[k]; face=H>W
    pg,e=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate; er=[]; pg.on('pageerror',lambda x: er.append(str(x)[:300]))
    async def shot(n): await pg.screenshot(path=f'{OUT}g_{k}_{n}.png',timeout=120000)
    sv0=await E("localStorage.getItem('tcg-rarity-battle-v1')")
    r=await E("[...document.querySelectorAll('#title .acts .btn')].map(b=>{const r=b.getBoundingClientRect();return [b.textContent,Math.round(r.top),Math.round(r.bottom),Math.round(r.width)]})"); ok(k+' タイトルの3つのボタン',[x[0] for x in r if x[3]]==['つづきから','はじめから','対人モード'] and r[2][2]<=H,r); await shot('0title')
    await E("document.querySelector('#bVs').click()"); await pg.wait_for_timeout(2500); await shot('1home'); ok(k+' ホームに移る',await E("!document.querySelector('#vHome').classList.contains('hide')&&document.querySelector('#title').classList.contains('hide')"),await E(OV))
    await E("document.querySelector('#vGo').click()")
    if k=='pc': await pg.wait_for_timeout(700); await shot('2move')
    await pg.wait_for_function("!!(__dbg.VS.m&&__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1])",timeout=120000); await pg.wait_for_timeout(1500); await shot('3choose'); ok(k+' 手札は4枚ずつ',await E("document.querySelectorAll('.vC').length")==8); o=await E(OV); ok(k+' 画面からはみ出さない',not o,o)
    ok(k+' 1Pが左・下',await E("(f=>{const a=document.querySelector('.vS.a').getBoundingClientRect(),b=document.querySelector('.vS.b').getBoundingClientRect();return f?a.top>b.top:a.left<b.left})(%s)"%('true' if face else 'false')))
    n=0
    while True:
        st=await E("(()=>{const V=__dbg.VS;if(!V.m)return 'none';if(!document.querySelector('#vW').classList.contains('hide'))return 'win';return V.m.pick[0]&&V.m.pick[1]?'pick':'wait'})()")
        if st=='win': break
        if st!='pick': await pg.wait_for_timeout(150); continue
        n+=1
        if face or k=='land':
            for s,i in ((0,n%4),(1,(n+1)%4)):
                bb=await E("([s,i])=>{const r=document.querySelector(`.vC[data-s='${s}'][data-k='${i}'] .cv`).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}",[s,i])
                await pg.mouse.click(*bb); 
                if n==1 and s==0: await pg.wait_for_timeout(300); await shot('4sel'); ok(k+' 1回目では出ない',await E("__dbg.VS.m.pick[0]!==null"),await E("document.querySelector('.vS.a .vmsg').textContent"))
                await pg.mouse.click(*bb)
                if n==1 and s==0: await pg.wait_for_timeout(700); await shot('5wait'); ok(k+' 待っている文',await E("document.querySelector('.vS.a .vmsg').textContent")=='相手を待っています…')
        else:
            await pg.keyboard.press('1234'[n%4])
            if n==1: await pg.wait_for_timeout(300); await shot('4sel'); ok(k+' 1回目では出ない',await E("__dbg.VS.m.pick[0]!==null"),await E("document.querySelector('.vS.a .vmsg').textContent"))
            await pg.keyboard.press('1234'[n%4])
            if n==1: await pg.wait_for_timeout(700); await shot('5wait'); ok(k+' 待っている文',await E("document.querySelector('.vS.a .vmsg').textContent")=='相手を待っています…')
            for _ in (0,1): await pg.keyboard.press('7890'[(n+1)%4])
        if n==1 and k=='pc': await pg.wait_for_timeout(850); await shot('6merge')
        await pg.wait_for_function("!document.querySelector('#vR').classList.contains('hide')",timeout=60000); await pg.wait_for_timeout(250)
        if n<=1: await shot('7rev')
        t=await E("[__dbg.VS.m.field.map(f=>[__dbg.card(f.id)[1],__dbg.rank(f.id)]),__dbg.VS.m.sc,[...document.querySelectorAll('#vR .vCmp')].map(e=>[e.textContent,[...e.querySelectorAll('.me')].map(x=>x.textContent)]),(document.querySelector('#vTop')||{}).textContent,document.querySelector('#vScore').textContent]"); a,c=t[0]; w=0 if a[1]<c[1] else 1; win,lose=(a,c) if w==0 else (c,a)
        if a[0]!=c[0]: ok(f'{k} {n}回目の勝ち負けと表示', t[2][0][0]==f'{win[0]} ＞ {lose[0]}' and (t[2][0][1]==[a[0]] and t[2][1][1]==[c[0]] if face else t[3]==f'{w+1}Pに1点' and t[2][0][1]==[]),t)
        o=await E(OV); ok(f'{k} {n}回目 はみ出し',not o,o) if o or n==1 else None
        await pg.wait_for_function("document.querySelector('#vR').classList.contains('hide')",timeout=60000)
        if n==2:
            await pg.wait_for_function("!!(__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1])",timeout=60000); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400); await shot('8pause'); ok(k+' 一時停止',await E("__dbg.paused")); await pg.keyboard.press('Escape'); ok(k+' 続ける',not await E("__dbg.paused"))
    await pg.wait_for_timeout(1800); await shot('9after'); o=await E(OV); ok(k+' 対戦のあと',True,await E("document.querySelector('.vBox:not(.t)').innerText.replace(/\\n+/g,' / ')")); ok(k+' 窓のはみ出し',not o,o)
    v0=await E("[__dbg.VS.deck.map(d=>d.slice().sort()+''),__dbg.order().slice(0,50)+'',__dbg.VS.res.w,__dbg.VS.deck[__dbg.VS.res.w].map(i=>__dbg.val(i)).reduce((a,b)=>a+b,0)]")
    await E("document.querySelector('[data-vk=\"1\"][data-vi=\"0\"]').click()"); await E("document.querySelector('[data-va=next]').click()"); await pg.wait_for_timeout(300)
    while await E("!document.querySelector('#modal').classList.contains('hide')"): print('   順位決め',await E("document.querySelector('.place').innerText.slice(0,60)")); await E("document.querySelector('#pOk').click()"); await pg.wait_for_timeout(200)
    v1=await E("[__dbg.VS.deck.map(d=>d.slice().sort()+''),__dbg.order().slice(0,50)+'']"); ok(k+' そのまま：手札は同じで、相場は動く',v0[0]==v1[0] and v0[1]!=v1[1])
    await pg.wait_for_function("!!(__dbg.VS.m&&__dbg.VS.m.pick[0]&&__dbg.VS.m.pick[1])",timeout=120000); await E("document.querySelector('#vPause').click()"); await E("document.querySelector('[data-va=quit]').click()"); await pg.wait_for_timeout(1500); ok(k+' やめるとホームに戻る',await E("!__dbg.VS.m&&!document.querySelector('#vHome').classList.contains('hide')")); 
    await E("document.querySelector('#vSet').click()"); await pg.wait_for_timeout(300); await shot('10set'); await E("document.querySelector('[data-vk=t][data-vi=\"1\"]').click()"); await pg.wait_for_timeout(300); await shot('11dark'); ok(k+' ダークになる',await E("document.body.classList.contains('dk')")); await E("document.querySelector('[data-vk=t][data-vi=\"0\"]').click()")
    await E("document.querySelector('[data-va=title]').click()"); await pg.wait_for_timeout(800); ok(k+' タイトルに戻る',await E("!__dbg.VS&&!document.querySelector('#title').classList.contains('hide')"))
    sv1=await E("localStorage.getItem('tcg-rarity-battle-v1')"); a,c=json.loads(sv0),json.loads(sv1); K=('v','heat','cool','owned','deck','dex','match','log'); ok(k+' 1人用のセーブが変わらない',all(a.get(x)==c.get(x) for x in K),[x for x in K if a.get(x)!=c.get(x)])
    await E("document.querySelector('#bCont').click()"); await pg.wait_for_timeout(1500); ok(k+' つづきからで1人用に戻れる',await E("!document.querySelector('#lobby').classList.contains('hide')&&__dbg.S.phase==='lobby'")); ok(k+' エラーなし',not er and not e,er,e); await pg.close()
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k in sys.argv[1:] or ['pc','ph']: await run(b,k)
        await b.close(); print('NG',ng)
asyncio.run(m())
