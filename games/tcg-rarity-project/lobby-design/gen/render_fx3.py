# 演出の候補 3「見えない・隠されている」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
import asyncio, sys, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
JS = r'''async () => {
  const W = 500, H = 700, K = 2, JPF = '"Noto Sans JP",sans-serif', SGF = '"Space Grotesk","Noto Sans JP",sans-serif';
  const EXTRA = '本日はTCG、でもレアリティが多すぎるに御アクセスいただき、ありがとうございます。大変申し訳ございませんが、。ネタバレを含みますこのカードは非公開です削除されました既読12:34ヘッダーフッター下書きKDK';
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const card = async (id) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + EXTRA); const c = mk(); drawCard(c.getContext('2d'), id, {k: K}); return c; };
  const u = x => { x.save(); x.scale(K, K); return x; }; // カードの単位（250×350）で描く
  const clipCard = x => { rr(x, 0, 0, 250, 350, 14); x.clip(); };
  const white = (x, r) => { x.fillStyle = '#FFFFFF'; x.fillRect(r[0], r[1], r[2], r[3]); };
  const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const out = {};
  // ネタバレ：まん中（略号と名前）がぼかされ、「ネタバレを含みます」
  { const m = await card(1021), c = mk(), x = c.getContext('2d'); x.drawImage(m, 0, 0); u(x); const R = [30, 100, 206, 116];
    rr(x, R[0], R[1], R[2], R[3], 10); x.clip(); white(x, R); x.filter = 'blur(10px)'; x.drawImage(m, R[0] * K, R[1] * K, R[2] * K, R[3] * K, R[0], R[1], R[2], R[3]); x.filter = 'none';
    x.fillStyle = 'rgba(32,32,38,.74)'; x.fillRect(R[0], R[1], R[2], R[3]);
    x.strokeStyle = '#fff'; x.lineWidth = 2; x.lineCap = 'round'; x.beginPath(); x.ellipse(133, 140, 13, 8, 0, 0, Math.PI * 2); x.stroke(); x.beginPath(); x.arc(133, 140, 3.5, 0, Math.PI * 2); x.fillStyle = '#fff'; x.fill();
    x.beginPath(); x.moveTo(120, 152); x.lineTo(146, 128); x.stroke();
    x.font = `700 14px ${JPF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ネタバレを含みます', 133, 176); x.restore(); out.netabare = c; }
  // 鍵垢：大きな略号のかわりに鍵。名前の右に小さな鍵、下に「このカードは非公開です」
  const lock = (x, cx, cy, s, col) => { x.save(); x.translate(cx, cy); x.scale(s, s); x.strokeStyle = col; x.lineWidth = 3.2; x.beginPath(); x.moveTo(-6.5, 0); x.lineTo(-6.5, -6); x.arc(0, -6, 6.5, Math.PI, 0); x.lineTo(6.5, 0); x.stroke();
    x.fillStyle = col; rr(x, -10, -1, 20, 15, 3); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(0, 5, 2.2, 0, Math.PI * 2); x.fill(); x.fillRect(-1, 5, 2, 5); x.restore(); };
  { const c = await card(984), x = u(c.getContext('2d')); white(x, [34, 100, 204, 80]); lock(x, 125, 142, 2.1, '#8A8A90');
    x.font = `900 17px ${JPF}`; const w = x.measureText('鍵垢').width; lock(x, 125 + w / 2 + 11, 192, .62, '#1B1B1F');
    x.font = `400 11px ${JPF}`; x.fillStyle = '#6A6A70'; x.textAlign = 'center'; x.textBaseline = 'top'; x.fillText('このカードは非公開です', 125, 214); x.restore(); out.kagi = c; }
  // 削除済み：面が黒い画面になり、白い文字で「大変申し訳ございませんが、／このカードは削除されました。」（ユーザーの指定。動画が消されたときの画面のように）。上の色の帯と下の相場の帯は残す
  { const c = await card(1015), x = u(c.getContext('2d')); clipCard(x); x.fillStyle = '#000'; x.fillRect(0, 12, 250, 292);
    const L = ['本日はTCG、でもレアリティが多すぎるに', '御アクセスいただき、', 'ありがとうございます。', '大変申し訳ございませんが、', 'このカードは削除されました。'];
    let fs = 15; for (; fs > 9; fs -= .5) { x.font = `700 ${fs}px ${JPF}`; if (Math.max(...L.map(t => x.measureText(t).width)) <= 226) break; } // いちばん長い行が幅 226 に入る大きさ（全行同じ）
    const st = Math.round(fs * 2.1), Y = [0, st, st * 2, st * 3.6, st * 4.6], y0 = 158 - st * 2.3; // 参考の画面のように、3行目と4行目のあいだだけ広く
    x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; L.forEach((t, i) => x.fillText(t, 125, Math.round(y0 + Y[i]))); x.restore(); out.sakujo = c; out._fs = fs; }
  // シャドウバン：影に沈んで、ほとんど見えない
  { const c = await card(1017), x = u(c.getContext('2d')); clipCard(x); const g = x.createRadialGradient(125, 175, 10, 125, 175, 230); g.addColorStop(0, 'rgba(8,8,12,.78)'); g.addColorStop(1, 'rgba(8,8,12,.93)'); x.fillStyle = g; x.fillRect(0, 0, 250, 350); x.restore(); out.shadow = c; }
  // 黒歴史：略号と名前が、黒いペンでぐしゃぐしゃに塗りつぶされている
  const scribble = (x, r, seed) => { const q = rng(seed); x.strokeStyle = '#111'; x.lineWidth = 6.5; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); const pt = () => [r[0] + q() * r[2], r[1] + q() * r[3]]; let a = pt(); x.moveTo(a[0], a[1]);
    for (let i = 0; i < 70; i++) { const b = pt(), cp = pt(); x.quadraticCurveTo(cp[0], cp[1], b[0], b[1]); } x.stroke(); };
  { const c = await card(1012), x = u(c.getContext('2d')); scribble(x, [62, 112, 126, 64], 7); scribble(x, [88, 178, 74, 32], 11); x.restore(); out.kuro = c; }
  // 下書き：鉛筆で描いたように薄い灰色で、点線のふち。左上に赤い「下書き」
  { const m = await card(995), c = mk(), x = u(c.getContext('2d')); clipCard(x); white(x, [0, 0, 250, 350]); x.filter = 'grayscale(1)'; x.globalAlpha = .42; x.drawImage(m, 0, 0, 250, 350); x.globalAlpha = 1; x.filter = 'none'; x.restore();
    u(x); x.setLineDash([6, 5]); x.strokeStyle = '#9A9AA0'; x.lineWidth = 1.5; rr(x, 4, 4, 242, 342, 11); x.stroke(); x.setLineDash([]);
    x.font = `700 12px ${JPF}`; x.fillStyle = '#D93025'; x.textAlign = 'right'; x.textBaseline = 'top'; x.fillText('下書き', 234, 22); x.restore(); out.shitagaki = c; }
  // ヘッダー・フッター：いつもの見た目のまま、まん中の中身（大きな略号と名前）だけが上か下に寄っている（ユーザーの指定）
  const shift = async (id, dy) => { const m = await card(id), c = mk(), x = c.getContext('2d'); x.drawImage(m, 0, 0); u(x); const R = [34, 108, 204, 100];
    white(x, R); x.drawImage(m, R[0] * K, R[1] * K, R[2] * K, R[3] * K, R[0], R[1] + dy, R[2], R[3]); x.restore(); return c; };
  out.header = await shift(990, -60); out.footer = await shift(992, 68);
  // ボディー：まん中（ボディー）だけ。上の帯・左上の略号・下の相場の帯がない
  { const c = await card(991), x = u(c.getContext('2d')); clipCard(x); white(x, [0, 0, 250, 12]); white(x, [10, 16, 90, 24]); white(x, [0, 304, 250, 46]); x.restore(); out.body = c; }
  // 炎（炎上・大炎上で使う）
  const tongue = (x, cx, y0, w, h, sw, outer) => { x.beginPath(); x.moveTo(cx - w / 2, y0); x.bezierCurveTo(cx - w / 2, y0 - h * .45, cx - w * .15 + sw * .5, y0 - h * .7, cx + sw, y0 - h); x.bezierCurveTo(cx + w * .15 + sw * .5, y0 - h * .7, cx + w / 2, y0 - h * .45, cx + w / 2, y0); x.closePath();
    const g = x.createLinearGradient(0, y0, 0, y0 - h);
    if (outer) { g.addColorStop(0, 'rgba(255,87,34,.97)'); g.addColorStop(.55, 'rgba(255,61,0,.8)'); g.addColorStop(1, 'rgba(213,0,0,0)'); } else { g.addColorStop(0, 'rgba(255,249,196,1)'); g.addColorStop(.45, 'rgba(255,202,40,.92)'); g.addColorStop(1, 'rgba(255,152,0,0)'); }
    x.fillStyle = g; x.fill(); };
  const fire = (x, y0, maxH, n, seed, wm) => { const q = rng(seed), T = []; for (let i = 0; i < n; i++) T.push([-14 + 278 * (i + .2 + q() * .6) / n, (30 + q() * 20) * wm, maxH * (.55 + q() * .45), (q() - .5) * 24]);
    x.save(); x.shadowColor = 'rgba(255,109,0,.85)'; x.shadowBlur = 16; T.forEach(t => tongue(x, t[0], y0, t[1], t[2], t[3], true)); x.shadowBlur = 0; T.forEach(t => tongue(x, t[0] + t[3] * .15, y0, t[1] * .55, t[2] * .62, t[3] * .6, false)); x.restore(); };
  // 炎上：下から炎が上がっている
  { const c = await card(1009), x = u(c.getContext('2d')); clipCard(x); const g = x.createLinearGradient(0, 304, 0, 150); g.addColorStop(0, 'rgba(255,140,0,.28)'); g.addColorStop(1, 'rgba(255,140,0,0)'); x.fillStyle = g; x.fillRect(0, 150, 250, 154);
    fire(x, 312, 100, 9, 3, 1); x.restore(); out.enjo = c; }
  // 大炎上：カード全体が炎に包まれている
  { const c = await card(1010), x = u(c.getContext('2d')); clipCard(x); x.globalCompositeOperation = 'multiply'; x.fillStyle = 'rgba(255,150,70,.55)'; x.fillRect(0, 0, 250, 350); x.globalCompositeOperation = 'source-over';
    const sm = x.createLinearGradient(0, 0, 0, 120); sm.addColorStop(0, 'rgba(40,20,10,.55)'); sm.addColorStop(1, 'rgba(40,20,10,0)'); x.fillStyle = sm; x.fillRect(0, 0, 250, 120);
    fire(x, 362, 300, 8, 5, 1.7); fire(x, 362, 190, 11, 9, 1.1); x.restore(); out.daienjo = c; }
  // 鎮火：火は消えたが、右下が焼け落ちて、ふちが焦げ、煙が残っている
  { const c = await card(1011), x = u(c.getContext('2d')); clipCard(x);
    const v = x.createRadialGradient(110, 150, 90, 125, 175, 240); v.addColorStop(0, 'rgba(60,35,20,0)'); v.addColorStop(1, 'rgba(60,35,20,.6)'); x.fillStyle = v; x.fillRect(0, 0, 250, 350);
    const q = rng(21);
    const edge = []; for (let i = 0; i <= 30; i++) { const t = i / 30, ex = 250 - (250 - 118) * Math.sin(t * Math.PI / 2), ey = 205 + (350 - 205) * (1 - Math.cos(t * Math.PI / 2)); edge.push([ex + (q() - .5) * 12, ey + (q() - .5) * 12]); }
    const path = () => { x.beginPath(); x.moveTo(edge[0][0], edge[0][1]); edge.forEach(p => x.lineTo(p[0], p[1])); };
    x.save(); x.filter = 'blur(5px)'; path(); x.strokeStyle = 'rgba(30,15,5,.95)'; x.lineWidth = 22; x.stroke(); x.restore();
    path(); x.strokeStyle = '#1A0E08'; x.lineWidth = 5; x.stroke();
    x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; path(); x.lineTo(260, 360); x.lineTo(260, 200); x.closePath(); x.fill(); x.globalCompositeOperation = 'source-over';
    path(); x.strokeStyle = 'rgba(255,109,0,.9)'; x.lineWidth = 1.3; x.stroke();
    for (let i = 0; i < 9; i++) { const p = edge[2 + Math.floor(q() * 26)]; x.fillStyle = q() < .5 ? '#FF6D00' : '#FFB300'; x.beginPath(); x.arc(p[0] - 4 - q() * 8, p[1] - 4 - q() * 8, .9 + q() * 1.3, 0, Math.PI * 2); x.fill(); }
    x.save(); x.filter = 'blur(3px)'; x.lineCap = 'round'; for (let i = 0; i < 4; i++) { const p = edge[5 + i * 6]; x.strokeStyle = `rgba(120,120,128,${.35 - i * .04})`; x.lineWidth = 7 - i; x.beginPath(); x.moveTo(p[0] - 6, p[1] - 6);
      x.bezierCurveTo(p[0] - 30, p[1] - 50, p[0] + 10, p[1] - 90, p[0] - 25, p[1] - 140 - i * 10); x.stroke(); } x.restore(); x.restore(); out.chinka = c; }
  // 凍結：カードが氷づけ。上の帯からつらら、ふちに霜
  { const c = await card(1016), x = u(c.getContext('2d')); clipCard(x); const q = rng(33);
    const g = x.createLinearGradient(0, 0, 250, 350); g.addColorStop(0, 'rgba(205,238,255,.55)'); g.addColorStop(1, 'rgba(150,205,240,.5)'); x.fillStyle = g; x.fillRect(0, 0, 250, 350);
    const hl = x.createLinearGradient(40, 0, 160, 350); hl.addColorStop(.38, 'rgba(255,255,255,0)'); hl.addColorStop(.47, 'rgba(255,255,255,.5)'); hl.addColorStop(.56, 'rgba(255,255,255,0)'); x.fillStyle = hl; x.fillRect(0, 0, 250, 350);
    x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = .9; x.lineCap = 'round';
    const branch = (px, py, a, len, d) => { const ex = px + Math.cos(a) * len, ey = py + Math.sin(a) * len; x.beginPath(); x.moveTo(px, py); x.lineTo(ex, ey); x.stroke(); if (d < 2) { for (let k = 1; k <= 2; k++) { const t = k / 3, bx = px + (ex - px) * t, by = py + (ey - py) * t; branch(bx, by, a + .7, len * .4, d + 1); branch(bx, by, a - .7, len * .4, d + 1); } } };
    for (let i = 0; i < 26; i++) { const side = Math.floor(q() * 4), t = q(); const [px, py, a] = side === 0 ? [t * 250, 14, Math.PI / 2] : side === 1 ? [248, t * 350, Math.PI] : side === 2 ? [t * 250, 302, -Math.PI / 2] : [2, t * 350, 0]; branch(px, py, a + (q() - .5) * 1.2, 10 + q() * 18, 0); }
    for (let i = 0; i < 14; i++) { const cx = 8 + i * 17.5 + q() * 6, w = 5 + q() * 7, h = 10 + q() * 30; x.beginPath(); x.moveTo(cx - w / 2, 12); x.lineTo(cx + w / 2, 12); x.lineTo(cx + (q() - .5) * 2, 12 + h); x.closePath();
      const ig = x.createLinearGradient(0, 12, 0, 12 + h); ig.addColorStop(0, 'rgba(255,255,255,.95)'); ig.addColorStop(1, 'rgba(190,230,255,.75)'); x.fillStyle = ig; x.fill(); x.strokeStyle = 'rgba(110,170,215,.8)'; x.lineWidth = .7; x.stroke(); }
    x.strokeStyle = 'rgba(255,255,255,.95)'; x.lineWidth = 3; rr(x, 1.5, 1.5, 247, 347, 13); x.stroke(); x.restore(); out.toketsu = c; }
  // 認証済み：名前の右に、認証済みのバッジ
  { const c = await card(981), x = u(c.getContext('2d')); white(x, [12, 180, 226, 28]); x.font = `900 17px ${JPF}`; const w = x.measureText('認証済み').width, nx = 125 - 12;
    x.fillStyle = '#1B1B1F'; x.textAlign = 'center'; x.textBaseline = 'top'; x.fillText('認証済み', nx, 184);
    const bx = nx + w / 2 + 14, by = 194; x.beginPath(); for (let i = 0; i <= 96; i++) { const a = i / 96 * Math.PI * 2, r = 9.2 + 1.2 * Math.cos(a * 8); x.lineTo(bx + Math.cos(a) * r, by + Math.sin(a) * r); } x.closePath(); x.fillStyle = '#1E88E5'; x.fill();
    x.strokeStyle = '#fff'; x.lineWidth = 2.2; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(bx - 4.2, by + .3); x.lineTo(bx - 1.2, by + 3.4); x.lineTo(bx + 4.6, by - 3.4); x.stroke(); x.restore(); out.ninsho = c; }
  // 既読：大きな略号が送ったメッセージのふきだしになり、左に「既読」と時刻
  { const c = await card(973), x = u(c.getContext('2d')); white(x, [30, 100, 208, 80]);
    x.fillStyle = '#00BCD4'; rr(x, 98, 116, 118, 56, 20); x.fill(); x.beginPath(); x.moveTo(204, 158); x.quadraticCurveTo(216, 172, 228, 174); x.quadraticCurveTo(214, 170, 200, 168); x.closePath(); x.fill();
    x.font = `700 34px ${SGF}`; x.fillStyle = '#fff'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('KDK', 157, 145);
    x.font = `400 10px ${JPF}`; x.fillStyle = '#8A8A90'; x.textAlign = 'right'; x.textBaseline = 'alphabetic'; x.fillText('既読', 92, 158); x.fillText('12:34', 92, 171); x.restore(); out.kidoku = c; }
  const r = {}; for (const k in out) if (k[0] !== '_') r[k] = out[k].toDataURL('image/png'); r._fs = out._fs; return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        print('fs', r.pop('_fs'))
        for k, v in r.items(): open(P + f'fx3-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', list(r), errs); await b.close()
asyncio.run(main())
