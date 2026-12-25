// 対戦中の表示（上の文、点数、ガイド、めくった2枚のあいだの文字）

function msg(t, sub, me = false) {
  const el = $('#msg');
  el.innerHTML = esc(t) + (sub ? `<span class="sm">${esc(sub)}</span>` : '');
  el.classList.toggle('me', me);
} // me：自分の点（金色）
function cmpShow(win, lose, meWon) {
  // 「勝ったカード」＞「負けたカード」を、めくった2枚のカードのあいだに出す。自分のカードの名前は金色
  const el = $('#cmp');
  el.textContent = '';
  el.classList.toggle('hide', !win);
  if (!win) return;
  const part = (t, me) => {
    const s = document.createElement('span');
    s.textContent = t;
    if (me) s.className = 'me';
    return s;
  };
  el.append(part(win, meWon), ' ＞ ', part(lose, !meWon));
}
function placeCmp() {
  const el = $('#cmp').classList.contains('hide') ? $('#big.on') : $('#cmp');
  if (!el) return; // 「シンクロ！」も、めくった2枚のあいだに出す（v3.56）
  const a = B && B.pField ? B.pField.mesh.position : SLOT_P,
    b = B && B.cField ? B.cField.mesh.position : SLOT_C,
    v = a.clone().add(b).multiplyScalar(0.5).project(camera);
  if (el.id === 'cmp') el.style.left = ((v.x + 1) / 2) * innerWidth + 'px';
  el.style.top = ((1 - v.y) / 2) * innerHeight + 'px';
}
function big(t, cls) {
  const el = $('#big');
  el.className = '';
  el.textContent = t;
  void el.offsetWidth;
  el.className = 'on' + (cls ? ' ' + cls : '');
}
function scoreHUD() {
  const dots = n => '●'.repeat(n) + '○'.repeat(Math.max(0, 3 - n));
  $('#pPts').textContent = dots(B.pScore);
  $('#cPts').textContent = dots(B.cScore);
  $('#cWho').textContent = B.cpu.name;
  setPile('p', B.pDeck.length);
  setPile('c', B.cDeck.length);
  setPileCount('p', B.pDeck.length);
  setPileCount('c', B.cDeck.length); // 山札の数は山札の上に浮かべる
}
const guideEl = document.getElementById('guide'),
  selHint = document.getElementById('selHint'),
  garws = [...document.querySelectorAll('.garw')];
selHint.querySelector('.t').textContent = `もう一度${TAP}で出す`;
selHint.addEventListener('click', () => {
  if (B && B.choose && B.sel) playHand(B.sel);
});
function placeSelBtn() {
  // 選ぶ前は手札の上に「出したいカードを選べ！」と下向きの矢印。選んだら、そのカードの上に「もう一度クリックで出す」
  const up = B && B.choose && !drag && cam.mode === 'seat' && handLayer.position.y > -30;
  document.documentElement.style.setProperty('--handTop', (B ? Math.round(handTop + handLayer.position.y) : 0) + 'px');
  guideEl.classList.toggle('hide', !(up && !B.sel));
  const cards = up && !B.sel ? B.pHand.filter(e => e.mesh.parent === handLayer && e !== drag) : [];
  garws.forEach((a, i) => {
    // 矢印はカード1枚ずつの上に。扇で重なっているときは、見えている左側の真ん中をさす
    const e = cards[i];
    a.classList.toggle('hide', !e);
    if (!e) return;
    const m = e.mesh,
      s = m.scale.x,
      nx = cards[i + 1] ? cards[i + 1].mesh.position.x : Infinity;
    const vis = Math.min(CW * s, nx - (m.position.x - (CW * s) / 2)),
      ax = handNarrow() ? (-CW * s) / 2 + vis / 2 : 0;
    const p = new V3(ax, (CH * s) / 2, 0).applyQuaternion(m.quaternion).add(m.position);
    a.style.left = innerWidth / 2 + p.x + 'px';
    a.style.top = innerHeight / 2 - p.y - handLayer.position.y - 26 + 'px';
  });
  const m = up && B.sel ? B.sel.mesh : null;
  selHint.classList.toggle('hide', !m || m.parent !== handLayer);
  if (!m || m.parent !== handLayer) return;
  const top = innerHeight / 2 - (m.position.y + handLayer.position.y + (CH * m.scale.y) / 2);
  selHint.style.left = innerWidth / 2 + m.position.x + 'px';
  selHint.style.top = Math.max(8, top - selHint.offsetHeight - 4) + 'px';
}
