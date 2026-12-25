// 昼の取引所（まわりの建物・設備・掲示板）

// 1単位＝10cm。床は y=-7.2、机の天板は y=0（高さ72cm）。フロアは幅60m・奥行50m・天井の高さ11m
const FLOOR_Y = -7.2,
  HALL_X = 300,
  HALL_Z0 = -350,
  HALL_Z1 = 150,
  CEIL_Y = 103;
scene.background = new THREE.Color(0xe3eaf0);
scene.fog = new THREE.Fog(0xe3eaf0, 220, 1100);

// 光：天窓と奥のガラス壁からの昼の光
scene.add(new THREE.HemisphereLight(0xf2f6ff, 0xa89c86, 0.46));
scene.add(new THREE.AmbientLight(0xffffff, 0.08));
const sun = new THREE.DirectionalLight(0xfff4e2, 0.72);
sun.position.set(22, 40, -28 + TABLE_Z);
sun.target.position.set(0, 0, TABLE_Z);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.02;
Object.assign(sun.shadow.camera, {left: -20, right: 20, top: 20, bottom: -20, near: 5, far: 130});
scene.add(sun, sun.target);

// 対戦卓のまわりだけ床を一段高くする。卓・椅子・カメラはそのままにして、ほかのフロア全体を RAISE だけ下げて表す
const RAISE = 4; // 40cm
const hall = new THREE.Group();
hall.position.y = -RAISE;
scene.add(hall);
const sceneAdd = scene.add.bind(scene);
scene.add = (...o) => hall.add(...o); // ここから「机：大理石」の手前までに作るものは、フロア側（hall）に入る
// 床：明るい石のタイル
const floorTex = canvasTex(
  512,
  512,
  (x, w, h) => {
    x.fillStyle = '#A9A295';
    x.fillRect(0, 0, w, h);
    const r = seeded(7);
    for (let i = 0; i < 4; i++)
      for (let j = 0; j < 4; j++) {
        const v = Math.floor(r() * 10) - 5;
        x.fillStyle = `rgb(${172 + v},${165 + v},${152 + v})`;
        x.fillRect(i * 128 + 1, j * 128 + 1, 126, 126);
      }
    for (let i = 0; i < 3000; i++) {
      x.fillStyle = r() < 0.5 ? 'rgba(255,255,255,.05)' : 'rgba(90,80,60,.05)';
      x.fillRect(r() * w, r() * h, 3, 1);
    }
    x.fillStyle = '#8F887C';
    for (let i = 0; i <= 4; i++) {
      x.fillRect(i * 128 - 1, 0, 2, h);
      x.fillRect(0, i * 128 - 1, w, 2);
    }
  },
  [(HALL_X * 2) / 51.2, (HALL_Z1 - HALL_Z0) / 51.2]
);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(HALL_X * 2, HALL_Z1 - HALL_Z0), std(0xffffff, {map: floorTex, roughness: 0.7}));
floor.rotation.x = -Math.PI / 2;
floor.position.set(0, FLOOR_Y, (HALL_Z0 + HALL_Z1) / 2);
floor.receiveShadow = true;
scene.add(floor);

