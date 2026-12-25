"""前の版と後の版を、まったく同じ条件で動かして、画面が1画素も変わらないかを比べる。
時計と乱数を決まったものに差しかえ、同じ操作をして、3Dの画面・ページの中身・2Dの絵のハッシュを記録する。
使い方：replay.py 前.html 後.html [幅 高さ]"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

INIT = r"""(()=>{
let a=12345;window.__seed=n=>{a=n};Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
let T=1000;window.__setT=n=>{T=n};const B=1766620800000,RD=Date,st=window.setTimeout.bind(window);performance.now=()=>T;class D extends RD{constructor(...x){x.length?super(...x):super(B+T)}static now(){return B+T}}window.Date=D;
let id=1;const tm=new Map(),rf=new Map();window.setTimeout=(f,d=0,...x)=>{tm.set(++id,{at:T+Math.max(0,+d||0),f,x});return id};window.clearTimeout=i=>tm.delete(i);window.setInterval=(f,d,...x)=>{tm.set(++id,{at:T+d,f,x,d});return id};window.clearInterval=i=>tm.delete(i);
window.requestAnimationFrame=f=>{rf.set(++id,f);return id};window.cancelAnimationFrame=i=>rf.delete(i);
Object.defineProperty(document,'fonts',{value:{load:()=>Promise.resolve([]),ready:Promise.resolve(),check:()=>true,addEventListener(){}}});
{const o=HTMLCanvasElement.prototype.getContext;let f=0;HTMLCanvasElement.prototype.getContext=function(t,...x){if(!f&&/webgl/.test(t)){f=1;__seed(7)}return o.call(this,t,...x)}} // 床や木の模様の乱数を、3D を作り始めるところでそろえる（タイトルを先に出す版とも比べられるように）
const h=s=>{let x=2166136261;for(let i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)}return (x>>>0).toString(16)};
let on=true;for(const P of [WebGLRenderingContext.prototype,window.WebGL2RenderingContext&&WebGL2RenderingContext.prototype])if(P)for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])if(P[k]){const o=P[k];P[k]=function(...x){if(on)return o.apply(this,x)}} // 写真を撮る前の2コマだけ本当に描く（影は前のコマのものを使うため）。ALL=1 なら全部のコマを描く（影を休ませる版どうしは、これで比べる）
window.__log=[];window.__want=null;
if(window.__all)document.addEventListener('DOMContentLoaded',()=>{const e=document.createElement('style');e.textContent='#lobby *{animation-play-state:paused!important}';document.head.append(e)}); // ホームの枠は本物の時計で切り替わるので、遅い ALL のときは止める
window.__run=async n=>{for(let i=0;i<n;i++){on=!!window.__all||(!!window.__want&&i>=n-3);T+=1000/60;for(const [k,t] of [...tm].sort((p,q)=>p[1].at-q[1].at))if(t.at<=T&&tm.has(k)){if(t.d)t.at+=t.d;else tm.delete(k);try{t.f(...t.x)}catch(e){__log.push(['エラー',String(e)])}}
 const q=[...rf.values()];rf.clear();for(const f of q)f(T);if(window.__want&&i===n-1){__log.push([__want,'3D',h(document.querySelector('#gl').toDataURL())]);__want=null}
 if(i%4===3||i===n-1)await new Promise(r=>st(r,0));else await null}};
