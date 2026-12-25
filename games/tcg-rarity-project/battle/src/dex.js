// 図鑑

function renderDex(m, sw) {
  achMark('dex'); // 実績：図鑑に到達する
  const known = new Set(S.dex),
    qq = dxQ.trim().toLowerCase();
  const tools = `<section class="pn tools" aria-label="探す"><input type="search" id="dxQ" placeholder="名前か略号で探す" value="${esc(dxQ)}" aria-label="名前か略号で探す">${dd('dxG', '系統', groupList(), dxG)}<button class="tg" role="switch" id="dxOnly" aria-checked="${dxOnly}">持ったことのあるものだけ</button></section>`;
  const secs = GROUPS.map((g, gi) => {
    if (dxG >= 0 && gi !== dxG) return '';
    const ids = [];
    let have = 0;
    for (let id = 0; id < N; id++)
      if (CARDS[id][3] === gi) {
        const k = known.has(id);
        if (k) have++;
        if (dxOnly && !k) continue;
        if (qq && !(k && (nameOf(id).toLowerCase().includes(qq) || CARDS[id][0].toLowerCase().includes(qq)))) continue;
        ids.push(id);
      }
    if (!ids.length) return '';
    return `<section class="pn zk"><div class="tl" style="margin:0"><b>${esc(g)}</b><span class="sb">${have} / ${CARDS.filter(c => c[3] === gi).length}</span></div><div class="zgrid">${ids.map(id => (known.has(id) ? `<button class="zc" data-card="${id}"><span class="mini"><i style="background:${chipBg(CARDS[id][2])}"></i><b style="color:${CARDS[id][2][0] === '@' ? '#8A8A90' : CARDS[id][2]}">${esc(CARDS[id][0])}</b></span><span>${esc(nameOf(id))}</span></button>` : `<button class="zc" data-jk="${id}" aria-label="持っていないカード"><span class="mini unk"></span><span>？？？</span></button>`)).join('')}</div></section>`;
  }).join('');
  m.innerHTML =
    sw +
    `<section class="pn zk" aria-label="図鑑の進みぐあい"><div class="tl jkl" style="margin:0"><b>図鑑</b><b style="font-size:24px;font-weight:900">${known.size}</b><span class="sb">/ ${fmt(N)} ・ ${Math.round((known.size / N) * 100)}%</span>${jkHTML()}</div><span class="gauge" style="flex:none"><i style="width:${(known.size / N) * 100}%"></i></span>${S.joker ? `<span class="sb">持っていないカードを${TAP}すると、ジョーカーでもらえる</span>` : ''}</section>` +
    tools +
    (secs || '<section class="pn zk"><span class="sb">見つかりません</span></section>');
  $('#dxQ').oninput = e => {
    dxQ = e.target.value;
    renderLobby();
    const q = $('#dxQ');
    q.focus();
    q.setSelectionRange(q.value.length, q.value.length);
  };
  DD_ON.dxG = v => {
    dxG = +v;
    renderLobby();
  };
}
