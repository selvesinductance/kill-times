// 袋を破って開けるところ、所持金の数字の動き

// パックを開ける：上の端を横にしゅっとなぞると封が破れ、帯が飛んで、中のカードが出てくる（v2.27）
let PT = null;
const pkCv = $('#pkCv');
// パックを開けている間の所持金：対戦の終わりの窓と同じく、±の額が0へ減っていき、そのぶん所持金が動く。動き終わると（±額）（v2.45）
let PM = null;
const pmFmt = v => (v < 0 ? '−' : '+') + fmt(Math.abs(v));
function pmInit(m0, sel = '#pkMoney', keep = false) {
  PM = {shown: m0, start: m0, target: m0, t0: 0, dur: 1, batch: 0, loop: false, el: $(sel), keep};
  PM.el.classList.remove('hide');
  pmDraw();
} // keep：止まっても（＋額）を足し続ける（相場当て。v2.52）
function pmAdd(v, delay = 0) {
  if (!PM || !v) return;
  if (PM.shown === PM.target && !PM.keep) PM.batch = 0;
  const busy = PM.shown !== PM.target;
  PM.batch += v;
  PM.start = PM.shown;
  PM.target += v;
  PM.t0 = performance.now() + (busy ? 0 : delay);
  /* 動いている途中に足されたら、待たずにそのまま続けて動かす */ PM.dur = 1100;
  if (!PM.loop) {
    PM.loop = true;
    requestAnimationFrame(pmTick);
  }
}
function pmTick() {
  if (!PM) return;
  const k = c01((performance.now() - PM.t0) / PM.dur),
    e = 1 - (1 - k) ** 3;
  PM.shown = Math.round(PM.start + (PM.target - PM.start) * e);
  pmDraw();
  if (PM.shown !== PM.target) requestAnimationFrame(pmTick);
  else PM.loop = false;
}
function pmDraw() {
  const pend = PM.target - PM.shown,
    v = pend || PM.batch;
  PM.el.innerHTML = `所持金<b class="${v < 0 ? 'mn' : v > 0 ? 'pl' : ''}">${pend ? pmFmt(pend) : PM.batch ? `(${pmFmt(PM.batch)})` : ''}</b><b>${fmt(PM.shown)}</b>`;
}
function packTear(out, back, opt = {}) {
  // opt.n：袋の枚数、opt.then：開いたあとにすること（ドラフト。v3.12）
  const ph = isPhone(),
    PWd = Math.min(
      ph ? 190 : 230,
      Math.max(110, Math.round((((innerHeight - 120) / 1.45) * PW0) / PH0))
    ) /* 横向きのスマホなど、低い画面では袋を小さく */,
    PHd = (PWd * PH0) / PW0,
    CW = Math.round(Math.min(innerWidth - 24, PWd * 1.9)),
    CH = Math.round(PHd * 1.45),
    d = Math.min(2, devicePixelRatio || 1);
  pkCv.width = CW * d;
  pkCv.height = CH * d;
  pkCv.style.width = CW + 'px';
  pkCv.style.height = CH + 'px';
  const now = performance.now();
  PT = {
    n: opt.n || 10,
    then: opt.then || (() => showPack(out, back)),
    PWd,
    PHd,
    CW,
    CH,
    d,
    ox: (CW - PWd) / 2,
    oy: CH - PHd - 14,
    p: 0,
    dir: 0,
    fly: 0,
    rise: 0,
    shake: 0,
    hx: 0.4,
    hy: 0.3,
    hover: false,
    state: 'tear',
    t0: now,
    hint: now + 500,
    last: now,
    drag: null
  };
  $('#pkGrid').innerHTML = '';
  $('#pkGrid').classList.add('hide');
  $('#pkHint').classList.add('hide');
  $('#pkTear').classList.remove('hide');
  $('#pkSum').textContent = 'パックの上の端を、横にしゅっとなぞって開ける';
  $('#pkFoot').classList.remove('acts3');
  $('#pkFoot').innerHTML = '<button class="btn line" id="pkBtnOpen">ボタンで開ける</button>';
  $('#pack').classList.remove('hide');
  backURL();
  backCanvas();
  const me = PT;
  packArt(PT.n).then(art => {
    if (PT !== me) return;
    PT.art = art;
    PT.t0 = PT.last = performance.now();
    PT.hint = PT.t0 + 500;
    requestAnimationFrame(ptLoop);
    pkCv.focus({preventScroll: true});
  });
}
function jagLine(x, x0, x1, y, seed) {
  // 破れ目のギザギザ
  const r = seeded(seed);
  x.beginPath();
  x.moveTo(x0, y);
  for (let a = x0; a < x1; a += 4) x.lineTo(Math.min(x1, a + 4), y + (r() - 0.5) * 3);
  x.strokeStyle = '#FBFBFD';
  x.lineWidth = 2;
  x.stroke();
  x.strokeStyle = 'rgba(0,0,0,.25)';
  x.lineWidth = 0.8;
  x.stroke();
}
function ptLoop(now) {
  const T = PT;
  if (!T || !T.art) return;
  const dt = Math.min(0.05, (now - T.last) / 1000);
  T.last = now;
  const x = pkCv.getContext('2d'),
    u = T.PWd / PW0,
    art = T.art,
    k = art.width / PW0;
  if (T.state === 'tear' && !T.drag && T.p > 0) {
    T.p = Math.max(0, T.p - dt * 3);
    if (!T.p) T.dir = 0;
  } // 途中でやめたら戻る
  if (T.state === 'open') {
    const e = (now - T.ta) / (window.__packSlow || 1);
    /* __packSlow は確認用（動きをゆっくりにする） */ T.p = T.p0 + (1 - T.p0) * c01(e / 120);
    T.fly = c01((e - 120) / 560);
    T.shake = e > 120 && e < 560 ? 1 - (e - 120) / 440 : 0;
    T.rise = c01((e - 420) / 820);
    if (e > 1500) {
      T.state = 'done';
      setTimeout(() => {
        if (PT === T) {
          PT = null;
          T.then();
        }
      }, 120);
    }
  }
  if (!T.hover) {
    const s = (now - T.t0) / 1000;
    T.hx = 0.5 + 0.38 * Math.sin(s * 0.9);
    T.hy = 0.35 + 0.15 * Math.sin(s * 0.6);
  }
  const src = packSheen(art, T.hx, T.hy),
    ox = T.ox,
    oy = T.oy,
    ty = oy + TEAR * u;
  x.setTransform(T.d, 0, 0, T.d, 0, 0);
  x.clearRect(0, 0, T.CW, T.CH);
  const ap = c01((now - T.t0) / 380),
    ea = 1 - (1 - ap) ** 3;
  x.save();
  x.globalAlpha = ea;
  x.translate(T.CW / 2, oy + T.PHd);
  x.scale(0.9 + 0.1 * ea, 0.9 + 0.1 * ea);
  x.translate(-T.CW / 2, -(oy + T.PHd));
  if (T.shake) x.translate(Math.sin(now / 28) * 3 * T.shake, 0);
  x.save();
  x.translate(T.CW / 2, oy + T.PHd + 2);
  x.scale(1, 0.1);
  const sg = x.createRadialGradient(0, 0, 0, 0, 0, T.PWd * 0.6);
  sg.addColorStop(0, 'rgba(0,0,0,.45)');
  sg.addColorStop(1, 'rgba(0,0,0,0)');
  x.fillStyle = sg;
  x.beginPath();
  x.arc(0, 0, T.PWd * 0.6, 0, 7);
  x.fill();
  x.restore(); // 影
  if (T.rise > 0) {
    // 中のカード（袋の口より上だけ見える）
    x.save();
    x.beginPath();
    x.rect(-50, -50, T.CW + 100, ty + 50.5);
    x.clip();
    const cw = T.PWd * 0.74,
      chh = cw * 1.4,
      bk = backCanvas();
    for (let i = 0, m = T.n, q = 10 / m; i < m; i++) {
      const r = c01(T.rise * 1.35 - i * 0.035 * q);
      if (r <= 0) continue;
      const e = 1 - (1 - r) ** 3;
      x.save();
      x.translate(T.CW / 2 + (i - (m - 1) / 2) * q * T.PWd * 0.014, ty + 6 - e * chh * 0.8);
      x.rotate((i - (m - 1) / 2) * q * 0.014);
      x.shadowColor = 'rgba(0,0,0,.3)';
      x.shadowBlur = 6;
      x.drawImage(bk, -cw / 2, 0, cw, chh);
      x.restore();
    }
    x.restore();
  }
  x.drawImage(src, 0, TEAR * k, src.width, src.height - TEAR * k, ox, ty, T.PWd, T.PHd - TEAR * u); // 袋の本体
  if (T.fly > 0) {
    // 破れた帯が飛んでいく
    if (T.fly < 1) {
      x.save();
      x.globalAlpha *= 1 - T.fly;
      x.translate(ox + T.PWd / 2 + T.dir * T.fly * T.PWd * 0.9, oy + (TEAR * u) / 2 - T.fly * T.PHd * 0.35 + T.fly * T.fly * T.PHd * 0.25);
      x.rotate(T.dir * (0.35 + T.fly * 1.2));
      x.drawImage(src, 0, 0, src.width, TEAR * k, -T.PWd / 2, (-TEAR * u) / 2, T.PWd, TEAR * u);
      x.restore();
    }
    jagLine(x, ox, ox + T.PWd, ty, 7);
  } else {
    const tw = T.p * PW0,
      ang = Math.min(0.42, 0.05 + 0.45 * T.p);
    if (T.dir >= 0) {
      if (tw < PW0) x.drawImage(src, tw * k, 0, (PW0 - tw) * k, TEAR * k, ox + tw * u, oy, (PW0 - tw) * u, TEAR * u);
      if (tw > 0) {
        x.save();
        x.translate(ox + tw * u, ty);
        x.rotate(ang);
        x.drawImage(src, 0, 0, tw * k, TEAR * k, -tw * u, -TEAR * u, tw * u, TEAR * u);
        x.restore();
        jagLine(x, ox, ox + tw * u, ty, 7);
      }
    } else {
      const st = PW0 - tw;
      if (st > 0) x.drawImage(src, 0, 0, st * k, TEAR * k, ox, oy, st * u, TEAR * u);
      if (tw > 0) {
        x.save();
        x.translate(ox + st * u, ty);
        x.rotate(-ang);
        x.drawImage(src, st * k, 0, tw * k, TEAR * k, 0, -TEAR * u, tw * u, TEAR * u);
        x.restore();
        jagLine(x, ox + st * u, ox + T.PWd, ty, 7);
      }
    }
  }
  if (T.state === 'tear' && !T.drag && T.p === 0 && now > T.hint) {
    // なぞる場所の案内：金色の点が破る線を走る
    const s = ((now - T.hint) % 1700) / 1700;
    if (s < 0.75) {
      const q = s / 0.75,
        e = q < 0.5 ? 2 * q * q : 1 - (-2 * q + 2) ** 2 / 2,
        x0 = ox + 10 * u,
        x1 = ox + T.PWd - 10 * u,
        hp = x0 + (x1 - x0) * e;
      const g = x.createLinearGradient(hp - 80, 0, hp, 0);
      g.addColorStop(0, 'rgba(255,200,87,0)');
      g.addColorStop(1, 'rgba(255,200,87,.95)');
      x.strokeStyle = g;
      x.lineWidth = 4;
      x.lineCap = 'round';
      x.beginPath();
      x.moveTo(Math.max(x0, hp - 80), ty);
      x.lineTo(hp, ty);
      x.stroke();
      x.save();
      x.shadowColor = '#FFC857';
      x.shadowBlur = 14;
      x.fillStyle = '#FFC857';
      x.beginPath();
      x.arc(hp, ty, 7, 0, 7);
      x.fill();
      x.restore();
    }
  }
  x.restore();
  requestAnimationFrame(ptLoop);
}
function ptComplete() {
  const T = PT;
  if (!T || T.state !== 'tear') return;
  T.state = 'open';
  if (!T.dir) T.dir = 1;
  T.drag = null;
  T.ta = performance.now();
  T.p0 = T.p;
  $('#pkFoot').innerHTML = '';
}
const ptPos = e => {
  const r = pkCv.getBoundingClientRect();
  return [e.clientX - r.left, e.clientY - r.top];
};
pkCv.addEventListener('pointermove', e => {
  const T = PT;
  if (!T) return;
  const [px, py] = ptPos(e);
  if (e.pointerType === 'mouse') {
    T.hover = true;
    T.hx = c01((px - T.ox) / T.PWd);
    T.hy = c01((py - T.oy) / T.PHd);
  }
  const d = T.drag;
  if (!d || T.state !== 'tear') return;
  const dx = px - d.x0;
  if (!T.dir && Math.abs(dx) > 5) T.dir = dx > 0 ? 1 : -1;
  if (T.dir) T.p = c01((T.dir * dx) / (T.PWd * 0.8));
  d.hist.push([performance.now(), px]);
  if (d.hist.length > 6) d.hist.shift();
  if (T.p >= 1) ptComplete();
});
pkCv.addEventListener('pointerdown', e => {
  const T = PT;
  if (!T || T.state !== 'tear') return;
  const [px, py] = ptPos(e),
    u = T.PWd / PW0,
    ty = T.oy + TEAR * u;
  if (py < T.oy - 40 || py > ty + T.PHd * 0.25 || px < T.ox - 40 || px > T.ox + T.PWd + 40) {
    T.hint = performance.now();
    return;
  } // 上の端以外：案内をもう一度
  T.drag = {x0: px, hist: [[performance.now(), px]]};
  T.dir = 0;
  pkCv.setPointerCapture(e.pointerId);
  e.preventDefault();
});
const ptUp = () => {
  const T = PT;
  if (!T || !T.drag) return;
  const h = T.drag.hist,
    a = h[0],
    b = h[h.length - 1],
    v = b[0] > a[0] ? Math.abs(b[1] - a[1]) / (b[0] - a[0]) : 0;
  T.drag = null;
  if (T.p > 0.45 || (T.p > 0.15 && v > 0.8)) ptComplete();
}; // しゅっと速くなぞれば、途中でも開く
pkCv.addEventListener('pointerup', ptUp);
pkCv.addEventListener('pointercancel', () => {
  if (PT) PT.drag = null;
});
pkCv.addEventListener('pointerleave', () => {
  if (PT && !PT.drag) PT.hover = false;
});
pkCv.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') {
    e.preventDefault();
    ptComplete();
  }
});
