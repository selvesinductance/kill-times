import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
import test_lobby
from playwright.async_api import async_playwright
OUT='/home/claude/title-design/img/'
SIZES=[(1280,800,'pc'),(390,844,'ph')]
async def page(b,W,H,save):
    cx=await b.new_context(viewport={'width':W,'height':H}, device_scale_factor=2 if W<500 else 1.5)
    pg=await cx.new_page(); src=open('/home/claude/tools/test_lobby.py',encoding='utf-8').read()
    class B:  # newpage をそのまま使うため
        async def new_page(self,**k): return pg
    ns={}; exec(src.split('async def main')[0].replace('/home/claude/battle/index.html','/tmp/bt/index.html'),ns); return await ns['newpage'](B(),W,H,save)
async def main(which):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        save=open('/tmp/lobby_save.json').read()
        for W,H,t in SIZES:
            pg,errs=await page(b,W,H,save); ev=lambda c: pg.evaluate("c=>{const r=__ev(c);return r instanceof Promise||typeof r==='object'?null:r}",c); shot=lambda n: pg.screenshot(path=f'{OUT}{n}_{t}.jpg',type='jpeg',quality=86)
            await ev("$('#title').style.display='none'"); await pg.wait_for_timeout(2500)
            if 'floor' in which: await shot('floor')
            if 'wall' in which:
                await ev("""window.cardWall=()=>{const d=document.createElement('div');d.id='CW';d.style.cssText='position:fixed;inset:0;z-index:99;overflow:hidden;background:#101014';
                  const ph=innerWidth<500,w=ph?92:132,gap=ph?10:14,rows=ph?11:9,cols=ph?8:15,g=document.createElement('div');g.style.cssText=`position:absolute;left:50%;top:50%;display:grid;grid-template-columns:repeat(${cols},${w}px);gap:${gap}px;transform:translate(-50%,-50%) rotate(-12deg)`;
                  const ids=shuffle(Array.from({length:N},(_,i)=>i)).slice(0,rows*cols);ids.forEach((id,k)=>{const c=cardCanvas(id,true,w);c.style.borderRadius='7px';c.style.marginTop=(Math.floor(k%cols)%2?-w*.7:0)+'px';c.style.marginBottom=(k%cols%2?w*.7:0)+'px';g.appendChild(c)});d.appendChild(g);document.body.appendChild(d)};cardWall()"""); await pg.wait_for_timeout(9000); await shot('wall'); await ev("document.querySelector('#CW').remove()")
            if 'foil' in which:
                await ev("""window.foil=()=>{const c=document.createElement('canvas'),k=devicePixelRatio,W=innerWidth,H=innerHeight,ph=W<500;c.id='FO';c.width=W*k;c.height=H*k;c.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:99';document.body.appendChild(c);const x=c.getContext('2d');x.scale(k,k);
                  let g=x.createLinearGradient(0,0,W,0);[[0,'#767B83'],[.05,'#C4C8CE'],[.16,'#F3F5F7'],[.3,'#B4B9C0'],[.46,'#EEF0F3'],[.62,'#A6ABB3'],[.78,'#F1F3F5'],[.93,'#B2B7BE'],[1,'#7B8088']].forEach(([o,q])=>g.addColorStop(o,q));x.fillStyle=g;x.fillRect(0,0,W,H);
                  x.save();x.globalAlpha=.08;x.translate(W/2,H/2);x.rotate(-.5);for(let i=-140;i<140;i++){x.fillStyle=`hsl(${((i*47)%360+360)%360},90%,60%)`;x.fillRect(i*11,-1400,5,2800)}x.restore();
                  const r=seeded(2027),f=ph?19:24,lh=ph?25:31;x.save();x.translate(W/2,H/2);x.rotate(-.21);x.font=`700 ${f}px ${SG}`;x.textBaseline='middle';const R=Math.hypot(W,H)/2+40;
                  for(let y=-R,n=0;y<R;y+=lh,n++){let q=-R-(n%2?30:0);while(q<R){const cd=CARDS[Math.floor(r()*N)],t=cd[0];x.globalAlpha=.55+r()*.35;x.fillStyle=cd[2][0]==='@'?'#8A8A92':cd[2];x.fillText(t,q,y);q+=x.measureText(t).width+(ph?13:16)}}x.restore();x.globalAlpha=1;
                  const S=ph?34:40;for(const [a,b,e] of [[0,S,S],[H-S,H,H-S]]){x.fillStyle='rgba(40,44,52,.16)';x.fillRect(0,a,W,S);for(let i=1;i<W;i+=4){x.fillStyle='rgba(255,255,255,.4)';x.fillRect(i,a,1.4,S);x.fillStyle='rgba(0,0,0,.1)';x.fillRect(i+1.4,a,1.4,S)}x.fillStyle='rgba(0,0,0,.25)';x.fillRect(0,e-1,W,2);x.fillStyle='rgba(255,255,255,.7)';x.fillRect(0,e+(a?-3:1),W,2)}
                  g=x.createLinearGradient(0,0,W,H*.8);g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.32,'rgba(255,255,255,.3)');g.addColorStop(.46,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,W,H)};foil()"""); await pg.wait_for_timeout(800); await shot('foil'); await ev("document.querySelector('#FO').remove()")
            if 'seat' in which:
                await ev("$('#title').classList.add('hide');$('#title').style.display='';goLobby=1;$('#bCont').click()"); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.evaluate("[...document.querySelectorAll('#lobby button')].find(e=>e.textContent.trim()==='対戦する'&&e.offsetWidth).click()")
                for i in range(60):
                    await pg.wait_for_timeout(1000)
                    if await ev("!!(B&&B.choose)"): break
                await pg.wait_for_timeout(2500); await shot('seat0'); await ev("$('#hud').style.visibility='hidden'"); await pg.add_style_tag(content='#msg,.arrow,#hud,#hud *{visibility:hidden!important}'); await pg.wait_for_timeout(1500); await shot('seat')
            print(t,errs); await pg.close()
        await b.close()
asyncio.run(main(sys.argv[1:]))
