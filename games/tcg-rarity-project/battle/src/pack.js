// パックの中身

// パック：伏せた10枚を順にめくる。新しいカードはクリックで編成（対戦のあとのもらったカードと同じ）
let PK = null;
function buyPack() {
  const free = S.gpack > 0,
    m0 = S.money;
  if (!free && S.money < PACK_PRICE) return;
  if (free) S.gpack--;
  else S.money -= PACK_PRICE; // 実績でもらったパックがあれば、先にそれを開ける（お金は減らない）
  const out = [];
  let back = 0;
  for (let i = 0; i < 10; i++) {
    const id = randInt(0, N - 1);
    if (owned(id)) {
      const r = Math.floor(S.v[id] / 10);
      back += r;
      addShard();
      out.push({id, dup: true, r});
    } else {
      addOwned(id);
      repAdd('r2', 1);
      out.push({id, dup: false});
    }
  }
  S.money += back;
  S.stats.packs = (S.stats.packs || 0) + 1;
  if (!free || back) S.stats.shopUse = 1;
  if (out.every(o => o.dup)) S.stats.allDup = 1;
  save();
  pmInit(m0);
  packTear(out, back);
  if (!free) pmAdd(-PACK_PRICE, 500); // 実績のお知らせは、中身がわかってから（閉じるとき）
}
function pkBack(bk, id) {
  if (!BACK_FX.has(fxKind(id))) return;
  const bc = fxCv(2);
  fontsFor(fontText(id)).then(() => drawBackFor(bc.getContext('2d'), id, 2));
  bc.className = 'cv';
  bc.style.cssText = 'width:100%;height:100%;display:block;border-radius:inherit';
  bk.style.background = 'none';
  bk.appendChild(bc);
} // 裏が特別なカード
const pabHTML = id => {
  const c = CARDS[id][2];
  return `<span class="pab" aria-hidden="true"><b style="${c[0] === '@' ? `background:${chipBg(c)};-webkit-background-clip:text;background-clip:text;color:transparent` : `color:${c}`}">${esc(CARDS[id][0])}</b></span>`;
}; // 左上の略称：カードの中の文字とは別に、レアリティの色で大きく（v2.31）
// 開封演出（v3.47。ユーザーの指定）：いまの順位で、カードのまわりがぼんやり光る。10位まではゲーミング色、100位までは金色、300位までは銀色。取引停止中は順位がないので光らない
const glowOf = id => {
  const r = isHalt(id) ? Infinity : rankOf(id);
  return r <= 10 ? 'g1' : r <= 100 ? 'g2' : r <= 300 ? 'g3' : '';
};
function showPack(out, back) {
  const ph = isPhone(),
    w = ph ? Math.min(60, Math.floor((innerWidth - 24 - 32) / 5)) : 118,
    g = $('#pkGrid');
  backURL();
  $('#pkTear').classList.add('hide');
  g.classList.remove('hide');
  PK = {out, back, sel: new Set(), shown: 0, timer: 0};
  g.style.setProperty('--w', w + 'px');
  g.innerHTML = '';
  out.forEach((o, k) => {
    const d = document.createElement('div');
    d.className = 'pk' + (o.dup ? ' dup' : ' new');
    const gl = glowOf(o.id);
    if (gl) d.classList.add('gl');
    d.innerHTML = `<div class="pkt">${pabHTML(o.id)}<span class="pnw">${o.dup ? '<span class="dpb">ダブり</span>' : '<span class="nwb">NEW</span>'}</span></div><div class="pkw">${gl ? `<div class="pgl ${gl}" aria-hidden="true"><i></i></div>` : ''}<div class="pkc" ${o.dup ? '' : `role="button" tabindex="-1" aria-pressed="false" aria-label="${esc(nameOf(o.id))}を編成"`}><div class="bk"></div><div class="fr">${o.dup ? `<span class="pz" role="img" aria-label="かけら1つ">${lookSVG('puzzle', '@holo')}</span>` : '<span class="selb">編成済み</span>'}</div></div></div>${ph ? `<div class="dnm" lang="ja">${esc(nameOf(o.id))}</div>` : ''}${o.dup ? `<div class="tag"><span class="dpm">+${fmt(o.r)}</span></div>` : ''}`; // NEW・ダブりはカードの右上。編成すると、カードの中の下に「編成済み」の札（対戦の終わりの窓と同じ。v3.14）。カードの下はダブりのお金
    d.querySelector('.fr').appendChild(cardCanvas(o.id, false, w));
    pkBack(d.querySelector('.bk'), o.id);
    d.dataset.k = k;
    g.appendChild(d);
  });
  nmWrap([...g.querySelectorAll('.dnm')]); // スマホはカードが小さくて中の文字が読めないので、名前を下にも書く（ドラフトと同じ。v3.13）
  $('#pkSum').textContent = '10枚をめくっています…';
  $('#pkHint').classList.add('hide');
  $('#pkFoot').classList.remove('acts3');
  $('#pkFoot').innerHTML = '<button class="btn line" id="pkAll">全部めくる</button>';
  $('#pack').classList.remove('hide');
  const step = () => {
    if (!PK) return;
    flipPack(PK.shown);
    if (PK.shown < 10) PK.timer = setTimeout(step, 260);
  };
  PK.timer = setTimeout(step, 450);
}
function flipPack(k) {
  const el = $(`#pkGrid .pk[data-k="${k}"]`);
  if (!el || el.classList.contains('open')) return;
  el.classList.add('open');
  const c = el.querySelector('.pkc[role=button]');
  if (c) c.tabIndex = 0;
  PK.shown = Math.max(PK.shown, k + 1);
  if ([...document.querySelectorAll('#pkGrid .pk')].every(x => x.classList.contains('open'))) packDone();
}
function packDone() {
  if (!PK || PK.done) return;
  PK.done = true;
  clearTimeout(PK.timer);
  if (PK.back) pmAdd(PK.back, 500); // ダブりのお金は、10枚めくり終わってからまとめて動かす（v2.46）
  const nNew = PK.out.filter(o => !o.dup).length,
    nDup = 10 - nNew;
  $('#pkSum').innerHTML =
    `新しいカード ${nNew}枚` + (nDup ? `<span class="sdot"> ・ </span>ダブり ${nDup}枚で +${fmt(PK.back)} とかけら${nDup}つ` : '');
  $('#pkHint').classList.toggle('hide', !nNew);
  $('#pkFoot').classList.add('acts3'); // 対戦の終わりの窓と同じ：「閉じる」はまん中、「すべて編成」はその右（v2.32）
  const can = S.gpack > 0 || S.money >= PACK_PRICE; // 「もう一度引く」は「閉じる」の左（v2.46）。もらったパックが残っていれば無料
  $('#pkFoot').innerHTML =
    `<span style="justify-self:end"><button class="btn line" id="pkAgain" ${can ? '' : `disabled title="お金が足りない（あと ${fmt(PACK_PRICE - S.money)}）"`}>もう一度引く${S.gpack ? '<span class="fr0">（無料）</span>' : ''}</button></span><button class="btn pri" id="pkClose">閉じる</button><span style="justify-self:start">` +
    (nNew ? '<button class="btn line" id="pkSelAll">すべて編成</button>' : '') +
    '</span>';
  setTimeout(() => {
    const b = $('#pkClose');
    b && b.focus();
  }, 50);
}
function packSel(el, on) {
  const o = PK.out[+el.dataset.k];
  if (o.dup) return;
  if (on) PK.sel.add(o.id);
  else PK.sel.delete(o.id);
  el.classList.toggle('sel', on);
  el.querySelector('.pkc').setAttribute('aria-pressed', on);
  const b = $('#pkSelAll');
  if (b) b.textContent = PK.sel.size === PK.out.filter(x => !x.dup).length ? 'すべて解除' : 'すべて編成';
}
$('#pack').addEventListener('click', e => {
  if (e.target.closest('#pkBtnOpen')) {
    ptComplete();
    return;
  }
  if (!PK) return;
  if (e.target.closest('#pkAll')) {
    clearTimeout(PK.timer);
    for (let k = 0; k < 10; k++) flipPack(k);
    return;
  }
  if (e.target.closest('#pkSelAll')) {
    const on = PK.sel.size !== PK.out.filter(x => !x.dup).length;
    document.querySelectorAll('#pkGrid .pk.new').forEach(el => packSel(el, on));
    return;
  }
  if (e.target.closest('#pkAgain')) {
    if (!S.gpack && S.money < PACK_PRICE) return;
    PK.sel.forEach(id => {
      if (!S.deck.includes(id)) S.deck.push(id);
    });
    PK = null;
    save();
    checkAch();
    buyPack();
    return;
  } // 編成を決めてから、もう1パック
  if (e.target.closest('#pkClose')) {
    PK.sel.forEach(id => {
      if (!S.deck.includes(id)) S.deck.push(id);
    });
    PK = null;
    PM = null;
    save();
    checkAch();
    $('#pack').classList.add('hide');
    renderLobby();
    if (jkGot) toastLater(`<b>ジョーカー</b>かけらがそろって、${jkGot}枚手に入れた`);
    jkGot = 0;
    return;
  }
  const el = e.target.closest('.pk.new.open');
  if (el) packSel(el, !el.classList.contains('sel'));
});
$('#pack').addEventListener('keydown', e => {
  const c = e.target.closest('.pk.new.open .pkc');
  if (c && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    const el = c.closest('.pk');
    packSel(el, !el.classList.contains('sel'));
  }
});
