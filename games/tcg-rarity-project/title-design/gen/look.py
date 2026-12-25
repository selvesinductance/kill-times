# キャンバスに出したボードを、同じ絵で手元に描いて確かめる
import asyncio, re, glob, json
from playwright.async_api import async_playwright
P='/home/claude/title-design/project/'; I='/home/claude/title-design/img/'
M={'12cbe8eb64a85a0de3e78c2ac68517c3':'floor_pc','fd6c0ab09b15de2f7628be0842cb9e98':'floor_ph'}
ns={}; src=open('/home/claude/title-design/gen/build_title.py',encoding='utf-8').read(); exec(re.search(r'IMG=dict.*',src)[0],ns); M.update({v:k for k,v in ns['IMG'].items()})
async def main():
    c=json.load(open(P+'canvas.json',encoding='utf-8'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for f in c['order']:
            q=c['boards'][f]; s=open(P+f,encoding='utf-8').read(); s=re.sub(r'/_blob/(\w+)',lambda m:'file://'+I+M[m[1]]+'.jpg',s).replace('<script src="./support.js"></script>',''); h=re.search(r'<helmet>(.*?)</helmet>',s,re.S)[1]; s=s.replace('<helmet>','').replace('</helmet>',''); open('/tmp/lk.html','w',encoding='utf-8').write(s)
            pg=await b.new_page(viewport={'width':q['w'],'height':q['h']}); await pg.goto('file:///tmp/lk.html'); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500); n=f.split('.')[0]; await pg.screenshot(path=f'/tmp/shots4/tl_{n}.png')
            print(n, await pg.evaluate("(()=>{const r=e=>{const g=document.createRange();g.selectNodeContents(e);const x=g.getBoundingClientRect();return [x.left,x.right].map(v=>+v.toFixed(0))};return JSON.stringify({b:[...document.querySelectorAll('button')].map(e=>{const x=e.getBoundingClientRect();return [x.left,x.right,x.top,x.bottom].map(Math.round)}),t:[...document.querySelectorAll('h1 span,p span')].map(r)})})()")); await pg.close()
        await b.close()
asyncio.run(main())
