// 対戦の進み方、一時停止、終わりの窓、対戦を始める

async function drawOne(side) {
  const deck = side === 'p' ? B.pDeck : B.cDeck;
  if (!deck.length) return;
  const id = deck.pop();
  const g = makeCard(id); /* 相手のカードも、裏（両面表・裏面ズレ）や大きさがそのまま見える（v2.88。ふつうの裏に隠さない） */
  g.position.copy(side === 'p' ? PILE_P : PILE_C).setY(piles[side].scale.y + 0.03);
  g.quaternion.copy(qPile);
  g.scale.setScalar(PILE_S);
  scene.add(g);
  if (side === 'p') {
    const e = {id, mesh: g};
    B.pHand.push(e);
    toOverlay(g);
    const ts = handTargets();
    await tween(g, ts[B.pHand.indexOf(e)], 420, {ease: easeOut});
  } else {
    const e = {id, mesh: g};
    B.cHand.push(e);
    cpuRig.attach(g);
    const t = cpuTargets()[B.cHand.length - 1];
    await tween(g, t, 420, {ease: easeOut});
    layoutCPU();
  }
  scoreHUD();
}
async function drawUp() {
  const jobs = [];
  let k = 0;
  while ((B.pHand.length < 4 && B.pDeck.length) || (B.cHand.length < 4 && B.cDeck.length)) {
    if (B.pHand.length < 4 && B.pDeck.length) {
      jobs.push(drawOne('p'));
      await delay(110);
    }
    if (B.cHand.length < 4 && B.cDeck.length) {
      jobs.push(drawOne('c'));
      await delay(110);
    }
    if (++k > 10) break;
  }
  await Promise.all(jobs);
}
function cpuChoose() {
  const ids = B.cHand.map(e => e.id),
    favs = ids.map((id, i) => [id, i]).filter(([id]) => CARDS[id][3] === B.cpu.g);
  if (favs.length && Math.random() < 0.5) return pick(favs)[1];
  if (Math.random() < B.cpu.smart) {
    let bi = 0;
    ids.forEach((id, i) => {
      if (beats(id, ids[bi])) bi = i;
    });
    return bi;
  } // 賢いCPUは逆転にも気づいて出す
  return randInt(0, ids.length - 1);
}
async function cpuPlace(i) {
  const e = B.cHand.splice(i, 1)[0];
  layoutCPU();
  scene.attach(e.mesh);
  await tween(e.mesh, {p: SLOT_C.clone().setY(0.06), q: qDown, s: sizeOf(e.id) * SLOT_S}, 460, {arc: 0.6});
  B.cField = e;
  if (B.pField) msg('めくります');
}
function playerChoose() {
  return abortable(
    new Promise(res => {
      B.choose = res;
      B.sel = null;
    })
  );
}
async function playHand(e) {
  if (!B || !B.choose) return;
  const res = B.choose;
  B.choose = null;
  B.pHand.splice(B.pHand.indexOf(e), 1);
  B.sel = B.hover = null;
  toWorld(e.mesh);
  e.mesh.userData.front.material.emissive.setHex(0x1c1c1c);
  B.pField = e;
  await tween(e.mesh, {p: SLOT_P.clone().setY(0.06), q: qDown, s: sizeOf(e.id) * SLOT_S}, 460, {arc: 0.5});
  res(e);
}
async function flip(e) {
  if (!e) return;
  const p = e.mesh.position.clone();
  await tween(e.mesh, {p, q: qUp}, 560, {arc: 0.7});
  setBack(e.mesh, e.mesh.userData.id);
}
function tint(e, kind) {
  if (!e) return;
  const m = e.mesh.userData.front.material;
  if (kind === 'win') {
    m.emissive.setHex(0x3a3014);
    e.mesh.position.y += 0.02;
  } else if (kind === 'lose') {
    m.color.setHex(0x8c8c8c);
    m.emissive.setHex(0x222222);
  } else if (kind === 'sync') m.emissive.setHex(0x4a3a14);
}
function discard(e) {
  // 使い終わったカードは、2人共通の場所に散らかして置く（表向き）
  if (!e) return Promise.resolve();
  const m = e.mesh.userData.front.material;
  m.color.setHex(0xffffff);
  m.emissive.setHex(0x1c1c1c);
  B.disc.push(e);
  const n = B.disc.length;
  const p = new V3(DISC.x + rand(-0.9, 0.9), 0.012 + n * 0.004, DISC.z + rand(-1.7, 1.7));
  const qq = new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), rand(-Math.PI, Math.PI)).multiply(qUp);
  return tween(e.mesh, {p, q: qq, s: 0.85 * Math.max(0.7, Math.min(1.3, sizeOf(e.id)))}, 560, {arc: 0.6});
}
async function runMatch() {
  const cpu = S.cpu;
  B = {
    cpu,
    pDeck: shuffle(S.deck.filter(id => !isHalt(id))),
    cDeck: shuffle(cpu.deck.filter(id => id < N && !isHalt(id))),
    pHand: [],
    cHand: [],
    pScore: 0,
    cScore: 0,
    disc: [],
    draws: [],
    played: [],
    cPlayed: [],
    sel: null,
    hover: null,
    choose: null,
    rounds: [],
    asset0: assets(),
    agree0: agreement(),
    deck0: S.deck.slice(),
    top8: deckTop8(),
    hold95: ideal95()
  };
  $('#lobby').classList.add('hide');
  $('#hud').classList.remove('hide');
  $('#endBox').classList.add('hide');
  drawPlate(cpu);
  fontsFor(cpu.name + '対戦相手（CPU）').then(() => drawPlate(cpu));
  refreshBoards(true);
  needGloves();
  placeCpuGlove();
  if (gloveC) gloveC.visible = gloveC2.visible = true;
  scoreHUD();
  msg('カードを配っています…');
  const names = [...new Set([...S.deck, ...cpu.deck].map(fontText))].join('');
  fontsFor(names);
  await setCam('seat');
  await drawUp();
  if (tutDue('battle', 0)) {
    msg('');
    await abortable(tutShow('battle'));
  } // 閉じるまで、相手も出さない
  let rounds = 0;
  while (B.pScore < 3 && B.cScore < 3 && rounds < 300) {
    rounds++;
    if (cam.mode !== 'seat') await setCam('seat');
    await drawUp();
    const pCan = B.pHand.length > 0,
      cCan = B.cHand.length > 0;
    if (!pCan && !cCan) break;
    B.pField = B.cField = null;
    let cJob = Promise.resolve();
    if (cCan) {
      const ci = cpuChoose();
      cJob = delay(rand(700, 1700)).then(() => cpuPlace(ci));
    }
    if (pCan) {
      msg('');
      await playerChoose();
      if (!B.cField && cCan) msg('相手を待っています…');
    } else msg('あなたは出せるカードがありません', '相手に1点');
    await cJob;
    msg('');
    await setCam('top');
    await delay(150);
    const p = B.pField,
      c = B.cField;
    await Promise.all([flip(p), flip(c)]);
    if (p) B.played.push(p.id);
    if (c) {
      B.played.push(c.id);
      B.cPlayed.push(c.id);
    }
    let res;
    if (p && c) {
      if (p.id === c.id) {
        res = 'sync';
        B.draws.push(p.id);
        tint(p, 'sync');
        tint(c, 'sync');
        big('シンクロ！', 'sync');
        confetti();
        msg(`同じカード ${q(p.id)} がぶつかりました！ どちらも0点`, '対戦のあとで、このレアリティの順位を好きな位置に決められます');
      } else if (beats(p.id, c.id)) {
        res = 'p';
        B.pScore++;
        tint(p, 'win');
        tint(c, 'lose');
        msg('あなたに1点', '', true);
        cmpShow(q(p.id), q(c.id), true);
      } else {
        res = 'c';
        B.cScore++;
        tint(c, 'win');
        tint(p, 'lose');
        msg(`${B.cpu.name} に1点`);
        cmpShow(q(c.id), q(p.id), false);
      }
    } else if (p) {
      B.pScore++;
      tint(p, 'win');
      msg('相手は出せるカードがなかったので、あなたに1点', '', true);
    } else if (c) {
      B.cScore++;
      tint(c, 'win');
      msg(`あなたは出せるカードがなかったので、${B.cpu.name} に1点`);
    }
    B.rounds.push({p: p ? p.id : null, c: c ? c.id : null, r: res || (p ? 'p' : c ? 'c' : null)}); // ログの「出したカード」
    scoreHUD();
    await delay(res === 'sync' ? 2300 : 1500);
    cmpShow('');
    await Promise.all([discard(p), discard(c), setCam('seat')]);
  }
  const winner = B.pScore > B.cScore ? 'p' : B.cScore > B.pScore ? 'c' : null;
  const money = winner === 'p' ? randInt(45, 55) * 100 : randInt(9, 11) * 100,
    got = [...new Set(B.cPlayed)].filter(id => !owned(id));
  if (winner === 'p') confetti('near');
  else if (winner === 'c') confetti('cpu'); // まん中の白い「勝利！」は出さない（すぐ終わりの窓が出るため。v2.35）
  msg('');
  B.ending = true; // ここからは「リザルト」。やめても結果はそのまま
  S.fin = {winner, money, got};
  for (const k of FIN) S.fin[k] = B[k];
  save(); // ここでページを閉じても、「つづきから」で結果が入る（v3.46）
  // 終わりの窓は、①勝ち負けと点数と所持金 → ②もらったカード → ③大引け → ロビー、と1つずつ出す
  const m0 = S.money;
  if (!B.quit)
    await endStep(
      winner === 'p'
        ? B.pScore === 3 && B.cScore === 0
          ? 'Perfect!'
          : '勝利！' /* 3対0のときは Perfect!（v3.51。ユーザーの指定） */
        : winner === 'c'
          ? '敗北'
          : '勝ち負けなし',
      `<p class="num">${B.pScore} 対 ${B.cScore}${winner ? '' : '　札が尽きて同点'}</p><p class="moneyLine">所持金<b class="me num" data-delta="${money}">+${fmt(money)}</b><b class="num" data-total="${m0}">${fmt(m0)}</b></p>`,
      '次へ'
    );
  const toDeck = new Set(); // もらったカードのうち、クリックして編成（デッキに入れる）と決めたもの
  if (!B.quit)
    await endStep(
      'もらったカード',
      got.length
        ? `<p>相手が場に出したカードのうち、持っていなかった${got.length}枚が手元に入りました</p><div class="endCards"></div><p class="endHint"><svg viewBox="0 0 30 22" aria-hidden="true"><path d="M3 19 L15 4 L27 19" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>クリックで編成</p>`
        : '<p>相手が場に出したカードは、どれも持っているカードでした</p>',
      '次へ',
      box => {
        const host = box.querySelector('.endCards');
        if (!host) return;
        const all = document.createElement('button');
        all.className = 'btn line';
        all.textContent = 'すべて編成';
        $('#endExtra').appendChild(all);
        const figs = got.map((id, k) => {
          const f = document.createElement('figure');
          f.style.animationDelay = k * 0.12 + 's';
          f.tabIndex = 0;
          f.setAttribute('role', 'button');
          f.setAttribute('aria-pressed', 'false');
          f.setAttribute('aria-label', `${nameOf(id)}を編成`);
          f.appendChild(cardCanvas(id, false, 96));
          const cap = document.createElement('figcaption');
          cap.textContent = '編成済み';
          f.appendChild(cap);
          const set = on => {
            if (on) toDeck.add(id);
            else toDeck.delete(id);
            f.classList.toggle('sel', on);
            f.setAttribute('aria-pressed', on);
            all.textContent = toDeck.size === got.length ? 'すべて解除' : 'すべて編成';
          };
          f.onclick = () => set(!toDeck.has(id));
          f.onkeydown = e => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              set(!toDeck.has(id));
            }
          };
          host.appendChild(f);
          return set;
        });
        all.onclick = () => {
          const on = toDeck.size !== got.length;
          figs.forEach(set => set(on));
        }; // 全部編成しているときは、すべて解除
      }
    );
  const {news, prev} = await settleMarket(winner);
  S.prev = prev; // 大引けの値動き（▲▼）は、対戦の前の順位とくらべる
  const mine = id => owned(id) || got.includes(id),
    hit = ids => (ids.some(mine) ? ' class="hit"' : ''); // 自分の持っているカードに影響があったものは、薄い赤で囲む
  const lines = endLines(winner);
  B.logLines = lines.map(([t, ids]) => ({t, hit: ids.some(mine)}));
  B.logNews = logNewsOf(news, mine); // ログの「大引けの記録」
  const deckRows = [...S.deck]
    .sort((a, b) => rkey(a) - rkey(b))
    .map(id => rowHTML(id, false))
    .join('');
  const quit = B.quit,
    end3 =
      lines.map(([t, ids]) => `<p${hit(ids)}>${esc(t)}</p>`).join('') +
      (news.length
        ? `<ul class="endNews">${news.map(n => `<li${hit(n.ids || [])}><b class="${n.kind === 'up' ? 'up' : n.kind === 'down' ? 'down' : ''}">${n.kind === 'sync' ? 'シンクロ' : '速報'}</b>${esc(n.text)}</li>`).join('')}</ul>`
        : '<p>ほかに大きな動きはありませんでした</p>') +
      `<div class="endDeck"><div class="h">あなたのデッキの値動き</div><div class="list">${deckRows}</div></div>`;
  finishState(winner, money, got, news, prev, toDeck); // 大引けの窓を出す前に、全部セーブしておく（v3.46）
  if (!quit) await endStep('大引け', end3, 'ロビーへ', box => box.classList.add('wide'));
  finishUI();
}
const FIN = ['cpu', 'pScore', 'cScore', 'draws', 'played', 'cPlayed', 'rounds', 'asset0', 'agree0', 'deck0', 'top8', 'hold95']; // 対戦の結果を出すのに要るもの
const endLines = winner => [
  [
    winner === 'p'
      ? `あなたのデッキのカードの価値が、相場で +${WIN_UP} 上がりました`
      : winner === 'c'
        ? `${B.cpu.name} のデッキのカードの価値が、相場で +${WIN_UP} 上がりました`
        : 'デッキのカードの価値は上がりません',
    winner === 'p' ? S.deck : winner === 'c' ? B.cpu.deck : []
  ],
  [`場に出したカードの価値が、1回出すごとに ${DOWN} 下がりました`, B.played]
]; // 「-20 下がる」は向きが二重になって紛らわしいので、符号を付けずに「20 下がる」
// 終わりの窓の途中でページを閉じていた：つづきからで、残りの計算をしてロビーへ（v3.46）
async function finResume() {
  const f = S.fin;
  setCam('lobby');
  B = {...f, pHand: [], cHand: [], disc: [], sel: null, hover: null, choose: null, ending: true, quit: true};
  try {
    const {news, prev} = await settleMarket(f.winner),
      mine = id => owned(id) || f.got.includes(id);
    S.prev = prev;
    B.logLines = endLines(f.winner).map(([t, ids]) => ({t, hit: ids.some(mine)}));
    B.logNews = logNewsOf(news, mine);
    finishState(f.winner, f.money, f.got, news, prev);
  } catch (e) {
    console.error(e);
    B = null;
    closeModal();
    load();
    delete S.fin;
    save();
    showLobby('home');
    return;
  }
  finishUI();
  toastLater('前回の対戦の結果を反映しました');
}
// 一時停止：対戦中もリザルト中も使える。対戦中にやめると対戦を始める前に戻り、リザルト中にやめると結果はそのままでロビーへ
function setPause(on) {
  paused = !!on && !!B;
  document.body.classList.toggle('paused', paused);
  $('#pauseOv').classList.toggle('hide', !paused);
  if (!paused) return;
  $('#pauseText').innerHTML =
    B.stale && !B.ending
      ? '別のタブで先に進んだので、<br>この対戦の結果は残りません'
      : B.ending
        ? 'やめても結果はそのままで、ロビーへ戻ります'
        : 'やめると、この対戦はなかったことになり、対戦を始める前に戻ります（相場もお金もカードも変わりません）';
  $('#pauseQuit').innerHTML = B.ending ? 'ロビーへ' : '対戦を<wbr>やめる';
  $('#pauseGo').focus();
}
$('#pauseBtn').onclick = () => setPause(true);
$('#pauseGo').onclick = () => setPause(false);
$('#pauseQuit').onclick = () => {
  if (!B) return;
  setPause(false);
  if (B.ending) {
    B.quit = true;
    if (endStepDone) endStepDone('quit');
    return;
  } // 結果はそのまま：残りの窓を飛ばしてロビーへ
  abortAll(); // 対戦の途中：待っているものをすべて打ち切る → runMatch の catch で片づけてロビーへ
};
let endStepDone = null;
function endStep(title, html, btn, after) {
  // 終わりの窓を1段ずつ出す。中身は少しずつ現れ、お金は0から数え上げる
  return new Promise(res => {
    const box = $('#endBox');
    $('#endTitle').textContent = title;
    $('#endSub').innerHTML = html;
    $('#toClose').textContent = btn;
    $('#endExtra').innerHTML = '';
    box.classList.remove('hide', 'stepIn', 'wide');
    void box.offsetWidth;
    box.classList.add('stepIn');
    if (after) after(box);
    const d = box.querySelector('[data-delta]'),
      tot = box.querySelector('[data-total]'); // 所持金：＋の金額が減っていき、そのぶん所持金が増える。＋が0になったら（＋◦）と出す
    if (d && tot) {
      const dm = +d.dataset.delta,
        m0 = +tot.dataset.total,
        t0 = gameNow + 700,
        tick = () => {
          const t = gameNow,
            k = Math.max(0, Math.min(1, (t - t0) / 1300)),
            e = 1 - (1 - k) ** 3,
            moved = Math.round((dm * e) / 100) * 100;
          d.textContent = k < 1 ? '+' + fmt(dm - moved) : `(+${fmt(dm)})`;
          tot.textContent = fmt(m0 + moved);
          if (k < 1) requestAnimationFrame(tick);
        };
      requestAnimationFrame(tick);
    }
    $('#toClose').focus();
    const done = v => {
      $('#toClose').onclick = null;
      endStepDone = null;
      box.classList.add('hide');
      res(v);
    };
    $('#toClose').onclick = () => done();
    endStepDone = done; // 一時停止から「やめる」と 'quit' で閉じる
  });
}
function cleanupBattle() {
  if (!B) return;
  for (const e of [...B.pHand, ...B.cHand]) disposeCard(e.mesh);
  for (const e of B.disc) disposeCard(e.mesh);
  for (const e of [B.pField, B.cField]) if (e && !B.disc.includes(e)) disposeCard(e.mesh); // 場に出ていたカード（対戦の途中でやめたとき）
  tweens.length = 0;
  timers.length = 0;
  conf.visible = false;
  confT = 0;
  $('#big').className = '';
  $('#big').textContent = '';
  msg('');
  paused = false;
  document.body.classList.remove('paused');
  $('#pauseOv').classList.add('hide');
  setPile('p', 0);
  setPile('c', 0);
  setPileCount('p', 0);
  setPileCount('c', 0);
  clearTex();
  if (gloveC) gloveC.visible = gloveC2.visible = false;
  B.pHand = [];
  B.cHand = [];
  B.disc = [];
  cmpShow('');
}
function startMatch() {
  if (deckBad()) return;
  S.deck = S.deck.filter(owned);
  runMatch().catch(err => {
    if (err !== ABORT) console.error(err);
    cleanupBattle();
    B = null;
    $('#hud').classList.add('hide');
    $('#endBox').classList.add('hide');
    closeModal();
    if (err !== ABORT) delete S.fin;
    showLobby(err === ABORT ? undefined : 'home');
  }); // やめたときは対戦を始める前に戻る（相場もお金もカードも変わらない）
}
