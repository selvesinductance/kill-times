// 実績

// 実績（チュートリアルを兼ねる → 6.5）。中身と段はユーザーの案（v2.89）。リセットしても残る。達成しただけでは報酬は入らず、ログの「受け取る」で受け取る
// 画面には、段ごとに下の並びの順で出る。id はセーブに残るので、並べ替えても変えない
// id・c 段・t タイトル・d 説明文・f 進み [今, 目標]・ok 達成の条件（ないときは 今≧目標）・tx ゲージの横の文字・sub 説明文の下に足すもの・cond ゲージのかわりに条件を出す
const st = k => S.stats[k] || 0,
  ACAT = [
    ['b', '初心者ミッション　基本編'],
    ['g', '初心者ミッション　卒業編'],
    ['n', 'ノーマル実績'],
    ['c', 'チャレンジ実績'],
    ['r', 'リピートミッション']
  ],
  ARW = {g: 10000, n: 10000, c: 100000}; // リピートミッションの報酬は、1回につきジョーカー1枚（v3.52。前は +10,000）
const once = k => () => [Math.min(1, st(k)), 1],
  unit = u => (a, b) => `${a} / ${b}${u}`,
  yen = (a, b) => `${fmt(a)} / ${fmt(b)}`,
  per = (a, b) => `${a}% / ${b}%`;
const top8Set = () => new Set(order().slice(0, 8)),
  deckTop8 = () => {
    const t = top8Set();
    return S.deck.length === 8 && S.deck.every(id => t.has(id));
  };
const deckGroups = () => new Set(S.deck.map(id => CARDS[id][3])).size;
const dexNear = () => {
  const n = new Array(BASE_G).fill(0),
    all = new Array(BASE_G).fill(0);
  for (let id = 0; id < BASE_N; id++) all[CARDS[id][3]]++;
  S.dex.forEach(id => {
    if (id < BASE_N) n[CARDS[id][3]]++;
  });
  let b = 0;
  for (let g = 1; g < BASE_G; g++) if (n[g] / all[g] > n[b] / all[b]) b = g;
  return {g: b, n: n[b], all: all[b]};
}; /* 図鑑でいちばん埋まっている系統 */
const achChk = L =>
  `<div class="sb achc">${L.map(([c, t]) => `<span class="${c}">${svg(c === 'ok' ? 'check' : c === 'ng' ? 'close' : 'target', 16, c === 'no' ? 2 : 3)}${esc(t)}</span>`).join('')}</div>`;
