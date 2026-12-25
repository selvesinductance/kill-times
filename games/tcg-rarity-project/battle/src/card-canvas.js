// カードの裏、文字の読み込み、画面に出すカード

function drawBack(ctx, k) {
  // カードの裏：略号の模様と内側の枠だけ。真ん中のタイトルの札は入れない（v2.30）
  ctx.save();
  ctx.setTransform(k, 0, 0, k, 0, 0);
  rr(ctx, 0, 0, 250, 350, 14);
  ctx.clip();
  ctx.fillStyle = '#1B1B1F';
  ctx.fillRect(0, 0, 250, 350);
  const r = seeded(1111);
  ctx.save();
  ctx.translate(125, 175);
  ctx.rotate(-0.35);
  ctx.font = `700 11px ${SG}`;
  ctx.textBaseline = 'middle';
  for (let y = -260; y < 260; y += 15) {
    let x = -260 + (y % 30 ? 18 : 0);
    while (x < 260) {
      const c = CARDS[Math.floor(r() * N)];
      const t = c[0];
      ctx.fillStyle = r() < 0.12 ? (c[2][0] === '@' ? '#C9A85C' : c[2]) : '#2C2C33';
      ctx.globalAlpha = ctx.fillStyle === '#2c2c33' ? 1 : 0.55;
      ctx.fillText(t, x, y);
      x += ctx.measureText(t).width + 9;
    }
  }
  ctx.restore();
  ctx.globalAlpha = 1;
  ctx.strokeStyle = '#3A3A42';
  ctx.lineWidth = 2;
  rr(ctx, 9, 9, 232, 332, 9);
  ctx.stroke();
  ctx.restore();
}
const fontsReady = new Map();
function fontsFor(text) {
  if (!document.fonts || !document.fonts.load) return Promise.resolve();
  const key = text;
  if (fontsReady.has(key)) return fontsReady.get(key);
  const p = Promise.race([
    Promise.all([
      document.fonts.load(`900 17px "Noto Sans JP"`, text),
      document.fonts.load(`700 18px "Noto Sans JP"`, text + '位相場？系'),
      document.fonts.load(`400 11px "Noto Sans JP"`, '相場' + text),
      document.fonts.load(`700 56px "Space Grotesk"`, 'ABC'),
      document.fonts.load(`500 9px "Space Grotesk"`, '0123'),
      ...Object.keys(SIGN)
        .filter(n => text.includes('SIGN' + n))
        .map(n => document.fonts.load(`100px "${SIGN[n].font}"`, 'TCGFSA')),
      text.includes('SERIF') ? document.fonts.load(`700 36px "Noto Serif JP"`, '見本' + text) : 0
    ]),
    wait(3000)
  ]).catch(() => {});
  fontsReady.set(key, p);
  return p;
}
const fontText = id => CARDS[id][0] + CARDS[id][1] + GROUPS[CARDS[id][3]] + fxText(id); /* 演出で足す文字も読み込む */
function cardCanvas(id, hidden, w = 150) {
  const cv = document.createElement('canvas'),
    k = Math.min(3, (w / 250) * Math.max(1, devicePixelRatio || 1));
  cv.width = Math.round(250 * k);
  cv.height = Math.round(350 * k);
  cv.style.width = w + 'px';
  cv.style.height = Math.round(w * 1.4) + 'px';
  cv.className = 'cv';
  if (fxAlpha(id)) cv.classList.add('cva'); /* 透ける演出：白い下地と四角い影をつけない */
  cv.setAttribute('role', 'img');
  cv.setAttribute('aria-label', nameOf(id));
  const fk = fxKind(id),
    dark = () => !!(S && S.settings && S.settings.theme === 'dark');
  let st = {};
  const draw = (o = {}) => {
    st = o;
    drawCard(cv.getContext('2d'), id, Object.assign({k, hidden, dark: fk === '蓄光' && dark()}, o));
  };
  fontsFor(fontText(id)).then(() => draw());
  if (fk === 'レンチキュラー' || fk === '示温') cv.addEventListener('mouseleave', () => draw());
  cv.addEventListener('mousemove', e => {
    const r = cv.getBoundingClientRect(),
      x = ((e.clientX - r.left) / r.width) * 250,
      y = ((e.clientY - r.top) / r.height) * 350;
    if (fk === 'レンチキュラー') {
      const t = x > 125 ? 1 : 0;
      if (t !== (st.tilt || 0)) draw({tilt: t});
    } /* 見る角度のかわりに、マウスの左右で切りかわる */
    if (fk === '示温') draw({touch: [x, y]}); /* マウスを当てたところだけ色が変わる */
    const qa = x >= 106 && y <= 74 && quotesOf(id).length; // 右上の引用：全文と出どころ
    if (hidden) cv.title = qa ? quotesTitle(id) : y >= 304 ? 'カードの価値：？？？\n順位：？？？位' : nameOf(id);
    else
      cv.title = qa ? quotesTitle(id) : x >= 6 && x <= 34 && y >= 46 && y <= 296 ? heatTitle(id) : y >= 304 ? stripTitle(id) : nameOf(id);
  });
  return cv;
}
