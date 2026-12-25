// 試験用の窓口（__dbg）

window.__dbg = {
  get VS() {
    return VS;
  },
  vsPress,
  get RH() {
    return RH;
  },
  rhThin,
  cam,
  camera,
  lookQ,
  forceEv: k => {
    let ev = null;
    for (let i = 0; i < 400 && !(ev && ev.kind === k); i++) ev = rollEvent();
    S.next = {burst: false, ev};
    S.mnews = makeNews(S.next);
    save();
    return ev;
  }, // 試験用：次の大引けの急変を決める
  sim: async (w = 'p') => {
    B = {
      cpu: S.cpu,
      played: [],
      draws: [],
      cPlayed: [],
      pHand: [],
      cHand: [],
      pScore: w === 'p' ? 3 : 0,
      cScore: w === 'c' ? 3 : 0,
      rounds: [],
      logLines: [],
      logNews: [],
      asset0: assets(),
      agree0: agreement(),
      disc: [],
      deck0: S.deck.slice(),
      top8: deckTop8(),
      hold95: ideal95()
    };
    const r = await settleMarket(w);
    B.logNews = logNewsOf(r.news, owned);
    finishState(w, 0, [], r.news, r.prev);
    finishUI();
    return r.news.map(n => n.text);
  }, // 試験用：対戦をせずに大引けだけ
  get wall() {
    return tw && {off: tw.off, vel: tw.vel};
  },
  get intel() {
    return S.intel;
  },
  get S() {
    return S;
  },
  ach: () => {
    checkAch();
    renderLobby();
    return Object.fromEntries(Object.entries(S.ach).map(([k, v]) => [k, v.g ? 'got' : 'ready']));
  }, // 試験用：セーブの中身と、実績の判定
  get cHand() {
    return B
      ? B.cHand.map(e => [
          e.id,
          +e.mesh.scale.x.toFixed(3),
          e.mesh.userData.back && e.mesh.userData.back.material !== backMat ? 'そのカードの裏' : 'ふつうの裏'
        ])
      : [];
  }, // 試験用：相手の手札（番号・大きさ・裏）
  get st() {
    return {
      N,
      halt: {...S.halt},
      rev: S.rev,
      ipo: Object.keys(S.ipo).map(Number),
      listed: S.listed.length,
      deck: S.deck.slice(),
      usable: deckUsable()
    };
  },
  rank: id => rankOf(id),
  val: id => S.v[id],
  card: id => CARDS[id],
  order: () => order().slice(),
  beats: (a, b) => beats(a, b),
  get blur() {
    return blurAmt;
  },
  get inBattle() {
    return !!B;
  },
  get hand() {
    return B && B.pHand.length ? handTargets().map(t => [innerWidth / 2 + t.p.x, innerHeight / 2 - t.p.y - handLayer.position.y]) : [];
  },
  get choosing() {
    return !!(B && B.choose);
  },
  get sel() {
    return B && B.sel ? B.pHand.indexOf(B.sel) : -1;
  },
  get hover() {
    return B && B.hover ? B.pHand.indexOf(B.hover) : -1;
  },
  conf: (w = 'near') => confetti(w),
  get money() {
    return S.money;
  },
  get match() {
    return S.match;
  },
  get paused() {
    return paused;
  },
  get gameNow() {
    return gameNow;
  },
  get qz() {
    return QZ && !QZ.lock ? (rankOf(QZ.a) < rankOf(QZ.b) ? 0 : 1) : -1;
  },
  get next() {
    return S.next;
  },
  get mnews() {
    return S.mnews;
  },
  packArt: (v, hx = 0.35, hy = 0.3) => {
    PACK_V = v;
    packArtP = null;
    return packArt().then(cv => packSheen(cv, hx, hy).toDataURL('image/png'));
  }
}; // 確認用
