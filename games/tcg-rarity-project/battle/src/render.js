// 描画：うしろのぼかしと、画面の大きさ

// 背景ぼかし：対戦中は、フロア（hall）だけを半分の大きさで描いてぼかし、その上に卓のまわり（高い床・机・椅子・カード・手袋）をくっきり重ねる
const newRT = () => new THREE.WebGLRenderTarget(4, 4, {depthBuffer: true});
const blurRT = [newRT(), newRT(), newRT()], // 画面の 1/2 の大きさ（対戦中と、ぼかしが弱いあいだ）
  lobbyRT = [
    renderer.capabilities.isWebGL2 ? new THREE.WebGLMultisampleRenderTarget(4, 4, {depthBuffer: true}) : newRT(),
    newRT(),
    newRT()
  ]; // 画面の 1/4 の大きさ（合間。強くぼかすので、粗くても同じに見える。もとの絵だけは、ゆれたときにちらつかないようにふちをなめらかにする。v3.60）
const blurMat = new THREE.ShaderMaterial({
  uniforms: {tDiffuse: {value: null}, dir: {value: new THREE.Vector2()}},
  depthTest: false,
  depthWrite: false,
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
  fragmentShader:
    'uniform sampler2D tDiffuse; uniform vec2 dir; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv) * 0.227027; c += (texture2D(tDiffuse, vUv + dir) + texture2D(tDiffuse, vUv - dir)) * 0.1945946; c += (texture2D(tDiffuse, vUv + dir * 2.0) + texture2D(tDiffuse, vUv - dir * 2.0)) * 0.1216216; c += (texture2D(tDiffuse, vUv + dir * 3.0) + texture2D(tDiffuse, vUv - dir * 3.0)) * 0.054054; c += (texture2D(tDiffuse, vUv + dir * 4.0) + texture2D(tDiffuse, vUv - dir * 4.0)) * 0.016216; gl_FragColor = c; }'
});
const showMat = new THREE.MeshBasicMaterial({depthTest: false, depthWrite: false});
const quadScene = new THREE.Scene(),
  quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1),
  quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), blurMat);
quad.frustumCulled = false;
quadScene.add(quad);
let blurAmt = 0,
  lobbyBlur = 0;
function sizeBlur() {
  const v = renderer.getDrawingBufferSize(new THREE.Vector2()),
    fit = (set, k) => set.forEach(t => t.setSize(Math.max(4, Math.round(v.x / k)), Math.max(4, Math.round(v.y / k))));
  fit(blurRT, 2);
  fit(lobbyRT, 4);
}
/** 横と縦に1回ずつぼかす。RT は使う3枚の組、src はその中のもとの絵。rx・ry は広げる幅（RT の画素で数える）。ぼかした絵は RT[2] に入る */
function blurPass(RT, src, rx, ry) {
  const w = RT[0].width,
    h = RT[0].height;
  quad.material = blurMat;
  blurMat.uniforms.tDiffuse.value = RT[src].texture;
  blurMat.uniforms.dir.value.set(rx / w, 0);
  renderer.setRenderTarget(RT[1]);
  renderer.render(quadScene, quadCam);
  blurMat.uniforms.tDiffuse.value = RT[1].texture;
  blurMat.uniforms.dir.value.set(0, ry / h);
  renderer.setRenderTarget(RT[2]);
  renderer.render(quadScene, quadCam);
}
/** ぼかした絵を画面いっぱいに出す */
function showBlurred(RT) {
  renderer.setRenderTarget(null);
  quad.material = showMat;
  showMat.map = RT[2].texture;
  renderer.render(quadScene, quadCam);
}
// 影は、影を落とす物の並びが前に描いたときと変わったときだけ描き直す（v3.60）。
// 卓の側（scene の直下）は、出ている物を全部たどって、場所・向き・大きさ・形を数字の並びにして比べる。
// フロア（hall）の中の物は動かないので、直下の物が出ているかだけを見る。フロアで動く物を足したら、ここにも足すこと。
let shadowWas = [],
  shadowNow = [];
