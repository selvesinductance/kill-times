// セーブ：始めから・読む・書く・別のタブとの合わせ方・順位の記録

function setListed(list) {
  CARDS.length = BASE_N;
  (list || []).forEach(c => CARDS.push(c));
  N = CARDS.length;
  try {
    clearTex();
  } catch (e) {}
} // 新規上場したカードを CARDS の後ろに足す（セーブを読むとき・リセットのとき）
function freshGame(money, keep) {
  // keep：リセットしても残るもの（図鑑・実績・理想の並び・設定）。お金は、設定のリセットで「所持金を残す」にしたときだけ残る（v2.75）。タイトルの「はじめから」は残さない → 6.15
  seen(peek());
  setListed([]);
  if (keep) {
    keep.dex = keep.dex.filter(id => id < BASE_N);
    keep.ideal = (keep.ideal || []).filter(id => id < BASE_N);
  } // リセットで新規上場したカードは消える（1111語に戻る）
  S = {
    v: standardValues(),
    heat: new Array(N).fill(0),
    cool: new Array(N).fill(0),
    prev: null,
    owned: [],
    deck: [],
    dex: [],
    money,
    m0: 1,
    match: 0,
    phase: 'draft',
    shop: [],
    cpu: null,
    last: null,
    draft: null,
    ...(keep || {})
  };
  touch();
  S.ownedSet = new Set();
  ensureMeta();
  rhInit();
}
const keepOf = () => ({
  dex: S.dex.slice(),
  ach: S.ach,
  ideal: (S.ideal || []).slice(),
  settings: S.settings,
  stats: S.stats,
  rep: S.rep,
  gpack: S.gpack,
  shard: S.shard,
  joker: S.joker
}); /* 実績でもらって開けていないパックも残る（v3.00） */
function ensureMeta() {
  // 古いセーブにもロビーの記録の入れ物を用意する
  S.dex = S.dex || S.owned.slice();
  S.log = S.log || [];
  S.ach = S.ach || {};
  S.ideal = S.ideal || [];
  S.combos = S.combos || [];
  delete S.wasLast;
  S.stats = Object.assign(
    {wins: 0, streak: 0, maxStreak: 0, syncs: 0, got: 0, shutout: 0, burstHit: 0, matches: S.match || 0},
    S.stats || {}
  );
  for (const k in S.ach) if (!ACH_BY[k]) delete S.ach[k]; /* 前の20個の実績（v2.89 で見送り）の記録は消す */
  S.shard = S.shard || 0;
  S.joker = S.joker || 0; /* ジョーカーのかけらと、ジョーカー（v3.52） */
  S.gpack = S.gpack || 0;
  S.rep = S.rep || {};
  REPS.forEach(x => {
    S.rep[x.id] = S.rep[x.id] || {n: 0, r: 0};
  }); /* gpack：実績でもらったパック。rep：n 今の回の数え、r 受け取れる回数、nt お知らせした回数 */
  S.hotD = S.hotD || S.deck.filter(id => heatOf(id) >= 75); /* デッキの中で過熱度が75以上になったカード（外して冷ます実績のため） */
  S.settings = Object.assign({theme: 'light', freq: 'ふつう', fold: true}, S.settings || {});
  if (!S.settings.fold2) {
    S.settings.fold = true;
    S.settings.fold2 = 1;
  } /* ホームの考え直し（v2.63）：スマホのデッキの絵はしまった状態が最初 */
  if (!S.m0) {
    S.m0 = 1;
    S.money = Math.max(START_MONEY, S.money - 1000000);
  } // 試作のあいだ足していた 1,000,000 を、前のセーブから1回だけ引く。最初の額より少なくはしない（v3.57）
  (S.mnews || []).forEach(n => {
    if (!n.src) n.src = pick(newsSrcs());
  }); // 古いセーブの市況ニュースにも出どころ
  S.halt = S.halt || {};
  S.rev = S.rev || 0;
  S.ipo = S.ipo || {};
  S.listed = S.listed || []; // 一時停止・価値観の逆転・新規上場（6.8）
  delete S.hush;
  S.bought = S.bought || [];
  S.intel = S.intel || [];
  S.insider = S.insider || 0;
  if (S.insPrice == null || S.insPrice > INS_MAX) S.insPrice = insRoll();
  if (S.intel.length) S.insBought = true; // 前のセーブの値段（3000〜8000）は、いまの範囲で決め直す（v3.06）
  if (!S.next) {
    S.next = rollNext();
    S.mnews = makeNews(S.next);
  }
  S.mnews = S.mnews || [];
  if (!S.gotAt) {
    S.gotAt = {};
    S.log.forEach(e =>
      (e.got || []).forEach(id => {
        if (!(id in S.gotAt)) S.gotAt[id] = e.n;
      })
    );
  } // いつ手に入れたか（v3.26）。前のセーブは、対戦でもらったカードだけログからわかる
  themeSet();
}
function themeSet() {
  document.body.classList.toggle('dk', S.settings.theme === 'dark');
} // 窓や対戦の終わりの画面の色（v3.22）。合間の画面は #lobby.dark
/* セーブ。書くたびに印（wr）を変える。別のタブ（同じゲームをもう1つ開いたとき）が書いたら、こちらは合間の画面にいるときだけ読み直す。
   古いまま開きっぱなしのタブが、新しいセーブを上書きしないようにするため（v2.87） */
