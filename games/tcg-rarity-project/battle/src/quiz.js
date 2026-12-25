// 相場当て

// 相場当て：全画面。2枚のうち相場で上なのはどちらか。間違えたら終わり。n問続けて当てると 100+200+…+100n（6.9）
let QZ = null;
const quizEl = $('#quiz');
function startQuiz() {
  if (QZ) clearTimeout(QZ.t);
  QZ = {n: 0, earned: 0};
  lobbyEl.classList.add('hide');
  quizEl.classList.remove('hide');
  $('#qzEnd').classList.add('hide');
  nextQ();
}
function nextQ() {
  const o = order(),
    a = pick(o);
  let b;
  do b = pick(o);
  while (b === a); // 取引停止中のカードは出さない
  Object.assign(QZ, {a, b, lock: false});
  const ph = isPhone(),
    w = ph ? 150 : 210;
  $('#qzAsk').classList.remove('hide');
  $('#qzCards').classList.remove('hide');
  $('#qzMsg').classList.remove('hide');
  $('#qzMsg').className = 'qzMsg';
  $('#qzMsg').textContent = '';
  $('#qzCards').innerHTML = [a, b]
    .map(
      (id, k) =>
        `<button class="qzc" data-qz="${k}" aria-label="${esc(nameOf(id))}のほうが上"><span class="cvw" data-qcv="${id}"></span><span class="nm">${esc(nameOf(id))}</span><span class="rk"></span><kbd>${k ? '→' : '←'}</kbd></button>`
    )
    .join('');
  $('#qzCards')
    .querySelectorAll('[data-qcv]')
    .forEach(el => el.appendChild(cardCanvas(+el.dataset.qcv, true, w))); // 裏の価値と順位は隠す
  quizInfo();
}
function quizInfo() {
  $('#qzInfo').innerHTML = `<span>続けて正解<b>${QZ.n}問</b></span><span>次に当たると<b>+${fmt(100 * (QZ.n + 1))}</b></span>`;
}
function answerQ(k) {
  if (!QZ || QZ.lock) return;
  QZ.lock = true;
  const me = k ? QZ.b : QZ.a,
    ot = k ? QZ.a : QZ.b,
    ok = rankOf(me) < rankOf(ot);
  const bs = $('#qzCards').querySelectorAll('.qzc');
  bs.forEach((b, i) => {
    const id = i ? QZ.b : QZ.a;
    b.classList.add('shown');
    b.querySelector('.rk').textContent = `${rankTxt(id)}`;
  });
  bs[k].classList.add(ok ? 'ok' : 'ng');
  if (!ok) bs[1 - k].classList.add('ok');
  const msg = $('#qzMsg');
  if (ok) {
    QZ.n++;
    const g = 100 * QZ.n;
    QZ.earned += g;
    S.money += g;
    S.stats.shopUse = 1;
    earn(g);
    save(); // 所持金の表示は、終わったときにまとめて動かす（v2.53）
    msg.className = 'qzMsg ok';
    msg.textContent = `正解！ +${fmt(g)}`;
    quizInfo();
    QZ.t = setTimeout(nextQ, 1100);
  } else {
    msg.className = 'qzMsg ng';
    msg.textContent = 'ざんねん';
    QZ.t = setTimeout(quizEnd, 1400);
  }
}
function quizEnd() {
  if (!QZ || QZ.ended) return;
  clearTimeout(QZ.t);
  QZ.ended = true;
  const best = S.stats.quizBest || 0,
    rec = QZ.n > best;
  if (rec) S.stats.quizBest = QZ.n;
  S.stats.quizPlays = (S.stats.quizPlays || 0) + 1;
  save();
  QZ.lock = true;
  $('#qzAsk').classList.add('hide');
  $('#qzCards').classList.add('hide');
  $('#qzMsg').classList.add('hide');
  const e = $('#qzEnd');
  e.classList.remove('hide');
  // 終わりの窓は、対戦の終わりの窓に似せる：大きな見出し・記録・「所持金　+600　合計」（＋が0へ減るぶん合計が増え、止まると（+600））・ボタン（v2.54）
  e.innerHTML = `<div class="qzT">${QZ.n ? `${QZ.n}問連続正解！` : 'ざんねん'}</div><div class="qzS"><p class="num">${rec ? '<b class="me">いちばん長い記録！</b>' : `いちばん長い記録 ${Math.max(best, QZ.n)}問`}</p><p class="moneyLine" id="qzMoneyEnd"></p></div><div class="ovf"><button class="btn pri" id="qzAgain">もう一度</button><button class="btn line" id="qzBack">市場へ戻る</button></div>`;
  e.classList.remove('stepIn');
  void e.offsetWidth;
  e.classList.add('stepIn');
  pmInit(S.money - QZ.earned, '#qzMoneyEnd');
  if (QZ.earned) pmAdd(QZ.earned, 700);
  else $('#qzMoneyEnd').innerHTML = `所持金<b class="pl">(+0)</b><b>${fmt(S.money)}</b>`;
  quizInfo();
  setTimeout(() => $('#qzAgain').focus(), 50);
}
function quizClose() {
  if (QZ) clearTimeout(QZ.t);
  QZ = null;
  PM = null;
  quizEl.classList.add('hide');
  lobbyEl.classList.remove('hide');
  checkAch();
  renderLobby();
}
quizEl.addEventListener('click', e => {
  const c = e.target.closest('[data-qz]');
  if (c) {
    answerQ(+c.dataset.qz);
    return;
  }
  if (e.target.closest('#qzQuit')) {
    if (QZ && !QZ.ended) quizEnd();
    else quizClose();
    return;
  }
  if (e.target.closest('#qzAgain')) {
    startQuiz();
    return;
  }
  if (e.target.closest('#qzBack')) quizClose();
});
addEventListener('keydown', e => {
  if (quizEl.classList.contains('hide') || !QZ || QZ.lock) return;
  if (e.key === 'ArrowLeft' || e.key === '1') answerQ(0);
  else if (e.key === 'ArrowRight' || e.key === '2') answerQ(1);
});
