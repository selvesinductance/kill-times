// ログ

function chartSVG(vals, color, sel, label, W = 470) {
  const H = 150,
    L = 64,
    T = 10,
    B = 26,
    R = 12,
    pw = W - L - R,
    ph = H - T - B;
  let lo = Math.min(...vals),
    hi = Math.max(...vals);
  if (hi - lo < 1e-6) {
    hi += 1;
    lo -= 1;
  }
  const pad = (hi - lo) * 0.15;
  lo -= pad;
  hi += pad;
  const X = i => L + (vals.length < 2 ? pw / 2 : (pw * i) / (vals.length - 1)),
    Y = v => T + ph * (1 - (v - lo) / (hi - lo));
  const dec = hi < 100000 && hi - lo < 50 ? 1 : 0,
    f = v => (dec ? v.toFixed(1) : fmt(v));
  let g = [lo + (hi - lo) * 0.1, (lo + hi) / 2, hi - (hi - lo) * 0.1]
    .map(
      t =>
        `<line x1="${L}" y1="${Y(t).toFixed(1)}" x2="${W - R}" y2="${Y(t).toFixed(1)}" stroke="var(--ln)"/><text x="${L - 8}" y="${(Y(t) + 4).toFixed(1)}" text-anchor="end">${f(t)}</text>`
    )
    .join('');
  const lab = i => (i === 0 ? '始め' : `第${i}戦`),
    idx = vals.length > 2 ? [0, Math.floor((vals.length - 1) / 2), vals.length - 1] : vals.map((_, i) => i);
  g += idx
    .map(
      (i, k) =>
        `<text x="${(X(i) + (k === idx.length - 1 && idx.length > 1 ? 6 : 0)).toFixed(1)}" y="${H - 6}" text-anchor="${k === 0 && idx.length > 1 ? 'start' : k === idx.length - 1 && idx.length > 1 ? 'end' : 'middle'}">${lab(i)}</text>`
    )
    .join('');
  if (sel != null)
    g += `<line x1="${X(sel).toFixed(1)}" y1="${T}" x2="${X(sel).toFixed(1)}" y2="${T + ph}" stroke="#9A9DA5" stroke-dasharray="3 3"/>`;
  g += `<polyline points="${vals.map((v, i) => X(i).toFixed(1) + ',' + Y(v).toFixed(1)).join(' ')}" fill="none" stroke="${color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
  if (sel != null)
    g += `<circle cx="${X(sel).toFixed(1)}" cy="${Y(vals[sel]).toFixed(1)}" r="5" fill="${color}" stroke="#fff" stroke-width="2"/>`;
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}">${g}</svg>`;
}
function logRoundsHTML(e) {
  return (e.rounds || [])
    .map((r, i) => {
      const P = r.p != null ? `「<span class="me">${esc(nameOf(r.p))}</span>」` : '',
        C = r.c != null ? `「${esc(nameOf(r.c))}」` : '';
      const body =
        r.r === 'sync'
          ? `${P}＝${C}`
          : r.r === 'p'
            ? r.c != null
              ? `${P}＞${C}`
              : `${P}（相手は出せなかった）`
            : r.r === 'c'
              ? r.p != null
                ? `${C}＞${P}`
                : `${C}（あなたは出せなかった）`
              : `${P}${C}`;
      const pt =
        r.r === 'p'
          ? '<span class="me">あなたに1点</span>'
          : r.r === 'c'
            ? '<span class="sb">相手に1点</span>'
            : '<span class="sb">シンクロ</span>';
      return `<div class="rnd"><span class="k">${i + 1}回目</span><b>${body}</b>${pt}</div>`;
    })
    .join('');
}
const logNewsOf = (news, mine) => {
  const d = new Set(B.deck0 || S.deck);
  return news.map(n => ({text: n.text, kind: n.kind, hit: (n.ids || []).some(mine), dk: (n.ids || []).some(id => d.has(id))}));
}; // hit：持っているカードに関係ある（中身の薄い赤）、dk：対戦に使ったデッキのカードに関係ある（一覧の赤い点）
function logDetailHTML(e) {
  const res =
    e.winner === 'p'
      ? '<span class="win">勝ち</span>'
      : e.winner === 'c'
        ? '<span class="lose">負け</span>'
        : '<span class="sb">分け</span>';
  return `<div class="sb">第${e.n}戦 ・ ${esc(e.cpu)}（資産 ${fmt(e.asset)}）</div><div class="res">${res} ${e.score[0]} 対 ${e.score[1]}</div><div style="font-size:16px">所持金 <b class="me">(+${fmt(e.money)})</b></div>
    <b style="font-size:16px;margin-top:6px">出したカード</b><div>${logRoundsHTML(e) || '<div class="sb">記録がありません</div>'}</div>
    <b style="font-size:16px;margin-top:6px">もらったカード ${e.got.length}枚</b><div class="chips">${e.got.map(id => `<span class="mini" data-card="${id}" style="cursor:pointer"><i style="background:${chipBg(CARDS[id][2])}"></i><b style="color:${CARDS[id][2][0] === '@' ? '#8A8A90' : CARDS[id][2]}">${esc(CARDS[id][0])}</b></span>`).join('') || '<span class="sb">なし</span>'}</div>
    <b style="font-size:16px;margin-top:6px">大引け</b><div class="nwl">${(e.lines || []).map(l => `<div class="nw${l.hit ? ' hit' : ''}">${esc(l.t)}</div>`).join('')}${(e.news || []).map(n => `<div class="nw${n.hit ? ' hit' : ''}"><b class="${n.kind === 'up' ? 'up' : n.kind === 'down' ? 'down' : ''}">${n.kind === 'sync' ? 'シンクロ' : '速報'}</b>${esc(n.text)}</div>`).join('')}</div>`;
}
function renderLog(m) {
  const ph = isPhone(),
    sw = `<div class="pn seg tabsw" role="tablist"><button role="tab" data-logsub="rec" aria-selected="${logSub === 'rec'}">対戦の記録</button><button role="tab" data-logsub="ach" aria-selected="${logSub === 'ach'}">実績${achBadge()}</button></div>`;
  if (logSub === 'ach') {
    m.innerHTML = sw + `<div class="achs">${achHTML()}</div>`;
    return;
  }
  const log = S.log;
  if (!log.length) {
    m.innerHTML =
      sw +
      '<section class="pn tile"><b style="font-size:16px">まだ対戦の記録がありません</b><span class="sb">対戦すると、ここに1回ずつ残ります。評価額と多すぎ平均の線も、対戦のたびにのびます。</span></section>';
    return;
  }
  if (logSel == null || (logSel !== -1 && !log.some(e => e.n === logSel))) logSel = log[log.length - 1].n;
  if (logSel === -1 && !ph) logSel = log[log.length - 1].n;
  const h0 = S.hist0 || {asset: log[0].assetAfter, idx: log[0].idx},
    aV = [h0.asset, ...log.map(e => e.assetAfter)],
    iV = [h0.idx, ...log.map(e => e.idx)],
    si = log.findIndex(e => e.n === logSel) + 1 || log.length;
  const last = log[log.length - 1],
    prevE = log[log.length - 2],
    aD = last.assetAfter - (prevE ? prevE.assetAfter : h0.asset),
    iD = last.idx - (prevE ? prevE.idx : h0.idx);
  const charts = ph
    ? `<section class="pn charts" aria-label="推移"><div class="seg segin" role="radiogroup"><button role="radio" data-chart="a" aria-checked="${logChart === 'a'}">評価額</button><button role="radio" data-chart="i" aria-checked="${logChart === 'i'}">多すぎ平均</button></div>
      <div class="tl" style="margin:0"><span class="sb">第${log[si - 1].n}戦のあと</span><b style="margin-left:auto">${logChart === 'a' ? fmt(aV[si]) : iV[si].toFixed(2)}</b></div>${logChart === 'a' ? chartSVG(aV, '#7A4A00', si, '評価額の推移', 330) : chartSVG(iV, '#4A4A52', si, '多すぎ平均の推移', 330)}</section>`
    : `<section class="pn charts" aria-label="推移"><div><div class="tl"><b>評価額</b><b style="margin-left:auto;font-size:24px;font-weight:900">${fmt(last.assetAfter)}</b>${dSpan(aD)}</div>${chartSVG(aV, '#7A4A00', si, '評価額の推移')}</div>
      <div><div class="tl"><b>多すぎ平均</b><b style="margin-left:auto;font-size:24px;font-weight:900">${last.idx.toFixed(2)}</b><b class="${iD >= 0 ? 'up' : 'down'}">${iD >= 0 ? '▲' : '▼'}${Math.abs(iD).toFixed(2)}</b></div>${chartSVG(iV, '#4A4A52', si, '多すぎ平均の推移')}</div></section>`;
  // 赤い点：デッキのカードに急変（速報）があった対戦だけ。勝った側の +100 と出したカードの -20 は毎回あるので数えない（v3.04）。前のセーブの記録には dk がないので、持っているカードで見る
  const dotOf = e => {
    const L = (e.news || []).filter(n => (n.dk != null ? n.dk : n.hit));
    return L.length
      ? `<span class="dot" role="img" aria-label="デッキのカードに急変" title="${esc(L.map(n => n.text).join('\n'))}"></span>`
      : '';
  };
  const at = log.findIndex(e => e.n === logSel),
    show = at < 0 ? logLimit : Math.max(logLimit, log.length - at), // 選んでいる対戦は、古くても必ず出す
    rest = log.length - show;
  const rowsArr = log
    .slice(-show)
    .reverse()
    .map(e => {
      const r = e.winner === 'p' ? '<b class="win">勝ち</b>' : e.winner === 'c' ? '<b class="lose">負け</b>' : '<b class="sb">分け</b>';
      const row = `<div class="lgr" role="button" tabindex="0" data-log="${e.n}" aria-selected="${e.n === logSel}"><span class="no">第${e.n}戦</span><span class="ic">${esc(e.icon || '？')}</span><span class="nm">${esc(e.cpu)}</span>${dotOf(e)}${r}<b style="width:52px;text-align:right">${e.score[0]} 対 ${e.score[1]}</b><b class="me" style="width:64px;text-align:right">+${fmt(e.money)}</b>${ph ? '' : `<span class="sb" style="width:32px;text-align:right">${e.got.length}枚</span>`}</div>`;
      return ph && e.n === logSel
        ? `<div class="lgdet" style="padding:10px 12px;border-radius:var(--r);box-shadow:inset 0 0 0 2px var(--tx);background:var(--sg)"><button class="lk" data-log="-1" style="align-self:flex-end;margin:0;font-size:14px;color:var(--gk);text-decoration:underline;background:none;min-height:32px">たたむ</button>${logDetailHTML(e)}</div>`
        : row;
    });
  if (rest > 0) rowsArr.push(`<div class="mkmore"><button class="chipb" data-logmore>もっと見る（あと${fmt(rest)}戦）</button></div>`);
  const head = ph
    ? `<div class="tl" style="padding:0 6px 4px;margin:0;flex-wrap:wrap;row-gap:0"><b>対戦の記録</b><span class="sb" style="margin-left:auto">新しい順 ・ 全${log.length}戦</span><span class="sb" style="width:100%"><span class="dot"></span> デッキのカードに急変</span></div>`
    : `<div class="tl" style="padding:0 10px 4px;margin:0"><b>対戦の記録</b><span class="sb" style="margin-left:auto"><span class="dot"></span> デッキのカードに急変 ・ 新しい順 ・ 全${log.length}戦</span></div>`;
  m.innerHTML =
    sw +
    charts +
    (ph
      ? `<section class="pn lglist" aria-label="対戦の記録">${head}${rowsArr.join('')}</section>`
      : `<div class="lg2"><section class="pn lglist" aria-label="対戦の記録">${head}${rowsArr.join('')}</section><section class="pn lgdet" aria-label="第${logSel}戦のくわしい中身">${logDetailHTML(log.find(e => e.n === logSel))}</section></div>`);
}
