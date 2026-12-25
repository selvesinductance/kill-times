import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg, errs = await newpage(b, 1280, 900, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)')
        r = await pg.evaluate("""async () => { const S=__dbg.S, snap=JSON.stringify([S.v,S.heat,S.cool,S.deck]), out={};
          const agr=()=>{const L=S.ideal.filter(i=>!(S.halt[i]>0)), R=new Map(__dbg.order().map((x,i)=>[x,i])); let ok=0,t=0; for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){t++; if(R.get(L[i])<R.get(L[j]))ok++;} return ok/t;};
          for (const [name,mk] of [['上位100枚',o=>o.slice(0,100)],['ばらばらの100枚',o=>{const s=new Set();while(s.size<100)s.add(o[Math.floor(Math.random()*o.length)]);return o.filter(x=>s.has(x))}],['持っているカード中心（デッキ＋近く）',o=>{const s=new Set(S.deck);let k=0;while(s.size<100)s.add(o[300+k++]);return o.filter(x=>s.has(x))}]]) {
            const L=[]; for (let t=0;t<24;t++) { const [v,h,c,d]=JSON.parse(snap); for(let i=0;i<1111;i++){S.v[i]=v[i];S.heat[i]=h[i];S.cool[i]=c[i];} S.deck=d.slice(); S.halt={}; S.rev=0; await __dbg.sim('x'); S.ideal=mk(__dbg.order().filter(i=>i<1111)); const row=[]; for(let m=0;m<3;m++){ await __dbg.sim(Math.random()<.55?'p':'c'); row.push(agr()); } L.push(row); }
            const avg=i=>(L.reduce((a,r)=>a+r[i],0)/L.length*100).toFixed(1), min=i=>(Math.min(...L.map(r=>r[i]))*100).toFixed(1); out[name]={平均:[0,1,2].map(avg),最低:[0,1,2].map(min),'3回とも95%超':L.filter(r=>r.every(x=>x>.95)).length+'/'+L.length}; } return out; }""")
        for k,v in r.items(): print(k, v)
        print(errs); await b.close()
asyncio.run(main())