// 奥：床から天井までのガラス壁（空と街）
const glassTex = canvasTex(2048, 512, (x, w, h) => {
  const g = x.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#7FB6E6');
  g.addColorStop(0.55, '#C4DEF2');
  g.addColorStop(1, '#EEF4F8');
  x.fillStyle = g;
  x.fillRect(0, 0, w, h);
  const r = seeded(21);
  for (let i = 0; i < 9; i++) {
    x.fillStyle = 'rgba(255,255,255,.55)';
    const cx = r() * w,
      cy = 40 + r() * 140;
    for (let k = 0; k < 6; k++) {
      x.beginPath();
      x.ellipse(cx + k * 34 - 80, cy + Math.sin(k) * 10, 60, 18, 0, 0, Math.PI * 2);
      x.fill();
    }
  }
  let px = 0;
  while (px < w) {
    const bw = 40 + r() * 110,
      bh = 60 + r() * 210;
    x.fillStyle = r() < 0.5 ? '#A9BCCB' : '#B9C9D5';
    x.fillRect(px, h - bh, bw - 6, bh);
    x.fillStyle = 'rgba(255,255,255,.35)';
    for (let yy = h - bh + 10; yy < h - 8; yy += 14) for (let xx = px + 6; xx < px + bw - 12; xx += 12) x.fillRect(xx, yy, 6, 7);
    px += bw;
  }
  x.fillStyle = '#E9EDF0';
  for (let i = 0; i <= 20; i++) x.fillRect((i * w) / 20 - 5, 0, 10, h);
  x.fillRect(0, h * 0.34, w, 7);
  x.fillRect(0, h * 0.68, w, 7);
});
const glass = new THREE.Mesh(
  new THREE.PlaneGeometry(HALL_X * 2, CEIL_Y - FLOOR_Y),
  new THREE.MeshBasicMaterial({map: glassTex, fog: false})
);
glass.position.set(0, (CEIL_Y + FLOOR_Y) / 2, HALL_Z0);
scene.add(glass);
// 横と手前の壁：白い壁に縦長の窓
const wallM = std(0xede8df, {roughness: 0.9});
for (const s of [-1, 1]) {
  const w = new THREE.Mesh(new THREE.PlaneGeometry(HALL_Z1 - HALL_Z0, CEIL_Y - FLOOR_Y), wallM);
  w.position.set(s * HALL_X, (CEIL_Y + FLOOR_Y) / 2, (HALL_Z0 + HALL_Z1) / 2);
  w.rotation.y = (-s * Math.PI) / 2;
  scene.add(w);
}
{
  const w = new THREE.Mesh(new THREE.PlaneGeometry(HALL_X * 2, CEIL_Y - FLOOR_Y), wallM);
  w.position.set(0, (CEIL_Y + FLOOR_Y) / 2, HALL_Z1);
  w.rotation.y = Math.PI;
  scene.add(w);
}
const winTex = canvasTex(256, 512, (x, w, h) => {
  const g = x.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#8DBFE9');
  g.addColorStop(1, '#E4F0F8');
  x.fillStyle = g;
  x.fillRect(0, 0, w, h);
  x.fillStyle = '#F2F1EE';
  x.fillRect(w / 2 - 4, 0, 8, h);
  for (let i = 1; i < 4; i++) x.fillRect(0, (i * h) / 4 - 3, w, 6);
});
{
  const g = new THREE.PlaneGeometry(26, 80),
    m = new THREE.MeshBasicMaterial({map: winTex});
  const list = [];
  for (let z = HALL_Z0 + 40; z < HALL_Z1 - 20; z += 45) for (const s of [-1, 1]) list.push([s * (HALL_X - 0.5), 46, z, (-s * Math.PI) / 2]);
  inst(g, m, list);
}
// 天井と天窓
{
  const c = new THREE.Mesh(new THREE.PlaneGeometry(HALL_X * 2, HALL_Z1 - HALL_Z0), std(0xf3f1ec, {roughness: 1}));
  c.rotation.x = Math.PI / 2;
  c.position.set(0, CEIL_Y, (HALL_Z0 + HALL_Z1) / 2);
  scene.add(c);
  const list = [];
  for (let z = HALL_Z0 + 40; z < HALL_Z1; z += 60) for (let x = -200; x <= 200; x += 100) list.push([x, CEIL_Y - 0.5, z]);
  inst(new THREE.BoxGeometry(70, 1, 34), new THREE.MeshBasicMaterial({color: 0xfafdff}), list);
  const beams = [];
  for (let z = HALL_Z0 + 10; z < HALL_Z1; z += 60) beams.push([0, CEIL_Y - 3, z]);
  inst(new THREE.BoxGeometry(HALL_X * 2, 6, 3), std(0xe2ded6), beams);
}
// 柱
{
  const list = [];
  for (let z = HALL_Z0 + 50; z < HALL_Z1 - 20; z += 70) for (const x of [-140, 140]) list.push([x, (CEIL_Y + FLOOR_Y) / 2, z]);
  inst(new THREE.CylinderGeometry(5, 5, CEIL_Y - FLOOR_Y, 28), std(0xf4f1eb, {roughness: 0.6}), list);
  const pots = [],
    leaves = [];
  list.forEach(([x, , z]) => {
    for (const dz of [-11, 11]) {
      pots.push([x, FLOOR_Y + 3.5, z + dz]);
      leaves.push([x, FLOOR_Y + 13, z + dz, rand(0, 6), rand(0.9, 1.2)]);
    }
  });
  inst(new THREE.CylinderGeometry(3.2, 2.6, 7, 16), std(0xd9d2c6), pots);
  inst(new THREE.IcosahedronGeometry(5.5, 1), std(0x5e8c55, {flatShading: true}), leaves);
}

