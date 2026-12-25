# 対人のホームの背景に置くものの案を、ゲームの3Dの中に置いて撮る
import asyncio,sys,json
sys.path.insert(0,'/home/claude/vs-design/gen')
from cap import CAM,SV,U
from playwright.async_api import async_playwright
O='/home/claude/vs-design/img/'
CAMS={'pcA':(1280,800,[38,11,-6, 0,1.2,-6, 40,*U]),'phA':(390,844,[62,22,-6, 0,2.5,-6, 69,*U]), # A＝最初に描いた側
 'pc':(1280,800,[-38,11,-6, 0,1.2,-6, 40,*U]),'ph':(390,844,[-62,22,-6, 0,2.5,-6, 69,*U])}
PREP="""async N=>{const d=__dbg,T=d.THREE;const rnd=(s=>()=>{s=(s*16807)%2147483647;return s/2147483647})(77);window.R=rnd;
 const ids=[];for(const n of N){const i=CARDS.findIndex(c=>c[1]===n);if(i>=0)ids.push(i)}while(ids.length<46){const i=rnd()*1111|0;if(!ids.includes(i))ids.push(i)}
 const cs=ids.map(i=>{const c=cardCanvas(i,true,500);c.style.cssText='position:fixed;left:-9999px';document.body.appendChild(c);return c});await new Promise(r=>setTimeout(r,2500));
 window.TX=cs.map(c=>{const t=new T.CanvasTexture(c);t.anisotropy=8;if('colorSpace' in t&&d.B.cHand[0].mesh.userData.back.material.map.colorSpace)t.colorSpace=d.B.cHand[0].mesh.userData.back.material.map.colorSpace;else if(d.B.cHand[0].mesh.userData.back.material.map.encoding)t.encoding=d.B.cHand[0].mesh.userData.back.material.map.encoding;return t});
 window.BK=d.B.cHand[0].mesh.userData.back.material;window.MT=TX.map(t=>new T.MeshStandardMaterial({map:t,emissiveMap:t,emissive:0x1C1C1C,roughness:.92}));
 window.CG=d.B.cHand[0].mesh.userData.back.geometry;
 d.renderer.localClippingEnabled=true;window.bigCard=(k,h,dim,clip)=>{const g=new T.Group(),s=h/.88;const m=new T.MeshBasicMaterial({map:TX[k%TX.length],color:new T.Color(dim,dim,dim),clippingPlanes:clip?[new T.Plane(new T.Vector3(0,1,0),11.2)]:[]});const f=new T.Mesh(CG,m),b=new T.Mesh(CG,BK);b.rotation.y=Math.PI;b.position.z=-.02;if(clip)b.visible=false;g.add(f,b);g.scale.set(s,s,s);return g};
 window.setProp=n=>{if(window.PG)d.scene.remove(PG);window.PG=new T.Group();const add=o=>PG.add(o);window.PROP[n](T,add,d);d.scene.add(PG)};window.PROP={}}"""
