// 次の急変、市況ニュース、インサイダー情報、合間の始まり

// 次の大引けの急変は、合間の始めに決めておく（インサイダー情報で予告できるように）。バブル崩壊は「起きるか」だけ決め、崩れるカードは大引けのときの過熱度で選ぶ
const EV_W = [
  ['surge', 25],
  ['gUp', 25],
  ['halt', 25],
  ['gDown', 10],
  ['list', 10],
  ['rev', 5]
]; // 急変の種類の割合（合わせて100。v2.76）
function rollEvent(not) {
  for (let t = 0; t < 50; t++) {
    let r = Math.random() * 100,
      kind = EV_W[0][0];
    for (const [k, w] of EV_W) {
      if (r < w) {
        kind = k;
        break;
      }
      r -= w;
    }
    if (kind === 'rev' && S.rev) continue; // 逆転中にもう一度逆転はしない
    let ev;
    if (kind === 'surge')
      ev = {kind, ids: shuffle(orderV().slice(-60)).slice(0, randInt(3, 5))}; // 下位（価値の低いほう）の数枚
    else if (kind === 'halt') {
      const s = new Set(),
        n = randInt(3, 5);
      for (let u = 0; s.size < n && u < 500; u++) {
        const id = randInt(0, N - 1);
        if (!isHalt(id)) s.add(id);
      }
      ev = {kind, ids: [...s]};
    } // 3〜5枚、全部から同じ確率
    else if (kind === 'gUp' || kind === 'gDown') ev = {kind, g: randInt(0, BASE_G - 1)};
    else ev = {kind};
    if (!not || not.kind !== ev.kind || (ev.ids ? !ev.ids.some(i => (not.ids || []).includes(i)) : ev.g != null && not.g !== ev.g))
      return ev;
  }
  return null;
}
function rollNext() {
  const f = freqNow();
  return {burst: Math.random() < f, ev: Math.random() < f ? rollEvent() : null};
}
// 市況ニュースの出どころは10個（9章）。ニュースごとにランダム。当たりやすさはどれも同じで、雰囲気だけ。見た目は記事の引用風：「見出し」と「— 出どころ」（新聞のアイコン）（4.2、v2.50）
const newsSrcs = () => [
  'レアリティ市況通信',
  '日刊レアリティ',
  `リサーチ${N}`,
  '多すぎ速報',
  'チャンネルTCG',
  'ニュースアンコモン',
  'Zのトレンド',
  '風のうわさ',
  'AAB',
  '月刊RARE'
];
const evNews = ev => {
  const o = evNewsText(ev);
  return {text: o.text, ids: o.x != null ? [o.x] : undefined, g: ev.g};
}; // 名指ししたカード（ids）か系統（g）も持つ（カードの右上の引用のため。v2.77）
const evNewsText = ev => {
  const xi = ev.ids ? pick(ev.ids) : null,
    G = ev.g != null ? GROUPS[ev.g] : '',
    X = xi != null ? nameOf(xi) : '',
    r = t => ({text: t, x: xi});
  if (ev.kind === 'list' || ev.kind === 'rev') return {text: evNewsT(ev, G, X)};
  return r(evNewsT(ev, G, X));
};
const evNewsT = (ev, G, X) => {
  if (ev.kind === 'halt') return pick([`『${X}』に取引停止のうわさ`, `『${X}』、売買が止まるか`, `『${X}』の周りに不穏な動き`]);
  if (ev.kind === 'list') return pick(['新しいレアリティが上場間近か', '新進気鋭系に新顔のうわさ', '新規上場の申請が出ているらしい']);
  if (ev.kind === 'rev') return pick(['価値観がひっくり返るかも', '「上と下が入れ替わる」との声', '序列崩壊の予言、ふたたび']);
  return pick(
    ev.kind === 'surge'
      ? [`『${X}』に大口の買いか`, `『${X}』周辺に買い注文が集中`, `『${X}』、急騰の気配`]
      : ev.kind === 'gUp'
        ? [`${G}系に買い集中か`, `最近、${G}系が熱い`, `${G}系、高騰の気配`]
        : [`${G}系、暴落へ`, `${G}系から資金流出か`, `${G}系に売り殺到のうわさ`]
  );
};
function makeNews(nx) {
  // 市況ニュース：予兆は7割で出る。ガセも混ぜて、当たるのは7割くらいにする（6.8）
  const out = [];
  if (nx.ev && Math.random() < 0.7) out.push({...evNews(nx.ev), src: pick(newsSrcs()), fake: false});
  if (Math.random() < freqNow() * 0.3) {
    const ev = rollEvent(nx.ev);
    if (ev) out.push({...evNews(ev), src: pick(newsSrcs()), fake: true});
  }
  return shuffle(out);
}
function newInterval() {
  // 合間が新しく始まるとき（大引けのあと・ドラフトのあと）
  if (S.settings.freqNext) {
    S.settings.freq = S.settings.freqNext;
    delete S.settings.freqNext;
  }
  S.shop = newShop();
  S.cpu = makeCPU();
  S.bought = [];
  S.intel = [];
  S.insBought = false;
  S.shopSeen = 0;
  S.insPrice = insRoll(); // インサイダー情報は時価
  S.next = rollNext();
  S.mnews = makeNews(S.next);
}
const evText = ev =>
  ev.kind === 'surge'
    ? `${ev.ids.map(q).join('、')}が急騰する`
    : ev.kind === 'halt'
      ? `${ev.ids.map(q).join('、')}が取引停止になる`
      : ev.kind === 'list'
        ? '新しいレアリティが新規上場する'
        : ev.kind === 'rev'
          ? '価値観の逆転が起きる（順位が上下さかさまになる）'
          : `${GROUPS[ev.g]}系が${ev.kind === 'gUp' ? '高騰' : '暴落'}する`;