const ROT = {x: 80, z: -120, r: 34}; // ガラスの円筒の相場監視室。席から見て右前の、パソコン（取引用の机）があったところに置く
const POSTS = [
  [-95, -95],
  [130, -150],
  [-182, -215],
  [182, -235]
]; // フロアのポスト
// 取引用の机とモニター（明るい机、画面はチャート）
const chartTexes = [0, 1, 2, 3].map(s =>
  canvasTex(256, 160, (x, w, h) => {
    const r = seeded(100 + s * 17);
    x.fillStyle = '#0E1620';
    x.fillRect(0, 0, w, h);
    x.strokeStyle = '#1C2C3A';
    x.lineWidth = 1;
    for (let i = 1; i < 6; i++) {
      x.beginPath();
      x.moveTo(0, (i * h) / 6);
      x.lineTo(w, (i * h) / 6);
      x.stroke();
    }
    for (let L = 0; L < 2; L++) {
      x.strokeStyle = L ? (s % 2 ? '#FF6B6B' : '#4BE08E') : '#5AAEFF';
      x.lineWidth = 3;
      x.beginPath();
      let y = h * (0.3 + r() * 0.4);
      for (let i = 0; i <= 40; i++) {
        y = Math.max(20, Math.min(h - 10, y + (r() - 0.5) * 22 + (s % 2 ? 1.2 : -1.2)));
        i ? x.lineTo((i * w) / 40, y) : x.moveTo(0, y);
      }
      x.stroke();
    }
    x.fillStyle = '#D5DEE8';
    x.font = `700 20px ${SG}`;
    x.fillText(CARDS[Math.floor(r() * N)][0], 10, 24);
  })
);
{
  const desks = [];
  for (const z of [-70, -125, -180, -235, -290, 70, 120])
    for (let x = -250; x <= 250; x += 38) {
      if (Math.abs(x) < 30 && z < 0) continue;
      if (Math.abs(Math.abs(x) - 140) < 14) continue;
      if (x > 25 && z < 0 && z > ROT.z - ROT.r - 14) continue; // 席から見て右前の机（パソコン）は置かず、相場監視室にする
      if (Math.hypot(x - ROT.x, z - ROT.z) < ROT.r + 14 || POSTS.some(([px, pz]) => Math.hypot(x - px, z - pz) < 30)) continue;
      desks.push([x, z]);
    }
  const face = z => (z > 0 ? Math.PI : 0);
  inst(
    new THREE.BoxGeometry(32, 0.8, 10),
    std(0xeeece7, {roughness: 0.5}),
    desks.map(([x, z]) => [x, -0.4, z, face(z)])
  );
  inst(
    new THREE.BoxGeometry(32, 7, 0.6),
    std(0xb9bdc3),
    desks.map(([x, z]) => [x, FLOOR_Y + 3.5, z + (z > 0 ? 4.7 : -4.7), face(z)])
  );
  const mons = [],
    scr = [[], [], [], []],
    chairsS = [],
    chairsB = [];
  desks.forEach(([x, z]) => {
    const f = z > 0 ? -1 : 1;
    for (let k = -2; k <= 2; k++) {
      const mx = x + k * 6,
        mz = z - 2.6 * f;
      mons.push([mx, 3.4, mz, face(z)]);
      scr[Math.floor(Math.random() * 4)].push([mx, 3.4, mz + 0.36 * f, face(z)]);
    }
    for (const k of [-1, 1]) {
      chairsS.push([x + k * 8, -2.8, z + 9 * f, face(z)]);
      chairsB.push([x + k * 8, 1.6, z + 11.4 * f, face(z)]);
    }
  });
  inst(new THREE.BoxGeometry(5.6, 3.6, 0.6), std(0x23262b, {roughness: 0.4}), mons);
  scr.forEach((list, s) => inst(new THREE.PlaneGeometry(5.2, 3.2), new THREE.MeshBasicMaterial({map: chartTexes[s]}), list));
  inst(new THREE.BoxGeometry(5, 0.8, 5), std(0x2c2f35), chairsS);
  inst(new THREE.BoxGeometry(5, 6.5, 0.7), std(0x2c2f35), chairsB);
}

