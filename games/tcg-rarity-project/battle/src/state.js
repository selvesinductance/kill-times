// 相場の状態：順位、過熱度、価値の動かし方、新規上場

let S = null;
let _order = null,
  _rank = null,
  _orderV = null;
function order() {
  // 順位の並び。一時停止中のカードは入らない（順位は0）。価値観の逆転中は、価値の低いほうが上（6.8）
  if (!_order) {
    _orderV = [];
    for (let i = 0; i < N; i++) if (!isHalt(i)) _orderV.push(i);
    _orderV.sort((a, b) => S.v[b] - S.v[a]);
    _order = S.rev ? _orderV.slice().reverse() : _orderV;
    _rank = new Int32Array(N);
    _order.forEach((id, i) => {
      _rank[id] = i + 1;
    });
  }
  return _order;
}
const orderV = () => {
  order();
  return _orderV;
}; // 価値の高い順（逆転とは関係なく）
const rankOf = id => {
  order();
  return _rank[id];
};
const rkey = id => rankOf(id) || 1e9; // 並べ替え用（取引停止中はいちばん下）
const beats = (a, b) => (S.rev ? S.v[a] < S.v[b] : S.v[a] > S.v[b]); // 対戦で a が b に勝つか（逆転中は価値の低いほうが勝つ）
const rankArray = () => {
  order();
  return Array.from(_rank);
};
const touch = () => {
  _order = null;
};

