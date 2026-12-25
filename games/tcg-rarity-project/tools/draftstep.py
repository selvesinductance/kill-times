# ドラフトを通る（v3.12）：袋をボタンで開ける → 説明の窓を閉じる → n枚えらぶ → 決定
async def do_draft(pg, n=9, go=True):
    if await pg.query_selector('#draft.hide'):
        await pg.wait_for_selector('#pkBtnOpen', timeout=60000); await pg.wait_for_timeout(300)
        for _ in range(80):  # 絵の用意ができるまで待って押す
            await pg.evaluate("document.querySelector('#pkBtnOpen')?.click()"); await pg.wait_for_timeout(250)
            if not await pg.query_selector('#pkBtnOpen'): break
        await pg.wait_for_selector('#ibOk', timeout=60000); await pg.click('#ibOk')
    await pg.wait_for_function("document.querySelectorAll('#dGrid .pick.open').length===20", timeout=60000)
    for i in range(n): await pg.evaluate(f"document.querySelectorAll('#dGrid .pick .pkc')[{i}].click()")
    if go: await pg.click('#dGo'); await pg.wait_for_selector('#lobby:not(.hide)')
