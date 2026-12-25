// カードごとの演出（74枚）

// FX[id] = [演出, 設定]。描き方は FXD[演出](ctx, id, o, 設定)。キャンバス「出したときの演出の候補」の絵（lobby-design/gen/render_fx1〜6.py）と同じ描き方。
// o.k は細かさ（カードの単位 250×350 の何倍か）。o.tilt（レンチキュラーの角度 0/1）、o.touch（示温インクをさわった所 [x, y]）、o.dark（蓄光：暗いところ）
function drawCard(ctx, id, o = {}) {
  const f = FX[id],
    fn = f && !o.plain && FXD[f[0]];
  if (!fn) return drawCardBase(ctx, id, o);
  try {
    fn(ctx, id, o, f[1]);
  } catch (e) {
    console.error(e);
    drawCardBase(ctx, id, o);
  }
}
const fxKind = id => (FX[id] ? FX[id][0] : '');
const FX_ALPHA = new Set(['透明', 'ゴースト', '縦の長さ', '素材']); /* 透けるところがある（3D の板を透明あつかいにする） */
const fxAlpha = id => {
  const f = FX[id];
  return !!f && (FX_ALPHA.has(f[0]) || (f[0] === 'いたみ' && f[1] === 'ひどい') || (f[0] === '枠' && f[1] === '未来枠'));
};
/* 字を読み込むための文字（演出で足す文字）。明朝体は「SERIF」、手書き風の字は「SIGN」の印で読み込む */
function fxText(id) {
  const f = FX[id];
  if (!f) return '';
  const t = {
    誤字: f[1],
    ずれ: [1, 2, 3]
      .map(d => {
        const c = CARDS[(id + d) % N];
        return c[0] + c[1] + GROUPS[c[3]];
      })
      .join(''),
    404: 'Rarity Not Found このレアリティは見つかりませんでした404',
    帯の文字: f[1],
    ぼかし: f[1],
    鍵: 'このカードは非公開です',
    削除の画面:
      '本日はTCG、でもレアリティが多すぎるに御アクセスいただき、ありがとうございます。大変申し訳ございませんが、このカードは削除されました。',
    下書き: '下書き',
    刻印: f[1],
    箔の文字: f[1],
    はんこ: f[1],
    見本: 'SERIF',
    色校正: f[1],
    テストプリント: f[1],
    サイン: 'SIGN' + f[1],
    枠: '旧枠新枠未来枠RARITY-' + id,
    異画: 'SERIF'
  }[f[0]];
  return t || '';
}
const fxCv = (k, h = 350) => {
  const c = document.createElement('canvas');
  c.width = Math.round(250 * k);
  c.height = Math.round(h * k);
  return c;
};
const fxBase = (id, o, extra) => {
  const c = fxCv(o.k || 2);
  drawCardBase(c.getContext('2d'), id, Object.assign({}, o, extra || {}));
  return c;
};
const fxU = (x, k) => {
  x.save();
  x.setTransform(k, 0, 0, k, 0, 0);
  return x;
};
const fxClip = x => {
  rr(x, 0, 0, 250, 350, 14);
  x.clip();
};
const fxWhite = (x, r) => {
  x.fillStyle = '#FFFFFF';
  x.fillRect(r[0], r[1], r[2], r[3]);
};
const fxClear = x => {
  x.save();
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.clearRect(0, 0, x.canvas.width, x.canvas.height);
  x.restore();
};
const fxPut = (x, c) => {
  fxClear(x);
  x.save();
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.drawImage(c, 0, 0);
  x.restore();
};
const fxReg = (x, m, r, k, dy = 0) =>
  x.drawImage(
    m,
    r[0] * k,
    r[1] * k,
    r[2] * k,
    r[3] * k,
    r[0],
    r[1] + dy,
    r[2],
    r[3]
  ); /* カードの単位で描いている x に、m の同じ場所を写す */
const fxPx = (c, fn) => {
  const x = c.getContext('2d'),
    d = x.getImageData(0, 0, c.width, c.height),
    a = d.data,
    w = c.width;
  for (let i = 0, n = a.length / 4; i < n; i++) fn(a, i * 4, i % w, (i / w) | 0);
  x.putImageData(d, 0, 0);
  return c;
};
const fxDev = (a, j) => (255 - Math.min(a[j], a[j + 1], a[j + 2])) / 255;
const fxRng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
const fxBl = (px, k) => `blur(${((px * k) / 2).toFixed(2)}px)`; /* キャンバスの絵（2倍）で決めたぼかしの量を、細かさに合わせる */
const FX_BIG = [34, 104, 204, 74],
  FX_NAME = [30, 182, 206, 26];
const fxCol = id => {
  const c = CARDS[id][2];
  return c[0] === '@' ? '#A9B4C2' : c;
};
const fxGrad = (stops, x, x0, y0, x1, y1) => {
  const g = x.createLinearGradient(x0, y0, x1, y1);
  stops.forEach(([t, c]) => g.addColorStop(t, c));
  return g;
};
const fxGold = (x, x0, y0, x1, y1) =>
  fxGrad(
    [
      [0, '#8C6D1F'],
      [0.3, '#F7E08A'],
      [0.5, '#C9A227'],
      [0.75, '#FFF3B0'],
      [1, '#9C7A1E']
    ],
    x,
    x0,
    y0,
    x1,
    y1
  );
const fxSilver = (x, x0, y0, x1, y1) =>
  fxGrad(
    [
      [0, '#7E8288'],
      [0.3, '#F2F3F5'],
      [0.5, '#A9ADB4'],
      [0.75, '#FFFFFF'],
      [1, '#8C9096']
    ],
    x,
    x0,
    y0,
    x1,
    y1
  );
const fxAbbr = (x, t, cx, cy, fill, stroke, size = 56, ls = -2, font = SG) => {
  x.font = `700 ${size}px ${font}`;
  x.letterSpacing = ls + 'px';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  if (stroke) {
    x.lineJoin = 'round';
    x.lineWidth = 2;
    x.strokeStyle = stroke;
    x.strokeText(t, cx, cy);
  }
  x.fillStyle = fill;
  x.fillText(t, cx, cy);
  x.letterSpacing = '0px';
};
const fxFace = (x, m, k) => {
  x.globalCompositeOperation = 'multiply';
  x.drawImage(m, 0, 12 * k, 250 * k, 292 * k, 0, 12, 250, 292);
  x.globalCompositeOperation = 'source-over';
}; /* 白い面の上の文字などを、素材の上に重ねる */
const fxCopy = m => {
  const c = document.createElement('canvas');
  c.width = m.width;
  c.height = m.height;
  c.getContext('2d').drawImage(m, 0, 0);
  return c;
};
const SERIF = '"Noto Serif JP","Noto Serif CJK JP",serif';
const FXD = {};

// ---- 1. 印刷のミス ----
FXD['誤字'] = (x, id, o, s) => {
  const k = o.k || 2,
    [a, b] = s.split('→'),
    nm = CARDS[id][1].replace(a, b);
  fxPut(x, fxBase(id, o, {nm}));
  fxU(x, k);
  x.font = `900 17px ${JP}`;
  const i = nm.indexOf(b),
    w = x.measureText(nm).width,
    x0 = 125 - w / 2 + x.measureText(nm.slice(0, i)).width,
    x1 = x0 + x.measureText(b).width,
    y = 205;
  x.strokeStyle = '#E02424';
  x.lineWidth = 1.2;
  x.lineJoin = 'round';
  x.beginPath();
  x.moveTo(x0, y);
  for (let t = x0, n = 0; t < x1; t += 2, n++) x.lineTo(Math.min(t + 2, x1), y + (n % 2 ? 0 : 1.8));
  x.stroke();
  x.restore();
};
FXD['ずれ'] = (x, id, o) => {
  const k = o.k || 2,
    nb = [1, 2, 3].map(d => fxBase((id + d) % N, o)),
    m = fxBase(id, o);
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  fxWhite(x, [0, 0, 250, 350]);
  const dx = 24,
    dy = 18;
  x.drawImage(nb[0], dx, dy - 356, 250, 350);
  x.drawImage(nb[1], dx - 256, dy, 250, 350);
  x.drawImage(nb[2], dx - 256, dy - 356, 250, 350);
  x.drawImage(m, dx, dy, 250, 350);
  x.restore();
};
FXD['白紙'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o);
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  fxWhite(x, [0, 0, 250, 350]);
  fxReg(x, m, FX_NAME, k);
  fxReg(x, m, [0, 304, 250, 46], k);
  x.restore();
};
FXD['両面表'] = (x, id, o) => drawCardBase(x, id, o); /* 表はふつう。裏の面に表の絵（drawBackFor） */
FXD['裏面ズレ'] = (x, id, o) => drawCardBase(x, id, o); /* 表はふつう。裏の模様がずれる（drawBackFor） */
FXD['白抜け'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    r = seeded(204);
  fxPut(x, m);
  fxU(x, k);
  fxClip(x);
  x.fillStyle = '#FFFFFF';
  const blob = (cx, cy, rad) => {
    for (let i = 0; i < 9; i++) {
      const a = r() * 6.28,
        d = r() * rad * 0.8,
        r2 = rad * (0.35 + r() * 0.5);
      x.beginPath();
      x.arc(cx + Math.cos(a) * d, cy + Math.sin(a) * d, r2, 0, 6.28);
      x.fill();
    }
  };
  blob(92, 138, 15);
  blob(150, 128, 13);
  blob(186, 152, 10);
  blob(104, 188, 5);
  blob(60, 6, 12);
  blob(200, 5, 9);
  blob(140, 160, 6);
  for (let i = 0; i < 60; i++) {
    x.beginPath();
    x.arc(50 + r() * 160, 110 + r() * 90, 0.6 + r() * 1.4, 0, 6.28);
    x.fill();
  }
  fxReg(x, m, FX_NAME, k);
  x.restore();
}; /* 名前だけは抜けない */
FXD['さかさま'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    [rx, ry, rw, rh] = FX_BIG;
  fxPut(x, m);
  fxU(x, k);
  fxWhite(x, FX_BIG);
  x.translate(rx + rw / 2, ry + rh / 2);
  x.rotate(Math.PI);
  x.drawImage(m, rx * k, ry * k, rw * k, rh * k, -rw / 2, -rh / 2, rw, rh);
  x.restore();
};

