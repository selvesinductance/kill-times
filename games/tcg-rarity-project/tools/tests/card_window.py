# カードのくわしい説明の窓と、順位の記録（v3.26）
import asyncio,sys,json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ',n,x,flush=True)
OVER="""()=>{const b=document.querySelector('#mBox'),r=b.getBoundingClientRect();const o=[...b.querySelectorAll('*')].filter(e=>{const x=e.getBoundingClientRect();return x.width&&(x.right>r.right-12||x.left<r.left+12||(e.tagName==='B'||e.tagName==='SPAN')&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')}).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,12));const q=s=>document.querySelector('#mBox '+s)?.getBoundingClientRect();const a=q('.ln b'),t=q('.tk'),f=q('.fl'),br=q('.bar'),fi=q('.bar .f'),k=q('.kdH .k');return {over:o,h:Math.round(r.height),scroll:b.scrollHeight>b.clientHeight+1,tick:t?Math.abs(t.left-fi.right)<2.5:null,gap:t?Math.round(t.left-a.right):null,flR:Math.round(r.right-f.right),kgap:Math.round(br.left-k.right)}}"""
async def main():
    sv=json.load(open('/tmp/lobby_save.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,t,th in ((1280,800,'pc','light'),(1280,800,'pcd','dark'),(1000,560,'low','light'),(390,844,'ph','light'),(390,844,'phd','dark'),(320,568,'phx','light'),(844,390,'land','light')):
            s=json.loads(json.dumps(sv)); s['settings']['theme']=th
            pg,e=await newpage(b,W,H,json.dumps(s)); E=pg.evaluate; await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); sh=lambda k: pg.screenshot(path=f'/tmp/survey/kd_{t}_{k}.png')
            ck(t+' 前のセーブでも2点から始まる', await E("__dbg.RH.m.join()")=='0,1')
            await E("go('deck')"); await pg.wait_for_timeout(300); await E("(()=>{__dbg.S.heat[213]=61;showCard(213)})()"); await pg.wait_for_timeout(400); await sh('2'); o=await E(OVER); ck(t+' 2戦ぶん・はみ出しなし・印の位置', not o['over'] and o['tick'] and o['gap']>8 and o['flR']>=12 and o['kgap']>=0, o)
            tx=(await pg.inner_text('#mBox')).replace('\n',' '); ck(t+' 中身', all(k in tx for k in ('発売中止','限定系','順位','56位','過熱度 61','カードの価値 9,290','最低 43','手に入れた —','場に出した 1回','そのうち勝った 1回','最初期','第1戦後','閉じる')), tx)
            await pg.click('#cvX'); await pg.wait_for_timeout(100)
            await E("(async()=>{for(let i=0;i<120;i++)await __dbg.sim(Math.random()<.5?'p':'c')})()"); await E("go('deck')"); await pg.wait_for_timeout(400)
            ck(t+' 121戦ぶん貯まる', await E("__dbg.RH.m.length+','+__dbg.RH.m[__dbg.RH.m.length-1]")=='122,121')
            # いちばん動いたカード／順位が低いカード／持っていないカード／最低0／過熱
            await E("showCard(479)"); await pg.wait_for_timeout(300); await sh('121'); o=await E(OVER); ck(t+' 121戦ぶん', not o['over'] and o['tick'] is not False, o); await E("closeModal()")
            lowid=await E("(()=>{const S=__dbg.S;let k=0;S.v.forEach((v,i)=>{if(v<S.v[k])k=i});return k})()"); await E(f"showCard({lowid})"); await pg.wait_for_timeout(250); await sh('low'); o=await E(OVER); tx=(await pg.inner_text('#mBox')).replace('\n',' '); ck(t+' 最低0：線を出さない・持っていないカード', o['tick'] is None and '最低 0' in tx and 'まだ' in tx and await E("!document.querySelector('#cvD')") and not o['over'], tx[:90]); await E("closeModal()")
            top=await E("(()=>{const S=__dbg.S;let k=0;S.v.forEach((v,i)=>{if(v>S.v[k])k=i});S.heat[k]=93;return k})()"); await E(f"showCard({top})"); await pg.wait_for_timeout(250); await sh('hot'); o=await E(OVER); ck(t+' いちばん上・過熱', not o['over'] and o['tick'] and await E("!!document.querySelector('#mBox .bar .hot')"), o); await E("closeModal()")
            await E("(()=>{const S=__dbg.S;S.halt[213]=3;showCard(213)})()"); await pg.wait_for_timeout(250); await sh('halt'); o=await E(OVER); ck(t+' 取引停止中', not o['over'] and '取引停止中' in (await pg.inner_text('#mBox')).replace('\n',''), o['over']); await E("(closeModal(),delete __dbg.S.halt[213])")
            long=await E("(()=>{let k=0;CARDS.forEach((c,i)=>{if(c[1].length>CARDS[k][1].length)k=i});addOwned(k);return k})()"); await E(f"showCard({long})"); await pg.wait_for_timeout(250); await sh('long'); o=await E(OVER); ck(t+' いちばん長い名前', not o['over'], (o, await pg.inner_text('#mBox h3')))
            r=await E("(async()=>{const S=__dbg.S,o=[];S.rev=3;for(let i=0;i<2;i++){await __dbg.sim('c');o.push([S.match,S.rev,__dbg.RH.v.includes(S.match)])}S.rev=0;await __dbg.sim('c');o.push([S.match,S.rev,__dbg.RH.v.includes(S.match)]);return o})()"); ck(t+' 逆転の間に印', all((x[1]>0)==x[2] for x in r), r); await E("go('deck')"); await E("showCard(%d)"%long); await pg.wait_for_timeout(250); await sh('long')
            n0=await E("__dbg.S.deck.length"); lab=await pg.inner_text('#cvD'); await pg.click('#cvD'); await pg.wait_for_timeout(150); ck(t+' デッキに入れる→外す', '入れる' in lab and await E("__dbg.S.deck.length")==n0+1 and '外す' in await pg.inner_text('#cvD') and await E("document.querySelector('#cvHost').classList.contains('sel')")); await pg.click('#cvD'); ck(t+' 外せる', await E("__dbg.S.deck.length")==n0); await pg.mouse.click(4,4); await pg.wait_for_timeout(100); ck(t+' 外側を押すと閉じる', await E("document.querySelector('#modal').classList.contains('hide')"))
            if t=='pc':
                await E("save()"); r0=await E("[__dbg.RH.id,__dbg.RH.m.length,__dbg.RH.r[50]]"); ck('読み直しても残る', await E('load()') and r0==await E("[__dbg.RH.id,__dbg.RH.m.length,__dbg.RH.r[50]]"))
                ck('記録の順位が合っている', await E("(()=>{const S=__dbg.S,by=S.v.map((_,i)=>i).sort((a,b)=>S.v[b]-S.v[a]),r=__dbg.RH.r[__dbg.RH.r.length-1];return by.every((id,k)=>S.halt[id]||S.rev||r.charCodeAt(id)-256===k+1)||'halt/rev '+Object.keys(S.halt).length})()"))
                
                for _ in range(20): await E("(async()=>{for(let i=0;i<50;i++)await __dbg.sim(Math.random()<.5?'p':'c')})()"); await pg.wait_for_timeout(150)
                z=await E("[__dbg.RH.m.length,__dbg.RH.m[0],__dbg.RH.m[__dbg.RH.m.length-1],localStorage['tcg-rarity-battle-v1-rank'].length,localStorage['tcg-rarity-battle-v1'].length]"); ck('1,000回を超えたら間引く', z[0]<=1000 and z[1]==0 and z[2]==1124, z); await E("showCard(479)"); await pg.wait_for_timeout(300); await sh('1121'); await E("closeModal()")
                ok=await E("""()=>{let f='x'.repeat(200000),n=0;try{for(;n<200;n++)localStorage.setItem('fill'+n,f)}catch(e){}  let g='y'.repeat(2000),k=0;try{for(;k<200;k++)localStorage.setItem('fl'+k,g)}catch(e){} __dbg.S.money=777;__dbg.S.pad='z'.repeat(60000);save();delete __dbg.S.pad;const o=JSON.parse(localStorage['tcg-rarity-battle-v1']);const r=[o.money,__dbg.RH.m.length,!!localStorage['tcg-rarity-battle-v1-rank']];Object.keys(localStorage).filter(k=>/^(fill|fl)/.test(k)).forEach(k=>localStorage.removeItem(k));return r}"""); ck('いっぱいでもセーブできる（記録を間引く）', ok[0]==777 and ok[1]<z[0], ok)
                id0=await E("__dbg.RH.id"); await E("freshGame(0,null)"); ck('最初からやり直すと新しく始まる', await E("__dbg.RH.id")!=id0 and await E("__dbg.RH.m.join()")=='0')
            print(t,'errs',e,flush=True); await pg.close()
        await b.close()
asyncio.run(main())
