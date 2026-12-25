// 手札の操作（マウス・指・キー）

const ray = new THREE.Raycaster(),
  ndc = new THREE.Vector2(),
  dragPlane = new THREE.Plane(new V3(0, 1, 0), -0.7);
let down = null,
  drag = null;
function setNdc(e) {
  const r = canvas.getBoundingClientRect();
  ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, camera);
}
const ray2 = new THREE.Raycaster();
function hitHand() {
  if (!B) return null;
  ray2.setFromCamera(ndc, handCam);
  const hits = ray2.intersectObjects(B.pHand.filter(e => e.mesh.parent === handLayer).map(e => e.mesh.userData.front));
  if (!hits.length) return null;
  return B.pHand.find(e => e.mesh.userData.front === hits[0].object) || null;
}
canvas.addEventListener('pointerdown', e => {
  if (!B || !B.choose) return;
  setNdc(e);
  const h = hitHand();
  down = h ? {e: h, x: e.clientX, y: e.clientY, wasSel: B.sel === h, moved: false} : null;
  if (!h) {
    B.sel = null;
    return;
  }
  canvas.setPointerCapture(e.pointerId);
  if (handNarrow()) B.sel = h; // スマホ：触れたらすぐ大きく見せる
});
const fanPick = x => {
  let b = 0;
  fanSlots.forEach((sx, i) => {
    if (Math.abs(sx - x) < Math.abs(fanSlots[b] - x)) b = i;
  });
  return B.pHand[b];
};
canvas.addEventListener('pointermove', e => {
  if (!B) return;
  setNdc(e);
  if (down && !drag && B.choose && handNarrow()) {
    // スマホ：左右にすべらせると選び直し、上へはらうとドラッグ
    const dx = e.clientX - down.x,
      dy = e.clientY - down.y,
      inFan = e.clientY > innerHeight - handTop - 24;
    if (Math.hypot(dx, dy) > 8) down.moved = true;
    if (dy < -28 && -dy > Math.abs(dx) * 1.2 && !down.wasSel) {
      drag = B.sel || down.e;
      B.sel = null;
      stopTween(drag.mesh);
    } else if (inFan && down.moved && !down.wasSel) {
      const p = fanPick(e.clientX);
      if (p && p !== B.sel) B.sel = p;
    } else if (down.wasSel && Math.hypot(dx, dy) > 8) {
      drag = down.e;
      B.sel = null;
      stopTween(drag.mesh);
    } // 大きく出したカードをそのままドラッグ
  } else if (down && !drag && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8 && B.choose) {
    drag = down.e;
    B.sel = null;
    stopTween(drag.mesh);
  }
  if (drag && e.clientY > innerHeight - handTop - handLayer.position.y - 6) {
    // 手札の高さ：画面の手札のまま指に付いてくる（ここで離すと、出すのをやめる）
    const m = drag.mesh;
    if (m.parent !== handLayer) toOverlay(m);
    m.position.lerp(new V3(e.clientX - innerWidth / 2, innerHeight / 2 - e.clientY - handLayer.position.y, 400), 0.6);
    m.quaternion.slerp(new THREE.Quaternion(), 0.3);
    m.scale.lerp(new V3(handCardS, handCardS, handCardS), 0.3);
    return;
  }
  if (drag && drag.mesh.parent === handLayer) toWorld(drag.mesh); // 机の上へ出たら空間のカードに
  if (drag) {
    const p = new V3();
    if (ray.ray.intersectPlane(dragPlane, p)) {
      p.x = Math.max(-5.5, Math.min(5.5, p.x));
      p.z = Math.max(TABLE_Z - TL / 2, Math.min(TABLE_Z + TL / 2 + 1, p.z));
      drag.mesh.position.lerp(p, 0.6);
      drag.mesh.quaternion.slerp(new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + 0.45, 0, 0)), 0.3);
      drag.mesh.scale.lerp(new V3(1, 1, 1).multiplyScalar(sizeOf(drag.id)), 0.2);
    }
    return;
  }
  const h = B.choose ? hitHand() : null;
  if (h !== B.hover) {
    B.hover = h;
    canvas.style.cursor = h ? 'pointer' : '';
  }
});
canvas.addEventListener('pointerup', e => {
  if (!B) return;
  if (drag && drag.mesh.parent === handLayer) {
    drag = null;
    down = null;
    return;
  } // 手前（手札の高さ）に戻して離したら、出すのをやめる
  if (drag) {
    const d = drag;
    drag = null;
    down = null;
    const p = d.mesh.position;
    if (B.choose && Math.abs(p.x) < TW / 2 && p.z > TABLE_Z - TL / 2 && p.z < TABLE_Z + TL / 2 + 0.6) playHand(d);
    else toOverlay(d.mesh);
    return;
  }
  if (down && B.choose && handNarrow()) {
    const d = down;
    down = null;
    if (d.wasSel && !d.moved) playHand(d.e);
    return;
  } // スマホ：大きく出したカードをもう一度タップで出す
  if (down && B.choose) {
    const h = down.e;
    down = null;
    if (B.sel === h) playHand(h);
    else {
      B.sel = h;
    }
  }
  down = null;
});
canvas.addEventListener('pointercancel', () => {
  if (drag && drag.mesh.parent !== handLayer) toOverlay(drag.mesh);
  drag = null;
  down = null;
});
addEventListener('keydown', e => {
  if (e.key === 'Escape' && B && $('#modal').classList.contains('hide') && (paused || !B.sel)) {
    setPause(!paused);
    e.preventDefault();
    return;
  } // Esc で一時停止
  if (paused) return;
  if (!B || !B.choose || !$('#modal').classList.contains('hide')) return;
  const n = +e.key;
  if (n >= 1 && n <= B.pHand.length) {
    const h = B.pHand[n - 1];
    if (B.sel === h) playHand(h);
    else {
      B.sel = h;
    }
    e.preventDefault();
  } else if ((e.key === 'Enter' || e.key === ' ') && B.sel) {
    playHand(B.sel);
    e.preventDefault();
  } else if (e.key === 'Escape') B.sel = null;
});
