// ホーム

function heroHTML(phone) {
  const c = S.cpu,
    n = S.deck.length,
    rest = Math.max(0, n - 9),
    w = phone ? 52 : 66,
    h = Math.round(w * 1.4);
  const k = rest > 0 ? Math.min(12, Math.ceil(rest / 8)) : -1,
    lay = []; // 束の厚み：8枚で1層、最大12層。場所はいつも最大の厚さの分だけ空けておく
  for (let i = k; i >= 0; i--)
    lay.push(
      `<i style="left:${(i * 1.5).toFixed(1)}px;top:${24 - i * 2}px${i === 0 ? ';box-shadow:0 0 0 .5px rgba(255,255,255,.35),0 6px 14px rgba(0,0,0,.4)' : ''}"></i>`
    );
  const warn =
    n < 8
      ? `デッキは8枚以上（いま${n}枚）`
      : n > 100
        ? `デッキは100枚まで（いま${n}枚）`
        : deckUsable() < 4
          ? `取引停止中のカードを除くと${deckUsable()}枚。4枚から対戦できる`
          : '';
  if (!phone)
    return `<section class="hero hrow" aria-label="次の対戦">
    <div class="opp"><div class="sbw">次の相手</div><span class="oi">${esc(c.icon)}</span><div class="onm">${esc(c.name)}</div><div class="sbw">${esc(GROUPS[c.g])}好き ・ 資産 ${fmt(c.asset)}</div></div>
    <div class="gocol"><button id="lGo" class="btn pri go" ${deckBad() ? 'disabled' : ''}>対戦する</button><p class="warn" id="lWarn">${warn}</p></div>
    <div class="fancol"><div class="fan"><div class="bundle" aria-hidden="true">${lay.join('')}</div>${rest ? `<span class="more">ほか${rest}枚</span>` : ''}<div class="fanc" style="display:flex"></div></div>
    <div class="dinfo">あなたのデッキ <b>${n}枚</b> ・ 価値の合計 <b>${fmt(dkValue())}</b></div></div></section>`;
  return `<section class="hero${phone && S.settings.fold ? ' folded' : ''}" aria-label="次の対戦">
    ${phone ? '<div class="grip" role="button" tabindex="0" data-fold aria-label="下にひっぱるとデッキの絵をしまう。上にひっぱると出す"><span></span></div>' : ''}
    <div class="opp"><span class="oi">${esc(c.icon)}</span><div><div class="sbw">次の相手</div><div class="onm">${esc(c.name)}${phone ? ` <span class="sbw" style="font-weight:400">${esc(GROUPS[c.g])}好き ・ 資産 ${fmt(c.asset)}</span>` : ''}</div>${phone ? '' : `<div class="sbw">${esc(GROUPS[c.g])}好き ・ 資産 ${fmt(c.asset)}</div>`}</div></div>
    <div class="fan" style="--w:${w}px;--h:${h}px"><div class="bundle" aria-hidden="true">${lay.join('')}</div>${rest ? `<span class="more">ほか${rest}枚</span>` : ''}<div class="fanc" style="display:flex"></div></div>
    <div class="dinfo">あなたのデッキ <b>${n}枚</b> ・ 価値の合計 <b>${fmt(dkValue())}</b></div>
    <p class="warn" id="lWarn">${warn}</p>
    <button id="lGo" class="btn pri go" ${deckBad() ? 'disabled' : ''}>対戦する</button></section>`;
}
function fillFan(root, phone) {
  const host = root.querySelector('.fanc');
  if (!host) return;
  fanShow = fanShow.filter(id => S.deck.includes(id));
  const pool = shuffle(S.deck.filter(id => !fanShow.includes(id)));
  while (fanShow.length < Math.min(9, S.deck.length)) fanShow.push(pool.pop());
  const n = fanShow.length,
    w = phone ? 52 : 56;
  fanShow.forEach((id, i) => {
    const off = i - (n - 1) / 2,
      d = document.createElement('div');
    d.className = 'fc';
    d.style.setProperty('--r', (off * 4).toFixed(1) + 'deg');
    d.style.setProperty('--l', phone ? Math.round(off * off * 1.3) + 'px' : `calc(var(--cw) * ${((off * off * 1.6) / 66).toFixed(4)})`);
    d.appendChild(cardCanvas(id, false, w));
    host.appendChild(d);
  });
}
const REV_LINE = '価値観の逆転中：順位が上下さかさま（価値の低いカードほど上）';
function newsHTML(max) {
  const top = (S.rev ? [`<div class="nw revn"><b>逆転中</b>${REV_LINE.slice(8)}</div>`] : [])
    .concat((S.intel || []).map(t => `<div class="nw ins">${svg('eye', 18)}<b>関係者筋</b><span>${esc(t.text)}</span></div>`))
    .concat(
      (S.mnews || []).map(
        n =>
          `<div class="nw mkn"><span class="hd">「${esc(n.text)}」${n.checked ? `<em class="${n.fake ? 'gs' : 'ok'}">${n.fake ? 'ガセ' : '本当'}</em>` : ''}</span><span class="src">— ${svg('news', 15)}${esc(n.src || 'レアリティ市況通信')}</span></div>`
      )
    )
    .join(''); // 市況ニュースは記事の引用風（v2.50）
  const L = S.last;
  if (!L) return top + '<div class="nw">まだ対戦していません。対戦すると、大引けの速報がここに出ます</div>';
  const ns = (L.news || []).slice(0, Math.max(1, max - (S.intel || []).length - (S.mnews || []).length));
  if (!ns.length) return top + '<div class="nw">前の大引けでは、大きな動きはありませんでした</div>';
  return (
    top +
    ns
      .map(
        n =>
          `<div class="nw${(n.ids || []).some(owned) ? ' hit' : ''}"><b class="${n.kind === 'up' ? 'up' : n.kind === 'down' ? 'down' : ''}">${n.kind === 'sync' ? 'シンクロ' : '速報'}</b>${esc(n.text)}</div>`
      )
      .join('')
  );
}
function achTile(n, cls = '') {
  // 受け取れる報酬があるときは、金色のボタンを出す（PCは「次にねらう」が2つに、スマホはボタンだけになる。v2.90）
  const c = achCount(),
    rd = achReady(),
    nx = achNext(rd ? (cls ? n - 1 : 0) : n);
  return `<section class="pn tile ${cls}" aria-label="実績" id="lAch"><div class="tl" style="margin:0"><b>実績</b><span class="sb"><b style="color:var(--tx)">${c}</b> / ${ACH.length}</span><button class="lk" data-goach>すべて見る</button></div>
    <span class="gauge" style="flex:none"><i style="width:${Math.round((c / ACH.length) * 100)}%"></i></span>
    ${rd ? `<button class="btn pri achgo" data-goach>報酬を受け取る（${rd}つ）</button>` : ''}
    ${nx.length ? `<div class="sb" style="font-weight:700">次にねらう</div>` + nx.map(a => `<div class="achn" title="${esc(a.d || '')}">${svg('target', 20)}<span>${achT(a)}</span></div>`).join('') : rd ? '' : '<div class="achn">全部の実績を達成しました</div>'}</section>`;
}
function moversHTML(n) {
  const ids = S.deck
    .slice()
    .sort((a, b) => Math.abs(deltaOf(b)) - Math.abs(deltaOf(a)) || rkey(a) - rkey(b))
    .slice(0, n);
  return ids
    .map(
      id =>
        `<div class="mvr" data-tab="deck" role="button" tabindex="0" style="cursor:pointer"><span class="cp" style="background:${chipBg(CARDS[id][2])}"></span><b class="ab">${esc(CARDS[id][0])}</b><span class="nm">${esc(nameOf(id))}</span><b class="rk">${heatOf(id) >= 75 ? FIRE : ''}${rankTxt(id)}</b><b class="d ${deltaClass(id)}">${deltaText(id)}</b></div>`
    )
    .join('');
}
// ホームの考え直し（v2.63）：速報 → デッキの値動き → 市場の5枚 が自動で切り替わる枠。名前の下の線が伸びきると次へ（8秒）。名前を押すとその中身へ。マウスを載せている間とキーボードで選んでいる間は止まる
const HROT = [
  ['速報', 'market', '相場へ'],
  ['デッキの値動き', 'deck', 'デッキへ'],
  ['市場の5枚', 'shop', '市場へ']
];
let rotIdx = 0;
function rotBody(ph) {
  if (rotIdx === 0) return `<div class="nwl">${newsHTML(ph ? 3 : 14)}</div>`;
  if (rotIdx === 1) return `<div>${moversHTML(ph ? 3 : 14)}</div>`;
  const card = id =>
    id === JOKER
      ? `<div data-tab="shop" role="button" tabindex="0" aria-label="ジョーカー（市場へ）"><span class="mini${ph ? '' : ' big'} jkc">${lookSVG('spade', '@aurora')}</span><b>${fmt(JOKER_PRICE)}</b></div>`
      : `<div data-tab="shop" role="button" tabindex="0" aria-label="${esc(nameOf(id))}（市場へ）"><span class="mini${ph ? '' : ' big'}"><i style="background:${chipBg(CARDS[id][2])}"></i><b style="color:${CARDS[id][2][0] === '@' ? '#8A8A90' : CARDS[id][2]}">${esc(CARDS[id][0])}</b></span><b>${fmt(S.v[id])}</b></div>`;
  if (ph) return `<div class="shop5">${S.shop.map(card).join('')}</div>`;
  return `<div class="shop6">${S.shop.map(card).join('')}<div data-tab="shop" role="button" tabindex="0" aria-label="インサイダー情報（市場へ）"><span class="mini big ins">${svg('eye', 40)}</span><b>${noInfo() ? '—' : S.insider ? `もらった ${S.insider}つ` : fmt(S.insPrice)}</b></div></div>`; /* 2行3列目はインサイダー情報（黒いカードに黄色の目、その下に時価） */
}
function rotTile(ph) {
  const tabs = HROT.map(
    ([t], i) =>
      `<button role="tab" data-rot="${i}" aria-selected="${i === rotIdx}" title="${t}"><span class="t">${t}</span><span class="pg" aria-hidden="true"><i></i></span></button>`
  ).join('');
  const link = `<button class="lk" data-tab="${HROT[rotIdx][1]}">${HROT[rotIdx][2]}</button>`;
  return `<section class="pn tile rot" id="lRot" aria-label="速報・デッキの値動き・市場の5枚（自動で切り替わる）"><div class="rtop"><div role="tablist" aria-label="切り替え">${tabs}</div>${ph ? link : ''}</div>
    <div class="rbody" role="tabpanel"><div class="rpane">${rotBody(ph)}</div></div>${ph ? '' : `<div class="rfoot">${link}</div>`}</section>`;
}
function trimFit(box, sel) {
  /* 枠に入りきらない行は、途中で切らずに消す（最初の1つは残す） */
  if (!box) return;
  const lim = box.getBoundingClientRect().bottom - (parseFloat(getComputedStyle(box).paddingBottom) || 0) + 0.5;
  const items = [...box.querySelectorAll(sel)];
  for (let i = items.length - 1; i > 0; i--) if (items[i].getBoundingClientRect().bottom > lim) items[i].remove();
}
function trimHome() {
  const r = $('#lRot .rbody');
  trimFit(r, '.rpane:not(.out) .nwl>*, .rpane:not(.out) .mvr');
  trimFit($('#lMain .hm2 .ach'), '.achn');
  const g =
    r && r.querySelector('.rpane:not(.out) .shop6'); /* 市場の5枚（3列×2行）が入りきらない低い画面では、カードを小さくして2行とも入れる */
  if (g) {
    g.style.removeProperty('--sw');
    if (g.getBoundingClientRect().bottom > r.getBoundingClientRect().bottom + 0.5) {
      const rowH = (r.clientHeight - 6 - 14) / 2;
      g.style.setProperty('--sw', Math.floor(Math.max(30, ((rowH - 29) * 5) / 7)) + 'px'); /* 29 ＝ 値段の行21＋間6＋ゆとり2 */
    }
  }
}
function renderRot(dir = 1) {
  /* 枠の中だけ入れ替える（押した名前にキーボードの選択が残るように）。中身は横にすべって入れ替わる（0.3秒。v2.64）：先へ進むときは右から入って左へ抜け、前の名前を押したときは逆 */
  const t = $('#lRot');
  if (!t) return;
  const ph = isPhone();
  t.querySelectorAll('[role=tab]').forEach((b, i) => b.setAttribute('aria-selected', i === rotIdx));
  t.querySelectorAll('.lk').forEach(l => {
    l.dataset.tab = HROT[rotIdx][1];
    l.textContent = HROT[rotIdx][2];
  });
  const box = t.querySelector('.rbody');
  box.querySelectorAll('.rpane.out').forEach(e => e.remove());
  const old = box.querySelector('.rpane'),
    nw = document.createElement('div');
  nw.className = 'rpane';
  nw.innerHTML = rotBody(ph);
  if (old && !RM) {
    old.classList.remove('in', 'l', 'r');
    old.classList.add('out', dir > 0 ? 'l' : 'r');
    nw.classList.add('in', dir > 0 ? 'r' : 'l');
    box.appendChild(nw);
    setTimeout(() => {
      old.remove();
      nw.classList.remove('in', 'l', 'r');
    }, 320);
  } else {
    if (old) old.remove();
    box.appendChild(nw);
  }
  trimHome();
  sawRot();
}
function renderHome(m, dock) {
  const ph = isPhone();
  if (ph) {
    m.innerHTML = `<div class="hm">${achTile(1)}${rotTile(true)}</div>`;
    dock.innerHTML = heroHTML(true);
    fillFan(dock, true);
  } else {
    m.innerHTML = `<div class="hm2"><div class="top">${achTile(3, 'ach')}${rotTile(false)}</div>${heroHTML(false)}</div>`;
    fillFan(m, false);
  }
  trimHome();
  sawRot();
}
