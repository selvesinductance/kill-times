# 対人モードの背景を、ゲームの3Dから撮る（撮影用の複製 /tmp/vsb/index.html を使う）
import asyncio,sys,json
from playwright.async_api import async_playwright
O='/home/claude/vs-design/img/'; SV=open('/tmp/lobby_save.json').read()
CAM="""([px,py,pz,lx,ly,lz,fov,ux,uy,uz])=>{const d=__dbg,T=d.THREE,p=new T.Vector3(px,py,pz),m=new T.Matrix4().lookAt(p,new T.Vector3(lx,ly,lz),new T.Vector3(ux,uy,uz)),q=new T.Quaternion().setFromRotationMatrix(m);for(const c of [d.cam]){c.pos.copy(p);c.tPos.copy(p);c.quat.copy(q);c.tQuat.copy(q);c.fov=c.tFov=fov;c.tLook=null}}"""
async def main(which):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files'])
        for n,W,H,cam,hide in SHOTS:
            if which and n not in which: continue
            cx=await b.new_context(viewport={'width':W,'height':H},device_scale_factor=1.5); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e: er.append(str(e)[:200]))
            await pg.add_init_script("localStorage.setItem('tcg-rarity-battle-v1',%s)"%json.dumps(SV))
            async def route(r):
                if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
                else: await r.continue_()
            await pg.route('**/*',route); await pg.goto('file:///tmp/vsb/index.html'); await pg.wait_for_selector('#title:not(.hide)',timeout=60000); await pg.evaluate("document.querySelector('#bCont').click()"); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.evaluate("(()=>{const S=__dbg.S,r=()=>{const a=[...Array(1111).keys()];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,100)};const d=r();d.forEach(addOwned);S.deck=d;S.cpu.deck=r();void startMatch()})()"); await pg.wait_for_selector('#guide:not(.hide)',timeout=120000)
            await pg.add_style_tag(content='#hud,#lToast,#lStock{display:none!important}'); await pg.evaluate("h=>{const d=__dbg;if(h.includes('plate'))d.plate.visible=false;if(h.includes('gl'))d.gl.forEach(g=>g.visible=false);if(h.includes('ch'))d.B.cHand.forEach(e=>e.mesh.visible=false);if(d.chair){const c=d.chair.clone();c.position.set(-d.chair.position.x,d.chair.position.y,-12-d.chair.position.z);c.rotation.y=d.chair.rotation.y+Math.PI;d.scene.add(c);if(h.includes('chair'))d.chair.visible=false;if(h.includes('chair2'))c.visible=false}d.B.pHand.forEach(e=>e.mesh.visible=false);}",hide)
            await pg.evaluate(CAM,cam); await pg.wait_for_timeout(2500)
            if n in('p1','p2'): await pg.wait_for_function('__dbg.B.cField',timeout=60000); await pg.wait_for_timeout(1800)
            await pg.evaluate("h=>{const d=__dbg;d.setBlur(1);if(d.B.cField)d.B.cField.mesh.visible=false;if(h.includes('flip')){const T=d.THREE,q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),Math.PI);[...d.gl,...d.B.cHand.map(e=>e.mesh)].forEach(o=>{o.position.set(-o.position.x,o.position.y,-12-o.position.z);o.quaternion.premultiply(q)})}}",hide); await pg.wait_for_timeout(60); await pg.screenshot(path=O+n+'.jpg',type='jpeg',quality=86); print(n,er,flush=True); await cx.close()
        await b.close()
U=[0,1,0]
SHOTS=[
 ('side_pc',1280,800,[38,11,-6, 0,1.2,-6, 40,*U],['plate','gl','ch']),
 ('side_ph',390,844,[62,22,-6, 0,2.5,-6, 69,*U],['plate','gl','ch']),
 ('sideb_pc',1280,800,[-38,11,-6, 0,1.2,-6, 40,*U],['plate','gl','ch']), # 反対側から（ユーザーの指定）
 ('sideb_ph',390,844,[-62,22,-6, 0,2.5,-6, 69,*U],['plate','gl','ch']),
 ('p1',640,800,[0,4.8,7.5, 0,-.5,-9, 62,*U],['plate','chair2']),
 ('p2',640,800,[0,4.8,-19.5, 0,-.5,-3, 62,*U],['plate','flip','chair']),
 ('top_ph',390,844,[0,30,-6, 0,0,-6, 45,0,0,-1],['plate','gl','ch']),
 ('top_pc',1280,800,[0,9,-6, 0,0,-6, 45,-1,0,0],['plate','gl','ch']),
 ('topz_ph',390,844,[0,11,-6, 0,0,-6, 45,0,0,-1],['plate','gl','ch']),
]
if __name__=='__main__': asyncio.run(main(sys.argv[1:]))
