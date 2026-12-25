// 相場：順位表と理想の並び

/* 自前のプルダウン（v2.87）：ブラウザのプルダウン（select）は、claude.ai の中だと開いてもすぐ閉じることがあるので使わない。
   ボタンを押すと下（入らなければ上）に一覧が開き、選ぶと DD_ON[id] が呼ばれる。外を押す・Esc で閉じる。↑↓で選べる */
const DD_ON = {},
  SORTS = [
    ['rank', '順位の高い順'],
    ['low', '順位の低い順'],
    ['move', '値動きの大きい順'],
    ['heat', '過熱度の高い順']
  ];
const lowKey = id => (rankOf(id) ? -rankOf(id) : 1e9); // 順位の低い順。取引停止中（順位なし）は、高い順と同じくいちばん下
const isHot = id => Math.round(heatOf(id)) >= 75; // 過熱度75%以上：ゲージが赤くなるのと同じ境目
const DD_ICON =
  '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const groupList = (all = 'すべての系統') => [[-1, all], ...GROUPS.map((g, i) => [i, g])];
function dd(id, label, opts, cur) {
  const c = opts.find(o => String(o[0]) === String(cur)) || opts[0];
  return `<div class="dd" id="${id}"><button type="button" class="ddb" aria-haspopup="listbox" aria-expanded="false" aria-label="${esc(label)}：${esc(c[1])}"><span>${esc(c[1])}</span>${DD_ICON}</button><div class="ddl" role="listbox" aria-label="${esc(label)}" hidden>${opts.map(o => `<button type="button" role="option" tabindex="-1" data-ddv="${esc(String(o[0]))}" aria-selected="${String(o[0]) === String(c[0])}">${esc(o[1])}</button>`).join('')}</div></div>`;
}
function ddClose(keep) {
  document.querySelectorAll('.dd.open').forEach(d => {
    if (d === keep) return;
    d.classList.remove('open', 'up');
    d.querySelector('.ddl').hidden = true;
    d.querySelector('.ddb').setAttribute('aria-expanded', 'false');
  });
}
function ddOpen(d) {
  ddClose(d);
  const l = d.querySelector('.ddl'),
    b = d.querySelector('.ddb');
  d.classList.add('open');
  l.hidden = false;
  b.setAttribute('aria-expanded', 'true');
  const r = b.getBoundingClientRect(),
    below = innerHeight - r.bottom,
    need = Math.min(l.scrollHeight, 360) + 12;
  d.classList.toggle('up', below < need && r.top > below);
  d.classList.remove('rt');
  if (l.getBoundingClientRect().right > innerWidth - 8) d.classList.add('rt');
  const sel = l.querySelector('[aria-selected=true]') || l.firstElementChild;
  if (sel) {
    sel.focus({preventScroll: true});
    sel.scrollIntoView({block: 'nearest'});
  }
}
function ddPick(o) {
  const d = o.closest('.dd'),
    f = DD_ON[d.id],
    b = d.querySelector('.ddb');
  d.querySelectorAll('[data-ddv]').forEach(x => x.setAttribute('aria-selected', String(x === o)));
  b.querySelector('span').textContent = o.textContent;
  b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/：.*$/, '：' + o.textContent));
  ddClose();
  b.focus({preventScroll: true});
  if (f) f(o.dataset.ddv);
} /* 一覧だけ描き直す画面でも、ボタンの文字を選んだものにする */
document.addEventListener(
  'pointerdown',
  e => {
    if (!e.target.closest('.dd.open')) ddClose();
  },
  true
);
document.addEventListener(
  'keydown',
  e => {
    const d = e.target.closest && e.target.closest('.dd');
    if (!d) return;
    if (e.key === 'Escape' && d.classList.contains('open')) {
      e.preventDefault();
      e.stopPropagation();
      ddClose();
      d.querySelector('.ddb').focus();
      return;
    }
    const os = [...d.querySelectorAll('[data-ddv]')],
      i = os.indexOf(e.target);
    if (e.target.classList.contains('ddb') && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
      e.preventDefault();
      ddOpen(d);
      return;
    }
    if (i < 0) return;
    const to = {ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: os.length - 1}[e.key];
    if (to != null) {
      e.preventDefault();
      const t = os[Math.max(0, Math.min(os.length - 1, to))];
      t.focus();
      t.scrollIntoView({block: 'nearest'});
    } else if (e.key === 'Tab') ddClose();
  },
  true
);
function mkRows() {
  const qq = mkQ.trim().toLowerCase(),
    ids = order().filter(
      id =>
        (!mkOwn || owned(id)) &&
        (mkG < 0 || CARDS[id][3] === mkG) &&
        (!qq || nameOf(id).toLowerCase().includes(qq) || CARDS[id][0].toLowerCase().includes(qq))
    );
  if (mkSort === 'low') ids.sort((a, b) => lowKey(a) - lowKey(b));
  else if (mkSort === 'move') ids.sort((a, b) => Math.abs(deltaOf(b)) - Math.abs(deltaOf(a)) || rkey(a) - rkey(b));
  else if (mkSort === 'heat') ids.sort((a, b) => heatOf(b) - heatOf(a) || rkey(a) - rkey(b));
  const ideal = new Set(S.ideal);
  const html = ids
    .slice(0, mkLimit)
    .map(id => {
      const o = owned(id) ? (S.deck.includes(id) ? 2 : 1) : 0,
        h = Math.round(heatOf(id)),
        dc = deltaClass(id),
        dt = deltaText(id);
      return `<div class="mrow" data-card="${id}"><i class="own own${o}" title="${o === 2 ? 'デッキに入っている' : o === 1 ? '持っている' : ''}"></i><span class="rk"><b>${rankTxt(id)}</b><b class="${dc}">${dt}</b></span>
      <span class="nmw"><span class="cp" style="background:${chipBg(CARDS[id][2])}"></span><span class="nm2"><span class="nm"><b class="ab">${esc(CARDS[id][0])}</b> ${esc(nameOf(id))}</span><span class="sub2">${esc(GROUPS[CARDS[id][3]])}<span class="hb" style="width:48px"><i class="${h >= 75 ? 'hot' : ''}" style="width:${h}%"></i></span></span></span></span>
      <span class="gp">${esc(GROUPS[CARDS[id][3]])}</span><b class="vl">${fmt(S.v[id])}</b><span class="hbw"><span class="hb" title="${esc(heatTitle(id))}"><i class="${h >= 75 ? 'hot' : ''}" style="width:${h}%"></i></span></span>
      <button class="sqb" data-iadd="${id}" ${ideal.has(id) ? 'disabled aria-label="理想の並びに入っている"' : 'aria-label="理想の並びに入れる"'}>${svg(ideal.has(id) ? 'check' : 'plus', 18, 2.5)}</button></div>`;
    })
    .join('');
  return {
    html:
      html +
      (ids.length > mkLimit
        ? `<div class="mkmore"><button class="chipb" data-mkmore>もっと見る（あと${fmt(ids.length - mkLimit)}件）</button></div>`
        : ''),
    n: ids.length
  };
}
function idealHTML() {
  const ag = agreement();
  return `<div class="tl" style="margin:0"><b>理想の並び</b><span class="sb">${S.ideal.length}種類を登録</span>${S.ideal.length ? '<button class="lk" data-iclear>全部はずす</button>' : ''}</div>
    <div class="sb" style="display:flex;align-items:center;gap:8px">一致度<span class="gauge"><i style="width:${ag == null ? 0 : Math.round(ag * 100)}%"></i></span><b style="color:var(--tx);font-size:16px">${pct(ag)}</b></div>
    <div class="sb">順位表の ＋ で入れて、左のつまみを持って並べ替える（↑↓キーでも動かせる）。</div>
    <div class="idlist" id="idList">${S.ideal.map((id, k) => `<div class="irow" data-k="${k}"><button class="gr" data-grip="${k}" aria-label="${esc(nameOf(id))}を並べ替える">${GRIP}</button><b class="n">${k + 1}</b><span class="cp" style="background:${chipBg(CARDS[id][2])}"></span><b class="ab">${esc(CARDS[id][0])}</b><span class="nm">${esc(nameOf(id))}</span><span class="now">今 ${rankTxt(id)}</span><button class="x" data-idel="${k}" aria-label="理想の並びから外す">${svg('close', 16, 2.5)}</button></div>`).join('')}</div>
    <div class="dz">${S.ideal.length ? `次に入れると${S.ideal.length + 1}番目` : '順位表の ＋ を押すと、ここに入ります'}</div>`;
}
function renderMarket(m) {
  const ph = isPhone();
  const sw = `<div class="pn seg phOnly" role="tablist" style="margin-bottom:10px"><button role="tab" data-mksub="rank" aria-selected="${mkSub === 'rank'}">相場</button><button role="tab" data-mksub="ideal" aria-selected="${mkSub === 'ideal'}">理想の並び</button></div>`;
  const tools = `<section class="pn tools" aria-label="探す"><input type="search" id="mkQ" placeholder="名前か略号で探す" value="${esc(mkQ)}" aria-label="名前か略号で探す">${dd('mkG', '系統', groupList(), mkG)}
    <button class="tg" role="switch" id="mkOwn" aria-checked="${mkOwn}">${ph ? '持っているだけ' : '持っているカードだけ'}</button>${dd('mkSort', '並べ替え', SORTS, mkSort)}</section>`;
  const r = mkRows();
  const nh = Object.keys(S.halt).length,
    note =
      (S.rev ? `<div class="pn revb"><b>逆転中</b>${REV_LINE.slice(8)}</div>` : '') +
      (nh ? `<div class="pn revb hl"><b>取引停止中 ${nh}枚</b>順位表の外にいます（デッキの画面では「取引停止中」と出ます）</div>` : '');
  const table = `<section class="pn mkt" aria-label="順位表">${note}<div class="mkh"><span class="own"></span><span class="rk">順位</span><span class="nmw">レアリティ</span><span class="gp">系統</span><span class="vl">価値</span><span class="hbw">過熱度</span><span class="sp"></span></div><div class="mklist" id="mkList">${r.html}</div>
    <div class="sb" style="display:flex;gap:14px;padding:8px;flex-wrap:wrap"><span><i class="own own2" style="display:inline-block;width:10px;height:10px;border-radius:5px"></i> デッキ</span><span><i class="own own1" style="display:inline-block;width:10px;height:10px;border-radius:5px"></i> 持っている</span><span style="margin-left:auto" id="mkInfo">${fmt(r.n)}件 ・ 上場 ${fmt(N)}銘柄</span></div></section>`;
  const ideal = `<section class="pn idl" aria-label="理想の並び" id="idPanel">${idealHTML()}</section>`;
  if (ph)
    m.innerHTML =
      sw +
      (mkSub === 'rank'
        ? `<div style="display:flex;flex-direction:column;gap:10px">${tools.replace('class="pn tools"', 'class="pn tools" style="margin:0"')}${table}</div>`
        : ideal);
  else m.innerHTML = `${tools}<div class="mk2">${table}${ideal}</div>`;
  const redraw = () => {
    viewK = viewKey();
    const x = mkRows();
    $('#mkList').innerHTML = x.html;
    $('#mkInfo').textContent = `${fmt(x.n)}件 ・ 上場 ${fmt(N)}銘柄`;
  };
  const q = $('#mkQ');
  if (q) {
    q.oninput = e => {
      mkQ = e.target.value;
      mkLimit = 200;
      redraw();
    };
    DD_ON.mkG = v => {
      mkG = +v;
      mkLimit = 200;
      redraw();
    };
    DD_ON.mkSort = v => {
      mkSort = v;
      redraw();
    };
  }
}
function idealMove(k, to) {
  const L = S.ideal;
  to = Math.max(0, Math.min(L.length - 1, to));
  if (to === k) return;
  const [x] = L.splice(k, 1);
  L.splice(to, 0, x);
  save();
}
