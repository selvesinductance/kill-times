import asyncio, sys
from playwright.async_api import async_playwright
W,H = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv)>2 else (1280,800)
tag = sys.argv[3] if len(sys.argv)>3 else 'd'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg = await b.new_page(viewport={'width':W,'height':H})
        errs=[]
        pg.on('console', lambda m: errs.append(f'{m.type}: {m.text}') if m.type in ('error','warning') else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        async def route(r):
            u=r.request.url
            if 'three.min.js' in u: await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
            elif 'fonts.g' in u: await r.abort()
            else: await r.continue_()
        await pg.route('**/*', route)
        await pg.goto('file:///home/claude/battle/index.html')
        await pg.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=20000)
        await pg.wait_for_timeout(2500)
        await pg.screenshot(path=f'/tmp/shots2/{tag}1_title.png')
        await pg.click('#bNew')
        await pg.wait_for_selector('#draft:not(.hide)')
        picks = await pg.query_selector_all('#dGrid .pick')
        for x in picks[:9]: await x.click()
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=f'/tmp/shots2/{tag}2_draft.png')
        await pg.click('#dGo')
        await pg.wait_for_selector('#lobby:not(.hide)')
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f'/tmp/shots2/{tag}3_lobby.png')
        await pg.click('#lGo')
        shot=0; nprompt=0
        for i in range(400):
            await pg.wait_for_timeout(250)
            if await pg.is_visible('#endBox'): break
            if await pg.is_visible('#modal'):
                await pg.screenshot(path=f'/tmp/shots2/{tag}_place.png'); await pg.click('#pOk'); continue
            t = await pg.inner_text('#msg')
            if await pg.evaluate('__dbg.choosing'):
                nprompt+=1
                if nprompt==4: await pg.wait_for_timeout(500); await pg.screenshot(path=f'/tmp/shots2/{tag}4b_later.png')
                if shot==0: await pg.wait_for_timeout(600); await pg.screenshot(path=f'/tmp/shots2/{tag}4_hand.png'); shot=1
                await pg.keyboard.press('1'); await pg.wait_for_timeout(300)
                if shot==1: await pg.screenshot(path=f'/tmp/shots2/{tag}5_selected.png'); shot=2
                await pg.keyboard.press('1')
            elif ('点' in t or 'シンクロ' in t) and shot==2:
                await pg.screenshot(path=f'/tmp/shots2/{tag}6_reveal.png'); shot=3
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=f'/tmp/shots2/{tag}7_end.png')
        for k in range(8): # 終わりの窓は3段（勝ち負けと所持金 → もらったカード → 大引け）
            if await pg.is_visible('#lobby'): break
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#toClose'): await pg.click('#toClose')
            await pg.wait_for_timeout(700)
        for i in range(20):
            await pg.wait_for_timeout(300)
            if await pg.is_visible('#modal') and await pg.query_selector('#pOk'): await pg.click('#pOk')
            if await pg.is_visible('#lobby'): break
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=f'/tmp/shots2/{tag}8_result.png')
        for tb in ['deck','market','shop']:
            await pg.click(f'[data-tab={tb}]'); await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'/tmp/shots2/{tag}9_{tb}.png')
        print('\n'.join(errs[:30]) or 'no errors')
        await b.close()
asyncio.run(main())