let myWr = '',
  mySg = '',
  mySet = '',
  syncPending = false,
  settling = false,
  saveNG = false;
const peek = (key = SAVE_KEY) => {
  try {
    return JSON.parse(localStorage.getItem(key) || 'null');
  } catch (e) {
    return null;
  }
};
const sgOf = o =>
  JSON.stringify([
    o.phase,
    o.match,
    o.money,
    (o.owned || []).length,
    o.deck,
    o.ideal,
    o.gpack,
    o.shard,
    o.joker,
    o.intel,
    o.combos,
    o.rhId,
    !!o.fin
  ]); // 「先に進んだか」を見分けるための中身。設定やクリックの数だけの違いは入れない
const seen = o => {
  myWr = (o && o.wr) || '';
  mySg = o ? sgOf(o) : '';
  mySet = o ? JSON.stringify(o.settings) : '';
}; // いまのセーブを見た、という印
const storeOK = (() => {
  try {
    localStorage.setItem(SAVE_KEY + '-t', '1');
    localStorage.removeItem(SAVE_KEY + '-t');
    return true;
  } catch (e) {
    return false;
  }
})(); // ブラウザの設定などで、保存そのものができないとき false
function save() {
  if (S.phase === 'vs' || settling) return; // 対人モードの中身はセーブしない（v3.42）。大引けの計算の途中も書かない（v3.46）
  const c = peek();
  if (c && c.wr && c.wr !== myWr) {
    // 別のタブが書いていた
    if (sgOf(c) !== mySg) {
      syncPending = true;
      return;
    } // 先に進んでいたら、上書きしない（v3.46）。合間の画面に戻ったときに、そちらに合わせる
    if (JSON.stringify(S.settings) === mySet) S.settings = c.settings; // 設定だけ変わっていたら、それをもらう
  }
  const o = {...S};
  delete o.ownedSet;
  o.wr = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const put = () => {
    localStorage.setItem(SAVE_KEY, JSON.stringify(o));
    seen(o);
    syncPending = false;
    hasSave = true;
  }; // 書けたときだけ「見た」ことにする（書けなかったのに印を進めると、古いセーブに戻ってしまう）
  let ok = true;
  try {
    put();
  } catch (e) {
    try {
      localStorage.removeItem(RH_KEY);
      put();
      rhThin();
      rhSave();
    } catch (e2) {
      ok = false;
    }
  } // 入りきらないときは、順位の記録を間引いて場所をあける
  if (!ok && !saveNG) setTimeout(() => toastLater('セーブできませんでした。閉じると、ここまでの内容は消えます'), 60);
  saveNG = !ok; /* 実績のお知らせに入れ替えられないように、少しあとで並ぶ */
}
/* 順位の記録（v3.26）：対戦のたびに、全部のカードの順位を1つ足す。大きいので、セーブとは別に置く（書くのは対戦のあとだけ）。
   m：第何戦のあとか（0は最初期）。r：1回ぶんの順位。カード1枚を1文字にする（RH0＋順位。取引停止中は0）。
   v：価値観の逆転の間だった回。上下さかさまの順位でグラフがつぶれるので、線には入れない。
   1,000回ぶんを超えたら、古い半分を1つおきに減らす（横の位置は m で決めるので、グラフの形はほぼ同じ）。リセットすると S.rhId が変わり、新しく始まる */
