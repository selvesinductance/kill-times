// 対人モード

// 1台を2人で同時に見る。横長の画面は左右の2画面（めくるときは1つに合わさる）、縦長の画面は机を真上から見て向かい合わせ。
// 対人のあいだは、S を対人用のもの（vsState）に差し替える。1人用の相場・カード・お金・実績とはまざらず、セーブもしない。
// 番号は 0＝1P（手前の席。横から見ると左）、1＝2P（奥の席）
let VS = null;
const vsHomeBlur = () => (innerHeight > innerWidth ? 0.3 : 0.45); // 対人のホームだけ、モニターの文字が読めるところまで背景のぼかしを弱める（ほかは 1）。縦長の画面はモニターが小さく写るので、もっと弱く（v3.43）
const vsEl = $('#vs'),
  vsFace = () => innerHeight > innerWidth,
  vsS = [...vsEl.querySelectorAll('.vS')];
const VS_DZ = 0.54,
  VSLOT = [new V3(0, 0.06, TABLE_Z + VS_DZ), new V3(0, 0.06, TABLE_Z - VS_DZ)],
  VS_KEYS = [
    ['1', '2', '3', '4'],
    ['7', '8', '9', '0']
  ];
const VS_ARW =
  '<svg viewBox="0 0 30 22" aria-hidden="true"><path d="M3 3 L15 18 L27 3" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const qYaw = a => new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), a);