window.__shot=async(tag,n)=>{__want=tag;await __run(n);__log.push([tag,'中身',h([...document.body.children].filter(e=>e.tagName!=='SCRIPT'&&e.tagName!=='STYLE').map(e=>e.outerHTML).join('').replace(/blob:[^"')]*/g,'').replace(/lk\d+/g,'lk'))]);let s='';for(const c of document.querySelectorAll('canvas:not(#gl)'))if(c.width&&c.getClientRects().length)s+=h(c.toDataURL());__log.push([tag,'2D',h(s)])};
window.__key=k=>dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true}));window.__vis=s=>{const e=document.querySelector(s);return !!e&&e.getClientRects().length>0};window.__click=s=>{const e=document.querySelector(s);if(!e)throw Error('ない '+s);e.click()};
})()"""

SCENE = r"""async()=>{
await __shot('タイトル1',5);await __shot('タイトル2',90);__seed(50);__click('#bCont');await __shot('ホーム1',20);await __shot('ホーム2',100);
for(const t of ['log','market','deck','shop','settings','home']){go(t);await __shot('画面 '+t,8)}
go('log');__click('[data-logsub=ach]');await __shot('実績',6);go('deck');__click('[data-dksub=dex]');await __shot('図鑑',6);showCard(3);await __shot('カードの窓',4);closeModal();go('home');
__dbg.S.stats.tut={battle:1,after:1};
for(let m=0;m<2;m++){__seed(100+m);startMatch();let c=0,k=0;for(let i=0;i<260&&!__vis('#endBox');i++){if(__vis('#pOk'))__click('#pOk');if(__dbg.choosing){k++;await __shot(`対戦${m} ${k}手目`,40);__key(String(1+k%3));await __run(4);__key(String(1+k%3))}await (i%7?__run(12):__shot(`対戦${m} 途中${++c}`,12))}
 for(let i=0;i<60&&!__vis('#lobby');i++){if(__vis('#endBox')){await __shot(`対戦${m} 終わり${i}`,90);__click('#toClose')}if(__vis('#pOk'))__click('#pOk');await __run(10)}await __shot(`対戦${m} あと`,40)}
__dbg.S.gpack=2;go('shop');await __run(4);__seed(200);__click('[data-pack]');await __shot('袋',50);__click('#pkBtnOpen');await __run(150);if(__vis('#pkAll'))__click('#pkAll');await __shot('パック',60);__click('#pkClose');await __shot('パックのあと',30);
__seed(250);__click('[data-quiz]');await __shot('相場当て',30);__click('#qzQuit');await __run(20);if(__vis('#qzBack'))__click('#qzBack');await __run(10);
go('settings');await __run(4);__click('[data-title]');await __shot('タイトルに戻る',40);__seed(300);__click('#bVs');await __shot('対人ホーム',120);__seed(400);__click('#vGo');await __run(160);
for(let i=0;i<4;i++){await __shot(`対人 手札${i}`,20);for(const k of ['1','1','7','7']){__key(k);await __run(20)}await __shot(`対人 めくり${i}`,60);await __shot(`対人 結果${i}`,110);await __run(120)}
return __log}"""


async def run(browser, path, w, h):
    cx = await browser.new_context(viewport={'width': w, 'height': h})
    pg = await cx.new_page()
    er = []
    pg.on('pageerror', lambda e: er.append(str(e)[:200]))

    async def route(r):
        u = r.request.url
        if 'three.min.js' in u:
            await r.fulfill(path='/tmp/three/package/build/three.min.js', content_type='application/javascript')
        elif 'fonts.g' in u:
            await r.abort()
        else:
            await r.continue_()

    await cx.route('**/*', route)
    save = open(os.environ.get('SAVE', '/tmp/lobby_save.json')).read()
    await pg.add_init_script(('window.__all=1;' if os.environ.get('ALL') else '') + INIT + f";localStorage.setItem('tcg-rarity-battle-v1',{json.dumps(save)})")
    await pg.goto('file://' + path)
    # ボタンが押せるようになるまで進め（v3.61 からは、3D の用意がタイトルのあと）、そこから20コマ動かして、時計を同じ時刻にそろえる
    await pg.evaluate("""async()=>{const b=document.querySelector('#bNew'),t=document.querySelector('#title');
for(let i=0;i<4000&&(t.classList.contains('hide')||b.disabled);i++)await __run(1);__setT(50000);await __run(20);__setT(100000)}""")
    try:
        log = await pg.evaluate(SCENE.split('\nfor(const t of')[0] + '\nreturn __log}' if os.environ.get('SHORT') else SCENE)  # SHORT=1 はホームまで
    except Exception as e:
        log = await pg.evaluate('__log')
        er.append('止まった：' + str(e)[:300])
    await cx.close()
    return log, er


async def main():
    a, b = sys.argv[1:3]
    w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (800, 500)
    async with async_playwright() as p:
        args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
        br = [await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=args) for _ in range(2)]
        (la, ea), (lb, eb) = await asyncio.gather(run(br[0], a, w, h), run(br[1], b, w, h))
        diff = [(x, y) for x, y in zip(la, lb) if x != y]
        print(f'{w}x{h} くらべた数 {len(la)} / {len(lb)}、ちがう数 {len(diff)}、エラー 前{ea} 後{eb}')
        for x, y in diff[:60]:
            print(' ', x, y)
        for x in br:
            await x.close()
        sys.exit(1 if diff or len(la) != len(lb) or ea or eb else 0)


asyncio.run(main())
