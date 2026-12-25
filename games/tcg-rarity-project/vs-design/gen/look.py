# 板を手元で写真に撮って、はみ出しを調べる
import asyncio,re,json,sys
from playwright.async_api import async_playwright
R='/home/claude/vs-design/'; P=R+'project/'; I=R+'img/'
B=json.load(open(R+'gen/blobs.json')); M={v:('bg_monitor_'+k[4:]+'A.jpg' if k[:4]=='mon_' else k+'n.png' if k in('r1','r3') else k+'.png' if k[0]=='c' else k+'.jpg') for k,v in B.items()}
async def m(which):
    c=json.load(open(P+'canvas.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for f in c['order']:
            if which and f.split('.')[0] not in which: continue
            q=c['boards'][f]; s=open(P+f,encoding='utf-8').read(); s=re.sub(r'/_blob/(\w+)',lambda m:'file://'+I+M[m[1]],s).replace('<script src="./support.js"></script>','').replace('<helmet>','').replace('</helmet>','')
            pg=await b.new_page(viewport={'width':q['w'],'height':q['h']}); er=[]; pg.on('pageerror',lambda e:er.append(str(e)))
            code=re.search(r'data-dc-script[^>]*>(.*?)</script>',s,re.S)[1]
            v=await pg.evaluate("(c)=>{const K=new Function('class DCLogic{constructor(){this.props={}}};'+c+';return Component')();const o={};const w=(x,p)=>{for(const k in x){const y=x[k];if(y&&typeof y==='object')w(y,p+k+'.');else o[p+k]=typeof y==='function'?'void 0':String(y)}};w(new K().renderVals(),'');return o}",code)
            s=re.sub(r'\{\{([\w.]+)\}\}',lambda m:v.get(m[1],'★穴'+m[1]),s)
            open('/tmp/lk.html','w',encoding='utf-8').write(s); await pg.goto('file:///tmp/lk.html'); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500); await pg.screenshot(path='/tmp/survey/vs_'+f.split('.')[0]+'.png')
            print(f,er,await pg.evaluate("""(()=>{const W=innerWidth,H=innerHeight;return JSON.stringify([...document.querySelectorAll('x-dc *')].filter(e=>{const x=e.getBoundingClientRect();return x.width&&(x.left<-1||x.top<-1||x.right>W+1||x.bottom>H+1||(e.scrollWidth>e.clientWidth+1&&e.clientWidth))}).map(e=>e.tagName+':'+e.textContent.trim().slice(0,14)))})()""")); await pg.close()
        await b.close()
asyncio.run(m(sys.argv[1:]))