const vsYaw = s => qYaw(vsFace() ? (s ? Math.PI : 0) : Math.PI / 2); // カードの向き：向かい合わせでは持ち主のほう、2画面では1つに合わせた画面で読める向き
const chair2 = chair.clone();
chair2.position.set(-chair.position.x, chair.position.y, TABLE_Z * 2 - chair.position.z);
chair2.rotation.y = chair.rotation.y + Math.PI;
chair2.visible = false;
scene.add(chair2); // 1Pの椅子
const vsMon = new THREE.Group();
vsMon.visible = false;
hall.add(vsMon); // 段差の下の床に立てる可動モニター（86型くらい）。床の側に入れて、ほかの背景と同じだけぼかす
const vsMonTex = canvasTex(1024, 576, (x, w, h) => {
  x.fillStyle = '#fff';
  x.fillRect(0, 0, w, h);
});
{
  const F = FLOOR_Y,
    SW = 19,
    SH = (SW * 9) / 16,
    Y0 = F + 8.8,
    dk = std(0x2a2e35, {roughness: 0.45, metalness: 0.3}),
    rb = std(0x0e0f11, {roughness: 0.9}),
    g = new THREE.Group();
  g.position.set(-30, 0, TABLE_Z);
  g.rotation.y = Math.PI / 2;
  vsMon.add(g);
  const box = (w, h, d, x, y, z, m) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    b.position.set(x, y, z);
    g.add(b);
  };
  box(SW + 0.5, SH + 0.5, 0.7, 0, Y0 + SH / 2, 0, rb);
  const sc = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({map: vsMonTex}));
  sc.position.set(0, Y0 + SH / 2, 0.36);
  g.add(sc);
  for (const s of [-1, 1]) {
    const px = s * 2.7,
      top = Y0 + SH * 0.7;
    box(0.8, top - F - 1, 0.8, px, (top + F + 1) / 2, -0.9, dk);
    box(0.95, 0.7, 7.4, px * 1.7, F + 1.15, -0.4, dk);
    for (const z of [-3.6, 2.8]) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.4, 16), rb);
      w.rotation.z = Math.PI / 2;
      w.position.set(px * 1.7, F + 0.5, z);
      g.add(w);
    }
  }
  box(2.7 * 1.7 * 2, 0.7, 0.95, 0, F + 1.15, -0.9, dk);
  box(6, 0.5, 0.6, 0, Y0 - 1.2, -0.9, dk);
  const L = sun.target.position.clone().sub(sun.position).normalize(),
    pj = (x, y, z) => {
      const k = (F - y) / L.y;
      return new THREE.Vector2(x + L.x * k, -(z + L.z * k));
    },
    w = SW / 2 + 0.25; // 影の計算の範囲の外なので、光の向きに合わせた板で描く
  const sh = new THREE.Mesh(
    new THREE.ShapeGeometry(
      new THREE.Shape([
        pj(-30, Y0 - 0.3, TABLE_Z - w),
        pj(-30, Y0 - 0.3, TABLE_Z + w),
        pj(-30, Y0 + SH + 0.3, TABLE_Z + w),
        pj(-30, Y0 + SH + 0.3, TABLE_Z - w)
      ])
    ),
    new THREE.MeshBasicMaterial({color: 0x2a2116, transparent: true, opacity: 0.34, depthWrite: false})
  );
  sh.rotation.x = -Math.PI / 2;
  sh.position.y = F + 0.04;
  vsMon.add(sh);
}
function vsMonDraw() {
  const {ctx: x} = vsMonTex.userData,
    A = '強そうなカードを',
    B2 = 'あてろ！';
  fontsFor(A + B2).then(() => {
    x.fillStyle = '#fff';
    x.fillRect(0, 0, 1024, 576);
    x.fillStyle = '#1B1B1F';
    x.textAlign = 'center';
    x.textBaseline = 'alphabetic';
    x.font = `900 112px ${JP}`;
    x.fillText(A, 512, 252);
    x.fillText(B2, 512, 409);
    vsMonTex.needsUpdate = true;
  });
}
const vsRig = [0, 1].map(s => {
  const g = new THREE.Group(),
    r = new THREE.Group();
  g.add(r);
  r.position.copy(cpuRig.position);
  r.rotation.copy(cpuRig.rotation);
  if (!s) {
    g.rotation.y = Math.PI;
    g.position.z = TABLE_Z * 2;
  }
  g.visible = false;
  scene.add(g);
  return {g, r, cards: []};
}); // 2画面で、向かいに見える相手の手袋とカードの裏
function vsRigUpdate(s) {
  // 手札の枚数だけ、カードの裏を扇に広げる
  const R = vsRig[s],
    M = VS.m,
    ids = M ? M.hand[s].filter(Boolean).map(e => e.id) : [];
  R.cards.forEach(disposeCard);
  needGloves();
  if (gloveC && !R.gl) {
    placeCpuGlove();
    R.gl = [gloveC, gloveC2].map(m => {
      const c = m.clone();
      c.visible = true;
      R.r.add(c);
      return c;
    });
  }
  R.cards = ids.map((id, i) => {
    const c = makeCard(null),
      k = 1 + (sizeOf(id) - 1) * 0.3,
      d = (CH * CPU_CS * k) / 2 + 0.03,
      th = (i - (ids.length - 1) / 2) * 0.5;
    setBack(c, id);
    c.position.set(CPU_PIV.x - Math.sin(th) * d, CPU_PIV.y + Math.cos(th) * d, 0.006 + i * 0.006);
    c.rotation.z = th;
    c.scale.setScalar(CPU_CS * k);
    R.r.add(c);
    return c;
  });
}
function vsState(one) {
  return {
    v: standardValues(),
    heat: new Array(N).fill(0),
    cool: new Array(N).fill(0),
    prev: null,
    owned: [],
    ownedSet: new Set(),
    deck: [],
    dex: [],
    money: 0,
    match: 0,
    phase: 'vs',
    settings: one.settings,
    halt: {},
    rev: 0,
    ipo: {},
    listed: [],
    log: [],
    ach: {},
    stats: {},
    rep: {},
    ideal: [],
    combos: [],
    mnews: [],
    intel: [],
    shop: [],
    cpu: null
  };
}
const vsDeal = () => [0, 1].map(() => shuffle(Array.from({length: N}, (_, i) => i)).slice(0, 100)); // 100枚ずつを別々に選ぶので、同じカードが2人に入ることもある
function vsEnter() {
  // タイトルから入るたびに、標準の並びと新しい100枚ずつから始まる
  const one = S;
  setListed([]);
  S = vsState(one);
  touch();
  VS = {one, deck: vsDeal(), keep: [true, false], split: 0, m: null};
  vsMonDraw();
  chair2.visible = vsMon.visible = true;
  plate.visible = false;
  handLight.intensity = 0;
  /* めくった2枚にカメラが近いので、白く飛ばないように */ if (gloveC) gloveC.visible = gloveC2.visible = false;
  blurAmt = vsHomeBlur();
  $('#title').classList.add('hide');
  vsEl.classList.remove('hide');
  $('#vSet svg').outerHTML = svg('settings', 24);
  vsHome();
  camJump();
}
function vsExit() {
  vsClean();
  const one = VS.one;
  VS = null;
  setListed(one.listed);
  S = one;
  touch();
  themeSet();
  chair2.visible = vsMon.visible = false;
  plate.visible = true;
  handLight.intensity = 0.95;
  blurAmt = 0;
  vsEl.classList.add('hide');
  showTitle();
  camJump();
}
function camJump() {
  applyCamTarget();
  cam.pos.copy(cam.tPos);
  if (cam.tLook) cam.tQuat.copy(lookQ(cam.tPos, cam.tLook));
  cam.quat.copy(cam.tQuat);
  cam.fov = cam.tFov;
}
const vsShow = (...on) =>
  ['vHome', 'vPause', 'vScore', 'vMid', 'vR', 'vW'].forEach(id => $('#' + id).classList.toggle('hide', !on.includes(id)));
