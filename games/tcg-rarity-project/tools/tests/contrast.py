# 文字と地の色の差を全画面で測る（3未満を出す）。すりガラスの後ろは、ライトは白寄り・ダークは黒寄りとして計算
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
J="""(dark)=>{const P=s=>{const m=s.match(/[\\d.]+/g);return m?m.map(Number).concat(1).slice(0,4):[0,0,0,0]},L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};const out={};
 for(const e of document.querySelectorAll('#lobby *,#modal *,#endBox *,#pauseBox *,#lStock *,#lToast *,.qzEnd *,#quiz *')){if(!e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})||e.closest('.hide,svg,.mini,.oi,canvas'))continue;const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!t)continue;const r=e.getBoundingClientRect();if(!r.width)continue;
  const st=[];for(let x=e;x;x=x.parentElement){const c=getComputedStyle(x);if(c.backgroundImage.includes('gradient')||c.backgroundImage.includes('url')){}const b=P(c.backgroundColor);if(c.backgroundColor!=='rgba(0, 0, 0, 0)'&&b[3]>0){st.push(b);if(b[3]===1)break}}
  let g=dark?[40,40,44]:[225,220,212];for(const b of st.reverse())g=g.map((v,i)=>v*(1-b[3])+b[i]*b[3]);const c0=P(getComputedStyle(e).color),c=g.map((v,i)=>v*(1-c0[3])+c0[i]*c0[3]);const a=L(c),b=L(g),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(k<3){const id=(e.id?'#'+e.id:e.tagName.toLowerCase()+'.'+[...e.classList].join('.'));out[id]=[t.slice(0,16),+k.toFixed(2),e.disabled||!!e.closest(':disabled')]}}return out}"""
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for th in ('light','dark'):
          for W,H in ((1280,800),(390,844)):
            sv=json.load(open('/tmp/lobby_save.json')); sv['settings']['theme']=th
            pg,e=await newpage(b,W,H,json.dumps(sv)); E=pg.evaluate; bad={}
            async def ck(n,ms=700):
                await pg.wait_for_timeout(ms)
                for k,v in (await E(J,th=='dark')).items(): bad.setdefault(k,(n,v))
            await pg.click('#bNew'); await ck('confirm'); await pg.click('#cNo'); await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
            for t in ('home','log','market','deck','shop','settings'):
                await E(f"go('{t}')"); await ck(t)
            await E("(go('log'),document.querySelector('[data-logsub=ach]').click())"); await ck('ach'); await E("(go('deck'),document.querySelector('[data-dksub=dex]').click())"); await ck('dex')
            await E("showCard(__dbg.S.owned[1])"); await ck('card'); await E("closeModal()"); await E("void askPlacement(__dbg.S.owned[1])"); await ck('place'); await E("closeModal()"); await E("openInsider()"); await ck('insider'); await E("closeModal()")
            await E("(go('home'),stockShow(),toast('<b>実績</b>テスト'))"); await ck('stock',900); await E("void startQuiz()"); await ck('quiz',1300); await E("quizEnd()"); await ck('quizend',1500); await E("quizClose()")
            print(th,W,json.dumps(bad,ensure_ascii=False),e); await pg.close()
        await b.close()
asyncio.run(m())