PROPS="""()=>{const F=-7.2,G=-11.2;
 PROP.stand=(T,add,d)=>{ // 大きなカードの看板が立ち並ぶ
  const L=[[26,-34,15,.2],[29,-20.5,18,.1],[31,-6,20.5,0],[29,8.500,18,-.1],[26,22,15,-.2],[50,-47,23,.2],[54,-29,25,.1],[54,17,25,-.1],[50,35,23,-.2]];
  L.forEach(([x,z,h,a],k)=>{const c=bigCard(k,h,x>40?.8:.95);c.rotation.order='YXZ';c.rotation.y=-Math.PI/2+a;c.rotation.x=-.08;c.position.set(x,G+h/2+.1,z);add(c)})};
 PROP.wall=(T,add,d)=>{ // タイトルと同じ、カードの壁
  const bg=new T.Mesh(new T.PlaneGeometry(400,160),new T.MeshBasicMaterial({color:0x14151A,clippingPlanes:[new T.Plane(new T.Vector3(0,1,0),11.2)]}));bg.rotation.y=-Math.PI/2;bg.position.set(25,20,-6);add(bg);
  const g=new T.Group();const h=12.5,w=h*.63/.88,gp=1.25;let k=0;for(let i=-9;i<=9;i++)for(let j=-5;j<=6;j++){const c=bigCard((k*7+3)%46,h,.66,true);k++;c.position.set(i*(w+gp),j*(h+gp)+(i&1?6:0),0);g.add(c)}
  g.rotation.order='YXZ';g.rotation.y=-Math.PI/2;g.rotation.z=.2;g.position.set(24,6,-6);add(g)};
 PROP.heap=(T,add,d)=>{ // カードの山
  const pk=[[13,-24,8,7.5],[15,-9,10.5,9],[14,6,9,8],[16,19,7,7],[-7,-31,3.4,5],[-7,21,3,5],[12,-38,6,7]];
  const H=(x,z)=>pk.reduce((s,[a,b,h,r])=>s+h*Math.exp(-((x-a)**2+(z-b)**2)/(r*r)*1.6),0);const n=9000,S=2.1,by={};
  const o=new T.Object3D(),nm=new T.Vector3(),q=new T.Quaternion(),q2=new T.Quaternion(),z1=new T.Vector3(0,0,1);
  for(let i=0;i<n;i++){let x,z,h,t=0;do{x=-19+R()*39;z=-50+R()*80;h=H(x,z);t++}while(t<60&&(h<.35&&R()>(x<-10?.02:.06)||Math.abs(x)<8.5&&z>-23.5&&z<11.5));if(Math.abs(x)<8.5&&z>-23.5&&z<11.5)continue;
   const e=.3,dx=(H(x+e,z)-H(x-e,z))/(2*e),dz=(H(x,z+e)-H(x,z-e))/(2*e);nm.set(-dx,1,-dz).normalize();const tl=h>.5?.75:.12;nm.x+=(R()-.5)*tl;nm.z+=(R()-.5)*tl;nm.normalize();if(R()<.2)nm.negate();
   q.setFromUnitVectors(z1,nm);q2.setFromAxisAngle(z1,R()*6.283);o.quaternion.copy(q).multiply(q2);o.position.set(x,F+.2+h+R()*.12,z);o.scale.set(S,S,S);o.updateMatrix();const k=R()*46|0;(by[k]=by[k]||[]).push(o.matrix.clone())}
  for(const k in by){const l=by[k];for(const [m,ry] of [[MT[k],0],[BK,Math.PI]]){const im=new T.InstancedMesh(CG,m,l.length),r=new T.Matrix4().makeRotationY(ry);l.forEach((a,i)=>im.setMatrixAt(i,a.clone().multiply(r)));im.castShadow=im.receiveShadow=true;im.frustumCulled=false;add(im)}}
 };
 PROP.monitor=(T,add0,d)=>{const add=o=>{o.position.y+=4;PG2.add(o)};if(window.PG2)d.hall.remove(PG2);window.PG2=new T.Group();d.hall.add(PG2); // 床の側（hall）に入れて、ほかの背景と同じだけぼかす。 キャスター付きの可動モニター（机の向こう側。最初に描いた側から見る）
  const X=-30,Z=-6,F0=-11.2,SW=19,SH=SW*9/16,Y0=-2.4,dk=new T.MeshStandardMaterial({color:0x2A2E35,roughness:.45,metalness:.3}),bz=new T.MeshStandardMaterial({color:0x101114,roughness:.4}),rb=new T.MeshStandardMaterial({color:0x0E0F11,roughness:.9}),mt=new T.MeshStandardMaterial({color:0xB9BDC3,roughness:.35,metalness:.6});
  const g=new T.Group();g.position.set(X,0,Z);g.rotation.y=Math.PI/2; // 手前（+z）を向く形で作り、机の側へ向ける
  const box=(w,h,dp,x,y,z,m)=>{const b=new T.Mesh(new T.BoxGeometry(w,h,dp),m);b.position.set(x,y,z);b.castShadow=b.receiveShadow=true;g.add(b);return b};
  box(SW+.5,SH+.5,.7,0,Y0+SH/2,0,bz);
  const cv=document.createElement('canvas');cv.width=2048;cv.height=1152;const x=cv.getContext('2d'),JPF='"Noto Sans JP",sans-serif';x.fillStyle='#FFFFFF';x.fillRect(0,0,2048,1152);x.textBaseline='alphabetic';x.textAlign='center';
  const fit=(t,w,W)=>{x.font=`${w} 100px ${JPF}`;return Math.floor(100*W/x.measureText(t).width)};
  const A='強そうなカードを',B='あてろ！',a=fit(A,900,1800);x.font=`900 ${a}px ${JPF}`;x.fillStyle='#1B1B1F';x.fillText(A,1024,576-a*.32);x.fillText(B,1024,576+a*1.08);window.MONF=[a,x.font];
  const t=new T.CanvasTexture(cv);t.anisotropy=8;const r0=TX[0];if('colorSpace' in r0)t.colorSpace=r0.colorSpace;if('encoding' in r0)t.encoding=r0.encoding;
  const sc=new T.Mesh(new T.PlaneGeometry(SW,SH),new T.MeshBasicMaterial({map:t}));sc.position.set(0,Y0+SH/2,.36);g.add(sc);
  for(const s of [-1,1]){const px=s*2.7;box(.8,Y0+SH*.7-F0-1,.8,px,(Y0+SH*.7+F0+1)/2,-.9,dk);box(.95,.7,7.4,px*1.7,F0+1.15,-.4,dk);
   for(const z of [-3.6,2.8]){const w=new T.Mesh(new T.CylinderGeometry(.5,.5,.4,20),rb);w.rotation.z=Math.PI/2;w.position.set(px*1.7,F0+.5,z);w.castShadow=true;g.add(w);const h=new T.Mesh(new T.CylinderGeometry(.22,.22,.5,12),mt);h.position.set(px*1.7,F0+.9,z);g.add(h)}}
  box(2.7*1.7*2,.7,.95,0,F0+1.15,-.9,dk);box(6,.5,.6,0,Y0-1.2,-.9,dk);add(g);
  // 床の影（影の計算の範囲の外なので、光の向きに合わせて板で描く）
  let sun=null;d.scene.traverse(o=>{if(o.isDirectionalLight&&o.castShadow&&!sun)sun=o});const L=sun.target.position.clone().sub(sun.position).normalize();window.SUN=L.toArray();
  const pj=(px,py,pz)=>{const k=(F0-py)/L.y;return [px+L.x*k,pz+L.z*k]};const sh=(pts,o)=>{const sp=new T.Shape(pts.map(([a,b])=>new T.Vector2(a,-b)));const m=new T.Mesh(new T.ShapeGeometry(sp),new T.MeshBasicMaterial({color:0x2A2116,transparent:true,opacity:o,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.y=F0+.04;m.renderOrder=-1;add(m)};
  const w=SW/2+.35,y1=Y0-.3,y2=Y0+SH+.35;sh([pj(X,y1,Z-w),pj(X,y1,Z+w),pj(X,y2,Z+w),pj(X,y2,Z-w)],.34);
  for(const s of [-1,1]){const zz=Z-s*2.7;sh([pj(X-.9,F0+1,zz-.4),pj(X-.9,F0+1,zz+.4),pj(X-.9,y1,zz+.4),pj(X-.9,y1,zz-.4)],.34);const zf=Z-s*2.7*1.7;sh([pj(X-4,F0+.8,zf-.6),pj(X-4,F0+.8,zf+.6),pj(X+3.4,F0+.8,zf+.6),pj(X+3.4,F0+.8,zf-.6)],.34)}
 };
 PROP.crowd=(T,add,d)=>{ // 順番待ちの相手たち（椅子と、手札を持つ手袋だけ）
  const O=d.chair.position.clone(),S=new T.Group();const put=m=>{const c=m.clone();c.visible=true;c.traverse(o=>{o.visible=true});c.position.sub(O);S.add(c)};put(d.chair);GL0.forEach(put);HD0.forEach(put);S.children[0].rotation.set(0,0,0);[1,2].forEach(k=>{S.children[k].material=new T.MeshStandardMaterial({color:0xF4F2EC,roughness:.8,emissive:0x4A4945})});
  [[14.5,6,7.4,0],[21.5,7,7.4,1.6],[28.500,8,7.4,3.2]].forEach(([x,n,w,y],r)=>{for(let i=0;i<n;i++){const g=S.clone();g.rotation.y=-Math.PI/2+(R()-.5)*.24;g.position.set(x,O.y+y,-6+(i-(n-1)/2)*w);add(g)}
   if(r){const b=new T.Mesh(new T.BoxGeometry(7,y+.01,n*w+2),new T.MeshStandardMaterial({color:0x8E1018,roughness:1}));b.position.set(x,F+y/2,-6);b.receiveShadow=true;add(b)}});
 };
}"""
async def main(names,sizes):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--allow-file-access-from-files'])
        cx=await b.new_context(viewport={'width':1280,'height':800},device_scale_factor=1.5); pg=await cx.new_page(); pg.on('pageerror',lambda e: print('ERR',str(e)[:200]))
        await pg.add_init_script("localStorage.setItem('tcg-rarity-battle-v1',%s)"%json.dumps(SV))
        async def route(r):
            if 'three.min.js' in r.request.url: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            else: await r.continue_()
        await pg.route('**/*',route); await pg.goto('file:///tmp/vsb/index.html'); await pg.wait_for_selector('#title:not(.hide)',timeout=60000); await pg.evaluate("document.querySelector('#bCont').click()"); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.evaluate("(()=>{const S=__dbg.S,r=()=>{const a=[...Array(1111).keys()];for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,100)};const d=r();d.forEach(addOwned);S.deck=d;S.cpu.deck=r();void startMatch()})()"); await pg.wait_for_selector('#guide:not(.hide)',timeout=120000)
        await pg.add_style_tag(content='#hud,#lToast,#lStock{display:none!important}')
        await pg.evaluate(PREP,['発売中止','大吉','神戸大学','激レア','卵かけご飯','トレンド1位','ヘビーレイン','賢者の石','ミリオン']); await pg.evaluate(PROPS); await pg.evaluate("async()=>{const t='強そうなカードをあてろ！';if(typeof fontsFor==='function')await fontsFor(t);await Promise.all([document.fonts.load('900 100px \"Noto Sans JP\"',t),document.fonts.load('700 100px \"Noto Sans JP\"',t)]);console.log(document.fonts.check('900 100px \"Noto Sans JP\"',t))}"); print(await pg.evaluate("()=>{const d=__dbg;const f=m=>{m.updateWorldMatrix(true,false);const c=m.clone();m.matrixWorld.decompose(c.position,c.quaternion,c.scale);return c};window.GL0=d.gl.map(f);window.HD0=d.B.cHand.map(e=>f(e.mesh));return JSON.stringify([d.chair.position,d.chair.rotation.y,...GL0.map(c=>c.position),...HD0.map(c=>c.position)].map(v=>v.toArray?v.toArray().map(x=>+x.toFixed(1)):v))}"))
        hide="()=>{if(!window.HI)window.HI=setInterval(()=>{const B=__dbg.B;[...B.cHand,...B.pHand,B.cField].forEach(e=>{if(e)e.mesh.visible=false})},15);const d=__dbg;d.setBlur(1);d.plate.visible=false;d.gl.forEach(g=>g.visible=false);[...d.B.cHand,...d.B.pHand,d.B.cField].forEach(e=>{if(e)e.mesh.visible=false});if(!window.CH2){const c=window.CH2=d.chair.clone();c.position.set(-d.chair.position.x,d.chair.position.y,-12-d.chair.position.z);c.rotation.y=d.chair.rotation.y+Math.PI;d.scene.add(c)}}"
        for n in names:
            await pg.evaluate("n=>setProp(n)",n)
            for s in sizes:
                W,H,cam=CAMS[s]; await pg.set_viewport_size({'width':W,'height':H}); await pg.wait_for_timeout(600); await pg.evaluate(CAM,cam); await pg.evaluate(hide); await pg.wait_for_timeout(2500); await pg.evaluate(CAM,cam); await pg.evaluate(hide); await pg.wait_for_timeout(500)
                await pg.screenshot(path=O+f'bg_{n}_{s}.jpg',type='jpeg',quality=86,timeout=120000); print(n,s,flush=True)
        await b.close()
a=sys.argv[1:]; sz=[x for x in a if x in CAMS] or list(CAMS); asyncio.run(main([x for x in a if x not in CAMS],sz))