function vsHome() {
  VS.m = null;
  vsS.forEach(e => e.classList.add('hide'));
  vsShow('vHome');
  vsEl.classList.remove('rev');
  cam.mode = 'vsSide';
  applyCamTarget();
  vsLayout();
  $('#vGo').focus({preventScroll: true});
}
function vsLayout() {
  // 画面の形に合わせて、並べ方とカードの大きさを決める
  if (!VS) return;
  const f = vsFace(),
    W = innerWidth,
    H = innerHeight;
  vsEl.classList.toggle('face', f);
  vsEl.classList.toggle('split', !f);
  vsEl.classList.toggle('low', f && H < 660);
  const g = f ? (W < 760 ? 6 : 14) : 10,
    w = Math.floor(
      f
        ? Math.min((W - 28 - g * 3) / 4, (H / 2 - (H < 660 ? 190 : 209)) / 1.4, 150)
        : Math.min((W / 2 - 36 - g * 3) / 4, (H * 0.28) / 1.4, 190)
    );
  vsEl.style.setProperty('--vg', g + 'px');
  vsEl.style.setProperty('--vw', w + 'px');
  if (VS.w !== w) {
    VS.w = w;
    if (VS.m)
      VS.m.hand.flat().forEach(e => {
        if (e && e.el) {
          e.el.querySelector('.cv').replaceWith(cardCanvas(e.id, true, w));
          nmWrap([e.el.querySelector('.nm')]);
        }
      });
  }
  if (VS.m && VS.f != null && VS.f !== f && VS.m.ph) {
    // 対戦の途中で画面の向きを変えた
    const M = VS.m,
      up = M.ph === 'rev';
    VS.sp = null;
    VS.split = up || f ? 0 : 1;
    cam.mode = up ? 'vsTop' : 'vsTable';
    camJump();
    $('#vMid').classList.toggle('hide', up || f);
    M.field.forEach((e, s) => {
      if (e && !busy(e.mesh)) e.mesh.quaternion.copy(vsYaw(s)).multiply(e.up ? qUp : qDown);
      vsSh[s].quaternion.copy(vsYaw(s)).multiply(qUp);
    });
    const g = M.field.find(e => e && e.win);
    if (g) vsGlow.quaternion.copy(g.mesh.quaternion);
  }
  VS.f = f;
  if (VS.m && VS.m.lab) VS.m.lab();
  vsWinPos();
}
addEventListener('resize', vsLayout);
function vsScore() {
  const d = n => '●'.repeat(n) + '○'.repeat(Math.max(0, 3 - n));
  $('#vScore')
    .querySelectorAll('i')
    .forEach((e, i) => {
      e.textContent = d(VS.m.sc[i]);
    });
  setPile('p', VS.m.deck[0].length);
  setPile('c', VS.m.deck[1].length);
}
function vsMsg(s, t) {
  const e = vsS[s].querySelector('.vmsg');
  e.textContent = t;
  e.style.visibility = t ? '' : 'hidden';
}
const VS_PICK = '出したいカードを選べ！',
  VS_AGAIN = () => (vsFace() && TOUCH ? 'もう一度タップで出す' : 'もう一度押して出す');
