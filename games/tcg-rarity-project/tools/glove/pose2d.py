import math,sys
L=[4.25,2.6,1.95]; r=.97; R=[r*1.04,r*.97,r*.91,r*.8]
def run(alpha,hK,zK,curl):
    a=math.radians(alpha)
    def pts(k):
        P=[(hK,zK)]; ang=-a; h,z=hK,zK
        for i,l in enumerate(L):
            ang+=curl[i]*k; h+=l*math.cos(ang); z+=l*math.sin(ang); P.append((h,z))
        return P
    ok=lambda k: max(p[1]+R[i] for i,p in enumerate(pts(k)))<=-.15
    k=0
    while ok(k+.01) and k<4: k+=.01
    lo,hi=k,k+.01
    for _ in range(30):
        m=(lo+hi)/2
        if ok(m): lo=m
        else: hi=m
    P=pts(lo); return lo,[(round(h,2),round(z,2)) for h,z in P],[round(math.degrees(c*lo)) for c in curl]
for alpha in [35,45,55]:
  for hK,zK in [(-1,-3.2),(-1.5,-3.6),(0,-3.0)]:
    for curl in [(.5,.9,.45),(.7,.8,.4),(.4,1.0,.6)]:
      k,P,deg=run(alpha,hK,zK,curl); print(alpha,hK,zK,curl,'k',round(k,2),'deg',deg,'tip h',P[-1][0],'pts',P[1:])
print('----')
best=[]
for alpha in [40,45,50,55,60]:
  for hK in [-2.5,-2,-1.5,-1]:
    for zK in [-3.2,-3.6,-4.0,-4.4]:
      for c1 in [.4,.5,.6,.7,.8]:
        for c2 in [.6,.7,.8,.9,1.0]:
          for c3 in [.15,.25,.35]:
            k,P,deg=run(alpha,hK,zK,(c1,c2,c3))
            d3=-alpha+sum(deg); d2=-alpha+deg[0]+deg[1]
            if 35<=d3<=60 and P[-1][0]<=6.0 and deg[1]<=75 and deg[0]<=60:
              best.append((P[-1][0],alpha,hK,zK,(c1,c2,c3),deg,d2,d3))
best.sort()
for b in best[:25]: print(b)
