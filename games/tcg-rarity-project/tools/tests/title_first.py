# タイトルを先に出して、3D はそのうしろで用意する（v3.61）
import asyncio,json,sys
from playwright.async_api import async_playwright
ng=0
def ok(n,v,*a):
    global ng; ng+=not v; print(('OK ' if v else 'NG ')+n,*a,flush=True)
SV=open('/tmp/lobby_save.json').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        async def opn(three='ok',save=SV,W=1280,H=800,init='',delay=0):
            cx=await b.new_context(viewport={'width':W,'height':H}); pg=await cx.new_page(); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            async def route(r):
                if 'three.min.js' in r.request.url:
                    if three=='ng': return await r.abort()
                    await asyncio.sleep(delay); await r.fulfill(path='/tmp/three/package/build/three.min.js',content_type='application/javascript')
                elif 'fonts.g' in r.request.url: await r.abort()
                else: await r.continue_()
            await cx.route('**/*',route); await pg.add_init_script((f"if(!localStorage.getItem('tcg-rarity-battle-v1'))localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(save)});" if save else '')+init)
            await pg.goto('file:///home/claude/battle/index.html',wait_until='commit'); await pg.wait_for_selector('#title:not(.hide)',timeout=30000); return cx,pg,er
        # 3D が来るまで
        for save in (SV,None):
            k='セーブあり' if save else 'セーブなし'; cx,pg,er=await opn(save=save,delay=3); E=pg.evaluate
            ok(k+' 3D を待たずにタイトルが出る',await E("!window.THREE")); await pg.wait_for_timeout(700)
            ok(k+' 読み込み中の文が出ている',await E("document.querySelector('#tNg').textContent==='読み込み中です…'&&document.querySelector('#tNg').getClientRects().length>0"))
            ok(k+' ボタンは全部押せない',await E("[...document.querySelectorAll('#title .acts .btn')].every(b=>b.disabled)")); ok(k+' つづきからの有無',await E("document.querySelector('#bCont').classList.contains('hide')")==(not save)); ok(k+' 壁が流れている',await E("tw&&tw.n>5&&tw.slots.size>10"))
            for s in ('#bNew','#bVs')+(('#bCont',) if save else ()):
                q=await pg.locator(s).bounding_box(); await pg.mouse.click(q['x']+50,q['y']+20)
            q=await pg.locator('#bNew').bounding_box(); await pg.mouse.move(q['x']+50,q['y']+20); await pg.mouse.down(); await pg.wait_for_timeout(500); hd=await E("!!document.querySelector('.holding')"); await pg.mouse.up(); await pg.keyboard.press('Enter'); await E("dispatchEvent(new Event('focus'))"); await E("dispatchEvent(new StorageEvent('storage',{key:'tcg-rarity-battle-v1'}))"); await E("document.dispatchEvent(new Event('visibilitychange'))"); await pg.set_viewport_size({'width':900,'height':700}); await pg.wait_for_timeout(200)
            ok(k+' 押しても・長押し・Enter でも進まない',not hd and await E("!document.querySelector('#title').classList.contains('hide')&&document.querySelector('#modal').classList.contains('hide')")); ok(k+' エラーなし（待っているあいだ）',not er,er)
            await pg.wait_for_selector('#bNew:enabled',timeout=30000); ok(k+' 用意ができたら押せて、Enter の行き先もそろう',await E("document.activeElement.id")==('bCont' if save else 'bNew')); ok(k+' 画面の大きさを変えたあとも合っている',await E("(()=>{const c=document.querySelector('#gl');return c.width===innerWidth&&c.height===innerHeight})()"))
            await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1500); ok(k+' そのまま始まる',await E("document.querySelector('#title').classList.contains('hide')&&"+("!document.querySelector('#lobby').classList.contains('hide')" if save else "!document.querySelector('#pack').classList.contains('hide')"))); ok(k+' エラーなし',not er,er); await cx.close()
        # 3D の部品が来ない・WebGL が使えない
        cx,pg,er=await opn('ng'); await pg.wait_for_timeout(800); ok('3D の部品が来ないときの知らせ',await pg.evaluate("[document.querySelector('#tNg').textContent,document.querySelector('#tNg').getClientRects().length>0,document.querySelector('#bNew').disabled]")==['3D表示の部品を読み込めませんでした。ページを読み込み直してください。',True,True]); await pg.screenshot(path='/tmp/ng1.png'); await cx.close()
        cx,pg,er=await opn(init="HTMLCanvasElement.prototype.getContext=(o=>function(t,...x){return /webgl/.test(t)?null:o.call(this,t,...x)})(HTMLCanvasElement.prototype.getContext);",W=390,H=844); await pg.wait_for_timeout(1500); ok('WebGL が使えないときの知らせ',await pg.evaluate("[document.querySelector('#tNg').textContent,document.querySelector('#tNg').getClientRects().length>0,document.querySelector('#bNew').disabled]")==['このブラウザでは3D表示（WebGL）が使えないようです。',True,True]); await pg.screenshot(path='/tmp/ng2.png'); await cx.close()
        # 新規上場したカードがあるセーブ・引用
        cx,pg,er=await opn(delay=1); await pg.wait_for_selector('#bNew:enabled'); r=await pg.evaluate("[N,CARDS.length,S.ownedSet instanceof Set,(S.listed||[]).length]"); ok('カードの数',r[0]==r[1]==1111+r[3] and r[2],r); ok('エラーなし',not er,er); await cx.close()
        await b.close(); print('NG',ng)
asyncio.run(main())
