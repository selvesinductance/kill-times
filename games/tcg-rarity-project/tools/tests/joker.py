# ジョーカー（v3.52）：パックのダブり → かけら → ジョーカー、リピートミッションの報酬、図鑑でもらう、リセットで残る。引数：pc ph sm land
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
SZ={'pc':(1280,800,0),'ph':(390,844,1),'sm':(320,568,0),'land':(844,390,0)}
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
OVER="s=>[...document.querySelectorAll(s+' *')].filter(e=>!e.closest('.pgl,.tip')&&e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.right>innerWidth+1}).map(e=>e.className||e.tagName).slice(0,5)"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for k in (sys.argv[1:] or ['pc','ph']):
            w,h,dk=SZ[k]; pg,errs=await newpage(b,w,h,open('/tmp/lobby_save.json').read()); E=pg.evaluate
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1500); C="[__dbg.S.shard,__dbg.S.joker]"
            ok(k+' 前のセーブは0から',await E(C)==[0,0])
            if dk: await E("(()=>{__dbg.S.settings.theme='dark';document.querySelector('#lobby').classList.add('dark');document.body.classList.add('dk')})()")
            async def pack(n): # n枚がダブるパックを開ける
                await E("go('shop')"); await E("__dbg.S.gpack=1;renderLobby()"); await pg.wait_for_timeout(700)
                await pg.evaluate("""n=>{const S=__dbg.S,N=__dbg.st.N,un=[...Array(N).keys()].filter(i=>!S.ownedSet.has(i)),q=[...Array(10).keys()].map(i=>((i<n?S.owned[i%S.owned.length]:un[i*7])+.5)/N),m=Math.random;let j=0;Math.random=()=>j<q.length?q[j++]:m();document.querySelector('[data-pack]').click();Math.random=m}""",n)
                await pg.wait_for_timeout(800); await pg.click('#pkBtnOpen'); await pg.wait_for_selector('#pkGrid:not(.hide)',timeout=15000); await pg.click('#pkAll'); await pg.wait_for_timeout(1300)
            await pack(7); ok(k+' 7枚ダブり → かけら7',await E(C)==[7,0],await E(C)); t=await pg.inner_text('#pkSum'); ok(k+' まとめの文','かけら7つ' in t,repr(t)); ok(k+' はみ出さない',not (o:=await E(OVER,'#pack')),o); await pg.screenshot(path=f'/tmp/jk_{k}_pack.png'); await pg.click('#pkClose'); await pg.wait_for_timeout(500)
            ok(k+' 市場のパックの枠に数が出る',(await pg.inner_text('[aria-label="パック"] .jk')).split()==['7','/','10','0'],await pg.inner_text('[aria-label="パック"] .jk'))
            await pack(6); ok(k+' 13個めで、ジョーカー1枚とかけら3',await E(C)==[3,1],await E(C)); await pg.click('#pkClose'); ts=[]
            for _ in range(60):
                x=await pg.inner_text('#lToast'); 
                if x not in ts: ts.append(x)
                if any('かけらがそろって' in y for y in ts): break
                await pg.wait_for_timeout(250)
            ok(k+' ジョーカーのお知らせ',any('かけらがそろって、1枚' in y for y in ts),ts); await E("document.querySelector('[data-pack]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/jk_{k}_shop.png')
            # 市場の5枚のジョーカー
            await E("(()=>{const S=__dbg.S;S.shop=[S.shop[0],-1,...S.shop.slice(2,5)];S.bought=[];S.money=1019999;renderLobby()})()"); await pg.wait_for_timeout(300); await E("document.querySelector('[data-buy=\"-1\"]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/jk_{k}_five.png'); ok(k+' 市場のはみ出し',not (o:=await E(OVER,'#lMain')),o)
            await pg.click('[data-buy="-1"]'); await pg.wait_for_timeout(300); ok(k+' 20,000で買える',await E(C)==[3,2] and await E("__dbg.S.money")==999999 and not await pg.is_visible('[data-buy="-1"]'),await E(C)); await E("(()=>{__dbg.S.bought=[];__dbg.S.money=19999;renderLobby()})()"); ok(k+' お金が足りないと押せない',await pg.is_disabled('[data-buy="-1"]')); await E("(()=>{__dbg.S.joker=1;__dbg.S.money=1000000;rotIdx=2})()") if False else await E("(()=>{__dbg.S.joker=1;__dbg.S.money=1000000})()")
            await E("go('home')"); await pg.wait_for_timeout(300); await pg.click('[data-rot="2"]'); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/jk_{k}_home.png'); ok(k+' ホームの市場の5枚にも出る',await E("!!document.querySelector('.rot .jkc svg')"))
            # リピート
            await E("(()=>{__dbg.S.rep.r1.r=2;__dbg.S.rep.r1.nt=2;logSub='x'})()"); await E("go('home')"); await pg.click('[data-tab=log]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-logsub=ach]'); await pg.wait_for_timeout(400)
            m0=await E("__dbg.S.money"); rt=await pg.inner_text('[data-rep=r1] .achw'); await E("document.querySelector('[data-rep=r1]').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/jk_{k}_rep.png'); ok(k+' リピートのはみ出し',not (o:=await E(OVER,'#lMain')),o)
            await pg.click('[data-claim=r1]'); await pg.wait_for_timeout(400); ok(k+' リピートはジョーカー（お金は増えない）',rt=='2枚' and await E("!!document.querySelector('[data-rep=r1] .jkw svg')") and await E(C)==[3,3] and await E("__dbg.S.money")==m0,rt,await E(C)); ok(k+' 　次は1枚',await pg.inner_text('[data-rep=r1] .achw')=='1枚')
            # 図鑑
            await pg.click('[data-tab=deck]:visible'); await pg.wait_for_timeout(300); await pg.click('[data-dksub=dex]'); await pg.wait_for_timeout(500); await pg.screenshot(path=f'/tmp/jk_{k}_dex.png'); n0=await E("[__dbg.S.owned.length,__dbg.S.dex.length,__dbg.S.rep.r2.n]"); ok(k+' 図鑑のはみ出し',not (o:=await E(OVER,'#lMain')),o)
            id_=await pg.get_attribute('[data-jk]','data-jk'); await pg.click(f'[data-jk="{id_}"]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/jk_{k}_ask.png'); await pg.click('#cNo'); ok(k+' やめると減らない',await E(C)==[3,3])
            await pg.click(f'[data-jk="{id_}"]'); await pg.click('#cYes'); await pg.wait_for_timeout(700); n1=await E("[__dbg.S.owned.length,__dbg.S.dex.length,__dbg.S.rep.r2.n]"); ok(k+' もらえる',await E(C)==[3,2] and n1==[x+1 for x in n0] and await E(f"__dbg.S.ownedSet.has({id_})"),n0,n1); await pg.screenshot(path=f'/tmp/jk_{k}_got.png'); ok(k+' もらったカードの窓が開く',await pg.is_visible('#cvD')); await pg.click('#cvX')
            sv=await E("(()=>{const o=JSON.parse(localStorage.getItem('tcg-rarity-battle-v1'));return [o.shard,o.joker,o.owned.length]})()"); ok(k+' セーブされる',sv==[3,2,n1[0]],sv)
            # 図鑑にはあるが今は持っていないカード
            kid=await E("(()=>{const S=__dbg.S,id=S.owned.find(i=>!S.deck.includes(i));S.owned=S.owned.filter(x=>x!==id);S.ownedSet.delete(id);renderLobby();return id})()"); await pg.click(f'.zc[data-card="{kid}"]'); await pg.wait_for_timeout(500); ok(k+' 窓に「ジョーカーでもらう」',await pg.is_visible('#cvJ')); await pg.screenshot(path=f'/tmp/jk_{k}_known.png'); await pg.click('#cvJ'); await pg.wait_for_timeout(200); await pg.click('#cYes'); await pg.wait_for_timeout(500); ok(k+' 　もらえる',await E(C)==[3,1] and await E(f"__dbg.S.ownedSet.has({kid})")); await pg.click('#cvX')
            await E("__dbg.S.joker=0;renderLobby()"); await pg.click('[data-jk]'); await pg.wait_for_timeout(200); ok(k+' 0枚のときは窓を出さない',not await pg.is_visible('#modal'),await pg.inner_text('#lToast'))
            await E("__dbg.S.joker=4"); await pg.wait_for_timeout(200); await E("go('settings')"); await pg.wait_for_timeout(300); await pg.click('[data-reset]'); await pg.wait_for_timeout(300); await pg.click('#cYes'); await pg.wait_for_timeout(500); ok(k+' リセットで残る',await E(C)==[3,4],await E(C)); 
            if k=='pc': c=await E("(()=>{let c=0;for(let i=0;i<20000;i++){newInterval();if(__dbg.S.shop.includes(-1))c++}return c})()"); ok('並ぶ確率 5/1112 = 0.45%',50<c<135,c,'/ 20000')
            ok(k+' エラーなし',not errs,errs); await pg.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