// 奥の相場ボード（ガラス壁の前に吊る）と、その下の細いティッカー
const BOARD_Z = HALL_Z0 + 6;
const wallTex = canvasTex(2048, 1024, () => {});
{
  const fr = new THREE.Mesh(new THREE.BoxGeometry(132, 68, 2), std(0x2a2e35, {roughness: 0.5}));
  fr.position.set(0, 52, BOARD_Z - 1.2);
  scene.add(fr);
  for (const s of [-1, 1]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, CEIL_Y - 86, 6), std(0x777777));
    w.position.set(s * 50, (CEIL_Y + 86) / 2, BOARD_Z - 1);
    scene.add(w);
  }
}
const wall = new THREE.Mesh(new THREE.PlaneGeometry(126, 63), new THREE.MeshBasicMaterial({map: wallTex}));
wall.position.set(0, 52, BOARD_Z);
scene.add(wall);
const tickers = [0].map(() => {
  const t = canvasTex(4096, 128, () => {});
  t.wrapS = THREE.RepeatWrapping;
  t.repeat.x = 1.2;
  t.userData.speed = 0.02;
  const back = new THREE.Mesh(new THREE.BoxGeometry(132, 6.4, 1.6), std(0x2a2e35, {roughness: 0.5}));
  back.position.set(0, 14, BOARD_Z - 1);
  scene.add(back);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(128, 5), new THREE.MeshBasicMaterial({map: t}));
  m.position.set(0, 14, BOARD_Z - 0.1);
  scene.add(m);
  return t;
});
function ledDots(x, w, h, step = 4) {
  x.fillStyle = 'rgba(0,0,0,.45)';
  for (let i = 0; i < w; i += step) x.fillRect(i, 0, 1, h);
  for (let j = 0; j < h; j += step) x.fillRect(0, j, w, 1);
}
function drawWall(hidden) {
  const {ctx: x} = wallTex.userData,
    W = 2048,
    H = 1024;
  x.fillStyle = '#0C0E12';
  x.fillRect(0, 0, W, H);
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillStyle = '#FFFFFF';
  x.font = `900 92px ${JP}`;
  x.fillText('レアリティ取引所', W / 2, 84);
  x.font = `700 30px ${JP}`;
  x.fillStyle = '#9AA3B2';
  x.fillText(hidden ? '対戦中につき、相場は表示しておりません' : `上場 ${fmt(N)} 銘柄 ・ 対戦 ${S ? S.match : 0} 回目のあと`, W / 2, 158);
  const top = order().slice(0, 24);
  x.textBaseline = 'middle';
  top.forEach((id, i) => {
    const col = i < 12 ? 0 : 1,
      row = i % 12,
      bx = 90 + col * 960,
      by = 236 + row * 62;
    x.textAlign = 'right';
    x.fillStyle = '#FFC857';
    x.font = `700 40px ${SG}`;
    x.fillText(hidden ? '？' : String(i + 1), bx + 56, by);
    x.textAlign = 'left';
    x.fillStyle = '#FFFFFF';
    x.fillText(hidden ? '？？？' : CARDS[id][0], bx + 86, by);
    x.font = `700 34px ${JP}`;
    x.fillStyle = '#D7DBE3';
    let nm = hidden ? '？？？' : nameOf(id);
    while (x.measureText(nm).width > 400 && nm.length > 1) nm = nm.slice(0, -2) + '…';
    x.fillText(nm, bx + 270, by);
    x.textAlign = 'right';
    x.font = `700 40px ${SG}`;
    x.fillStyle = '#FFFFFF';
    x.fillText(hidden ? '？？？' : fmt(S.v[id]), bx + 820, by);
    if (!hidden) {
      const d = deltaOf(id);
      x.fillStyle = d > 0 ? '#3BEA7E' : d < 0 ? '#FF5252' : '#8A8A90';
      x.fillText(deltaText(id), bx + 905, by);
    }
  });
  ledDots(x, W, H, 4);
  wallTex.needsUpdate = true;
}
function drawTicker(t, items) {
  const {ctx: x} = t.userData,
    W = 4096,
    H = 128;
  x.fillStyle = '#0C0E12';
  x.fillRect(0, 0, W, H);
  x.textBaseline = 'middle';
  const segs = [];
  const meas = it =>
    it.reduce((a, p) => {
      x.font = p.f || `700 64px ${SG}`;
      return a + x.measureText(p.t).width;
    }, 0) + 90;
  for (const it of items) segs.push([it, meas(it)]);
  if (!segs.length) return;
  const use = [];
  let tot = 0;
  for (let i = 0; i < 2000; i++) {
    const sg = segs[i % segs.length];
    if (tot + sg[1] > W && use.length) break;
    use.push(sg);
    tot += sg[1];
  }
  const extra = (W - tot) / use.length;
  let pos = extra / 2;
  for (const [it, w] of use) {
    let px = pos;
    for (const p of it) {
      x.font = p.f || `700 64px ${SG}`;
      x.fillStyle = p.c || '#fff';
      x.textAlign = 'left';
      x.fillText(p.t, px, H / 2 + 2);
      px += x.measureText(p.t).width;
    }
    pos += w + extra;
  }
  ledDots(x, W, H, 4);
  t.needsUpdate = true;
}
let boardTok = 0;
function refreshBoards(hidden) {
  if (!S) return;
  const tok = ++boardTok;
  paintBoards(hidden);
  fontsFor(order().slice(0, 40).map(nameOf).join('') + (S.last ? S.last.news.map(n => n.text).join('') : '')).then(() => {
    if (tok === boardTok) paintBoards(hidden);
  });
}
function paintBoards(hidden) {
  drawWall(hidden);
  drawIndex(hidden);
  const J = `700 58px ${JP}`;
  if (hidden) {
    const sample = shuffle(Array.from({length: N}, (_, i) => i)).slice(0, 14);
    drawTicker(tickers[0], [
      [{t: '対戦中につき相場は表示しません', f: J, c: '#FFC857'}],
      ...sample.map(id => [
        {t: CARDS[id][0] + ' ', c: '#fff'},
        {t: '？？？', c: '#8A8A90', f: J}
      ])
    ]);
    if (tickers[1])
      drawTicker(tickers[1], [
        [{t: '取引時間中（対戦中）', f: J, c: '#FFC857'}],
        ...sample.slice(0, 10).map(id => [
          {t: nameOf(id) + ' ', f: J, c: '#fff'},
          {t: '？？？位', f: J, c: '#8A8A90'}
        ])
      ]);
    return;
  }
  const ids = Array.from({length: N}, (_, i) => i);
  const movers = ids
    .filter(id => deltaOf(id) !== 0)
    .sort((a, b) => Math.abs(deltaOf(b)) - Math.abs(deltaOf(a)))
    .slice(0, 30);
  const head = ((S.last && S.last.news) || []).map(n => [
    {t: '速報 ', f: J, c: '#FFC857'},
    {t: n.text, f: J, c: '#fff'}
  ]);
  const q1 = id => {
    const d = deltaOf(id);
    return [
      {t: CARDS[id][0] + ' ', c: '#fff'},
      {t: fmt(S.v[id]) + ' ', c: '#D7DBE3'},
      {t: deltaText(id), c: d > 0 ? '#3BEA7E' : d < 0 ? '#FF5252' : '#8A8A90'}
    ];
  };
  drawTicker(tickers[0], head.concat((movers.length ? movers : order().slice(0, 30)).map(q1)));
  if (tickers[1])
    drawTicker(
      tickers[1],
      order()
        .slice(0, 30)
        .map((id, i) => [
          {t: i + 1 + '位 ', c: '#FFC857'},
          {t: nameOf(id) + ' ', f: J, c: '#fff'},
          {t: fmt(S.v[id]), c: '#D7DBE3'}
        ])
    );
}

