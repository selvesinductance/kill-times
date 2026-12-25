// 説明の窓とチュートリアル

// 説明の窓：見出しと文だけ。ボタンか、窓の外を押すと閉じる（v3.12）。lines は1行ずつの配列。行の中の | は、狭い画面で折り返してよいところ
function infoBox(title, lines, ok = 'わかった') {
  const text = lines
    .map(
      l =>
        `<span class="ln">${l
          .split('|')
          .map(t => `<span>${esc(t)}</span>`)
          .join('')}</span>`
    )
    .join('');
  return new Promise(res => {
    openModal(`<div class="ibx"><h3>${esc(title)}</h3><p>${text}</p><button class="btn pri" id="ibOk">${esc(ok)}</button></div>`);
    const m = $('#modal'),
      bg = e => {
        if (e.target === m) done();
      },
      done = () => {
        m.removeEventListener('click', bg);
        closeModal();
        res();
      };
    $('#ibOk').onclick = done;
    m.addEventListener('click', bg);
  });
}

// チュートリアルの窓（v3.20）。どれも、本当に最初の1回だけ出す。印は S.stats.tut（ふつうのリセットでは残り、完全リセットで消える）。前から遊んでいる人（対戦した数が1以上のセーブ）には出さない
const TUT = {
  battle: ['カードバトル', ['ルールは簡単。', '価値が高くてレアなカードが強い！', 'これは強そう！と思ったカードを|出してみよう！']], // 最初の対戦で、手札が配られたとき
  after: ['納得いった？', ['対戦お疲れ様！', '次は何をしたい？', 'やることに行き詰ったら、|実績を見てみよう！']] // 最初の対戦が終わって、ロビーに戻ったとき
};
const tutDue = (k, n) => !(S.stats.tut || {})[k] && st('matches') === n; // n：対戦した数がいくつのときに出すか
async function tutShow(k) {
  await infoBox(...TUT[k]);
  S.stats.tut = Object.assign({}, S.stats.tut, {[k]: 1});
}