function openInsider() {
  // 中身は「市況ニュースの真偽」か「次の急変の予告」のどちらか1つ（開けるまでわからない）
  if (!S.insider || S.insBought || noInfo()) return;
  S.insider--;
  S.insBought = true; // もらった分も買った分も合わせて、1回の合間に1つだけ（v3.08）。insBought は「この合間でもう開けた」の印
  const nx = S.next,
    unk = S.mnews.filter(n => !n.checked);
  let info;
  if (unk.length && Math.random() < 0.5) {
    const n = pick(unk);
    n.checked = true;
    info = {
      kind: 'truth',
      text: `${n.src || 'レアリティ市況通信'}の「${n.text}」は${n.fake ? 'ガセ' : '本当'}`,
      ids: n.ids,
      g: n.g,
      badge: `あの記事は${n.fake ? 'ガセ' : '本当'}`
    };
  } else {
    const c = [];
    if (nx.burst) c.push('burst');
    if (nx.ev) c.push('ev');
    const fresh = c.filter(k => !nx['told_' + k]),
      k = fresh.length ? pick(fresh) : c.length ? pick(c) : null;
    if (k) nx['told_' + k] = true;
    const e = k === 'ev' ? nx.ev : null;
    info = {
      kind: 'next',
      text:
        k === 'burst'
          ? '次の大引けで、バブル崩壊が起きる（過熱度の高いカードほど危ない）'
          : k === 'ev'
            ? `次の大引けで、${evText(nx.ev)}`
            : '次の大引けでは、急変は起きない'
    };
    if (e && (e.ids || e.g != null))
      Object.assign(info, {
        ids: e.ids,
        g: e.g,
        badge: {surge: '次は急騰', halt: '次は取引停止', gUp: '次は高騰', gDown: '次は暴落'}[e.kind]
      });
  } // 名指しできる予告だけ、カードの引用にも出す
  S.intel.push(info);
  S.stats.insOpen = (S.stats.insOpen || 0) + 1;
  if ((info.ids || []).some(owned)) S.stats.insMine = 1;
  save();
  openModal(
    `<h3>${svg('eye', 26)} インサイダー情報</h3><p class="muted">関係者筋によると…（${info.kind === 'truth' ? '市況ニュースの真偽' : '次の急変の予告'}）</p><p style="font-weight:700;line-height:1.7">${esc(info.text)}</p><p class="muted">この情報は、次の対戦が終わるまでホームの速報と市場に出ています。</p><div class="acts"><button class="btn pri" id="insOk">わかった</button></div>`
  );
  $('#insOk').onclick = () => {
    closeModal();
    checkAch();
    renderLobby();
  };
}
