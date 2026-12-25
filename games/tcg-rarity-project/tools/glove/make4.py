import sys
g=open(sys.argv[1],encoding='utf-8').read()
html='''<!doctype html><meta charset=utf-8><body style="margin:0;background:#dde3e8"><canvas id=c width=1000 height=1000></canvas>
<script src="three.min.js"></script><script>
'''+g+'''
const geo=buildGloveGeometry(); window.info=geo.userData;
const r=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true}); r.setSize(1000,1000,false);
const sc=new THREE.Scene(); sc.background=new THREE.Color(0xdde3e8);
sc.add(new THREE.HemisphereLight(0xffffff,0x8a8070,.55)); const d=new THREE.DirectionalLight(0xffffff,.75); d.position.set(6,12,10); sc.add(d); const d2=new THREE.DirectionalLight(0xffffff,.45); d2.position.set(-8,4,-10); sc.add(d2);
const mat=new THREE.MeshStandardMaterial({color:0x9ea2a9,roughness:.68,metalness:0,vertexColors:true,side:THREE.DoubleSide});
const hands=[new THREE.Mesh(geo,mat),new THREE.Mesh(geo,mat)]; hands.forEach(h=>sc.add(h));
const fan=new THREE.Group(); sc.add(fan);
// 扇：枚数 n、となりとの角度 step、カード（手袋の cm）w×h、かなめは原点。手：[x, y, roll(正＝内向き)]、右手と左手は左右対称
window.setup=(n,step,w,h,X,Y,roll)=>{
  while(fan.children.length) fan.remove(fan.children[0]);
  for(let i=0;i<n;i++){ const th=(i-(n-1)/2)*step, m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({color:[0x2a2c30,0x34363b,0x2e3034,0x383a3f][i%4],side:THREE.DoubleSide}));
    const dd=h/2+.4; m.position.set(-Math.sin(th)*dd,Math.cos(th)*dd,.08+.08*i); m.rotation.z=th; fan.add(m);
    const e=new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry),new THREE.LineBasicMaterial({color:0xbbbbbb})); e.position.copy(m.position); e.rotation.copy(m.rotation); fan.add(e); }
  [[hands[0],1],[hands[1],-1]].forEach(([m,sd])=>{ m.scale.set(sd,1,1); m.rotation.set(0,0,sd*roll); m.position.set(sd*X,Y,0); });
  // カードを突き抜けている頂点の数
  const p=geo.attributes.position.array, v=new THREE.Vector3(); let poke=0;
  for(const [m] of [[hands[0]],[hands[1]]]){ m.updateMatrixWorld(); for(let i=0;i<p.length;i+=3){ v.set(p[i],p[i+1],p[i+2]).applyMatrix4(m.matrixWorld);
    for(let c=0;c<n;c++){ const th=(c-(n-1)/2)*step, cz=.08+.08*c, co=Math.cos(-th), si=Math.sin(-th), dx=v.x, dy=v.y-.0, lx=co*dx-si*dy, ly=si*dx+co*dy-.4; if(Math.abs(lx)<w/2&&ly>0&&ly<h&&Math.abs(v.z-cz)<.06) poke++; } } }
  return poke;
};
const cam=new THREE.PerspectiveCamera(32,1,.1,300);
window.shot=(px,py,pz,tx,ty,tz)=>{cam.position.set(px,py,pz);cam.lookAt(tx,ty,tz);r.render(sc,cam);};
</script>'''
open('/tmp/gtest/t4.html','w',encoding='utf-8').write(html)
