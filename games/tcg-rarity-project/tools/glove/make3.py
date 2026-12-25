import sys
g=open(sys.argv[1],encoding='utf-8').read()
html='''<!doctype html><meta charset=utf-8><body style="margin:0;background:#dde3e8"><canvas id=c width=1000 height=1000></canvas>
<script src="three.min.js"></script><script>
'''+g+'''
const t0=performance.now(); const geo=buildGloveGeometry(); window.ms=performance.now()-t0; window.info=geo.userData;
// カードの並び（cx, cy=下の辺の真ん中, 回転, z, 幅, 高さ）
const CFG={single:[[0,0,0,0,6.3,8.8]], pair:[[-3.34,0,0,0,6.3,8.8],[3.34,0,0,.08,6.3,8.8]], fan:[0,1,2,3].map(i=>{const th=(i-1.5)*.42; return [-Math.sin(th)*.4,Math.cos(th)*.4,th,.08+.08*i,8.4,11.73];})};
const p=geo.attributes.position.array; window.poke={};
for(const [n,cs] of Object.entries(CFG)){ let c=0; for(const [cx,cy,th,cz,w,h] of cs){ const co=Math.cos(-th), si=Math.sin(-th); for(let i=0;i<p.length;i+=3){ const dx=p[i]-cx, dy=p[i+1]-cy, lx=co*dx-si*dy, ly=si*dx+co*dy; if(Math.abs(lx)<w/2 && ly>0 && ly<h && Math.abs(p[i+2]-cz)<.09) c++; } } window.poke[n]=c; }
const r=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true}); r.setSize(1000,1000,false);
const sc=new THREE.Scene(); sc.background=new THREE.Color(0xdde3e8);
sc.add(new THREE.HemisphereLight(0xffffff,0x8a8070,.55)); const d=new THREE.DirectionalLight(0xffffff,.75); d.position.set(6,12,10); sc.add(d); const d2=new THREE.DirectionalLight(0xffffff,.35); d2.position.set(-8,4,-10); sc.add(d2);
const mat=new THREE.MeshStandardMaterial({color:0x9ea2a9,roughness:.68,metalness:0,vertexColors:true});
sc.add(new THREE.Mesh(geo,mat));
const groups={};
for(const [n,cs] of Object.entries(CFG)){ const G=new THREE.Group(); cs.forEach(([cx,cy,th,cz,w,h],i)=>{ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),[0][0]||new THREE.MeshStandardMaterial({color:[0xf4f0e0,0xe8d8c0,0xd8e4f0,0xf0d8e0][i%4],side:THREE.DoubleSide,transparent:true,opacity:.9})); m.position.set(cx-Math.sin(th)*h/2,cy+Math.cos(th)*h/2,cz); m.rotation.z=th; G.add(m); const e=new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry),new THREE.LineBasicMaterial({color:0x555555})); e.position.copy(m.position); e.rotation.copy(m.rotation); G.add(e); }); G.visible=false; sc.add(G); groups[n]=G; }
const cam=new THREE.PerspectiveCamera(32,1,.1,300);
window.shot=(cfg,px,py,pz,tx,ty,tz)=>{for(const k in groups) groups[k].visible=(k===cfg); cam.position.set(px,py,pz);cam.lookAt(tx,ty,tz);r.render(sc,cam);};
</script>'''
open('/tmp/gtest/t3.html','w',encoding='utf-8').write(html)