function standardValues() {
  const v = new Array(N),
    used = new Set();
  for (const id of shuffle(Array.from({length: N}, (_, i) => i))) {
    const [lo, hi] = RANGE[CARDS[id][4]];
    let x;
    do {
      x = randInt(lo, hi);
      while (used.has(x)) x--;
    } while (x < lo);
    used.add(x);
    v[id] = x;
  }
  return v;
}
// 同じ段階で動いたカードをまとめて置く。ぶつかったら、あとから来たほうを -1（動く前に上だったほうから置く）
function applyMoves(moves) {
  if (!moves.size) return;
  const occ = new Map();
  for (let i = 0; i < N; i++) if (!moves.has(i) && !isHalt(i)) occ.set(S.v[i], i);
  const ids = [...moves.keys()].filter(id => !isHalt(id)).sort((a, b) => S.v[b] - S.v[a]);
  for (const id of ids) {
    let v = Math.round(moves.get(id));
    while (occ.has(v)) v--;
    occ.set(v, id);
    S.v[id] = v;
  }
  touch();
}
// 新規上場（6.8）：本体に接頭辞・接尾辞をランダムに1〜3個（同じパーツは重ねない）。段はパーツの段の平均（.5 はありふれた側へ）。
// 略称はパーツの英語のつづりの頭文字（記号はそのまま、漢字はローマ字の頭文字）。ぶつかったら末尾に数字。色は完全にランダム（v1.65、v1.66）
const PARTS = {
  pre: {
    スーパー: [3, 'S'],
    ウルトラ: [2, 'U'],
    ハイパー: [3, 'H'],
    メガ: [6, 'M'],
    ギガ: [6, 'G'],
    テラ: [5, 'T'],
    ペタ: [4, 'P'],
    エクサ: [3, 'E'],
    ゼタ: [3, 'Z'],
    ヨタ: [2, 'Y'],
    ロナ: [1, 'R'],
    クエタ: [1, 'Q'],
    ネオ: [5, 'N'],
    ニュー: [6, 'N'],
    トゥルー: [4, 'T'],
    リアル: [5, 'R'],
    ファイナル: [3, 'F'],
    アルティメット: [2, 'U'],
    プレミアム: [3, 'P'],
    スペシャル: [4, 'S'],
    エクストラ: [4, 'E'],
    ゴッド: [1, 'G'],
    キング: [2, 'K'],
    クイーン: [2, 'Q'],
    ロイヤル: [4, 'R'],
    マスター: [2, 'M'],
    グランド: [4, 'G'],
    ハイ: [4, 'H'],
    オーバー: [2, 'O'],
    マキシマム: [4, 'M'],
    エクストリーム: [3, 'E'],
    ダブル: [4, 'D'],
    トリプル: [3, 'T'],
    パーフェクト: [5, 'P'],
    ミラクル: [3, 'M'],
    ブラック: [6, 'B'],
    ホワイト: [6, 'W'],
    ダーク: [5, 'D'],
    シャイニー: [4, 'S'],
    ゴールデン: [4, 'G']
  },
  body: {
    コモン: [6, 'C'],
    アンコモン: [5, 'U'],
    レア: [4, 'R'],
    シークレット: [2, 'S'],
    ノーマル: [6, 'N'],
    パラレル: [3, 'P'],
    ホロ: [3, 'H'],
    レジェンド: [1, 'L'],
    エピック: [2, 'E'],
    ミシック: [2, 'M']
  },
  suf: {
    '＋': [6, '+'],
    '＋＋': [5, '++'],
    EX: [5, 'E'],
    DX: [5, 'D'],
    MAX: [4, 'M'],
    Z: [3, 'Z'],
    Ω: [2, 'Ω'],
    '∞': [1, '∞'],
    Alt: [4, 'A'],
    Prime: [3, 'P'],
    Zero: [3, 'Z'],
    'Mk-II': [3, 'M'],
    'Ver.2': [5, 'V'],
    '（改）': [4, 'K'],
    '（真）': [3, 'S'],
    '（極）': [2, 'K'],
    '（覚醒）': [2, 'K'],
    '2nd': [5, '2'],
    II: [6, 'I'],
    III: [5, 'I']
  }
};
function listNew() {
  // 1枚を新規上場させて、その id を返す
  const names = new Set(CARDS.map(c => c[1])),
    abbrs = new Set(CARDS.map(c => c[0]));
  for (let t = 0; t < 300; t++) {
    const k = randInt(1, 3),
      pre = shuffle(Object.keys(PARTS.pre)),
      suf = shuffle(Object.keys(PARTS.suf)),
      P = [],
      X = [];
    for (let i = 0; i < k; i++) Math.random() < 0.5 ? P.push(pre[P.length]) : X.push(suf[X.length]);
    const body = pick(Object.keys(PARTS.body)),
      name = P.join('') + body + X.join('');
    if (names.has(name)) continue; // すでにあるレアリティと同じ名前なら作り直す
    let ab = P.map(x => PARTS.pre[x][1]).join('') + PARTS.body[body][1] + X.map(x => PARTS.suf[x][1]).join('');
    if (abbrs.has(ab)) {
      let n = 2;
      while (abbrs.has(ab + n)) n++;
      ab += n;
    }
    const ts = [...P.map(x => PARTS.pre[x][0]), PARTS.body[body][0], ...X.map(x => PARTS.suf[x][0])],
      tier = Math.floor(ts.reduce((a, b) => a + b, 0) / ts.length + 0.5);
    const card = [ab, name, '#' + randInt(0, 0xffffff).toString(16).padStart(6, '0'), NEW_G, tier, 1],
      id = N;
    CARDS.push(card);
    N = CARDS.length;
    S.listed.push(card);
    S.v.push(0);
    S.heat.push(0);
    S.cool.push(0);
    S.ipo[id] = 1;
    const [lo, hi] = RANGE[tier];
    S.v[id] = -1;
    touch();
    applyMoves(new Map([[id, randInt(lo, hi)]])); // 段の範囲の中でランダム。ぶつかったら -1
    return id;
  }
  return -1;
}
// 引き分けのごほうび：pos 位に置く。間に空きがなければ下のカードを押し出す
function placeAt(id, pos) {
  // pos は画面の順位（逆転中はさかさまの順位）。価値の高い順に直して置く
  const others = orderV().filter(x => x !== id);
  pos = Math.max(1, Math.min(others.length + 1, pos));
  if (S.rev) pos = others.length + 2 - pos;
  const above = pos > 1 ? S.v[others[pos - 2]] : null;
  const below = pos <= others.length ? S.v[others[pos - 1]] : null;
  if (above === null) S.v[id] = below + 50;
  else if (below === null) S.v[id] = above - 50;
  else if (above - below > 1) S.v[id] = Math.floor((above + below) / 2);
  else {
    S.v[id] = below;
    const occ = new Map();
    for (let i = 0; i < N; i++) if (i !== id && !isHalt(i)) occ.set(S.v[i], i);
    let cur = others[pos - 1],
      v = below;
    for (;;) {
      v -= 1;
      const nxt = occ.get(v);
      S.v[cur] = v;
      occ.set(v, cur);
      if (nxt === undefined) break;
      cur = nxt;
    }
  }
  touch();
}
const floorOf = v => Math.max(0, Math.min(50, ((v - 5000) / 5000) * 50));
const heatOf = id => Math.max(S.heat[id], floorOf(S.v[id]));
function restN(id) {
  let h = heatOf(id),
    n = 0;
  const c = S.cool[id],
    fl = floorOf(S.v[id]);
  while (h >= 75 && n < 30) {
    n++;
    h = Math.max(fl, h - 2 ** (c + n - 1));
  }
  return n;
}
const deltaOf = id => (S.prev && S.prev[id] && !isHalt(id) && !(S.ipo && S.ipo[id]) ? S.prev[id] - rankOf(id) : 0);
function deltaText(id, plain) {
  if (isHalt(id)) return plain ? '取引停止中' : '';
  if (S.ipo && S.ipo[id]) return '初値';
  const d = deltaOf(id);
  if (d > 0) return (plain ? '+' : '▲') + d;
  if (d < 0) return (plain ? '-' : '▼') + -d;
  return plain ? '±0' : '—';
}
const deltaClass = id => {
  const d = deltaOf(id);
  return d > 0 ? 'up' : d < 0 ? 'down' : 'flat';
};
function heatTitle(id) {
  const h = Math.round(heatOf(id)),
    f = Math.round(floorOf(S.v[id]));
  let s = `過熱度：${h} / 100 (最低：${f})`;
  if (h >= 75)
    s += `\n過熱度が高いので、バブル崩壊が起きやすくなっています。\n下げるには、しばらくデッキから外して休ませましょう(${restN(id)}回休ませると75を下回る)。`;
  return s;
}
const stripTitle = id =>
  isHalt(id)
    ? `カードの価値：${fmt(S.v[id])}\n順位：順位表の外（取引停止中）`
    : `カードの価値：${fmt(S.v[id])}\n順位：${rankOf(id)}位 (${deltaText(id, true)})`;
const rankTxt = id => (isHalt(id) ? '取引停止中' : fmt(rankOf(id)) + '位');
const owned = id => S.ownedSet.has(id);
const assets = () => S.owned.reduce((a, id) => a + S.v[id], 0);
