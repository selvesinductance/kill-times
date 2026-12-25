// ふつうに遊んだとき（対戦のお金でパックと市場の5枚を買う）、1111枚そろうまでの対戦数・パック数。K：かけら何個でジョーカー。J：リピートの報酬がジョーカーか（0 なら今までの10,000）
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define N 1111
static uint64_t s[4]={11,2,3,4};static inline uint64_t rl(uint64_t x,int k){return(x<<k)|(x>>(64-k));}
static inline uint64_t nx(){uint64_t r=rl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rl(s[3],45);return r;}
static inline int ri(int n){return((__uint128_t)nx()*n)>>64;} static inline double u(){return(nx()>>11)*0x1p-53;}
static int v[N];
int main(int c,char**a){FILE*f=fopen("v.txt","r");for(int i=0;i<N;i++)if(fscanf(f,"%d",v+i)!=1)return 1;
 double W=atof(a[1]);int CL=atoi(a[2]),R=4000;int Ks[]={0,3,5,8,10,15,20,30,50,1000000};
 printf("勝率%.2f 1戦のクリック%d\n K | 対戦数 パック数 | ジョーカー：リピート かけら\n",W,CL);
 for(int kk=0;kk<10;kk++){int K=Ks[kk],J=kk>0;double A=0,P=0,JR=0,JS=0;
  for(int r=0;r<R;r++){char o[N]={0};int n=0,m=0,p=0,sh=0,jr=0,js=0,c2=0,cl=0;double M=10000,e=0;for(int i=0;i<12;i++){int id=ri(N);if(!o[id]){o[id]=1;n++;}}
   #define GET(id) {o[id]=1;n++;if(++c2>=100){c2-=100;if(J)jr++;else M+=10000;}}
   #define PACK {p++;for(int i=0;i<10;i++){int id=ri(N);if(o[id]){M+=v[id]/10;if(J&&++sh>=K){sh-=K;js++;}}else GET(id)}}
   for(int i=0;i<4;i++)PACK
   while(N-n>jr+js){m++;int w=u()<W;int g=w?4500+ri(1001):900+ri(201);M+=g;e+=g;
    int rd,x=0,y=0;double q=W>.5?.5+(W-.5)*.55:.5;while(x<3&&y<3)if(u()<q)x++;else y++;rd=x+y;for(int i=0;i<rd;i++){int id=ri(N);if(!o[id])GET(id)}
    if(m%10==0){if(J)jr++;else M+=10000;} cl+=CL;if(cl>=1000){cl-=1000;if(J)jr++;else M+=10000;} if(e>=100000){e-=100000;if(J)jr++;else M+=10000;}
    if(N-n<N*.3)for(int i=0;i<5;i++){int id=ri(N);if(!o[id]&&M>=v[id]){M-=v[id];GET(id)}}
    while(M>=20000&&N-n>jr+js){M-=20000;PACK}}
   A+=m;P+=p;JR+=jr;JS+=js;}
  printf("%s%d | %.0f %.0f | %.0f %.0f\n",J?"":"今まで ",K,A/R,P/R,JR/R,JS/R);}}
