// 手札の並べ方（自分・相手）

let B = null; // 対戦中の状態
function handSize() {
  return Math.min((((innerWidth * 0.92) / (4 * 1.06)) * CH) / CW, innerHeight * 0.48);
} // 手札のカードの高さ（px）：4枚で画面の幅の約9割。高さは画面の48%まで
const handNarrow = () => innerWidth <= 700 && innerHeight > innerWidth; // スマホの縦長の画面
let fanSlots = []; // スマホの扇：各カードの場所（画面の x）。指をすべらせて選ぶのに使う
function handTargetsFan() {
  // スマホ：大きめのカードを、画面の下の外にかなめがある扇に並べる（右のカードが上。左上の略称はどれも見える）。
  // 選んだカードは扇の上、画面の真ん中に大きく出し、扇のその場所は空けておく
  const W = innerWidth,
    H = innerHeight,
    cw = Math.min(W * 0.38, (H * 0.27 * CW) / CH),
    ch = (cw * CH) / CW;
  const n = B.pHand.length,
    R = W * 1.35,
    cy = -H / 2 + ch * 0.22,
    piv = cy - R;
  let lo = 0,
    hi = 0.5;
  for (let it = 0; it < 20; it++) {
    const t = (lo + hi) / 2;
    if (R * Math.sin(t) + (cw / 2) * Math.cos(t) + (ch / 2) * Math.sin(t) <= W / 2 - 4) lo = t;
    else hi = t;
  } // 端のカードの上の角が画面に入るいちばん大きな傾き
  const step = n > 1 ? Math.min(0.17, (2 * lo) / (n - 1)) : 0;
  fanSlots = [];
  const ts = B.pHand.map((e, j) => {
    const k = 1 + (sizeOf(e.id) - 1) * 0.3,
      th = (j - (n - 1) / 2) * step;
    let y = piv + R * Math.cos(th);
    fanSlots.push(W / 2 + (R + ch * 0.3) * Math.sin(th));
    if (e === B.hover && e !== B.sel) y += ch * 0.08;
    return {p: new V3(R * Math.sin(th), y, j * 6), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, -th)), s: (ch * k) / CH};
  });
  if (B.sel) {
    const ww = Math.min(W * 0.64, (H * 0.42 * CW) / CH),
      hh = (ww * CH) / CW;
    let yc = cy + ch / 2 + 14 + hh / 2;
    yc = Math.min(yc, H / 2 - 150 - hh / 2); // 上のメッセージにかからない
    ts[B.pHand.indexOf(B.sel)] = {p: new V3(0, yc, 200), q: new THREE.Quaternion(), s: hh / CH};
  }
  handTop = cy + ch / 2 + H / 2;
  handCardS = ch / CH; // 扇のいちばん上（画面の下から px）、扇のカードの大きさ
  return ts;
}
let handTop = 0,
  handCardS = 1;
