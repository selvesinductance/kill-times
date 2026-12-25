import asyncio,re,json
from playwright.async_api import async_playwright
P='/home/claude/card-design/project/'; I='/home/claude/card-design/img/'
M={'57f869d02876e126455ca9383277551f':'deck_pc.jpg','343d8e4014d935e144fe12f5b64722d3':'deck_ph.jpg','ff559bfd5dd1150f934656ea7202927c':'card.png','a215d148bcafa9ab47e8236e6e3d2786':'deckn_pc.jpg','eb426fbac183c9ea01a4a96f34731669':'decks_ph.jpg','c3ee4722bb4566d0fd3efbc03004d977':'card61.png'}
async def m():
    c=json.load(open(P+'canvas.json'))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for f in c['order']:
            q=c['boards'][f]; s=open(P+f,encoding='utf-8').read(); s=re.sub(r'/_blob/(\w+)',lambda m:'file://'+I+M[m[1]],s).replace('<script src="./support.js"></script>','').replace('<helmet>','').replace('</helmet>',''); open('/tmp/lk.html','w',encoding='utf-8').write(s)
            pg=await b.new_page(viewport={'width':q['w'],'height':q['h']}); await pg.goto('file:///tmp/lk.html'); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500); await pg.screenshot(path='/tmp/survey/cd_'+f.split('.')[0]+'.png')
            print(f, await pg.evaluate("(()=>{const s=document.querySelector('section'),r=s.getBoundingClientRect();const o=[...s.querySelectorAll('*')].filter(e=>{const x=e.getBoundingClientRect();return x.right>r.right+1||x.bottom>r.bottom+1||e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline'}).map(e=>e.tagName+':'+e.textContent.trim().slice(0,14));return JSON.stringify([Math.round(r.top),Math.round(r.height),Math.round(innerHeight-r.bottom),o])})()")); await pg.close()
        await b.close()
asyncio.run(m())
