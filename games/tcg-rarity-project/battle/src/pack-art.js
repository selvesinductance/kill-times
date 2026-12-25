// パックの袋の絵

// パックの絵（王道の銀の袋。v2.27）。絵の座標は 300×480。上下はギザギザの封、TEAR の高さに破る線
const PW0 = 300,
  PH0 = 480,
  SEAL = 34,
  TEAR = 52;
const PACK_IDS = ['ウルトラレア', 'シークレットレア', 'ゴッドレア', 'スーパーレア', 'ホロレア']
  .map(n => CARDS.findIndex(c => c[1] === n))
  .filter(i => i >= 0);
const c01 = v => Math.max(0, Math.min(1, v));
function packPath(x) {
  const t = 10,
    d = 5;
  x.beginPath();
  x.moveTo(0, d);
  for (let i = 0; i < PW0; i += t) {
    x.lineTo(i + t / 2, 0);
    x.lineTo(i + t, d);
  }
  x.lineTo(PW0, PH0 - d);
  for (let i = PW0; i > 0; i -= t) {
    x.lineTo(i - t / 2, PH0);
    x.lineTo(i - t, PH0 - d);
  }
  x.closePath();
}
const packArtC = {};
let packFx = null,
  backCv = null;
function packArt(n = 10) {
  // n枚入りの袋の絵。1回だけ描いておく（2倍の細かさ）
  if (packArtC[n]) return packArtC[n];
  const k = 2,
    cv = document.createElement('canvas');
  cv.width = PW0 * k;
  cv.height = PH0 * k;
  const fl =
    document.fonts && document.fonts.load
      ? Promise.all([
          document.fonts.load(`900 44px "Noto Sans JP"`, 'トレーディングカードゲーム、でもレアリティが多すぎる0123456789枚入り'),
          document.fonts.load(`700 11px "Noto Sans JP"`, '全1,111種類ブースターパックここから開ける'),
          document.fonts.load(`700 40px "Space Grotesk"`, 'TCG'),
          document.fonts.load(`900 11.5px "Noto Sans JP"`, 'でもレアリティが多すぎる')
        ])
      : Promise.resolve();
  packArtC[n] = Promise.race([Promise.all([fl, ...PACK_IDS.map(id => fontsFor(fontText(id)))]), wait(3000)])
    .catch(() => {})
    .then(() => {
      drawPackArt(cv.getContext('2d'), k, n);
      return cv;
    });
  return packArtC[n];
}
let PACK_V = 'E'; // パックの絵の案（A 扇 / B 大きな1枚 / C 略号の雨 / D 黒い帯 / E 略号の雨＋裏の扇）。いまは E（v2.28）
function packCard(x, k, id, cx, cy, s, deg, pivotBottom = true, glow) {
  // カードの絵（裏の数値は隠す）を置く
  const kc = s * k,
    c = document.createElement('canvas');
  c.width = Math.round(250 * kc);
  c.height = Math.round(350 * kc);
  drawCard(c.getContext('2d'), id, {k: kc, hidden: true});
  const w = 250 * s,
    h = 350 * s;
  x.save();
  x.translate(cx, cy);
  x.rotate((deg * Math.PI) / 180);
  x.shadowColor = glow || 'rgba(0,0,0,.35)';
  x.shadowBlur = (glow ? 22 : 8) * k;
  x.shadowOffsetY = glow ? 0 : 3 * k;
  x.drawImage(c, -w / 2, pivotBottom ? -h : -h / 2, w, h);
  x.restore();
}
function goldText(x, k, t, cx, y, s, lw = 10) {
  // 黒い太い縁取り＋金のグラデーション
  x.font = `900 ${s}px ${JP}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.lineJoin = 'round';
  x.save();
  x.shadowColor = 'rgba(0,0,0,.35)';
  x.shadowBlur = 6 * k;
  x.shadowOffsetY = 3 * k;
  x.lineWidth = lw;
  x.strokeStyle = '#1B1B1F';
  x.strokeText(t, cx, y);
  x.restore();
  const g = x.createLinearGradient(0, y - s / 2, 0, y + s / 2);
  g.addColorStop(0, '#FFF6C2');
  g.addColorStop(0.45, '#FFCB3D');
  g.addColorStop(0.56, '#F2A900');
  g.addColorStop(1, '#B86E00');
  x.fillStyle = g;
  x.fillText(t, cx, y);
}
function inkText(x, t, cx, y, s, w = 700, fill = '#1B1B1F', halo = '#fff') {
  x.font = `${w} ${s}px ${JP}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.lineJoin = 'round';
  if (halo) {
    x.lineWidth = 4;
    x.strokeStyle = halo;
    x.strokeText(t, cx, y);
  }
  x.fillStyle = fill;
  x.fillText(t, cx, y);
}
function badge10(x, cx, cy, n = 10) {
  x.fillStyle = '#1B1B1F';
  rr(x, cx - 58, cy - 15, 116, 30, 9);
  x.fill();
  x.strokeStyle = '#FFC857';
  x.lineWidth = 1.5;
  rr(x, cx - 55, cy - 12, 110, 24, 7);
  x.stroke();
  inkText(x, n + '枚入り', cx, cy + 0.5, 16, 900, '#FFC857', null);
}
function rays(x, cx, cy, n = 12, a = 0.3) {
  x.save();
  x.translate(cx, cy);
  x.globalAlpha = a;
  x.fillStyle = '#fff';
  for (let i = 0; i < n; i++) {
    x.rotate((Math.PI * 2) / n);
    x.beginPath();
    x.moveTo(0, 0);
    x.lineTo(-34, -400);
    x.lineTo(34, -400);
    x.closePath();
    x.fill();
  }
  x.restore();
  const g = x.createRadialGradient(cx, cy, 10, cx, cy, 190);
  g.addColorStop(0, 'rgba(255,255,255,.8)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, PW0, PH0);
}
function drawPackArt(x, k, n = 10) {
  x.save();
  x.setTransform(k, 0, 0, k, 0, 0);
  packPath(x);
  x.clip();
  let g = x.createLinearGradient(0, 0, PW0, 0); // 銀の地（たての光の筋）
  [
    [0, '#767B83'],
    [0.07, '#C4C8CE'],
    [0.18, '#F3F5F7'],
    [0.3, '#A9AEB5'],
    [0.46, '#E4E7EA'],
    [0.6, '#979CA4'],
    [0.76, '#EDEFF1'],
    [0.9, '#B2B7BE'],
    [1, '#7B8088']
  ].forEach(([o, c]) => g.addColorStop(o, c));
  x.fillStyle = g;
  x.fillRect(0, 0, PW0, PH0);
  x.save();
  x.globalAlpha = 0.07;
  x.translate(PW0 / 2, PH0 / 2);
  x.rotate(-0.5); // 斜めの細い虹の筋（ホログラム）
  for (let i = -45; i < 45; i++) {
    x.fillStyle = `hsl(${(((i * 47) % 360) + 360) % 360},90%,60%)`;
    x.fillRect(i * 9, -520, 4, 1040);
  }
  x.restore();
  const I = PACK_IDS;
  const abbrRain = () => {
    // 1,111種類の略号を地いっぱいに散らす
    const r = seeded(2027);
    x.save();
    x.translate(PW0 / 2, PH0 / 2);
    x.rotate(-0.21);
    x.font = `700 15px ${SG}`;
    x.textAlign = 'left';
    x.textBaseline = 'middle';
    for (let yy = -300; yy < 300; yy += 19) {
      let xx = -260 + (Math.abs(yy) % 38 ? 0 : 20);
      while (xx < 260) {
        const c = CARDS[Math.floor(r() * N)],
          t = c[0];
        x.globalAlpha = 0.5 + r() * 0.35;
        x.fillStyle = c[2][0] === '@' ? '#8A8A92' : c[2];
        x.fillText(t, xx, yy);
        xx += x.measureText(t).width + 10;
      }
    }
    x.restore();
    x.globalAlpha = 1;
    const gg = x.createLinearGradient(0, 0, 0, PH0);
    gg.addColorStop(0, 'rgba(240,242,245,.25)');
    gg.addColorStop(0.5, 'rgba(240,242,245,0)');
    gg.addColorStop(1, 'rgba(240,242,245,.35)');
    x.fillStyle = gg;
    x.fillRect(0, 0, PW0, PH0);
  };
  if (PACK_V === 'E') {
    // 略号の雨＋カードの裏の扇。タイトルは入れず、「10枚入り」は四角い札（v2.28）
    abbrRain();
    g = x.createRadialGradient(PW0 / 2, 270, 20, PW0 / 2, 270, 170);
    g.addColorStop(0, 'rgba(255,255,255,.75)');
    g.addColorStop(0.6, 'rgba(255,255,255,.35)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, PW0, PH0);
    const cs = 0.5,
      kc = cs * k,
      cw = 250 * cs,
      ch = 350 * cs,
      bc = document.createElement('canvas');
    bc.width = Math.round(250 * kc);
    bc.height = Math.round(350 * kc);
    drawBack(bc.getContext('2d'), kc);
    [-24, 24, -12, 12, 0].forEach(a => {
      x.save();
      x.translate(PW0 / 2, 352);
      x.rotate((a * Math.PI) / 180);
      x.shadowColor = 'rgba(0,0,0,.4)';
      x.shadowBlur = 9 * k;
      x.shadowOffsetY = 3 * k;
      x.drawImage(bc, -cw / 2, -ch, cw, ch);
      x.restore();
    });
    badge10(x, PW0 / 2, 408, n);
  } else if (PACK_V === 'B') {
    // 大きな1枚：ゴッドレアを大きく斜めに。ロゴは下、丸い「10枚入り」のシール
    rays(x, PW0 / 2, 205, 16, 0.26);
    packCard(x, k, I[3], 92, 214, 0.46, -18, false);
    packCard(x, k, I[0], 210, 222, 0.46, 14, false);
    packCard(x, k, I[2], PW0 / 2, 200, 0.62, -6, false, 'rgba(255,200,60,.95)');
    inkText(x, 'トレーディングカードゲーム、でも', PW0 / 2, 338, 13, 900);
    goldText(x, k, 'レアリティが', PW0 / 2, 372, 40, 9);
    goldText(x, k, '多すぎる', PW0 / 2, 416, 46, 10);
    x.save();
    x.translate(238, 98);
    x.rotate(0.22);
    x.fillStyle = '#1B1B1F';
    x.beginPath();
    x.arc(0, 0, 31, 0, 7);
    x.fill();
    const sg = x.createRadialGradient(-8, -10, 2, 0, 0, 30);
    sg.addColorStop(0, '#FFE9A0');
    sg.addColorStop(1, '#F2A900');
    x.fillStyle = sg;
    x.beginPath();
    x.arc(0, 0, 27, 0, 7);
    x.fill();
    inkText(x, '10枚', 0, -5, 17, 900, '#1B1B1F', null);
    inkText(x, '入り', 0, 12, 11, 900, '#1B1B1F', null);
    x.restore();
    inkText(x, '全1,111種類', 62, 74, 11, 700, '#2C2C33', 'rgba(255,255,255,.8)');
  } else if (PACK_V === 'C') {
    // 略号の雨：1,111種類の略号を地いっぱいに散らす。真ん中に黒い札のロゴ、大きな「1,111」
    abbrRain();
    x.save();
    x.shadowColor = 'rgba(0,0,0,.4)';
    x.shadowBlur = 10 * k;
    x.shadowOffsetY = 4 * k;
    x.fillStyle = '#1B1B1F';
    rr(x, 18, 140, 264, 150, 16);
    x.fill();
    x.restore();
    x.strokeStyle = '#FFC857';
    x.lineWidth = 1.5;
    rr(x, 23, 145, 254, 140, 12);
    x.stroke();
    inkText(x, 'トレーディングカードゲーム、でも', PW0 / 2, 172, 13, 900, '#fff', null);
    goldText(x, k, 'レアリティが', PW0 / 2, 212, 38, 6);
    goldText(x, k, '多すぎる', PW0 / 2, 256, 46, 6);
    x.font = `700 62px ${SG}`;
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.lineJoin = 'round';
    x.lineWidth = 9;
    x.strokeStyle = '#1B1B1F';
    x.strokeText('1,111', PW0 / 2, 340);
    g = x.createLinearGradient(0, 312, 0, 368);
    g.addColorStop(0, '#FFFFFF');
    g.addColorStop(0.5, '#C9CED6');
    g.addColorStop(1, '#8D939C');
    x.fillStyle = g;
    x.fillText('1,111', PW0 / 2, 340);
    inkText(x, '種類のレアリティ、ぜんぶ同じ出やすさ', PW0 / 2, 377, 11.5, 900);
    badge10(x, PW0 / 2, 410);
  } else if (PACK_V === 'D') {
    // 黒い帯：左に縦書きのロゴ、右に重なったカード
    x.fillStyle = '#1B1B1F';
    x.fillRect(0, 0, 104, PH0);
    x.save();
    x.globalAlpha = 0.9;
    x.beginPath();
    x.rect(0, 0, 104, PH0);
    x.clip();
    const r = seeded(77);
    x.font = `700 10px ${SG}`;
    x.textBaseline = 'middle';
    for (let yy = 0; yy < PH0; yy += 13) {
      let xx = (yy / 13) % 2 ? -8 : 0;
      while (xx < 104) {
        const c = CARDS[Math.floor(r() * N)];
        x.fillStyle = r() < 0.1 ? (c[2][0] === '@' ? '#C9A85C' : c[2]) : '#2C2C33';
        x.fillText(c[0], xx, yy);
        xx += x.measureText(c[0]).width + 8;
      }
    }
    x.restore();
    x.fillStyle = '#FFC857';
    x.fillRect(104, 0, 2.5, PH0);
    x.fillRect(98, 0, 1, PH0);
    const vt = 'レアリティが多すぎる',
      small = 'ァィゥェォャュョッ';
    let yy = 92;
    for (const ch of vt) {
      const sm = small.includes(ch);
      x.save();
      x.translate(52 + (sm ? 5 : 0), yy - (sm ? 6 : 0));
      goldText(x, k, ch, 0, 0, sm ? 26 : 34, 7);
      x.restore();
      yy += sm ? 26 : 35;
    }
    inkText(x, 'トレーディングカードゲーム、でも', 203, 76, 10.5, 900);
    rays(x, 205, 250, 12, 0.22);
    packCard(x, k, I[1], 190, 226, 0.42, -12, false);
    packCard(x, k, I[0], 207, 250, 0.42, 2, false);
    packCard(x, k, I[2], 222, 276, 0.42, 14, false, 'rgba(255,200,60,.9)');
    badge10(x, 203, 398);
    inkText(x, '全1,111種類 ・ ブースターパック', 203, 425, 10, 700, '#2C2C33', 'rgba(255,255,255,.8)');
  } else {
    // A 扇：上にロゴ、まん中にカードの扇、まん中から広がる光
    rays(x, PW0 / 2, 290);
    const ang = [-28, -14, 0, 14, 28];
    [0, 4, 1, 3, 2].forEach(i => {
      if (I[i] != null) packCard(x, k, I[i], PW0 / 2, 380, 0.4, ang[i]);
    });
    x.save();
    x.translate(PW0 / 2, 128);
    x.rotate(-0.05);
    inkText(x, 'トレーディングカードゲーム、でも', 0, -52, 15, 900);
    goldText(x, k, 'レアリティが', 0, -8, 42);
    goldText(x, k, '多すぎる', 0, 44, 54);
    x.restore();
    badge10(x, PW0 / 2, 407);
    inkText(x, '全1,111種類 ・ ブースターパック', PW0 / 2, 433, 10.5, 700, '#2C2C33', null);
  }
  for (const [a, b] of [
    [0, 24],
    [PW0, PW0 - 24]
  ]) {
    g = x.createLinearGradient(a, 0, b, 0);
    g.addColorStop(0, 'rgba(0,0,0,.3)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g;
    x.fillRect(Math.min(a, b), 0, 24, PH0);
  } // 袋のふくらみ
  for (const [y0, y1, yb] of [
    [0, SEAL, SEAL],
    [PH0 - SEAL, PH0, PH0 - SEAL]
  ]) {
    // 上下の封（細かいたての筋）
    x.fillStyle = 'rgba(40,44,52,.16)';
    x.fillRect(0, y0, PW0, y1 - y0);
    for (let i = 1; i < PW0; i += 3) {
      x.fillStyle = 'rgba(255,255,255,.4)';
      x.fillRect(i, y0, 1, y1 - y0);
      x.fillStyle = 'rgba(0,0,0,.1)';
      x.fillRect(i + 1, y0, 1, y1 - y0);
    }
    x.fillStyle = 'rgba(0,0,0,.25)';
    x.fillRect(0, yb - 0.75, PW0, 1.5);
    x.fillStyle = 'rgba(255,255,255,.7)';
    x.fillRect(0, yb + (y0 ? -2.25 : 0.75), PW0, 1.5);
  }
  inkText(x, 'ここから開ける', PW0 / 2, (SEAL + TEAR) / 2 + 0.5, 8.5, 700, 'rgba(30,30,36,.62)', null); // 破る線と切り込み
  x.setLineDash([5, 4]);
  x.strokeStyle = 'rgba(30,30,36,.45)';
  x.lineWidth = 1;
  x.beginPath();
  x.moveTo(12, TEAR);
  x.lineTo(PW0 - 12, TEAR);
  x.stroke();
  x.setLineDash([]);
  x.globalCompositeOperation = 'destination-out';
  x.beginPath();
  x.moveTo(0, TEAR - 4.5);
  x.lineTo(8, TEAR);
  x.lineTo(0, TEAR + 4.5);
  x.closePath();
  x.fill();
  x.beginPath();
  x.moveTo(PW0, TEAR - 4.5);
  x.lineTo(PW0 - 8, TEAR);
  x.lineTo(PW0, TEAR + 4.5);
  x.closePath();
  x.fill();
  x.globalCompositeOperation = 'source-over';
  g = x.createLinearGradient(0, 0, PW0, PH0 * 0.6);
  g.addColorStop(0, 'rgba(255,255,255,0)');
  g.addColorStop(0.32, 'rgba(255,255,255,.22)');
  g.addColorStop(0.46, 'rgba(255,255,255,0)');
  x.fillStyle = g;
  x.fillRect(0, 0, PW0, PH0); // つや
  x.restore();
  x.save();
  x.setTransform(k, 0, 0, k, 0, 0);
  packPath(x);
  x.strokeStyle = 'rgba(0,0,0,.28)';
  x.lineWidth = 1;
  x.stroke();
  x.restore();
}
function packSheen(art, hx, hy) {
  // マウスの位置に合わせて虹色と白い光を動かす
  if (!packFx) {
    packFx = document.createElement('canvas');
    packFx.width = art.width;
    packFx.height = art.height;
  }
  const x = packFx.getContext('2d'),
    W = art.width,
    H = art.height;
  x.globalCompositeOperation = 'source-over';
  x.globalAlpha = 1;
  x.clearRect(0, 0, W, H);
  x.drawImage(art, 0, 0);
  x.globalCompositeOperation = 'source-atop';
  const sh = (hx - 0.5) * W * 1.4 + (hy - 0.5) * W * 0.5,
    hues = [330, 25, 55, 130, 190, 235, 285];
  let g = x.createLinearGradient(-W * 0.6 + sh, 0, W * 1.6 + sh, H);
  for (let i = 0; i <= 21; i++) g.addColorStop(i / 21, `hsl(${hues[i % 7]},100%,62%)`);
  x.globalAlpha = 0.12;
  x.fillStyle = g;
  x.fillRect(0, 0, W, H);
  const cx = hx * W,
    cy = hy * H,
    L = W;
  g = x.createLinearGradient(cx - L, cy - L * 0.6, cx + L, cy + L * 0.6);
  g.addColorStop(0, 'rgba(255,255,255,0)');
  g.addColorStop(0.43, 'rgba(255,255,255,0)');
  g.addColorStop(0.5, 'rgba(255,255,255,.6)');
  g.addColorStop(0.57, 'rgba(255,255,255,0)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  x.globalAlpha = 1;
  x.fillStyle = g;
  x.fillRect(0, 0, W, H);
  x.globalCompositeOperation = 'source-over';
  return packFx;
}
function packThumb(cv, hx = 0.3, hy = 0.25) {
  // 市場のパックの欄の絵
  packArt().then(art => {
    const w = cv.clientWidth || 86,
      h = Math.round((w * PH0) / PW0),
      d = Math.min(2, devicePixelRatio || 1);
    if (cv.width !== Math.round(w * d)) {
      cv.width = Math.round(w * d);
      cv.height = Math.round(h * d);
    }
    const x = cv.getContext('2d');
    x.clearRect(0, 0, cv.width, cv.height);
    x.drawImage(packSheen(art, hx, hy), 0, 0, cv.width, cv.height);
  });
}
function backCanvas() {
  if (!backCv) {
    backCv = document.createElement('canvas');
    backCv.width = 300;
    backCv.height = 420;
    drawBack(backCv.getContext('2d'), 1.2);
  }
  return backCv;
}
