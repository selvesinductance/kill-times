// 3D のカード

// カードの形
function roundedGeo(w, h, r) {
  const s = new THREE.Shape(),
    x = -w / 2,
    y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ShapeGeometry(s, 6),
    p = g.attributes.position,
    uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - x) / w, (p.getY(i) - y) / h);
  uv.needsUpdate = true;
  return g;
}
const CARD_GEO = roundedGeo(CW, CH, (CW * 14) / 250);
const blankTex = canvasTex(8, 8, x => {
  x.fillStyle = '#fff';
  x.fillRect(0, 0, 8, 8);
});
const texCache = new Map();
const animTex = [];
function cardTex(id) {
  if (texCache.has(id)) return texCache.get(id);
  const p = fontsFor(fontText(id)).then(() => {
    const cv = document.createElement('canvas');
    cv.width = 500;
    cv.height = 700;
    const ctx = cv.getContext('2d');
    drawCard(ctx, id, {k: 2, hidden: true});
    const t = new THREE.CanvasTexture(cv);
    t.anisotropy = maxAniso;
    t.userData = Object.assign(t.userData || {}, {alpha: fxAlpha(id)});
    if (CARDS[id][2] === '@gaming' || fxKind(id) === 'レンチキュラー') animTex.push({ctx, id, t});
    return t;
  });
  texCache.set(id, p);
  return p;
}
function clearTex() {
  for (const p of texCache.values()) p.then(t => t.dispose());
  texCache.clear();
  animTex.length = 0;
}
function makeCard(id) {
  const g = new THREE.Group();
  const front = new THREE.Mesh(
    CARD_GEO,
    new THREE.MeshStandardMaterial({map: blankTex, emissiveMap: blankTex, emissive: 0x1c1c1c, roughness: 0.92})
  );
  const back = new THREE.Mesh(CARD_GEO, backMat);
  back.rotation.y = Math.PI;
  back.position.z = -0.004;
  front.castShadow = back.castShadow = true;
  g.add(front, back);
  g.userData = {id, front, back};
  if (id != null) setFace(g, id);
  return g;
}
function setFace(g, id, withBack = true) {
  g.userData.id = id;
  return cardTex(id).then(t => {
    const m = g.userData.front.material;
    m.map = t;
    m.emissiveMap = t;
    const al = !!(t.userData && t.userData.alpha);
    m.transparent = al;
    m.alphaTest = al ? 0.02 : 0;
    m.needsUpdate = true;
    if (withBack) setBack(g, id);
  });
}
/* 裏の面：両面表・裏面ズレは、そのカードだけの裏。相手のカードも、手札・伏せて出したときからそのまま見える（v2.88） */
const backMats = new Map();
function setBack(g, id) {
  const b = g.userData.back;
  if (!b) return;
  if (id == null || !BACK_FX.has(fxKind(id))) {
    b.material = backMat;
    return;
  }
  if (!backMats.has(id)) {
    const t = canvasTex(500, 700, x => drawBackFor(x, id, 2));
    backMats.set(id, std(0xffffff, {map: t, emissiveMap: t, emissive: 0x1a1a1a, roughness: 0.6}));
  }
  b.material = backMats.get(id);
}
const sizeOf = id => CARDS[id][5] || 1;
function disposeCard(g) {
  if (!g) return;
  g.parent && g.parent.remove(g);
  g.userData.front.material.dispose();
}
