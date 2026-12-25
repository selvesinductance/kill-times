// タイトル、カードの壁、長押しの完全リセット

// タイトル
// タイトルのうしろの、ゆっくり流れるカードの壁（v3.16）。本物のカードを斜めに敷いて、列ごとに上・下・上・下と交互に流す（v3.17）。1,111種類をまぜて順に出し、端から消えた場所には次のカードが入る
const WALL_V = 6,
  WALL_FAST = 60;
let tw = null,
  wallPress = false; // 流れる速さ（1秒に何px）：ふだんと、ボタン以外のどこかを押しているあいだ（v3.18）
function wallStart() {
  if (tw) {
    tw.out = 0;
    return;
  }
  const c = $('#tWall'),
    ids = shuffle(Array.from({length: N}, (_, i) => i));
  let next = 0,
    last = performance.now(),
    off = 0,
    vel = WALL_V,
    me;
  const lay = () => {
    const W = innerWidth,
      H = innerHeight,
      ph = W <= 760,
      w = ph ? 100 : 160,
      gap = ph ? 12 : 16,
      k = Math.min(2, devicePixelRatio || 1),
      R = Math.hypot(W, H) / 2 + w;
    c.width = W * k;
    c.height = H * k;
    Object.assign(me, {
      W,
      H,
      k,
      w,
      h: w * 1.4,
      px: w + gap,
      py: w * 1.4 + gap,
      cols: Math.ceil((2 * R) / (w + gap)) + 1,
      rows: Math.ceil((2 * R) / (w * 1.4 + gap)) + 1,
      slots: new Map()
    });
  };
  me = tw = {
    n: 0,
    out: 0,
    lay,
    boot: !ready
  };
  lay();
  const make = s => {
    const id = (s.id = ids[next++ % N]),
      w = me.w * Math.max(1, 1.5 / Math.max(1, devicePixelRatio || 1)),
      cv = cardCanvas(id, true, w);
    s.cv = cv; // 小さい文字がぼやけないように、少し大きく描いて縮める
    fontsFor(fontText(id)).then(() => {
      const x = cv.getContext('2d');
      x.save();
      x.setTransform(1, 0, 0, 1, 0, 0);
      x.globalCompositeOperation = 'destination-in';
      x.beginPath();
      x.roundRect(0, 0, cv.width, cv.height, cv.width * 0.055);
      x.fill();
      x.restore();
      s.t0 = performance.now();
    });
  };
  const A = (-12 * Math.PI) / 180,
    ca = Math.cos(A),
    sa = Math.sin(A);
  const step = now => {
    if (tw !== me) return;
    const hid = $('#title').classList.contains('hide');
    if (hid && !me.out) me.out = now;
    if (!hid) me.out = 0;
    if (me.out && now - me.out > 450) {
      tw = null;
      c.width = c.height = 0;
      return;
    } // 消えきったら片付ける
    const dt = Math.min(0.1, (now - last) / 1000);
    last = now;
    vel += ((wallPress ? WALL_FAST : WALL_V) - vel) * (1 - Math.exp(-dt * 8));
    /* 急に変わらず、0.3秒くらいで速くなる・戻る */ if (!RM) off += vel * dt;
    me.n++;
    me.off = off;
    me.vel = vel;
    const {W, H, k, w, h, px, py, cols, rows, slots} = me,
      x = c.getContext('2d'),
      T = rows * py,
      rad = Math.hypot(w, h) / 2;
    let left = 4; // 1コマに描き起こすのは4枚まで
    x.setTransform(k, 0, 0, k, 0, 0);
    x.globalAlpha = 1;
    x.fillStyle = '#101014';
    x.fillRect(0, 0, W, H);
    x.translate(W / 2, H / 2);
    x.rotate(A);
    for (let i = 0; i < cols; i++)
      for (let j = 0; j < rows; j++) {
        const v = j * py + (i % 2 ? py / 2 + off : -off),
          turn = Math.floor(v / T),
          y = v - turn * T - T / 2,
          X = (i - (cols - 1) / 2) * px,
          key = i * 1000 + j;
        const sx = X * ca - y * sa,
          sy = X * sa + y * ca,
          near = Math.abs(sx) < W / 2 + rad + 60 && Math.abs(sy) < H / 2 + rad + 60;
        let s = slots.get(key);
        if (s && s.turn !== turn) {
          slots.delete(key);
          s = null;
        }
        if (!near) continue;
        if (!s) {
          if (left-- <= 0) continue;
          slots.set(key, (s = {turn}));
          make(s);
        }
        if (!s.t0) continue;
        x.globalAlpha = RM ? 1 : Math.min(1, (now - s.t0) / 400);
        x.drawImage(s.cv, X - w / 2, y - h / 2, w, h);
      }
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
$('#title').addEventListener('pointerdown', e => {
  wallPress = e.isPrimary && !e.button && !e.target.closest('button');
});
for (const t of ['pointerup', 'pointercancel', 'blur'])
  addEventListener(
    t,
    e => {
      if (t !== 'blur' || e.target === window) wallPress = false;
    },
    true
  );
$('#title').addEventListener('contextmenu', e => {
  if (!e.target.closest('button') && wallPress) e.preventDefault();
}); // スマホの長押しのメニューを出さない
addEventListener(
  'keydown',
  e => {
    if (e.key === 'Tab') $('#title').classList.remove('quiet');
  },
  true
);
{
  let t = 0;
  addEventListener('resize', () => {
    clearTimeout(t);
    t = setTimeout(() => {
      if (tw) tw.lay();
    }, 150);
  });
}
let ready = false; // 残り（3D と合間の画面）の用意ができたか。できるまで、タイトルのボタンは押せない（v3.61）
function titleBtns() {
  document.querySelectorAll('#title .acts .btn').forEach(b => (b.disabled = !ready));
  $('#bCont').classList.toggle('hide', !hasSave);
  $('#bNew').classList.toggle('pri', !hasSave);
  $('#bNew').classList.toggle('line', hasSave);
  // ボタンの下の知らせ：用意ができるまでは「読み込み中です…」、できたら、セーブが残らないときだけ出す
  if (ready) {
    $('#tNg').textContent = 'このブラウザではセーブが残りません';
    $('#tNg').classList.toggle('hide', storeOK && !saveNG);
  }
} // はじめての人には「はじめから」だけが金色で出る
function showTitle() {
  if (ready) {
    setCam('title');
    refreshBoards(false);
  }
  wallStart();
  $('#title').classList.remove('hide');
  titleBtns();
  $('#title').classList.add('quiet');
  if (ready) titleFocus();
}
function titleFocus() {
  (hasSave ? $('#bCont') : $('#bNew')).focus(); // Enter ですぐ始められる。まわりの枠は、Tab を押すまで出さない（題の幅とそろって見えるように）
}
let hasSave = false;
// 完全に最初から：図鑑・実績・理想の並び・設定もふくめて全部消す。「はじめから」か設定の「リセットする」を2秒長押し（v3.02。はじめての人と同じ状態にして、チュートリアルを試すため）
async function wipeAll() {
  if (
    !(await confirmBox(
      '完全リセットしますか？',
      '図鑑・実績・ジョーカー・理想の並び・設定・お金もふくめて、全てのデータが消えます。元には戻せません。',
      '完全リセットする'
    ))
  )
    return;
  toastQ.length = 0;
  clearTimeout(toastT);
  toastT = 0;
  $('#lToast').classList.remove('on');
  try {
    localStorage.removeItem(SAVE_KEY);
    localStorage.removeItem(RH_KEY);
  } catch (e) {}
  hasSave = rstKeep = mkOwn = dxOnly = false;
  tab = prevTab = 'home';
  logSub = 'rec';
  logSel = null;
  logChart = 'a';
  mkSub = mkSort = dkSort = 'rank';
  dkSub = 'deck';
  dkF = dkH = 'all';
  mkQ = dkQ = dxQ = '';
  mkG = dkG = dxG = -1;
  rotIdx = 0;
  achOrd = null;
  stockHush = false; // 画面の見方も最初に戻す
  freshGame(START_MONEY, null);
  lobbyEl.classList.add('hide');
  $('#title').classList.add('hide');
  startDraft();
}
const HOLD_MS = 2000;
let hold = null,
  holdSkip = false,
  holdKey = false;
const holdBtn = e => {
  const b = e.target.closest && e.target.closest('button#bNew,button[data-reset]');
  return b && !b.disabled && (b.id !== 'bNew' || hasSave) ? b : null;
}; // セーブがないときの「はじめから」は、もともと最初からなので対象外
function holdStart(b, x, y) {
  holdEnd();
  b.classList.add('holding');
  hold = {
    b,
    x,
    y,
    at: performance.now(),
    t: setTimeout(() => {
      holdEnd();
      holdSkip = true;
      wipeAll();
    }, HOLD_MS)
  };
}
function holdEnd() {
  if (!hold) return;
  clearTimeout(hold.t);
  hold.b.classList.remove('holding');
  hold = null;
}
addEventListener(
  'pointerdown',
  e => {
    holdSkip = false;
    const b = e.isPrimary && !e.button && holdBtn(e);
    if (b) holdStart(b, e.clientX, e.clientY);
  },
  true
);
addEventListener(
  'pointermove',
  e => {
    if (hold && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) > 14) {
      if (performance.now() - hold.at > 400) holdSkip = true;
      holdEnd();
    }
  },
  true
); // 指やマウスがずれたらやめる。0.4秒より長く押していたら、そのまま離しても押したことにしない（v3.16。タイトルのボタンは横に長く、ずれてもボタンの上に残るため）
for (const t of ['pointerup', 'pointercancel'])
  addEventListener(
    t,
    () => {
      holdEnd();
      setTimeout(() => {
        holdSkip = false;
      }, 60);
    },
    true
  );
addEventListener('blur', e => {
  if (e.target === window) {
    holdEnd();
    holdKey = holdSkip = false;
  }
});
addEventListener(
  'click',
  e => {
    if (holdSkip) {
      holdSkip = false;
      e.stopImmediatePropagation();
      e.preventDefault();
    }
  },
  true
); // 長押しのあとに指を離しても、押したことにしない
addEventListener(
  'contextmenu',
  e => {
    if (holdBtn(e)) e.preventDefault();
  },
  true
); // スマホの長押しのメニューを出さない
addEventListener(
  'keydown',
  e => {
    if (e.key !== 'Enter' && e.key !== ' ') return;
    if (holdKey) {
      e.preventDefault();
      e.stopImmediatePropagation();
      return;
    }
    const b = holdBtn(e);
    if (b && !e.repeat) {
      e.preventDefault();
      holdKey = true;
      holdStart(b, 0, 0);
    }
  },
  true
); // キーボードでも同じ
addEventListener(
  'keyup',
  e => {
    if (!holdKey || (e.key !== 'Enter' && e.key !== ' ')) return;
    holdKey = false;
    e.preventDefault();
    const b = hold && hold.b;
    holdEnd();
    holdSkip = false;
    if (b) b.click();
  },
  true
);
$('#bNew').onclick = async () => {
  if (!hasSave && load()) {
    hasSave = true;
    titleBtns();
    return;
  } /* 別のタブで始めていたら、消さずに「つづきから」を出す（v3.46） */
  if (hasSave) load(); /* 別のタブで進んでいたら、その内容から残すものを取る */
  if (
    hasSave &&
    !(await confirmBox(
      'はじめから遊びますか？',
      '持っているカード、デッキ、相場、ログは消え、お金は最初の額に戻ります。図鑑・実績・ジョーカー・理想の並び・設定は残ります。',
      'はじめから'
    ))
  )
    return;
  freshGame(START_MONEY, hasSave && S ? keepOf() : null);
  $('#title').classList.add('hide');
  startDraft();
};
$('#bCont').onclick = () => {
  load();
  $('#title').classList.add('hide');
  if (S.phase === 'draft') startDraft();
  else if (S.fin) finResume();
  else {
    showLobby('home');
    if ((S.stats.tut || {}).battle && tutDue('after', 1)) tutShow('after').then(save);
  }
};
