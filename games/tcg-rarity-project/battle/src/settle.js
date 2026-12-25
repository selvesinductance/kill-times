// 大引け：相場を動かし、結果を手元に入れる

async function settleMarket(winner) {
  settling = true;
  try {
    return await settleRun(winner);
  } finally {
    settling = false;
  }
}
async function settleRun(winner) {
  // 大引け：相場を動かす（シンクロのごほうびの順位決めもここ）
  const news = [],
    v0 = S.v.slice(),
    h0 = new Set(Object.keys(S.halt).map(Number)),
    n0 = N; // 動く前の価値（あとで、新しい向きの順位に直して「前の順位」にする）
  const raised = new Set((winner === 'p' ? S.deck : winner === 'c' ? B.cpu.deck : []).filter(id => !isHalt(id)));
  if (raised.size) {
    const m = new Map();
    raised.forEach(id => m.set(id, S.v[id] + WIN_UP));
    applyMoves(m);
  }
  const cnt = new Map();
  B.played.forEach(id => cnt.set(id, (cnt.get(id) || 0) + 1));
  const m2 = new Map();
  cnt.forEach((n, id) => m2.set(id, S.v[id] - DOWN * n));
  applyMoves(m2);
  for (const id of [...new Set(B.draws)]) {
    const pos = await askPlacement(id);
    placeAt(id, pos);
    news.push({text: `${q(id)} の順位を ${pos}位 に決めました`, kind: 'sync', ids: [id]});
  }
  for (let id = 0; id < N; id++) {
    if (isHalt(id)) continue; // 一時停止中は過熱度も止まる
    if (raised.has(id)) {
      S.heat[id] = Math.min(100, Math.max(S.heat[id], floorOf(S.v[id])) + HEAT_UP);
      S.cool[id] = 0;
    } else {
      const fl = floorOf(S.v[id]);
      S.cool[id] = Math.min(12, S.cool[id] + 1);
      S.heat[id] = Math.max(fl, S.heat[id] - 2 ** (S.cool[id] - 1));
    }
  }
  // 期間のある急変（一時停止・価値観の逆転）：対戦1回ごとに1つ減らし、0になったら終わる（6.8）
  const back = Object.keys(S.halt)
    .map(Number)
    .filter(id => --S.halt[id] <= 0);
  if (back.length) {
    back.forEach(id => delete S.halt[id]);
    touch();
    back.sort((a, b) => S.v[b] - S.v[a]).forEach(id => applyMoves(new Map([[id, S.v[id]]])));
    news.push({text: `取引再開：${back.map(q).join('、')}`, kind: 'info', ids: back});
  } // 止まった時点の価値で戻る。ぶつかったら -1
  if (S.rev && --S.rev <= 0) {
    S.rev = 0;
    touch();
    news.push({text: '価値観の逆転が終わり、順位が元の向きに戻った', kind: 'info', ids: []});
  }
  // 急変：バブル崩壊。起きるかどうかは設定「急変の頻度」で決め（ふつう＝対戦3回に1回）、起きたら過熱度が高いカードほど選ばれやすい形で3〜5枚が崩れる
  const burst = [],
    nx = S.next || rollNext(); // 起きるかどうかは合間の始めに決めてある（インサイダー情報の予告のため）
  if (nx.burst) {
    const pool = [];
    for (let id = 0; id < N; id++) {
      if (isHalt(id)) continue;
      const w = (heatOf(id) / 100) ** 4;
      if (w > 0) pool.push([id, w]);
    } // 選ばれやすさ＝（過熱度÷100）の4乗
    for (let n = Math.min(pool.length, randInt(3, 5)); n > 0; n--) {
      let r = Math.random() * pool.reduce((a, p) => a + p[1], 0),
        i = 0;
      while (i < pool.length - 1 && r > pool[i][1]) {
        r -= pool[i][1];
        i++;
      }
      burst.push(pool[i][0]);
      pool.splice(i, 1);
    }
  }
  if (burst.length) {
    const m = new Map();
    burst.forEach(id => {
      m.set(id, S.v[id] - randInt(1350, 1650));
      S.heat[id] = 0;
      S.cool[id] = 0;
    });
    applyMoves(m);
    burst.forEach(id => news.push({text: `${q(id)} がバブル崩壊`, kind: 'down', ids: [id], ev: 'burst'}));
  }
  // 急変：急騰・系統ごとの暴落／高騰（ふつう＝対戦3回に1回くらい）
  if (nx.ev) {
    // バブル崩壊とは別に、同じ頻度で抽選してある（rollNext）
    const kind = nx.ev.kind;
    if (kind === 'halt') {
      const ids = nx.ev.ids.filter(id => id < N && !isHalt(id));
      ids.forEach(id => {
        S.halt[id] = randInt(1, 5);
      });
      touch();
      if (ids.length) news.push({text: `取引停止：${ids.map(q).join('、')}`, kind: 'down', ids, ev: 'halt'});
    } // 期間は対戦1〜5回ぶん（いつ終わるかは出さない）
    else if (kind === 'list') {
      const id = listNew();
      if (id >= 0) news.push({text: `新規上場：${q(id)}（${CARDS[id][0]}・初値 ${rankTxt(id)}）`, kind: 'info', ids: [id], ev: 'list'});
    } else if (kind === 'rev') {
      S.rev = randInt(1, 5);
      touch();
      news.push({text: '価値観の逆転：順位が上下さかさまに（価値の低いカードほど上）', kind: 'info', ids: [], ev: 'rev'});
    } else if (kind === 'surge') {
      const ids = nx.ev.ids.filter(id => !isHalt(id));
      const m = new Map();
      ids.forEach(id => m.set(id, S.v[id] + randInt(1350, 1650)));
      applyMoves(m);
      news.push({text: `急騰：${ids.map(q).join('、')}`, kind: 'up', ids, ev: 'surge'});
    } else {
      const g = nx.ev.g,
        sgn = kind === 'gUp' ? 1 : -1,
        m = new Map();
      for (let id = 0; id < N; id++) if (CARDS[id][3] === g && !isHalt(id)) m.set(id, S.v[id] + sgn * randInt(900, 1100));
      applyMoves(m);
      news.push({text: `${GROUPS[g]}系が${sgn > 0 ? '高騰' : '暴落'}`, kind: sgn > 0 ? 'up' : 'down', ids: [...m.keys()], ev: kind, g});
    }
  }
  for (let id = 0; id < N; id++) S.heat[id] = Math.max(S.heat[id], floorOf(S.v[id]));
  // 前の順位：動く前の価値を、いまの向き（逆転かどうか）で並べ直したもの。向きが変わっても、上がり下がりは本当に動いた分だけ出る。止まっていたカードと新規上場は前の順位なし
  const ids0 = [];
  for (let id = 0; id < n0; id++) if (!h0.has(id)) ids0.push(id);
  ids0.sort((a, b) => (S.rev ? v0[a] - v0[b] : v0[b] - v0[a]));
  const prev = new Array(N).fill(0);
  ids0.forEach((id, i) => {
    prev[id] = i + 1;
  });
  return {news, prev};
}
function finishState(winner, money, got, news, prev, toDeck = new Set()) {
  // もらったお金とカードを手元に入れ、編成すると決めたカードはデッキに入れて、ロビーへ
  S.money += money;
  const gn = got.filter(id => !owned(id));
  got.forEach(addOwned);
  gn.forEach(id => {
    S.gotAt[id] = S.match + 1;
  });
  toDeck.forEach(id => {
    if (!S.deck.includes(id)) S.deck.push(id);
  });
  S.prev = prev;
  S.match++;
  Object.keys(S.ipo)
    .map(Number)
    .forEach(id => {
      if (prev[id] && prev[id] !== rankOf(id)) delete S.ipo[id];
    });
  /* 新規上場の「初値」は、順位が初めて動くまで */ S.idxHist = (S.idxHist || []).concat(indexValue()).slice(-60);
  S.last = {winner, money, got, news, score: [B.pScore, B.cScore], cpu: B.cpu.name, played: [...new Set(B.played)], raised: winner === 'p'};
  achMatch(winner, money, got, news); // 実績のための数
  S.log.push({
    n: S.match,
    cpu: B.cpu.name,
    icon: B.cpu.icon,
    g: B.cpu.g,
    asset: B.cpu.asset,
    winner,
    score: [B.pScore, B.cScore],
    money,
    got: got.slice(),
    rounds: B.rounds,
    lines: B.logLines,
    news: B.logNews,
    assetAfter: assets(),
    idx: indexValue()
  });
  rhPush(S.match);
  rhSave(); // ログは全部残す（リセットで消える）
  S.assetPrev = B.asset0;
  S.agreePrev = B.agree0; // 左の数字の▲▼は、この対戦の前とくらべる
  if (!noInfo() && Math.random() < 0.05) {
    S.insider = (S.insider || 0) + 1;
    S.gift = true;
  } // インサイダー情報をたまにもらえる（5%。勝ち負けは関係ない → 6.8）
  newInterval();
  delete S.fin;
  save();
}
function finishUI() {
  cleanupBattle();
  B = null;
  $('#hud').classList.add('hide');
  const tut = tutDue('after', 1);
  toastHold = tut; // 窓が出ているあいだは、実績などのお知らせを待たせる
  showLobby('home');
  if (tut)
    tutShow('after').then(() => {
      save();
      toastHold = false;
      if (toastQ.length && !toastT) toast(toastQ.shift());
      stockShow();
    });
  else stockShow(); // 市場の吹き出し（途中でやめた対戦では出ない）。最初の対戦のあとは、説明の窓を閉じてから
}
function askPlacement(id) {
  return new Promise(res => {
    const total = order().length,
      cur = rankOf(id);
    openModal(`<div class="place"><h3>${VS ? '順位を決めてください' : 'シンクロのごほうび'}</h3><p class="muted" style="word-break:auto-phrase">${VS ? `2人が同時に出した${esc(q(id))}の順位を、2人で相談して決めてください<span style="white-space:nowrap">（1位〜${fmt(total)}位）。</span>` : `${esc(q(id))} の順位を、好きな位置に決めてください（1位〜${fmt(total)}位）。ここで決めた位置は確実に残ります。`}</p>
      <div class="pos"><label>順位 <input id="pNum" type="number" min="1" max="${total}" value="${cur}" inputmode="numeric"></label><span class="muted">いまは ${fmt(cur)}位</span></div>
      <input id="pRange" type="range" min="1" max="${total}" value="${cur}" aria-label="順位">
      <div class="q"><button data-p="1">1位</button><button data-p="${Math.round(total / 2)}">真ん中</button><button data-p="${total}">最下位</button><button data-p="${cur}">今のまま</button></div>
      <div class="nb" id="pNb"></div>
      <div class="acts"><button class="btn pri" id="pOk">ここに置く</button></div></div>`);
    const num = $('#pNum'),
      rng = $('#pRange');
    const upd = v => {
      v = Math.max(1, Math.min(total, Math.round(+v || 1)));
      num.value = rng.value = v;
      const others = order().filter(x => x !== id);
      const a = others[v - 2],
        b = others[v - 1];
      $('#pNb').innerHTML =
        (a != null ? `<div>${v - 1}位　${esc(nameOf(a))}</div>` : '') +
        `<div class="me">${v}位　${esc(nameOf(id))}</div>` +
        (b != null ? `<div>${v + 1}位　${esc(nameOf(b))}</div>` : '');
      return v;
    };
    upd(cur);
    num.oninput = () => upd(num.value);
    rng.oninput = () => upd(rng.value);
    $('#mBox')
      .querySelectorAll('[data-p]')
      .forEach(b => (b.onclick = () => upd(b.dataset.p)));
    $('#pOk').onclick = () => {
      const v = upd(num.value);
      closeModal();
      res(v);
    };
  });
}