const ACH = [
  {id: 'b1', c: 'b', t: 'とりあえず対戦をしよう', d: 'カードゲームのルールを理解しよう', f: once('matches')},
  {id: 'b2', c: 'b', t: '「ログ」から実績の報酬を受け取ろう', d: '実績をヒントにゲームを進めよう', f: once('claims')},
  {id: 'b3', c: 'b', t: '「デッキ」からデッキを組み替えよう', d: '新しく獲得したカードも混ぜて、理想のデッキを作ろう', f: once('deckEdit')},
  {
    id: 'b4',
    c: 'b',
    t: '「市場」で所持金を消費するか、獲得しよう',
    d: '手持ちのカードを増やす方法は「対戦」の他に「買い物」もある',
    f: once('shopUse')
  },
  {
    id: 'g1',
    c: 'g',
    t: '2連勝する',
    d: '対戦に勝つとデッキが強くなることを理解する',
    f: () => [st('streak'), 2],
    ok: () => st('maxStreak') >= 2
  },
  {
    id: 'g2',
    c: 'g',
    t: '「ホーム」で「速報」「デッキの値動き」「市場の5枚」を全て確認する',
    d: 'レアリティの強さの変化を分析する癖をつける',
    f: () => [[0, 1, 2].filter(i => (st('rot') >> i) & 1).length, 3],
    sub: () => achChk(HROT.map(([t], i) => [(st('rot') >> i) & 1 ? 'ok' : 'no', t]))
  },
  {id: 'g3', c: 'g', t: '「デッキ」から図鑑に到達する', d: 'レアリティは全部で1111種類であることを確認する', f: once('dex')},
  {
    id: 'g4',
    c: 'g',
    t: '「相場」でどれか一つのカードをクリック/タップして詳細を見る',
    d: '例えば、1番強いレアリティは何かを確認する',
    f: once('mkCard')
  },
  {
    id: 'g5',
    c: 'g',
    t: '「相場」から理想の並び順を2枚以上登録する',
    d: 'このゲームの目標は「理想の強さの順にすること」',
    f: () => [S.ideal.length, 2],
    tx: unit('枚')
  },
  {id: 'g6', c: 'g', t: '「市場」でパックを開ける', d: 'カードを直接買うより安く手に入れる', f: once('packs')},
  {id: 'g7', c: 'g', t: '「市場」でインサイダー情報を開ける', d: '高精度な予測を獲得して備える', f: once('insOpen')},
  {
    id: 'g8',
    c: 'g',
    t: '「市場」でミニゲームを遊ぶ',
    d: '対戦以外のお金を稼ぐ方法を知る',
    f: () => [Math.min(1, st('quizPlays') || st('quizBest')), 1]
  },
  {id: 'g9', c: 'g', t: '「市場」に5回通う', d: '市場に並ぶカードの品揃えは毎回変わる', f: () => [st('shopVisits'), 5], tx: unit('回')},
  {
    id: 'g10',
    c: 'g',
    t: '自分のデッキの中のカードがバブル崩壊する',
    d: 'デッキに入れたまま勝ち続けると急に弱くなるリスクがある',
    f: once('deckBurst')
  },
  {
    id: 'g11',
    c: 'g',
    t: '理想の並びとの一致度が50%を超える',
    d: '自分の思い通りの世界を作る',
    f: () => [Math.round((agreement() || 0) * 100), 50],
    ok: () => (agreement() || 0) > 0.5,
    tx: per
  },
  {
    id: 'g12',
    c: 'g',
    t: '評価額が500,000を超える',
    d: 'レアリティをたくさん持つ',
    f: () => [assets(), 500000],
    ok: () => assets() > 500000,
    tx: yen
  },
  {id: 'n7', c: 'n', t: 'インサイダー情報で自分の持っているカードに言及される', f: once('insMine')},
  {id: 'n8', c: 'n', t: '過熱度が75%を超えたカードをデッキから外すことで、バブル崩壊せずに75%を下回させる', f: once('cooled')},
  {
    id: 'n13',
    c: 'n',
    t: '「図鑑」でジョーカーと未所持のカードを交換する',
    f: once('jkUse')
  } /* 「累計で1,000,000稼ぐ」（n12）と入れ替え（v3.54。ユーザーの指定） */,
  {
    id: 'n9',
    c: 'n',
    t: '1種類の系統をコンプリートする',
    f: () => {
      const x = dexNear();
      return [x.n, x.all];
    },
    sub: () => `<div class="sb">いちばん近い系統：${esc(GROUPS[dexNear().g])}</div>`
  },
  {id: 'n10', c: 'n', t: 'ミニゲームで5連続正解する', f: () => [st('quizBest'), 5], tx: (a, b) => `いちばん長い記録 ${a} / ${b}`},
  {
    id: 'n11',
    c: 'n',
    t: '10連勝する',
    f: () => [st('streak'), 10],
    ok: () => st('maxStreak') >= 10,
    tx: (a, b) => `今 ${a} / ${b}（いちばん長い記録 ${st('maxStreak')}）`
  },
  {id: 'n1', c: 'n', t: '自分の持っているカードの価値が「急騰」する', f: once('evSurge')},
  {id: 'n2', c: 'n', t: '自分の持っているカードの系統の価値が「高騰」する', f: once('evUp')},
  {id: 'n3', c: 'n', t: '自分の持っているカードの系統の価値が「暴落」する', f: once('evDown')},
  {id: 'n4', c: 'n', t: '自分の持っているカードの取引が「一時停止」する', f: once('evHalt')},
  {id: 'n5', c: 'n', t: '「新規上場」が発生する', f: once('evList')},
  {id: 'n6', c: 'n', t: '「価値の逆転」が発生する', f: once('evRev')},
  {
    id: 'c3',
    c: 'c',
    t: '1種類の系統で構成され、かつ16枚以上のデッキで対戦をした上で、3対0で勝利する',
    f: once('mono'),
    cond: () => {
      const g = deckGroups(),
        n = S.deck.length;
      return achChk([
        [g === 1 ? 'ok' : 'ng', `1種類の系統（今のデッキは${g}系統）`],
        [n >= 16 ? 'ok' : 'ng', `16枚以上（今のデッキは${n}枚）`],
        ['no', '3対0で勝利する']
      ]);
    }
  } /* 最後の条件は、達成するまで「まだ」。デッキの条件だけそろっても、全部にチェックが付いて見えないように（v3.50） */,
  {
    id: 'c4',
    c: 'c',
    t: '相場の上位8枚のみで構成されたデッキで対戦をした上で、その対戦の大引けでデッキの中のどのカードもバブル崩壊しない',
    f: once('top8ok'),
    cond: () => {
      const t = top8Set(),
        o = S.deck.filter(id => !t.has(id)).length,
        i = S.deck.length - o;
      return achChk([
        [
          deckTop8() ? 'ok' : 'ng',
          '相場の上位8枚だけ' + (o ? `（上位8枚でないカードが${o}枚）` : i < 8 ? `（上位8枚のカードがあと${8 - i}枚）` : '（今のデッキ）')
        ],
        ['no', '対戦をした上でバブル崩壊しない']
      ]);
    }
  },
  {
    id: 'c5',
    c: 'c',
    t: '理想の並び順を100枚以上登録した上で、理想との一致度が95%を超えた状態を、対戦3回のあいだ維持する',
    f: () => [st('i95'), 3],
    cond: () => {
      const n = S.ideal.length,
        g = n >= 100 ? agreement() || 0 : 0,
        k = ideal95() ? st('i95') : 0;
      return (
        achChk([[n >= 100 ? 'ok' : 'ng', `100枚以上（今は${n}枚）`]]) +
        achGauge((g / 0.95) * 100, `一致度 ${(Math.floor(g * 1000) / 10).toFixed(1)}% / 95%`) +
        achChk([1, 2, 3].map(i => [i <= k ? 'ok' : 'no', `${i}回目`]))
      );
    }
  } /* ゲージは一致度（100枚に足りないときは0%）、3つのチェックは維持した対戦（v3.03）。i95 は、対戦の始まりと終わりの両方で条件を満たしたときに1回と数え、途切れたら0に戻る（v3.02） */,
  {id: 'c7', c: 'c', t: 'ミニゲームで10連続正解する', f: () => [st('quizBest'), 10], tx: (a, b) => `いちばん長い記録 ${a} / ${b}`},
  {id: 'c1', c: 'c', t: '「シンクロ」を体験する', f: once('syncs')},
  {id: 'c2', c: 'c', t: 'パックを開けた結果、全てのカードがダブる', f: once('allDup')},
  {id: 'c6', c: 'c', t: '新進気鋭系を除く1111枚すべてのカードを獲得する', f: () => [S.dex.filter(id => id < BASE_N).length, BASE_N]},
  {id: 'c8', c: 'c', t: '所持金が1,000,000を超える', f: () => [S.money, 1000000], ok: () => S.money > 1000000, tx: yen}
];
// リピートミッション：達成するたびに最初から数える。受け取っていない間も次の回を数える
const REPS = [
  {id: 'r1', t: '10回対戦する', goal: 10, tx: unit('回')},
  {id: 'r2', t: '100枚のカードを獲得する', goal: 100, tx: unit('枚')},
  {id: 'r3', t: '1000回クリックする', goal: 1000, tx: unit('回')},
  {id: 'r4', t: '100,000稼ぐ', goal: 100000, tx: yen}
];
const ACH_BY = Object.fromEntries(ACH.map(a => [a.id, a])),
  REP_BY = Object.fromEntries(REPS.map(a => [a.id, a]));
