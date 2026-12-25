// 起動の後半：タイトルのうしろで 3D を用意し、できたらボタンを押せるようにする

resize();
hasSave = load();
if (!hasSave) freshGame(START_MONEY);
(async () => {
  const fonts =
    document.fonts && document.fonts.load
      ? Promise.race([
          Promise.all([
            document.fonts.load(`900 92px "Noto Sans JP"`, 'レアリティ取引所対戦中につき相場は表示しておりません上場銘柄回目のあと'),
            document.fonts.load(`700 34px "Space Grotesk"`, 'ABC123')
          ]),
          wait(3500)
        ]).catch(() => {})
      : 0;
  setCam('title');
  refreshBoards(false);
  await warmUp();
  await fonts;
  backTex.userData.ctx.clearRect(0, 0, 500, 700);
  drawBack(backTex.userData.ctx, 2);
  backTex.needsUpdate = true;
  drawClocks();
  setInterval(drawClocks, 20000);
  last = performance.now();
  requestAnimationFrame(frame);
  ready = true;
  titleBtns();
  if (document.activeElement === document.body) titleFocus();
  startGloves();
})();
