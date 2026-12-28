// 2D fire/smoke solver -> RGBA sprites. mode 0 fire+smoke column, 1 steam, 2 explosion
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define F(i,j) ((j)*W+(i))
int W,H,mode;float *u,*v,*T,*S,*u2,*v2,*T2,*S2,*p,*d,*c;
static unsigned rs=7;float rn(){rs=rs*1664525u+1013904223u;return (rs>>8)/16777216.f;}
static float sm(float*a,float x,float y){if(x<0)x=0;if(y<0)y=0;if(x>W-1.01f)x=W-1.01f;if(y>H-1.01f)y=H-1.01f;int i=x,j=y;float f=x-i,g=y-j;float*q=a+F(i,j);return (q[0]*(1-f)+q[1]*f)*(1-g)+(q[W]*(1-f)+q[W+1]*f)*g;}
static float h2(int x,int y){unsigned n=x*374761393u+y*668265263u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&65535)/65535.f;}
static float ns(float x,float y){int i=floorf(x),j=floorf(y);float f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return (h2(i,j)*(1-f)+h2(i+1,j)*f)*(1-g)+(h2(i,j+1)*(1-f)+h2(i+1,j+1)*f)*g;}
static void adv(float*o,float*a,float dt){
#pragma omp parallel for
for(int j=0;j<H;j++)for(int i=0;i<W;i++){int k=F(i,j);float mx=i-.5f*dt*u[k],my=j-.5f*dt*v[k];o[k]=sm(a,i-dt*sm(u,mx,my),j-dt*sm(v,mx,my));}}
int main(int n,char**a){mode=atoi(a[1]);W=atoi(a[2]);H=atoi(a[3]);int NF=atoi(a[4]),warm=atoi(a[5]);int N=W*H;
float**all[]={&u,&v,&T,&S,&u2,&v2,&T2,&S2,&p,&d,&c};for(int i=0;i<11;i++)*all[i]=calloc(N,4);unsigned char*o=malloc(N*4);
int sub=3;float dt=1.f;
for(int f=-warm;f<NF;f++){for(int s=0;s<sub;s++){float t=(f*sub+s)*.33f;
 if(mode==0)for(int j=2;j<26;j++)for(int i=W*.20f;i<W*.44f;i++){float x=(i-W*.32f)/(W*.12f);float q=ns(i*.055f+3,t*.16f)*1.3f*(1-x*x)-.22f;if(q>0){int k=F(i,j);T[k]=fmaxf(T[k],fminf(1.25f,q*2.6f));S[k]=fmaxf(S[k],.55f*fminf(1,q*2));u[k]+=.25f*(ns(i*.08f,t*.3f)-.5f);}}
 if(mode==1)for(int j=2;j<14;j++)for(int i=W*.40f;i<W*.60f;i++){int k=F(i,j);float q=.45f+.55f*sinf(t*1.05f);S[k]=fmaxf(S[k],.5f+.5f*q);T[k]=.45f+.35f*q;v[k]=fmaxf(v[k],1.0f+1.5f*q);u[k]+=.5f*(rn()-.5f);}
 if(mode==2&&f>=0&&f<9)for(int j=0;j<H*.20f;j++)for(int i=0;i<W;i++){float r=hypotf(i-W*.5f,(j-6))/(W*(.05f+.006f*f)*(.65f+.7f*ns(6*atan2f(j-6,i-W*.5f)+9,f*.25f)));if(r<1){float q=ns(i*.09f,j*.09f+f*.4f);int k=F(i,j);T[k]=fmaxf(T[k],1.0f+.6f*q);S[k]=fmaxf(S[k],.8f);}}
 // vorticity
 for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){int k=F(i,j);c[k]=.5f*((v[k+1]-v[k-1])-(u[k+W]-u[k-W]));}
 float eps=mode==1?.26f:.34f,b=mode==0?.085f:mode==1?.022f:.07f,wind=mode==0?.0085f:mode==1?.012f:0;
#pragma omp parallel for
 for(int j=2;j<H-2;j++)for(int i=2;i<W-2;i++){int k=F(i,j);float gx=.5f*(fabsf(c[k+1])-fabsf(c[k-1])),gy=.5f*(fabsf(c[k+W])-fabsf(c[k-W]));float l=sqrtf(gx*gx+gy*gy)+1e-4f;u[k]+=eps*gy/l*c[k]+wind*S[k]*(j/(float)H)*2;v[k]+=-eps*gx/l*c[k]+b*T[k]+.020f*S[k]*(mode!=1);}
 // pressure
 float dv=mode==2&&f<8?.24f*(1.15f-f/8.f):0;
 for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){int k=F(i,j);d[k]=.5f*(u[k+1]-u[k-1]+v[k+W]-v[k-W])-(dv?dv*(T[k]>.9f)*(.5f+ns(i*.05f,j*.05f+f*.3f)):(mode==0?.012f*(T[k]>.6f):0));}
 for(int it=0;it<36;it++)for(int rb=0;rb<2;rb++)
#pragma omp parallel for
 for(int j=1;j<H-1;j++)for(int i=1+((j+rb)&1);i<W-1;i+=2){int k=F(i,j);float q=.25f*(p[k-1]+p[k+1]+p[k-W]+p[k+W]-d[k]);p[k]+=1.7f*(q-p[k]);}
 for(int i=0;i<W;i++)p[i]=p[i+W];
 for(int j=1;j<H-1;j++)for(int i=1;i<W-1;i++){int k=F(i,j);u[k]-=.5f*(p[k+1]-p[k-1]);v[k]-=.5f*(p[k+W]-p[k-W]);u[k]*=mode==2?.988f:.992f;v[k]*=mode==2?.988f:.992f;}
 for(int i=0;i<W;i++)v[i]=v[i+W]=0;
 adv(u2,u,dt);adv(v2,v,dt);adv(T2,T,dt);adv(S2,S,dt);float*q;q=u;u=u2;u2=q;q=v;v=v2;v2=q;q=T;T=T2;T2=q;q=S;S=S2;S2=q;
 float ct=mode==0?.978f:mode==1?.985f:.988f,cs=mode==0?.9968f:mode==1?.9975f:.9993f;for(int k=0;k<N;k++){T[k]=T[k]*ct-(mode==0?.0045f:mode==2?(f<7?.0006f:.0052f):0);if(T[k]<0)T[k]=0;S[k]*=cs;}
 }
 if(f<0)continue;
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){int k=F(i,j);float y=j/(float)H;
  float s=S[k],g=0,g2=0;if(i>4&&i<W-5&&j>4&&j<H-5){g=S[k-4]-S[k+4];g2=S[k+4*W]-S[k-4*W];}
  if(i>12&&i<W-13&&j>12&&j<H-13){g=.6f*g+.9f*(S[k-12]-S[k+12]);g2=.6f*g2+.7f*(S[k+12*W]-S[k-12*W]);}float occ=0;for(int q=1;q<9;q++){int jj=j-q*7;if(jj>=0)occ+=S[F(i,jj)];}
  float R,G,B,A;
  if(mode==1){float L=.62f+.9f*g+.30f*-g2;L*=.75f+.25f*expf(-occ*.12f);if(L<.25f)L=.25f;if(L>1.25f)L=1.25f;R=.74f*L;G=.72f*L;B=.76f*L;A=1-expf(-s*4.2f);}
  else{float L=.05f+.30f*fmaxf(0,-g)+.10f*fmaxf(0,-g2)+.05f*s;float heat=expf(-occ*(mode==2?.10f:.16f))*(mode==2?.55f:.85f);R=L*.95f+heat*.75f*s;G=L*.85f+heat*.24f*s;B=L*.95f+heat*.05f*s;A=1-expf(-s*s*14.f-s*1.5f);
   float e=T[k];if(mode==2)e*=.55f+.75f*ns(i*.035f+u[k]*.2f,j*.035f-f*.12f)*1.0f+.25f*(ns(i*.11f,j*.11f-f*.2f)-.5f);float fl=e<.16f?0:(e-.16f)/.55f;if(fl>0){float r=fminf(1.f,fl*1.7f),gg=fminf(.86f,fl*fl*.75f+fl*.10f),bb=fminf(.42f,fl*fl*fl*.22f);float m=fminf(1,fl*2.2f);R=R*(1-m)+r*m;G=G*(1-m)+gg*m;B=B*(1-m)+bb*m;A=fmaxf(A,fminf(1,fl*2.4f));}}
  float ed=fminf(1,fminf(i,W-1-i)/(W*.08f));float tp=fminf(1,(1-y)/.16f);A*=ed*tp;
  unsigned char*q=o+4*((H-1-j)*W+i);
  q[0]=255*fminf(1,fmaxf(0,R));q[1]=255*fminf(1,fmaxf(0,G));q[2]=255*fminf(1,fmaxf(0,B));q[3]=255*fminf(1,fmaxf(0,A));}
 fwrite(o,4,N,stdout);}
}
