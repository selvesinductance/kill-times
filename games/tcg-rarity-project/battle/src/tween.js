// 物を動かす

// 動き
const tweens = [];
const easeIO = u => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const easeOut = u => 1 - Math.pow(1 - u, 3);
function tween(obj, to, dur = 400, opt = {}) {
  for (let i = tweens.length - 1; i >= 0; i--)
    if (tweens[i].obj === obj) {
      tweens[i].res();
      tweens.splice(i, 1);
    }
  return abortable(
    new Promise(res =>
      tweens.push({
        obj,
        to,
        dur: Math.max(1, dur * MOTION),
        t0: gameNow,
        ease: opt.ease || easeIO,
        arc: opt.arc || 0,
        res,
        from: {p: obj.position.clone(), q: obj.quaternion.clone(), s: obj.scale.clone()}
      })
    )
  );
}
function stepTweens(now) {
  for (let i = tweens.length - 1; i >= 0; i--) {
    const tw = tweens[i],
      u = Math.min(1, (now - tw.t0) / tw.dur),
      e = tw.ease(u),
      o = tw.obj;
    if (tw.to.p) {
      o.position.lerpVectors(tw.from.p, tw.to.p, e);
      if (tw.arc) o.position.y += Math.sin(Math.PI * e) * tw.arc;
    }
    if (tw.to.q) o.quaternion.copy(tw.from.q).slerp(tw.to.q, e);
    if (tw.to.s != null) {
      const s = typeof tw.to.s === 'number' ? new V3(tw.to.s, tw.to.s, tw.to.s) : tw.to.s;
      o.scale.lerpVectors(tw.from.s, s, e);
    }
    if (u >= 1) {
      tweens.splice(i, 1);
      tw.res();
    }
  }
}
const busy = o => tweens.some(t => t.obj === o);
function stopTween(o) {
  for (let i = tweens.length - 1; i >= 0; i--)
    if (tweens[i].obj === o) {
      tweens[i].res();
      tweens.splice(i, 1);
    }
}