const ideal95 = () => S.ideal.length >= 100 && (agreement() || 0) > 0.95;
const achDone = a => (a.ok ? a.ok() : (([n, g]) => n >= g)(a.f()));
function repAdd(id, n) {
  const x = S.rep[id],
    g = REP_BY[id].goal;
  x.n += n;
  while (x.n >= g) {
    x.n -= g;
    x.r++;
  }
}
function earn(n) {
  S.stats.earned = st('earned') + n;
  repAdd('r4', n);
} /* 「稼ぐ」に数えるのは、対戦と相場当てでもらったお金。実績の報酬とパックのダブりは数えない */
// 対戦が終わったときに、実績のための数を足す（finishMatch から。相場の動きと、もらったカードを手元に入れたあと）
function achMatch(winner, money, got, news) {
  const s = S.stats,
    d0 = B.deck0 || [],
    has = k => news.filter(n => n.ev === k),
    mine = k => has(k).some(n => (n.ids || []).some(owned)),
    grp = k => has(k).some(n => S.owned.some(id => CARDS[id][3] === n.g)),
    burst = new Set(has('burst').map(n => n.ids[0]));
  if (winner === 'p') {
    s.wins++;
    s.streak++;
    s.maxStreak = Math.max(s.maxStreak, s.streak);
    if (B.cScore === 0) s.shutout++;
  } else s.streak = 0;
  s.matches = st('matches') + 1;
  s.syncs += B.draws.length;
  s.got += got.length;
  s.burstHit += [...burst].filter(owned).length;
  repAdd('r1', 1);
  repAdd('r2', got.length);
  earn(money);
  if (mine('surge')) s.evSurge = 1;
  if (mine('halt')) s.evHalt = 1;
  if (grp('gUp')) s.evUp = 1;
  if (grp('gDown')) s.evDown = 1;
  if (has('list').length) s.evList = 1;
  if (has('rev').length) s.evRev = 1;
  const db = d0.some(id => burst.has(id));
  if (db) s.deckBurst = 1;
  if (B.top8 && !db) s.top8ok = 1;
  s.i95 = B.hold95 && ideal95() ? st('i95') + 1 : 0;
  if (winner === 'p' && B.pScore === 3 && B.cScore === 0 && d0.length >= 16 && new Set(d0.map(id => CARDS[id][3])).size === 1) s.mono = 1;
  // 過熱度：デッキの中で75以上になったカードを外して、崩れずに75を下回ったら達成。デッキに入れたまま冷めた（負けた）ときや、崩れたときは数えない
  const inD = new Set(d0);
  S.hotD = (S.hotD || [])
    .filter(id => {
      if (burst.has(id) || inD.has(id)) return false;
      if (heatOf(id) < 75) {
        s.cooled = 1;
        return false;
      }
      return true;
    })
    .concat(d0.filter(id => !burst.has(id) && heatOf(id) >= 75));
}
function checkAch() {
  // 達成したものを記録して知らせる。新しく達成したものがあれば true
  const nw = [];
  ACH.forEach(a => {
    if (!S.ach[a.id] && achDone(a)) {
      S.ach[a.id] = {m: S.match};
      nw.push(achT(a));
    }
  });
  REPS.forEach(a => {
    const x = S.rep[a.id];
    if (x.r > (x.nt || 0)) {
      x.nt = x.r;
      nw.push(achT(a));
    }
  });
  if (nw.length) {
    save();
    toastLater(`<b>実績</b>${nw[0]}${nw.length > 1 ? ` ほか${nw.length - 1}つ` : ''}`);
  } /* お知らせは名前だけ。「ログで報酬を受け取れる」は書かない（ナビの印でわかる。v3.03） */
  return nw.length > 0;
}
const achNext = n => ACH.filter(a => !S.ach[a.id]).slice(0, n);
const achCount = () => ACH.filter(a => S.ach[a.id]).length;
const achReadyIn = c =>
  c === 'r' ? REPS.filter(a => S.rep[a.id].r > 0).length : ACH.filter(a => a.c === c && S.ach[a.id] && !S.ach[a.id].g).length;
