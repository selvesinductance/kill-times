// 合間の画面で使い回す部品（アイコン、行、画面の状態）

// 合間（ロビー）：ログ・相場・ホーム・デッキ・市場（＋設定）（6.14、6.15）。PCは左のナビ、スマホは上の帯と下のフッター。市場は試作では押しても反応しない
function rowHTML(id, chk) {
  const h = Math.round(heatOf(id));
  return `<div class="row${chk ? '' : ' nochk'}" data-id="${id}">${chk ? `<label><input type="checkbox" data-deck="${id}" ${S.deck.includes(id) ? 'checked' : ''} aria-label="${esc(nameOf(id))}をデッキに入れる"></label>` : ''}<span class="chip" style="background:${chipBg(CARDS[id][2])}"></span><span class="ab num">${esc(CARDS[id][0])}</span><span class="nm">${esc(nameOf(id))}<small>${esc(GROUPS[CARDS[id][3]])}</small></span><span class="rk num">${rankTxt(id)}<i class="${deltaClass(id)}">${deltaText(id)}</i></span><span class="vl num">${fmt(S.v[id])}</span><span class="ht" title="過熱度 ${h}"><b style="width:${h}%"></b></span></div>`;
}
const ICONS = {
  home: 'M4 11l8-7 8 7v9H4v-9z',
  log: 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z',
  market: 'M4 18l5-6 4 3 7-9',
  deck: 'M8 3h11v15H8zM5 7v14h11',
  shop: 'M5 8h14l-1 12H6L5 8zM9 8V6a3 3 0 0 1 6 0v2',
  settings: (() => {
    const p = [];
    for (let i = 0; i < 8; i++) {
      const t = ((i * 45 - 90) * Math.PI) / 180;
      for (const [r, d] of [
        [7.4, -15],
        [10.2, -8.5],
        [10.2, 8.5],
        [7.4, 15]
      ]) {
        const a = t + (d * Math.PI) / 180;
        p.push((12 + r * Math.cos(a)).toFixed(2) + ' ' + (12 + r * Math.sin(a)).toFixed(2));
      }
    }
    return 'M' + p.join('L') + 'ZM15.2 12a3.2 3.2 0 1 1-6.4 0 3.2 3.2 0 0 1 6.4 0z';
  })(), // 歯車は歯のある形
  puzzle: 'M4 8.5h4.2a2.6 2.6 0 1 1 4.6 0H17v4.2a2.6 2.6 0 1 1 0 4.6v4.2H4v-4.2a2.6 2.6 0 1 0 0-4.6V8.5z',
  spade:
    'M12 2.8c2.6 4 8 6.4 8 10.9a4.1 4.1 0 0 1-7 2.9c.2 1.9.9 3.3 2.3 4.4H8.7c1.4-1.1 2.1-2.5 2.3-4.4a4.1 4.1 0 0 1-7-2.9c0-4.5 5.4-6.9 8-10.9z', // ジョーカーのかけら・ジョーカー（v3.52）
  close: 'M6 6l12 12M18 6L6 18',
  plus: 'M12 5v14M5 12h14',
  minus: 'M5 12h14',
  target: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2z',
  check: 'M5 12.5l4.5 4.5L19 7.5',
  news: 'M4 5h12v14H6.5A2.5 2.5 0 0 1 4 16.5V5zM16 9h3.5v8a2 2 0 0 1-2 2H16M7 9h6M7 12h6M7 15h4',
  info: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5.5M12 7.6v.1',
  eye: 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
  up: 'M6 15l6-6 6 6'
};
const svg = (k, s = 22, w = 2) =>
  `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICONS[k]}"></path></svg>`;
const FIRE =
  '<svg class="fire" width="13" height="16" viewBox="1.6 .3 10.8 14.6" role="img" aria-label="過熱度75以上"><path d="M7 1c.5 2.8 4.5 4.6 4.5 8.6A4.5 4.5 0 0 1 2.5 9.6c0-1.8 1-3 2-3.8.2 1.4.9 2.2 1.8 2.5C6.6 6.4 6.2 3.6 7 1z" fill="#FF7043" stroke="#D84315" stroke-width="1.3" stroke-linejoin="round"/></svg>'; /* 過熱度が75以上のとき、順位の左に出す（v2.65） */
const GRIP =
  '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="9" cy="6" r="1.6"/><circle cx="15" cy="6" r="1.6"/><circle cx="9" cy="12" r="1.6"/><circle cx="15" cy="12" r="1.6"/><circle cx="9" cy="18" r="1.6"/><circle cx="15" cy="18" r="1.6"/></svg>';
const TABS = [
  ['home', 'ホーム'],
  ['log', 'ログ'],
  ['market', '相場'],
  ['deck', 'デッキ'],
  ['shop', '市場'],
  ['settings', '設定']
];
let tab = 'home',
  prevTab = 'home',
  logSub = 'rec',
  logSel = null,
  logChart = 'a',
  mkSub = 'rank',
  dkSub = 'deck';
let mkQ = '',
  mkG = -1,
  mkOwn = false,
  mkSort = 'rank',
  mkLimit = 200,
  logLimit = 200, // ログに出す対戦の数。「もっと見る」で増える（v3.60）
  dkQ = '',
  dkG = -1,
  dkSort = 'rank',
  dkF = 'all',
  dkH = 'all',
  dxQ = '',
  dxG = -1,
  dxOnly = false;
let fanShow = [];
const isPhone = () => matchMedia('(max-width: 760px)').matches;
const lobbyEl = document.getElementById('lobby');
let BACK_URL = null; // カードの裏（対戦の山札と同じ絵）。束と図鑑の「？？？」に使う
function backURL() {
  if (!BACK_URL) {
    const c = document.createElement('canvas');
    c.width = 200;
    c.height = 280;
    drawBack(c.getContext('2d'), 0.8);
    BACK_URL = c.toDataURL('image/png');
    document.documentElement.style.setProperty('--back', `url(${BACK_URL})`);
  }
  return BACK_URL;
}
// 理想の並びとの一致度：登録したカードから2つ選ぶ組のうち、上下が理想どおりの組の割合（6.5）
function agreement() {
  const L = (S.ideal || []).filter(id => !isHalt(id));
  if (L.length < 2) return null;
  order();
  let ok = 0,
    t = 0;
  for (let i = 0; i < L.length; i++) {
    const a = _rank[L[i]];
    for (let j = i + 1; j < L.length; j++) {
      t++;
      if (a < _rank[L[j]]) ok++;
    }
  }
  return ok / t;
}
const pct = a => (a == null ? '—' : Math.round(a * 100) + '%');
const dSpan = (d, unit = '') => (!d ? '' : `<b class="${d > 0 ? 'up' : 'down'}">${d > 0 ? '▲' : '▼'}${fmt(Math.abs(d))}${unit}</b>`);
const dkValue = () => S.deck.reduce((a, id) => a + S.v[id], 0);
const deckUsable = () => S.deck.filter(id => !isHalt(id)).length;
const deckBad = () => S.deck.length < 8 || S.deck.length > 100 || deckUsable() < 4; // 取引停止中のカードは山札に入らないので、残りが4枚に足りないと対戦できない（6.3、6.8）
