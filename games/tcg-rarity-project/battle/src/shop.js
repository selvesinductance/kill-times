// 市場

function buyCard(id) {
  // 買値は相場の数値そのまま。買うと価値が10くらい上がる
  if (id === JOKER) {
    if (S.bought.includes(id) || S.money < JOKER_PRICE) return;
    S.money -= JOKER_PRICE;
    S.joker++;
    S.stats.shopUse = 1;
    S.bought.push(id);
    save();
    checkAch();
    renderLobby();
    return;
  }
  if (owned(id) || S.money < S.v[id]) return;
  S.money -= S.v[id];
  addOwned(id);
  repAdd('r2', 1);
  S.stats.shopUse = 1;
  S.bought.push(id);
  applyMoves(new Map([[id, S.v[id] + BUY_UP + randInt(-2, 2)]]));
  save();
  checkAch();
  renderLobby();
}
// 封入率表（v3.31）：全部のレアリティが同じ確率なので、同じ数字が並ぶ（ネタ。7章）。新規上場で種類が増えると、全部の数字が少しだけ下がる。1,111行あるので、吹き出しを初めて出すときに作る
function oddsFill(w) {
  const l = w && w.querySelector('.odds .ls');
  if (!l || l.firstChild) return;
  const p = (100 / N).toFixed(4) + '%';
  let h = '';
  for (let i = 0; i < N; i++) h += `<div><span>${esc(nameOf(i))}</span><b>${p}</b></div>`;
  l.innerHTML = h;
}
function tipFit(w) {
  // 吹き出しが画面の左で切れないようにずらし、表の高さを、上のあき（スマホは画面の高さ）に合わせる。半端な行が見える高さ（24px×n＋12px）にして、続きがあるとわかるように
  const t = w.querySelector('.tip'),
    l = t.querySelector('.ls'),
    m = $('#lMain').getBoundingClientRect();
  t.style.setProperty('--sx', '0px');
  if (l) l.style.height = '';
  const r = t.getBoundingClientRect();
  t.style.setProperty('--sx', Math.max(0, Math.round(m.left + 8 - r.left)) + 'px');
  if (!l) return;
  const room = isPhone() ? m.height - 20 - w.offsetHeight : w.getBoundingClientRect().top - Math.max(0, m.top) - 12,
    h = Math.min(228, room - (t.offsetHeight - l.offsetHeight));
  l.style.height = Math.max(4, Math.floor((h - 12) / 24)) * 24 + 12 + 'px';
}
['pointerover', 'focusin'].forEach(k =>
  lobbyEl.addEventListener(k, e => {
    const i = e.target.closest && e.target.closest('.tipw .info');
    if (i) {
      oddsFill(i.parentNode);
      tipFit(i.parentNode);
    }
  })
);
const tipBtn = (id, label, html, dir = 'up', cls = '') =>
  `<span class="tipw ${cls}"><button class="info" aria-label="${label}" aria-controls="${id}">${svg('info', 22)}</button><div class="tip t${dir}" role="group" aria-label="${label}" id="${id}">${html}</div></span>`; // 向きのクラスは tup / tdn（値上がりの色の .up とぶつからないように。v2.51） // 説明は「i」に隠す（PCはカーソル、スマホは押す。v2.47〜2.48）