function vsDraw(s) {
  // 空いている所に、山札から1枚ずつ。場所（キー）は出すまで変わらない
  const M = VS.m,
    H = vsS[s].querySelector('.vH'),
    nm = [];
  for (let k = 0; k < 4; k++) {
    if (M.hand[s][k] || !M.deck[s].length) continue;
    const id = M.deck[s].pop(),
      el = document.createElement('button'),
      n = document.createElement('span');
    el.className = 'vC in';
    el.dataset.s = s;
    el.dataset.k = k;
    el.setAttribute('aria-label', nameOf(id));
    el.innerHTML = VS_ARW + `<kbd>${VS_KEYS[s][k]}</kbd>`;
    el.style.animationDelay = k * 60 + 'ms';
    el.style.animationFillMode = 'backwards';
    n.className = 'nm';
    n.textContent = nameOf(id);
    el.append(cardCanvas(id, true, VS.w), n);
    const old = H.children[k];
    if (old) old.replaceWith(el);
    else H.append(el);
    M.hand[s][k] = {id, el};
    nm.push(n);
  }
  nmWrap(nm);
  vsRigUpdate(s);
}
function vsPress(s, k) {
  // 1回目で選び、もう一度で出す（1人用と同じ）
  const M = VS && VS.m;
  if (!M || paused || !M.pick[s]) return;
  const e = M.hand[s][k];
  if (!e) return;
  if (M.sel[s] !== k) {
    M.sel[s] = k;
    M.hand[s].forEach((x, i) => {
      if (x) x.el.classList.toggle('sel', i === k);
    });
    vsMsg(s, VS_AGAIN());
    return;
  }
  const done = M.pick[s];
  M.pick[s] = null;
  M.sel[s] = -1;
  e.el.classList.remove('sel');
  e.el.classList.add('out');
  M.hand[s][k] = null;
  vsS[s].classList.add('done');
  vsMsg(s, M.pick[1 - s] ? '相手を待っています…' : '');
  vsRigUpdate(s);
  const g = makeCard(null),
    y = vsYaw(s),
    z = s ? -1 : 1;
  g.userData.id = e.id;
  setBack(g, e.id);
  vsFaceTex(g, e.id);
  g.position.set((k - 1.5) * 0.7 * z, 1.1, TABLE_Z + z * (TL / 2 + 0.6));
  g.quaternion.copy(y).multiply(qDown);
  scene.add(g);
  M.field[s] = {id: e.id, mesh: g};
  M.used.push(g);
  g.userData.front.castShadow = g.userData.back.castShadow = false;
  const h = vsSh[s];
  h.position.copy(VSLOT[s]).setY(0.012);
  h.quaternion.copy(y).multiply(qUp);
  h.scale.setScalar(vsSize(e.id));
  h.material.opacity = 0;
  h.visible = true;
  tween(g, {p: VSLOT[s], q: y.clone().multiply(qDown), s: vsSize(e.id)}, 480, {arc: 0.5}).then(done, () => {});
}
const vsSize = id => Math.max(0.85, Math.min(1.12, 1 + (sizeOf(id) - 1) * 0.3));
function vsFaceTex(g, id) {
  // めくったときの表：標準順位を出す（過熱度のメーターは出さない）
  const m = g.userData.front.material,
    cv = document.createElement('canvas');
  cv.width = 500;
  cv.height = 700;
  fontsFor(fontText(id)).then(() => {
    if (!VS) return;
    drawCard(cv.getContext('2d'), id, {k: 2, noHeat: true});
    const t = new THREE.CanvasTexture(cv),
      al = fxAlpha(id);
    t.anisotropy = maxAniso;
    m.map = m.emissiveMap = t;
    m.transparent = al;
    m.alphaTest = al ? 0.02 : 0;
    m.needsUpdate = true;
    g.userData.tex = t;
  });
}
const vsPick = s =>
  abortable(
    new Promise(r => {
      VS.m.pick[s] = r;
      VS.m.sel[s] = -1;
      vsS[s].classList.remove('done');
      vsMsg(s, VS_PICK);
    })
  );
function vsSplit(to, ms) {
  VS.sp = {from: VS.split, to, t0: gameNow, ms: Math.max(1, ms * MOTION)};
  return delay(ms + 30);
} // 2画面（1）と1画面（0）のあいだ
const vsShTex = canvasTex(250, 330, (x, w, h) => {
    x.filter = 'blur(12px)';
    x.fillStyle = 'rgba(60,44,24,.6)';
    rr(x, 32, 32, w - 64, h - 64, 14);
    x.fill();
  }),
  vsSh = [0, 1].map(() => {
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(CW * 1.34, CH * 1.24),
      new THREE.MeshBasicMaterial({map: vsShTex, transparent: true, opacity: 0, depthWrite: false})
    );
    m.quaternion.copy(qUp);
    m.visible = false;
    scene.add(m);
    return m;
  }); // 近くで見ると本物の影は粗いので、めくる2枚の影はぼかした板にする
