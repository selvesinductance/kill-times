import json, os, subprocess, sys
from playwright.sync_api import sync_playwright
os.environ.setdefault("NO_PROXY","127.0.0.1,localhost")
D="/opt/frame-emulator/sets/9bf4551534786df93bfded2f1f2dc9c0b3f22b2e24c0f783d806bfa05b617cb4/"
sv=subprocess.Popen(["/usr/local/bin/frame-emulator","serve","/home/claude/battle_view","--shell-dir",D+"shell","--runtime-dir",D+"runtime"],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
try:
    rd=json.loads(sv.stdout.readline())
    with sync_playwright() as pw:
        b=pw.chromium.connect_over_cdp(rd["cdp"]); pg=b.contexts[0].new_page(); pg.set_viewport_size({'width':1280,'height':860}); pg.emulate_media(color_scheme='dark')
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        url=rd["shellUrl"]; url+=("&" if "?" in url else "?")+"m=dark"; pg.goto(url); pg.wait_for_timeout(6000)
        fr=lambda: next(f for f in pg.frames if f.url.startswith(rd["contentOrigin"]+"/_f/"))
        f=fr(); f.evaluate("s=>localStorage.setItem('tcg-rarity-battle-v1',s)", open('/tmp/lobby_save.json').read()); pg.reload(); pg.wait_for_timeout(5000); f=fr()
        f.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=60000); f.evaluate("s=>document.querySelector(s).click()", '#bCont'); pg.wait_for_timeout(6000); pg.screenshot(path='/tmp/shots4/vw_0.png'); print('lobby', f.evaluate("document.querySelector('#lobby').className+'|'+document.querySelector('#title').className"), errs); pg.wait_for_timeout(2500)
        print('html theme', f.evaluate("document.documentElement.getAttribute('data-theme')"), 'ready', f.evaluate("document.querySelector('#lNav .achb').textContent")); pg.screenshot(path='/tmp/shots4/vw_home.png')
        f.evaluate("s=>document.querySelector(s).click()", '#lAch .achgo'); pg.wait_for_timeout(800); f.evaluate("s=>document.querySelector(s).click()", '[data-claim=b1]'); pg.wait_for_timeout(900); pg.screenshot(path='/tmp/shots4/vw_ach.png'); print('gpack', f.evaluate('__dbg.S.gpack'), 'theme', f.evaluate('__dbg.S.settings.theme'))
        f.evaluate("s=>document.querySelector(s).click()", '#lNav [data-tab=shop]'); pg.wait_for_timeout(900); print(f.evaluate("document.querySelector('[data-pack]').textContent")); pg.screenshot(path='/tmp/shots4/vw_shop.png')
        f.evaluate("s=>document.querySelector(s).click()", '#lNav [data-tab=log]'); pg.wait_for_timeout(500); f.evaluate("s=>document.querySelector(s).click()", '[data-claim=g5]'); pg.wait_for_timeout(300); print('money', f.evaluate('__dbg.S.money'), 'errs', errs)
        pg.wait_for_timeout(2500); pg.reload(); pg.wait_for_timeout(5000); f=fr(); f.wait_for_selector('#title:not(.hide) #bNew:enabled', timeout=60000); print('開き直しても残る', f.evaluate("JSON.stringify([__dbg.S.ach.b1,__dbg.S.gpack,__dbg.S.rep.r3])"))
finally:
    sv.terminate(); sv.wait(timeout=15)
