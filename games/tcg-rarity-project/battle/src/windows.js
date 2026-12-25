// 窓（確かめる窓、カードのくわしい説明）

function openModal(html) {
  $('#mBox').innerHTML = html;
  $('#modal').classList.remove('hide');
  const f = $('#mBox').querySelector('button,input');
  f && f.focus();
}
function closeModal() {
  const m = $('#modal');
  m.classList.add('hide');
  delete m.dataset.soft;
  $('#mBox').innerHTML = '';
  $('#mBox').style.width = '';
}
$('#modal').addEventListener('click', e => {
  if (e.target.id === 'modal' && $('#modal').dataset.soft) closeModal();
});
function confirmBox(title, text, ok) {
  return new Promise(res => {
    openModal(
      `<h3>${esc(title)}</h3><p class="muted">${esc(text)}</p><div class="acts"><button class="btn line" id="cNo">やめる</button><button class="btn pri" id="cYes">${esc(ok)}</button></div>`
    );
    $('#cNo').onclick = () => {
      closeModal();
      res(false);
    };
    $('#cYes').onclick = () => {
      closeModal();
      res(true);
    };
  });
}
// カードのくわしい説明（v3.26。案2-A）：順位とこれまでの推移、カードの価値と過熱度（価値で決まる「最低」の印を線でつなぐ）、このカードの記録
const kdWhen = n => (n ? `第${fmt(n)}戦後` : '最初期');
function kdChart(id, W, h) {
  // 横は対戦の数、縦は順位（上がいちばん良かった順位）。残っている記録を全部描く
  const P = [];
  RH.m.forEach((m, k) => {
    const r = id < RH.r[k].length ? RH.r[k].charCodeAt(id) - RH0 : 0;
    if (r > 0 && !RH.v.includes(m)) P.push([m, r]);
  });
  if (!P.length) return '<p class="muted">まだ順位の記録がありません</p>';
  const lo = Math.min(...P.map(p => p[1])),
    hi = Math.max(...P.map(p => p[1])),
    a = P[0][0],
    z = P[P.length - 1][0],
    one = lo === hi;
  const px = 20 + fmt(hi).length * 7.5 + 12,
    X = m => (z === a ? W - 12 : px + ((m - a) / (z - a)) * (W - px - 12)),
    Y = r => (one ? h / 2 : 12 + ((r - lo) / (hi - lo)) * (h - 24));
  const pts = P.map(([m, r]) => [X(m).toFixed(1), Y(r).toFixed(1)]),
    e = pts[pts.length - 1],
    tx = (y, r) => `<text x="8" y="${y}">${fmt(r)}位</text>`;
  return `<svg width="${W}" height="${h}" viewBox="0 0 ${W} ${h}" role="img" aria-label="順位の推移。${kdWhen(a)}は${fmt(P[0][1])}位、${kdWhen(z)}は${fmt(P[P.length - 1][1])}位。いちばん上は${fmt(lo)}位、いちばん下は${fmt(hi)}位">${one ? tx(h / 2 + 4, lo) : tx(16, lo) + tx(h - 8, hi)}<polyline points="${pts.map(p => p.join()).join(' ')}" stroke-width="${P.length > W ? 1.5 : 2}"/><circle cx="${e[0]}" cy="${e[1]}" r="5"/></svg><div class="x" style="padding-left:${z === a ? 0 : Math.round(px) - 8}px"><span>${z === a ? '' : kdWhen(a)}</span><span>${kdWhen(z)}</span></div>`;
}
function showCard(id) {
  const ph = isPhone(),
    h = Math.round(heatOf(id)),
    f = Math.round(floorOf(S.v[id])),
    rs = S.log.flatMap(e => e.rounds || []).filter(r => r.p === id),
    at = (S.gotAt || {})[id];
  const rec = [
    ['手に入れた', owned(id) ? (at == null ? '—' : kdWhen(at)) : 'まだ'],
    ['場に出した', fmt(rs.length) + '回'],
    ['そのうち勝った', fmt(rs.filter(r => r.r === 'p').length) + '回']
  ];
  openModal(`<div class="kd"><div class="kdC" id="cvHost"><span class="selb">編成済み</span></div><div class="kdN"><h3>${esc(nameOf(id))}</h3><p>${esc(GROUPS[CARDS[id][3]])}系</p></div>
    <dl class="kdR">${rec.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
    <div class="kdG"><div class="l"><div class="k">順位 <b class="${deltaClass(id)}">${deltaText(id)}</b></div><div class="v">${isHalt(id) ? '取引<wbr>停止中' : rankTxt(id)}</div></div><div class="g"></div></div>
    <div class="kdH"><div class="in" style="--f:${f / 100}" title="${esc(heatTitle(id))}"><div class="a">過熱度 <b>${h}</b></div><div class="bar"><i class="f" style="width:${f}%"></i><i class="${h >= 75 ? 'hot' : ''}" style="width:${Math.max(0, h - f)}%"></i></div><div class="k">カードの価値</div><div class="ln"><b>${fmt(S.v[id])}</b>${f ? '<i></i>' : ''}</div>${f ? '<i class="tk"></i>' : ''}<div class="fl${f ? '' : ' z'}">最低 <b>${f}</b></div></div></div></div>
    <div class="kdB"><button class="btn pri" id="cvX">閉じる</button>${owned(id) ? '<button class="btn" id="cvD"></button>' : S.joker && tab === 'deck' && dkSub === 'dex' ? `<button class="btn" id="cvJ">${svg('spade', 18)}ジョーカー<wbr>でもらう</button>` : ''}</div>`);
  $('#modal').dataset.soft = '1';
  $('#mBox').style.width = 'min(736px,100%)';
  $('#cvHost').prepend(cardCanvas(id, false, ph ? 120 : 230));
  $('#cvX').onclick = closeModal;
  if ($('#cvJ'))
    $('#cvJ').onclick = () => {
      closeModal();
      jokerUse(id);
    };
  const hn = $('#mBox .kdN h3');
  hn.style.overflowWrap = 'normal';
  const cut = hn.scrollWidth > hn.clientWidth + 1;
  hn.style.overflowWrap = '';
  if (cut || orphan(hn)) hn.classList.add('bk'); // 切れ目のない長い名前は、1文字だけ余らないように同じくらいの長さで折り返す
  const g = $('#mBox .kdG .g'),
    draw = () => {
      if (g.clientWidth) g.innerHTML = kdChart(id, g.clientWidth, isPhone() ? 104 : 170);
    };
  draw();
  let w0 = g.clientWidth;
  new ResizeObserver(() => {
    if (g.clientWidth !== w0) {
      w0 = g.clientWidth;
      draw();
    }
  }).observe(g);
  const d = $('#cvD'),
    upd = () => {
      const on = S.deck.includes(id);
      $('#cvHost').classList.toggle('sel', on);
      if (d) d.innerHTML = on ? 'デッキ<wbr>から外す' : 'デッキ<wbr>に入れる';
    };
  upd();
  if (d)
    d.onclick = () => {
      if (S.deck.includes(id)) S.deck = S.deck.filter(x => x !== id);
      else S.deck.push(id);
      S.stats.deckEdit = 1;
      save();
      upd();
      checkAch();
      renderLobby();
    };
}
