# 演出の候補 6「素材・加工」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
# 注意：JS の中では行の途中に // を書かない（後ろが消える）。/* */ を使う
import asyncio, sys, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
JS = r'''async () => {
  const W = 500, H = 700, K = 2, JPF = '"Noto Sans JP",sans-serif', SGF = '"Space Grotesk","Noto Sans JP",sans-serif';
  await document.fonts.load('700 64px "Noto Serif CJK JP"', 'IG');
  const mk = (w = W, h = H) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const card = async (id) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + 'RARITY-174'); const c = mk(); drawCard(c.getContext('2d'), id, {k: K}); return c; };
  const u = x => { x.save(); x.scale(K, K); return x; };
  const clipCard = x => { rr(x, 0, 0, 250, 350, 14); x.clip(); };
  const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const copy = m => { const c = mk(m.width, m.height); c.getContext('2d').drawImage(m, 0, 0); return c; };
  const px = (c, fn) => { const x = c.getContext('2d'), d = x.getImageData(0, 0, c.width, c.height), a = d.data, w = c.width; for (let i = 0, n = a.length / 4; i < n; i++) fn(a, i * 4, i % w, (i / w) | 0); x.putImageData(d, 0, 0); return c; };
  const dev = (a, j) => (255 - Math.min(a[j], a[j + 1], a[j + 2])) / 255;
  const white = (x, r) => { x.fillStyle = '#FFFFFF'; x.fillRect(r[0], r[1], r[2], r[3]); };
  const face = (x, m) => { x.globalCompositeOperation = 'multiply'; x.drawImage(m, 0, 24, 500, 584, 0, 12, 250, 292); x.globalCompositeOperation = 'source-over'; }; /* 白い面の上の文字などを、素材の上に重ねる */
  const abbr = (x, t, cx, cy, fill, stroke, size = 56, ls = -2, font = SGF) => { x.font = `700 ${size}px ${font}`; x.letterSpacing = ls + 'px'; x.textAlign = 'center'; x.textBaseline = 'middle'; if (stroke) { x.lineJoin = 'round'; x.lineWidth = 2; x.strokeStyle = stroke; x.strokeText(t, cx, cy); } x.fillStyle = fill; x.fillText(t, cx, cy); x.letterSpacing = '0px'; };
  const gold = (x, x0, y0, x1, y1) => { const g = x.createLinearGradient(x0, y0, x1, y1); [[0, '#8C6D1F'], [.3, '#F7E08A'], [.5, '#C9A227'], [.75, '#FFF3B0'], [1, '#9C7A1E']].forEach(([t, c]) => g.addColorStop(t, c)); return g; };
  const silver = (x, x0, y0, x1, y1) => { const g = x.createLinearGradient(x0, y0, x1, y1); [[0, '#7E8288'], [.3, '#F2F3F5'], [.5, '#A9ADB4'], [.75, '#FFFFFF'], [1, '#8C9096']].forEach(([t, c]) => g.addColorStop(t, c)); return g; };
  const noWhite = m => px(copy(m), (a, j) => { if (a[j + 3]) a[j + 3] *= Math.min(1, dev(a, j) * 5); });
  const out = {};
  /* ---- クリア：透明なプラスチック。刷ったところだけ見え、ふちが光る ---- */
  { const c = px(copy(await card(158)), (a, j, X, Y) => { if (!a[j + 3] || Y >= 608) return; const d = dev(a, j), al = Math.min(1, Math.max(.16, d * 3)); if (d < .15) { a[j] = 232; a[j + 1] = 244; a[j + 2] = 255; } a[j + 3] *= al; });
    const x = u(c.getContext('2d')); x.save(); clipCard(x); const g = x.createLinearGradient(0, 0, 250, 350); [[.25, 0], [.36, .4], [.45, 0], [.6, 0], [.64, .25], [.68, 0]].forEach(([t, al]) => g.addColorStop(t, `rgba(255,255,255,${al})`)); x.fillStyle = g; x.fillRect(0, 0, 250, 304); x.restore();
    x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 2; rr(x, 1, 1, 248, 348, 13); x.stroke(); x.strokeStyle = 'rgba(140,180,215,.6)'; x.lineWidth = .8; rr(x, 3.5, 3.5, 243, 343, 11); x.stroke(); x.restore(); out.clear = c; }
  /* ---- トランスペアレント：ほぼ完全に透けて、刷ったところだけが浮いて見える ---- */
  { const c = px(copy(await card(616)), (a, j) => { if (!a[j + 3]) return; a[j + 3] *= Math.min(1, dev(a, j) * 3) * .92; }); const x = u(c.getContext('2d')); x.strokeStyle = 'rgba(255,255,255,.45)'; x.lineWidth = 1; rr(x, .5, .5, 249, 349, 14); x.stroke(); x.restore(); out.transparent = c; }
  /* ---- ゴーストレア：白く半分透けて、少しずれた残像。文字だけは濃いまま（ユーザーの指定）---- */
  { const m = await card(78), gh = px(copy(m), (a, j) => { if (!a[j + 3]) return; a[j] = a[j] * .35 + 235 * .65; a[j + 1] = a[j + 1] * .35 + 240 * .65; a[j + 2] = a[j + 2] * .35 + 250 * .65; a[j + 3] *= .55; });
    const tx = px(copy(m), (a, j, X, Y) => { if (!a[j + 3]) return; const r = a[j], g = a[j + 1], b = a[j + 2], L = (.3 * r + .59 * g + .11 * b) / 255, sat = (Math.max(r, g, b) - Math.min(r, g, b)) / 255, G = [r * .35 + 235 * .65, g * .35 + 240 * .65, b * .35 + 250 * .65];
      let t, col; if (Y < 608) { t = Math.max(0, Math.min(1, (.75 - L) / .5)); col = [r, g, b]; } else { t = Math.max(0, Math.min(1, (L - .3) / .5)); col = sat > .25 ? [r, g, b] : [27, 27, 31]; } /* 下の帯は、白い文字を濃い字にする */
      for (let k = 0; k < 3; k++) a[j + k] = G[k] + (col[k] - G[k]) * t; a[j + 3] = a[j + 3] * (.55 + .45 * t); });
    const c = mk(), x = c.getContext('2d'); x.filter = 'blur(4px)'; x.globalAlpha = .35; x.drawImage(gh, 14, -10); x.filter = 'none'; x.globalAlpha = 1; x.drawImage(tx, 0, 0); out.ghost = c; }
  /* ---- カモフラージュ：面が迷彩柄で、文字がまぎれる ---- */
  { const m = await card(619), c = copy(m), x = u(c.getContext('2d')), q = rng(9); x.save(); x.beginPath(); x.rect(0, 12, 250, 292); x.clip(); x.fillStyle = '#78866B'; x.fillRect(0, 12, 250, 292);
    ['#C2B280', '#4B5320', '#3B2F2F', '#4B5320', '#C2B280'].forEach((cc, k) => { for (let i = 0; i < 9; i++) { const cx = q() * 250, cy = 12 + q() * 292, R = 12 + q() * 18; x.beginPath(); for (let t = 0; t < 12; t++) { const a = t / 12 * Math.PI * 2, r = R * (.55 + q() * .6); x.lineTo(cx + Math.cos(a) * r * 1.4, cy + Math.sin(a) * r); } x.closePath(); x.fillStyle = cc; x.fill(); } });
    face(x, m); x.restore(); x.restore(); out.camo = c; }
  /* ---- レンチキュラー：見る角度で、色と位置が切りかわる（細いすじが入る）---- */
  const lent = async (col, dx, dy, key) => { const c = await card(161), x = u(c.getContext('2d')); clipCard(x); x.fillStyle = col; x.fillRect(0, 0, 250, 12); white(x, [34, 104, 204, 74]); abbr(x, 'LNT', 124 + dx, 145 + dy, col, '#A0A0A0');
    for (let xx = 0; xx < 250; xx += 3) { x.fillStyle = 'rgba(0,0,0,.05)'; x.fillRect(xx, 0, 1, 350); x.fillStyle = 'rgba(255,255,255,.14)'; x.fillRect(xx + 1.5, 0, .8, 350); } x.restore(); out[key] = c; };
  await lent('#FF7EB6', -8, 4, 'lentA'); await lent('#7EC8FF', 10, -6, 'lentB');
  /* ---- 蓄光：明るいところではふつう、暗いところで刷ったところが緑に光る ---- */
  { const m = await card(162); out.glowA = m; const g = px(copy(m), (a, j, X, Y) => { if (Y >= 608 || !a[j + 3]) { a[j + 3] = 0; return; } const d = dev(a, j); a[j] = 157; a[j + 1] = 255; a[j + 2] = 176; a[j + 3] = 255 * Math.min(1, d * 1.6); });
    const c = mk(), x = c.getContext('2d'); x.save(); x.scale(K, K); clipCard(x); x.fillStyle = '#0B1020'; x.fillRect(0, 0, 250, 350); x.restore();
    x.save(); x.scale(K, K); clipCard(x); x.scale(1 / K, 1 / K); x.filter = 'blur(6px)'; x.globalAlpha = .85; x.drawImage(g, 0, 0); x.filter = 'none'; x.globalAlpha = 1; x.drawImage(g, 0, 0); x.restore(); x.drawImage(m, 0, 608, 500, 92, 0, 608, 500, 92); out.glowB = c; }
  /* ---- 示温インク：指でさわったところだけ、色が変わる ---- */
  { const m = await card(164); out.thermoA = m; const h = px(copy(m), (a, j, X, Y) => { if (!a[j + 3] || Y >= 608) { a[j + 3] = 0; return; } const d = dev(a, j); if (d < .04) { a[j + 3] = 0; return; } a[j] = a[j] + (255 - a[j]) * .8; a[j + 1] = a[j + 1] + (160 - a[j + 1]) * .8; a[j + 2] = a[j + 2] + (205 - a[j + 2]) * .8; }), hx = h.getContext('2d');
    hx.globalCompositeOperation = 'destination-in'; hx.save(); hx.translate(262, 290); hx.rotate(-.35); hx.scale(1, 1.35); const rg = hx.createRadialGradient(0, 0, 30, 0, 0, 100); rg.addColorStop(0, 'rgba(0,0,0,1)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); hx.fillStyle = rg; hx.fillRect(-200, -200, 400, 400); hx.restore();
    const c = copy(m), x = c.getContext('2d'); x.drawImage(h, 0, 0); x.save(); x.translate(262, 290); x.rotate(-.35); x.strokeStyle = 'rgba(0,0,0,.045)'; x.lineWidth = 1.2; for (let r = 10; r < 90; r += 7) { x.beginPath(); x.ellipse(0, 0, r, r * 1.35, 0, 0, Math.PI * 2); x.stroke(); } x.restore(); out.thermoB = c; }
  /* ---- エンボス・デボス：面が白一色になり、文字などが浮き上がる（へこむ）---- */
  const relief = (m, sign) => { const t = mk(), tx = t.getContext('2d'); tx.filter = 'blur(2px)'; tx.drawImage(m, 0, 0); const T = tx.getImageData(0, 0, W, H).data; const ink = i => T[i * 4 + 3] ? (255 - Math.min(T[i * 4], T[i * 4 + 1], T[i * 4 + 2])) / 255 : 0;
    return px(copy(m), (a, j, X, Y) => { if (Y < 26 || Y >= 606 || !a[j + 3]) return; const i = Y * W + X, d = 3, e = (X + d < W && Y + d < H ? ink(i + d * W + d) : 0) - (X >= d ? ink(i - d * W - d) : 0); const v = Math.max(0, Math.min(255, 236 + sign * e * 115)); a[j] = a[j + 1] = v; a[j + 2] = Math.min(255, v + 2); }); };
  out.emboss = relief(await card(156), 1); out.deboss = relief(await card(157), -1);
  /* ---- 立体：大きな略号が、厚みのある立体の文字 ---- */
  { const c = await card(160), x = u(c.getContext('2d')); white(x, [30, 100, 214, 82]); x.save(); x.filter = 'blur(4px)'; x.fillStyle = 'rgba(0,0,0,.18)'; x.beginPath(); x.ellipse(132, 178, 70, 5, 0, 0, Math.PI * 2); x.fill(); x.restore();
    for (let k = 12; k >= 1; k--) { const s = Math.round(90 + k * 3); abbr(x, 'RT', 124 + k * .8, 145 + k * .8, `rgb(${s - 20},${s - 8},${s + 6})`, null); } abbr(x, 'RT', 124, 145, '#A9B4C2', '#7A8494'); x.restore(); out.rittai = c; }
  /* ---- レリーフレア：カード全体が、ブロンズの浮き彫りの板 ---- */
  { const m = await card(76), t = mk(), tx = t.getContext('2d'); tx.filter = 'blur(2px)'; tx.drawImage(m, 0, 0); const T = tx.getImageData(0, 0, W, H).data; const lum = i => T[i * 4 + 3] ? (.3 * T[i * 4] + .59 * T[i * 4 + 1] + .11 * T[i * 4 + 2]) / 255 : 1;
    out.relief = px(copy(m), (a, j, X, Y) => { if (!a[j + 3]) return; const i = Y * W + X, d = 3, e = (X >= d && Y >= d ? lum(i - d * W - d) : 1) - (X + d < W && Y + d < H ? lum(i + d * W + d) : 1), L = (.3 * a[j] + .59 * a[j + 1] + .11 * a[j + 2]) / 255 * .55 + .35;
      const base = [78 + (226 - 78) * L, 60 + (206 - 60) * L, 40 + (170 - 40) * L]; for (let k = 0; k < 3; k++) a[j + k] = Math.max(0, Math.min(255, base[k] - e * 120)); }); }
  /* ---- ウッド・ストーン・ペーパー：白い面がその素材 ---- */
  { const m = await card(620), c = copy(m), x = u(c.getContext('2d')), q = rng(3); x.save(); x.beginPath(); x.rect(0, 12, 250, 292); x.clip(); const g = x.createLinearGradient(0, 0, 250, 0); g.addColorStop(0, '#C08B58'); g.addColorStop(.5, '#D2A06A'); g.addColorStop(1, '#B47E4C'); x.fillStyle = g; x.fillRect(0, 12, 250, 292);
    for (let i = 0; i < 80; i++) { const y = 8 + q() * 300, ph = q() * 6, ph2 = q() * 6; x.beginPath(); for (let xx = -10; xx <= 260; xx += 6) x.lineTo(xx, y + 4 * Math.sin(xx / 45 + ph) + 1.6 * Math.sin(xx / 13 + ph2)); x.strokeStyle = `rgba(105,62,28,${.1 + q() * .22})`; x.lineWidth = .5 + q() * 1.8; x.stroke(); }
    [[190, 90], [70, 250]].forEach(([kx, ky]) => { for (let r = 2; r < 16; r += 2.6) { x.beginPath(); x.ellipse(kx, ky, r * 1.8, r * .7, 0, 0, Math.PI * 2); x.strokeStyle = `rgba(95,55,25,${.4 - r / 50})`; x.lineWidth = 1; x.stroke(); } });
    face(x, m); x.restore(); x.restore(); out.wood = c; }
  { const m = await card(621), c = copy(m), x = u(c.getContext('2d')), q = rng(4); x.save(); x.beginPath(); x.rect(0, 12, 250, 292); x.clip(); x.fillStyle = '#A6A6AB'; x.fillRect(0, 12, 250, 292);
    const C = ['#6E6E74', '#C9C9CF', '#58585E', '#E4E4E8', '#8A8A90']; for (let i = 0; i < 3200; i++) { x.fillStyle = C[Math.floor(q() * 5)]; x.globalAlpha = .45 + q() * .5; x.beginPath(); x.arc(q() * 250, 12 + q() * 292, .3 + q() * 1, 0, Math.PI * 2); x.fill(); } x.globalAlpha = 1;
    for (let i = 0; i < 3; i++) { x.beginPath(); x.moveTo(q() * 250, 12); x.bezierCurveTo(q() * 250, 100, q() * 250, 200, q() * 250, 304); x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = .8; x.stroke(); }
    face(x, m); x.restore(); x.restore(); out.stone = c; }
  { const m = await card(622), c = copy(m), x = u(c.getContext('2d')), q = rng(5); x.save(); x.beginPath(); x.rect(0, 12, 250, 292); x.clip(); x.fillStyle = '#F1ECDF'; x.fillRect(0, 12, 250, 292);
    for (let i = 0; i < 700; i++) { const sx = q() * 250, sy = 12 + q() * 292, a = q() * 6, l = 4 + q() * 10; x.beginPath(); x.moveTo(sx, sy); x.quadraticCurveTo(sx + Math.cos(a + 1) * l * .5, sy + Math.sin(a + 1) * l * .5, sx + Math.cos(a) * l, sy + Math.sin(a) * l); x.strokeStyle = 'rgba(150,128,96,.13)'; x.lineWidth = .4; x.stroke(); }
    x.filter = 'blur(10px)'; for (let i = 0; i < 9; i++) { x.beginPath(); for (let t = 0; t < 5; t++) x.lineTo(q() * 250, 12 + q() * 292); x.closePath(); x.fillStyle = i % 2 ? 'rgba(0,0,0,.025)' : 'rgba(255,255,255,.18)'; x.fill(); } x.filter = 'none';
    face(x, m); x.restore(); x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 160; i++) { const s = Math.floor(q() * 4), t = q(), [ex, ey] = s === 0 ? [14 + t * 222, 0] : s === 1 ? [250, 14 + t * 322] : s === 2 ? [14 + t * 222, 350] : [0, 14 + t * 322]; x.beginPath(); x.arc(ex, ey, .5 + q() * 1.3, 0, Math.PI * 2); x.fill(); }
    x.restore(); out.paper = c; }
  /* ---- ミスト・フォグ・ヘイズ：もやがかかる（うすい・こい・黄色っぽい）---- */
  const cloud = (x, seed, col, a0, a1, gw, gh, blur) => { const n = mk(gw, gh), nx = n.getContext('2d'), q = rng(seed); for (let i = 0; i < gw; i++) for (let j = 0; j < gh; j++) { nx.fillStyle = `rgba(${col},${a0 + q() * (a1 - a0)})`; nx.fillRect(i, j, 1, 1); } x.save(); x.filter = `blur(${blur}px)`; x.imageSmoothingEnabled = true; x.drawImage(n, -20, -20, 290, 390); x.restore(); };
  const fog = async (id, key, f) => { const m = await card(id), c = mk(), x = u(c.getContext('2d')); clipCard(x); if (f.pre) x.filter = f.pre; x.drawImage(m, 0, 0, 250, 350); x.filter = 'none';
    x.fillStyle = `rgba(${f.col},${f.base})`; x.fillRect(0, 0, 250, 350); cloud(x, f.s, f.col, f.c[0], f.c[1], 7, 9, 14); cloud(x, f.s + 1, f.col, f.d[0], f.d[1], 15, 20, 6); x.restore(); out[key] = c; };
  await fog(830, 'mist', {col: '255,255,255', base: .12, c: [0, .45], d: [0, .18], s: 31}); await fog(831, 'fog', {col: '250,250,252', base: .33, c: [.1, .72], d: [0, .25], s: 41}); /* ユーザーの指定で少し弱めた（前は base .42、c .15〜.85、d 0〜.3） */
  await fog(832, 'haze', {col: '205,184,142', base: .32, c: [.05, .4], d: [0, .15], s: 51, pre: 'contrast(.72) saturate(.6)'});
  /* ---- 光るもの：ホイル・エッチングホイル・テクスチャーホイル・全面ホロ ---- */
  const foilBase = (x, rb) => { const g = x.createLinearGradient(0, 12, 250, 304); [[0, '#B9BDC6'], [.18, '#EEF0F3'], [.35, '#A7ACB6'], [.55, '#F4F5F7'], [.75, '#B2B6BF'], [1, '#E6E8EC']].forEach(([t, cc]) => g.addColorStop(t, cc)); x.fillStyle = g; x.fillRect(0, 12, 250, 292);
    if (rb) { const r = x.createLinearGradient(0, 304, 250, 12); ['#FFB3F2', '#A0E9FF', '#B8FFB0', '#FFF6A0', '#FFB3F2'].forEach((cc, i, A) => r.addColorStop(i / (A.length - 1), cc)); x.globalCompositeOperation = 'multiply'; x.globalAlpha = rb; x.fillStyle = r; x.fillRect(0, 12, 250, 292); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; } };
  const foilCard = async (id, key, extra, rb = .55) => { const m = await card(id), c = copy(m), x = u(c.getContext('2d')); x.save(); x.beginPath(); x.rect(0, 12, 250, 292); x.clip(); foilBase(x, 0); if (extra) extra(x); foilBase2(x, rb); face(x, m); x.restore(); x.restore(); out[key] = c; };
  const foilBase2 = (x, rb) => { const r = x.createLinearGradient(0, 304, 250, 12); ['#FFB3F2', '#A0E9FF', '#B8FFB0', '#FFF6A0', '#FFB3F2'].forEach((cc, i, A) => r.addColorStop(i / (A.length - 1), cc)); x.globalCompositeOperation = 'multiply'; x.globalAlpha = rb; x.fillStyle = r; x.fillRect(0, 12, 250, 292); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; };
  await foilCard(148, 'foil', null, .45);
  await foilCard(149, 'etching', x => { for (let r = 4, k = 0; r < 270; r += 3.2, k++) { x.beginPath(); x.arc(125, 150, r, 0, Math.PI * 2); x.strokeStyle = k % 2 ? 'rgba(60,60,80,.13)' : 'rgba(255,255,255,.45)'; x.lineWidth = .9; x.stroke(); } }, .6);
  await foilCard(150, 'texture', x => { for (let yy = 14, row = 0; yy < 306; yy += 7, row++) for (let xx = (row % 2) * 3.5; xx < 252; xx += 7) { x.beginPath(); x.arc(xx, yy, 2.2, Math.PI * .75, Math.PI * 1.75); x.strokeStyle = 'rgba(255,255,255,.75)'; x.lineWidth = 1; x.stroke(); x.beginPath(); x.arc(xx, yy, 2.2, Math.PI * 1.75, Math.PI * 2.75); x.strokeStyle = 'rgba(40,40,60,.2)'; x.stroke(); } }, .5);
  { const c = await card(151), x = u(c.getContext('2d')); clipCard(x); const r = x.createLinearGradient(0, 350, 250, 0); ['#FFB3F2', '#A0E9FF', '#B8FFB0', '#FFF6A0', '#FFB3F2', '#A0E9FF'].forEach((cc, i, A) => r.addColorStop(i / (A.length - 1), cc));
    x.globalCompositeOperation = 'multiply'; x.globalAlpha = .6; x.fillStyle = r; x.fillRect(0, 0, 250, 304); x.globalCompositeOperation = 'screen'; x.globalAlpha = .5; x.fillRect(0, 304, 250, 46); x.globalAlpha = 1;
    const s = x.createLinearGradient(30, 0, 160, 350); [[.4, 0], [.5, .7], [.6, 0]].forEach(([t, al]) => s.addColorStop(t, `rgba(255,255,255,${al})`)); x.fillStyle = s; x.fillRect(0, 0, 250, 350); x.globalCompositeOperation = 'source-over'; x.restore(); out.fullholo = c; }
  /* ---- 箔押し・金箔・銀箔・メタル ---- */
  { const c = await card(153), x = u(c.getContext('2d')); white(x, [30, 100, 214, 110]); x.save(); x.shadowColor = 'rgba(80,55,0,.35)'; x.shadowBlur = 1; x.shadowOffsetX = .6; x.shadowOffsetY = .8;
    abbr(x, 'HK', 124, 145, gold(x, 60, 115, 190, 175), null); x.font = `900 17px ${JPF}`; x.textAlign = 'center'; x.textBaseline = 'top'; x.fillStyle = gold(x, 95, 184, 155, 204); x.fillText('箔押し', 125, 184); x.restore(); x.restore(); out.hakuoshi = c; }
  const flakes = async (id, key, grad, seed) => { const c = await card(id), x = u(c.getContext('2d')), q = rng(seed); clipCard(x);
    for (let i = 0; i < 26; i++) { const cx = q() * 250, cy = q() * 350, R = 2 + q() * (i < 8 ? 14 : 6); x.save(); x.shadowColor = 'rgba(0,0,0,.18)'; x.shadowBlur = 1.5; x.shadowOffsetY = .6; x.beginPath(); const n = 6 + Math.floor(q() * 4); for (let t = 0; t < n; t++) { const a = t / n * Math.PI * 2, r = R * (.5 + q() * .7); x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } x.closePath();
      x.fillStyle = grad(x, cx - R, cy - R, cx + R, cy + R); x.fill(); x.restore(); if (R > 6) { x.beginPath(); x.moveTo(cx - R * .5, cy - R * .2); x.lineTo(cx + R * .3, cy + R * .3); x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineWidth = .6; x.stroke(); } } x.restore(); out[key] = c; };
  await flakes(154, 'kinpaku', gold, 61); await flakes(155, 'ginpaku', silver, 62);
  { const m = await card(159), c = copy(m), x = u(c.getContext('2d')), q = rng(7); x.save(); clipCard(x); x.beginPath(); x.rect(0, 0, 250, 304); x.clip(); const g = x.createLinearGradient(0, 0, 250, 304); [[0, '#8E9298'], [.4, '#D3D6DA'], [.6, '#B5B9BF'], [1, '#8A8E94']].forEach(([t, cc]) => g.addColorStop(t, cc)); x.fillStyle = g; x.fillRect(0, 0, 250, 304);
    for (let i = 0; i < 1100; i++) { const yy = q() * 304, xx = q() * 250, l = 20 + q() * 110; x.fillStyle = q() < .5 ? `rgba(255,255,255,${.05 + q() * .1})` : `rgba(40,40,50,${.04 + q() * .08})`; x.fillRect(xx, yy, l, .5); }
    x.globalCompositeOperation = 'multiply'; x.drawImage(m, 0, 0, 500, 608, 0, 0, 250, 304); x.globalCompositeOperation = 'source-over';
    [[12, 18], [238, 18], [12, 292], [238, 292]].forEach(([rx, ry]) => { const rg = x.createRadialGradient(rx - 1, ry - 1, .5, rx, ry, 4); rg.addColorStop(0, '#FFFFFF'); rg.addColorStop(1, '#6E7278'); x.beginPath(); x.arc(rx, ry, 3.6, 0, Math.PI * 2); x.fillStyle = rg; x.fill(); });
    x.restore(); x.strokeStyle = 'rgba(255,255,255,.6)'; x.lineWidth = 1.2; rr(x, 1, 1, 248, 348, 13); x.stroke(); x.restore(); out.metal = c; }
  /* ---- 枠の種類 ---- */
  { const c = await card(167), x = u(c.getContext('2d')); clipCard(x); white(x, [0, 0, 250, 12]); x.restore(); out.borderless = c; }
  { const m = await card(168), c = copy(m), x = u(c.getContext('2d')); clipCard(x); x.fillStyle = '#A9B4C2'; x.fillRect(0, 0, 250, 304); x.drawImage(noWhite(m), 16, 80, 48, 520, 8, 40, 24, 260);
    x.save(); x.shadowColor = 'rgba(0,0,0,.18)'; x.shadowBlur = 8; abbr(x, 'FA', 132, 150, 'rgba(255,255,255,.95)', null, 170, -6); x.restore();
    x.fillStyle = '#fff'; x.font = `700 13px ${SGF}`; x.textAlign = 'left'; x.textBaseline = 'top'; x.fillText('FA', 14, 23); x.font = `900 17px ${JPF}`; x.textAlign = 'center'; x.fillText('フルアート', 125, 246); x.font = `700 11px ${JPF}`; x.textAlign = 'right'; x.textBaseline = 'alphabetic'; x.fillText(GROUPS[CARDS[168][3]], 236, 294); x.restore(); out.fullart = c; }
  { const c = await card(169), x = u(c.getContext('2d')); clipCard(x); white(x, [30, 100, 214, 110]); abbr(x, 'EA', 128, 126, '#A9B4C2', '#A0A0A0', 170, -6); x.font = `900 17px ${JPF}`; x.fillStyle = '#1B1B1F'; x.textAlign = 'center'; x.textBaseline = 'top'; x.fillText('拡張アート', 125, 204); x.restore(); out.extart = c; }
  { const c = await card(170), x = u(c.getContext('2d')); clipCard(x); white(x, [0, 0, 250, 12]); x.strokeStyle = '#A9B4C2'; x.lineWidth = 10; rr(x, 5, 5, 240, 340, 10); x.stroke(); x.strokeStyle = 'rgba(0,0,0,.18)'; x.lineWidth = .8; rr(x, 10.5, 10.5, 229, 329, 6); x.stroke(); x.restore(); out.wakuchigai = c; }
  /* 旧枠：このゲームの前のカードのデザイン（見送った「名前が主役型」）の枠 */
  { const c = await card(172), x = u(c.getContext('2d')); clipCard(x); x.fillStyle = '#A9B4C2'; x.fillRect(0, 0, 250, 304); x.fillStyle = '#D3D9E1'; rr(x, 16, 60, 218, 196, 4); x.fill(); x.strokeStyle = 'rgba(0,0,0,.12)'; x.lineWidth = 1; x.stroke();
    x.beginPath(); x.moveTo(52.5, 16); x.lineTo(238, 16); x.lineTo(238, 48); x.lineTo(52.5, 48); x.arc(32, 32, 26, .662, -.662, true); x.closePath(); x.fillStyle = '#fff'; x.fill();
    x.font = `900 15px ${JPF}`; x.fillStyle = '#1B1B1F'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText('旧枠', 64, 32);
    const coin = (cx, cy, rot) => { x.save(); x.translate(cx, cy); x.rotate(rot); const rg = x.createRadialGradient(-6, -6, 2, 0, 0, 22); rg.addColorStop(0, '#FFFFFF'); rg.addColorStop(.6, '#C9CCD2'); rg.addColorStop(1, '#8E9298'); x.beginPath(); x.arc(0, 0, 21, 0, Math.PI * 2); x.fillStyle = rg; x.fill(); x.strokeStyle = '#7A7E86'; x.lineWidth = .8; x.stroke();
      x.font = `700 14px ${SGF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.lineWidth = 2.5; x.strokeStyle = '#1B1B1F'; x.strokeText('KWK', 0, 1); x.fillStyle = '#A9B4C2'; x.fillText('KWK', 0, 1); x.restore(); };
    coin(32, 32, 0); coin(218, 278, Math.PI); x.restore(); out.kyuwaku = c; }
  /* 新枠：角がもっと丸く、色の帯が左の縦に、相場の帯が浮いた札に */
  { const m = await card(173), c = mk(), x = u(c.getContext('2d')); rr(x, 0, 0, 250, 350, 22); x.clip(); white(x, [0, 0, 250, 350]); x.fillStyle = '#A9B4C2'; x.fillRect(0, 0, 8, 350);
    [[10, 16, 90, 24], [8, 40, 24, 258], [30, 100, 214, 110], [140, 282, 100, 16]].forEach(r => x.drawImage(m, r[0] * 2, r[1] * 2, r[2] * 2, r[3] * 2, r[0] + 4, r[1], r[2], r[3]));
    x.save(); x.shadowColor = 'rgba(0,0,0,.25)'; x.shadowBlur = 6; x.shadowOffsetY = 2; rr(x, 18, 300, 220, 40, 14); x.fillStyle = '#1B1B1F'; x.fill(); x.restore(); x.save(); rr(x, 18, 300, 220, 40, 14); x.clip(); x.drawImage(m, 0, 612, 500, 84, 10, 299, 236, 42); x.restore(); x.restore(); out.shinwaku = c; }
  /* 未来枠：角を切り落とした暗い札に、光る線 */
  { const m = await card(174), c = mk(), x = u(c.getContext('2d')); const cut = (i) => { x.beginPath(); x.moveTo(14 + i, i); x.lineTo(236 - i, i); x.lineTo(250 - i, 14 + i); x.lineTo(250 - i, 336 - i); x.lineTo(236 - i, 350 - i); x.lineTo(14 + i, 350 - i); x.lineTo(i, 336 - i); x.lineTo(i, 14 + i); x.closePath(); };
    x.save(); cut(0); x.clip(); x.fillStyle = '#0D1321'; x.fillRect(0, 0, 250, 350); x.strokeStyle = 'rgba(41,231,255,.06)'; x.lineWidth = .6; for (let g = 0; g < 350; g += 14) { x.beginPath(); x.moveTo(0, g); x.lineTo(250, g); x.stroke(); } for (let g = 0; g < 250; g += 14) { x.beginPath(); x.moveTo(g, 0); x.lineTo(g, 350); x.stroke(); }
    x.drawImage(noWhite(m), 16, 80, 48, 520, 8, 40, 24, 260); x.drawImage(m, 0, 608, 500, 92, 0, 304, 250, 46); x.restore();
    x.save(); x.shadowColor = '#29E7FF'; x.shadowBlur = 8; x.strokeStyle = 'rgba(41,231,255,.85)'; x.lineWidth = 1.2; cut(4); x.stroke(); x.font = `700 56px ${SGF}`; x.letterSpacing = '-2px'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 1.6; x.strokeStyle = '#29E7FF'; x.strokeText('MRW', 124, 145); x.letterSpacing = '0px'; x.restore();
    x.font = `900 17px ${JPF}`; x.fillStyle = '#FFFFFF'; x.textAlign = 'center'; x.textBaseline = 'top'; x.fillText('未来枠', 125, 184); x.font = `700 7px ${SGF}`; x.fillStyle = 'rgba(41,231,255,.75)'; x.textAlign = 'left'; x.fillText('RARITY-174', 16, 14); x.textAlign = 'right'; x.fillText('MRW', 234, 14); x.restore(); out.miraiwaku = c; }
  /* ショーケース：金のかざり枠 */
  { const c = await card(175), x = u(c.getContext('2d')); const G = gold(x, 0, 0, 250, 350); x.strokeStyle = G; x.lineWidth = 2; rr(x, 9, 20, 232, 278, 6); x.stroke(); x.lineWidth = .8; rr(x, 14, 25, 222, 268, 4); x.stroke();
    [[14, 25, 1, 1], [236, 25, -1, 1], [14, 293, 1, -1], [236, 293, -1, -1]].forEach(([cx, cy, sx, sy]) => { for (const r of [6, 10, 14]) { x.beginPath(); x.arc(cx, cy, r, sx > 0 ? (sy > 0 ? 0 : -Math.PI / 2) : (sy > 0 ? Math.PI / 2 : Math.PI), sx > 0 ? (sy > 0 ? Math.PI / 2 : 0) : (sy > 0 ? Math.PI : Math.PI * 1.5)); x.lineWidth = r === 14 ? 1.4 : .8; x.stroke(); }
      x.beginPath(); x.moveTo(cx + sx * 20, cy + sy * 20); x.lineTo(cx + sx * 24, cy + sy * 24 - sy * 4); x.lineTo(cx + sx * 28, cy + sy * 24); x.lineTo(cx + sx * 24, cy + sy * 28); x.closePath(); x.fillStyle = G; x.fill(); });
    [[125, 20], [125, 298]].forEach(([cx, cy]) => { x.beginPath(); x.moveTo(cx - 8, cy); x.lineTo(cx, cy - 5); x.lineTo(cx + 8, cy); x.lineTo(cx, cy + 5); x.closePath(); x.fillStyle = G; x.fill(); x.beginPath(); x.moveTo(cx - 30, cy); x.lineTo(cx - 12, cy); x.moveTo(cx + 12, cy); x.lineTo(cx + 30, cy); x.lineWidth = 1.4; x.stroke(); }); x.restore(); out.showcase = c; }
  /* 異画（おまけ）：大きな略号が、ちがう書体で描かれている */
  { const c = await card(171), x = u(c.getContext('2d')); white(x, [30, 100, 214, 80]); x.save(); x.translate(124, 142); x.rotate(-.12); x.font = `italic 700 66px "Noto Serif CJK JP",serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineWidth = 1.2; x.strokeStyle = '#6E7888'; x.fillStyle = '#A9B4C2'; x.fillText('IG', 0, 0); x.strokeText('IG', 0, 0);
    x.beginPath(); x.moveTo(-48, 30); x.quadraticCurveTo(0, 40, 52, 22); x.strokeStyle = '#A9B4C2'; x.lineWidth = 3; x.lineCap = 'round'; x.stroke(); x.restore(); x.restore(); out.iga = c; }
  const r = {}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        for k, v in r.items(): open(P + f'fx6-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', len(r), list(r), errs); await b.close()
asyncio.run(main())
