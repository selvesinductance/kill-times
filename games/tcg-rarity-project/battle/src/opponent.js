// カードを手に入れる、相手（CPU）と市場の5枚を決める

function addOwned(id) {
  if (!S.ownedSet.has(id)) {
    S.ownedSet.add(id);
    S.owned.push(id);
    S.gotAt[id] = S.match;
  }
  if (!S.dex.includes(id)) S.dex.push(id);
}

function makeCPU() {
  const g = randInt(0, BASE_G - 1);
  const pool = [];
  for (let i = 0; i < N; i++) if (CARDS[i][3] === g) pool.push(i);
  const rname = nameOf(pick(pool));
  const size = randInt(8, 100),
    fav = Math.min(pool.length, Math.round(size * 0.2));
  const deck = new Set(shuffle(pool.slice()).slice(0, fav));
  while (deck.size < size) deck.add(randInt(0, N - 1));
  const smart = Math.random();
  const asset = Math.round((20000 + 600000 * Math.pow(0.75 * smart + 0.25 * Math.random(), 1.6)) / 100) * 100;
  return {name: rname + pick(SURN), icon: [...rname][0], g, deck: [...deck], smart, asset};
}
const JOKER = -1,
  JOKER_PRICE = 20000; // 市場の5枚に並ぶジョーカーの番号と値段（v3.53。ユーザーの指定）
const newShop = () => {
  const s = new Set();
  for (let t = 0; s.size < 5 && t < 500; t++) {
    const id = randInt(JOKER, N - 1);
    if (id === JOKER || !isHalt(id)) s.add(id);
  }
  return [...s];
}; // ジョーカーも、ほかのカード1種類と同じ確率で出る。 // 取引停止中のカードは並ばない
