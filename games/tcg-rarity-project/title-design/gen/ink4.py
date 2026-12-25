import asyncio, io
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
T=[(900,'TCG'),(900,'トレーディングカードゲーム、'),(900,'でも'),(900,'レアリティが'),(900,'多すぎる'),(700,'A Trading Card Game, But There Are Way Too Many Rarities')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':3400,'height':900}); R={}
        for w,t in T:
            fs=400 if len(t)<7 else 200 if len(t)<20 else 100
            await pg.set_content(f'''<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@700;900&display=block" rel="stylesheet"><body style="margin:0;background:#fff"><div style="position:absolute;left:200px;top:200px;font:{w} {fs}px/1 'Noto Sans JP';white-space:nowrap;font-feature-settings:'palt'">{t}<i id="b" style="display:inline-block;width:0;height:0"></i></div>''')
            await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(400); bl=await pg.evaluate("document.querySelector('#b').getBoundingClientRect().bottom")
            a=np.array(Image.open(io.BytesIO(await pg.screenshot())).convert('L')); xs=np.where((a<128).any(0))[0]; ys=np.where((a<128).any(1))[0]
            R[t]=dict(l=(xs[0]-200)/fs,w=(xs[-1]+1-xs[0])/fs,up=(bl-ys[0])/fs,dn=(ys[-1]+1-bl)/fs,base=(bl-200)/fs); print(t[:14],{k:round(float(v),4) for k,v in R[t].items()})
        await b.close(); return R
R=asyncio.run(main()); W=512; w={k:float(v['w']) for k,v in R.items()}
print('多すぎる', W/w['多すぎる'])
for L in range(72,90):
    out=[]
    for s in range(22,36):
        g=W-w['TCG']*L-w['トレーディングカードゲーム、']*s
        if 9<=g<=19: out.append(('小',s,round(g,1)))
    for m in range(24,60):
        g=W-w['レアリティが']*L-w['でも']*m
        if 9<=g<=19: out.append(('でも',m,round(g,1)))
    print(L,out)
for e in (13,14,15): print('英',e,round(w['A Trading Card Game, But There Are Way Too Many Rarities']*e/W*100,1),'%')