const achReady = () => ACAT.reduce((n, [c]) => n + achReadyIn(c), 0); // 受け取れる報酬の数
const achBadge = () => {
  const n = achReady();
  return n ? `<span class="achb" aria-label="受け取れる報酬 ${n}">${n}</span>` : '';
};
function refreshAch() {
  // 画面はそのままで、実績の印と枠だけ新しくする（ホームの切り替わりや図鑑を開いたときなど、画面を描いている途中に達成したとき）
  document.querySelectorAll('#lNav [data-tab=log], #lFoot [data-tab=log], [data-logsub=ach]').forEach(b => {
    const o = b.querySelector('.achb');
    if (o) o.remove();
    b.insertAdjacentHTML('beforeend', achBadge());
  });
  const t = $('#lAch');
  if (t && tab === 'home') {
    t.outerHTML = isPhone() ? achTile(1) : achTile(3, 'ach');
    trimFit($('#lMain .hm2 .ach'), '.achn');
  }
  if (tab === 'log' && logSub === 'ach') {
    const y = $('#lMain').scrollTop;
    $('#lMain .achs').innerHTML = achHTML();
    $('#lMain').scrollTop = y;
  }
}
let achST = 0;
function achSoon() {
  clearTimeout(achST);
  achST = setTimeout(() => {
    if (S && !B && S.phase === 'lobby' && checkAch()) refreshAch();
  }, 0);
}
function achMark(k) {
  if (S.stats[k]) return;
  S.stats[k] = 1;
  save();
  achSoon();
}
function sawRot() {
  const b = 1 << rotIdx;
  if (st('rot') & b) return;
  S.stats.rot = st('rot') | b;
  save();
  achSoon();
} // ホームの枠に出た中身（自動で切り替わったときも数える）
// クリックの数：ボタンに限らず、どこを押しても数える。書き込みは2秒に1回まで。対戦中は書かない（対戦をやめると始める前に戻るため）。終わったときにまとめて書かれる
let clickT = 0;
function clickSave() {
  clickT = 0;
  if (B || !S || S.phase !== 'lobby') return;
  const o = peek();
  if (!storeOK || (o && o.wr && o.wr !== myWr)) return; // 保存できないブラウザと、別のタブが書いていたときは書かない
  save();
}
addEventListener(
  'click',
  e => {
    if (!S || !S.rep || !e.isTrusted || e.detail === 0) return; /* キーボードで押したボタンは数えない */
    if (VS) return;
    /* 対人モードのクリックは数えない */ const x = S.rep.r3;
    repAdd('r3', 1);
    S.stats.clicks = st('clicks') + 1;
    if (!clickT) clickT = setTimeout(clickSave, 2000);
    const el = document.querySelector('[data-rep=r3] .achg');
    if (el && !x.r) el.outerHTML = achGauge(x.n / 10, REP_BY.r3.tx(x.n, 1000));
    if (x.r > (x.nt || 0)) achSoon();
  },
  true
);
addEventListener('pagehide', () => {
  if (clickT) {
    clearTimeout(clickT);
    clickSave();
  }
});
// 一覧（ログ → 実績）。段ごとのパネルを、受け取れる報酬がある段 → それ以外 → すべて受け取り済みの段、の順に並べる（同じ組の中はもとの順。v2.96）。
// 並べ直すのは画面を開いたときだけ（achOrd を空にする）。「受け取る」を押しても、その場では動かない
let achOrd = null;
const achGauge = (p, t) =>
  `<div class="achg"><span class="gauge"><i style="width:${Math.max(0, Math.min(100, p)).toFixed(1)}%"></i></span><span class="sb">${esc(t)}</span></div>`;
