// いちばん下の道具（乱数・待つ・文字の置きかえなど）と、数の決まり

const $ = s => document.querySelector(s);
const TOUCH = matchMedia('(pointer:coarse)').matches, // 指で操作する端末か
  TAP = TOUCH ? 'タップ' : 'クリック';
let N = CARDS.length; // [略称, 名前, 色, 系統番号, 段, 大きさ]。新規上場で増える（リセットで1111に戻る）
const BASE_N = N,
  BASE_G = GROUPS.length,
  NEW_G = BASE_G;
GROUPS.push('新進気鋭'); // 新規上場で作られたレアリティは、まとめて「新進気鋭系」（5.3）
const isHalt = id => !!(S && S.halt && S.halt[id]); // 一時停止中（取引停止中）：順位表の外。数値は止まったまま（6.8）
const FREQ = {なし: 0, 少なめ: 1 / 6, ふつう: 1 / 3, 多め: 1 / 2, カオス: 1}; // 設定「急変の頻度」（6.15）。設定の画面で変えると、次の対戦から
const freqNow = () => FREQ[S.settings && S.settings.freq] ?? FREQ['ふつう'];
const INS_MIN = 1000,
  INS_MAX = 3000,
  insRoll = () => randInt(INS_MIN / 100, INS_MAX / 100) * 100; // インサイダー情報の時価（v3.06。それまでは 3000〜8000）
const noInfo = () => freqNow() === 0; // 急変の頻度が「なし」のときは、情報がない：買えない・開けられない・もらえない（v3.06）
const WIN_UP = 100,
  DOWN = 20,
  BUY_UP = 10,
  PACK_PRICE = 20000,
  START_MONEY = 10000,
  HEAT_UP = 5;
const RANGE = {1: [9000, 10000], 2: [7500, 8999], 3: [6000, 7499], 4: [4500, 5999], 5: [3000, 4499], 6: [1500, 2999], 7: [0, 1499]};
const SURN = [
  '佐藤',
  '鈴木',
  '高橋',
  '田中',
  '伊藤',
  '渡辺',
  '山本',
  '中村',
  '小林',
  '加藤',
  '吉田',
  '山田',
  '佐々木',
  '山口',
  '松本',
  '井上',
  '木村',
  '林',
  '斎藤',
  '清水'
];
const SAVE_KEY = 'tcg-rarity-battle-v1';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const MOTION = RM ? 0.35 : 1;
const rand = (a, b) => a + Math.random() * (b - a);
const randInt = (a, b) => Math.floor(rand(a, b + 1));
const pick = a => a[Math.floor(Math.random() * a.length)];
const shuffle = a => {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const fmt = n => Math.round(n).toLocaleString('ja-JP');
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[c]);
const wait = ms => new Promise(r => setTimeout(r, ms));
let gameNow = 0,
  paused = false; // 一時停止しているあいだは進まない時計（ms）
const ABORT = new Error('abort'),
  aborts = new Set(); // 対戦をやめたとき、待っているものをまとめて打ち切る
function abortable(p) {
  return new Promise((res, rej) => {
    const f = () => rej(ABORT);
    aborts.add(f);
    p.then(
      v => {
        aborts.delete(f);
        res(v);
      },
      e => {
        aborts.delete(f);
        rej(e);
      }
    );
  });
}
function abortAll() {
  const a = [...aborts];
  aborts.clear();
  a.forEach(f => f());
}
addEventListener('unhandledrejection', e => {
  if (e.reason === ABORT) e.preventDefault();
});
const timers = [];
const delay = ms => abortable(new Promise(r => timers.push({at: gameNow + ms * MOTION, r}))); // 一時停止中は進まない
const nameOf = id => CARDS[id][1];
const q = id => `「${nameOf(id)}」`;
