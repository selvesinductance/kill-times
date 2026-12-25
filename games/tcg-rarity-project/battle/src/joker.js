// ジョーカーとかけら

// ジョーカー（v3.52。ユーザーの指定）：パックでダブるたびに、お金のほかにかけらが1つ。かけらが JK_N 個でジョーカー1枚。リピートミッションの報酬もジョーカー。図鑑で、持っていないカードを選ぶともらえる
const JK_N = 10;
let jkGot = 0; // jkGot：パックを閉じたときに知らせる枚数
function addShard() {
  if (++S.shard < JK_N) return;
  S.shard -= JK_N;
  S.joker++;
  jkGot++;
}
const jkHTML = () =>
  `<span class="jk"><span role="img" aria-label="ジョーカーのかけら ${S.shard}つ。${JK_N}個でジョーカー1枚" title="ジョーカーのかけら（${JK_N}個でジョーカー1枚）">${svg('puzzle', 20)}<b>${S.shard}</b><i>/ ${JK_N}</i></span><span role="img" aria-label="ジョーカー ${S.joker}枚" title="ジョーカー">${svg('spade', 20)}<b>${S.joker}</b></span></span>`; // 持っている数。出すのは図鑑と、市場のパックの枠だけ
async function jokerUse(id) {
  if (owned(id)) return;
  if (!S.joker) {
    toast('ジョーカーを持っていると、ここからカードをもらえる');
    return;
  }
  if (
    !(await confirmBox('このカードをもらいますか？', `ジョーカーを1枚使います（持っているのは${S.joker}枚）。`, 'もらう')) ||
    !S.joker ||
    owned(id)
  )
    return;
  S.joker--;
  addOwned(id);
  repAdd('r2', 1);
  S.stats.jkUse = 1;
  save();
  checkAch();
  renderLobby();
  showCard(id);
}