const NAV_IC = {ホーム: 'home', ログ: 'log', 相場: 'market', デッキ: 'deck', 市場: 'shop'};
const achT = a =>
  esc(a.t)
    .replace(/「(ホーム|ログ|相場|デッキ|市場)」/g, (_, w) => `<span class="jkt">「${svg(NAV_IC[w], 16)}${w}」</span>`)
    .replace('ジョーカー', `<span class="jkt sp">${svg('spade', 16)}ジョーカー</span>`)
    .replace('インサイダー情報', `<span class="jkt">${svg('eye', 16)}インサイダー情報</span>`); // 実績の名前。「ジョーカー」の左にスペード（v3.54）、「インサイダー情報」の左に目（v3.55）、「 」で書いた画面の名前にナビと同じアイコン（v3.57）。どれもユーザーの指定
const jkW = n => `<span class="jkw" title="ジョーカー">${svg('spade', 18)}${n}枚</span>`; // 「♠1枚」（v3.53。ユーザーの指定）
const achRt = (rw, id, t, lb = rw) =>
  `<div class="rt"><b class="achw">${rw}</b>${id ? `<button class="btn pri" data-claim="${id}" aria-label="「${esc(t)}」の報酬（${lb}）を受け取る">受け取る</button>` : ''}</div>`;