const RH_KEY = SAVE_KEY + '-rank',
  RH_MAX = 1000,
  RH0 = 256;
let RH = {id: '', m: [], r: [], v: []};
function rhThin() {
  const k = RH.m.length >> 1,
    ok = (_, i) => i >= k || i % 2 === 0;
  RH.m = RH.m.filter(ok);
  RH.r = RH.r.filter(ok);
}
function rhPush(n, prev) {
  let s = '';
  for (let i = 0; i < N; i++) s += String.fromCharCode(RH0 + (prev ? prev[i] || 0 : isHalt(i) ? 0 : rankOf(i)));
  RH.m.push(n);
  RH.r.push(s);
  if (!prev && S.rev) RH.v.push(n);
  if (RH.m.length > RH_MAX) rhThin();
}
function rhSave() {
  for (let t = 0; t < 4; t++)
    try {
      localStorage.setItem(RH_KEY, JSON.stringify(RH));
      return;
    } catch (e) {
      rhThin();
    }
}
function rhInit() {
  // セーブを読んだとき・始めからのとき
  S.rhId = S.rhId || Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const o = peek(RH_KEY);
  RH = o && o.id === S.rhId && Array.isArray(o.m) && Array.isArray(o.r) && o.m.length === o.r.length ? o : {id: S.rhId, m: [], r: []};
  RH.v = (RH.v || []).filter(n => n <= S.match);
  while (RH.m.length && RH.m[RH.m.length - 1] > S.match) {
    RH.m.pop();
    RH.r.pop();
  }
  if (RH.m.length && RH.m[RH.m.length - 1] === S.match) return;
  if (!RH.m.length && S.match > 0 && S.prev) rhPush(S.match - 1, S.prev); /* 前から遊んでいるセーブは、1つ前の順位だけわかる */
  rhPush(S.match);
  rhSave();
}
const syncIdle = () =>
  !B &&
  S &&
  S.phase === 'lobby' &&
  !lobbyEl.classList.contains('hide') &&
  $('#modal').classList.contains('hide') &&
  $('#pack').classList.contains('hide') &&
  $('#quiz').classList.contains('hide');
function syncFromOther() {
  const o = peek(),
    wr = o && o.wr;
  if (!wr || wr === myWr) return;
  if (!VS && !B && !$('#title').classList.contains('hide')) {
    if (load()) {
      hasSave = true;
      titleBtns();
    }
    return;
  } // タイトルを開いたままなら、「つづきから」を新しい内容にする（v3.46）
  if (!syncIdle()) {
    syncPending = true;
    if (B && !B.ending && !B.stale && sgOf(o) !== mySg) {
      B.stale = true;
      setPause(true);
    }
    return;
  }
  const sg = () =>
      JSON.stringify([S.match, S.money, S.owned.length, S.deck, S.ideal, S.settings, S.ach, S.gpack, S.shard, S.joker, S.intel, S.combos]),
    b = sg();
  if (load()) {
    myWr = wr;
    syncPending = false;
    if (S.phase === 'draft') {
      lobbyEl.classList.add('hide');
      hasSave = true;
      showTitle();
      return;
    }
    if (sg() === b) return;
    renderLobby();
    toast('別のタブで遊んだ内容に合わせました');
  } /* 別のタブでリセットされたら、タイトルに戻る（v3.02） */ /* クリックの数だけが増えたときは、何も出さない（v3.00） */
}
addEventListener('storage', e => {
  if (e.key === SAVE_KEY && ready) syncFromOther();
});
addEventListener('focus', () => {
  if (ready) syncFromOther();
});
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && ready) syncFromOther();
});
const goodSave = o => !!o && Array.isArray(o.v) && o.v.length === BASE_N + (o.listed || []).length; // 読めるセーブか
function load() {
  try {
    const o = peek();
    if (goodSave(o)) {
      seen(o);
      setListed(o.listed);
      S = o;
      S.ownedSet = new Set(S.owned);
      touch();
      ensureMeta();
      rhInit();
      return true;
    }
  } catch (e) {}
  return false;
}
