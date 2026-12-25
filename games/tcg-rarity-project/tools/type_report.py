# type_survey.py の結果を集計する：python3 tools/type_report.py before
import json, sys, collections, re
d=json.load(open(f'/tmp/survey/{sys.argv[1]}.json')); full='-v' in sys.argv
OKS={12,14,16,24,40}; OKW={'400','700','900'}
CARD=re.compile(r'\.mini|\.oi|\.ic\b|\.fc|\.bundle|\.cvw|canvas|\.cv\b|\.pkc|figure|\.fr\b|\.bk\b')
for dv in ('pc','ph'):
    T=d[dv]['T']; R=d[dv]['R']; c=collections.defaultdict(lambda:[0,{}])
    for t in T:
        k=(t['fs'],t['w']); c[k][0]+=1; c[k][1].setdefault(t['p'].split(' ')[-1] if not full else t['p'],(t['scr'],t['t']))
    print('=====',dv,'大きさ',len({t['fs'] for t in T}),'種 / 組み合わせ',len(c),'種')
    for k in sorted(c): print(k, c[k][0], '  ' if k[0] in OKS else '★', ' | '.join(f'{p} [{s}] {t}' for p,(s,t) in list(c[k][1].items())[:(40 if k[0] not in OKS or full else 5)]))
    r=collections.defaultdict(lambda:[0,{}])
    for t in R: r[t['r']][0]+=1; r[t['r']][1].setdefault(t['p'].split(' ')[-1],(t['scr'],t['w'],t['h']))
    print('--- 角丸',len(r),'種')
    for k in sorted(r,key=lambda x:-r[x][0]): print(k, r[k][0], ' | '.join(f'{p} [{s}] {w}x{h}' for p,(s,w,h) in list(r[k][1].items())[:14]))
    f=collections.Counter(t['f'] for t in T); print('書体',dict(f)); print('  Space Grotesk:', {t['p'].split(' ')[-1]+' '+t['scr'] for t in T if t['f']=='Space Grotesk'})
