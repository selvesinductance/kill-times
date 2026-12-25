// 合間の画面の切り替え、描き直し、ナビ

function showLobby(t) {
  tab = t || tab;
  S.phase = 'lobby';
  setCam('lobby');
  refreshBoards(false);
  backURL();
  fanShow = shuffle(S.deck.slice()).slice(0, 9); // 表に出す9枚はランダム。ロビーに戻るたびに入れ替わる
  lobbyEl.classList.remove('hide');
  lobbyEl.classList.toggle('dark', S.settings.theme === 'dark');
  for (const k in NAVI) delete NAVI[k];
  viewK = null;
  achOrd = null;
  checkAch();
  if (S.gift) {
    delete S.gift;
    save();
    toastLater('<b>インサイダー情報</b>対戦のあとにもらった。市場で開けられる');
  }
  renderLobby();
}
/* 開いていた窓やパックを閉じたあとに、別のタブの分を読み直す */
setInterval(() => {
  if (syncPending && S && syncIdle()) syncFromOther();
}, 1500);
let rstKeep = false; /* リセットで所持金を残すか（設定のチェックボックス。設定を開くたびに「残さない」に戻す。v2.75） */
function go(t) {
  if (t === 'settings' && tab !== 'settings') {
    prevTab = tab;
    rstKeep = false;
  }
  tab = t;
  logLimit = 200;
  achOrd = null;
  viewK = null;
  dkDrawn = null; // ナビで開き直したら、一覧の上から描き直す
  renderLobby();
  $('#lMain').scrollTop = 0;
}
// 描き直しても一覧のスクロールの位置を保つ（v3.15）：同じ画面・同じ絞り込みのまま描き直すとき（カードを編成する・理想の並びに足すなど）だけ。画面を移ったとき、探す・絞り込む・並べ替えたときは一覧の上から
const KEEP_Y = ['.dkc[data-drop="out"]', '.dkc[data-drop="in"]', '.idlist', '.mklist', '.lglist'];
let viewK = null;
const viewKey = () => [tab, logSub, mkSub, dkSub, mkQ, mkG, mkOwn, mkSort, dkQ, dkG, dkH, dkF, dkSort, dxQ, dxG, dxOnly].join('|');
function renderLobby() {
  const k = viewKey(),
    M = $('#lMain'),
    y = M.scrollTop,
    same = k === viewK,
    ys = same
      ? KEEP_Y.map(q => {
          const e = M.querySelector(q);
          return e ? e.scrollTop : 0;
        })
      : null,
    dk = same && y > 0 && tab === 'deck' && M.querySelector('.dkc'),
    dy = dk ? dk.getBoundingClientRect().top : 0;
  viewK = k;
  drawLobby();
  if (!same) return;
  KEEP_Y.forEach((q, i) => {
    const e = ys[i] && M.querySelector(q);
    if (e) e.scrollTop = ys[i];
  });
  M.scrollTop = y;
  if (dk) {
    const e = M.querySelector('.dkc');
    if (e) M.scrollTop = y + e.getBoundingClientRect().top - dy;
  } // 上の「あと◦枚入れてください」などが出たり消えたりしても、一覧の行は動かさない
}
function drawLobby() {
  lobbyEl.classList.toggle('dark', S.settings.theme === 'dark');
  const navBtn = ([k, l]) =>
    `<button data-tab="${k}" ${tab === k ? 'aria-current="page"' : ''}>${svg(k)}${l}${k === 'log' ? achBadge() : ''}</button>`;
  $('#lNav').innerHTML = TABS.map(navBtn).join('');
  $('#lFoot').innerHTML = ['log', 'market', 'home', 'deck', 'shop']
    .map(
      k =>
        `<button data-tab="${k}" class="${k === 'home' ? 'home' : ''}" ${tab === k ? 'aria-current="page"' : ''}>${svg(k, k === 'home' ? 26 : 22)}${TABS.find(x => x[0] === k)[1]}${k === 'log' ? achBadge() : ''}</button>`
    )
    .join('');
  moveNavInd();
  const ag = agreement(),
    dA = S.assetPrev != null ? assets() - S.assetPrev : 0,
    dG = ag != null && S.agreePrev != null ? Math.round(ag * 100) - Math.round(S.agreePrev * 100) : 0;
  $('#lStatsSide').innerHTML =
    `<div><div class="k">所持金</div><div class="v">${fmt(S.money)}</div></div><div><div class="k">評価額</div><div class="v">${fmt(assets())}<small>${dSpan(dA)}</small></div></div>
    <div><div class="k">理想との一致度</div><div class="v">${pct(ag)}<small>${dSpan(dG)}</small></div></div><div class="k">対戦 ${S.match}回</div>`;
  $('#lStatsTop').innerHTML =
    `<div style="min-width:0"><div class="sb" style="white-space:nowrap;width:max-content">評価額 ${dSpan(dA)}</div><div class="big" style="width:max-content">${fmt(assets())}</div></div><div style="text-align:right"><div class="sb" style="width:max-content;margin-left:auto">所持金</div><div class="big" style="width:max-content;margin-left:auto">${fmt(S.money)}</div></div>
    <div class="gg sb" title="理想の並びとの一致度">一致度<span class="gauge"><i style="width:${ag == null ? 0 : Math.round(ag * 100)}%"></i></span><b style="color:var(--tx)">${pct(ag)}</b></div>`;
  {
    const h = $('#lStatsTop');
    h.style.removeProperty('--bf');
    const W = i => Math.max(...[...h.children[i].children].map(e => e.offsetWidth));
    for (let f = 23; f >= 14 && h.clientWidth && W(0) + W(1) + 36 > h.clientWidth; f--) h.style.setProperty('--bf', f + 'px');
  } /* スマホの上の帯：評価額と所持金の桁が多くて入らないときは、字を少しずつ小さくする（24px → 最小14px。v3.00） */
  $('#lGear').innerHTML = svg(tab === 'settings' ? 'close' : 'settings', 28);
  $('#lGear').setAttribute('aria-label', tab === 'settings' ? '設定を閉じる' : '設定');
  const m = $('#lMain'),
    dock = $('#lDock');
  dock.innerHTML = '';
  if (tab === 'home') renderHome(m, dock);
  else if (tab === 'log') renderLog(m);
  else if (tab === 'market') renderMarket(m);
  else if (tab === 'deck') renderDeck(m);
  else if (tab === 'settings') renderSettings(m);
  else if (tab === 'shop') renderShop(m);
}
// ナビの選んでいる印（PCは明るい帯、スマホは黒い四角）は、前の場所から押した場所へすべる（0.3秒。v2.71）。ナビは描き直すので、前の位置を NAVI に覚えておいて、そこから動かす
const NAVI = {};
function moveNavInd() {
  for (const [key, host] of [
    ['pc', $('#lSide')],
    ['ph', $('#lFoot')]
  ]) {
    const btn = host.querySelector('[aria-current=page]');
    let ind = host.querySelector(':scope > .navInd');
    if (!btn || !btn.offsetWidth) {
      if (ind) ind.style.opacity = 0;
      delete NAVI[key];
      continue;
    }
    if (!ind) {
      ind = document.createElement('span');
      ind.className = 'navInd';
      ind.setAttribute('aria-hidden', 'true');
      host.prepend(ind);
    }
    const br = btn.getBoundingClientRect(),
      hr = host.getBoundingClientRect(),
      r = {
        x: br.left - hr.left - host.clientLeft + host.scrollLeft,
        y: br.top - hr.top - host.clientTop + host.scrollTop,
        w: br.width,
        h: br.height
      },
      old = NAVI[key],
      anim = !!old && old.tab !== tab && !RM;
    const put = q => {
      ind.style.transform = `translate(${q.x}px, ${q.y}px)`;
      ind.style.width = q.w + 'px';
      ind.style.height = q.h + 'px';
    };
    ind.classList.toggle(
      'onHome',
      btn.classList.contains('home')
    ); /* 'home' は #lFoot .home の形（上の余白 −22）が付いてしまうので使わない */
    ind.style.transition = 'none';
    put(anim ? old : r);
    ind.style.opacity = 1;
    if (anim) {
      ind.offsetWidth;
      ind.style.transition = '';
      put(r);
      if (key === 'ph') {
        btn.classList.add('nIn');
        const ob = host.querySelector(`[data-tab="${old.tab}"]`);
        if (ob) ob.classList.add('nOut');
      }
    }
    NAVI[key] = Object.assign(r, {tab});
  }
}
