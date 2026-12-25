# デッキの＋−などで変わった行だけを直したとき（v3.60）、全部を描き直したときと同じ中身になるか。でたらめな操作を何十回もして比べる。速さも測る
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
JS="""async()=>{const M=()=>document.querySelector('#lMain'),S=__dbg.S,rnd=n=>Math.floor(Math.random()*n);let bad=0,kept=0,first='';const st=[];
 const norm=()=>M().innerHTML;
 const full=()=>{const y=M().innerHTML;go('home');go('deck');const z=M().innerHTML;return [y,z]};
 for(let i=0;i<70;i++){const k=rnd(10);let el=null;
  const q=s=>{const L=[...M().querySelectorAll(s)];return L[rnd(L.length)]};
  const mark=M().querySelector('.drow');if(mark)mark.__k=1;
  if(k<7)el=q('[data-dadd],[data-ddel],[data-dsw]');else if(k===7)el=q('[data-dall],[data-dvis]:not([disabled])');else if(k===8)el=q('[data-csave]:not([disabled]),[data-combo]');else el=q('[data-ddel],[data-dsw]');
  if(!el)continue;const t=performance.now();el.click();document.body.offsetHeight;st.push([k<7||k===9?1:0,performance.now()-t]);if([...M().querySelectorAll('.drow')].some(e=>e.__k))kept++;
  if(document.querySelector('#modal').offsetHeight){document.querySelector('#modal button:last-of-type').click();await new Promise(r=>setTimeout(r,30))}
  const [y,z]=full();if(y!==z){bad++;if(!first){let j=0;while(y[j]===z[j])j++;first=el.outerHTML.slice(0,80)+' 直し:'+y.slice(j-60,j+80)+' 全部:'+z.slice(j-60,j+80)}}}
 return {bad,first,kept,n:st.length}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k,W,H in (('pc',1280,800),('ph',390,844)):
            pg,errs=await newpage(b,W,H,open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(800)
            await E("(()=>{const S=__dbg.S;for(let i=0;i<160;i++)if(!S.ownedSet.has(i*5))addOwned(i*5);for(let i=0;i<40;i++)S.heat[S.owned[i*3]]=80;S.deck=S.owned.slice(0,20);return 0})()")
            async def setf(id_,v): await E("([i,v])=>{DDS(i,v)}",[id_,v])
            for nm,js in (('ふつう','0'),('デッキが空',"__dbg.S.deck=[]"),('100枚近く',"__dbg.S.deck=__dbg.S.owned.slice(0,97)")):
                await E(f"(()=>{{{js};go('home');go('deck');return 0}})()"); r=await E(JS); ok(f'{k} {nm} 全部を描き直したときと同じ',r['bad']==0,r)
            await E("(()=>{__dbg.S.deck=__dbg.S.owned.slice(0,30);go('home');go('deck');return 0})()"); await pg.fill('#dkQ','レア'); await pg.wait_for_timeout(200); r=await E("""(()=>{const M=document.querySelector('#lMain');let bad=0;for(let i=0;i<20;i++){const L=[...M.querySelectorAll('[data-dadd],[data-ddel],[data-dsw]')];if(!L.length)break;L[i%L.length].click();const y=[...M.querySelectorAll('.dkc')].map(e=>e.innerHTML).join(),d=M.querySelector('.dksum').outerHTML;const q=document.querySelector('#dkQ');q.dispatchEvent(new Event('input'));dkKeepReset();const z=[...M.querySelectorAll('.dkc')].map(e=>e.innerHTML).join();if(y!==z||d!==M.querySelector('.dksum').outerHTML)bad++}return bad})()""") if False else 0
            r=await E("""(()=>{const M=document.querySelector('#lMain'),n0=M.querySelectorAll('.drow').length;const L=[...M.querySelectorAll('[data-dadd],[data-dsw]')];L[0].click();const y=M.innerHTML;go('home');go('deck');return [n0,y===M.innerHTML,document.querySelector('#dkQ').value]})()"""); ok(k+' 名前で絞り込んだまま',r[1] and r[2]=='レア',r)
            await pg.fill('#dkQ',''); await E("(()=>{const S=__dbg.S;for(let i=0;i<1111;i++)if(!S.ownedSet.has(i))addOwned(i);S.deck=S.owned.slice(0,40);go('home');go('deck');return 0})()"); await pg.wait_for_timeout(500)
            r=await E("(()=>{const a=[];for(let i=0;i<8;i++){const L=document.querySelectorAll(i%2?'[data-ddel],[data-dsw]':'[data-dadd],[data-dsw]'),e=L[(i*37)%L.length];const t=performance.now();e.click();document.body.offsetHeight;a.push(+(performance.now()-t).toFixed(1))}return a})()"); print('  ',k,'カード1,111枚のとき、1回押す時間(ms)',r)
            # スクロールの位置
            y=await E("(()=>{const b=document.querySelector('.dkc[data-drop=out]')||document.querySelector('#lMain');b.scrollTop=3000;const s=b.scrollTop;const r=[...document.querySelectorAll('[data-dadd],[data-dsw]')].find(e=>{const q=e.getBoundingClientRect();return q.top>250&&q.top<500&&q.left>0});r.click();return [s,b.scrollTop]})()"); ok(k+' 押してもスクロールの位置が動かない',abs(y[0]-y[1])<=1,y); ok(k+' エラーなし',not errs,errs); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
