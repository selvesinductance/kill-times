// 起動の前半：まずタイトルとカードの壁だけを出し、そのうしろで残り（3D と合間の画面）を読み込む（v3.61）。
// 残りの用意ができたら、boot.js がタイトルのボタンを押せるようにする

const titleNg = text => ($('#tNg').textContent = text); // 「読み込み中です…」を、読み込めなかった知らせに書きかえる
const nextFrame = () => Promise.race([new Promise(r => requestAnimationFrame(r)), wait(200)]); // 裏のタブでは描画が止まるので、待ちすぎない
const threeLoaded = new Promise(r => {
  const s = document.createElement('script');
  s.src = $('#three').href;
  s.onload = () => r(true);
  s.onerror = () => r(false);
  document.head.append(s);
});
(async () => {
  const o = peek();
  hasSave = goodSave(o);
  if (hasSave) {
    setListed(o.listed);
    S = o; // 壁のカードの右上の引用に使う。ちゃんと読むのは boot.js の load()
  }
  if (document.fonts && document.fonts.load)
    await Promise.race([
      Promise.all([
        document.fonts.load('900 24px "Noto Sans JP"', $('#title').textContent),
        document.fonts.load('700 16px "Noto Sans JP"', $('#title .t0').textContent)
      ]),
      wait(3500)
    ]).catch(() => {});
  $('#loading').remove();
  showTitle();
  await nextFrame();
  await nextFrame(); // ここまでで、タイトルが画面に出ている
  if (!(await threeLoaded)) return titleNg('3D表示の部品を読み込めませんでした。ページを読み込み直してください。');
  const s = document.createElement('script');
  s.textContent = $('#late').textContent;
  document.body.append(s);
})();
