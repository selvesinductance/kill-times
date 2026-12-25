# 文字の大きさ・太さ・角丸の調査。全画面を開いて、実際に使われている値を集める（python3 tools/type_survey.py [出力の名前]）
import asyncio, sys, json, collections
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else 'now'
COL="""(scr)=>{const T=[],R=[],vis=e=>{const r=e.getBoundingClientRect(),c=getComputedStyle(e);return r.width>1&&r.height>1&&c.visibility!=='hidden'&&!e.closest('.hide')&&(!e.checkVisibility||e.checkVisibility({checkOpacity:true}))};
 const path=e=>{const a=[];let k=0;for(let x=e;x&&x!==document.body&&k<4;x=x.parentElement,k++)a.unshift(x.id?'#'+x.id:x.tagName.toLowerCase()+[...x.classList].map(c=>'.'+c).join(''));return a.join(' ')};
 for(const e of document.querySelectorAll('body *')){if(['SCRIPT','STYLE','CANVAS'].includes(e.tagName)||e.closest('#title h1')||!vis(e))continue;const c=getComputedStyle(e);
  const own=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ')||(e.tagName==='INPUT'?(e.value||e.placeholder):'');
  if(own)T.push({scr,p:path(e),fs:Math.round(parseFloat(c.fontSize)*10)/10,w:c.fontWeight,f:c.fontFamily.split(',')[0].replace(/"/g,''),lh:c.lineHeight,t:own.slice(0,24)});
  if(e.closest('svg'))continue;const bg=c.backgroundColor!=='rgba(0, 0, 0, 0)'||c.backgroundImage!=='none'||c.boxShadow!=='none'||parseFloat(c.borderTopWidth)>0;const r=e.getBoundingClientRect();
  if(bg&&r.width<innerWidth-1)R.push({scr,p:path(e),r:c.borderRadius,w:Math.round(r.width),h:Math.round(r.height)});}
 return {T,R}}"""
SAVE=open('/tmp/lobby_save.json').read()
async def main():
    res={}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,d in [(1280,800,'pc'),(390,844,'ph')]:
            pg, errs = await newpage(b, W, H, SAVE); E=pg.evaluate; T,R=[],[]
            async def snap(n,ms=700):
                await pg.wait_for_timeout(ms); o=await E(COL,n); T.extend(o['T']); R.extend(o['R']); await pg.screenshot(path=f'/tmp/survey/{OUT}_{d}_{n}.png')
            ck=lambda s:E(f"document.querySelector({json.dumps(s)})?.click()")
            await snap('title'); await ck('#bNew'); await snap('confirm'); await ck('#cNo'); await ck('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
            await snap('home',1200); await E("go('log')"); await snap('log'); await ck('[data-log="0"]'); await snap('logdet'); await E("document.querySelector('[data-logsub=ach]').click()"); await snap('ach')
            await E("go('market')"); await snap('market'); 
            if d=='ph': await ck('[data-mksub=ideal]'); await snap('ideal')
            await E("go('deck')"); await snap('deck'); await ck('.ddb'); await snap('drop'); await pg.keyboard.press('Escape'); await ck('[data-dksub=dex]'); await snap('dex'); await ck('.zc'); await snap('card'); await E("closeModal()")
            await E("go('shop')"); await snap('shop'); await E("openInsider()"); await snap('insider'); await E("closeModal()"); await E("void startQuiz()"); await snap('quiz',1500); await E("quizEnd()"); await snap('quizend',1500); await E("quizClose()")
            await E("go('settings')"); await snap('settings'); await E("void askPlacement(__dbg.S.owned[0])"); await snap('place'); await E("closeModal()")
            await E("go('home');stockShow()"); await E("toast('<b>実績</b>テスト')"); await snap('toast',900)
            await E("void infoBox('納得いった？',['対戦お疲れ様！','次は何をしたい？'])"); await snap('info'); await E("closeModal()")
            await E("void (__dbg.S.gpack=1,go('shop'),buyPack())"); await pg.wait_for_selector('#pkBtnOpen'); await snap('pack0',1500); await ck('#pkBtnOpen'); await pg.wait_for_selector('#pkAll',timeout=30000); await snap('pack1'); await ck('#pkAll'); await pg.wait_for_selector('#pkClose'); await E("document.querySelector('#pkGrid .pk .pkc').click()"); await snap('pack2',1600); await ck('#pkClose'); await pg.wait_for_timeout(500)
            await E("go('home')"); await pg.wait_for_timeout(500); await E("void startMatch()"); await pg.wait_for_selector('#guide:not(.hide)',timeout=90000); await snap('battle'); await pg.keyboard.press('1'); await snap('battle2'); await pg.keyboard.press('Escape'); await pg.keyboard.press('Escape'); await snap('pause'); await E("setPause(false)")
            await E("cmpShow('《ナイス》','《ガーネット》',true);big('シンクロ！','sync');msg('あなたに1点','テスト',true)"); await snap('cmp',400)
            for i in range(900):
                if await E("!document.querySelector('#lobby').classList.contains('hide')"): break
                if await E("!!document.querySelector('#endBox:not(.hide) button.pri')"):
                    k=await E("document.querySelector('#endBox h2,#endBox h3,#endBox .h')?.textContent||'x'"); await snap('end_'+k.strip()[:5],1800); await E("document.querySelector('#endBox button.pri').click()")
                elif await E("!document.querySelector('#guide').classList.contains('hide')"): await pg.keyboard.press('1'); await pg.wait_for_timeout(120); await pg.keyboard.press('1')
                elif await E("!!document.querySelector('#pOk')"): await ck('#pOk')
                await pg.wait_for_timeout(400)
            print(d,'errs',errs,'文字',len(T),'箱',len(R),flush=True); await pg.close()
            pg, errs = await newpage(b, W, H); E=pg.evaluate; await pg.click('#bNew'); await pg.wait_for_selector('#pkBtnOpen',timeout=30000)
            await snap('draft0',1500); await E("document.querySelector('#pkBtnOpen').click()"); await pg.wait_for_selector('#ibOk',timeout=40000); await pg.click('#ibOk'); await pg.wait_for_timeout(2500); await E("document.querySelector('#draft .pkc').click()"); await snap('draft1'); await pg.close()
            res[d]={'T':T,'R':R}
        await b.close()
    json.dump(res,open(f'/tmp/survey/{OUT}.json','w'),ensure_ascii=False)
asyncio.run(main())
