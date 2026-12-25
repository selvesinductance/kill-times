# 前と後の画面を横に並べる：python3 tools/ba.py pc home shop …
import sys, os
from PIL import Image
d=sys.argv[1]
for n in sys.argv[2:]:
    a,b=[Image.open(f'/tmp/survey/{t}_{d}_{n}.png').convert('RGB') for t in ('before','after')]
    c=Image.new('RGB',(a.width*2+10,a.height),(255,0,255)); c.paste(a,(0,0)); c.paste(b,(a.width+10,0)); c.save(f'/tmp/survey/ba_{d}_{n}.png')
