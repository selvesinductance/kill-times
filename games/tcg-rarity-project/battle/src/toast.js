// お知らせと、市場の吹き出し

// お知らせ。toast はすぐ出す（前のものと入れ替える）。toastLater は、出ているものが消えてから順に出す
let toastT = 0,
  toastQ = [],
  toastHold = false;
function toast(html) {
  if (toastHold) {
    toastQ.push(html);
    return;
  }
  const t = $('#lToast');
  t.innerHTML = html;
  t.classList.add('on');
  clearTimeout(toastT);
  toastT = setTimeout(() => {
    t.classList.remove('on');
    toastT = toastQ.length ? setTimeout(() => toast(toastQ.shift()), 300) : 0;
  }, 3200);
}
// 市場の吹き出し（v3.10）：対戦が終わってロビーに戻ると、市場のナビから出る。何か操作をしたらフェードアウト。「しばらく表示しない」で、次にゲームを開くまで出さない（v3.11。セーブには残さない）
let stockT = 0,
  stockAt = 0,
  stockHush = false;
const stockOn = () => $('#lStock').classList.contains('on');
function stockShow() {
  clearTimeout(stockT);
  if (stockHush) return;
  stockT = setTimeout(() => {
    if (lobbyEl.classList.contains('hide') || tab !== 'home' || !$('#modal').classList.contains('hide')) return;
    stockPos();
    $('#lStock').classList.add('on');
    document.body.classList.add('stockOn');
    stockAt = performance.now();
  }, 500);
}
function stockHide() {
  clearTimeout(stockT);
  if (!stockOn()) return;
  stockT = setTimeout(
    () => {
      $('#lStock').classList.remove('on');
      document.body.classList.remove('stockOn');
    },
    Math.max(0, stockAt + 600 - performance.now())
  );
} // 出た瞬間の操作でも、0.6秒は見せる
function stockPos() {
  const b = $('#lStock'),
    ph = isPhone(),
    n = document.querySelector((ph ? '#lFoot' : '#lNav') + ' [data-tab="shop"]');
  if (!n) return;
  const q = n.getBoundingClientRect(),
    st = b.style;
  if (ph) {
    st.left = 'auto';
    st.top = 'auto';
    st.right = '12px';
    st.bottom = innerHeight - $('#lFoot').getBoundingClientRect().top + 7 + 'px';
    st.setProperty('--tail', innerWidth - 12 - (q.left + q.width / 2) + 'px');
  } else {
    st.right = 'auto';
    st.bottom = 'auto';
    st.left = $('#lSide').getBoundingClientRect().right + 10 + 'px';
    st.top = q.top + q.height / 2 - 22 + 'px';
  }
}
addEventListener('resize', () => {
  if (stockOn()) stockPos();
});
for (const t of ['pointerdown', 'keydown', 'wheel'])
  addEventListener(
    t,
    e => {
      if (stockOn() && !(e.target.closest && e.target.closest('#lStock'))) stockHide();
    },
    {capture: true, passive: true}
  );
$('#lStock').addEventListener('click', e => {
  if (!stockOn()) return;
  stockAt = 0;
  stockHide();
  if (e.target.closest('[data-hush]')) {
    stockHush = true;
    toast('市場のお知らせは、次にゲームを開くまで出ません');
  } else go('shop');
});
function toastLater(html) {
  if (toastT) toastQ.push(html);
  else toast(html);
}