function shadowMoved() {
  const L = shadowNow;
  L.length = 0;
  // 影を落とす物と、それを載せている物だけを並べる（カメラや、影を落とさない板が動いても描き直さない）
  const walk = o => {
    if (!o.visible) return false;
    const at = L.length,
      p = o.position,
      q = o.quaternion,
      s = o.scale,
      m = o.material;
    let casts = !!(o.geometry && o.castShadow);
    L.push(o.id, p.x, p.y, p.z, q.x, q.y, q.z, q.w, s.x, s.y, s.z);
    // 透ける札（alphaTest）は、絵があとから届いたときも影の形が変わる
    if (casts) L.push(o.geometry.id, m.id, m.version, m.alphaTest > 0 && m.map ? m.map.version : 0);
    for (const c of o.children) if (walk(c)) casts = true;
    if (!casts) L.length = at;
    return casts;
  };
  for (const o of scene.children)
    if (o !== hall) walk(o);
    else for (const c of o.children) L.push(o.visible && c.visible ? 1 : 0);
  const moved = L.length !== shadowWas.length || L.some((v, i) => v !== shadowWas[i]);
  if (moved) [shadowWas, shadowNow] = [L, shadowWas];
  return moved;
}
canvas.addEventListener('webglcontextrestored', () => (shadowWas = []));
/** 必要なら影を描き直してから、全体を描く */
function renderWithShadow() {
  if (shadowMoved()) renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, camera);
}
/** 前に描いた絵を残したまま、その手前に重ねて描く */
function renderOver(draw) {
  renderer.autoClear = false;
  renderer.clearDepth();
  draw();
  renderer.autoClear = true;
}
/** 合間の画面のうしろ：取引所の全体を強めにぼかす（上にすりガラスの板を重ねる） */
function renderLobbyBack() {
  const low = lobbyBlur > 0.8, // ぼかしが弱いうちに粗くすると、四角いつぶが見える
    RT = low ? lobbyRT : blurRT;
  renderer.setRenderTarget(RT[0]);
  renderWithShadow();
  for (let i = 0; i < 3; i++) {
    const r = (1.2 + i * 1.3) * lobbyBlur * (low ? 0.5 : 1); // 広げる幅は RT の画素で数えるので、1/4 のときは半分で同じ広さになる
    blurPass(RT, i ? 2 : 0, r, r);
  }
  showBlurred(RT);
}
/** 対戦中：フロア（hall）だけをぼかし、その上に卓のまわりをはっきり重ねる。half は2画面のとき 2（横を2倍に引き伸ばして半分の幅に描くので、横のぼかしを広げる） */
function renderTable(half) {
  const near = scene.children.filter(o => o !== hall && !o.isLight && o.visible),
    r = 1.5 * blurAmt,
    rx = half > 1 ? r * 1.42 : r,
    ry = half > 1 ? r * 0.71 : r; // 2画面では横だけ2倍の強さにする。1回で広げると筋が出るので、弱めに4回
  near.forEach(o => (o.visible = false));
  renderer.setRenderTarget(blurRT[0]);
  renderer.render(scene, camera); // 影は前の画面のもの（卓の影が床に落ちる）
  near.forEach(o => (o.visible = true));
  for (let i = 0; i < 2 * half; i++) blurPass(blurRT, i ? 2 : 0, rx, ry);
  showBlurred(blurRT);
  const bg = scene.background;
  hall.visible = false;
  scene.background = null;
  renderOver(renderWithShadow);
  scene.background = bg;
  hall.visible = true;
}
function renderFrame(half = 1) {
  if (lobbyBlur > 0.02 && !B) renderLobbyBack();
  else if (blurAmt < 0.02) renderWithShadow();
  else renderTable(half);
}
/** 3D を初めて描くときの重い準備（色の計算の組み立てと、絵の送り込み）を、タイトルのうしろで少しずつすませる（v3.61） */
async function warmUp() {
  const all = [],
    RT = newRT();
  scene.traverseVisible(o => {
    if (o.isMesh) all.push([o, o.layers.mask, o.frustumCulled]);
  });
  all.forEach(([o]) => (o.layers.mask = 0));
  for (let i = 0; i < all.length;) {
    const end = performance.now() + 8;
    renderer.setRenderTarget(RT);
    do {
      const [o, mask, cull] = all[i++];
      o.layers.mask = mask;
      o.frustumCulled = false; // 画面の外の物も準備する
      renderer.render(scene, camera);
      o.layers.mask = 0;
      o.frustumCulled = cull;
    } while (i < all.length && performance.now() < end);
    renderer.setRenderTarget(null);
    await nextFrame();
  }
  all.forEach(([o, mask]) => (o.layers.mask = mask));
  RT.dispose();
  lobbyBlur = 1;
  renderLobbyBack(); // 影とぼかしも1回描いておく
  lobbyBlur = 0;
}
function resize() {
  const w = innerWidth,
    h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  handCam.left = -w / 2;
  handCam.right = w / 2;
  handCam.top = h / 2;
  handCam.bottom = -h / 2;
  handCam.updateProjectionMatrix();
  applyCamTarget();
  camera.updateProjectionMatrix();
  sizeBlur();
}
addEventListener('resize', resize);
