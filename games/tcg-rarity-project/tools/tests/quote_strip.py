# 右上に引用が付いても、下の帯（相場・順位・価値）の位置が変わらないか（v3.48）。全部のカードで、引用なし・1つ・2つ・3つ・対戦中を比べる
import asyncio,sys,json
from playwright.async_api import async_playwright
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/battle/index.html'; OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/quote_new.png'
JS="""async()=>{const S=__dbg.S,N=__dbg.st.N,keep=[S.mnews,S.intel];S.intel=[];const K=i=>__dbg.card(i)[2]==='@clear';const nw=(n,ids)=>Array.from({length:n},(_,i)=>({text:'最近、名前が聞こえる'+i,src:'街のうわさ',ids}));
 await document.fonts.load('700 18px "Noto Sans JP"','相場位？');await document.fonts.load('700 18px "Space Grotesk"','0123456789');
 const strip=(id,h)=>{const c=document.createElement('canvas');c.width=500;c.height=700;drawCard(c.getContext('2d'),id,{k:2,hidden:h,hue:0});return c.getContext('2d').getImageData(0,612,500,88).data};
 const bad={},q=[];for(const h of [false,true])for(let id=0;id<N;id++){S.mnews=[];const a=strip(id,h);for(const n of (id%40===0||K(id)?[1,2,3]:[1])){S.mnews=nw(n,[id]);if(id===0&&!h)q.push(quotesOf(id).length);const b=strip(id,h);let d=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+3]-b[i+3])>24)d++;if(d>4){const k=(h?'対戦中 ':'')+n;(bad[k]=bad[k]||[]).push(id)}}}
 const pick=[S.deck[0],...[...Array(N).keys()].filter(i=>K(i))].slice(0,3);const host=document.createElement('canvas');host.width=250*2*6+0;host.height=700;const x=host.getContext('2d');x.fillStyle='#6A6A70';x.fillRect(0,0,host.width,700);
 let i=0;for(const id of pick)for(const n of [0,1]){S.mnews=nw(n,[id]);const c=document.createElement('canvas');c.width=500;c.height=700;drawCard(c.getContext('2d'),id,{k:2,hue:0});x.drawImage(c,500*i++,0)}
 [S.mnews,S.intel]=keep;return {q,bad:Object.fromEntries(Object.entries(bad).map(([k,v])=>[k,v.length])),ex:Object.values(bad)[0]?.slice(0,8),img:host.toDataURL()}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1280,'height':800}); err=[]; pg.on('pageerror',lambda e: err.append(str(e)[:200]))
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await pg.route('**/*',route); s=open('/tmp/lobby_save.json').read(); await pg.add_init_script(f"localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(s)})")
        await pg.goto('file://'+F); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled',timeout=60000); await pg.wait_for_timeout(1000); await pg.click('#bCont'); await pg.wait_for_timeout(1500)
        r=await pg.evaluate(JS); import base64; open(OUT,'wb').write(base64.b64decode(r.pop('img').split(',')[1])); print('OK' if not r['bad'] else 'NG','引用で帯がずれたカードの数',r,'エラー',err); await b.close()
asyncio.run(main())