// ---- 2. 変なレア ----
FXD['帯の地の色'] = (x, id, o, s) => drawCardBase(x, id, Object.assign({}, o, {stripBg: s}));
FXD['略号の大きさ'] = (x, id, o, s) => drawCardBase(x, id, Object.assign({}, o, {abbrPx: parseFloat(s) || 5}));
FXD['いつも裏'] = (x, id, o) => {
  fxClear(x);
  drawBack(x, o.k || 2);
};
FXD['にじみ'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o);
  fxPut(x, m);
  fxU(x, k);
  fxWhite(x, FX_NAME);
  x.filter = fxBl(parseFloat(s) || 2.6, k);
  fxReg(x, m, FX_NAME, k);
  x.filter = 'none';
  x.restore();
};
FXD['略号なし'] = (x, id, o) => drawCardBase(x, id, Object.assign({}, o, {noAbbr: true, noSmall: true}));
FXD['光'] = (x, id, o) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  x.globalCompositeOperation = 'screen';
  x.fillStyle = fxGrad(
    [
      [0, 'rgba(255,120,200,.0)'],
      [0.2, 'rgba(255,120,200,.28)'],
      [0.45, 'rgba(120,200,255,.32)'],
      [0.7, 'rgba(140,255,170,.28)'],
      [1, 'rgba(255,230,120,.26)']
    ],
    x,
    0,
    0,
    250,
    350
  );
  x.fillRect(0, 0, 250, 304);
  x.fillStyle = fxGrad(
    [
      [0, 'rgba(255,255,255,0)'],
      [0.42, 'rgba(255,255,255,0)'],
      [0.5, 'rgba(255,255,255,.95)'],
      [0.58, 'rgba(255,255,255,0)'],
      [0.66, 'rgba(255,255,255,0)'],
      [0.7, 'rgba(255,255,255,.6)'],
      [0.74, 'rgba(255,255,255,0)'],
      [1, 'rgba(255,255,255,0)']
    ],
    x,
    40,
    0,
    150,
    350
  );
  x.fillRect(0, 0, 250, 350);
  x.restore();
};
FXD['404'] = (x, id, o) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxWhite(x, [8, 16, 238, 286]);
  x.textAlign = 'center';
  x.textBaseline = 'alphabetic';
  x.fillStyle = '#8A8A90';
  x.font = `700 64px ${SG}`;
  x.fillText('404', 125, 150);
  x.fillStyle = '#5A5A60';
  x.font = `700 15px ${SG}`;
  x.fillText('Rarity Not Found', 125, 178);
  x.font = `400 11px ${JP}`;
  x.fillText('このレアリティは見つかりませんでした', 125, 202);
  x.restore();
};
FXD['帯の文字'] = (x, id, o, s) => drawCardBase(x, id, Object.assign({}, o, {stripTxt: [s, s.length > 6 ? 15 : 18]}));

