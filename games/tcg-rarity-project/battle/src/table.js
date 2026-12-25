// 対戦卓、椅子、名札、山札

scene.add = sceneAdd; // ここからあとは、対戦卓の側（高い床の上）
{
  // 対戦卓の床：一段高い台（上は石のタイル、まわりに2段の段差）
  const z0 = TABLE_Z - TL / 2 - 35,
    z1 = TABLE_Z + TL / 2 + 33,
    W = 40,
    D = z1 - z0,
    cz = (z0 + z1) / 2; // 幅4m×長さ9m
  const top = floorTex.clone();
  top.needsUpdate = true;
  top.repeat.set(W / 51.2, D / 51.2);
  const side = std(0x968f82, {roughness: 0.6}),
    upper = std(0xffffff, {map: top, roughness: 0.7});
  const tiers = [
    [W, D, FLOOR_Y - RAISE / 4, upper],
    [W + 5, D + 5, FLOOR_Y - (RAISE * 3) / 4, null]
  ];
  for (const [w, d, y, topM] of tiers) {
    const t2 =
      topM ||
      (() => {
        const t = floorTex.clone();
        t.needsUpdate = true;
        t.repeat.set(w / 51.2, d / 51.2);
        return std(0xffffff, {map: t, roughness: 0.7});
      })();
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, RAISE / 2, d), [side, side, t2, side, side, side]);
    m.position.set(0, y, cz);
    m.castShadow = m.receiveShadow = true;
    scene.add(m);
  }
  // 台の上にレッドカーペット（縁から25cm内側まで。縁に金の線）
  const cw = W - 5,
    cd = D - 5;
  const carpetTex = canvasTex(512, Math.round((512 * cd) / cw), (x, w, h) => {
    x.fillStyle = '#A3141D';
    x.fillRect(0, 0, w, h);
    const r = seeded(9);
    for (let i = 0; i < 26000; i++) {
      x.fillStyle = r() < 0.5 ? 'rgba(255,90,90,.06)' : 'rgba(40,0,0,.10)';
      x.fillRect(r() * w, r() * h, 1.2, 2.4);
    }
    const b = w * 0.045;
    x.strokeStyle = '#C9A24A';
    x.lineWidth = w * 0.012;
    x.strokeRect(b, b, w - b * 2, h - b * 2);
    x.lineWidth = w * 0.005;
    x.strokeRect(b * 1.6, b * 1.6, w - b * 3.2, h - b * 3.2);
  });
  const carpetSide = std(0x8e1018, {roughness: 1});
  const carpet = new THREE.Mesh(new THREE.BoxGeometry(cw, 0.15, cd), [
    carpetSide,
    carpetSide,
    std(0xffffff, {map: carpetTex, roughness: 1}),
    carpetSide,
    carpetSide,
    carpetSide
  ]);
  carpet.position.set(0, FLOOR_Y + 0.075, cz);
  carpet.receiveShadow = true;
  scene.add(carpet);
}
// 机：大理石。何も敷かない
{
  const marbleTex = canvasTex(
    1024,
    1024,
    (x, w, h) => {
      // 継ぎ目のない大理石の柄（くり返して貼る）
      x.fillStyle = '#F3F1EC';
      x.fillRect(0, 0, w, h);
      const r = seeded(31),
        wrap = fn => {
          for (const ox of [-w, 0, w])
            for (const oy of [-h, 0, h]) {
              x.save();
              x.translate(ox, oy);
              fn();
              x.restore();
            }
        };
      for (let i = 0; i < 50; i++) {
        const cx = r() * w,
          cy = r() * h,
          rad = 60 + r() * 180;
        wrap(() => {
          const rg = x.createRadialGradient(cx, cy, 0, cx, cy, rad);
          rg.addColorStop(0, 'rgba(200,197,190,.12)');
          rg.addColorStop(1, 'rgba(200,197,190,0)');
          x.fillStyle = rg;
          x.fillRect(cx - rad, cy - rad, rad * 2, rad * 2);
        });
      }
      for (let v = 0; v < 22; v++) {
        const pts = [];
        let px = r() * w,
          py = r() * h,
          ang = r() * Math.PI * 2;
        for (let k = 0; k < 60; k++) {
          ang += (r() - 0.5) * 0.5;
          px += Math.cos(ang) * 12;
          py += Math.sin(ang) * 12 + 3;
          pts.push([px, py]);
        }
        const a = 0.06 + r() * 0.16,
          lw = 0.4 + r() * 1.1;
        wrap(() => {
          x.strokeStyle = `rgba(120,120,128,${a})`;
          x.lineWidth = lw;
          x.beginPath();
          pts.forEach(([px, py], k) => (k ? x.lineTo(px, py) : x.moveTo(px, py)));
          x.stroke();
        });
      }
    },
    [2, 4.4]
  );
  const marble = std(0xffffff, {map: marbleTex, roughness: 0.38});
  const top = new THREE.Mesh(new THREE.BoxGeometry(TW, 0.6, TL), marble);
  top.position.set(0, -0.3, TABLE_Z);
  top.castShadow = top.receiveShadow = true;
  scene.add(top);
  const base = std(0xdad6ce, {map: marbleTex, roughness: 0.3});
  for (const dz of [-7.5, 7.5]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(6, 6.6, 2.2), base);
    b.position.set(0, FLOOR_Y + 3.3, TABLE_Z + dz);
    b.castShadow = b.receiveShadow = true;
    scene.add(b);
  }
}
// CPU の椅子（取引所の事務椅子。座る人はいない）と名札
const chair = new THREE.Group();
{
  const m = std(0x464b54, {roughness: 0.7}),
    metal = std(0x9ca1a8, {roughness: 0.3, metalness: 0.6});
  const seat = new THREE.Mesh(new THREE.BoxGeometry(5, 0.9, 5), m);
  seat.position.set(0, -2.6, 0);
  const back = new THREE.Mesh(new THREE.BoxGeometry(4.4, 4.4, 0.6), m);
  back.position.set(0, 0.4, -2.3);
  back.rotation.x = -0.1;
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 3.6, 10), metal);
  post.position.set(0, -4.9, 0);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(2.6, 2.6, 0.3, 5), metal);
  base.position.set(0, FLOOR_Y + 0.5, 0);
  [seat, back, post, base].forEach(o => {
    o.castShadow = true;
    chair.add(o);
  });
  chair.position.set(0, 0, TABLE_Z - TL / 2 - 4.4);
  chair.rotation.y = 0.3;
  scene.add(chair);
}
const plateTex = canvasTex(1024, 256, () => {});
const plate = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.8), std(0xffffff, {map: plateTex, roughness: 0.6}));
plate.position.set(2.6, 0.4, TABLE_Z - TL / 2 + 0.8);
plate.rotation.x = -0.35;
plate.castShadow = true;
scene.add(plate);
function drawPlate(cpu) {
  const {ctx: x} = plateTex.userData;
  x.clearRect(0, 0, 1024, 256);
  x.fillStyle = '#F4F3EF';
  rr(x, 0, 0, 1024, 256, 26);
  x.fill();
  x.fillStyle = '#1B1B1F';
  x.fillRect(0, 210, 1024, 46);
  x.fillStyle = GCOL[cpu.g];
  x.beginPath();
  x.arc(118, 108, 78, 0, Math.PI * 2);
  x.fill();
  x.fillStyle = '#fff';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.font = `900 84px ${JP}`;
  x.fillText(cpu.icon, 118, 112);
  x.textAlign = 'left';
  x.fillStyle = '#1B1B1F';
  let fs = 84;
  x.font = `900 ${fs}px ${JP}`;
  while (x.measureText(cpu.name).width > 780 && fs > 30) {
    fs -= 4;
    x.font = `900 ${fs}px ${JP}`;
  }
  x.fillText(cpu.name, 222, 110);
  x.font = `700 30px ${JP}`;
  x.fillStyle = '#C9C9CE';
  x.fillText('対戦相手（CPU）', 222, 234);
  plateTex.needsUpdate = true;
}
// 山札
const backTex = canvasTex(500, 700, x => drawBack(x, 2));
const backMat = std(0xffffff, {map: backTex, emissiveMap: backTex, emissive: 0x1a1a1a, roughness: 0.6});
const sideMat = std(0xe9e6dd, {roughness: 0.9});
function makePile(pos) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(CW * PILE_S, 1, CH * PILE_S), [sideMat, sideMat, backMat, sideMat, sideMat, sideMat]);
  m.position.copy(pos);
  m.rotation.y = Math.PI / 2;
  m.castShadow = true;
  m.receiveShadow = true;
  m.visible = false;
  scene.add(m);
  return m; // 山札は90度回して置く
}
const qPile = new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), Math.PI / 2).multiply(qDown); // 山札の上のカードの向き
const piles = {p: makePile(PILE_P), c: makePile(PILE_C)};
const pileCount = {p: {n: 0, el: document.getElementById('pileNp')}, c: {n: 0, el: document.getElementById('pileNc')}}; // 山札の上に浮かべる枚数（画面の上の札。位置は毎フレーム山札の真上に合わせる）
function setPileCount(side, n) {
  const c = pileCount[side];
  c.n = n;
  c.el.textContent = n;
}
function placePileCounts() {
  for (const side of ['p', 'c']) {
    const c = pileCount[side],
      base = side === 'p' ? PILE_P : PILE_C,
      v = new V3(base.x, piles[side].scale.y + 0.6, base.z).project(camera);
    const show = !!B && !B.sel && c.n > 0 && v.z < 1 && Math.abs(v.x) < 1.1 && Math.abs(v.y) < 1.1;
    c.el.classList.toggle('hide', !show);
    if (!show) continue;
    c.el.style.left = ((v.x + 1) / 2) * innerWidth + 'px';
    c.el.style.top = ((1 - v.y) / 2) * innerHeight + 'px';
  }
}
function setPile(side, n) {
  const m = piles[side];
  m.visible = n > 0;
  const h = Math.max(0.006, n * 0.006);
  m.scale.y = h;
  m.position.y = PILE_P.y + h / 2;
} // 1枚あたり0.6mm
