// 3D の土台：描画の設定、光、材質、布や木の絵

const V3 = THREE.Vector3;
const canvas = $('#gl');
let renderer;
try {
  renderer = new THREE.WebGLRenderer({canvas, antialias: true});
} catch (e) {
  titleNg('このブラウザでは3D表示（WebGL）が使えないようです。');
  throw e;
}
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;
const maxAniso = renderer.capabilities.getMaxAnisotropy();
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, 1, 0.5, 1600);
scene.add(camera);
// 自分の手札：空間ではなく画面に直接描く（正射影のカメラ。単位は画面の px、原点は画面の真ん中、上が +y）
const handScene = new THREE.Scene(),
  handCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 3000),
  handLayer = new THREE.Group();
handScene.add(handLayer);
handCam.position.z = 1500;
handCam.updateMatrixWorld(); // カードは z=0〜400 あたり。カメラを手前に置くと、クリックの判定（光線の出発点）もカードより手前になる
handScene.add(new THREE.AmbientLight(0xffffff, 0.66));
{
  const l = new THREE.DirectionalLight(0xfff6ea, 0.3);
  l.position.set(-0.3, 0.6, 1);
  handScene.add(l);
}
const handLight = new THREE.PointLight(0xfff6ea, 0.95, 5, 1.5);
handLight.position.set(0, 0.8, -0.6);
camera.add(handLight);

const TABLE_Z = -6,
  TW = 10,
  TL = 22; // 大理石の机：幅1m×長さ2.2m。2人は短い辺に座る（自分は手前、CPUは奥）
const SLOT_P = new V3(0, 0.03, TABLE_Z + 0.9),
  SLOT_C = new V3(0, 0.03, TABLE_Z - 0.9); // 2枚のすき間は約9cm
const PILE_P = new V3(3.2, 0.01, TABLE_Z + 4.5),
  PILE_C = new V3(-3.2, 0.01, TABLE_Z - 4.5);
const DISC = new V3(-3.0, 0, TABLE_Z); // 使い終わったカードを散らかして置く場所（2人で共通）
const CW = 0.63,
  CH = 0.88,
  SLOT_S = 1,
  HIST_S = 0.72,
  PILE_S = 1;
const qUp = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0));
const qDown = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0));

function canvasTex(w, h, fn, rep) {
  const cv = document.createElement('canvas');
  cv.width = w;
  cv.height = h;
  const ctx = cv.getContext('2d');
  fn(ctx, w, h);
  const t = new THREE.CanvasTexture(cv);
  t.anisotropy = maxAniso;
  if (rep) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(rep[0], rep[1]);
  }
  t.userData = {cv, ctx};
  return t;
}
const std = (color, o = {}) => new THREE.MeshStandardMaterial({color, roughness: 0.8, ...o});
function inst(geo, mat, list, shadow) {
  const m = new THREE.InstancedMesh(geo, mat, list.length),
    d = new THREE.Object3D();
  list.forEach((t, i) => {
    d.position.set(t[0], t[1], t[2]);
    d.rotation.set(0, t[3] || 0, 0);
    d.scale.setScalar(t[4] || 1);
    d.updateMatrix();
    m.setMatrixAt(i, d.matrix);
  });
  if (shadow) {
    m.castShadow = true;
    m.receiveShadow = true;
  }
  scene.add(m);
  return m;
}