// ---- 3. 見えない・隠されている ----
FXD['ぼかし'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    R = [30, 100, 206, 116];
  fxPut(x, m);
  fxU(x, k);
  rr(x, R[0], R[1], R[2], R[3], 10);
  x.clip();
  fxWhite(x, R);
  x.filter = fxBl(10, k);
  fxReg(x, m, R, k);
  x.filter = 'none';
  x.fillStyle = 'rgba(32,32,38,.74)';
  x.fillRect(R[0], R[1], R[2], R[3]);
  x.strokeStyle = '#fff';
  x.lineWidth = 2;
  x.lineCap = 'round';
  x.beginPath();
  x.ellipse(133, 140, 13, 8, 0, 0, Math.PI * 2);
  x.stroke();
  x.beginPath();
  x.arc(133, 140, 3.5, 0, Math.PI * 2);
  x.fillStyle = '#fff';
  x.fill();
  x.beginPath();
  x.moveTo(120, 152);
  x.lineTo(146, 128);
  x.stroke();
  x.font = `700 14px ${JP}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillText(s || 'ネタバレを含みます', 133, 176);
  x.restore();
};
const fxLock = (x, cx, cy, sc, col) => {
  x.save();
  x.translate(cx, cy);
  x.scale(sc, sc);
  x.strokeStyle = col;
  x.lineWidth = 3.2;
  x.beginPath();
  x.moveTo(-6.5, 0);
  x.lineTo(-6.5, -6);
  x.arc(0, -6, 6.5, Math.PI, 0);
  x.lineTo(6.5, 0);
  x.stroke();
  x.fillStyle = col;
  rr(x, -10, -1, 20, 15, 3);
  x.fill();
  x.fillStyle = '#fff';
  x.beginPath();
  x.arc(0, 5, 2.2, 0, Math.PI * 2);
  x.fill();
  x.fillRect(-1, 5, 2, 5);
  x.restore();
};
FXD['鍵'] = (x, id, o) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxWhite(x, [34, 100, 204, 80]);
  fxLock(x, 125, 142, 2.1, '#8A8A90');
  x.font = `900 17px ${JP}`;
  const w = x.measureText(CARDS[id][1]).width;
  fxLock(x, 125 + w / 2 + 11, 192, 0.62, '#1B1B1F');
  x.font = `400 11px ${JP}`;
  x.fillStyle = '#6A6A70';
  x.textAlign = 'center';
  x.textBaseline = 'top';
  x.fillText('このカードは非公開です', 125, 214);
  x.restore();
};
FXD['削除の画面'] = (x, id, o) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  x.fillStyle = '#000';
  x.fillRect(0, 12, 250, 292);
  const L = [
    '本日はTCG、でもレアリティが多すぎるに',
    '御アクセスいただき、',
    'ありがとうございます。',
    '大変申し訳ございませんが、',
    'このカードは削除されました。'
  ];
  let fs = 15;
  for (; fs > 9; fs -= 0.5) {
    x.font = `700 ${fs}px ${JP}`;
    if (Math.max(...L.map(t => x.measureText(t).width)) <= 226) break;
  }
  const st = Math.round(fs * 2.1),
    Y = [0, st, st * 2, st * 3.6, st * 4.6],
    y0 = 158 - st * 2.3;
  x.fillStyle = '#fff';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  L.forEach((t, i) => x.fillText(t, 125, Math.round(y0 + Y[i])));
  x.restore();
};
FXD['寄せる'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    dy = (s[0] === '上' ? -1 : 1) * (parseFloat(s.replace(/[^0-9.]/g, '')) || 60),
    R = [34, 108, 204, 100];
  fxPut(x, m);
  fxU(x, k);
  fxWhite(x, R);
  fxReg(x, m, R, k, dy);
  x.restore();
};
FXD['下書き'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o);
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  fxWhite(x, [0, 0, 250, 350]);
  x.filter = 'grayscale(1)';
  x.globalAlpha = 0.42;
  x.drawImage(m, 0, 0, 250, 350);
  x.globalAlpha = 1;
  x.filter = 'none';
  x.restore();
  fxU(x, k);
  x.setLineDash([6, 5]);
  x.strokeStyle = '#9A9AA0';
  x.lineWidth = 1.5;
  rr(x, 4, 4, 242, 342, 11);
  x.stroke();
  x.setLineDash([]);
  x.font = `700 12px ${JP}`;
  x.fillStyle = '#D93025';
  x.textAlign = 'right';
  x.textBaseline = 'top';
  x.fillText('下書き', 234, 22);
  x.restore();
};
FXD['バッジ'] = (x, id, o) => {
  const k = o.k || 2,
    nm = CARDS[id][1];
  drawCardBase(x, id, o);
  fxU(x, k);
  fxWhite(x, [12, 180, 226, 28]);
  x.font = `900 17px ${JP}`;
  const w = x.measureText(nm).width,
    nx = 125 - 12;
  x.fillStyle = '#1B1B1F';
  x.textAlign = 'center';
  x.textBaseline = 'top';
  x.fillText(nm, nx, 184);
  const bx = nx + w / 2 + 14,
    by = 194;
  x.beginPath();
  for (let i = 0; i <= 96; i++) {
    const a = (i / 96) * Math.PI * 2,
      r = 9.2 + 1.2 * Math.cos(a * 8);
    x.lineTo(bx + Math.cos(a) * r, by + Math.sin(a) * r);
  }
  x.closePath();
  x.fillStyle = '#1E88E5';
  x.fill();
  x.strokeStyle = '#fff';
  x.lineWidth = 2.2;
  x.lineCap = 'round';
  x.lineJoin = 'round';
  x.beginPath();
  x.moveTo(bx - 4.2, by + 0.3);
  x.lineTo(bx - 1.2, by + 3.4);
  x.lineTo(bx + 4.6, by - 3.4);
  x.stroke();
  x.restore();
};

// ---- 4. 状態 ----
const fxBlob = (x, cx, cy, r, q, col) => {
  x.beginPath();
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2,
      r2 = r * (0.55 + q() * 0.6);
    x.lineTo(cx + Math.cos(a) * r2, cy + Math.sin(a) * r2);
  }
  x.closePath();
  x.fillStyle = col;
  x.fill();
};
FXD['いたみ'] = (x, id, o, s) => {
  const k = o.k || 2,
    L = {つやときらきら: 0, つや: 1, 小さな欠け: 2, ひどい: 6}[s] ?? 1,
    q = fxRng(101 + L * 7);
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  const corners = (n, rad) =>
    [
      [14, 14, Math.PI],
      [236, 14, -Math.PI / 2],
      [236, 336, 0],
      [14, 336, Math.PI / 2]
    ].forEach(([cx, cy, a0]) => {
      for (let i = 0; i < n; i++) {
        const a = a0 + (q() * Math.PI) / 2,
          d = 14 + (q() - 0.3) * 3;
        fxBlob(x, cx + Math.cos(a) * d, cy + Math.sin(a) * d, 1 + q() * rad, q, 'rgba(255,255,255,.93)');
      }
    });
  const edges = n => {
    for (let i = 0; i < n; i++) {
      const e = Math.floor(q() * 4),
        t = q(),
        [px, py] = e === 0 ? [14 + t * 222, 0] : e === 1 ? [250, 14 + t * 322] : e === 2 ? [14 + t * 222, 350] : [0, 14 + t * 322];
      fxBlob(x, px, py, 0.8 + q() * 2.2, q, 'rgba(255,255,255,.9)');
    }
  };
  const scratches = n => {
    for (let i = 0; i < n; i++) {
      const sx = 20 + q() * 210,
        sy = 20 + q() * 310,
        a = q() * Math.PI,
        l = 40 + q() * 110,
        ex = sx + Math.cos(a) * l,
        ey = sy + Math.sin(a) * l,
        mx = (sx + ex) / 2 + (q() - 0.5) * 14,
        my = (sy + ey) / 2 + (q() - 0.5) * 14;
      [
        ['rgba(0,0,0,.14)', 0.7, 0],
        ['rgba(255,255,255,.6)', 0.6, 0.7]
      ].forEach(([c, w, f]) => {
        x.strokeStyle = c;
        x.lineWidth = w;
        x.beginPath();
        x.moveTo(sx + f, sy + f);
        x.quadraticCurveTo(mx + f, my + f, ex + f, ey + f);
        x.stroke();
      });
    }
  };
  const crease = (x1, y1, x2, y2, kk) => {
    const n = 24,
      dx = x2 - x1,
      dy = y2 - y1,
      len = Math.hypot(dx, dy),
      nx = -dy / len,
      ny = dx / len,
      P = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n,
        j = (q() - 0.5) * 1.6;
      P.push([x1 + dx * t + nx * j, y1 + dy * t + ny * j]);
    }
    const line = f => {
      x.beginPath();
      P.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0] + nx * f, p[1] + ny * f));
    };
    x.save();
    x.filter = fxBl(2.5, k);
    line(3.5);
    x.strokeStyle = `rgba(0,0,0,${0.13 * kk})`;
    x.lineWidth = 7;
    x.stroke();
    x.restore();
    line(-1);
    x.strokeStyle = 'rgba(255,255,255,.85)';
    x.lineWidth = 1.4;
    x.stroke();
    line(0);
    x.strokeStyle = `rgba(0,0,0,${0.28 * kk})`;
    x.lineWidth = 0.7;
    x.stroke();
    x.setLineDash([1, 4, 1.5, 7]);
    line(0.4);
    x.strokeStyle = 'rgba(255,255,255,.55)';
    x.lineWidth = 1;
    x.stroke();
    x.setLineDash([]);
  };
  const gloss = a => {
    x.fillStyle = fxGrad(
      [
        [0.28, 'rgba(255,255,255,0)'],
        [0.4, `rgba(255,255,255,${a})`],
        [0.5, 'rgba(255,255,255,0)'],
        [0.58, 'rgba(255,255,255,0)'],
        [0.62, `rgba(255,255,255,${a * 0.6})`],
        [0.66, 'rgba(255,255,255,0)']
      ],
      x,
      0,
      0,
      250,
      350
    );
    x.fillRect(0, 0, 250, 350);
  };
  const spark = (cx, cy, r) => {
    x.save();
    x.shadowColor = 'rgba(255,200,40,.9)';
    x.shadowBlur = (6 * k) / 2;
    x.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 - Math.PI / 2,
        d = i % 2 ? r * 0.22 : r;
      x.lineTo(cx + Math.cos(a) * d, cy + Math.sin(a) * d);
    }
    x.closePath();
    x.fillStyle = '#FFE07A';
    x.fill();
    x.shadowBlur = 0;
    x.beginPath();
    x.arc(cx, cy, r * 0.18, 0, Math.PI * 2);
    x.fillStyle = '#fff';
    x.fill();
    x.restore();
  };
  if (L === 0) {
    gloss(0.6);
    spark(214, 6, 7);
    spark(196, 128, 10);
    spark(58, 210, 6);
    spark(222, 326, 7);
  }
  if (L === 1) gloss(0.4);
  if (L === 2) {
    fxBlob(x, 245, 3.5, 3.2, q, 'rgba(255,255,255,.95)');
    fxBlob(x, 248, 8, 1.6, q, 'rgba(255,255,255,.9)');
  }
  if (L >= 5) {
    x.globalCompositeOperation = 'multiply';
    x.fillStyle = `rgba(240,222,170,${L === 5 ? 0.3 : 0.5})`;
    x.fillRect(0, 0, 250, 350);
    x.globalCompositeOperation = 'source-over';
  }
  if (L === 6) {
    const st = (cx, cy, R) => {
      const ph = q() * 6;
      x.beginPath();
      for (let i = 0; i <= 64; i++) {
        const a = (i / 64) * Math.PI * 2,
          r = R * (1 + 0.05 * Math.sin(3 * a + ph) + (q() - 0.5) * 0.03);
        x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.92);
      }
      x.closePath();
    };
    st(168, 112, 34);
    x.fillStyle = 'rgba(160,105,45,.10)';
    x.fill();
    x.strokeStyle = 'rgba(120,72,28,.42)';
    x.lineWidth = 2.4;
    x.stroke();
    st(168, 112, 30);
    x.strokeStyle = 'rgba(120,72,28,.15)';
    x.lineWidth = 1.2;
    x.stroke();
  }
  if (L >= 3) corners([0, 0, 0, 3, 6, 10, 16][L], [0, 0, 0, 2.5, 4, 6, 8][L]);
  if (L >= 4) edges([0, 0, 0, 0, 10, 34, 70][L]);
  if (L >= 3) scratches([0, 0, 0, 1, 4, 7, 10][L]);
  if (L === 4) crease(0, 300, 34, 350, 0.8);
  if (L === 5) crease(0, 128, 250, 196, 1);
  if (L === 6) {
    crease(0, 160, 250, 140, 1.3);
    crease(70, 0, 160, 350, 1.1);
  }
  x.restore();
  if (L === 6) {
    fxU(x, k);
    const sz = 40;
    x.globalCompositeOperation = 'destination-out';
    x.beginPath();
    x.moveTo(250 - sz, -1);
    x.lineTo(251, -1);
    x.lineTo(251, sz + 1);
    x.closePath();
    x.fill(); /* 右上の角が折れている */
    x.beginPath();
    x.moveTo(0, 220);
    x.lineTo(9, 226);
    x.lineTo(4, 231);
    x.lineTo(12, 236);
    x.lineTo(5, 241);
    x.lineTo(0, 246);
    x.closePath();
    x.fill();
    x.globalCompositeOperation = 'source-over'; /* 左のふちが少し破れている */
    x.save();
    x.shadowColor = 'rgba(0,0,0,.4)';
    x.shadowBlur = (6 * k) / 2;
    x.shadowOffsetX = (-2 * k) / 2;
    x.shadowOffsetY = (3 * k) / 2;
    x.beginPath();
    x.moveTo(250 - sz, 0);
    x.lineTo(250, sz);
    x.lineTo(250 - sz, sz);
    x.closePath();
    x.fillStyle = fxGrad(
      [
        [0, '#3A3A42'],
        [1, '#1F1F25']
      ],
      x,
      250 - sz / 2,
      sz / 2,
      250 - sz,
      sz
    );
    x.fill();
    x.restore();
    x.strokeStyle = 'rgba(255,255,255,.3)';
    x.lineWidth = 1;
    x.beginPath();
    x.moveTo(250 - sz, 0);
    x.lineTo(250, sz);
    x.stroke();
    x.restore();
  }
};
FXD['セピア'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    q = fxRng(55);
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  x.filter = 'sepia(1) saturate(1.1) contrast(.94)';
  x.drawImage(m, 0, 0, 250, 350);
  x.filter = 'none';
  x.globalCompositeOperation = 'multiply';
  const v = x.createRadialGradient(125, 165, 80, 125, 175, 230);
  v.addColorStop(0, 'rgba(255,240,215,0)');
  v.addColorStop(1, 'rgba(150,105,60,.55)');
  x.fillStyle = v;
  x.fillRect(0, 0, 250, 350);
  x.globalCompositeOperation = 'source-over';
  for (let i = 0; i < 1800; i++) {
    x.fillStyle = q() < 0.5 ? 'rgba(70,45,20,.09)' : 'rgba(255,245,225,.10)';
    x.fillRect(q() * 250, q() * 350, 0.7, 0.7);
  }
  x.restore();
};
const fxInk = (x, cx, cy, w, h, rot, fn, seed, k, al = 0.9) => {
  const oc = document.createElement('canvas');
  oc.width = Math.round(w * k);
  oc.height = Math.round(h * k);
  const s = oc.getContext('2d');
  s.scale(k, k);
  fn(s);
  const q = fxRng(seed);
  s.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < (w * h) / 40; i++) {
    s.beginPath();
    s.arc(q() * w, q() * h, 0.3 + q() * 0.8, 0, Math.PI * 2);
    s.fill();
  }
  x.save();
  x.translate(cx, cy);
  x.rotate(rot);
  x.globalAlpha = al;
  x.globalCompositeOperation = 'multiply';
  x.drawImage(oc, -w / 2, -h / 2, w, h);
  x.restore();
};
FXD['縦の長さ'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    cut = 350 - (parseFloat(s) || 300);
  fxClear(x);
  x.save();
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.drawImage(m, 0, 0, m.width, 220 * k, 0, 0, m.width, 220 * k);
  x.drawImage(m, 0, (220 + cut) * k, m.width, (130 - cut) * k, 0, 220 * k, m.width, (130 - cut) * k);
  x.restore();
}; /* まん中の何もないところを詰め、下は透ける */

// ---- 5. 押されている・付いている ----
FXD['刻印'] = (x, id, o, s) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  x.font = `700 15px ${SG}`;
  x.letterSpacing = '3px';
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  const eng = (dx, dy, col) => {
    x.fillStyle = col;
    x.fillText(s, 134 + dx, 252 + dy);
    x.strokeStyle = col;
    x.lineWidth = 1;
    rr(x, 62 + dx, 238 + dy, 144, 28, 6);
    x.stroke();
  };
  eng(1, 1, 'rgba(255,255,255,1)');
  eng(-0.9, -0.9, 'rgba(0,0,0,.38)');
  eng(0, 0, '#E4E4E8');
  x.letterSpacing = '0px';
  x.restore();
};
FXD['箔の文字'] = (x, id, o, s) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  if (s === '金') {
    fxWhite(x, [30, 100, 214, 110]);
    x.save();
    x.shadowColor = 'rgba(80,55,0,.35)';
    x.shadowBlur = k / 2;
    x.shadowOffsetX = (0.6 * k) / 2;
    x.shadowOffsetY = (0.8 * k) / 2;
    fxAbbr(x, CARDS[id][0], 124, 145, fxGold(x, 60, 115, 190, 175), null);
    x.font = `900 17px ${JP}`;
    x.textAlign = 'center';
    x.textBaseline = 'top';
    x.fillStyle = fxGold(x, 95, 184, 155, 204);
    wrapText(x, CARDS[id][1], 222).forEach((ln, i) => x.fillText(ln, 125, 184 + i * 23));
    x.restore();
  } else if (s === 'PROMO') {
    x.save();
    x.translate(52, 270);
    x.beginPath();
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2 - Math.PI / 2,
        r = i % 2 ? 5 : 12;
      x.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    x.closePath();
    x.fillStyle = fxGold(x, -12, -12, 12, 12);
    x.fill();
    x.strokeStyle = '#8C6D1F';
    x.lineWidth = 0.8;
    x.stroke();
    x.restore();
    x.font = `700 11px ${SG}`;
    x.letterSpacing = '1px';
    x.fillStyle = fxGold(x, 68, 262, 120, 278);
    x.textAlign = 'left';
    x.textBaseline = 'middle';
    x.fillText('PROMO', 68, 271);
    x.letterSpacing = '0px';
  } else {
    const m = /^(No\.)\s*(.*)$/.exec(s) || [s, '', s];
    x.textAlign = 'right';
    x.textBaseline = 'alphabetic';
    x.font = `700 15px ${SG}`;
    const w = x.measureText(m[2]).width;
    x.fillStyle = fxGold(x, 236 - w - 28, 258, 236, 272);
    x.fillText(m[2], 236, 272);
    x.font = `700 9px ${SG}`;
    x.fillText(m[1], 236 - w - 3, 272);
  }
  x.restore();
};
/* サイン：手書き風の字で略号を書く（txt があるときはその文字。サイン入りは「TCG」、v3.05）。at は [中心x, 中心y, 入れる幅, 入れる高さ, かたむき]。big は、まん中の大きな略号のかわりに書く */
const SIGN = {
  印刷: {txt: 'TCG', font: 'Mrs Saint Delafield', at: [130, 245, 160, 54, -0.08]},
  箔: {font: 'Mr Dafoe', at: [130, 133, 140, 70, -0.08], big: 1},
  ペン: {font: 'Nothing You Could Do', at: [130, 128, 160, 66, -0.1], big: 1}
};
FXD['サイン'] = (x, id, o, s) => {
  const k = o.k || 2,
    g = SIGN[s] || SIGN['印刷'],
    t = g.txt || CARDS[id][0],
    [cx, cy, w, h, rot] = g.at,
    F = px => `${px}px "${g.font}",cursive`;
  drawCardBase(x, id, g.big ? Object.assign({}, o, {noAbbr: true}) : o);
  fxU(x, k);
  x.textAlign = 'left';
  x.textBaseline = 'alphabetic';
  x.font = F(100);
  const m = x.measureText(t),
    L = m.actualBoundingBoxLeft,
    R = m.actualBoundingBoxRight,
    A = m.actualBoundingBoxAscent,
    D = m.actualBoundingBoxDescent,
    sc = Math.min(w / (L + R), h / (A + D)),
    px = ((L - R) / 2) * sc,
    py = ((A - D) / 2) * sc,
    W = (L + R) * sc,
    H = (A + D) * sc;
  x.translate(cx, cy);
  x.rotate(rot);
  x.font = F(100 * sc);
  const lay = () => {
    const c = fxCv(k),
      y = c.getContext('2d');
    y.setTransform(k, 0, 0, k, 125 * k, 175 * k);
    y.textAlign = 'left';
    y.textBaseline = 'alphabetic';
    y.font = F(100 * sc);
    return [c, y];
  };
  if (s === '箔') {
    x.save();
    x.shadowColor = 'rgba(80,55,0,.45)';
    x.shadowBlur = k;
    x.shadowOffsetX = 0.6 * k;
    x.shadowOffsetY = 0.9 * k;
    x.fillStyle = fxGold(x, -W / 2, -H / 2, W / 2, H / 2);
    x.fillText(t, px, py);
    x.restore();
    const [c, y] = lay();
    y.fillStyle = 'rgba(255,255,255,.75)';
    y.fillText(t, px, py);
    y.globalCompositeOperation = 'destination-out';
    y.fillStyle = '#000';
    y.fillText(t, px + 0.7, py + 0.7);
    x.drawImage(c, -125, -175, 250, 350);
  } /* 左上のふちだけ明るく */
  else if (s === 'ペン') {
    const q = fxRng(8),
      [c, y] = lay();
    y.fillStyle = '#15151B';
    y.fillText(t, px, py);
    for (let i = 0; i <= 220; i++) {
      const u = i / 220;
      y.beginPath();
      y.arc(-W * 0.46 + W * u, H / 2 + 5 + Math.sin(u * 3) * 3.2 - u * 7, u < 0.06 ? 2.1 : 1.9 * (1 - u) + 0.35, 0, 7);
      y.fill();
    } /* 下線：太く始まって、細くぬける */
    y.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 46; i++) {
      y.save();
      y.translate(q() * W - W / 2, q() * (H + 14) - H / 2);
      y.rotate(-0.5 + q() * 0.4);
      y.fillStyle = `rgba(0,0,0,${0.08 + q() * 0.16})`;
      y.beginPath();
      y.ellipse(0, 0, 6 + q() * 12, 0.5 + q() * 1.1, 0, 0, 7);
      y.fill();
      y.restore();
    } /* インクのかすれ */
    x.drawImage(c, -125, -175, 250, 350);
  } else {
    x.fillStyle = '#1B1B1F';
    x.fillText(t, px, py);
  }
  x.restore();
};
FXD['はんこ'] = (x, id, o, s) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxInk(
    x,
    176,
    248,
    92,
    40,
    -0.1,
    c => {
      c.strokeStyle = '#D32F2F';
      c.lineWidth = 2.4;
      rr(c, 3, 3, 86, 34, 3);
      c.stroke();
      c.font = `900 20px ${JP}`;
      c.fillStyle = '#D32F2F';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      c.fillText(s, 46, 20);
    },
    21,
    k
  );
  x.restore();
};
FXD['見本'] = (x, id, o, s) => {
  const k = o.k || 2,
    [a, b] = s.split('　');
  drawCardBase(x, id, o);
  fxU(x, k);
  x.font = `700 36px ${SERIF}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillStyle = '#E8382F';
  x.fillText(a || '見', 88, 248);
  x.fillText(b || '本', 178, 248);
  x.restore();
};
FXD['色校正'] = (x, id, o, s) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  x.strokeStyle = '#26262C';
  x.lineWidth = 0.7;
  [
    [36, 44, 1, 1],
    [232, 44, -1, 1],
    [36, 298, 1, -1],
    [232, 298, -1, -1]
  ].forEach(([px, py, sx, sy]) => {
    x.beginPath();
    x.moveTo(px - sx * 12, py);
    x.lineTo(px + sx * 4, py);
    x.moveTo(px, py - sy * 12);
    x.lineTo(px, py + sy * 4);
    x.stroke();
  });
  x.beginPath();
  x.arc(125, 34, 5, 0, Math.PI * 2);
  x.moveTo(117, 34);
  x.lineTo(133, 34);
  x.moveTo(125, 26);
  x.lineTo(125, 42);
  x.stroke();
  ['#00AEEF', '#EC008C', '#FFF200', '#231F20', '#ED1C24', '#00A651', '#2E3192', '#9D9FA2'].forEach((cc, i) => {
    x.fillStyle = cc;
    x.fillRect(44 + i * 17, 268, 15, 12);
  });
  x.strokeStyle = 'rgba(229,57,53,.92)';
  x.fillStyle = 'rgba(229,57,53,.92)';
  x.lineWidth = 1.6;
  x.lineCap = 'round';
  x.beginPath();
  x.moveTo(176, 70);
  x.quadraticCurveTo(214, 56, 212, 16);
  x.stroke();
  x.beginPath();
  x.moveTo(212, 12);
  x.lineTo(207, 21);
  x.lineTo(217, 21);
  x.closePath();
  x.fill();
  x.font = `700 11px ${JP}`;
  x.textAlign = 'right';
  x.textBaseline = 'middle';
  x.fillText(s, 174, 74);
  x.restore();
};
FXD['テストプリント'] = (x, id, o, s) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  x.save();
  x.translate(128, 178);
  x.rotate(-0.42);
  x.font = `700 34px ${SG}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.fillStyle = 'rgba(120,120,128,.28)';
  x.fillText(s, 0, 0);
  x.restore();
  ['#00AEEF', '#EC008C', '#F5D800', '#231F20'].forEach((cc, r) => {
    x.strokeStyle = cc;
    x.lineWidth = 1;
    for (let i = 0; i < 22; i++) {
      const xx = 42 + i * 8.6,
        yy = 226 + r * 15 + (i % 4) * 2.5;
      x.beginPath();
      x.moveTo(xx, yy);
      x.lineTo(xx + 6, yy);
      x.stroke();
    }
  });
  x.restore();
};

// ---- 6. 素材・加工 ----
FXD['透明'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    all = s === 'ほぼ完全',
    sy = 304 * k;
  fxPx(m, (a, j, X, Y) => {
    if (!a[j + 3]) return;
    const d = fxDev(a, j);
    if (all) {
      let t = Math.min(1, d * 3) * 0.92;
      if (Y >= sy && X > 40 * k && X < 135 * k)
        t = Math.max(t, Math.min(1, Math.max(0, ((0.3 * a[j] + 0.59 * a[j + 1] + 0.11 * a[j + 2]) / 255 - 0.3) / 0.4)));
      /* 順位（○○位）だけは、透けない白（v3.49） */ a[j + 3] *= t;
      return;
    }
    if (Y >= sy) return;
    const al = Math.min(1, Math.max(0.16, d * 3));
    if (d < 0.15) {
      a[j] = 232;
      a[j + 1] = 244;
      a[j + 2] = 255;
    }
    a[j + 3] *= al;
  });
  fxPut(x, m);
  fxU(x, k);
  if (all) {
    x.strokeStyle = 'rgba(255,255,255,.45)';
    x.lineWidth = 1;
    rr(x, 0.5, 0.5, 249, 349, 14);
    x.stroke();
  } else {
    x.save();
    fxClip(x);
    x.fillStyle = fxGrad(
      [
        [0.25, 'rgba(255,255,255,0)'],
        [0.36, 'rgba(255,255,255,.4)'],
        [0.45, 'rgba(255,255,255,0)'],
        [0.6, 'rgba(255,255,255,0)'],
        [0.64, 'rgba(255,255,255,.25)'],
        [0.68, 'rgba(255,255,255,0)']
      ],
      x,
      0,
      0,
      250,
      350
    );
    x.fillRect(0, 0, 250, 304);
    x.restore();
    x.strokeStyle = 'rgba(255,255,255,.95)';
    x.lineWidth = 2;
    rr(x, 1, 1, 248, 348, 13);
    x.stroke();
    x.strokeStyle = 'rgba(140,180,215,.6)';
    x.lineWidth = 0.8;
    rr(x, 3.5, 3.5, 243, 343, 11);
    x.stroke();
  }
  x.restore();
};
FXD['ゴースト'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    sy = 304 * k,
    G = (v, w) => v * 0.35 + w * 0.65;
  const gh = fxPx(fxCopy(m), (a, j) => {
    if (!a[j + 3]) return;
    a[j] = G(a[j], 235);
    a[j + 1] = G(a[j + 1], 240);
    a[j + 2] = G(a[j + 2], 250);
    a[j + 3] *= 0.55;
  });
  const tx = fxPx(m, (a, j, X, Y) => {
    if (!a[j + 3]) return;
    const r = a[j],
      g = a[j + 1],
      b = a[j + 2],
      L = (0.3 * r + 0.59 * g + 0.11 * b) / 255,
      sat = (Math.max(r, g, b) - Math.min(r, g, b)) / 255,
      Gc = [G(r, 235), G(g, 240), G(b, 250)];
    let t, col;
    if (Y < sy) {
      t = Math.max(0, Math.min(1, (0.75 - L) / 0.5));
      col = [r, g, b];
    } else {
      t = Math.max(0, Math.min(1, (L - 0.3) / 0.5));
      col = sat > 0.25 ? [r, g, b] : [27, 27, 31];
    } /* 下の帯は、白い文字を濃い字にする */
    for (let n = 0; n < 3; n++) a[j + n] = Gc[n] + (col[n] - Gc[n]) * t;
    a[j + 3] = a[j + 3] * (0.55 + 0.45 * t);
  });
  fxClear(x);
  x.save();
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.filter = fxBl(4, k);
  x.globalAlpha = 0.35;
  x.drawImage(gh, 7 * k, -5 * k);
  x.filter = 'none';
  x.globalAlpha = 1;
  x.drawImage(tx, 0, 0);
  x.restore();
};
FXD['迷彩'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    q = fxRng(9),
    C = s.split(';');
  fxPut(x, m);
  fxU(x, k);
  x.beginPath();
  x.rect(0, 12, 250, 292);
  x.clip();
  x.fillStyle = C[0];
  x.fillRect(0, 12, 250, 292);
  [C[1], C[2], C[3], C[2], C[1]].forEach(cc => {
    for (let i = 0; i < 9; i++) {
      const cx = q() * 250,
        cy = 12 + q() * 292,
        R = 12 + q() * 18;
      x.beginPath();
      for (let t = 0; t < 12; t++) {
        const a = (t / 12) * Math.PI * 2,
          r = R * (0.55 + q() * 0.6);
        x.lineTo(cx + Math.cos(a) * r * 1.4, cy + Math.sin(a) * r);
      }
      x.closePath();
      x.fillStyle = cc;
      x.fill();
    }
  });
  fxFace(x, m, k);
  x.restore();
};
FXD['レンチキュラー'] = (x, id, o, s) => {
  const k = o.k || 2,
    C = s.split(';'),
    b = o.tilt ? 1 : 0,
    col = C[b],
    [dx, dy] = b ? [10, -6] : [-8, 4];
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  x.fillStyle = col;
  x.fillRect(0, 0, 250, 12);
  fxWhite(x, FX_BIG);
  fxAbbr(x, CARDS[id][0], 124 + dx, 145 + dy, col, '#A0A0A0');
  for (let xx = 0; xx < 250; xx += 3) {
    x.fillStyle = 'rgba(0,0,0,.05)';
    x.fillRect(xx, 0, 1, 350);
    x.fillStyle = 'rgba(255,255,255,.14)';
    x.fillRect(xx + 1.5, 0, 0.8, 350);
  }
  x.restore();
};
FXD['蓄光'] = (x, id, o, s) => {
  if (!o.dark) return drawCardBase(x, id, o);
  const k = o.k || 2,
    m = fxBase(id, o),
    sy = 304 * k,
    rgb = [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16));
  const g = fxPx(fxCopy(m), (a, j, X, Y) => {
    if (Y >= sy || !a[j + 3]) {
      a[j + 3] = 0;
      return;
    }
    const d = fxDev(a, j);
    a[j] = rgb[0];
    a[j + 1] = rgb[1];
    a[j + 2] = rgb[2];
    a[j + 3] = 255 * Math.min(1, d * 1.6);
  });
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  x.fillStyle = '#0B1020';
  x.fillRect(0, 0, 250, 350);
  x.filter = fxBl(6, k);
  x.globalAlpha = 0.85;
  x.drawImage(g, 0, 0, 250, 350);
  x.filter = 'none';
  x.globalAlpha = 1;
  x.drawImage(g, 0, 0, 250, 350);
  fxReg(x, m, [0, 304, 250, 46], k);
  x.restore();
};
FXD['示温'] = (x, id, o) => {
  if (!o.touch) return drawCardBase(x, id, o);
  const k = o.k || 2,
    m = fxBase(id, o),
    sy = 304 * k,
    [tx, ty] = o.touch;
  const h = fxPx(fxCopy(m), (a, j, X, Y) => {
      if (!a[j + 3] || Y >= sy || fxDev(a, j) < 0.04) {
        a[j + 3] = 0;
        return;
      }
      a[j] += (255 - a[j]) * 0.8;
      a[j + 1] += (160 - a[j + 1]) * 0.8;
      a[j + 2] += (205 - a[j + 2]) * 0.8;
    }),
    hx = h.getContext('2d');
  hx.globalCompositeOperation = 'destination-in';
  hx.save();
  hx.setTransform(k, 0, 0, k, 0, 0);
  hx.translate(tx, ty);
  hx.rotate(-0.35);
  hx.scale(1, 1.35);
  const rg = hx.createRadialGradient(0, 0, 15, 0, 0, 50);
  rg.addColorStop(0, 'rgba(0,0,0,1)');
  rg.addColorStop(1, 'rgba(0,0,0,0)');
  hx.fillStyle = rg;
  hx.fillRect(-100, -100, 200, 200);
  hx.restore();
  fxPut(x, m);
  x.save();
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.drawImage(h, 0, 0);
  x.restore();
  fxU(x, k);
  x.translate(tx, ty);
  x.rotate(-0.35);
  x.strokeStyle = 'rgba(0,0,0,.045)';
  x.lineWidth = 0.6;
  for (let r = 5; r < 45; r += 3.5) {
    x.beginPath();
    x.ellipse(0, 0, r, r * 1.35, 0, 0, Math.PI * 2);
    x.stroke();
  }
  x.restore();
};
const fxRelief = (m, k, sign) => {
  const t = document.createElement('canvas');
  t.width = m.width;
  t.height = m.height;
  const tc = t.getContext('2d');
  tc.filter = fxBl(2, k);
  tc.drawImage(m, 0, 0);
  const W = m.width,
    T = tc.getImageData(0, 0, W, m.height).data,
    d = Math.max(1, Math.round(1.5 * k)),
    H = m.height;
  const ink = i => (T[i * 4 + 3] ? (255 - Math.min(T[i * 4], T[i * 4 + 1], T[i * 4 + 2])) / 255 : 0),
    y0 = 13 * k,
    y1 = 303 * k;
  return fxPx(m, (a, j, X, Y) => {
    if (Y < y0 || Y >= y1 || !a[j + 3]) return;
    const i = Y * W + X,
      e = (X + d < W && Y + d < H ? ink(i + d * W + d) : 0) - (X >= d ? ink(i - d * W - d) : 0),
      v = Math.max(0, Math.min(255, 236 + sign * e * 115));
    a[j] = a[j + 1] = v;
    a[j + 2] = Math.min(255, v + 2);
  });
};
FXD['浮き彫り'] = (x, id, o, s) => {
  const k = o.k || 2;
  fxPut(x, fxRelief(fxBase(id, o), k, s === 'へこむ' ? -1 : 1));
};
FXD['立体の文字'] = (x, id, o) => {
  const k = o.k || 2,
    a = CARDS[id][0],
    c = fxCol(id);
  drawCardBase(x, id, o);
  fxU(x, k);
  fxWhite(x, [30, 100, 214, 82]);
  x.save();
  x.filter = fxBl(4, k);
  x.fillStyle = 'rgba(0,0,0,.18)';
  x.beginPath();
  x.ellipse(132, 178, 70, 5, 0, 0, Math.PI * 2);
  x.fill();
  x.restore();
  for (let n = 12; n >= 1; n--) {
    const v = Math.round(90 + n * 3);
    fxAbbr(x, a, 124 + n * 0.8, 145 + n * 0.8, `rgb(${v - 20},${v - 8},${v + 6})`, null);
  }
  fxAbbr(x, a, 124, 145, c, '#7A8494');
  x.restore();
};
FXD['レリーフ'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    t = document.createElement('canvas');
  t.width = m.width;
  t.height = m.height;
  const tc = t.getContext('2d');
  tc.filter = fxBl(2, k);
  tc.drawImage(m, 0, 0);
  const W = m.width,
    H = m.height,
    T = tc.getImageData(0, 0, W, H).data,
    d = Math.max(1, Math.round(1.5 * k)),
    lum = i => (T[i * 4 + 3] ? (0.3 * T[i * 4] + 0.59 * T[i * 4 + 1] + 0.11 * T[i * 4 + 2]) / 255 : 1);
  fxPut(
    x,
    fxPx(m, (a, j, X, Y) => {
      if (!a[j + 3]) return;
      const i = Y * W + X,
        e = (X >= d && Y >= d ? lum(i - d * W - d) : 1) - (X + d < W && Y + d < H ? lum(i + d * W + d) : 1),
        L = ((0.3 * a[j] + 0.59 * a[j + 1] + 0.11 * a[j + 2]) / 255) * 0.55 + 0.35;
      const b = [78 + 148 * L, 60 + 146 * L, 40 + 130 * L];
      for (let n = 0; n < 3; n++) a[j + n] = Math.max(0, Math.min(255, b[n] - e * 120));
    })
  );
};
FXD['素材'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o);
  fxPut(x, m);
  fxU(x, k);
  x.save();
  x.beginPath();
  x.rect(0, 12, 250, 292);
  x.clip();
  if (s === '木') {
    const q = fxRng(3);
    x.fillStyle = fxGrad(
      [
        [0, '#C08B58'],
        [0.5, '#D2A06A'],
        [1, '#B47E4C']
      ],
      x,
      0,
      0,
      250,
      0
    );
    x.fillRect(0, 12, 250, 292);
    for (let i = 0; i < 80; i++) {
      const y = 8 + q() * 300,
        p1 = q() * 6,
        p2 = q() * 6;
      x.beginPath();
      for (let xx = -10; xx <= 260; xx += 6) x.lineTo(xx, y + 4 * Math.sin(xx / 45 + p1) + 1.6 * Math.sin(xx / 13 + p2));
      x.strokeStyle = `rgba(105,62,28,${0.1 + q() * 0.22})`;
      x.lineWidth = 0.5 + q() * 1.8;
      x.stroke();
    }
    [
      [190, 90],
      [70, 250]
    ].forEach(([kx, ky]) => {
      for (let r = 2; r < 16; r += 2.6) {
        x.beginPath();
        x.ellipse(kx, ky, r * 1.8, r * 0.7, 0, 0, Math.PI * 2);
        x.strokeStyle = `rgba(95,55,25,${0.4 - r / 50})`;
        x.lineWidth = 1;
        x.stroke();
      }
    });
  } else if (s === '石') {
    const q = fxRng(4);
    x.fillStyle = '#A6A6AB';
    x.fillRect(0, 12, 250, 292);
    const C = ['#6E6E74', '#C9C9CF', '#58585E', '#E4E4E8', '#8A8A90'];
    for (let i = 0; i < 3200; i++) {
      x.fillStyle = C[Math.floor(q() * 5)];
      x.globalAlpha = 0.45 + q() * 0.5;
      x.beginPath();
      x.arc(q() * 250, 12 + q() * 292, 0.3 + q(), 0, Math.PI * 2);
      x.fill();
    }
    x.globalAlpha = 1;
    for (let i = 0; i < 3; i++) {
      x.beginPath();
      x.moveTo(q() * 250, 12);
      x.bezierCurveTo(q() * 250, 100, q() * 250, 200, q() * 250, 304);
      x.strokeStyle = 'rgba(255,255,255,.35)';
      x.lineWidth = 0.8;
      x.stroke();
    }
  } else {
    const q = fxRng(5);
    x.fillStyle = '#F1ECDF';
    x.fillRect(0, 12, 250, 292);
    for (let i = 0; i < 700; i++) {
      const sx = q() * 250,
        sy = 12 + q() * 292,
        a = q() * 6,
        l = 4 + q() * 10;
      x.beginPath();
      x.moveTo(sx, sy);
      x.quadraticCurveTo(sx + Math.cos(a + 1) * l * 0.5, sy + Math.sin(a + 1) * l * 0.5, sx + Math.cos(a) * l, sy + Math.sin(a) * l);
      x.strokeStyle = 'rgba(150,128,96,.13)';
      x.lineWidth = 0.4;
      x.stroke();
    }
    x.filter = fxBl(10, k);
    for (let i = 0; i < 9; i++) {
      x.beginPath();
      for (let t = 0; t < 5; t++) x.lineTo(q() * 250, 12 + q() * 292);
      x.closePath();
      x.fillStyle = i % 2 ? 'rgba(0,0,0,.025)' : 'rgba(255,255,255,.18)';
      x.fill();
    }
    x.filter = 'none';
  }
  fxFace(x, m, k);
  x.restore();
  if (s === '紙') {
    const q = fxRng(6);
    x.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 160; i++) {
      const e = Math.floor(q() * 4),
        t = q(),
        [ex, ey] = e === 0 ? [14 + t * 222, 0] : e === 1 ? [250, 14 + t * 322] : e === 2 ? [14 + t * 222, 350] : [0, 14 + t * 322];
      x.beginPath();
      x.arc(ex, ey, 0.5 + q() * 1.3, 0, Math.PI * 2);
      x.fill();
    }
    x.globalCompositeOperation = 'source-over';
  }
  x.restore();
};
const fxCloud = (x, seed, col, a0, a1, gw, gh, blur, k) => {
  const n = document.createElement('canvas');
  n.width = gw;
  n.height = gh;
  const nx = n.getContext('2d'),
    q = fxRng(seed);
  for (let i = 0; i < gw; i++)
    for (let j = 0; j < gh; j++) {
      nx.fillStyle = `rgba(${col},${a0 + q() * (a1 - a0)})`;
      nx.fillRect(i, j, 1, 1);
    }
  x.save();
  x.filter = fxBl(blur, k);
  x.imageSmoothingEnabled = true;
  x.drawImage(n, -20, -20, 290, 390);
  x.restore();
};
FXD['もや'] = (x, id, o, s) => {
  const k = o.k || 2,
    F = {
      うすい: {col: '255,255,255', base: 0.12, c: [0, 0.45], d: [0, 0.18], s: 31},
      こい: {col: '250,250,252', base: 0.33, c: [0.1, 0.72], d: [0, 0.25], s: 41},
      黄色: {col: '205,184,142', base: 0.32, c: [0.05, 0.4], d: [0, 0.15], s: 51, pre: 'contrast(.72) saturate(.6)'}
    }[s] || {col: '255,255,255', base: 0.12, c: [0, 0.45], d: [0, 0.18], s: 31};
  const m = fxBase(id, o);
  fxClear(x);
  fxU(x, k);
  fxClip(x);
  if (F.pre) x.filter = F.pre;
  x.drawImage(m, 0, 0, 250, 350);
  x.filter = 'none';
  x.fillStyle = `rgba(${F.col},${F.base})`;
  x.fillRect(0, 0, 250, 350);
  fxCloud(x, F.s, F.col, F.c[0], F.c[1], 7, 9, 14, k);
  fxCloud(x, F.s + 1, F.col, F.d[0], F.d[1], 15, 20, 6, k);
  x.restore();
};
const fxRainbow = (x, a, y0 = 12, h = 292) => {
  x.globalCompositeOperation = 'multiply';
  x.globalAlpha = a;
  x.fillStyle = fxGrad(
    ['#FFB3F2', '#A0E9FF', '#B8FFB0', '#FFF6A0', '#FFB3F2'].map((c, i, A) => [i / (A.length - 1), c]),
    x,
    0,
    304,
    250,
    12
  );
  x.fillRect(0, y0, 250, h);
  x.globalAlpha = 1;
  x.globalCompositeOperation = 'source-over';
};
FXD['ホイル'] = (x, id, o, s) => {
  const k = o.k || 2,
    m = fxBase(id, o);
  fxPut(x, m);
  fxU(x, k);
  x.beginPath();
  x.rect(0, 12, 250, 292);
  x.clip();
  x.fillStyle = fxGrad(
    [
      [0, '#B9BDC6'],
      [0.18, '#EEF0F3'],
      [0.35, '#A7ACB6'],
      [0.55, '#F4F5F7'],
      [0.75, '#B2B6BF'],
      [1, '#E6E8EC']
    ],
    x,
    0,
    12,
    250,
    304
  );
  x.fillRect(0, 12, 250, 292);
  if (s === '同心円')
    for (let r = 4, n = 0; r < 270; r += 3.2, n++) {
      x.beginPath();
      x.arc(125, 150, r, 0, Math.PI * 2);
      x.strokeStyle = n % 2 ? 'rgba(60,60,80,.13)' : 'rgba(255,255,255,.45)';
      x.lineWidth = 0.9;
      x.stroke();
    }
  if (s === 'つぶつぶ')
    for (let yy = 14, row = 0; yy < 306; yy += 7, row++)
      for (let xx = (row % 2) * 3.5; xx < 252; xx += 7) {
        x.beginPath();
        x.arc(xx, yy, 2.2, Math.PI * 0.75, Math.PI * 1.75);
        x.strokeStyle = 'rgba(255,255,255,.75)';
        x.lineWidth = 1;
        x.stroke();
        x.beginPath();
        x.arc(xx, yy, 2.2, Math.PI * 1.75, Math.PI * 2.75);
        x.strokeStyle = 'rgba(40,40,60,.2)';
        x.stroke();
      }
  fxRainbow(x, s === '同心円' ? 0.6 : s === 'つぶつぶ' ? 0.5 : 0.45);
  fxFace(x, m, k);
  x.restore();
};
FXD['ホロ'] = (x, id, o) => {
  const k = o.k || 2;
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  const r = fxGrad(
    ['#FFB3F2', '#A0E9FF', '#B8FFB0', '#FFF6A0', '#FFB3F2', '#A0E9FF'].map((c, i, A) => [i / (A.length - 1), c]),
    x,
    0,
    350,
    250,
    0
  );
  x.globalCompositeOperation = 'multiply';
  x.globalAlpha = 0.6;
  x.fillStyle = r;
  x.fillRect(0, 0, 250, 304);
  x.globalCompositeOperation = 'screen';
  x.globalAlpha = 0.5;
  x.fillRect(0, 304, 250, 46);
  x.globalAlpha = 1;
  x.fillStyle = fxGrad(
    [
      [0.4, 'rgba(255,255,255,0)'],
      [0.5, 'rgba(255,255,255,.7)'],
      [0.6, 'rgba(255,255,255,0)']
    ],
    x,
    30,
    0,
    160,
    350
  );
  x.fillRect(0, 0, 250, 350);
  x.globalCompositeOperation = 'source-over';
  x.restore();
};
FXD['箔のかけら'] = (x, id, o, s) => {
  const k = o.k || 2,
    gr = s === '銀' ? fxSilver : fxGold,
    q = fxRng(s === '銀' ? 62 : 61);
  drawCardBase(x, id, o);
  fxU(x, k);
  fxClip(x);
  for (let i = 0; i < 26; i++) {
    const cx = q() * 250,
      cy = q() * 350,
      R = 2 + q() * (i < 8 ? 14 : 6);
    x.save();
    x.shadowColor = 'rgba(0,0,0,.18)';
    x.shadowBlur = (1.5 * k) / 2;
    x.shadowOffsetY = (0.6 * k) / 2;
    x.beginPath();
    const n = 6 + Math.floor(q() * 4);
    for (let t = 0; t < n; t++) {
      const a = (t / n) * Math.PI * 2,
        r = R * (0.5 + q() * 0.7);
      x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
    }
    x.closePath();
    x.fillStyle = gr(x, cx - R, cy - R, cx + R, cy + R);
    x.fill();
    x.restore();
    if (R > 6) {
      x.beginPath();
      x.moveTo(cx - R * 0.5, cy - R * 0.2);
      x.lineTo(cx + R * 0.3, cy + R * 0.3);
      x.strokeStyle = 'rgba(255,255,255,.6)';
      x.lineWidth = 0.6;
      x.stroke();
    }
  }
  x.restore();
};
FXD['メタル'] = (x, id, o) => {
  const k = o.k || 2,
    m = fxBase(id, o),
    q = fxRng(7);
  fxPut(x, m);
  fxU(x, k);
  x.save();
  fxClip(x);
  x.beginPath();
  x.rect(0, 0, 250, 304);
  x.clip();
  x.fillStyle = fxGrad(
    [
      [0, '#8E9298'],
      [0.4, '#D3D6DA'],
      [0.6, '#B5B9BF'],
      [1, '#8A8E94']
    ],
    x,
    0,
    0,
    250,
    304
  );
  x.fillRect(0, 0, 250, 304);
  for (let i = 0; i < 1100; i++) {
    const yy = q() * 304,
      xx = q() * 250,
      l = 20 + q() * 110;
    x.fillStyle = q() < 0.5 ? `rgba(255,255,255,${0.05 + q() * 0.1})` : `rgba(40,40,50,${0.04 + q() * 0.08})`;
    x.fillRect(xx, yy, l, 0.5);
  }
  x.globalCompositeOperation = 'multiply';
  x.drawImage(m, 0, 0, m.width, 304 * k, 0, 0, 250, 304);
  x.globalCompositeOperation = 'source-over';
  [
    [12, 18],
    [238, 18],
    [12, 292],
    [238, 292]
  ].forEach(([rx, ry]) => {
    const rg = x.createRadialGradient(rx - 1, ry - 1, 0.5, rx, ry, 4);
    rg.addColorStop(0, '#FFFFFF');
    rg.addColorStop(1, '#6E7278');
    x.beginPath();
    x.arc(rx, ry, 3.6, 0, Math.PI * 2);
    x.fillStyle = rg;
    x.fill();
  });
  x.restore();
  x.strokeStyle = 'rgba(255,255,255,.6)';
  x.lineWidth = 1.2;
  rr(x, 1, 1, 248, 348, 13);
  x.stroke();
  x.restore();
};
const fxGauge = (x, m, k) => {
  const g = fxCopy(m);
  fxPx(g, (a, j) => {
    if (a[j + 3]) a[j + 3] *= Math.min(1, fxDev(a, j) * 5);
  });
  x.drawImage(g, 8 * k, 40 * k, 24 * k, 260 * k, 8, 40, 24, 260);
}; /* 過熱度のメーターだけを写す（白いところは透かす） */
FXD['枠'] = (x, id, o, s) => {
  const k = o.k || 2,
    [ab, nm] = CARDS[id],
    col = fxCol(id),
    m = fxBase(id, o);
  if (s === 'なし') {
    fxPut(x, m);
    fxU(x, k);
    fxClip(x);
    fxWhite(x, [0, 0, 250, 12]);
    x.restore();
    return;
  }
  if (s === 'フルアート') {
    fxPut(x, m);
    fxU(x, k);
    fxClip(x);
    x.fillStyle = col;
    x.fillRect(0, 0, 250, 304);
    fxGauge(x, m, k);
    x.save();
    x.shadowColor = 'rgba(0,0,0,.18)';
    x.shadowBlur = (8 * k) / 2;
    fxAbbr(x, ab, 132, 150, 'rgba(255,255,255,.95)', null, 170, -6);
    x.restore();
    x.fillStyle = '#fff';
    x.font = `700 13px ${SG}`;
    x.textAlign = 'left';
    x.textBaseline = 'top';
    x.fillText(ab, 14, 23);
    x.font = `900 17px ${JP}`;
    x.textAlign = 'center';
    wrapText(x, nm, 222).forEach((ln, i) => x.fillText(ln, 125, 246 + i * 23));
    x.font = `700 11px ${JP}`;
    x.textAlign = 'right';
    x.textBaseline = 'alphabetic';
    x.fillText(GROUPS[CARDS[id][3]], 236, 294);
    x.restore();
    return;
  }
  if (s === '拡張アート') {
    fxPut(x, m);
    fxU(x, k);
    fxClip(x);
    fxWhite(x, [30, 100, 214, 110]);
    fxAbbr(x, ab, 128, 126, col, '#A0A0A0', 170, -6);
    x.font = `900 17px ${JP}`;
    x.fillStyle = '#1B1B1F';
    x.textAlign = 'center';
    x.textBaseline = 'top';
    wrapText(x, nm, 222).forEach((ln, i) => x.fillText(ln, 125, 204 + i * 23));
    x.restore();
    return;
  }
  if (s === '太い枠') {
    fxPut(x, m);
    fxU(x, k);
    fxClip(x);
    fxWhite(x, [0, 0, 250, 12]);
    x.strokeStyle = col;
    x.lineWidth = 10;
    rr(x, 5, 5, 240, 340, 10);
    x.stroke();
    x.strokeStyle = 'rgba(0,0,0,.18)';
    x.lineWidth = 0.8;
    rr(x, 10.5, 10.5, 229, 329, 6);
    x.stroke();
    x.restore();
    return;
  }
  if (s === '旧枠') {
    fxPut(x, m);
    fxU(x, k);
    fxClip(x);
    x.fillStyle = col;
    x.fillRect(0, 0, 250, 304);
    x.fillStyle = 'rgba(255,255,255,.5)';
    rr(x, 16, 60, 218, 196, 4);
    x.fill();
    x.strokeStyle = 'rgba(0,0,0,.12)';
    x.lineWidth = 1;
    x.stroke();
    x.beginPath();
    x.moveTo(52.5, 16);
    x.lineTo(238, 16);
    x.lineTo(238, 48);
    x.lineTo(52.5, 48);
    x.arc(32, 32, 26, 0.662, -0.662, true);
    x.closePath();
    x.fillStyle = '#fff';
    x.fill();
    x.font = `900 15px ${JP}`;
    x.fillStyle = '#1B1B1F';
    x.textAlign = 'left';
    x.textBaseline = 'middle';
    x.fillText(nm, 64, 32);
    const coin = (cx, cy, rot) => {
      x.save();
      x.translate(cx, cy);
      x.rotate(rot);
      const rg = x.createRadialGradient(-6, -6, 2, 0, 0, 22);
      rg.addColorStop(0, '#FFFFFF');
      rg.addColorStop(0.6, '#C9CCD2');
      rg.addColorStop(1, '#8E9298');
      x.beginPath();
      x.arc(0, 0, 21, 0, Math.PI * 2);
      x.fillStyle = rg;
      x.fill();
      x.strokeStyle = '#7A7E86';
      x.lineWidth = 0.8;
      x.stroke();
      x.font = `700 14px ${SG}`;
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      x.lineJoin = 'round';
      x.lineWidth = 2.5;
      x.strokeStyle = '#1B1B1F';
      x.strokeText(ab, 0, 1);
      x.fillStyle = col;
      x.fillText(ab, 0, 1);
      x.restore();
    };
    coin(32, 32, 0);
    coin(218, 278, Math.PI);
    x.restore();
    return;
  }
  if (s === '新枠') {
    fxClear(x);
    fxU(x, k);
    rr(x, 0, 0, 250, 350, 22);
    x.clip();
    fxWhite(x, [0, 0, 250, 350]);
    x.fillStyle = col;
    x.fillRect(0, 0, 8, 350);
    [
      [10, 16, 90, 24],
      [8, 40, 24, 258],
      [30, 100, 214, 110],
      [140, 282, 100, 16]
    ].forEach(r => x.drawImage(m, r[0] * k, r[1] * k, r[2] * k, r[3] * k, r[0] + 4, r[1], r[2], r[3]));
    x.save();
    x.shadowColor = 'rgba(0,0,0,.25)';
    x.shadowBlur = (6 * k) / 2;
    x.shadowOffsetY = k;
    rr(x, 18, 300, 220, 40, 14);
    x.fillStyle = '#1B1B1F';
    x.fill();
    x.restore();
    x.save();
    rr(x, 18, 300, 220, 40, 14);
    x.clip();
    x.drawImage(m, 0, 306 * k, 250 * k, 42 * k, 10, 299, 236, 42);
    x.restore();
    x.restore();
    return;
  }
  if (s === '未来枠') {
    fxClear(x);
    fxU(x, k);
    const cut = i => {
      x.beginPath();
      x.moveTo(14 + i, i);
      x.lineTo(236 - i, i);
      x.lineTo(250 - i, 14 + i);
      x.lineTo(250 - i, 336 - i);
      x.lineTo(236 - i, 350 - i);
      x.lineTo(14 + i, 350 - i);
      x.lineTo(i, 336 - i);
      x.lineTo(i, 14 + i);
      x.closePath();
    };
    x.save();
    cut(0);
    x.clip();
    x.fillStyle = '#0D1321';
    x.fillRect(0, 0, 250, 350);
    x.strokeStyle = 'rgba(41,231,255,.06)';
    x.lineWidth = 0.6;
    for (let g = 0; g < 350; g += 14) {
      x.beginPath();
      x.moveTo(0, g);
      x.lineTo(250, g);
      x.stroke();
    }
    for (let g = 0; g < 250; g += 14) {
      x.beginPath();
      x.moveTo(g, 0);
      x.lineTo(g, 350);
      x.stroke();
    }
    fxGauge(x, m, k);
    x.drawImage(m, 0, 304 * k, 250 * k, 46 * k, 0, 304, 250, 46);
    x.restore();
    x.save();
    x.shadowColor = '#29E7FF';
    x.shadowBlur = (8 * k) / 2;
    x.strokeStyle = 'rgba(41,231,255,.85)';
    x.lineWidth = 1.2;
    cut(4);
    x.stroke();
    x.font = `700 56px ${SG}`;
    x.letterSpacing = '-2px';
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.lineWidth = 1.6;
    x.strokeStyle = '#29E7FF';
    x.strokeText(ab, 124, 145);
    x.letterSpacing = '0px';
    x.restore();
    x.font = `900 17px ${JP}`;
    x.fillStyle = '#FFFFFF';
    x.textAlign = 'center';
    x.textBaseline = 'top';
    wrapText(x, nm, 222).forEach((ln, i) => x.fillText(ln, 125, 184 + i * 23));
    x.font = `700 7px ${SG}`;
    x.fillStyle = 'rgba(41,231,255,.75)';
    x.textAlign = 'left';
    x.fillText('RARITY-' + id, 16, 14);
    x.textAlign = 'right';
    x.fillText(ab, 234, 14);
    x.restore();
    return;
  }
  /* ショーケース：金のかざり枠 */
  fxPut(x, m);
  fxU(x, k);
  const G = fxGold(x, 0, 0, 250, 350);
  x.strokeStyle = G;
  x.lineWidth = 2;
  rr(x, 9, 20, 232, 278, 6);
  x.stroke();
  x.lineWidth = 0.8;
  rr(x, 14, 25, 222, 268, 4);
  x.stroke();
  [
    [14, 25, 1, 1],
    [236, 25, -1, 1],
    [14, 293, 1, -1],
    [236, 293, -1, -1]
  ].forEach(([cx, cy, sx, sy]) => {
    for (const r of [6, 10, 14]) {
      x.beginPath();
      x.arc(
        cx,
        cy,
        r,
        sx > 0 ? (sy > 0 ? 0 : -Math.PI / 2) : sy > 0 ? Math.PI / 2 : Math.PI,
        sx > 0 ? (sy > 0 ? Math.PI / 2 : 0) : sy > 0 ? Math.PI : Math.PI * 1.5
      );
      x.lineWidth = r === 14 ? 1.4 : 0.8;
      x.stroke();
    }
    x.beginPath();
    x.moveTo(cx + sx * 20, cy + sy * 20);
    x.lineTo(cx + sx * 24, cy + sy * 24 - sy * 4);
    x.lineTo(cx + sx * 28, cy + sy * 24);
    x.lineTo(cx + sx * 24, cy + sy * 28);
    x.closePath();
    x.fillStyle = G;
    x.fill();
  });
  [
    [125, 20],
    [125, 298]
  ].forEach(([cx, cy]) => {
    x.beginPath();
    x.moveTo(cx - 8, cy);
    x.lineTo(cx, cy - 5);
    x.lineTo(cx + 8, cy);
    x.lineTo(cx, cy + 5);
    x.closePath();
    x.fillStyle = G;
    x.fill();
    x.beginPath();
    x.moveTo(cx - 30, cy);
    x.lineTo(cx - 12, cy);
    x.moveTo(cx + 12, cy);
    x.lineTo(cx + 30, cy);
    x.lineWidth = 1.4;
    x.stroke();
  });
  x.restore();
};
FXD['異画'] = (x, id, o) => {
  const k = o.k || 2,
    c = fxCol(id);
  drawCardBase(x, id, o);
  fxU(x, k);
  fxWhite(x, [30, 100, 214, 80]);
  x.translate(124, 142);
  x.rotate(-0.12);
  x.font = `italic 700 66px ${SERIF}`;
  x.textAlign = 'center';
  x.textBaseline = 'middle';
  x.lineWidth = 1.2;
  x.strokeStyle = '#6E7888';
  x.fillStyle = c;
  x.fillText(CARDS[id][0], 0, 0);
  x.strokeText(CARDS[id][0], 0, 0);
  const w = x.measureText(CARDS[id][0]).width;
  x.beginPath();
  x.moveTo(-w / 2 - 6, 30);
  x.quadraticCurveTo(0, 40, w / 2 + 10, 22);
  x.strokeStyle = c;
  x.lineWidth = 3;
  x.lineCap = 'round';
  x.stroke();
  x.restore();
};

/* 裏の面：両面表は表の絵、裏面ズレは模様がずれて白いふちが出る。ほかはふつうの裏 */
const BACK_FX = new Set(['両面表', '裏面ズレ']);
function drawBackFor(ctx, id, k) {
  const f = fxKind(id);
  if (f === '両面表') return drawCard(ctx, id, {k, hidden: true});
  if (f === '裏面ズレ') {
    const b = fxCv(k);
    drawBack(b.getContext('2d'), k);
    fxClear(ctx);
    fxU(ctx, k);
    fxClip(ctx);
    fxWhite(ctx, [0, 0, 250, 350]);
    ctx.drawImage(b, 20, 14, 250, 350);
    ctx.restore();
    return;
  }
  fxClear(ctx);
  drawBack(ctx, k);
}
