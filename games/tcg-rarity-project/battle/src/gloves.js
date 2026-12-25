// 手袋の形（計算で作る）

// 作り方は「手袋をはめた手を作るプロンプト」に従う：距離関数（SDF）を smooth min でつないだ1つの形を、
// 0.25cm 間隔の格子で Surface Nets にして、頂点を面に寄せ、法線は勾配から取り、三角形の向きを法線にそろえる。
// ポーズはトランプの持ち方：カードの下のほうをつかむ。手のひらはカードの下で後ろへ傾き、指はカードの裏で丸めて指先で押さえ、
// 親指はカードの表で下のほうを押さえる。手首は持つ人の側の下へ抜ける。
// 形は「手の座標」（右手・単位 cm。+y は指の方向、+z は手のひら側）で作り、ALPHA だけ後ろへ傾けて「カードの座標」に置く。
// カードの座標：+x は持つ人から見て右、+y は上、+z は持つ人の側。カードは z=0 の面に表を +z に向けて持ち、下の辺の真ん中が原点。
const GLOVE_GRIP = [0, 0, 0]; // 持っているカードの下の辺の真ん中が来る位置
const GLOVE_POSE = {
  alpha: 0.7,
  knuckle: [0.5, -1.6, -3.2],
  curl: [0.55, 1.0, 0.3],
  back: 0.15,
  thumb: [
    [3.3, -3.2, 2.2],
    [2.9, -0.4, 1.45],
    [1.8, 1.8, 1.18]
  ]
};
/** 手袋の形を計算する。1秒くらいかかるので、小分けに進められるように、こまめに yield で手を止める。できあがった形は最後に返す */
function* gloveSteps(POSE = GLOVE_POSE) {
  const smin = (a, b, k) => {
    const h = Math.max(k - Math.abs(a - b), 0) / k;
    return Math.min(a, b) - (h * h * k) / 4;
  };
  const smax = (a, b, k) => -smin(-a, -b, k);
  const sstep = t => {
    t = Math.max(0, Math.min(1, t));
    return t * t * (3 - 2 * t);
  };
  const ell = (cx, cy, cz, rx, ry, rz) => (x, y, z) => {
    const px = (x - cx) / rx,
      py = (y - cy) / ry,
      pz = (z - cz) / rz,
      k0 = Math.hypot(px, py, pz),
      k1 = Math.hypot(px / rx, py / ry, pz / rz);
    return k1 === 0 ? -Math.min(rx, ry, rz) : (k0 * (k0 - 1)) / k1;
  };
  const rcone = (a, b, r1, r2) => {
    // Inigo Quilez の sdRoundCone（向きは自由）
    const bax = b[0] - a[0],
      bay = b[1] - a[1],
      baz = b[2] - a[2],
      l2 = bax * bax + bay * bay + baz * baz,
      rr = r1 - r2,
      a2 = l2 - rr * rr,
      il2 = 1 / l2;
    return (x, y, z) => {
      const pax = x - a[0],
        pay = y - a[1],
        paz = z - a[2],
        yy = pax * bax + pay * bay + paz * baz,
        zz = yy - l2;
      const xx = pax * l2 - bax * yy,
        xy = pay * l2 - bay * yy,
        xz = paz * l2 - baz * yy,
        x2 = xx * xx + xy * xy + xz * xz,
        y2 = yy * yy * l2,
        z2 = zz * zz * l2,
        k = Math.sign(rr) * rr * rr * x2;
      if (Math.sign(zz) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
      if (Math.sign(yy) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
      return (Math.sqrt(x2 * a2 * il2) + yy * rr) * il2 - r1;
    };
  };
  // 関節の角度から指の点を出す（曲げは +z 側＝カードのほう、開きは x）
  const chain = (p0, lens, flex, spread) => {
    const pts = [p0];
    let ang = 0,
      [x, y, z] = p0;
    lens.forEach((l, i) => {
      ang += flex[i];
      x += Math.sin(spread) * l * Math.cos(ang);
      y += Math.cos(spread) * l * Math.cos(ang);
      z += l * Math.sin(ang);
      pts.push([x, y, z]);
    });
    return pts;
  };
  // 袖口・手首・手のひら・甲を、1本の「断面が楕円の筒」として作る（断面の幅と厚みを y にそってなめらかに変える）。
  // 部品をつなぐ境目がもともとないので、手首や手のひらに段差や線ができない。
  const PZ = -1.75,
    TILT = 0.13; // 手のひらは上（指の付け根）ほどカードから離れるように少し後ろへ傾ける
  const PZy = y => PZ - TILT * Math.max(0, y);
  const key = (y, ks) => {
    // Catmull-Rom の曲線でなめらかにつなぐ（断面の変わり目に陰の段がでないように）
    const n = ks.length;
    if (y <= ks[0][0]) return ks[0][1];
    if (y >= ks[n - 1][0]) return ks[n - 1][1];
    let i = 1;
    while (y > ks[i][0]) i++;
    const p0 = ks[Math.max(0, i - 2)],
      p1 = ks[i - 1],
      p2 = ks[i],
      p3 = ks[Math.min(n - 1, i + 1)],
      h = p2[0] - p1[0],
      t = (y - p1[0]) / h;
    const m1 = ((p2[1] - p0[1]) / (p2[0] - p0[0] || 1)) * h,
      m2 = ((p3[1] - p1[1]) / (p3[0] - p1[0] || 1)) * h,
      t2 = t * t,
      t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * p1[1] + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * p2[1] + (t3 - t2) * m2;
  };
  const WID = [
    [-5.8, 3.2],
    [-2.5, 2.95],
    [-0.4, 2.72],
    [2.6, 3.5],
    [5.6, 3.85],
    [8.2, 3.95]
  ]; // 半分の幅
  const THK = [
    [-5.8, 1.82],
    [-2.5, 1.62],
    [-0.4, 1.48],
    [2.6, 1.42],
    [5.6, 1.3],
    [8.2, 1.18]
  ]; // 半分の厚み
  const CXS = [
    [-5.8, 0.2],
    [-0.4, 0.2],
    [4, 0.3],
    [8.2, 0.25]
  ];
  const body = (x, y, z, shrink = 0) => {
    const rx = key(y, WID) - shrink,
      rz = key(y, THK) - shrink,
      px = (x - key(y, CXS)) / rx,
      pz = (z - PZy(y) + 0.03 * (x - 0.25) ** 2) / rz;
    const k0 = Math.hypot(px, pz),
      k1 = Math.hypot(px / rx, pz / rz);
    return (k0 * (k0 - 1)) / k1;
  };
  const knuckleBar = rcone([-2.5, 7.75, PZy(7.75) + 0.1], [2.5, 8.4, PZy(8.4) + 0.15], 1.0, 0.98);
  const ellR = (cx, cy, cz, rx, ry, rz, ang) => {
    const c = Math.cos(ang),
      s = Math.sin(ang),
      f = ell(0, 0, 0, rx, ry, rz);
    return (x, y, z) => {
      const dx = x - cx,
        dy = y - cy;
      return f(c * dx + s * dy, -s * dx + c * dy, z - cz);
    };
  };
  const thenar = ellR(2.95, 3.1, PZy(3.1) + 0.55, 1.45, 2.5, 1.05, -0.38); // 親指のつけ根のふくらみ（親指の骨の向きにそろえる）
  const hypo = ell(-2.35, 3.5, PZy(3.5) + 0.35, 1.05, 2.7, 0.9); // 小指側のふくらみ
  // ---- 置き方（手の座標 → カードの座標）----
  const ALPHA = POSE.alpha,
    ca = Math.cos(ALPHA),
    sa = Math.sin(ALPHA);
  const rotC = (x, y, z) => [x, y * ca + z * sa, -y * sa + z * ca]; // 手 → カード（向きだけ）
  const KH = [0.8, 8.95, PZy(8.95) + 0.15],
    KR = rotC(...KH),
    TR = [POSE.knuckle[0] - KH[0], POSE.knuckle[1] - KR[1], POSE.knuckle[2] - KR[2]];
  const toC = p => {
    const r = rotC(...p);
    return [r[0] + TR[0], r[1] + TR[1], r[2] + TR[2]];
  };
  const toH = (x, y, z) => {
    const X = x - TR[0],
      Y = y - TR[1],
      Z = z - TR[2];
    return [X, Y * ca - Z * sa, Y * sa + Z * ca];
  };
  // 4本の指：x, 付け根のy, 太さ, [基節, 中節, 末節], 開き
  const FING = [
    [2.6, 8.6, 0.93, [3.9, 2.3, 1.85], 0.07],
    [0.8, 8.95, 0.97, [4.25, 2.6, 1.95], 0.01],
    [-1.02, 8.65, 0.92, [4.0, 2.45, 1.85], -0.06],
    [-2.72, 7.95, 0.82, [3.15, 1.9, 1.65], -0.14]
  ];
  const CURL = POSE.curl,
    BACK = POSE.back; // 付け根・第2関節・第1関節の曲げの割合、指先を止めるカードの裏からの距離
  const fingerInfo = [];
  const fingers = FING.map(([fx, fy, r, lens, sp], fi) => {
    // 指を丸めていき、どこかがカードの裏（z=0）の BACK 手前に届いたところで止める
    const base = [fx, fy, PZy(fy) + 0.15],
      R = [r * 1.04, r * 0.97, r * 0.91, r * 0.8];
    const ptsAt = k =>
      chain(
        base,
        lens,
        CURL.map(a => a * k * (fi === 3 ? 1.08 : 1)),
        sp
      ).map(toC);
    const ok = k => ptsAt(k).every((p, i) => p[2] + R[i] <= -BACK);
    let lo = 0;
    while (lo < 3 && ok(lo + 0.02)) lo += 0.02;
    let hi = lo + 0.02;
    for (let it = 0; it < 25; it++) {
      const m = (lo + hi) / 2;
      if (ok(m)) lo = m;
      else hi = m;
    }
    const P = ptsAt(lo);
    fingerInfo.push({k: +lo.toFixed(2), tipY: +P[3][1].toFixed(2)});
    const s1 = rcone(P[0], P[1], R[0], R[1]),
      s2 = rcone(P[1], P[2], R[1], R[2]),
      s3 = rcone(P[2], P[3], R[2], R[3]);
    return (x, y, z) => Math.min(Math.min(s1(x, y, z), s2(x, y, z)), s3(x, y, z));
  });
  const knuckles = FING.map(([fx, fy, r]) => ell(fx, fy - 0.15, PZy(fy) - 0.75, r * 0.62, r * 0.52, r * 0.38)); // 甲の側の節（手の座標）
  // 親指：手首に近い親指側（カードの手前の下）から上がって、カードの表で下のほうを腹で押さえる
  const T0 = toC([2.4, 1.5, PZ + 0.45]),
    TH = POSE.thumb,
    T1 = TH[0],
    T2 = TH[1],
    T3 = TH[2];
  const th1 = rcone(T0, T1, 1.22, 0.99),
    th2 = rcone(T1, T2, 0.99, 0.92),
    th3 = rcone(T2, T3, 0.92, 0.8);
  // 袖口の空洞：同じ筒を細くしたもので、袖口から削る（中は暗い）
  const hollowH = (x, y, z) => smax(body(x, y, z, 0.5), Math.max(-8 - y, y + 3.2), 0.6);
  const hollow = (x, y, z) => {
    const h = toH(x, y, z);
    return hollowH(h[0], h[1], h[2]);
  };
  const field = (x, y, z) => {
    const [hx, hy, hz] = toH(x, y, z);
    let d = smin(smax(smax(body(hx, hy, hz), hy - 8.3, 1.6), -5.8 - hy, 0.5), knuckleBar(hx, hy, hz), 1.2); // 上は指の付け根で丸く閉じ、下は袖口で切る
    d = smin(d, thenar(hx, hy, hz), 1.8);
    d = smin(d, hypo(hx, hy, hz), 1.6);
    let f = smin(fingers[0](x, y, z), knuckles[0](hx, hy, hz), 0.5);
    for (let i = 1; i < 4; i++) f = smin(f, smin(fingers[i](x, y, z), knuckles[i](hx, hy, hz), 0.5), 0.45);
    d = smin(d, f, 0.7);
    d = smin(d, smin(smin(th1(x, y, z), th2(x, y, z), 0.6), th3(x, y, z), 0.45), 1.3);
    return smax(d, -hollowH(hx, hy, hz), 0.12); // 削るときのなめらかさを小さくして、外側に輪の線がでないように
  };
  // 格子の範囲：粗い格子で形のある所を探してから、細かい格子（0.2cm）で Surface Nets
  let bx0 = 99,
    by0 = 99,
    bz0 = 99,
    bx1 = -99,
    by1 = -99,
    bz1 = -99;
  for (let x = -9; x <= 9; x += 0.5)
    for (let y = -16; y <= 12; y += 0.5) {
      for (let z = -11; z <= 9; z += 0.5)
        if (field(x, y, z) < 0.35) {
          bx0 = Math.min(bx0, x);
          bx1 = Math.max(bx1, x);
          by0 = Math.min(by0, y);
          by1 = Math.max(by1, y);
          bz0 = Math.min(bz0, z);
          bz1 = Math.max(bz1, z);
        }
      yield;
    }
  const H = 0.2,
    X0 = bx0 - 0.8,
    Y0 = by0 - 0.8,
    Z0 = bz0 - 0.8,
    NX = Math.ceil((bx1 - bx0 + 1.6) / H) + 1,
    NY = Math.ceil((by1 - by0 + 1.6) / H) + 1,
    NZ = Math.ceil((bz1 - bz0 + 1.6) / H) + 1;
  const F = new Float32Array(NX * NY * NZ),
    at = (i, j, k) => i + NX * (j + NY * k);
  for (let k = 0; k < NZ; k++)
    for (let j = 0; j < NY; j++) {
      for (let i = 0; i < NX; i++) F[at(i, j, k)] = field(X0 + i * H, Y0 + j * H, Z0 + k * H);
      yield;
    }
  const CX = NX - 1,
    CY = NY - 1,
    cell = new Int32Array(CX * CY * (NZ - 1)).fill(-1),
    cAt = (i, j, k) => i + CX * (j + CY * k);
  const P = [],
    E = [
      [0, 1],
      [2, 3],
      [4, 5],
      [6, 7],
      [0, 2],
      [1, 3],
      [4, 6],
      [5, 7],
      [0, 4],
      [1, 5],
      [2, 6],
      [3, 7]
    ],
    v = new Float32Array(8);
  for (let k = 0; k < NZ - 1; k++) {
    yield;
    for (let j = 0; j < CY; j++)
      for (let i = 0; i < CX; i++) {
        let m = 0;
        for (let n = 0; n < 8; n++) {
          v[n] = F[at(i + (n & 1), j + ((n >> 1) & 1), k + ((n >> 2) & 1))];
          if (v[n] < 0) m |= 1 << n;
        }
        if (m === 0 || m === 255) continue;
        let sx = 0,
          sy = 0,
          sz = 0,
          c = 0;
        for (const [a, b] of E) {
          if (v[a] < 0 === v[b] < 0) continue;
          const t = v[a] / (v[a] - v[b]);
          sx += (a & 1) + t * ((b & 1) - (a & 1));
          sy += ((a >> 1) & 1) + t * (((b >> 1) & 1) - ((a >> 1) & 1));
          sz += ((a >> 2) & 1) + t * (((b >> 2) & 1) - ((a >> 2) & 1));
          c++;
        }
        cell[cAt(i, j, k)] = P.length / 3;
        P.push(X0 + (i + sx / c) * H, Y0 + (j + sy / c) * H, Z0 + (k + sz / c) * H);
      }
  }
  const T = [];
  const quad = (a, b, c, d) => {
    if (a < 0 || b < 0 || c < 0 || d < 0) return;
    T.push(a, b, c, a, c, d);
  };
  for (let k = 1; k < NZ - 1; k++) {
    yield;
    for (let j = 1; j < NY - 1; j++)
      for (let i = 1; i < NX - 1; i++) {
        const s0 = F[at(i, j, k)] < 0;
        if (i < CX && s0 !== F[at(i + 1, j, k)] < 0)
          quad(cell[cAt(i, j - 1, k - 1)], cell[cAt(i, j, k - 1)], cell[cAt(i, j, k)], cell[cAt(i, j - 1, k)]);
        if (j < CY && s0 !== F[at(i, j + 1, k)] < 0)
          quad(cell[cAt(i - 1, j, k - 1)], cell[cAt(i, j, k - 1)], cell[cAt(i, j, k)], cell[cAt(i - 1, j, k)]);
        if (k < NZ - 1 && s0 !== F[at(i, j, k + 1)] < 0)
          quad(cell[cAt(i - 1, j - 1, k)], cell[cAt(i, j - 1, k)], cell[cAt(i, j, k)], cell[cAt(i - 1, j, k)]);
      }
  }
  // 頂点を面に寄せて（2回）、法線は勾配から
  const e = H * 0.16,
    grad = (x, y, z) =>
      [field(x + e, y, z) - field(x - e, y, z), field(x, y + e, z) - field(x, y - e, z), field(x, y, z + e) - field(x, y, z - e)].map(
        g => g / (2 * e)
      );
  const nV = P.length / 3,
    N = new Float32Array(nV * 3),
    C = new Float32Array(nV * 3);
  for (let n = 0; n < nV; n++) {
    if (n % 32 === 0) yield;
    let x = P[n * 3],
      y = P[n * 3 + 1],
      z = P[n * 3 + 2];
    for (let it = 0; it < 2; it++) {
      const d = field(x, y, z),
        g = grad(x, y, z),
        g2 = g[0] * g[0] + g[1] * g[1] + g[2] * g[2] || 1;
      x -= (d * g[0]) / g2;
      y -= (d * g[1]) / g2;
      z -= (d * g[2]) / g2;
    }
    P[n * 3] = x;
    P[n * 3 + 1] = y;
    P[n * 3 + 2] = z;
    const g = grad(x, y, z),
      l = Math.hypot(g[0], g[1], g[2]) || 1;
    N[n * 3] = g[0] / l;
    N[n * 3 + 1] = g[1] / l;
    N[n * 3 + 2] = g[2] / l;
    const b = 0.2 + 0.8 * sstep((hollow(x, y, z) - 0.05) / 0.4);
    C[n * 3] = C[n * 3 + 1] = C[n * 3 + 2] = b; // 袖口の中ほど暗い
  }
  // 三角形の向きを法線にそろえる
  let flipped = 0;
  for (let t = 0; t < T.length; t += 3) {
    const a = T[t] * 3,
      b = T[t + 1] * 3,
      c = T[t + 2] * 3;
    const ux = P[b] - P[a],
      uy = P[b + 1] - P[a + 1],
      uz = P[b + 2] - P[a + 2],
      wx = P[c] - P[a],
      wy = P[c + 1] - P[a + 1],
      wz = P[c + 2] - P[a + 2];
    const fx = uy * wz - uz * wy,
      fy = uz * wx - ux * wz,
      fz = ux * wy - uy * wx;
    if (fx * (N[a] + N[b] + N[c]) + fy * (N[a + 1] + N[b + 1] + N[c + 1]) + fz * (N[a + 2] + N[b + 2] + N[c + 2]) < 0) {
      const s = T[t + 1];
      T[t + 1] = T[t + 2];
      T[t + 2] = s;
      flipped++;
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
  g.setAttribute('color', new THREE.BufferAttribute(C, 3));
  g.setIndex(T);
  g.computeBoundingSphere();
  g.computeBoundingBox();
  g.userData = {verts: nV, tris: T.length / 3, flipped, fingers: fingerInfo, grid: [NX, NY, NZ]};
  return g;
}

const gloveMatC = new THREE.MeshStandardMaterial({color: 0x9ea2a9, roughness: 0.68, metalness: 0, vertexColors: true}); // CPU の手袋
let gloveC = null,
  gloveC2 = null; // 手袋はCPUだけ（自分の手札は画面に直接出すので手袋はない）
let gloveWork = null; // 計算の途中
/** ms だけ計算を進める。終わったら手袋を作る。まちがいが出たら、手袋なしで続ける */
function workGloves(ms) {
  const end = performance.now() + ms;
  try {
    let r;
    do r = gloveWork.next();
    while (!r.done && performance.now() < end);
    if (!r.done) return;
    gloveC = new THREE.Mesh(r.value, gloveMatC);
    gloveC2 = new THREE.Mesh(r.value, gloveMatC);
    gloveC.visible = gloveC2.visible = false;
    gloveC.castShadow = gloveC2.castShadow = true;
  } catch (e) {
    console.error(e);
  }
  gloveWork = null;
}
/** タイトルを出したあと、動きがつかえないように少しずつ計算する（v3.60。前は、終わるまでタイトルが出なかった） */
function startGloves() {
  gloveWork = gloveSteps();
  const go = () => {
    if (!gloveWork) return;
    workGloves(6);
    setTimeout(go, 10);
  };
  setTimeout(go, 600);
}
/** 手袋が要る場面。計算が終わっていなければ、ここで残りを全部すませる */
function needGloves() {
  if (gloveWork) workGloves(Infinity);
}
