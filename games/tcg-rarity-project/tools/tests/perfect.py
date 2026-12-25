# 3対0で勝つと、終わりの窓の見出しが「Perfect!」（v3.51）。本当の対戦で確かめる
import asyncio,sys
sys.path.insert(0,'/home/claude/tools')
from test_lobby import newpage
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        async def run(tag,w,h,n,frm,want):
            pg,errs=await newpage(b,w,h,open('/tmp/lobby_save.json').read()); E=pg.evaluate; seen=set()
            await pg.click('#bCont'); await pg.wait_for_selector('#lobby:not(.hide)'); await pg.wait_for_timeout(1200); await E("__dbg.S.stats.tut={battle:1,after:1}")
            for g in range(n):
                await E(f"(()=>{{const S=__dbg.S;S.rev=0;const L=__dbg.order().slice({frm},{frm}+12);L.forEach(addOwned);S.deck=L;}})()"); await E("void startMatch()")
                for _ in range(500):
                    if await pg.is_visible('#endBox'): break
                    if await E("!!(__dbg.choosing)"): await pg.keyboard.press('1'); await pg.wait_for_timeout(100); await pg.keyboard.press('1')
                    await pg.wait_for_timeout(200)
                t=await pg.inner_text('#endTitle'); sc=(await pg.inner_text('#endSub .num')).strip(); a,c=[int(x) for x in sc.split('　')[0].split(' 対 ')]
                ok(f'{tag} {sc}',t==('Perfect!' if (a,c)==(3,0) else '勝利！' if a>c else '敗北' if c>a else '勝ち負けなし'),t); seen.add(t)
                if t=='Perfect!': await pg.wait_for_timeout(1600); await pg.screenshot(path=f'/tmp/perfect_{tag}.png')
                for _ in range(200):
                    if await pg.is_visible('#pOk'): await pg.click('#pOk')
                    if await pg.is_visible('#lobby'): break
                    if await pg.is_visible('#toClose'): await pg.click('#toClose')
                    await pg.wait_for_timeout(150)
                await pg.wait_for_timeout(600)
                if want<=seen: break
            ok(tag+' エラーなし',not errs,errs); await pg.close(); return seen
        for a in (sys.argv[1:] or ['pc','ph','mid']):
            if a=='pc': await run('pc',1280,800,3,0,{'Perfect!'})
            if a=='ph': await run('ph',390,844,3,0,{'Perfect!'})
            if a=='mid': print('出た見出し',await run('mid',900,700,8,450,{'勝利！'}))
        await b.close(); print('NG',ng)
asyncio.run(main())
