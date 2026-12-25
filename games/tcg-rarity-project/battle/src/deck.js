// デッキ

function dkFilter(ids) {
  const qq = dkQ.trim().toLowerCase();
  ids = ids.filter(
    id =>
      (dkG < 0 || CARDS[id][3] === dkG) &&
      (dkH === 'all' || (dkH === 'hot') === isHot(id)) &&
      (!qq || nameOf(id).toLowerCase().includes(qq) || CARDS[id][0].toLowerCase().includes(qq))
  );
  if (dkSort === 'low') ids.sort((a, b) => lowKey(a) - lowKey(b));
  else if (dkSort === 'move') ids.sort((a, b) => Math.abs(deltaOf(b)) - Math.abs(deltaOf(a)) || rkey(a) - rkey(b));
  else if (dkSort === 'heat') ids.sort((a, b) => heatOf(b) - heatOf(a) || rkey(a) - rkey(b));
  else ids.sort((a, b) => rkey(a) - rkey(b));
  return ids;
}
function dkVis(ph) {
  // 名前・系統・過熱度（スマホは「デッキだけ」なども）で絞り込んでいるときに、出ているカード。絞り込んでいなければ null
  if (!(dkQ.trim() || dkG >= 0 || dkH !== 'all' || (ph && dkF !== 'all'))) return null;
  const inD = id => S.deck.includes(id),
    L = dkFilter(S.owned.filter(id => !ph || dkF === 'all' || (dkF === 'in') === inD(id)));
  return {in: L.filter(inD), out: L.filter(id => !inD(id))};
}
function dRow(id, mode) {
  /* 過熱度のゲージを出す（v2.66。PCは列、スマホは2行目）。系統は出さない（v2.72。押すと出るカードの説明にある）。PCの順位は相場と同じくいちばん左（v2.69。スマホは2行目のまま）。価値の数値は出さない（v2.70） */
  const rk = `<span class="rk"><b>${rankTxt(id)}</b><b class="${deltaClass(id)}">${deltaText(id)}</b></span>`,
    h = Math.round(heatOf(id));
  const hb = w =>
    `<span class="hb" title="${esc(heatTitle(id))}"${w ? ` style="width:${w}px;flex:none"` : ''}><i class="${h >= 75 ? 'hot' : ''}" style="width:${h}%"></i></span>`;
  if (mode === 'sw') {
    const on = S.deck.includes(id);
    return `<div class="drow" data-card="${id}"><span class="cp" style="height:30px;background:${chipBg(CARDS[id][2])}"></span><span class="nm2"><span class="nm"><b>${esc(CARDS[id][0])}</b> ${esc(nameOf(id))}</span><span class="sb dsub"><b style="color:var(--tx)">${rankTxt(id)}</b> <b class="${deltaClass(id)}">${deltaText(id)}</b>${hb(40)}</span></span><button class="sw" role="switch" data-dsw="${id}" aria-checked="${on}" aria-label="${esc(nameOf(id))}をデッキに入れる"></button></div>`;
  }
  return `<div class="drow" draggable="true" data-drag="${id}" data-card="${id}">${rk}<span class="cp" style="background:${chipBg(CARDS[id][2])}"></span><b class="ab">${esc(CARDS[id][0])}</b><span class="nm">${esc(nameOf(id))}</span><span class="hbw">${hb()}</span><button class="sqb" data-${mode === 'add' ? 'dadd' : 'ddel'}="${id}" aria-label="${mode === 'add' ? 'デッキに入れる' : 'デッキから外す'}">${svg(mode === 'add' ? 'plus' : 'minus', 18, 2.5)}</button></div>`;
}
let dkDrawn = null; // いま出ているデッキの画面が、どの条件で描いたものか
const rowsHTML = l => l.head + (l.ids.map(id => dRow(id, l.mode)).join('') || l.none);
/** 一覧の行を l.ids の並びに合わせる。残る行はそのまま使い、いらない行を消して、足りない行だけを作る */
function patchRows(box, l) {
  const have = new Map([...box.querySelectorAll(':scope > .drow')].map(e => [+e.dataset.card, e]));
  if (!have.size || !l.ids.length) {
    box.innerHTML = rowsHTML(l);
    return;
  }
  const want = new Set(l.ids);
  have.forEach((e, id) => {
    if (!want.has(id)) e.remove();
  });
  if (l.head) box.firstElementChild.outerHTML = l.head;
  let at = l.head ? box.children[1] : box.firstElementChild;
  for (const id of l.ids) {
    if (at && +at.dataset.card === id) {
      if (l.mode === 'sw') at.querySelector('.sw').setAttribute('aria-checked', S.deck.includes(id));
      at = at.nextElementSibling;
      continue;
    }
    const t = document.createElement('template');
    t.innerHTML = dRow(id, l.mode);
    box.insertBefore(t.content.firstElementChild, at || null);
  }
}
function renderDeck(m) {
  const ph = isPhone(),
    sw = `<div class="pn seg tabsw" role="tablist"><button role="tab" data-dksub="deck" aria-selected="${dkSub === 'deck'}">デッキ</button><button role="tab" data-dksub="dex" aria-selected="${dkSub === 'dex'}">図鑑</button></div>`;
  if (dkSub === 'dex') {
    renderDex(m, sw);
    return;
  }
  const n = S.deck.length,
    all = S.owned.length > 0 && S.owned.every(id => S.deck.includes(id));
  const outs = dkFilter(S.owned.filter(id => !S.deck.includes(id))),
    ins = dkFilter(S.deck.slice()),
    vis = dkVis(ph); // vis：絞り込みで出ているカード（絞り込んでいないときは null）
  const sum = `<section class="pn dksum" aria-label="デッキの枚数と組み合わせ"><div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
      <div style="display:flex;flex-direction:${ph ? 'column' : 'row'};align-items:${ph ? 'flex-start' : 'baseline'};gap:${ph ? 0 : 8}px"><span><b class="cnt${deckBad() ? ' bad' : ''}" style="${ph ? 'font-size:16px;font-weight:700' : ''}">デッキ ${n}枚</b> <span class="sb">8〜100枚</span></span><span class="sb">${ph ? '' : '・ '}価値の合計 <b style="color:var(--tx);font-size:16px">${fmt(dkValue())}</b></span></div>
      <span class="dallw">${vis ? `<button class="chipb" data-dvis="in" ${vis.out.length ? '' : 'disabled'}>出ている${vis.out.length}枚を編成</button><button class="chipb" data-dvis="out" ${vis.in.length ? '' : 'disabled'}>出ている${vis.in.length}枚を解除</button>` : `<button class="chipb" data-dall>${all ? 'すべて解除' : 'すべて編成'}</button>`}</span></div>
    ${deckBad() ? `<div class="sb" style="color:var(--dnc);font-weight:700">${n < 8 ? `対戦するには、あと${8 - n}枚入れてください` : `100枚をこえています（${n - 100}枚外してください）`}</div>` : ''}
    <div class="chips"><span class="sb pcOnly" style="margin-right:4px">保存した組み合わせ</span>${S.combos.map((c, i) => `<button class="chipb" data-combo="${i}" aria-pressed="${c.ids.length === S.deck.length && c.ids.every(id => S.deck.includes(id))}">${esc(c.name)}<span class="del" data-cdel="${i}" role="button" aria-label="${esc(c.name)}を消す">×</span></button>`).join('')}<button class="savb" data-csave ${S.combos.length >= 3 ? 'disabled title="3つまで保存できます"' : ''}>＋ ${ph ? '保存' : '今の組み合わせを保存'}</button></div></section>`;
  const tools = `<section class="pn tools" aria-label="探す"><input type="search" id="dkQ" placeholder="名前か略号で探す" value="${esc(dkQ)}" aria-label="名前か略号で探す">${
    ph
      ? `${dd(
          'dkF',
          '絞り込み',
          [
            ['all', 'すべて'],
            ['in', 'デッキだけ'],
            ['out', '外しているだけ']
          ],
          dkF
        )}`
      : ''
  }${dd('dkG', '系統', groupList(ph ? '系統' : 'すべての系統'), dkG)}${dd(
    'dkH',
    '過熱度',
    [
      ['all', ph ? '過熱度' : 'すべての過熱度'],
      ['hot', '過熱度75%以上'],
      ['cool', '過熱度75%未満']
    ],
    dkH
  )}${dd('dkSort', '並べ替え', SORTS, dkSort)}</section>`;
  const none = pad => `<div class="sb" style="padding:${pad}">${ph ? '見つかりません' : 'ありません'}</div>`,
    head = (title, sub) => `<div class="tl" style="padding:4px 8px 6px;margin:0"><b>${title}</b><span class="sb">${sub}</span></div>`;
  const lists = ph
    ? [
        {
          open: '<section class="pn dkc" aria-label="持っているカード">',
          head: '',
          ids: dkFilter(S.owned.filter(id => dkF === 'all' || (dkF === 'in') === S.deck.includes(id))),
          mode: 'sw',
          none: none('12px')
        }
      ]
    : [
        {
          open: '<section class="pn dkc" data-drop="out" aria-label="持っているだけのカード">',
          head: head('持っているだけ', `${outs.length}枚 ・ ＋でデッキに入れる（ドラッグでも）`),
          ids: outs,
          mode: 'add',
          none: none('12px 8px')
        },
        {
          open: '<section class="pn dkc" data-drop="in" aria-label="デッキ">',
          head: head('デッキ', `${ins.length}枚 ・ −で外す`),
          ids: ins,
          mode: 'del',
          none: none('12px 8px')
        }
      ];
  // 同じ画面・同じ絞り込みのまま、デッキの中身だけが変わったとき（＋−・ドラッグ・まとめて編成）は、変わった行だけを直す（v3.60）
  const key = [viewKey(), ph, S.match].join('|');
  if (dkDrawn && dkDrawn.S === S && dkDrawn.key === key && m.querySelector(':scope > .dksum')) {
    m.querySelector(':scope > .dksum').outerHTML = sum;
    m.querySelectorAll('.dkc').forEach((box, i) => patchRows(box, lists[i]));
    return;
  }
  dkDrawn = {S, key};
  const boxes = lists.map(l => `${l.open}${rowsHTML(l)}</section>`).join('\n    ');
  m.innerHTML = sw + sum + tools + (ph ? boxes : `<div class="dk2">${boxes}</div>`);
  const bind = (sel, f) => {
    const el = $(sel);
    if (el)
      el[el.tagName === 'INPUT' ? 'oninput' : 'onchange'] = e => {
        f(e.target.value);
        renderLobby();
        const q = $('#dkQ');
        if (sel === '#dkQ' && q) {
          q.focus();
          q.setSelectionRange(q.value.length, q.value.length);
        }
      };
  };
  bind('#dkQ', v => (dkQ = v));
  DD_ON.dkG = v => {
    dkG = +v;
    renderLobby();
  };
  DD_ON.dkSort = v => {
    dkSort = v;
    renderLobby();
  };
  DD_ON.dkF = v => {
    dkF = v;
    renderLobby();
  };
  DD_ON.dkH = v => {
    dkH = v;
    renderLobby();
  };
}
