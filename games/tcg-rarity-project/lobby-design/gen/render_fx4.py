# 演出の候補 4「状態」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
import asyncio, sys, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
JS = r'''async () => {
  const W = 500, H = 700, K = 2, JPF = '"Noto Sans JP",sans-serif', SGF = '"Space Grotesk","Noto Sans JP",sans-serif';
  const EXTRA = 'お買い得B級OUTLETSALE';
  const mk = (h = H) => { const c = document.createElement('canvas'); c.width = W; c.height = h; return c; };
  const card = async (id) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + EXTRA); const c = mk(); drawCard(c.getContext('2d'), id, {k: K}); return c; };
  const u = x => { x.save(); x.scale(K, K); return x; };
  const clipCard = x => { rr(x, 0, 0, 250, 350, 14); x.clip(); };
  const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const out = {};
  // ---- いたみの部品 ----
  const blob = (x, cx, cy, r, q, col) => { x.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2, rr2 = r * (.55 + q() * .6); x.lineTo(cx + Math.cos(a) * rr2, cy + Math.sin(a) * rr2); } x.closePath(); x.fillStyle = col; x.fill(); };
  const corners = (x, n, rad, q) => { const C = [[14, 14, Math.PI], [236, 14, -Math.PI / 2], [236, 336, 0], [14, 336, Math.PI / 2]];
    C.forEach(([cx, cy, a0]) => { for (let i = 0; i < n; i++) { const a = a0 + q() * Math.PI / 2, d = 14 + (q() - .3) * 3; blob(x, cx + Math.cos(a) * d, cy + Math.sin(a) * d, 1 + q() * rad, q, 'rgba(255,255,255,.93)'); } }); };
  const edges = (x, n, q) => { for (let i = 0; i < n; i++) { const s = Math.floor(q() * 4), t = q(); const [px, py] = s === 0 ? [14 + t * 222, 0] : s === 1 ? [250, 14 + t * 322] : s === 2 ? [14 + t * 222, 350] : [0, 14 + t * 322]; blob(x, px, py, .8 + q() * 2.2, q, 'rgba(255,255,255,.9)'); } };
  const scratches = (x, n, q) => { for (let i = 0; i < n; i++) { const sx = 20 + q() * 210, sy = 20 + q() * 310, a = q() * Math.PI, l = 40 + q() * 110, ex = sx + Math.cos(a) * l, ey = sy + Math.sin(a) * l, mx = (sx + ex) / 2 + (q() - .5) * 14, my = (sy + ey) / 2 + (q() - .5) * 14;
    [['rgba(0,0,0,.14)', .7, 0], ['rgba(255,255,255,.6)', .6, .7]].forEach(([c, w, o]) => { x.strokeStyle = c; x.lineWidth = w; x.beginPath(); x.moveTo(sx + o, sy + o); x.quadraticCurveTo(mx + o, my + o, ex + o, ey + o); x.stroke(); }); } };
  const crease = (x, x1, y1, x2, y2, k, q) => { const n = 24, dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L, pts = [];
    for (let i = 0; i <= n; i++) { const t = i / n, j = (q() - .5) * 1.6; pts.push([x1 + dx * t + nx * j, y1 + dy * t + ny * j]); }
    const line = (o) => { x.beginPath(); pts.forEach((p, i) => x[i ? 'lineTo' : 'moveTo'](p[0] + nx * o, p[1] + ny * o)); };
    x.save(); x.filter = 'blur(2.5px)'; line(3.5); x.strokeStyle = `rgba(0,0,0,${.13 * k})`; x.lineWidth = 7; x.stroke(); x.restore();
    line(-1); x.strokeStyle = 'rgba(255,255,255,.85)'; x.lineWidth = 1.4; x.stroke(); line(0); x.strokeStyle = `rgba(0,0,0,${.28 * k})`; x.lineWidth = .7; x.stroke();
    x.setLineDash([1, 4, 1.5, 7]); line(.4); x.strokeStyle = 'rgba(255,255,255,.55)'; x.lineWidth = 1; x.stroke(); x.setLineDash([]); }; // 帯の上では塗りが割れて白く見える
  const yellow = (x, a) => { x.globalCompositeOperation = 'multiply'; x.fillStyle = `rgba(240,222,170,${a})`; x.fillRect(0, 0, 250, 350); x.globalCompositeOperation = 'source-over'; };
  const gloss = (x, a) => { const g = x.createLinearGradient(0, 0, 250, 350); [[.28, 0], [.4, a], [.5, 0], [.58, 0], [.62, a * .6], [.66, 0]].forEach(([t, al]) => g.addColorStop(t, `rgba(255,255,255,${al})`)); x.fillStyle = g; x.fillRect(0, 0, 250, 350); };
  const spark = (x, cx, cy, r) => { x.save(); x.shadowColor = 'rgba(255,200,40,.9)'; x.shadowBlur = 6; x.beginPath(); for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 - Math.PI / 2, d = i % 2 ? r * .22 : r; x.lineTo(cx + Math.cos(a) * d, cy + Math.sin(a) * d); } x.closePath(); x.fillStyle = '#FFE07A'; x.fill(); x.shadowBlur = 0;
    x.beginPath(); x.arc(cx, cy, r * .18, 0, Math.PI * 2); x.fillStyle = '#fff'; x.fill(); x.restore(); };
  // ---- 7段階（ジェムミント 228 〜 フェア 234）----
  const grade = async (id, L, seed) => { const c = await card(id), x = u(c.getContext('2d')), q = rng(seed); clipCard(x);
    if (L === 0) { gloss(x, .6); spark(x, 214, 6, 7); spark(x, 196, 128, 10); spark(x, 58, 210, 6); spark(x, 222, 326, 7); }
    if (L === 1) gloss(x, .4);
    if (L === 2) { blob(x, 245, 3.5, 3.2, q, 'rgba(255,255,255,.95)'); blob(x, 248, 8, 1.6, q, 'rgba(255,255,255,.9)'); }
    if (L >= 5) yellow(x, L === 5 ? .3 : .5);
    if (L === 6) { const st = (cx, cy, R) => { const ph = q() * 6; x.beginPath(); for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2, r = R * (1 + .05 * Math.sin(3 * a + ph) + (q() - .5) * .03); x.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r * .92); } x.closePath(); };
      st(168, 112, 34); x.fillStyle = 'rgba(160,105,45,.10)'; x.fill(); x.strokeStyle = 'rgba(120,72,28,.42)'; x.lineWidth = 2.4; x.stroke(); st(168, 112, 30); x.strokeStyle = 'rgba(120,72,28,.15)'; x.lineWidth = 1.2; x.stroke(); }
    if (L >= 3) corners(x, [0, 0, 0, 3, 6, 10, 16][L], [0, 0, 0, 2.5, 4, 6, 8][L], q);
    if (L >= 4) edges(x, [0, 0, 0, 0, 10, 34, 70][L], q);
    if (L >= 3) scratches(x, [0, 0, 0, 1, 4, 7, 10][L], q);
    if (L === 4) crease(x, 0, 300, 34, 350, .8, q);
    if (L === 5) crease(x, 0, 128, 250, 196, 1, q);
    if (L === 6) { crease(x, 0, 160, 250, 140, 1.3, q); crease(x, 70, 0, 160, 350, 1.1, q); }
    x.restore();
    if (L === 6) { u(x); const s = 40; x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.moveTo(250 - s, -1); x.lineTo(251, -1); x.lineTo(251, s + 1); x.closePath(); x.fill();  // 右上の角が折れている
      x.beginPath(); x.moveTo(0, 220); x.lineTo(9, 226); x.lineTo(4, 231); x.lineTo(12, 236); x.lineTo(5, 241); x.lineTo(0, 246); x.closePath(); x.fill(); x.globalCompositeOperation = 'source-over'; // 左のふちが少し破れている
      x.save(); x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 6; x.shadowOffsetX = -2; x.shadowOffsetY = 3; x.beginPath(); x.moveTo(250 - s, 0); x.lineTo(250, s); x.lineTo(250 - s, s); x.closePath();
      const fg = x.createLinearGradient(250 - s / 2, s / 2, 250 - s, s); fg.addColorStop(0, '#3A3A42'); fg.addColorStop(1, '#1F1F25'); x.fillStyle = fg; x.fill(); x.restore();
      x.strokeStyle = 'rgba(255,255,255,.3)'; x.lineWidth = 1; x.beginPath(); x.moveTo(250 - s, 0); x.lineTo(250, s); x.stroke(); x.restore(); }
    return c; };
  const G = ['gem', 'mint', 'nm', 'ex', 'vg', 'good', 'fair']; for (let i = 0; i < 7; i++) out[G[i]] = await grade(228 + i, i, 101 + i * 7);
  // ---- 訳あり：お買い得の黄色いシール ----
  { const c = await card(492), x = u(c.getContext('2d')); x.save(); x.translate(192, 244); x.rotate(-.24); x.shadowColor = 'rgba(0,0,0,.28)'; x.shadowBlur = 4; x.shadowOffsetX = 1; x.shadowOffsetY = 2;
    x.beginPath(); x.arc(0, 0, 31, 0, Math.PI * 2); x.fillStyle = '#FFE14D'; x.fill(); x.shadowColor = 'transparent'; x.strokeStyle = '#E8B900'; x.lineWidth = 1.5; x.stroke();
    x.fillStyle = '#D32F2F'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = `900 15px ${JPF}`; x.fillText('訳あり', 0, -5); x.font = `700 9px ${JPF}`; x.fillText('お買い得', 0, 11); x.restore(); x.restore(); out.wake = c; }
  // ---- B級品：色むら・略号が少しずれて二重に刷られ、赤い「B級」のはんこ ----
  { const c = await card(494), x = u(c.getContext('2d')), q = rng(77); clipCard(x);
    for (let i = 0; i < 6; i++) blob(x, 20 + q() * 210, 6, 6 + q() * 8, q, 'rgba(255,255,255,.35)');
    x.font = `700 56px ${SGF}`; x.letterSpacing = '-2px'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = 'rgba(196,154,108,.45)'; x.fillText('BKH', 124 + 3.5, 145 + 2.5); x.letterSpacing = '0px';
    const sc = document.createElement('canvas'); sc.width = 140; sc.height = 90; const s = sc.getContext('2d'); s.scale(2, 2); s.strokeStyle = 'rgba(211,47,47,.85)'; s.lineWidth = 2.2; rr(s, 6, 8, 58, 30, 4); s.stroke();
    s.fillStyle = 'rgba(211,47,47,.85)'; s.font = `900 17px ${JPF}`; s.textAlign = 'center'; s.textBaseline = 'middle'; s.fillText('B級', 35, 24);
    s.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 70; i++) { s.beginPath(); s.arc(q() * 70, q() * 45, .3 + q() * .9, 0, Math.PI * 2); s.fill(); }
    x.save(); x.translate(186, 246); x.rotate(-.18); x.drawImage(sc, -35, -23, 70, 45); x.restore(); x.restore(); out.bkyu = c; }
  // ---- アウトレット：値札がひもでぶら下がっている ----
  { const c = await card(495), x = u(c.getContext('2d')); x.strokeStyle = '#8D6E63'; x.lineWidth = 1.2; x.beginPath(); x.moveTo(250, 150); x.bezierCurveTo(240, 168, 226, 182, 214, 205); x.stroke();
    x.save(); x.translate(214, 205); x.rotate(.2); x.shadowColor = 'rgba(0,0,0,.28)'; x.shadowBlur = 5; x.shadowOffsetX = 1; x.shadowOffsetY = 3;
    x.beginPath(); x.moveTo(-10, 0); x.lineTo(10, 0); x.lineTo(30, 14); x.lineTo(30, 70); x.lineTo(-30, 70); x.lineTo(-30, 14); x.closePath(); x.fillStyle = '#FFFFFF'; x.fill(); x.shadowColor = 'transparent'; x.strokeStyle = '#D8D8DC'; x.lineWidth = 1; x.stroke();
    x.save(); x.clip(); x.fillStyle = '#F57C00'; x.fillRect(-31, 14, 62, 16); x.restore();
    x.beginPath(); x.arc(0, 7, 2.6, 0, Math.PI * 2); x.fillStyle = '#C9C9CE'; x.fill();
    x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.font = `700 10px ${SGF}`; x.fillText('OUTLET', 0, 22.5);
    x.fillStyle = '#D32F2F'; x.font = `700 18px ${SGF}`; x.fillText('SALE', 0, 50); /* ユーザーの指定で「40%OFF」→「SALE」 */ x.restore(); x.restore(); out.outlet = c; }
  // ---- セピア：古い写真のように全体がセピア色 ----
  { const m = await card(576), c = mk(), x = u(c.getContext('2d')), q = rng(55); clipCard(x); x.filter = 'sepia(1) saturate(1.1) contrast(.94)'; x.drawImage(m, 0, 0, 250, 350); x.filter = 'none';
    x.globalCompositeOperation = 'multiply'; const v = x.createRadialGradient(125, 165, 80, 125, 175, 230); v.addColorStop(0, 'rgba(255,240,215,0)'); v.addColorStop(1, 'rgba(150,105,60,.55)'); x.fillStyle = v; x.fillRect(0, 0, 250, 350); x.globalCompositeOperation = 'source-over';
    for (let i = 0; i < 1800; i++) { x.fillStyle = q() < .5 ? 'rgba(70,45,20,.09)' : 'rgba(255,245,225,.10)'; x.fillRect(q() * 250, q() * 350, .7, .7); } x.restore(); out.sepia = c; }
  // ---- おまけ：規格外：縦がふつうより短い（350 → 300。まん中の何もないところが詰まっている）----
  { const m = await card(493), c = mk(600), x = c.getContext('2d'); x.drawImage(m, 0, 0, 500, 440, 0, 0, 500, 440); x.drawImage(m, 0, 540, 500, 160, 0, 440, 500, 160); out.kikaku = c; }
  const r = {}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        for k, v in r.items(): open(P + f'fx4-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', list(r), errs); await b.close()
asyncio.run(main())
