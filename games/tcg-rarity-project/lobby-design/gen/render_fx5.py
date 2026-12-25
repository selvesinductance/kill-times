# 演出の候補 5「押されている・付いている」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
# 注意：JS の中では行の途中に // を書かない（後ろが消える）。/* */ を使う
import asyncio, sys, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
JS = r'''async () => {
  const W = 500, H = 700, K = 2, JPF = '"Noto Sans JP",sans-serif', SGF = '"Space Grotesk","Noto Sans JP",sans-serif';
  const EXTRA = 'たいへんよくできましたがんばりもうすこし満点100No.028/11111of1ONEOFSINCE2026PROMO非売品年月日初版第刷発行1stEDITION見本少し赤くTESTPRINT';
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const card = async (id) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + EXTRA); const c = mk(); drawCard(c.getContext('2d'), id, {k: K}); return c; };
  const u = x => { x.save(); x.scale(K, K); return x; };
  const clipCard = x => { rr(x, 0, 0, 250, 350, 14); x.clip(); };
  const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const out = {};
  /* はんこ：別の紙に描いて、かすれ（小さな穴）を入れてから、少し傾けて押す */
  const ink = (x, cx, cy, w, h, rot, fn, seed, al = .9) => { const oc = document.createElement('canvas'); oc.width = w * 2; oc.height = h * 2; const s = oc.getContext('2d'); s.scale(2, 2); fn(s); const q = rng(seed);
    s.globalCompositeOperation = 'destination-out'; for (let i = 0; i < w * h / 40; i++) { s.beginPath(); s.arc(q() * w, q() * h, .3 + q() * .8, 0, Math.PI * 2); s.fill(); }
    x.save(); x.translate(cx, cy); x.rotate(rot); x.globalAlpha = al; x.globalCompositeOperation = 'multiply'; x.drawImage(oc, -w / 2, -h / 2, w, h); x.restore(); };
  const txt = (s, t, X, Y, f, col) => { s.font = f; s.fillStyle = col; s.textAlign = 'center'; s.textBaseline = 'middle'; s.fillText(t, X, Y); };
  /* ---- はなまる：赤ペンのうず巻きと花びら ---- */
  { const c = await card(468), x = u(c.getContext('2d')), cx = 172, cy = 248; x.strokeStyle = 'rgba(229,57,53,.92)'; x.lineWidth = 3; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath();
    for (let t = 0; t <= 1; t += .004) { const a = t * Math.PI * 2 * 3.2 - 1, r = 3 + t * 22; x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .9); }
    for (let t = 0; t <= 1.04; t += .003) { const a = t * Math.PI * 2 + 1.6, r = 30 + 12 * Math.abs(Math.sin(a * 4.5 - 1.6 * 4.5)); x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .9); } x.stroke(); x.restore(); out.hanamaru = c; }
  /* ---- 先生のはんこ4つ ---- */
  { const c = await card(469), x = u(c.getContext('2d')); ink(x, 172, 248, 92, 92, -.14, s => { const col = '#E53935'; s.strokeStyle = col; s.lineWidth = 2.4; s.beginPath(); for (let i = 0; i <= 240; i++) { const a = i / 240 * Math.PI * 2, r = 40 + 3 * Math.cos(a * 12); s.lineTo(46 + Math.cos(a) * r, 46 + Math.sin(a) * r); } s.closePath(); s.stroke();
      s.lineWidth = 1.2; s.beginPath(); s.arc(46, 46, 32, 0, Math.PI * 2); s.stroke(); txt(s, 'たいへん', 46, 32, `900 12px ${JPF}`, col); txt(s, 'よく', 46, 46, `900 13px ${JPF}`, col); txt(s, 'できました', 46, 60, `900 11px ${JPF}`, col); }, 11); x.restore(); out.taihen = c; }
  { const c = await card(470), x = u(c.getContext('2d')); ink(x, 172, 248, 86, 86, .1, s => { const col = '#F4511E'; s.strokeStyle = col; s.lineWidth = 2.6; s.beginPath(); s.arc(43, 43, 39, 0, Math.PI * 2); s.stroke(); s.lineWidth = 1.2; s.beginPath(); s.arc(43, 43, 34, 0, Math.PI * 2); s.stroke();
      txt(s, 'よく', 43, 34, `900 16px ${JPF}`, col); txt(s, 'できました', 43, 54, `900 11.5px ${JPF}`, col); }, 12); x.restore(); out.yoku = c; }
  { const c = await card(471), x = u(c.getContext('2d')); ink(x, 172, 248, 80, 80, -.08, s => { const col = '#1E88E5'; s.strokeStyle = col; s.lineWidth = 2.6; rr(s, 4, 4, 72, 72, 12); s.stroke(); s.lineWidth = 1.1; rr(s, 9, 9, 62, 62, 9); s.stroke();
      txt(s, 'がんばり', 40, 31, `900 13px ${JPF}`, col); txt(s, 'ました', 40, 50, `900 13px ${JPF}`, col); }, 13); x.restore(); out.ganbari = c; }
  { const c = await card(472), x = u(c.getContext('2d')); ink(x, 172, 248, 96, 64, .12, s => { const col = '#43A047'; s.strokeStyle = col; s.lineWidth = 2.6; s.beginPath(); s.ellipse(48, 32, 45, 29, 0, 0, Math.PI * 2); s.stroke();
      txt(s, 'もう', 48, 23, `900 14px ${JPF}`, col); txt(s, 'すこし', 48, 42, `900 14px ${JPF}`, col); }, 14); x.restore(); out.mousukoshi = c; }
  /* ---- 100点・満点：テストの赤ペン ---- */
  const redpen = x => { x.strokeStyle = 'rgba(229,57,53,.92)'; x.fillStyle = 'rgba(229,57,53,.92)'; x.lineCap = 'round'; x.lineJoin = 'round'; };
  { const c = await card(474), x = u(c.getContext('2d')); redpen(x); x.save(); x.translate(176, 244); x.rotate(-.12); x.font = `italic 700 40px ${SGF}`; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillText('100', 0, 0);
    x.lineWidth = 2.4; for (const yy of [8, 15]) { x.beginPath(); x.moveTo(-40, yy + 1); x.quadraticCurveTo(0, yy - 2, 42, yy); x.stroke(); } x.restore(); x.restore(); out.p100 = c; }
  { const c = await card(473), x = u(c.getContext('2d')); redpen(x); x.save(); x.translate(172, 246); x.rotate(-.08); x.font = `900 26px ${JPF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('満点', 0, 0);
    x.lineWidth = 2.6; x.beginPath(); for (let t = 0; t <= 1.12; t += .01) { const a = t * Math.PI * 2 - 2.2; x.lineTo(Math.cos(a) * (46 + t * 3), Math.sin(a) * (30 + t * 2)); } x.stroke(); x.restore(); x.restore(); out.manten = c; }
  /* ---- 刻印入り：へこんだ文字が彫られている ---- */
  { const c = await card(181), x = u(c.getContext('2d')); x.font = `700 15px ${SGF}`; x.letterSpacing = '3px'; x.textAlign = 'center'; x.textBaseline = 'middle';
    const eng = (dx, dy, col) => { x.fillStyle = col; x.fillText('SINCE 2026', 134 + dx, 252 + dy); x.strokeStyle = col; x.lineWidth = 1; rr(x, 62 + dx, 238 + dy, 144, 28, 6); x.stroke(); };
    eng(1, 1, 'rgba(255,255,255,1)'); eng(-.9, -.9, 'rgba(0,0,0,.38)'); eng(0, 0, '#E4E4E8'); x.letterSpacing = '0px'; x.restore(); out.kokuin = c; }
  /* ---- メダル3つ ---- */
  const medal = async (id, n, g, rib, key) => { const c = await card(id), x = u(c.getContext('2d')), cx = 186, cy = 240;
    x.save(); x.shadowColor = 'rgba(0,0,0,.25)'; x.shadowBlur = 4; x.shadowOffsetY = 2; [[166, 178], [194, 206]].forEach(([a, b], i) => { x.beginPath(); x.moveTo(a, 188); x.lineTo(b, 188); x.lineTo(i ? cx + 4 : cx + 10, cy - 18); x.lineTo(i ? cx - 10 : cx - 4, cy - 18); x.closePath(); x.fillStyle = rib; x.fill(); });
    x.shadowColor = 'transparent'; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillRect(170.5, 188, 3, 6); x.fillRect(198.5, 188, 3, 6); x.restore();
    x.save(); x.shadowColor = 'rgba(0,0,0,.3)'; x.shadowBlur = 6; x.shadowOffsetY = 3; const rg = x.createRadialGradient(cx - 9, cy - 10, 2, cx, cy, 28); rg.addColorStop(0, g[0]); rg.addColorStop(.55, g[1]); rg.addColorStop(1, g[2]); x.beginPath(); x.arc(cx, cy, 25, 0, Math.PI * 2); x.fillStyle = rg; x.fill(); x.restore();
    x.strokeStyle = g[2]; x.lineWidth = 1.2; x.beginPath(); x.arc(cx, cy, 20, 0, Math.PI * 2); x.stroke();
    x.font = `700 22px ${SGF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(255,255,255,.7)'; x.fillText(n, cx + .8, cy + 1.8); x.fillStyle = g[2]; x.fillText(n, cx, cy + 1); x.restore(); out[key] = c; };
  await medal(464, '1', ['#FFF6C2', '#D4AF37', '#8C6D1F'], '#D32F2F', 'gold'); await medal(465, '2', ['#FFFFFF', '#C0C0C0', '#6E6E76'], '#1E5AA8', 'silver'); await medal(466, '3', ['#FAD3B2', '#CD7F32', '#6E401A'], '#2E7D32', 'bronze');
  /* ---- 金の箔の文字（シリアル・1of1・プロモ・箔押しサイン）---- */
  const foil = (x, x0, y0, x1, y1) => { const g = x.createLinearGradient(x0, y0, x1, y1); [[0, '#8C6D1F'], [.3, '#F7E08A'], [.5, '#C9A227'], [.75, '#FFF3B0'], [1, '#9C7A1E']].forEach(([t, c]) => g.addColorStop(t, c)); return g; };
  { const c = await card(179), x = u(c.getContext('2d')); x.textAlign = 'right'; x.textBaseline = 'alphabetic'; x.font = `700 15px ${SGF}`; const w = x.measureText('1000').width; x.fillStyle = foil(x, 236 - w - 28, 258, 236, 272);
    x.fillText('1000', 236, 272); x.font = `700 9px ${SGF}`; x.fillText('No.', 236 - w - 3, 272); x.restore(); out.serial = c; }
  { const c = await card(180), x = u(c.getContext('2d')); x.fillStyle = '#1B1B1F'; rr(x, 158, 244, 78, 36, 6); x.fill(); x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillStyle = foil(x, 160, 246, 234, 278); x.font = `700 17px ${SGF}`; x.fillText('1 of 1', 197, 258); x.font = `700 7px ${SGF}`; x.letterSpacing = '1.5px'; x.fillText('ONE OF ONE', 197, 272); x.letterSpacing = '0px'; x.restore(); out.oneof1 = c; }
  /* ---- 帯10色：武道の帯が、カードに巻いて結んである ---- */
  const belt = async (id, col, key, alt) => { const c = await card(id), x = u(c.getContext('2d')); clipCard(x); const y0 = 232, bh = 22, dark = ['#111111', '#7B4A12', '#6A0DAD', '#1F5FBF', '#2E8B57', '#C8102E'].includes(col);
    const seg = (x0, w, cc) => { x.fillStyle = cc; x.fillRect(x0, y0, w, bh); };
    x.save(); x.shadowColor = 'rgba(0,0,0,.28)'; x.shadowBlur = 5; x.shadowOffsetY = 2; x.fillStyle = col; x.fillRect(-2, y0, 254, bh); x.restore();
    if (alt) for (let i = 0; i < 9; i++) seg(i * 30 - 5, 30, i % 2 ? '#FFFFFF' : '#D0102E');
    x.strokeStyle = dark ? 'rgba(255,255,255,.22)' : 'rgba(0,0,0,.14)'; x.lineWidth = .8; for (const yy of [y0 + 5, y0 + 9, y0 + 13, y0 + 17]) { x.beginPath(); x.moveTo(0, yy); x.lineTo(250, yy); x.stroke(); }
    x.strokeStyle = 'rgba(0,0,0,.22)'; x.lineWidth = 1; x.strokeRect(-2, y0 + .5, 254, bh - 1);
    const tail = (pts, cc) => { x.save(); x.shadowColor = 'rgba(0,0,0,.25)'; x.shadowBlur = 4; x.shadowOffsetY = 2; x.beginPath(); pts.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0], p[1])); x.closePath(); x.fillStyle = cc; x.fill(); x.restore(); x.strokeStyle = 'rgba(0,0,0,.2)'; x.lineWidth = 1; x.stroke(); };
    tail([[116, 252], [131, 252], [104, 302], [88, 296]], alt ? '#D0102E' : col); tail([[121, 252], [136, 252], [160, 300], [144, 306]], alt ? '#FFFFFF' : col);
    x.save(); x.shadowColor = 'rgba(0,0,0,.3)'; x.shadowBlur = 5; x.shadowOffsetY = 2; rr(x, 111, 226, 28, 32, 6); x.fillStyle = alt ? '#D0102E' : col; x.fill(); x.restore();
    const kg = x.createLinearGradient(111, 226, 139, 258); kg.addColorStop(0, 'rgba(255,255,255,.22)'); kg.addColorStop(1, 'rgba(0,0,0,.22)'); rr(x, 111, 226, 28, 32, 6); x.fillStyle = kg; x.fill(); x.strokeStyle = 'rgba(0,0,0,.25)'; x.lineWidth = 1; x.stroke();
    x.restore(); out[key] = c; };
  const BELTS = [[438, '#FAFAFA', 'b_shiro'], [439, '#F7D117', 'b_ki'], [440, '#F28C28', 'b_daidai'], [441, '#2E8B57', 'b_midori'], [442, '#1F5FBF', 'b_ao'], [443, '#6A0DAD', 'b_murasaki'], [444, '#7B4A12', 'b_cha'], [445, '#111111', 'b_kuro'], [446, '#D0102E', 'b_kohaku', true], [447, '#C8102E', 'b_beni']];
  for (const b of BELTS) await belt(...b);
  /* ---- サイン4つ ---- */
  const sigPts = (seed, x0, y0, w, h) => { const q = rng(seed), P = [], k = 5 + Math.floor(q() * 2), ph = q() * 6;
    for (let t = 0; t <= 1; t += .0025) { const big = t < .16 ? 1.9 : 1; P.push([x0 + w * t + 9 * big * Math.cos(Math.PI * 2 * k * t + ph), y0 - t * h * .35 + h * .32 * big * Math.sin(Math.PI * 2 * k * 1.25 * t + ph * .7)]); }
    const e = P[P.length - 1]; for (let t = 0; t <= 1; t += .02) P.push([e[0] + 14 * Math.sin(t * 2.4) - t * (w + 30), e[1] + 16 * Math.sin(t * Math.PI) + t * 10]); return P; };
  const stroke = (x, P, w) => { x.beginPath(); P.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0], p[1])); x.lineWidth = w; x.lineCap = 'round'; x.lineJoin = 'round'; x.stroke(); };
  { const c = await card(176), x = u(c.getContext('2d')); x.strokeStyle = '#26262C'; stroke(x, sigPts(3, 52, 262, 150, 40), 1.5); x.restore(); out.sign = c; }
  { const c = await card(177), x = u(c.getContext('2d')), Pp = sigPts(5, 52, 262, 150, 40); x.save(); x.translate(.8, .8); x.strokeStyle = 'rgba(90,60,0,.55)'; stroke(x, Pp, 2.4); x.restore();
    x.strokeStyle = foil(x, 40, 220, 220, 290); stroke(x, Pp, 2.4); x.save(); x.translate(-.5, -.5); x.strokeStyle = 'rgba(255,255,255,.65)'; stroke(x, Pp, .7); x.restore(); x.restore(); out.hakusign = c; }
  const marker = (x, Pp, q) => { x.strokeStyle = 'rgba(20,20,26,.92)'; for (let i = 1; i < Pp.length; i++) { x.beginPath(); x.moveTo(Pp[i - 1][0], Pp[i - 1][1]); x.lineTo(Pp[i][0], Pp[i][1]); x.lineWidth = 2.6 + 1.6 * Math.sin(i / 37) + q() * .4; x.lineCap = 'round'; x.stroke(); }
    [Pp[0], Pp[Pp.length - 1]].forEach(p => { x.beginPath(); x.arc(p[0], p[1], 2.4, 0, Math.PI * 2); x.fillStyle = 'rgba(20,20,26,.92)'; x.fill(); }); };
  { const c = await card(178), x = u(c.getContext('2d')); marker(x, sigPts(8, 46, 266, 160, 46), rng(8)); x.restore(); out.jikihitsu = c; }
  { const c = await card(210), x = u(c.getContext('2d')); marker(x, sigPts(13, 46, 258, 130, 40), rng(13));
    x.strokeStyle = 'rgba(20,20,26,.92)'; x.lineWidth = 2; x.lineCap = 'round'; x.beginPath(); x.arc(214, 240, 12, 0, Math.PI * 2); x.stroke(); x.beginPath(); x.arc(214, 242, 7, .2, Math.PI - .2); x.stroke();
    x.fillStyle = 'rgba(20,20,26,.92)'; x.beginPath(); x.arc(210, 236, 1.6, 0, Math.PI * 2); x.arc(218, 236, 1.6, 0, Math.PI * 2); x.fill();
    x.font = `700 10px ${SGF}`; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillText('2026.12.20', 150, 288); x.restore(); out.devsign = c; }
  /* ---- プロモ・非売品・初版・ファーストエディション ---- */
  { const c = await card(182), x = u(c.getContext('2d')); x.save(); x.translate(52, 270); x.beginPath(); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 - Math.PI / 2, r = i % 2 ? 5 : 12; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.fillStyle = foil(x, -12, -12, 12, 12); x.fill(); x.strokeStyle = '#8C6D1F'; x.lineWidth = .8; x.stroke(); x.restore();
    x.font = `700 11px ${SGF}`; x.letterSpacing = '1px'; x.fillStyle = foil(x, 68, 262, 120, 278); x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText('PROMO', 68, 271); x.letterSpacing = '0px'; x.restore(); out.promo = c; }
  { const c = await card(191), x = u(c.getContext('2d')); ink(x, 176, 248, 92, 40, -.1, s => { const col = '#D32F2F'; s.strokeStyle = col; s.lineWidth = 2.4; rr(s, 3, 3, 86, 34, 3); s.stroke(); txt(s, '非売品', 46, 20, `900 20px ${JPF}`, col); }, 21); x.restore(); out.hibai = c; }
  { const c = await card(192), x = u(c.getContext('2d')); x.strokeStyle = '#5A5A60'; x.lineWidth = .8; x.beginPath(); x.moveTo(40, 250); x.lineTo(230, 250); x.moveTo(40, 274); x.lineTo(230, 274); x.stroke();
    x.font = `400 9px ${JPF}`; x.fillStyle = '#3A3A40'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('2026年12月20日　初版第1刷発行', 135, 262); x.restore(); out.shohan = c; }
  { const c = await card(193), x = u(c.getContext('2d')); x.save(); x.shadowColor = 'rgba(0,0,0,.2)'; x.shadowBlur = 2; x.beginPath(); x.arc(60, 244, 19, 0, Math.PI * 2); x.fillStyle = '#1B1B1F'; x.fill(); x.restore();
    x.strokeStyle = '#fff'; x.lineWidth = .8; x.beginPath(); x.arc(60, 244, 16, 0, Math.PI * 2); x.stroke(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `700 14px ${SGF}`; x.fillText('1st', 60, 241); x.font = `700 5.5px ${SGF}`; x.letterSpacing = '.6px'; x.fillText('EDITION', 60.5, 252); x.letterSpacing = '0px'; x.restore(); out.first = c; }
  /* ---- 見本：大きな赤い「見本」がななめに ---- */
  { const c = await card(201), x = u(c.getContext('2d')); await document.fonts.load('700 36px "Noto Serif CJK JP"', '見本'); x.font = `700 36px "Noto Serif CJK JP","Noto Serif JP",serif`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#E8382F';
    x.fillText('見', 88, 248); x.fillText('本', 178, 248); x.restore(); out.mihon = c; } /* お札の見本のように、赤い明朝体で「見　本」を横に大きく間をあけて（ユーザーの指定） */
  /* ---- 色校正：トンボ・色の見本の帯・赤ペンの指示 ---- */
  { const c = await card(202), x = u(c.getContext('2d')); x.strokeStyle = '#26262C'; x.lineWidth = .7;
    [[36, 44, 1, 1], [232, 44, -1, 1], [36, 298, 1, -1], [232, 298, -1, -1]].forEach(([px, py, sx, sy]) => { x.beginPath(); x.moveTo(px - sx * 12, py); x.lineTo(px + sx * 4, py); x.moveTo(px, py - sy * 12); x.lineTo(px, py + sy * 4); x.stroke(); });
    x.beginPath(); x.arc(125, 34, 5, 0, Math.PI * 2); x.moveTo(117, 34); x.lineTo(133, 34); x.moveTo(125, 26); x.lineTo(125, 42); x.stroke();
    ['#00AEEF', '#EC008C', '#FFF200', '#231F20', '#ED1C24', '#00A651', '#2E3192', '#9D9FA2'].forEach((cc, i) => { x.fillStyle = cc; x.fillRect(44 + i * 17, 268, 15, 12); });
    x.strokeStyle = 'rgba(229,57,53,.92)'; x.fillStyle = 'rgba(229,57,53,.92)'; x.lineWidth = 1.6; x.lineCap = 'round'; x.beginPath(); x.moveTo(176, 70); x.quadraticCurveTo(214, 56, 212, 16); x.stroke(); x.beginPath(); x.moveTo(212, 12); x.lineTo(207, 21); x.lineTo(217, 21); x.closePath(); x.fill();
    x.font = `700 11px ${JPF}`; x.textAlign = 'right'; x.textBaseline = 'middle'; x.fillText('もう少し赤く', 174, 74); x.restore(); out.irokosei = c; }
  /* ---- テストプリント：うすい「TEST PRINT」と、ノズルチェックの模様 ---- */
  { const c = await card(200), x = u(c.getContext('2d')); x.save(); x.translate(128, 178); x.rotate(-.42); x.font = `700 34px ${SGF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(120,120,128,.28)'; x.fillText('TEST PRINT', 0, 0); x.restore();
    ['#00AEEF', '#EC008C', '#F5D800', '#231F20'].forEach((cc, r) => { x.strokeStyle = cc; x.lineWidth = 1; for (let i = 0; i < 22; i++) { const xx = 42 + i * 8.6, yy = 226 + r * 15 + (i % 4) * 2.5; x.beginPath(); x.moveTo(xx, yy); x.lineTo(xx + 6, yy); x.stroke(); } }); x.restore(); out.testprint = c; }
  const r = {}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        for k, v in r.items(): open(P + f'fx5-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', len(r), list(r), errs); await b.close()
asyncio.run(main())
