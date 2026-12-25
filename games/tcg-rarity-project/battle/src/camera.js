// カメラの場所

// カメラ：自分の手札を見るときは席からの目線（seat）、2人とも出したら真上から（top）
const lookQ = (pos, look) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(pos, look, new V3(0, 1, 0)));
const qTop = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
const cam = {
  pos: new V3(0, 20, 48),
  quat: lookQ(new V3(0, 20, 48), new V3(0, 36, -350)),
  fov: 52,
  tPos: new V3(0, 20, 48),
  tQuat: new THREE.Quaternion(),
  tLook: new V3(0, 36, -350),
  tFov: 52,
  mode: 'title',
  arrive: null
};
function camTarget(mode) {
  const a = innerWidth / innerHeight;
  if (mode === 'seat') {
    // 机の手前の短い辺に座った目の高さ（机から48cm上、机の端から25cm後ろ）
    const E = new V3(0, 4.8 + (a < 0.8 ? 1.2 : 0), TABLE_Z + TL / 2 + 2.5),
      T = new V3(0, -0.5, TABLE_Z - 3);
    const fov = Math.max(55, Math.min(80, (2 * Math.atan(Math.tan((21 * Math.PI) / 180) / a) * 180) / Math.PI));
    return {pos: E, quat: lookQ(E, T), fov};
  }
  if (mode === 'top') {
    // 2枚の真上。縦に3.2（幅が狭い画面では横に1.9）が写る高さ
    const fov = 45,
      ext = Math.max(4.0, 1.9 / a); // 開示のときは縦に40cmが写る高さ
    return {pos: new V3(0, ext / 2 / Math.tan((fov * Math.PI) / 360), TABLE_Z), quat: qTop.clone(), fov};
  }
  if (mode === 'vsSide') {
    // 対人のホーム：机を横から。両方の椅子が入る広さ（縦長の画面は、少し遠く高くから）
    const f = a < 1,
      E = f ? new V3(62, 22, TABLE_Z) : new V3(38, 11, TABLE_Z),
      t = f ? 21 / (65.7 * a) : Math.max(Math.tan((20 * Math.PI) / 180), 21.5 / (39.4 * a));
    return {pos: E, quat: lookQ(E, new V3(0, f ? 2.5 : 1.2, TABLE_Z)), fov: (2 * Math.atan(t) * 180) / Math.PI};
  }
  if (mode === 'vsTable' || mode === 'vsTop') {
    // 対人：真上から。机の全体 / めくる2枚。縦長は1Pが下、横長は1Pが左
    const H = innerHeight,
      W = innerWidth,
      u = a < 1 ? Math.min((W - 150) / CW, (H / 2 - 74) / (VS_DZ + CH / 2)) : Math.min((H * 0.525) / CH, (W * 0.8) / (VS_DZ * 2 + CW)),
      ext = mode === 'vsTable' ? Math.max(24.8, 11.5 / a) : H / u,
      t = Math.tan((22.5 * Math.PI) / 180);
    return {
      pos: new V3(0, ext / 2 / t, TABLE_Z),
      quat: new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), a < 1 ? 0 : Math.PI / 2).multiply(qTop),
      fov: 45,
      ext
    };
  }
  if (mode === 'lobby') return {pos: new V3(40, 24, 60), look: new V3(-30, 30, -350), fov: 52};
  return {pos: new V3(0, 20, 48), look: new V3(0, 36, -350), fov: 52};
}
function applyCamTarget() {
  const t = camTarget(cam.mode);
  cam.tPos.copy(t.pos);
  cam.tFov = t.fov;
  cam.tLook = t.look || null;
  if (t.quat) cam.tQuat.copy(t.quat);
}
function setCam(mode) {
  cam.mode = mode;
  applyCamTarget();
  return abortable(
    new Promise(r => {
      if (cam.arrive) cam.arrive();
      cam.arrive = r;
    })
  );
}
