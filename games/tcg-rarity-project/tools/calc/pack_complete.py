# 正確な計算：m枚引いたときの種類数の分布を1枚ずつ進める。平均パック数 = Σ_{p>=0} P(10p枚引いても目標に届かない)
import numpy as np
N=1111
def H(n): return sum(1/i for i in range(1,n+1))
P=np.zeros(N+1); P[0]=1; k=np.arange(N+1); stay=k/N; up=1-stay
tg=(1111,1101,1091); E={t:0. for t in tg}; q={t:{} for t in tg}
for p in range(0,6000):
    for t in tg:
        c=1-P[t:].sum(); E[t]+=max(c,0)
        for a in (.5,.9):
            if a not in q[t] and 1-c>=a: q[t][a]=p
    if 1-P[N]<1e-13: break
    for _ in range(10): R=P*stay; R[1:]+=P[:-1]*up[:-1]; P=R
for t in tg: print(t,'平均パック',round(E[t],2),'枚数の平均',round(N*(H(N)-H(N-t)),1),'半分の人',q[t][.5],'9割の人',q[t][.9])
