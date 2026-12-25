# 演出の候補 7「サイン（やり直し）」：サイン入り・箔押しサイン・直筆サインを、手書き風のフォントで略号を書いて描く（2026-12-22）
# あわせて、没にした3枚（訳あり・B級品・アウトレット）のふつうの見た目も書き出す
# フォントは npm の @fontsource（/tmp/hwfonts）。ゲームに入れるときは Google Fonts から読み込む
import asyncio, sys, base64, json
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
F = '/tmp/hwfonts/node_modules/@fontsource/'
FONTS = ['mrs-saint-delafield', 'whisper', 'mr-de-haviland', 'over-the-rainbow', 'mr-dafoe', 'yellowtail', 'marck-script', 'rock-salt', 'permanent-marker', 'covered-by-your-grace', 'nothing-you-could-do', 'reenie-beanie']
JS = r'''async (fonts) => {
  for (const [n, u] of fonts) { const f = new FontFace(n, `url(${u})`); await f.load(); document.fonts.add(f); }
  const K = 2, out = {};
  /* ゲームの同じ名前の部品と同じもの（const なので外から呼べない） */
  const fxU = (x, k) => { x.save(); x.setTransform(k, 0, 0, k, 0, 0); return x; };
  const fxRng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const fxGold = (x, x0, y0, x1, y1) => { const g = x.createLinearGradient(x0, y0, x1, y1); [[0, '#8C6D1F'], [.3, '#F7E08A'], [.5, '#C9A227'], [.75, '#FFF3B0'], [1, '#9C7A1E']].forEach(([t, c]) => g.addColorStop(t, c)); return g; };
  const mk = (w = 500, h = 700) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  /* 字を、枠（中心 cx, cy・幅 w・高さ h）に入る大きさで、少しかたむけて書く */
  const fit = (x, t, font, w, h) => { x.font = `100px "${font}"`; const m = x.measureText(t), bw = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, bh = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, s = Math.min(w / bw, h / bh);
    return {px: 100 * s, ox: (m.actualBoundingBoxLeft - m.actualBoundingBoxRight) / 2 * s, oy: (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2 * s, w: bw * s, h: bh * s}; };
  const sign = (x, t, font, kind, cx, cy, w, h, rot) => {
    x.save(); x.translate(cx, cy); x.rotate(rot); x.textAlign = 'left'; x.textBaseline = 'alphabetic';
    const f = fit(x, t, font, w, h); x.font = `${f.px}px "${font}"`; const px = f.ox, py = f.oy;
    if (kind === 'print') { x.fillStyle = '#1B1B1F'; x.fillText(t, px, py); }
    if (kind === 'foil') { x.save(); x.shadowColor = 'rgba(80,55,0,.45)'; x.shadowBlur = K; x.shadowOffsetX = 1.2; x.shadowOffsetY = 1.8; x.fillStyle = fxGold(x, -f.w / 2, -f.h / 2, f.w / 2, f.h / 2); x.fillText(t, px, py); x.restore();
      /* 左上のふちだけ明るく（少し盛り上がって見える） */
      const c = mk(), y = c.getContext('2d'); y.setTransform(K, 0, 0, K, 250, 350); y.textAlign = 'left'; y.textBaseline = 'alphabetic'; y.font = x.font; y.fillStyle = 'rgba(255,255,255,.75)'; y.fillText(t, px, py); y.globalCompositeOperation = 'destination-out'; y.fillStyle = '#000'; y.fillText(t, px + .7, py + .7); x.drawImage(c, -125, -175, 250, 350); }
    if (kind === 'pen') { const q = fxRng(8), c = mk(), y = c.getContext('2d'); y.setTransform(K, 0, 0, K, 250, 350); y.textAlign = 'left'; y.textBaseline = 'alphabetic'; y.font = x.font; y.fillStyle = '#15151B'; y.fillText(t, px, py);
      /* 下線：書き始めは太く、すっと細くぬける */
      const x0 = -f.w * .46, x1 = f.w * .54, yb = f.h / 2 + 5; for (let i = 0; i <= 220; i++) { const u = i / 220, r = (u < .06 ? 2.1 : 1.9 * (1 - u) + .35); y.beginPath(); y.arc(x0 + (x1 - x0) * u, yb + Math.sin(u * 3.0) * 3.2 - u * 7, r, 0, 7); y.fill(); }
      /* インクのむら：線の中だけ、ところどころ薄くかすれる */
      y.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 46; i++) { const a = q() * f.w - f.w / 2, b = q() * (f.h + 14) - f.h / 2; y.save(); y.translate(a, b); y.rotate(-.5 + q() * .4); y.fillStyle = `rgba(0,0,0,${.08 + q() * .16})`; y.beginPath(); y.ellipse(0, 0, 6 + q() * 12, .5 + q() * 1.1, 0, 0, 7); y.fill(); y.restore(); }
      x.drawImage(c, -125, -175, 250, 350); }
    x.restore(); };
  const SET = {sgn: [176, 'print'], fs: [177, 'foil'], atg: [178, 'pen']};
  const card = async (id) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]]); return mk(); };
  const cfg = %CFG%;
  for (const k in SET) { const [id, kind] = SET[k], t = CARDS[id][0], g = cfg[k];
    { const c = await card(id), x = c.getContext('2d'); drawCardBase(x, id, {k: K, noAbbr: true}); fxU(x, K); sign(x, t, g.font, kind, g.A[0], g.A[1], g.A[2], g.A[3], g.A[4]); x.restore(); out[k + 'A'] = c; }
    { const c = await card(id), x = c.getContext('2d'); drawCardBase(x, id, {k: K}); fxU(x, K); sign(x, t, g.font, kind, g.B[0], g.B[1], g.B[2], g.B[3], g.B[4]); x.restore(); out[k + 'B'] = c; }
    g.alt.forEach((fn, i) => { const c = mk(400, 220), x = c.getContext('2d'); x.scale(K, K); x.save(); sign(x, t, fn, kind, 100, 52, 150, 72, g.A[4]); x.restore(); out[k + 'F' + i] = c; }); }
  for (const [n, id] of [['wake', 492], ['bkyu', 494], ['outlet', 495]]) { const c = await card(id); drawCardBase(c.getContext('2d'), id, {k: K}); out['normal-' + n] = c; }
  const r = {names: [176, 177, 178, 492, 494, 495].map(i => CARDS[i][1])}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
CFG = {  # A・B は [中心x, 中心y, 幅, 高さ, かたむき]
  'sgn': {'font': 'whisper', 'A': [130, 135, 184, 80, -.10], 'B': [128, 246, 150, 52, -.08], 'alt': ['whisper', 'mrs-saint-delafield', 'mr-de-haviland', 'over-the-rainbow']},
  'fs': {'font': 'mr-dafoe', 'A': [130, 133, 140, 70, -.08], 'B': [128, 246, 120, 50, -.08], 'alt': ['mr-dafoe', 'yellowtail', 'marck-script', 'mrs-saint-delafield']},
  'atg': {'font': 'rock-salt', 'A': [130, 128, 160, 66, -.10], 'B': [130, 242, 140, 46, -.08], 'alt': ['rock-salt', 'permanent-marker', 'covered-by-your-grace', 'nothing-you-could-do']},
}
async def main():
    fonts = [[f, 'data:font/woff2;base64,' + base64.b64encode(open(f'{F}{f}/files/{f}-latin-400-normal.woff2', 'rb').read()).decode()] for f in FONTS]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS.replace('%CFG%', json.dumps(CFG)), fonts)
        print(r.pop('names'))
        for k, v in r.items(): open(P + (f'fx4-{k}.png' if k.startswith('normal-') else f'fx7-{k}.png'), 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', list(r), errs[:3]); await b.close()
asyncio.run(main())
