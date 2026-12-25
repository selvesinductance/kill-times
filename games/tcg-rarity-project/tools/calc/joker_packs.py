# ジョーカーを最後にまとめて使うとき、パックだけで1111枚そろうまでの平均パック数（正確な計算）。K：かけら何個でジョーカーか
import numpy as np
N=1111; k=np.arange(N+1); stay=k/N; up=1-stay
Ks=[3,5,8,10,15,20,25,30,40,50,75,100,10**9]
P=np.zeros(N+1); P[0]=1; E={K:0. for K in Ks}; J={K:0. for K in Ks}; m=0
for p in range(6000):
    done=True
    for K in Ks:
        ok=(N-k)<=np.maximum(m-k,0)//K  # 足りない枚数 <= ジョーカーの数
        c=1-P[ok].sum(); E[K]+=max(c,0); done&=c<1e-12
    if done: break
    for _ in range(10): R=P*stay; R[1:]+=P[:-1]*up[:-1]; P=R; m+=1
for K in Ks: print(K if K<10**8 else 'なし',round(E[K],1))
