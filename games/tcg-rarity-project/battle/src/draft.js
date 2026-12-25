// ドラフト

// ドラフト（v3.12）：上に「ドラフト！」→ 20枚入りの袋を開ける → 裏向きに5枚×4行で並ぶ → 説明の窓 → 閉じるとめくれて、選びはじめ。8枚以上なら何枚でも（すべて選択もできる）
const DRAFT_N = 20,
  DRAFT_MIN = 8;
let DR = null;
function startDraft() {
  S.phase = 'draft';
  if (!S.draft) {
    const s = new Set();
    while (s.size < DRAFT_N) s.add(randInt(0, N - 1));
    S.draft = [...s];
  }
  save();
  setCam('lobby');
  refreshBoards(true);
  backURL();
  PT = PK = PM = null;
  const me = (DR = {sel: new Set(), els: []});
  draftBuild();
  if (S.draftOpen) {
    draftBoard(true);
    return;
  } // 説明を閉じたあとに開き直したとき：袋と説明はくり返さず、選ぶところから
  const p = $('#pack'),
    t = p.querySelector('.dTtl');
  p.classList.add('draft');
  for (const q of ['#pkMoney', '#pkGrid', '#pkHint', '#pkTear']) $(q).classList.add('hide');
  $('#pkSum').textContent = '';
  $('#pkFoot').innerHTML = '';
  t.classList.remove('pop');
  p.classList.remove('hide');
  void t.offsetWidth;
  t.classList.add('pop');
  packArt(DRAFT_N);
  setTimeout(
    () => {
      if (DR === me)
        packTear(null, 0, {
          n: DRAFT_N,
          then: () => {
            if (DR === me) draftBoard(false);
          }
        });
    },
    RM ? 0 : 650
  );
}
function draftBuild() {
  // カードは先に作っておく（袋が開いたときに引っかからないように）
  const g = $('#dGrid'),
    w = isPhone() ? 80 : 150;
  g.innerHTML = '';
  S.draft.forEach((id, k) => {
    const d = document.createElement('div');
    d.className = 'pk new pick';
    d.dataset.k = k;
    d.innerHTML = `<div class="pkc" role="button" tabindex="-1" aria-pressed="false" aria-label="${esc(nameOf(id))}"><div class="bk"></div><div class="fr"></div></div><div class="dnm">${esc(nameOf(id))}</div>`;
    d.querySelector('.fr').appendChild(cardCanvas(id, true, w));
    pkBack(d.querySelector('.bk'), id);
    g.appendChild(d);
    DR.els.push(d);
  });
  $('#dFoot').classList.add('wt');
  draftUpd();
}
function orphan(e) {
  const n = e.firstChild,
    t = n.data,
    g = document.createRange();
  let y = null,
    c = 0;
  for (let k = 0; k < t.length; k++) {
    g.setStart(n, k);
    g.setEnd(n, k + 1);
    const q = g.getBoundingClientRect().top;
    if (y != null && q > y + 4) {
      if (c === 1) return true;
      c = 0;
    }
    y = q;
    c++;
  }
  return c === 1 && t.length > 1;
} // 1文字だけの行があるか
const nmWrap = nm => {
  nm.forEach(e => e.classList.remove('bk'));
  nm.map(e => orphan(e) || e.scrollWidth > e.clientWidth + 1).forEach((v, i) => {
    if (v) nm[i].classList.add('bk');
  });
}; // カードの下の名前：言葉の区切りで折り返す。1文字だけの行ができるときと、区切りがなくてはみ出すとき（「★★★★★★★★★★」）は、だいたい同じ長さに割る（「ストロンチウ／ム」→「ストロ／ンチウム」）
function draftFit() {
  // いつも1行に5枚。4行が画面の高さに入るまで少しずつ縮める（小さくなりすぎる手前で止めて、あとは縦にスクロール）
  const W = $('#draft').clientWidth || innerWidth,
    ph = isPhone(),
    gx = ph ? 8 : 20,
    gy = ph ? 10 : 16,
    side = ph ? 12 : 24,
    st = $('#dGrid').style,
    bd = $('#dBody');
  let w = Math.floor(Math.min(150, (Math.min(W, 1100) - side * 2 - gx * 4) / 5));
  const lo = Math.min(w, ph ? 56 : 80);
  st.setProperty('--gx', gx + 'px');
  st.setProperty('--gy', gy + 'px');
  st.setProperty('--w', w + 'px');
  const nm = DR.els.map(el => el.querySelector('.dnm'));
  nm.forEach(e => e.classList.remove('bk')); // 幅が決まってから、折り返しを直す
  while (w > lo && bd.scrollHeight > bd.clientHeight) st.setProperty('--w', (w = Math.max(lo, w - 2)) + 'px');
  nmWrap(nm);
}
async function draftBoard(skip) {
  const me = DR,
    els = me.els;
  $('#draft').classList.remove('hide');
  $('#pack').classList.add('hide');
  $('#pack').classList.remove('draft');
  $('#dBody').scrollTop = 0;
  draftFit();
  if (!skip) {
    if (!RM) {
      const cx = innerWidth / 2,
        cy = innerHeight * 0.36; // 袋の口のあたりから、1枚ずつ配る
      els.forEach((el, k) => {
        const r = el.getBoundingClientRect();
        el.animate(
          [
            {
              transform: `translate(${cx - r.left - r.width / 2}px,${cy - r.top - r.height / 2}px) rotate(${((k % 5) - 2) * 5}deg)`,
              opacity: 0
            },
            {opacity: 1, offset: 0.2},
            {transform: 'none', opacity: 1}
          ],
          {duration: 460, delay: k * 28, easing: 'cubic-bezier(.2,.75,.25,1)', fill: 'backwards'}
        );
      });
      await wait(DRAFT_N * 28 + 520);
      if (DR !== me) return;
    }
    await infoBox('レアリティドラフト', [`${DRAFT_N}枚の中から、|なんとなく気に入ったカードを|${DRAFT_MIN}枚以上えらぼう！`]);
    if (DR !== me) return;
    S.draftOpen = 1;
    save();
  }
  $('#dFoot').classList.remove('wt');
  els.forEach((el, k) =>
    setTimeout(
      () => {
        el.classList.add('open');
        el.querySelector('.pkc').tabIndex = 0;
      },
      RM ? 0 : k * 45
    )
  );
}
function draftSel(el, on) {
  const id = S.draft[+el.dataset.k];
  if (on) DR.sel.add(id);
  else DR.sel.delete(id);
  el.classList.toggle('sel', on);
  el.querySelector('.pkc').setAttribute('aria-pressed', on);
}
function draftUpd() {
  const n = DR.sel.size,
    b = $('#dGo');
  b.disabled = n < DRAFT_MIN;
  b.textContent = n < DRAFT_MIN ? `あと${DRAFT_MIN - n}枚えらぶ` : `この${n}枚で決定`;
  $('#dAll').textContent = n === DRAFT_N ? 'すべて解除' : 'すべて選択';
}
function draftDone() {
  const L = [...DR.sel];
  if (L.length < DRAFT_MIN) return;
  DR = null;
  L.forEach(addOwned);
  S.deck = L;
  S.phase = 'lobby';
  S.draft = null;
  delete S.draftOpen;
  S.prev = rankArray();
  S.idxHist = [indexValue()];
  S.hist0 = {asset: assets(), idx: indexValue()};
  S.assetPrev = S.agreePrev = null;
  newInterval();
  S.last = null;
  save();
  $('#draft').classList.add('hide');
  showLobby('home');
}
$('#draft').addEventListener('click', e => {
  if (!DR || $('#dFoot').classList.contains('wt')) return;
  if (e.target.closest('#dGo')) {
    draftDone();
    return;
  }
  if (e.target.closest('#dAll')) {
    const on = DR.sel.size < DRAFT_N;
    DR.els.forEach(el => {
      el.classList.add('open');
      draftSel(el, on);
    });
    draftUpd();
    return;
  }
  const el = e.target.closest('.pick.open');
  if (el) {
    draftSel(el, !el.classList.contains('sel'));
    draftUpd();
  }
});
$('#draft').addEventListener('keydown', e => {
  const c = e.target.closest('.pick.open .pkc');
  if (DR && c && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    const el = c.closest('.pick');
    draftSel(el, !el.classList.contains('sel'));
    draftUpd();
  }
});
addEventListener('resize', () => {
  if (DR && !$('#draft').classList.contains('hide')) draftFit();
});