function shopHTML() {
  const ph = isPhone(),
    w = ph ? 52 : 112;
  const cards = S.shop
    .map(id => {
      if (id === JOKER) {
        const b = S.bought.includes(id),
          can = S.money >= JOKER_PRICE,
          fig = `<figure>${jokerCard(w)}</figure>`,
          info = `<span class="nm">ジョーカー</span><span class="sb">図鑑で使える</span>${ph ? '' : '<span class="hbsp" aria-hidden="true"></span>'}`,
          pr = `<b class="pr">${fmt(JOKER_PRICE)}</b>`,
          btn = b
            ? '<div class="bgt">買った</div>'
            : `<button class="btn pri" data-buy="${id}" ${can ? '' : 'disabled'}>${can ? '買う' : 'お金が足りない'}</button>`;
        return ph
          ? `<div class="shc">${fig}<div class="mid">${info}</div><div class="bb">${pr}${btn}</div></div>`
          : `<div class="shc">${fig}${info}${pr}<div class="bb">${btn}</div></div>`;
      }
      const own = owned(id),
        bought = S.bought.includes(id),
        inD = S.deck.includes(id),
        pr = S.v[id],
        can = !own && S.money >= pr;
      const btn = bought
        ? `<div class="bgt">買った</div>`
        : own
          ? `<button class="btn line" disabled>持っている</button>`
          : `<button class="btn pri" data-buy="${id}" ${can ? '' : 'disabled'}>${can ? '買う' : 'お金が足りない'}</button>`;
      const fig = `<figure class="${bought ? 'can' : ''}${bought && inD ? ' sel' : ''}" ${bought ? `role="button" tabindex="0" data-bdeck="${id}" aria-pressed="${inD}" aria-label="${esc(nameOf(id))}を編成"` : `data-card="${id}"`}><div data-cv="${id}"></div><figcaption>編成済み</figcaption></figure>`;
      const info = `<span class="nm"><b>${esc(CARDS[id][0])}</b> ${esc(nameOf(id))}</span><span class="sb"><b style="color:var(--tx)">${rankTxt(id)}</b> <b class="${deltaClass(id)}">${deltaText(id)}</b>${ph ? ` ・ ${esc(GROUPS[CARDS[id][3]])}` : ''}</span>${ph ? '' : '<span class="hbsp" aria-hidden="true"></span>'}`; // 過熱度のゲージは出さない。PCはその場所を詰めずに余白にする（v2.26）
      return ph
        ? `<div class="shc">${fig}<div class="mid">${info}</div><div class="bb"><b class="pr">${fmt(pr)}</b>${btn}</div></div>`
        : `<div class="shc">${fig}${info}<b class="pr">${fmt(pr)}</b><div class="bb">${btn}</div></div>`;
    })
    .join('');
  const anyB = S.bought.some(id => id !== JOKER);
  const five = `<section class="pn tile" aria-label="今日の5枚"><div class="tl" style="margin:0;flex-wrap:wrap"><b>今日の5枚</b><span class="sb">対戦のたびに入れ替わる ・ 買うと、そのカードの価値が10くらい上がる</span></div><div class="sh5">${cards}</div>${anyB ? `<p class="shint" style="margin:6px 0 0"><svg width="18" height="14" viewBox="0 0 30 22" aria-hidden="true"><path d="M3 19 L15 4 L27 19" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>買ったカードはクリックで編成</p>` : ''}</section>`;
  const lack = n => `お金が足りない（あと ${fmt(n - S.money)}）`;
  const pack = `<section class="pn tile" aria-label="パック"><div class="tl jkl" style="margin:0"><b>パック</b><span class="sb">10枚入り</span>${jkHTML()}</div>
    <div class="pkimgw"><canvas class="pkimg" data-packimg role="img" aria-label="パックの絵（銀の袋）"></canvas>${tipBtn('pkTip', 'パックについて', '<ul><li>どのカードも同じ出やすさ。</li><li>持っているカードが出たら、そのカードの価値の1割のお金と、ジョーカーのかけら1つに変わる。</li><li>かけら' + JK_N + '個でジョーカー1枚。図鑑で、持っていないカードと交換できる。</li></ul><div class="odds"><div class="h"><span>1枚あたりの封入率</span><span>' + fmt(N) + '種類</span></div><div class="ls" tabindex="0" role="region" aria-label="封入率表"></div></div>', 'up', 'pkinfo')}</div>
    <div class="pkp">${S.gpack ? `<b>${S.gpack}つ</b><span class="sb">実績でもらったパック</span>` : `<b>${fmt(PACK_PRICE)}</b><span class="sb">1枚あたり ${fmt(PACK_PRICE / 10)}</span>`}</div>
    <button class="btn pri" data-pack ${S.gpack || S.money >= PACK_PRICE ? '' : 'disabled'}>${S.gpack ? 'もらったパックを開ける' : S.money >= PACK_PRICE ? '買って開ける' : lack(PACK_PRICE)}</button></section>`; // もらったパックがあるときは、同じボタンがもらったパックを開けるボタンになる（v2.90）
  const ins = `<section class="pn tile" aria-label="インサイダー情報"><div class="tl" style="margin:0">${svg('eye', 22)}<b>インサイダー情報</b><span class="sb">関係者筋</span></div>
    <div>どちらか1つがわかる：<ul class="bl"><li>市況ニュースの真偽</li><li>次の急変の予告</li></ul></div>
    ${S.intel.length ? `<div class="intel">${S.intel.map(t => `<div class="nw ins">${svg('eye', 18)}<span>${esc(t.text)}</span></div>`).join('')}</div>` : ''}
    <div class="pkp" style="margin-top:auto">${S.insider ? `<b>${S.insider}つ</b><span class="sb">対戦のあとにもらった情報</span>` : `<b>${noInfo() ? '—' : fmt(S.insPrice)}</b><span class="sb">時価 ・ 対戦の合間に1つまで</span>`}</div>
    <button class="btn pri" data-insbuy ${noInfo() || S.insBought || (!S.insider && S.money < S.insPrice) ? 'disabled' : ''}>${noInfo() ? '<span style="display:inline-block">急変の頻度が「なし」なので、</span><span style="display:inline-block">情報がない</span>' : S.insBought ? '開けた（次は対戦のあと）' : S.insider ? 'もらったインサイダー情報を開ける' : S.money < S.insPrice ? lack(S.insPrice) : '買って開ける'}</button></section>`; // もらった情報があるときは、同じ金色のボタンがもらった情報を開けるボタンになる（パックと同じ。v3.07）
  const best = S.stats.quizBest || 0;
  const quiz = `<section class="pn tile" aria-label="相場当て"><div class="tl" style="margin:0"><b>相場当て</b><span class="sb">ミニゲーム</span></div>
    <div>2枚のうち、相場で上なのはどちらかを答える。<br>連続正解で報酬急上昇！</div>
    <div class="sb" style="margin-top:auto">いちばん長い記録 <b style="color:var(--tx);font-size:16px">${best}問</b>${best ? `（+${fmt(50 * best * (best + 1))}）` : ''}</div>
    <button class="btn pri" data-quiz>遊ぶ</button></section>`;
  return {html: five + `<div class="sh3">${pack}${ins}${quiz}</div>`, w};
}
function renderShop(m) {
  if (!S.shopSeen) {
    S.shopSeen = 1;
    S.stats.shopVisits = (S.stats.shopVisits || 0) + 1;
    save();
    achSoon();
  } // 実績：市場に通った回数は、対戦をまたいで1回と数える
  const {html, w} = shopHTML();
  m.innerHTML = html;
  m.querySelectorAll('[data-cv]').forEach(el => el.replaceWith(cardCanvas(+el.dataset.cv, false, w)));
  const pi = m.querySelector('[data-packimg]');
  if (pi) {
    packThumb(pi);
    pi.onpointermove = e => {
      const r = pi.getBoundingClientRect();
      packThumb(pi, c01((e.clientX - r.left) / r.width), c01((e.clientY - r.top) / r.height));
    };
    pi.onpointerleave = () => packThumb(pi);
  }
}
function toggleBought(id) {
  if (S.deck.includes(id)) S.deck = S.deck.filter(x => x !== id);
  else S.deck.push(id);
  save();
  checkAch();
  renderLobby();
}
