// 紙吹雪

// 紙吹雪
const CONF = 260;
const conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.13, 0.2), new THREE.MeshBasicMaterial({side: THREE.DoubleSide}), CONF);
const confScene = new THREE.Scene(); // 紙吹雪は最後に、手札よりも手前に描く
conf.frustumCulled = false;
conf.visible = false;
confScene.add(conf);
const confP = Array.from({length: CONF}, () => ({p: new V3(), v: new V3(), r: new V3(), w: new V3()}));
{
  const pal = [0xffc857, 0xff6b6b, 0x7ce0a3, 0x4d96ff, 0xc77dff, 0xffffff, 0xff9ea8];
  const c = new THREE.Color();
  for (let i = 0; i < CONF; i++) {
    c.setHex(pick(pal));
    conf.setColorAt(i, c);
  }
}
let confT = 0,
  confNear = false;
function confetti(where = 'table') {
  // 'near'：自分が勝ったとき。カメラのすぐ前（20cm〜70cm先）で画面いっぱいに（手札より手前に描く）。'cpu'：相手が勝ったとき、相手の席に。'table'：シンクロのとき、机の上に
  const near = where === 'near' || where === true;
  confNear = near;
  confT = near ? 4.2 : where === 'cpu' ? 4.5 : 3.2;
  conf.visible = true;
  const sc = near ? confScene : scene;
  if (conf.parent !== sc) {
    conf.parent && conf.parent.remove(conf);
    sc.add(conf);
  } // 遠くの紙吹雪は、ほかの物と前後を正しく描く
  if (where === 'cpu') {
    confP.forEach(o => {
      o.p.set(rand(-3.5, 3.5), rand(4, 9.5), cpuRig.position.z - 1 + rand(-2.5, 2.5));
      o.v.set(rand(-0.6, 0.6), rand(-1, 1.5), rand(-0.6, 0.6));
      o.r.set(rand(0, 6), rand(0, 6), rand(0, 6));
      o.w.set(rand(-6, 6), rand(-6, 6), rand(-6, 6));
    });
    return;
  }
  if (near) {
    camera.updateMatrixWorld();
    const t = Math.tan((camera.fov * Math.PI) / 360);
    confP.forEach(o => {
      const d = 2 + 5 * Math.pow(Math.random(), 1.4),
        hh = d * t,
        hw = hh * camera.aspect;
      o.p.set(rand(-1.1, 1.1) * hw, rand(0.1, 2.2) * hh, -d).applyMatrix4(camera.matrixWorld);
      o.v.set(rand(-0.4, 0.4), rand(-0.4, 0.6), rand(-0.4, 0.4));
      o.r.set(rand(0, 6), rand(0, 6), rand(0, 6));
      o.w.set(rand(-6, 6), rand(-6, 6), rand(-6, 6));
    });
    return;
  }
  confP.forEach(o => {
    o.p.set(rand(-3.5, 3.5), rand(4.5, 8), TABLE_Z + rand(-3, 3));
    o.v.set(rand(-0.6, 0.6), rand(-1, 1.5), rand(-0.6, 0.6));
    o.r.set(rand(0, 6), rand(0, 6), rand(0, 6));
    o.w.set(rand(-6, 6), rand(-6, 6), rand(-6, 6));
  });
}
const dummy = new THREE.Object3D();
function stepConfetti(dt) {
  if (confT <= 0) return;
  confT -= dt;
  if (confT <= 0) {
    conf.visible = false;
    return;
  }
  confP.forEach((o, i) => {
    o.v.y -= 2.2 * dt;
    o.v.multiplyScalar(0.985);
    o.p.addScaledVector(o.v, dt);
    const fl = Math.abs(o.p.x) < TW / 2 && Math.abs(o.p.z - TABLE_Z) < TL / 2 ? 0.05 : FLOOR_Y + 0.05;
    if (!confNear && o.p.y < fl) {
      o.p.y = fl;
      o.v.set(0, 0, 0);
      o.w.set(0, 0, 0);
      o.r.x = -Math.PI / 2;
    }
    o.r.addScaledVector(o.w, dt);
    dummy.position.copy(o.p);
    dummy.rotation.set(o.r.x, o.r.y, o.r.z);
    dummy.updateMatrix();
    conf.setMatrixAt(i, dummy.matrix);
  });
  conf.instanceMatrix.needsUpdate = true;
}