const achWhen = m => (m ? `第${m}戦後` : '最初期'); // 達成した時（v2.95）
function achRow(a) {
  const x = S.ach[a.id],
    rw = a.c === 'b' ? 'パック1つ' : '+' + fmt(ARW[a.c]),
    [n, g] = a.f(),
    tx = a.tx || unit(''),
    d = a.d ? `<div class="sb">${esc(a.d)}</div>` : '';
  if (!x)
    return `<div class="achr">${svg('target', 20)}<div style="flex:1;min-width:0"><div class="t">${achT(a)}</div>${d}${a.cond ? a.cond() : (a.sub ? a.sub() : '') + achGauge((n / g) * 100, tx(Math.min(n, g), g))}</div>${achRt(rw)}</div>`;
  const full = achGauge(100, a.cond ? '達成' : a.id === 'n11' ? '10 / 10' : a.id === 'c8' ? yen(g, g) : a.id === 'n9' ? '達成' : tx(g, g));
  return `<div class="achr done${x.g ? ' got' : ''}">${svg('check', 20, 3)}<div style="flex:1;min-width:0"><div class="t">${achT(a)}</div>${d}${full}</div>${x.g ? `<div class="rt"><span class="achw">${achWhen(x.m)}</span></div>` : achRt(rw, a.id, a.t)}</div>`;
}
function repRow(a) {
  const x = S.rep[a.id],
    t = a.tx(x.n, a.goal);
  return `<div class="achr${x.r ? ' done' : ''}" data-rep="${a.id}">${svg(x.r ? 'check' : 'target', 20, x.r ? 3 : 2)}<div style="flex:1;min-width:0"><div class="t">${achT(a)}</div>${achGauge((x.n / a.goal) * 100, x.r ? `受け取れる ${x.r}回 ・ 次の回 ${t}` : t)}</div>${x.r ? achRt(jkW(x.r), a.id, a.t, `ジョーカー${x.r}枚`) : achRt(jkW(1))}</div>`;
}
function achHTML() {
  const gotAll = c => c !== 'r' && ACH.every(a => a.c !== c || (S.ach[a.id] && S.ach[a.id].g)),
    key = c => (achReadyIn(c) ? 0 : gotAll(c) ? 2 : 1);
  if (!achOrd) achOrd = ACAT.map(([c]) => c).sort((a, b) => key(a) - key(b));
  return achOrd
    .map(c => {
      const nm = ACAT.find(x => x[0] === c)[1],
        L = ACH.filter(a => a.c === c);
      return `<section class="pn achl" aria-label="${nm}"><div class="tl" style="margin:0 4px 4px"><b>${nm}</b><span class="sb">${c === 'r' ? '達成するたびに、また最初から数える' : `${L.filter(a => S.ach[a.id]).length} / ${L.length}`}</span></div>${c === 'r' ? REPS.map(repRow).join('') : L.map(achRow).join('')}</section>`;
    })
    .join('');
}
function claimAch(id, byKey) {
  // 「受け取る」：基本編はパック1つ（市場で開ける）、ほかは所持金。リピートは、たまった回数ぶんをまとめて
  let msg;
  const rp = REP_BY[id];
  if (rp) {
    const x = S.rep[id];
    if (!x.r) return;
    const v = x.r;
    S.joker += v;
    x.r = 0;
    x.nt = 0;
    msg = `${jkW(v)} ・ 図鑑で使える`;
  } else {
    const x = S.ach[id],
      a = ACH_BY[id];
    if (!x || x.g) return;
    x.g = 1;
    if (a.c === 'b') {
      S.gpack++;
      msg = 'パック1つ ・ 市場で開けられる';
    } else {
      S.money += ARW[a.c];
      msg = `所持金 +${fmt(ARW[a.c])}`;
    }
  }
  S.stats.claims = st('claims') + 1;
  save();
  toast(`<b>受け取った</b>${msg}`);
  checkAch();
  const m = $('#lMain'),
    y = m.scrollTop;
  renderLobby();
  m.scrollTop = y;
  if (byKey) {
    const b = m.querySelector('[data-claim]');
    if (b) b.focus({preventScroll: true});
  }
}
