// 毎フレームの処理

let last = performance.now(),
  animClock = 0;
/** 待っている処理（wait・delay など）のうち、時間が来たものを進める */
function stepTimers() {
  for (let i = timers.length - 1; i >= 0; i--)
    if (timers[i].at <= gameNow) {
      const t = timers[i];
      timers.splice(i, 1);
      t.r();
    }
}
function stepCamera(now, dt) {
  const k = 1 - Math.exp(-dt * (RM ? 10 : cam.tLook ? 2.6 : 5.5));
  if (cam.tLook) cam.tQuat.copy(lookQ(cam.tPos, new V3(cam.tLook.x + Math.sin(now / 7000) * 14, cam.tLook.y, cam.tLook.z)));
  cam.pos.lerp(cam.tPos, k);
  cam.quat.slerp(cam.tQuat, k);
  cam.fov += (cam.tFov - cam.fov) * k;
  camera.position.copy(cam.pos);
  camera.quaternion.copy(cam.quat);
  if (Math.abs(camera.fov - cam.fov) > 1e-3) {
    camera.fov = cam.fov;
    camera.updateProjectionMatrix();
  }
  if (cam.arrive && cam.pos.distanceTo(cam.tPos) < 0.05 && cam.quat.angleTo(cam.tQuat) < 0.01) {
    const done = cam.arrive;
    cam.arrive = null;
    done();
  }
}
/** 自分の手札を、並ぶ場所へ近づける */
function stepHand(dt) {
  if (!B || !B.pHand.length) return;
  const to = handTargets(),
    k = 1 - Math.exp(-dt * 14);
  B.pHand.forEach((e, i) => {
    if (e === drag || busy(e.mesh) || e.mesh.parent !== handLayer) return;
    e.mesh.position.lerp(to[i].p, k);
    e.mesh.quaternion.slerp(to[i].q, k);
    e.mesh.scale.lerp(new V3(to[i].s, to[i].s, to[i].s), k);
  });
}
/** 流れる株価表示と、絵が動くカード（0.12秒ごとに描き直す） */
function stepPictures(now, dt) {
  tickers.forEach(t => {
    t.offset.x = (t.offset.x + dt * t.userData.speed) % 1;
  });
  animClock += dt;
  if (!animTex.length || animClock <= 0.12) return;
  animClock = 0;
  const hue = ((now / 4000) * 360) % 360;
  animTex.forEach(a => {
    drawCard(a.ctx, a.id, {k: 2, hidden: true, hue, tilt: Math.floor(now / 1400) % 2});
    a.t.needsUpdate = true;
  });
}
/** うしろのぼかしの強さを、いまの場面の強さへ近づける */
function stepBlur(dt) {
  const k = 1 - Math.exp(-dt * 4),
    atTable = (cam.mode === 'seat' || cam.mode === 'top') && B,
    inLobby = !lobbyEl.classList.contains('hide') || !quizEl.classList.contains('hide');
  blurAmt += ((VS ? (VS.m ? 1 : vsHomeBlur()) : atTable ? 1 : 0) - blurAmt) * k;
  lobbyBlur += ((inLobby ? 1 : 0) - lobbyBlur) * k;
}
function drawScene() {
  if (VS) vsStep();
  if (VS && VS.split > 0.001) vsDrawSplit();
  else renderFrame();
  if (handLayer.children.length) renderOver(() => renderer.render(handScene, handCam)); // 手札は画面に直接重ねる
  if (conf.visible && conf.parent === confScene) renderOver(() => renderer.render(confScene, camera)); // 勝ったときの紙吹雪はいちばん手前
}
function frame(now) {
  const dt = paused ? 0 : Math.min(0.05, (now - last) / 1000);
  if (!paused) gameNow += Math.min(50, now - last);
  last = now;
  stepTimers();
  stepTweens(gameNow);
  stepCamera(now, dt);
  handLayer.position.y += ((cam.mode === 'top' ? -innerHeight * 0.8 : 0) - handLayer.position.y) * (1 - Math.exp(-dt * 8)); // 2枚をめくるときは手札を画面の下へ下げる
  placeSelBtn();
  placePileCounts();
  placeCmp();
  stepHand(dt);
  stepPictures(now, dt);
  stepConfetti(dt);
  stepBlur(dt);
  const covered = tw && !tw.out && (tw.boot || tw.n > 60); // タイトルではカードの壁が全部をおおうので、うしろの取引所は描かない（合間の画面から戻るときは、おおい終わるまで描く）
  if (!covered) drawScene();
  requestAnimationFrame(frame);
}