const vsGlow = new THREE.Mesh(roundedGeo(CW + 0.035, CH + 0.035, (CW * 14) / 250 + 0.012), new THREE.MeshBasicMaterial({color: 0xffc857}));
vsGlow.visible = false;
scene.add(vsGlow); // 勝ったカードの金色のふち
function vsLabels(w, a, b) {
  // めくったあとの文字。w：勝ったほう（引き分けは -1）
  const M = VS.m,
    R = $('#vR'),
    nm = [a, b].map(id => esc(q(id).slice(1, -1)));
  M.lab = () => {
    const f = vsFace(),
      W = innerWidth,
      H = innerHeight,
      u = H / camTarget('vsTop').ext,
      cx = W / 2,
      cy = H / 2,
      part = s =>
        w < 0
          ? 'シンクロ！' + (f ? '<br>どちらも0点' : '')
          : [w, 1 - w].map(i => `<span${f && i === s ? ' class="me"' : ''}>${nm[i]}</span>`).join(' ＞ '); // 自分のカードの名前は金色（1人用と同じ）。1つの表示を2人で見るPCでは付けない
    const gap = (VS_DZ * 2 - CW) * u - 20,
      at = (x, y) => `left:${Math.round(x)}px;top:${Math.round(y)}px`;
    R.innerHTML = f
      ? `<div class="vmsg vdk vCmp" style="${at(cx, cy + (VS_DZ + CH / 2) * u + 12)}">${part(0)}</div><div class="vmsg vdk vCmp t" style="${at(cx, cy - (VS_DZ + CH / 2) * u - 12)}">${part(1)}</div>`
      : `<div class="vmsg vdk" id="vTop">${w < 0 ? 'どちらも0点' : `${w + 1}Pに1点`}</div>` +
        [0, 1]
          .map(s => `<div class="vTag" style="${at(cx + (s ? 1 : -1) * VS_DZ * u, cy - (CH / 2) * u * 1.06 - 6)}">${s + 1}P</div>`)
          .join('') +
        `<div class="vmsg vdk vCmp" style="${gap < 140 ? at(cx, cy + (CH / 2) * u + 32) : at(cx, cy) + `;max-width:${Math.round(gap)}px`}">${part(-1)}</div>`;
  };
  M.lab();
  R.classList.toggle('lg', nameOf(a).length + nameOf(b).length > 24);
}
async function vsMatch() {
  if (!VS || VS.m) return;
  const M = (VS.m = {
    deck: VS.deck.map(d => shuffle(d.slice())),
    hand: [[], []],
    pick: [null, null],
    sel: [-1, -1],
    field: [null, null],
    sc: [0, 0],
    played: [],
    draws: [],
    used: [],
    disc: 0
  });
  try {
    vsShow('vPause', 'vScore');
    $('#vR').innerHTML = '';
    vsS.forEach((e, s) => {
      e.querySelector('.vH').innerHTML = '';
      vsMsg(s, '');
    });
    vsLayout();
    vsScore();
    if (vsFace()) await setCam('vsTable');
    else await vsSplit(1, 900);
    vsS.forEach(e => e.classList.remove('hide'));
    while (
      Math.max(...M.sc) < 3 &&
      M.deck[0].length + M.hand[0].filter(Boolean).length &&
      M.deck[1].length + M.hand[1].filter(Boolean).length
    ) {
      M.lab = null;
      vsGlow.visible = false;
      vsEl.classList.remove('rev');
      vsShow('vPause', 'vScore', ...(vsFace() ? [] : ['vMid']));
      vsDraw(0);
      vsDraw(1);
      vsScore();
      M.field = [null, null];
      M.ph = 'pick';
      await Promise.all([vsPick(0), vsPick(1)]);
      await delay(220);
      vsEl.classList.add('rev');
      $('#vMid').classList.add('hide');
      M.ph = 'rev';
      cam.mode = 'vsTop';
      if (vsFace()) await setCam('vsTop');
      else {
        camJump();
        await vsSplit(0, 900);
      }
      const [p, c] = M.field;
      await Promise.all(
        [p, c].map((e, s) =>
          tween(e.mesh, {p: e.mesh.position.clone(), q: vsYaw(s).multiply(qUp)}, 560, {arc: 0.7}).then(() => {
            e.up = true;
            e.mesh.quaternion.copy(vsYaw(s)).multiply(qUp);
            setBack(e.mesh, e.id);
          })
        )
      );
      const w = p.id === c.id ? -1 : beats(p.id, c.id) ? 0 : 1;
      M.played.push(p.id, c.id);
      if (w < 0) {
        M.draws.push(p.id);
        tint(p, 'sync');
        tint(c, 'sync');
        confetti();
      } else {
        M.sc[w]++;
        tint(M.field[w], 'win');
        tint(M.field[1 - w], 'lose');
        M.field[w].win = true;
        const m = M.field[w].mesh;
        vsGlow.position.copy(m.position).setY(m.position.y - 0.012);
        vsGlow.quaternion.copy(m.quaternion);
        vsGlow.scale.copy(m.scale);
        vsGlow.visible = true;
      }
      vsLabels(w, p.id, c.id);
      vsShow('vPause', 'vScore', 'vR');
      vsScore();
      await delay(2300);
      vsShow('vPause', 'vScore');
      vsGlow.visible = false;
      if (Math.max(...M.sc) >= 3) break;
      const back = [p, c].map(e => {
        const m = e.mesh.userData.front.material;
        m.color.setHex(0xffffff);
        m.emissive.setHex(0x1c1c1c);
        return tween(
          e.mesh,
          {
            p: new V3(DISC.x + rand(-0.9, 0.9), 0.012 + ++M.disc * 0.004, DISC.z + rand(-1.7, 1.7)),
            q: qYaw(rand(-Math.PI, Math.PI)).multiply(qUp),
            s: 0.85
          },
          560,
          {arc: 0.6}
        );
      }); // 使い終わったカードは、1人用と同じ場所に散らかす
      await Promise.all([...back, vsFace() ? setCam('vsTable') : vsSplit(1, 900)]);
    }
    vsAfter(M.sc[0] > M.sc[1] ? 0 : 1);
  } catch (e) {
    if (e !== ABORT) throw e;
    vsClean();
    if (VS) vsHome();
  } // 途中でやめたとき
}
function vsClean() {
  // 机の上を片づける
  const M = VS.m;
  if (M)
    M.used.forEach(g => {
      disposeCard(g);
      if (g.userData.tex) g.userData.tex.dispose();
    });
  VS.m = null;
  vsRig.forEach(R => {
    R.cards.forEach(disposeCard);
    R.cards = [];
    R.g.visible = false;
  });
  vsGlow.visible = false;
  vsSh.forEach(h => {
    h.visible = false;
  });
  tweens.length = 0;
  timers.length = 0;
  conf.visible = false;
  confT = 0;
  setPile('p', 0);
  setPile('c', 0);
  VS.split = 0;
  VS.sp = null;
  vsPause(false);
  vsS.forEach(e => {
    e.classList.add('hide');
    e.querySelector('.vH').innerHTML = '';
  });
  $('#vR').innerHTML = '';
  vsShow();
}
// 窓：対戦のあと・設定・一時停止
const vsSeg = (k, n, a, b, on, note) =>
  `<div><div><span>${n}</span><div class="seg segin" role="radiogroup" aria-label="${n}">${[a, b].map((t, i) => `<button role="radio" data-vk="${k}" data-vi="${i}" aria-checked="${i === on}">${t}</button>`).join('')}</div></div>${note ? `<small>${note[on]}</small>` : ''}</div>`;
