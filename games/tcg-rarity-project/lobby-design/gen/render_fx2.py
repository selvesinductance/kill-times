# 演出の候補 2「変なレア」のカードの絵を、試作の drawCard で描いて PNG にする（2026-12-20）
import asyncio, sys, base64
sys.path.insert(0, '/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
P = '/home/claude/fx-canvas/project/'
JS = r'''async () => {
  const W = 500, H = 700, K = 2, JPF = '"Noto Sans JP",sans-serif', SGF = '"Space Grotesk","Noto Sans JP",sans-serif';
  const mk = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c; };
  const card = async (id, o = {}) => { await fontsFor(CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + 'NaNnullundefined404RarityNotFoundこのレアリティは見つかりませんでした'); const c = mk(); drawCard(c.getContext('2d'), id, Object.assign({k: K}, o)); return c; };
  const u = x => { x.save(); x.scale(K, K); return x; }; // カードの単位（250×350）で描く
  const BIG = [34, 104, 204, 74], NAME = [30, 182, 206, 26];
  const white = (x, r) => { x.fillStyle = '#FFFFFF'; x.fillRect(r[0], r[1], r[2], r[3]); };
  const out = {}, WAKU = '#2A2632';
  // 枠の色が微妙に違うレア：下の黒い帯（相場の帯）の地の色が、ほかのカードと ほんの少しだけ違う（ユーザーの指定）
  out.wakuNormal = await card(1093);
  { await fontsFor(CARDS[1093][0] + CARDS[1093][1] + GROUPS[CARDS[1093][3]]); const c = mk(), x = c.getContext('2d'), fr = x.fillRect.bind(x);
    x.fillRect = (a, b, w, h) => { if (a === 0 && b === 304 && w === 250 && h === 46) { const f = x.fillStyle; x.fillStyle = WAKU; fr(a, b, w, h); x.fillStyle = f; } else fr(a, b, w, h); }; // 帯の地だけ塗りかえる。文字はそのまま
    drawCard(x, 1093, {k: K}); out.waku = c; }
  // マークが小さすぎて見えないレア：大きな略号が米粒ほど
  { const c = await card(1094), x = u(c.getContext('2d')); white(x, BIG); x.font = `700 5px ${SGF}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#FF69B4'; x.fillText('MKG', 124, 145); x.restore(); out.mark = c; }
  // 誰も見たことがないレア：いつも裏向き
  out.nobody = (() => { const c = mk(); c.getContext('2d').drawImage(backCanvas(), 0, 0, W, H); return c; })();
  // 読めないレア：名前がにじんで読めない
  { const m = await card(1091), c = mk(), x = c.getContext('2d'); x.drawImage(m, 0, 0); x.save(); x.scale(K, K); white(x, NAME); x.filter = 'blur(2.6px)';
    x.drawImage(m, NAME[0] * K, NAME[1] * K, NAME[2] * K, NAME[3] * K, NAME[0], NAME[1], NAME[2], NAME[3]); x.restore(); out.yomenai = c; }
  // 名前だけ知ってるレア：略号（このゲームのカードの絵）がなく、名前だけ
  { const c = await card(1090), x = u(c.getContext('2d')); white(x, BIG); white(x, [12, 20, 90, 18]); x.restore(); out.namaedake = c; }
  // 光ってるだけのコモン：見た目はふつうで、全体に光が走っている
  { const c = await card(1084), x = u(c.getContext('2d')); rr(x, 0, 0, 250, 350, 14); x.clip();
    x.globalCompositeOperation = 'screen';
    const g = x.createLinearGradient(0, 0, 250, 350); [['rgba(255,120,200,.0)', 0], ['rgba(255,120,200,.28)', .2], ['rgba(120,200,255,.32)', .45], ['rgba(140,255,170,.28)', .7], ['rgba(255,230,120,.26)', 1]].forEach(([cl, t]) => g.addColorStop(t, cl));
    x.fillStyle = g; x.fillRect(0, 0, 250, 304);
    const s1 = x.createLinearGradient(40, 0, 150, 350); s1.addColorStop(0, 'rgba(255,255,255,0)'); s1.addColorStop(.42, 'rgba(255,255,255,0)'); s1.addColorStop(.5, 'rgba(255,255,255,.95)'); s1.addColorStop(.58, 'rgba(255,255,255,0)'); s1.addColorStop(.66, 'rgba(255,255,255,0)'); s1.addColorStop(.7, 'rgba(255,255,255,.6)'); s1.addColorStop(.74, 'rgba(255,255,255,0)'); s1.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = s1; x.fillRect(0, 0, 250, 350); x.restore(); out.hikaru = c; }
  // 404 Rarity Not Found：カードの面が、見つからないページ
  { const c = await card(1103), x = u(c.getContext('2d')); white(x, [8, 16, 238, 286]);
    x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#8A8A90'; x.font = `700 64px ${SGF}`; x.fillText('404', 125, 150);
    x.fillStyle = '#5A5A60'; x.font = `700 15px ${SGF}`; x.fillText('Rarity Not Found', 125, 178);
    x.font = `400 11px ${JPF}`; x.fillText('このレアリティは見つかりませんでした', 125, 202); x.restore(); out.p404 = c; }
  // NaNレア・nullレア・undefinedレア：下の帯の順位と価値が、その言葉になっている
  const strip = async (id, t, fs) => { const c = await card(id), x = u(c.getContext('2d'));
    x.fillStyle = '#1B1B1F'; x.fillRect(0, 304, 250, 46); const base = 334;
    x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillStyle = '#C9C9CE'; x.font = `400 11px ${JPF}`; x.fillText('相場', 14, base);
    x.textAlign = 'center'; x.fillStyle = '#fff'; x.font = `700 18px ${JPF}`; x.fillText('位', 125, base);
    x.textAlign = 'right'; x.font = `700 ${fs}px ${SGF}`; x.fillText(t, 115, base);
    x.font = `500 9px ${SGF}`; x.fillStyle = '#8A8A90'; x.textBaseline = 'top'; x.fillText(t, 240, 308); x.restore(); return c; };
  out.nan = await strip(1100, 'NaN', 18); out.nul = await strip(1101, 'null', 18); out.udf = await strip(1102, 'undefined', 15);
  const r = {}; for (const k in out) r[k] = out[k].toDataURL('image/png'); return r;
}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read())
        await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(600)
        await pg.evaluate("(() => { __dbg.mnews.length = 0; __dbg.intel.length = 0; })()")
        r = await pg.evaluate(JS)
        for k, v in r.items(): open(P + f'fx2-{k}.png', 'wb').write(base64.b64decode(v.split(',')[1]))
        print('ok', list(r), errs); await b.close()
asyncio.run(main())
