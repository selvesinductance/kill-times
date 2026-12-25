# 演出の候補 1「印刷のミス」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
import asyncio, sys, json, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'  # 新しいキャンバス「出したときの演出の候補」
JS = r'''async () => {
  const W = 500, H = 700, K = 2;
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const card = async (id, o = {}) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + "誤殖"); const c = mk(); drawCard(c.getContext('2d'), id, Object.assign({k: K}, o)); return c; };
  const clip = ctx => { ctx.save(); ctx.scale(K, K); rr(ctx, 0, 0, 250, 350, 14); ctx.restore(); ctx.clip(); };
  const rnd = seeded(204);
  const out = {};
  // ふつう（くらべる用）と、誤植：名前の字が1字ちがう（誤植 → 誤殖）
  out.normal = await card(204);
  const keep = CARDS[204][1]; CARDS[204][1] = '誤殖'; out.goshoku = await card(204); CARDS[204][1] = keep;
  { // まちがえた字「殖」の下に、ワープロの校正のような赤い波線
    const x = out.goshoku.getContext('2d'); x.save(); x.scale(K, K); x.font = '900 17px "Noto Sans JP",sans-serif';
    const w = x.measureText('誤殖').width, w1 = x.measureText('誤').width, x0 = 125 - w / 2 + w1, x1 = 125 + w / 2, y = 205;
    x.strokeStyle = '#E02424'; x.lineWidth = 1.2; x.lineJoin = 'round'; x.beginPath(); x.moveTo(x0, y);
    for (let t = x0, i = 0; t < x1; t += 2, i++) x.lineTo(Math.min(t + 2, x1), y + (i % 2 ? 0 : 1.8));
    x.stroke(); x.restore(); }
  // ミスカット：印刷が右下にずれて、上と左に となりのカードのはしが見える
  { const m = await card(205), up = await card(206), lf = await card(207), dg = await card(208), c = mk(), x = c.getContext('2d'); clip(x);
    x.fillStyle = '#fff'; x.fillRect(0, 0, W, H); const dx = 24, dy = 18;
    x.drawImage(up, dx * K, (dy - 356) * K); x.drawImage(lf, (dx - 256) * K, dy * K); x.drawImage(dg, (dx - 256) * K, (dy - 356) * K); x.drawImage(m, dx * K, dy * K); out.miscut = c; }
  // 白紙カード：名前の「白紙カード」と、下の相場の帯（遊ぶための表示）だけ残して、ほかは何も印刷されていない
  const NAME = [30, 182, 206, 26]; // 名前の行のあたり（x, y, 幅, 高さ。カードの単位）
  const copy = (x, m, r) => x.drawImage(m, r[0] * K, r[1] * K, r[2] * K, r[3] * K, r[0] * K, r[1] * K, r[2] * K, r[3] * K);
  { const m = await card(209), c = mk(), x = c.getContext('2d'); clip(x); x.fillStyle = '#FFFFFF'; x.fillRect(0, 0, W, H);
    copy(x, m, NAME); copy(x, m, [0, 304, 250, 46]); out.blank = c; }
  // 両面表：裏返しても表
  out.ryomen = await card(208);
  // 白抜け：インクがのらなかったところが白く抜ける
  { const m = await card(207), c = mk(), x = c.getContext('2d'); x.drawImage(m, 0, 0); clip(x); x.fillStyle = '#FFFFFF';
    const blob = (cx, cy, r) => { for (let i = 0; i < 9; i++) { const a = rnd() * 6.28, d = rnd() * r * .8, rr2 = r * (.35 + rnd() * .5); x.beginPath(); x.arc((cx + Math.cos(a) * d) * K, (cy + Math.sin(a) * d) * K, rr2 * K, 0, 6.28); x.fill(); } };
    blob(92, 138, 15); blob(150, 128, 13); blob(186, 152, 10); blob(104, 188, 5); blob(60, 6, 12); blob(200, 5, 9); blob(140, 160, 6);
    for (let i = 0; i < 60; i++) { x.beginPath(); x.arc((50 + rnd() * 160) * K, (110 + rnd() * 90) * K, (.6 + rnd() * 1.4) * K, 0, 6.28); x.fill(); }
    copy(x, m, NAME); out.shironuke = c; } // 名前の「白抜け」だけは抜けない
  // 裏面ズレ：裏の模様がずれて、白いふちが出る
  { const c = mk(), x = c.getContext('2d'); clip(x); x.fillStyle = '#FFFFFF'; x.fillRect(0, 0, W, H); x.drawImage(backCanvas(), 20 * K, 14 * K, W, H); out.urazure = c; }
  out.back = (() => { const c = mk(), x = c.getContext('2d'); x.drawImage(backCanvas(), 0, 0, W, H); return c; })();
  // エラーカード：大きな略号だけ上下さかさまに印刷されている
  { const m = await card(203), c = mk(), x = c.getContext('2d'); x.drawImage(m, 0, 0);
    const rx = 34, ry = 104, rw = 204, rh = 74; x.fillStyle = '#FFFFFF'; x.fillRect(rx * K, ry * K, rw * K, rh * K);
    x.save(); x.translate((rx + rw / 2) * K, (ry + rh / 2) * K); x.rotate(Math.PI); x.drawImage(m, rx * K, ry * K, rw * K, rh * K, -rw / 2 * K, -rh / 2 * K, rw * K, rh * K); x.restore(); out.error = c; }
  const r = {}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        # 相場の帯の上がり下がりや引用が出ないように、前の順位とニュースを消してから描く
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        for k, v in r.items():
            open(P + f'fx1-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', list(r), errs)
        await b.close()
asyncio.run(main())