function vsWin(html, kind) {
  const W = $('#vW');
  W.innerHTML = html;
  W.dataset.kind = kind;
  W.classList.remove('hide');
  vsWinPos();
  const f = W.querySelector('.pri');
  f && f.focus({preventScroll: true});
}
function vsWinPos() {
  const W = $('#vW'),
    b = W.querySelector('.vBox:not(.t)');
  if (!b || W.classList.contains('hide')) return;
  const H = innerHeight,
    h = b.offsetHeight;
  b.style.top = Math.max(12, Math.min(H - h - 12, H * (!vsFace() ? 0.395 : W.dataset.kind === 'after' ? 0.292 : 0.5))) + 'px';
} // うしろのモニターの文字を途中で切らない高さ
function vsAfter(w) {
  VS.m.ph = '';
  VS.m.lab = null;
  const M = VS.m,
    res = `<h2>${w + 1}Pの勝ち！</h2><p>${M.sc[w]} 対 ${M.sc[1 - w]}</p>`;
  VS.res = {w, played: M.played.slice(), draws: [...new Set(M.draws)]};
  VS.keep = [true, false];
  confetti('near');
  cam.mode = 'vsSide';
  applyCamTarget();
  const ps = M.used.splice(0);
  ps.forEach(g => {
    disposeCard(g);
    if (g.userData.tex) g.userData.tex.dispose();
  });
  vsS.forEach(e => e.classList.add('hide'));
  vsShow();
  vsSh.forEach(h => {
    h.visible = false;
  });
  const draw = () =>
    vsWin(
      `<div class="vBox t">${res}</div><div class="vBox" role="dialog" aria-modal="true">${res}<div class="rows">${vsSeg(0, '標準順位', 'そのまま', 'シャッフル', VS.keep[0] ? 0 : 1, ['相場が動いた順位のまま続ける', '標準の並びに戻して、混ぜ直す'])}${vsSeg(1, '手札', 'そのまま', 'シャッフル', VS.keep[1] ? 0 : 1, ['同じ100枚で戦う', '100枚ずつ配り直す'])}</div><div class="ac"><span></span><button class="btn pri" data-va="next">次の対戦</button><button class="btn line" data-va="home">ホームへ</button></div></div>`,
      'after'
    );
  VS.redraw = draw;
  draw();
}
async function vsSettle() {
  // 対戦のあとに選んだとおりに、次の対戦の用意をする
  const {w, played, draws} = VS.res;
  VS.res = null;
  if (VS.keep[0]) {
    // 相場の動きは1人用の大引けと同じ：勝った人の100枚が上がり、出したカードが下がる。急変は起きない
    const prev = rankArray();
    applyMoves(new Map(VS.deck[w].map(id => [id, S.v[id] + WIN_UP])));
    const n = new Map();
    played.forEach(id => n.set(id, (n.get(id) || 0) + 1));
    applyMoves(new Map([...n].map(([id, k]) => [id, S.v[id] - DOWN * k])));
    for (const id of draws) placeAt(id, await askPlacement(id));
    S.prev = prev;
  } else {
    S.v = standardValues();
    S.prev = null;
    touch();
  }
  if (!VS.keep[1]) VS.deck = vsDeal();
}
const vsSet = () => {
  const d = S.settings.theme === 'dark';
  vsWin(
    `<div class="vBox s" role="dialog" aria-modal="true"><h2>設定</h2><div class="rows">${vsSeg('t', '見た目', 'ライト', 'ダーク', d ? 1 : 0)}</div><div class="ac"><span></span><button class="btn pri" data-va="close">閉じる</button><button class="btn line" data-va="title">タイトルへ</button></div></div>`,
    'set'
  );
};
function vsPause(on) {
  if (on === paused) return;
  paused = on;
  document.body.classList.toggle('paused', on);
  if (on)
    vsWin(
      '<div class="vBox s" role="dialog" aria-modal="true"><h2>一時停止</h2><div class="ac"><span></span><button class="btn pri" data-va="go">続ける</button><button class="btn line" data-va="quit">やめる</button></div></div>',
      'pause'
    );
  else $('#vW').classList.add('hide');
}
$('#vGo').onclick = () => vsMatch();
$('#vSet').onclick = vsSet;
$('#vPause').onclick = () => vsPause(true);
$('#bVs').onclick = vsEnter;
$('#vW').addEventListener('click', async e => {
  const g = e.target.closest('[data-vk]'),
    a = e.target.closest('[data-va]');
  if (!VS) return;
  if (g) {
    const i = +g.dataset.vi;
    if (g.dataset.vk === 't') {
      S.settings.theme = i ? 'dark' : 'light';
      themeSet();
      if (hasSave) {
        const v = S;
        S = VS.one;
        save();
        S = v;
      }
      vsSet();
    } else {
      VS.keep[+g.dataset.vk] = !i;
      VS.redraw();
    }
    const b = $('#vW').querySelector(`[data-vk="${g.dataset.vk}"][data-vi="${i}"]`);
    b && b.focus({preventScroll: true});
    return;
  }
  if (!a) return;
  const k = a.dataset.va;
  if (k === 'go') vsPause(false);
  else if (k === 'quit') {
    vsPause(false);
    abortAll();
  } else if (k === 'close') {
    $('#vW').classList.add('hide');
    $('#vSet').focus({preventScroll: true});
  } else if (k === 'title') vsExit();
  else {
    $('#vW').classList.add('hide');
    await vsSettle();
    if (!VS) return;
    vsClean();
    if (k === 'next') vsMatch();
    else vsHome();
  }
});
vsEl.addEventListener('pointerdown', e => {
  const c = e.target.closest('.vC');
  if (!c || e.button) return;
  e.preventDefault();
  vsPress(+c.dataset.s, +c.dataset.k);
}); // 2人が同時にさわっても、どちらも届くように click ではなく pointerdown で受ける
vsEl.addEventListener('click', e => {
  const c = e.target.closest('.vC');
  if (c && e.detail === 0) vsPress(+c.dataset.s, +c.dataset.k);
}); // キーボード・読み上げソフトから
addEventListener('keydown', e => {
  if (!VS || e.repeat || e.ctrlKey || e.metaKey || e.altKey || !$('#modal').classList.contains('hide')) return;
  if (e.key === 'Escape') {
    const W = $('#vW'),
      k = W.classList.contains('hide') ? '' : W.dataset.kind;
    if (k === 'pause') vsPause(false);
    else if (k === 'set') W.classList.add('hide');
    else if (!k && VS.m) vsPause(true);
    e.preventDefault();
    return;
  }
  const n = /^(?:Digit|Numpad)(\d)$/.exec(e.code || ''),
    key = n ? n[1] : e.key;
  for (const s of [0, 1]) {
    const k = VS_KEYS[s].indexOf(key);
    if (k >= 0 && VS.m && $('#vW').classList.contains('hide')) {
      vsPress(s, k);
      e.preventDefault();
    }
  }
});
// 2画面：左右それぞれの席からの目線。VS.split が 0 のときは、左右を合わせると cam の1枚の絵にぴったり重なる（投影を混ぜて動かすので、継ぎ目なく1つに合わさる）
const vsP0 = new THREE.Matrix4();
function vsDrawSplit() {
  const W = innerWidth,
    H = innerHeight,
    hw = W / 2,
    a = hw / H,
    k = VS.split,
    fov = Math.max(62, Math.min(84, (2 * Math.atan(Math.tan((25.6 * Math.PI) / 180) / a) * 180) / Math.PI));
  renderer.setScissorTest(true);
  for (const s of [0, 1]) {
    const z = s ? -1 : 1,
      E = new V3(0, 4.8, TABLE_Z + z * (TL / 2 + 2.5)),
      Q = lookQ(E, new V3(0, -0.5, TABLE_Z - z * 3));
    camera.fov = cam.fov;
    camera.setViewOffset(W, H, s * hw, 0, hw, H);
    vsP0.copy(camera.projectionMatrix);
    camera.view = null;
    camera.fov = fov;
    camera.aspect = a;
    camera.updateProjectionMatrix();
    camera.projectionMatrix.elements.forEach((v, i, m) => {
      m[i] = vsP0.elements[i] + (v - vsP0.elements[i]) * k;
    });
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    camera.position.lerpVectors(cam.pos, E, k);
    camera.quaternion.copy(cam.quat).slerp(Q, k);
    vsRig.forEach((R, i) => {
      R.g.visible = i !== s && k > 0.5;
    });
    renderer.setViewport(s * hw, 0, hw, H);
    renderer.setScissor(s * hw, 0, hw, H);
    renderFrame(2);
  }
  renderer.setScissorTest(false);
  renderer.setViewport(0, 0, W, H);
  camera.position.copy(cam.pos);
  camera.quaternion.copy(cam.quat);
  camera.fov = cam.fov;
  camera.aspect = W / H;
  camera.updateProjectionMatrix();
  vsRig.forEach(R => {
    R.g.visible = false;
  });
}
/** 出したカードの下の影と、画面を2つに分ける動き */
function vsStep() {
  if (VS.m)
    vsSh.forEach((h, s) => {
      const e = VS.m.field[s],
        on = e && Math.hypot(e.mesh.position.x - VSLOT[s].x, e.mesh.position.z - VSLOT[s].z) < 0.05;
      h.material.opacity = on ? Math.max(0, 1 - Math.max(0, e.mesh.position.y - 0.1) * 2) : 0;
    });
  if (VS.sp) {
    const p = VS.sp,
      u = Math.min(1, (gameNow - p.t0) / p.ms);
    VS.split = p.from + (p.to - p.from) * easeIO(u);
    if (u >= 1) VS.sp = null;
  }
}