// ---- 取引所らしい設備（実在の取引所を参考にした、架空のもの） ----
// ・ガラスの円筒の「相場監視室」と、その上を回る電光の株価表示（どこからでも見える取引所の象徴）
// ・フロアに点在するポスト（丸いカウンターの上に、モニターが輪になって吊られている）
// ・2階の見学回廊（ガラスの手すり）、上場の鐘を鳴らすテラス、世界の時計、系統ごとの垂れ幕、指数ボード
const glassM = new THREE.MeshStandardMaterial({
  color: 0xc4ddea,
  transparent: true,
  opacity: 0.2,
  roughness: 0.06,
  metalness: 0.25,
  side: THREE.DoubleSide,
  depthWrite: false
});
const darkM = std(0x30343b, {roughness: 0.5}),
  lightM = std(0xece7dd, {roughness: 0.7});
{
  // 相場監視室（ガラスの円筒）
  const {x: rx, z: rz, r} = ROT,
    gh = 24 - FLOOR_Y; // ガラスの高さは約3.1m（席から上の帯は見えなくてよい。本物らしさを優先）
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(r, r, gh, 72, 1, true), glassM);
  glass.position.set(rx, FLOOR_Y + gh / 2, rz);
  scene.add(glass);
  const ml = [];
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    ml.push([rx + Math.sin(a) * r, FLOOR_Y + gh / 2, rz + Math.cos(a) * r, a]);
  }
  inst(new THREE.BoxGeometry(0.4, gh, 0.4), std(0xe4e8eb, {roughness: 0.4, metalness: 0.4}), ml);
  const plinth = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.5, r + 0.7, 1.6, 72), lightM);
  plinth.position.set(rx, FLOOR_Y + 0.8, rz);
  scene.add(plinth);
  for (const [y, hh] of [
    [24.6, 1.2],
    [33.4, 1.2]
  ]) {
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.9, r + 0.9, hh, 72), darkM);
    ring.position.set(rx, y, rz);
    scene.add(ring);
  }
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(r - 2, r + 0.6, 1.6, 72), lightM);
  roof.position.set(rx, 34.6, rz);
  scene.add(roof);
  const inner = [];
  for (let i = 0; i < 6; i++) {
    const a = ((i + 0.5) / 6) * Math.PI * 2;
    inner.push([rx + Math.sin(a) * r * 0.58, -0.4, rz + Math.cos(a) * r * 0.58, a]);
  }
  inst(new THREE.BoxGeometry(18, 0.8, 8), std(0xeeece7, {roughness: 0.5}), inner);
  const innerScr = [];
  inner.forEach(([x, , z, a]) => {
    for (const k of [-1, 0, 1])
      innerScr.push([x + Math.cos(a) * k * 5.6 - Math.sin(a) * 2, 3.4, z - Math.sin(a) * k * 5.6 - Math.cos(a) * 2, a + Math.PI]);
  });
  inst(new THREE.BoxGeometry(5.4, 3.4, 0.5), std(0x23262b), innerScr);
  // 床の円い模様（12に分かれた石の輪）
  const inlay = canvasTex(1024, 1024, (x, w, h) => {
    const c = w / 2;
    x.clearRect(0, 0, w, h);
    for (let i = 0; i < 12; i++) {
      x.beginPath();
      x.moveTo(c, c);
      x.arc(c, c, c - 2, (i / 12) * Math.PI * 2, ((i + 1) / 12) * Math.PI * 2);
      x.closePath();
      x.fillStyle = i % 2 ? '#8E877A' : '#A39C8E';
      x.fill();
    }
    x.globalCompositeOperation = 'destination-out';
    x.beginPath();
    x.arc(c, c, c * 0.74, 0, Math.PI * 2);
    x.fill();
    x.globalCompositeOperation = 'source-over';
    x.strokeStyle = '#6F695E';
    x.lineWidth = 8;
    for (const rr of [c - 6, c * 0.74 + 4]) {
      x.beginPath();
      x.arc(c, c, rr, 0, Math.PI * 2);
      x.stroke();
    }
  });
  const ring = new THREE.Mesh(
    new THREE.PlaneGeometry((r + 16) * 2, (r + 16) * 2),
    std(0xffffff, {map: inlay, transparent: true, roughness: 0.5})
  );
  ring.rotation.x = -Math.PI / 2;
  ring.position.set(rx, FLOOR_Y + 0.05, rz);
  ring.receiveShadow = true;
  scene.add(ring);
}
const rotTicker = canvasTex(4096, 128, () => {});
rotTicker.wrapS = THREE.RepeatWrapping;
rotTicker.repeat.x = (2 * Math.PI * (ROT.r + 0.8)) / 7.6 / 32;
rotTicker.userData.speed = 0.012;
{
  const band = new THREE.Mesh(
    new THREE.CylinderGeometry(ROT.r + 0.8, ROT.r + 0.8, 7.6, 96, 1, true),
    new THREE.MeshBasicMaterial({map: rotTicker})
  );
  band.position.set(ROT.x, 29, ROT.z);
  scene.add(band);
  tickers.push(rotTicker);
}
{
  // ポスト
  const scr = [[], [], [], []];
  POSTS.forEach(([px, pz]) => {
    const counter = new THREE.Mesh(new THREE.CylinderGeometry(12, 12.4, 11, 48), lightM);
    counter.position.set(px, FLOOR_Y + 5.5, pz);
    scene.add(counter);
    const top = new THREE.Mesh(new THREE.CylinderGeometry(12.8, 12.8, 0.7, 48), std(0x5c4632, {roughness: 0.45}));
    top.position.set(px, FLOOR_Y + 11.2, pz);
    scene.add(top);
    const col = new THREE.Mesh(new THREE.CylinderGeometry(1.8, 1.8, 16, 16), darkM);
    col.position.set(px, FLOOR_Y + 19, pz);
    scene.add(col);
    const hood = new THREE.Mesh(new THREE.CylinderGeometry(10.4, 10.4, 5.2, 24, 1, true), darkM);
    hood.position.set(px, 15.2, pz);
    scene.add(hood);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(11, 11, 0.8, 24), darkM);
    cap.position.set(px, 18.2, pz);
    scene.add(cap);
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      scr[(i + Math.round(px)) & 3].push([px + Math.sin(a) * 10.5, 15.2, pz + Math.cos(a) * 10.5, a]);
    }
  });
  scr.forEach((list, s) => inst(new THREE.PlaneGeometry(4.9, 3.5), new THREE.MeshBasicMaterial({map: chartTexes[s]}), list));
}
{
  // 2階の見学回廊（両側の壁ぞい）
  const GY = 38,
    GD = 18,
    L = HALL_Z1 - HALL_Z0 - 20,
    cz = (HALL_Z0 + HALL_Z1) / 2;
  for (const s of [-1, 1]) {
    const x = s * (HALL_X - GD / 2);
    const slab = new THREE.Mesh(new THREE.BoxGeometry(GD, 1.6, L), lightM);
    slab.position.set(x, GY, cz);
    slab.receiveShadow = true;
    scene.add(slab);
    const rail = new THREE.Mesh(new THREE.PlaneGeometry(L, 5), glassM);
    rail.position.set(s * (HALL_X - GD), GY + 3.3, cz);
    rail.rotation.y = Math.PI / 2;
    scene.add(rail);
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, L), std(0xbfc4c9, {metalness: 0.6, roughness: 0.3}));
    bar.position.set(s * (HALL_X - GD), GY + 5.9, cz);
    scene.add(bar);
    const legs = [];
    for (let z = HALL_Z0 + 30; z < HALL_Z1 - 10; z += 60) legs.push([s * (HALL_X - GD + 1), (GY + FLOOR_Y) / 2, z]);
    inst(new THREE.BoxGeometry(1.4, GY - FLOOR_Y, 1.4), lightM, legs);
  }
}
{
  // 上場の鐘のテラス（奥のガラス壁の前、右）
  const tx = 96,
    ty = 26,
    tz = HALL_Z0 + 8;
  const slab = new THREE.Mesh(new THREE.BoxGeometry(36, 1.4, 16), lightM);
  slab.position.set(tx, ty, tz);
  scene.add(slab);
  const rail = new THREE.Mesh(new THREE.PlaneGeometry(36, 4.6), glassM);
  rail.position.set(tx, ty + 3, tz + 8);
  scene.add(rail);
  const wood = std(0x4a3524, {roughness: 0.55});
  for (const dx of [-6, 6]) {
    const post = new THREE.Mesh(new THREE.BoxGeometry(0.9, 13, 0.9), wood);
    post.position.set(tx + dx, ty + 7.2, tz);
    scene.add(post);
  }
  const beam = new THREE.Mesh(new THREE.BoxGeometry(14, 1.1, 1.1), wood);
  beam.position.set(tx, ty + 13.4, tz);
  scene.add(beam);
  const prof = [
    [0, 0],
    [2.9, 0],
    [3.0, 0.5],
    [2.6, 1.2],
    [2.0, 3.0],
    [1.7, 5.4],
    [1.5, 6.6],
    [0.9, 7.3],
    [0, 7.5]
  ].map(([r, y]) => new THREE.Vector2(r, y));
  const bell = new THREE.Mesh(new THREE.LatheGeometry(prof, 36), std(0xb08d57, {metalness: 0.65, roughness: 0.32, side: THREE.DoubleSide}));
  bell.position.set(tx, ty + 4.9, tz);
  scene.add(bell);
}
// 世界の時計（ボードの上）
const CLOCKS = [
  ['東京', 'Asia/Tokyo'],
  ['シンガポール', 'Asia/Singapore'],
  ['フランクフルト', 'Europe/Berlin'],
  ['ロンドン', 'Europe/London'],
  ['ニューヨーク', 'America/New_York']
];
const clockTexes = CLOCKS.map(() => canvasTex(256, 300, () => {}));
{
  const panel = new THREE.Mesh(new THREE.BoxGeometry(132, 15, 1.2), darkM);
  panel.position.set(0, 93, BOARD_Z - 1.4);
  scene.add(panel);
  clockTexes.forEach((t, i) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(10.6, 12.4), new THREE.MeshBasicMaterial({map: t, transparent: true}));
    m.position.set((i - 2) * 24, 93, BOARD_Z - 0.6);
    scene.add(m);
  });
}
function drawClocks() {
  const now = new Date();
  CLOCKS.forEach(([name, tz], i) => {
    let hh = 0,
      mm = 0;
    try {
      const parts = new Intl.DateTimeFormat('en-US', {timeZone: tz, hour: 'numeric', minute: 'numeric', hour12: false}).formatToParts(now);
      hh = +parts.find(p => p.type === 'hour').value % 24;
      mm = +parts.find(p => p.type === 'minute').value;
    } catch (e) {
      hh = now.getHours();
      mm = now.getMinutes();
    }
    const {ctx: x} = clockTexes[i].userData;
    x.clearRect(0, 0, 256, 300);
    x.fillStyle = '#F7F5F0';
    x.beginPath();
    x.arc(128, 120, 112, 0, Math.PI * 2);
    x.fill();
    x.lineWidth = 8;
    x.strokeStyle = '#B9A06A';
    x.stroke();
    x.fillStyle = '#2A2E35';
    for (let k = 0; k < 12; k++) {
      const a = (k / 12) * Math.PI * 2;
      x.save();
      x.translate(128, 120);
      x.rotate(a);
      x.fillRect(-3, -100, 6, k % 3 ? 10 : 18);
      x.restore();
    }
    const hand = (a, len, wd) => {
      x.save();
      x.translate(128, 120);
      x.rotate(a);
      x.fillRect(-wd / 2, -len, wd, len + 10);
      x.restore();
    };
    hand((((hh % 12) + mm / 60) / 12) * Math.PI * 2, 58, 9);
    hand((mm / 60) * Math.PI * 2, 86, 6);
    x.beginPath();
    x.arc(128, 120, 8, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = '#FFFFFF';
    x.font = `700 34px ${JP}`;
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.fillText(name, 128, 272);
    clockTexes[i].needsUpdate = true;
  });
}
{
  // 系統ごとの垂れ幕（上場銘柄の旗のように）
  GROUPS.slice(0, BASE_G).forEach((g, i) => {
    const t = canvasTex(128, 512, (x, w, h) => {
      x.fillStyle = GCOL[i];
      x.fillRect(0, 0, w, h);
      x.fillStyle = 'rgba(255,255,255,.18)';
      x.fillRect(0, 0, w, 14);
      x.fillRect(0, h - 26, w, 6);
      const txt = [...(g + '系')],
        fs = Math.min(64, 440 / txt.length);
      x.font = `900 ${fs}px ${JP}`;
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      const lum =
        parseInt(GCOL[i].slice(1, 3), 16) * 0.3 + parseInt(GCOL[i].slice(3, 5), 16) * 0.59 + parseInt(GCOL[i].slice(5, 7), 16) * 0.11;
      x.fillStyle = lum > 160 ? '#1B1B1F' : '#FFFFFF';
      txt.forEach((ch, k) => x.fillText(ch, w / 2, 40 + fs * 0.55 + k * fs * 1.02));
    });
    const s = i < 11 ? -1 : 1,
      k = i % 11;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(9, 36), std(0xffffff, {map: t, side: THREE.DoubleSide, roughness: 0.9}));
    m.position.set(s * 168, 78, HALL_Z0 + 40 + k * 40);
    m.rotation.y = (-s * Math.PI) / 2;
    /* 文字の表をフロアの真ん中へ向ける（前は裏返しに見えた。v3.43） */ scene.add(m);
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 11, 8), std(0xb9a06a, {metalness: 0.6, roughness: 0.3}));
    rod.rotation.x = Math.PI / 2;
    rod.position.set(s * 168, 96.4, HALL_Z0 + 40 + k * 40);
    scene.add(rod);
  });
}
// 指数ボード（ボードの左）：上位225銘柄の数値の平均
const idxTex = canvasTex(1024, 576, () => {});
{
  const fr = new THREE.Mesh(new THREE.BoxGeometry(64, 38, 1.6), darkM);
  fr.position.set(-100, 50, BOARD_Z - 1);
  scene.add(fr);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(60, 33.75), new THREE.MeshBasicMaterial({map: idxTex}));
  m.position.set(-100, 50, BOARD_Z - 0.1);
  scene.add(m);
}
function indexValue() {
  const o = order();
  let s = 0;
  for (let i = 0; i < 225; i++) s += S.v[o[i]];
  return s / 225;
}
function drawIndex(hidden) {
  const {ctx: x} = idxTex.userData,
    W = 1024,
    H = 576;
  x.fillStyle = '#0C0E12';
  x.fillRect(0, 0, W, H);
  x.fillStyle = '#FFFFFF';
  x.textAlign = 'left';
  x.textBaseline = 'alphabetic';
  x.font = `900 52px ${JP}`;
  x.fillText('多すぎ平均', 40, 78);
  x.font = `700 24px ${JP}`;
  x.fillStyle = '#9AA3B2';
  x.fillText('上位225銘柄の数値の平均', 44, 116);
  const hist = (S && S.idxHist) || [];
  if (hidden || !hist.length) {
    x.font = `700 40px ${JP}`;
    x.fillStyle = '#8A8A90';
    x.fillText(hidden ? '対戦中は表示しません' : '—', 44, 220);
  } else {
    const v = hist[hist.length - 1],
      pv = hist.length > 1 ? hist[hist.length - 2] : v,
      d = v - pv;
    x.font = `700 96px ${SG}`;
    x.fillStyle = '#FFFFFF';
    x.fillText(v.toLocaleString('ja-JP', {minimumFractionDigits: 2, maximumFractionDigits: 2}), 40, 230);
    x.font = `700 40px ${SG}`;
    x.fillStyle = d > 0 ? '#3BEA7E' : d < 0 ? '#FF5252' : '#8A8A90';
    x.fillText((d > 0 ? '▲' : d < 0 ? '▼' : '±') + Math.abs(d).toFixed(2), 46, 290);
    const pts = hist.slice(-40),
      lo = Math.min(...pts) - 5,
      hi = Math.max(...pts) + 5,
      cx0 = 40,
      cy0 = 330,
      cw = W - 80,
      ch = 200;
    x.strokeStyle = '#1F2A36';
    x.lineWidth = 2;
    for (let i = 0; i <= 4; i++) {
      x.beginPath();
      x.moveTo(cx0, cy0 + (ch * i) / 4);
      x.lineTo(cx0 + cw, cy0 + (ch * i) / 4);
      x.stroke();
    }
    x.strokeStyle = '#5AAEFF';
    x.lineWidth = 5;
    x.beginPath();
    pts.forEach((p, i) => {
      const px = cx0 + (pts.length > 1 ? i / (pts.length - 1) : 1) * cw,
        py = cy0 + ch - ((p - lo) / (hi - lo)) * ch;
      i ? x.lineTo(px, py) : x.moveTo(px, py);
    });
    x.stroke();
  }
  ledDots(x, W, H, 4);
  idxTex.needsUpdate = true;
}
