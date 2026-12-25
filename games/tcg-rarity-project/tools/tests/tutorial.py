# チュートリアルの窓（v3.20）：最初の対戦の開幕と、最初の対戦のあとホームに戻ったとき。1回だけ
import asyncio, sys, json
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from draftstep import do_draft
from playwright.async_api import async_playwright
def ck(n,c,x=''): print('OK ' if c else 'NG ', n, x, flush=True)
START="[...document.querySelectorAll('#lobby button')].find(e=>e.textContent.trim()==='対戦する'&&e.offsetWidth).click()"
async def main():
    real='real' in sys.argv
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for W,H,t in ([(1000,640,'pc')] if real else [(1280,800,'pc'),(390,844,'ph')]):
            pg, errs = await newpage(b, W, H); E=pg.evaluate; box=lambda: pg.inner_text('#mBox'); on=lambda: E("!document.querySelector('#modal').classList.contains('hide')")
            await pg.click('#bNew'); await do_draft(pg, 12); await pg.wait_for_timeout(600); ck(t+' ドラフトのあとは何も出ない', not await on())
            await E(START); await pg.wait_for_selector('#ibOk', timeout=90000); await pg.wait_for_timeout(500); x=await box(); ck('開幕の窓', x.replace('\n','')=='カードバトルルールは簡単。価値が高くてレアなカードが強い！これは強そう！と思ったカードを出してみよう！わかった', x.split('\n')); await pg.screenshot(path=f'/tmp/shots4/tu1_{t}.png')
            await pg.wait_for_timeout(2500); ck('閉じるまで、選ぶ案内も出ず、キーでも出せない', await E("document.querySelector('#guide').classList.contains('hide')")); await pg.keyboard.press('1'); ck('　窓はそのまま', await on())
            await pg.click('#ibOk'); await pg.wait_for_selector('#guide:not(.hide)', timeout=30000); ck('閉じると「出したいカードを選べ！」', not await on()); await pg.screenshot(path=f'/tmp/shots4/tu2_{t}.png')
            if real:
                for i in range(1500):
                    if await E("!document.querySelector('#lobby').classList.contains('hide')"): break
                    if await E("!!document.querySelector('#endBox:not(.hide) button.pri')"): await E("document.querySelector('#endBox button.pri').click()")
                    elif await E("!document.querySelector('#guide').classList.contains('hide')"): await pg.keyboard.press('1'); await pg.wait_for_timeout(120); await pg.keyboard.press('1')
                    elif await on(): await E("(document.querySelector('#pOk')||document.querySelector('#ibOk'))?.click()")
                    await pg.wait_for_timeout(500)
                ck('対戦の途中で2回目は出ない・最後まで進んだ', i<1499, i)
            else: # 途中でやめてから、もう一度
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400); q=await E("[...document.querySelectorAll('#pauseOv button')].map(e=>e.textContent.trim())"); await E("[...document.querySelectorAll('#pauseOv button')].find(e=>/やめる/.test(e.textContent)).click()"); await pg.wait_for_timeout(600)
                if await on(): await pg.click('#cYes')
                await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(700); ck('途中でやめたときは、おわりの窓は出ない', not await on(), q)
                await E(START); await pg.wait_for_selector('#guide:not(.hide)', timeout=90000); ck('やり直しでは、開幕の窓は出ない', not await on()); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(400); await E("[...document.querySelectorAll('#pauseOv button')].find(e=>/やめる/.test(e.textContent)).click()"); await pg.wait_for_timeout(600)
                if await on(): await pg.click('#cYes')
                await pg.wait_for_selector('#lobby:not(.hide)'); await E("__dbg.sim('p')")
            await pg.wait_for_selector('#ibOk', timeout=20000); await pg.wait_for_timeout(900); x=await box(); ck('ホームに戻ったときの窓', x.replace('\n','')=='納得いった？対戦お疲れ様！次は何をしたい？やることに行き詰ったら、実績を見てみよう！わかった' and await E("!!document.querySelector('#lNav [data-tab=home][aria-current], #lFoot [data-tab=home][aria-current], #lobby:not(.hide)')"), x.split('\n')); await pg.screenshot(path=f'/tmp/shots4/tu3_{t}.png')
            ck('窓のあいだは、お知らせも市場の吹き出しも出ない', not await E("document.querySelector('#lToast').classList.contains('on')||document.querySelector('#lStock').classList.contains('on')"))
            await pg.click('#ibOk'); await pg.wait_for_timeout(1900); ck('閉じると、お知らせと市場の吹き出しが出る', await E("document.querySelector('#lStock').classList.contains('on')"), await pg.inner_text('#lToast')); await pg.screenshot(path=f'/tmp/shots4/tu4_{t}.png')
            ck('セーブに印', json.loads(await E("localStorage.getItem(Object.keys(localStorage).find(k=>/\"owned\"/.test(localStorage[k])))"))['stats'].get('tut')=={'battle':1,'after':1})
            await E("__dbg.sim('c')"); await pg.wait_for_timeout(900); ck('2戦目のあとは出ない', not await on())
            if not real:
                # ふつうのリセット（はじめから）では出ない
                await pg.reload(); await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=60000); await pg.wait_for_timeout(1500)
            print(t,'errs',errs, flush=True); await pg.close()
        if not real:
            pg, errs = await newpage(b, 1280, 800, open('/tmp/lobby_save.json').read()); E=pg.evaluate; on=lambda: E("!document.querySelector('#modal').classList.contains('hide')")
            await pg.click('#bNew'); await pg.click('#cYes'); await do_draft(pg, 9); await E(START); await pg.wait_for_selector('#guide:not(.hide)', timeout=90000); ck('前から遊んでいる人が「はじめから」にしても、開幕の窓は出ない', not await on()); print('errs',errs); await pg.close()
        await b.close()
asyncio.run(main())
