import asyncio, sys
sys.argv=['x']; src=open('/tmp/cap.py',encoding='utf-8').read().split('async def main(which)')[0]; exec(src)
JS="""window.TB=(ph)=>{const x=wallTex.userData.ctx,W=2048,H=1024;window.drawWall0=1;x.fillStyle='#0C0E12';x.fillRect(0,0,W,H);
  const fit=(t,ink,l,w,cy,c)=>{const f=w/ink;const C=x.canvas;C.style.fontFeatureSettings='"palt"';x.font=`900 ${f}px ${JP}`;x.textAlign='left';x.textBaseline='alphabetic';x.fillStyle=c;x.letterSpacing='0px';let m=x.measureText(t),r=(m.actualBoundingBoxRight+m.actualBoundingBoxLeft);const k=w/r;x.save();x.translate((W-w)/2,cy);x.scale(k,k);x.fillText(t,m.actualBoundingBoxLeft,f*.38);x.restore()};
  const w=ph?1840:1800;
  if(ph){fit('トレーディングカードゲーム、',12.04,.18,w,385,'#FFFFFF');fit('でもレアリティが多すぎる',10.91,.02,w,625,'#FFC857')}
  else{fit('トレーディングカードゲーム、',12.04,.18,w,185,'#FFFFFF');fit('でもレアリティが多すぎる',10.91,.02,w,372,'#FFC857')}
  x.fillStyle='rgba(0,0,0,.26)';for(let i=0;i<W;i+=5)x.fillRect(i,0,1.2,H);for(let j=0;j<H;j+=5)x.fillRect(0,j,W,1.2);wallTex.needsUpdate=true}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        save=open('/tmp/lobby_save.json').read()
        for W,H,t in SIZES:
            pg,errs=await page(b,W,H,save); ev=lambda c: pg.evaluate("c=>{const r=__ev(c);return typeof r==='object'?null:r}",c)
            await ev("$('#title').style.display='none'"); await pg.wait_for_timeout(2500); ph=W<500
            print(await ev("JSON.stringify([BOARD_Z,CEIL_Y,FLOOR_Y,camera.far])")); await ev(JS+";TB(%s)"%('true' if ph else 'false'))
            d,fov,y=(236,62,14) if ph else (129,52,40)
            await ev(f"cam.tPos.set(0,{y},BOARD_Z+{d});cam.tFov={fov};cam.tLook=null;cam.tQuat.copy(lookQ(new V3(0,{y},BOARD_Z+{d}),new V3(0,{y},BOARD_Z)))"); await pg.wait_for_timeout(9000)
            print(await ev("JSON.stringify((()=>{const f=(x,y,z)=>{const v=new V3(x,y,z).project(camera);return [Math.round((v.x+1)/2*innerWidth),Math.round((1-v.y)/2*innerHeight)]};return [f(-63,83.5,BOARD_Z),f(63,20.5,BOARD_Z),f(0,10,BOARD_Z),f(-63*(ph=>ph?1840:1800)(innerWidth<500)/2048,52,BOARD_Z),f(63*(innerWidth<500?1840:1800)/2048,52,BOARD_Z)]})())"))
            await pg.screenshot(path=f'{OUT}board_{t}.jpg',type='jpeg',quality=88); print(errs); await pg.close()
        await b.close()
asyncio.run(main())
