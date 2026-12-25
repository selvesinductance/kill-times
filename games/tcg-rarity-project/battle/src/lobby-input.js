// 合間の画面の操作

lobbyEl.addEventListener('click', async e => {
  const Z = sel => {
    const el = e.target.closest(sel);
    return el && el !== lobbyEl && lobbyEl.contains(el) ? el : null;
  }; /* ゲームの中だけで探す。claude.ai がページの外側（<html>）に付ける印（data-theme など）を拾わないように（v2.87） */
  if (Z('.tipw .tip')) return; /* 吹き出しの中（封入率表）を押しても閉じない */
  const inf = Z('.tipw .info');
  if (inf) {
    oddsFill(inf.parentNode);
    tipFit(inf.parentNode);
  }
  document.querySelectorAll('.tipw.open').forEach(w => {
    if (!inf || !w.contains(inf)) w.classList.remove('open');
  });
  if (inf) {
    const w = inf.parentNode;
    if (w.classList.toggle('open') && isPhone()) w.querySelector('.tip').scrollIntoView({block: 'nearest', behavior: 'smooth'});
    return;
  } /* スマホは、吹き出しの上が帯に隠れないところまで動かす */ // パックの i：押しても出し入れできる（スマホ用）
  const ddb = Z('.ddb');
  if (ddb) {
    const d = ddb.parentNode;
    if (d.classList.contains('open')) ddClose();
    else ddOpen(d);
    return;
  }
  const ddv = Z('[data-ddv]');
  if (ddv) {
    ddPick(ddv);
    return;
  }
  const g = Z('#lGear');
  if (g) {
    go(tab === 'settings' ? (prevTab === 'settings' ? 'home' : prevTab) : 'settings');
    return;
  }
  const t = Z('[data-tab]');
  if (t) {
    go(t.dataset.tab);
    return;
  }
  const rt = Z('[data-rot]');
  if (rt) {
    const ni = +rt.dataset.rot;
    if (ni !== rotIdx) {
      const dir = ni > rotIdx ? 1 : -1;
      rotIdx = ni;
      renderRot(dir);
    }
    return;
  }
  if (Z('#lGo')) {
    startMatch();
    return;
  }
  if (Z('[data-goach]')) {
    logSub = 'ach';
    go('log');
    return;
  }
  const cl = Z('[data-claim]');
  if (cl) {
    claimAch(cl.dataset.claim, e.detail === 0);
    return;
  }
  const ls = Z('[data-logsub]');
  if (ls) {
    logSub = ls.dataset.logsub;
    achOrd = null;
    renderLobby();
    return;
  }
  const lc = Z('[data-chart]');
  if (lc) {
    logChart = lc.dataset.chart;
    renderLobby();
    return;
  }
  const lr = Z('[data-log]');
  if (lr) {
    logSel = +lr.dataset.log;
    renderLobby();
    return;
  }
  const ms = Z('[data-mksub]');
  if (ms) {
    mkSub = ms.dataset.mksub;
    renderLobby();
    return;
  }
  const ds = Z('[data-dksub]');
  if (ds) {
    dkSub = ds.dataset.dksub;
    renderLobby();
    return;
  }
  if (Z('#mkOwn')) {
    mkOwn = !mkOwn;
    mkLimit = 200;
    renderLobby();
    return;
  }
  const jk = Z('[data-jk]');
  if (jk) {
    jokerUse(+jk.dataset.jk);
    return;
  }
  if (Z('#dxOnly')) {
    dxOnly = !dxOnly;
    renderLobby();
    return;
  }
  if (Z('[data-logmore]')) {
    logLimit += 400;
    renderLobby();
    return;
  }
  if (Z('[data-mkmore]')) {
    mkLimit += 400;
    const x = mkRows();
    $('#mkList').innerHTML = x.html;
    return;
  }
  const ia = Z('[data-iadd]');
  if (ia) {
    const id = +ia.dataset.iadd;
    if (!S.ideal.includes(id)) {
      S.ideal.push(id);
      save();
      checkAch();
    }
    renderLobby();
    return;
  }
  const idl = Z('[data-idel]');
  if (idl) {
    S.ideal.splice(+idl.dataset.idel, 1);
    save();
    renderLobby();
    return;
  }
  if (Z('[data-iclear]')) {
    if (await confirmBox('理想の並びを全部はずしますか？', `${S.ideal.length}種類の登録が消えます。`, '全部はずす')) {
      S.ideal = [];
      save();
      renderLobby();
    }
    return;
  }
  const da = Z('[data-dadd]');
  if (da) {
    const id = +da.dataset.dadd;
    if (!S.deck.includes(id)) S.deck.push(id);
    S.stats.deckEdit = 1;
    save();
    checkAch();
    renderLobby();
    return;
  }
  const dd = Z('[data-ddel]');
  if (dd) {
    S.deck = S.deck.filter(x => x !== +dd.dataset.ddel);
    S.stats.deckEdit = 1;
    save();
    checkAch();
    renderLobby();
    return;
  }
  const dw = Z('[data-dsw]');
  if (dw) {
    const id = +dw.dataset.dsw;
    if (S.deck.includes(id)) S.deck = S.deck.filter(x => x !== id);
    else S.deck.push(id);
    S.stats.deckEdit = 1;
    save();
    checkAch();
    renderLobby();
    return;
  }
  const dv = Z('[data-dvis]');
  if (dv) {
    const v = dkVis(isPhone());
    if (!v) return; // 出ているカードだけをまとめて（v3.10）
    if (dv.dataset.dvis === 'out') {
      const d = new Set(v.in);
      if (!d.size) return;
      S.deck = S.deck.filter(id => !d.has(id));
    } else {
      const add = v.out
        .slice()
        .sort((a, b) => rkey(a) - rkey(b))
        .slice(0, Math.max(0, 100 - S.deck.length));
      if (add.length < v.out.length)
        toast(add.length ? `100枚までなので、順位の高い${add.length}枚だけ入れました` : 'デッキは100枚までです');
      if (!add.length) return;
      S.deck.push(...add);
    }
    S.stats.deckEdit = 1;
    save();
    checkAch();
    renderLobby();
    return;
  }
  if (Z('[data-dall]')) {
    S.stats.deckEdit = 1;
    const all = S.owned.every(id => S.deck.includes(id));
    if (all) S.deck = [];
    else {
      S.deck = S.owned
        .slice()
        .sort((a, b) => rkey(a) - rkey(b))
        .slice(0, 100);
      if (S.owned.length > 100) toast('100枚までなので、順位の高い100枚を入れました');
    }
    save();
    checkAch();
    renderLobby();
    return;
  }
  const cdel = Z('[data-cdel]');
  if (cdel) {
    e.stopPropagation();
    const i = +cdel.dataset.cdel;
    if (await confirmBox('組み合わせを消しますか？', `「${S.combos[i].name}」を消します。デッキはそのままです。`, '消す')) {
      S.combos.splice(i, 1);
      save();
      renderLobby();
    }
    return;
  }
  const cb = Z('[data-combo]');
  if (cb) {
    const c = S.combos[+cb.dataset.combo];
    const k0 = S.deck.slice().sort().join();
    S.deck = c.ids.filter(owned);
    if (S.deck.slice().sort().join() !== k0) S.stats.deckEdit = 1;
    save();
    checkAch();
    toast(`「${esc(c.name)}」に切り替えました`);
    renderLobby();
    return;
  }
  if (Z('[data-csave]')) {
    saveCombo();
    return;
  }
  const by = Z('[data-buy]');
  if (by) {
    buyCard(+by.dataset.buy);
    return;
  }
  const bd = Z('[data-bdeck]');
  if (bd) {
    toggleBought(+bd.dataset.bdeck);
    return;
  }
  if (Z('[data-pack]')) {
    buyPack();
    return;
  }
  if (Z('[data-insbuy]')) {
    if (S.insider) openInsider(); /* もらった情報を先に開ける（お金は減らない） */
    else if (!S.insBought && !noInfo() && S.money >= S.insPrice) {
      S.money -= S.insPrice;
      S.stats.shopUse = 1;
      S.insider++;
      openInsider();
    }
    return;
  }
  if (Z('[data-quiz]')) {
    startQuiz();
    return;
  }
  const th = Z('[data-thm]');
  if (th) {
    S.settings.theme = th.dataset.thm;
    themeSet();
    save();
    renderLobby();
    return;
  } /* data-theme は claude.ai が <html> に付けるので使わない（v2.87） */
  const fq = Z('[data-freq]');
  if (fq) {
    const k = fq.dataset.freq;
    if (S.intel.length) {
      if (k === S.settings.freq) delete S.settings.freqNext;
      else S.settings.freqNext = k;
    } else {
      S.settings.freq = k;
      delete S.settings.freqNext;
      S.next = rollNext();
      S.mnews = makeNews(S.next);
    }
    save();
    renderLobby();
    return;
  }
  if (Z('[data-title]')) {
    save();
    toastQ.length = 0;
    clearTimeout(toastT);
    toastT = 0;
    $('#lToast').classList.remove('on');
    clearTimeout(stockT);
    $('#lStock').classList.remove('on');
    document.body.classList.remove('stockOn');
    lobbyEl.classList.add('hide');
    showTitle();
    return;
  } // タイトルへ（v3.43）
  if (Z('[data-reset]')) {
    if (
      await confirmBox(
        'リセットしますか？',
        rstKeep
          ? 'ドラフトからやり直します。持っているカード、デッキ、相場（順位は最初から）、ログが消えます。お金・図鑑・実績・ジョーカー・理想の並び・設定は残ります。'
          : 'ドラフトからやり直します。持っているカード、デッキ、相場（順位は最初から）、ログが消え、お金は最初の額に戻ります。図鑑・実績・ジョーカー・理想の並び・設定は残ります。',
        'リセットする'
      )
    ) {
      freshGame(rstKeep ? S.money : START_MONEY, keepOf());
      rstKeep = false;
      lobbyEl.classList.add('hide');
      startDraft();
    }
    return;
  }
  if (Z('[data-fold]') && !foldDrag.moved) {
    S.settings.fold = !S.settings.fold;
    save();
    $('#lDock .hero').classList.toggle('folded', S.settings.fold);
    return;
  }
  const cd = Z('[data-card]'),
    bt = Z('button,input');
  if (cd && (!bt || bt === cd)) {
    if (tab === 'market') achMark('mkCard');
    showCard(+cd.dataset.card);
  } /* 図鑑のカードはボタンそのものなので開く（v2.87） */
});
lobbyEl.addEventListener('keydown', e => {
  const tb = e.target.closest('[role=button][data-tab]');
  if (tb && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    go(tb.dataset.tab);
    return;
  }
  const r = e.target.closest('[data-log]');
  if (r && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    logSel = +r.dataset.log;
    renderLobby();
    return;
  }
  const gp = e.target.closest('[data-grip]');
  if (gp && (e.key === 'ArrowUp' || e.key === 'ArrowDown')) {
    e.preventDefault();
    const k = +gp.dataset.grip,
      to = k + (e.key === 'ArrowUp' ? -1 : 1);
    idealMove(k, to);
    renderLobby();
    const b = $(`[data-grip="${Math.max(0, Math.min(S.ideal.length - 1, to))}"]`);
    b && b.focus();
    return;
  }
  const bk = e.target.closest('[data-bdeck]');
  if (bk && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    toggleBought(+bk.dataset.bdeck);
    return;
  }
  const fd = e.target.closest('[data-fold]');
  if (fd && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    S.settings.fold = !S.settings.fold;
    save();
    renderLobby();
  }
});
function saveCombo() {
  if (S.combos.length >= 3) return;
  openModal(
    `<h3>今の組み合わせを保存</h3><p class="muted">デッキ ${S.deck.length}枚を、名前をつけて保存します（3つまで）。</p><input id="cName" maxlength="12" value="${['戦う用', '値上がり待ち', '組み合わせ3'][S.combos.length]}" aria-label="名前" style="font:inherit;width:100%;min-height:44px;border:1.5px solid var(--line);border-radius:var(--r);padding:0 10px"><div class="acts"><button class="btn line" id="cNo">やめる</button><button class="btn pri" id="cOk">保存する</button></div>`
  );
  $('#cName').select();
  $('#cNo').onclick = closeModal;
  $('#cOk').onclick = () => {
    const nm = $('#cName').value.trim() || `組み合わせ${S.combos.length + 1}`;
    S.combos.push({name: nm, ids: S.deck.slice()});
    save();
    closeModal();
    checkAch();
    renderLobby();
  };
}
// 理想の並び：つまみを持って上下に並べ替える（スマホも同じ。つまみの上ではページが動かない）
let idDrag = null;
lobbyEl.addEventListener('pointerdown', e => {
  const gp = e.target.closest('[data-grip]');
  if (gp) {
    const row = gp.closest('.irow'),
      rows = [...row.parentNode.querySelectorAll('.irow')],
      k = rows.indexOf(row),
      h = row.getBoundingClientRect().height + 6;
    idDrag = {k, y0: e.clientY, h, rows, row, to: k};
    row.classList.add('lift');
    gp.setPointerCapture(e.pointerId);
    e.preventDefault();
    return;
  }
  const fd = e.target.closest('[data-fold]');
  if (fd) {
    foldDrag = {y0: e.clientY, moved: false};
    fd.setPointerCapture(e.pointerId);
  }
});
let foldDrag = {moved: false};
lobbyEl.addEventListener('pointermove', e => {
  if (idDrag) {
    const d = idDrag,
      dy = e.clientY - d.y0;
    d.row.style.transform = `translateY(${dy}px)`;
    const to = Math.max(0, Math.min(d.rows.length - 1, d.k + Math.round(dy / d.h)));
    d.rows.forEach((r, i) => {
      if (r === d.row) return;
      let s = 0;
      if (d.k < to && i > d.k && i <= to) s = -d.h;
      if (d.k > to && i < d.k && i >= to) s = d.h;
      r.style.transform = s ? `translateY(${s}px)` : '';
    });
    d.to = to;
    return;
  }
  if (foldDrag.y0 != null) {
    const dy = e.clientY - foldDrag.y0;
    if (Math.abs(dy) > 18) {
      const want = dy > 0;
      foldDrag.moved = true;
      if (S.settings.fold !== want) {
        S.settings.fold = want;
        save();
        const h = $('#lDock .hero');
        h && h.classList.toggle('folded', want);
      }
      foldDrag.y0 = e.clientY;
    }
  }
});
const endDrag = () => {
  if (idDrag) {
    const d = idDrag;
    idDrag = null;
    idealMove(d.k, d.to);
    renderLobby();
  }
  if (foldDrag.y0 != null) {
    foldDrag.y0 = null;
    setTimeout(() => {
      foldDrag.moved = false;
    }, 0);
  }
};
lobbyEl.addEventListener('pointerup', endDrag);
lobbyEl.addEventListener('pointercancel', endDrag);
// PCのデッキ：左右のあいだをドラッグでも移せる
lobbyEl.addEventListener('dragstart', e => {
  const r = e.target.closest('[data-drag]');
  if (r) {
    e.dataTransfer.setData('text/plain', r.dataset.drag);
    e.dataTransfer.effectAllowed = 'move';
  }
});
lobbyEl.addEventListener('dragover', e => {
  const c = e.target.closest('[data-drop]');
  if (c) {
    e.preventDefault();
    c.classList.add('over');
  }
});
lobbyEl.addEventListener('dragleave', e => {
  const c = e.target.closest('[data-drop]');
  if (c && !c.contains(e.relatedTarget)) c.classList.remove('over');
});
lobbyEl.addEventListener('drop', e => {
  const c = e.target.closest('[data-drop]');
  if (!c) return;
  e.preventDefault();
  c.classList.remove('over'); // 入れ物は描き直しても残るので、重ねた目印をここで消す
  const id = +e.dataTransfer.getData('text/plain');
  if (!owned(id)) return;
  if (c.dataset.drop === 'in') {
    if (!S.deck.includes(id)) S.deck.push(id);
  } else S.deck = S.deck.filter(x => x !== id);
  S.stats.deckEdit = 1;
  save();
  checkAch();
  renderLobby();
});
lobbyEl.addEventListener('change', e => {
  if (e.target.id !== 'rstKeep') return;
  rstKeep = e.target.checked;
  lobbyEl.querySelectorAll('[data-mny]').forEach(c => {
    c.hidden = (c.dataset.mny === 'kept') !== rstKeep;
  });
});
lobbyEl.addEventListener('animationend', e => {
  if (e.animationName === 'rotfill' && tab === 'home') {
    rotIdx = (rotIdx + 1) % HROT.length;
    renderRot(1);
  }
});
let homeRT = 0;
addEventListener('resize', () => {
  if (lobbyEl.classList.contains('hide') || tab !== 'home') return;
  clearTimeout(homeRT);
  homeRT = setTimeout(() => {
    if (!isPhone()) renderLobby();
  }, 150);
});
let lastPhone = null;
addEventListener('resize', () => {
  if (lobbyEl.classList.contains('hide')) return;
  const p = isPhone();
  if (p !== lastPhone) {
    lastPhone = p;
    renderLobby();
  }
});
