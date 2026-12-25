# パック：スマホではカードの下に名前を書く（v3.13）
import asyncio, sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,tag in [(390,844,'ph'),(360,640,'phs'),(320,568,'phx'),(1280,800,'pc')]:
            pg, errs = await newpage(b, W, H, open('/tmp/lobby_save.json').read()); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
            # 長い名前とダブりを混ぜて、出る10枚を決める
            await E("""(()=>{const S=__dbg.S,ix=n=>CARDS.findIndex(c=>c[1]===n),L=['ストロンチウム','ぼくのかんがえたさいきょうのレア','激おこスティックファイナリアリティぷんぷんドリーム','404 Rarity Not Found','見たことあるけど思い出せないレア','ウルトラレア','プリズマティックシークレットレア'].map(ix),d=S.owned.slice(0,2);const Q=[L[0],L[1],d[0],L[2],L[3],L[4],d[1],L[5],L[6],7];
              const o=Math.random;let k=0;S.gpack=1;window.__go=()=>{Math.random=()=>{const e=new Error().stack;return k<Q.length&&/buyPack/.test(e)?(Q[k++]+.5)/1111:o()};buyPack();Math.random=o}})()""")
            await E("go('shop'); __go()"); await pg.wait_for_selector('#pkBtnOpen'); await pg.wait_for_timeout(1500); await E("document.querySelector('#pkBtnOpen').click()"); await pg.wait_for_selector('#pkAll', timeout=30000)
            n=await E("document.querySelectorAll('#pkGrid .dnm').length"); ck(tag+' 名前の数', n==(0 if tag=='pc' else 10), n)
            if tag!='pc': ck('めくる前は名前が見えない', await E("[...document.querySelectorAll('#pkGrid .pk:not(.open) .dnm')].every(e=>+getComputedStyle(e).opacity<.05)"))
            await pg.click('#pkAll'); await pg.wait_for_selector('#pkClose'); await pg.wait_for_timeout(1500)
            if tag!='pc':
                ck('めくると名前が出る', await E("[...document.querySelectorAll('#pkGrid .dnm')].every(e=>+getComputedStyle(e).opacity>.95)")); ck('名前が正しい', await E("PKT=[...document.querySelectorAll('#pkGrid .pk')].every(e=>{const l=e.querySelector('.pkc').getAttribute('aria-label');return !l||l===e.querySelector('.dnm').textContent+'を編成'})"))
                ck('はみ出さない・重ならない', await E("""(()=>{const r=[...document.querySelectorAll('#pkGrid .dnm')].map(e=>{const g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()});return r.every(x=>x.left>=0&&x.right<=innerWidth)&&r.every((x,i)=>i%5===4||x.right<=r[i+1].left+.5)})()"""))
            await pg.screenshot(path=f'/tmp/shots4/pn0_{tag}.png'); g0=await E("Math.round(document.querySelector('#pkGrid').getBoundingClientRect().height)")
            C="(()=>{return [...document.querySelectorAll('#pkGrid .pk')].map(e=>{const s=e.querySelector('.selb');if(!s||!s.offsetWidth)return e.classList.contains('sel')?'札なし':0;const q=s.getBoundingClientRect(),k=e.querySelector('.pkc').getBoundingClientRect();return q.left>=k.left-.5&&q.right<=k.right+.5&&q.bottom<=k.bottom&&q.top>k.top+k.height*.7&&Math.abs(q.left+q.right-k.left-k.right)<2?1:'ずれ '+[q.left,q.right,q.top,q.bottom,k.left,k.right,k.bottom].map(Math.round)})})()"
            await pg.click('#pkGrid .pk.new .pkc'); await pg.wait_for_timeout(300); c=await E(C); ck('1枚だけ編成：その1枚にだけ札', c.count(1)==1 and c.count(0)==9, c); await pg.screenshot(path=f'/tmp/shots4/pn1_{tag}.png'); await pg.click('#pkGrid .pk.new .pkc'); ck('もう一度押すと消えて NEW に戻る', (await E(C)).count(0)==10)
            await pg.click('#pkSelAll'); await pg.wait_for_timeout(400); c=await E(C); ck('全部：札がカードの中の下・まん中に入る', c.count(1)==8 and c.count(0)==2, c); ck('編成しても並びの高さが変わらない', abs(await E("Math.round(document.querySelector('#pkGrid').getBoundingClientRect().height)")-g0)<=1); await pg.screenshot(path=f'/tmp/shots4/pn_{tag}.png'); z=await E("(()=>{const q=document.querySelector('#pack');const r=document.querySelector('#pkClose').getBoundingClientRect();return [q.scrollHeight-q.clientHeight,Math.round(document.querySelector('#pack .ovh').getBoundingClientRect().top),Math.round(r.bottom)]})()"); ck('見出しから「閉じる」まで画面に入る', z[1]>=0 and z[2]<=H, z); print(tag,'errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