function handTargets() {
  // 画面の下に並べる。下のほうは画面の外（見えるのは約63%）。選んだカードは全体が見える高さまで上げ、小さい画面では大きくする
  if (handNarrow()) return handTargetsFan();
  const n = B.pHand.length,
    W = innerWidth,
    H = innerHeight,
    ch = handSize(),
    cw = (ch * CW) / CH;
  const sp = n > 1 ? Math.min(cw * 1.06, (W * 0.94 - cw) / (n - 1)) : 0;
  return B.pHand
    .map((e, i) => {
      const k = 1 + (sizeOf(e.id) - 1) * 0.3,
        off = i - (n - 1) / 2;
      let hh = ch * k,
        x = off * sp,
        y = -H / 2 + hh * 0.13,
        rot = -off * 0.035,
        zz = i * 6;
      if (e === B.sel) {
        const big = Math.max(1.08, Math.min(1.8, (H * 0.5) / hh));
        hh *= big;
        const ww = (hh * CW) / CH;
        x = Math.max(-W / 2 + ww / 2 + 6, Math.min(W / 2 - ww / 2 - 6, x));
        y = -H / 2 + hh / 2 + Math.min(16, H * 0.02);
        rot = 0;
        zz += 100;
      } else if (e === B.hover) y += hh * 0.1;
      return {p: new V3(x, y, zz), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, rot)), s: hh / CH};
    })
    .map((t, i, a) => {
      if (i === 0) {
        handTop = ch * 0.63;
        handCardS = ch / CH;
      }
      return t;
    });
}
function camF() {
  camera.updateMatrixWorld();
  return innerHeight / 2 / Math.tan((camera.fov * Math.PI) / 360);
} // 視線の方向に1離れたところで、空間の1が何 px に見えるか
function toOverlay(m) {
  // 空間のカードを、見た目の位置・大きさ・向きのまま画面の手札へ移す
  const f = camF(),
    wp = m.getWorldPosition(new V3()),
    ws = m.getWorldScale(new V3()).x,
    wq = m.getWorldQuaternion(new THREE.Quaternion());
  const c = wp.applyMatrix4(camera.matrixWorldInverse),
    d = Math.max(0.3, -c.z);
  if (m.parent) m.parent.remove(m);
  handLayer.add(m);
  m.position.set((c.x / d) * f, (c.y / d) * f - handLayer.position.y, 300);
  m.scale.setScalar((ws * f) / d);
  m.quaternion.copy(camera.quaternion).invert().multiply(wq);
}
function toWorld(m) {
  // 画面の手札のカードを、見た目の位置・大きさ・向きのまま空間へ移す（このあと机へ飛ぶ）
  if (m.parent !== handLayer) {
    scene.attach(m);
    return;
  }
  const f = camF(),
    ws = sizeOf(m.userData.id),
    d = (ws * f) / m.scale.x,
    sx = m.position.x,
    sy = m.position.y + handLayer.position.y;
  const p = new V3((sx / f) * d, (sy / f) * d, -d).applyQuaternion(camera.quaternion).add(camera.position),
    q = camera.quaternion.clone().multiply(m.quaternion);
  handLayer.remove(m);
  scene.add(m);
  m.position.copy(p);
  m.quaternion.copy(q);
  m.scale.setScalar(ws);
}
const cpuRig = new THREE.Group();
cpuRig.position.set(0, 1.7, TABLE_Z - TL / 2 - 1.7);
cpuRig.rotation.set(-0.12, Math.PI, 0);
scene.add(cpuRig);
const CPU_PIV = new V3(0, -0.46, 0),
  CPU_CS = 1,
  CPU_G = 0.07; // CPU は手袋の手でカードを扇に広げて持つ（扇のかなめ＝手で持つところ）
function cpuTargets() {
  const n = B.cHand.length;
  return B.cHand.map((e, i) => {
    const k = 1 + (sizeOf(e.id) - 1) * 0.3,
      d = (CH * CPU_CS * k) / 2 + 0.03,
      th = (i - (n - 1) / 2) * 0.5;
    return {
      p: new V3(CPU_PIV.x - Math.sin(th) * d, CPU_PIV.y + Math.cos(th) * d, 0.006 + i * 0.006),
      q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, th)),
      s: CPU_CS * k
    };
  });
} /* 大きさは自分の手札と同じくらいの差（v2.88） */
const HAND_ROLL = 0.58; // トランプのように4本指を斜め上へ：手を内へ傾ける角度（約33°。腕が体の外から来る向き）
const CPU_HAND_X = 4.8,
  CPU_HAND_Y = -1.0; // CPU は両手を並べて扇の下をつかむ：かなめから左右の手までの距離・上下（手袋の cm）
function placeCpuGlove() {
  // 右手（gloveC）と左手（gloveC2：右手の左右反転）を、扇のかなめの左右に並べる
  if (!gloveC) return;
  const g = CPU_G,
    y0 = CPU_PIV.y + 0.03;
  [
    [gloveC, 1],
    [gloveC2, -1]
  ].forEach(([m, sd]) => {
    if (m.parent !== cpuRig) cpuRig.add(m);
    m.scale.set(sd * g, g, g);
    m.rotation.set(0, 0, sd * HAND_ROLL); // 右手は指が左上、左手は右上を向く
    m.position.set(CPU_PIV.x + sd * (CPU_HAND_X - GLOVE_GRIP[0]) * g, y0 + (CPU_HAND_Y - GLOVE_GRIP[1]) * g, -GLOVE_GRIP[2] * g);
  });
}
function layoutCPU() {
  cpuTargets().forEach((t, i) => tween(B.cHand[i].mesh, t, 300));
}
