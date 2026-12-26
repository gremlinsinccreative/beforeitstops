// flip6: flip5 + rise damping only at the surface + arg12 = jar diameter in metres (default 0.08) so g scales (g = 9.81/L jar units/s^2) for big balls (bowling ball tank: L = 0.635). flip5: flip3 + full drag curve (Clift-Gauvin: Stokes*wall factor + Newton) so low-viscosity liquids slow the ball honestly; grid viscosity only when nu>0.01; arg11 = start gap above the surface (jar units). FLIP liquid in a glass jar hit by a ball. Units: jar diameter=1 (8 cm). usage: flip name N frames slowmo rho(g/cc) nu(units2/s) fill v0 pic
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
#define I(i,j,k) ((size_t)(k)*NY*NX+(size_t)(j)*NX+(i))
static int N,NX,NY,NZ; static float dx; static double bz,bv; static const float BR=.17f,RJ=.49f,FL=.07f;
static float cx;
static inline float sdf(float x,float y,float z){ // >0 = open
  float r=sqrtf((x-cx)*(x-cx)+(y-cx)*(y-cx)); float a=z<1.5f?RJ-r:.62f-r; float b=z-FL; float m=a<b?a:b;
  float d=sqrtf((x-cx)*(x-cx)+(y-cx)*(y-cx)+(z-bz)*(z-bz))-BR; return m<d?m:d;}
static inline int inball(float x,float y,float z){return (x-cx)*(x-cx)+(y-cx)*(y-cx)+(z-bz)*(z-bz)<(BR+1.2f*dx)*(BR+1.2f*dx);}
static inline float frac(float s){s=s/dx+.5f;return s<0?0:s>1?1:s;}
typedef struct{float*v,*w,*old,*a;float ox,oy,oz;}F; static F f[3]; static size_t NC;
static inline float samp(const float*g,float x,float y,float z,int i,int j,int k){
 float q=0; for(int c=0;c<2;c++)for(int b=0;b<2;b++)for(int a=0;a<2;a++) q+=g[I(i+a,j+b,k+c)]*(a?x:1-x)*(b?y:1-y)*(c?z:1-z); return q;}
static inline void loc(const F*q,const float*p,int*i,int*j,int*k,float*x,float*y,float*z){
 float X=p[0]/dx-q->ox,Y=p[1]/dx-q->oy,Z=p[2]/dx-q->oz; X=fminf(fmaxf(X,0),NX-1.01f);Y=fminf(fmaxf(Y,0),NY-1.01f);Z=fminf(fmaxf(Z,0),NZ-1.01f);
 *i=X;*j=Y;*k=Z;*x=X-*i;*y=Y-*j;*z=Z-*k;}
static void vel(const float*p,float*o){for(int c=0;c<3;c++){int i,j,k;float x,y,z;loc(&f[c],p,&i,&j,&k,&x,&y,&z);o[c]=samp(f[c].v,x,y,z,i,j,k);}}
int main(int ac,char**av){
 char*name=av[1];N=atoi(av[2]);int FR=atoi(av[3]);double slow=atof(av[4]),rho=atof(av[5]),nu=atof(av[6]),fill=atof(av[7]);bv=-atof(av[8]);float pic=atof(av[9]);double rs=ac>10?atof(av[10]):7.85; double gap=ac>11?atof(av[11]):.5; double LJ=ac>12?atof(av[12]):.08;
 dx=1.f/N;NX=NY=(int)(1.28*N)+4;NZ=(int)(2.5*N);cx=NX*dx*.5f;NC=(size_t)NX*NY*NZ;bz=fill+BR+gap;
 for(int c=0;c<3;c++){f[c].v=calloc(NC,4);f[c].w=calloc(NC,4);f[c].old=calloc(NC,4);f[c].a=calloc(NC,4);f[c].ox=c==0?0:.5;f[c].oy=c==1?0:.5;f[c].oz=c==2?0:.5;}
 size_t cap=(size_t)(NC*8),np=0;float*P=malloc(cap*12),*V=calloc(cap,12);srand(1);
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)for(int s=0;s<8;s++){float p[3]={(i+((s&1)+.5f+.4f*(rand()/(float)RAND_MAX-.5f))*.5f)*dx,(j+(((s>>1)&1)+.5f+.4f*(rand()/(float)RAND_MAX-.5f))*.5f)*dx,(k+((s>>2)+.5f+.4f*(rand()/(float)RAND_MAX-.5f))*.5f)*dx};
  if(p[2]<fill&&sdf(p[0],p[1],p[2])>0){memcpy(P+3*np,p,12);np++;}}
 fprintf(stderr,"np %zu grid %d %d %d\n",np,NX,NY,NZ);
 unsigned char*liq=malloc(NC);float*pr=calloc(NC,4),*r=calloc(NC,4),*d=calloc(NC,4),*q=calloc(NC,4),*dg=calloc(NC,4),*zv=calloc(NC,4);
 const double g=9.81/LJ,fdt=1./24/slow; char fn[200];sprintf(fn,"out/%s_ball.txt",name);FILE*fb=fopen(fn,"w");
 for(int fr=0;fr<FR;fr++){
  sprintf(fn,"out/%s_%04d.bin",name,fr);FILE*o=fopen(fn,"wb");int n=np;fwrite(&n,4,1,o);fwrite(&cx,4,1,o);fwrite(P,12,np,o);fclose(o);fprintf(fb,"%f\n",bz);fflush(fb);
  double t=0;while(t<fdt-1e-9){
   float vm=fabs(bv)+1;
   #pragma omp parallel for reduction(max:vm)
   for(size_t a=0;a<np*3;a++)if(fabsf(V[a])>vm)vm=fabsf(V[a]);
   double dt=fmin(fdt-t,2.5*dx/vm); if(fdt-t-dt<dt*.2)dt=fdt-t;
   // ball ODE (steel 7.85)
   double h=fill-(bz-BR);double sub=h<=0?0:h>=2*BR?1:(h*h*(3*BR-h))/(4*BR*BR*BR);
   double Re=fabs(bv)*2*BR/(nu+1e-9); double lam=2*BR/(2*RJ),KW=(1-0.75857*pow(lam,5))/(1-2.1050*lam+2.0865*pow(lam,3)-1.7068*pow(lam,5)+0.72603*pow(lam,6)); double mass=(rs+.5*rho*sub)*4/3.*M_PI*BR*BR*BR;
   double Cd=24/(Re+1e-9)*KW*(1+.15*pow(Re,.687))+0.42/(1+42500*pow(Re+1e-9,-1.16)); // Clift-Gauvin drag curve, Haberman-Sayre wall factor on the viscous part
   double kd=0.5*rho*Cd*M_PI*BR*BR*fabs(bv)*sub/mass; // implicit
   bv=(bv-g*dt*(rs-rho*sub)/(rs+.5*rho*sub))/(1+kd*dt); if(rho>rs&&sub>0&&sub<.999&&bv>0)bv*=exp(-2*dt); // flip6: surface (wave) damping only while partly out of the water; fully under water the rise follows the drag curve alone
   bz+=bv*dt; if(bz<FL+BR+.005){bz=FL+BR+.005;bv=-bv*.12;if(fabs(bv)<.4)bv=0;}
   // P2G
   memset(liq,0,NC);
   #pragma omp parallel for
   for(int c=0;c<3;c++){memset(f[c].v,0,NC*4);memset(f[c].w,0,NC*4);for(size_t a=0;a<np;a++){int i,j,k;float x,y,z;loc(&f[c],P+3*a,&i,&j,&k,&x,&y,&z);float u=V[3*a+c];
     for(int C=0;C<2;C++)for(int B=0;B<2;B++)for(int A=0;A<2;A++){float w=(A?x:1-x)*(B?y:1-y)*(C?z:1-z);size_t e=I(i+A,j+B,k+C);f[c].v[e]+=w*u;f[c].w[e]+=w;}}
     for(size_t e=0;e<NC;e++)if(f[c].w[e]>1e-6f)f[c].v[e]/=f[c].w[e];}
   for(size_t a=0;a<np;a++)liq[I((int)(P[3*a]/dx),(int)(P[3*a+1]/dx),(int)(P[3*a+2]/dx))]=1;
   #pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t e=I(i,j,k),Q=(size_t)NX*NY;if(liq[e]==1)continue;if(sdf((i+.5f)*dx,(j+.5f)*dx,(k+.5f)*dx)>.25f*dx)continue;
     if(liq[e-1]==1||liq[e+1]==1||liq[e-NX]==1||liq[e+NX]==1||liq[e-Q]==1||liq[e+Q]==1)liq[e]=2;}
   for(int c=0;c<3;c++)memcpy(f[c].old,f[c].v,NC*4);
   #pragma omp parallel for
   for(size_t e=0;e<NC;e++)if(f[2].w[e]>1e-6f)f[2].v[e]-=g*dt;
   if(nu>0.01){double al=nu*dt/(dx*dx);for(int c=0;c<3;c++){memcpy(q,f[c].v,NC*4);for(int it=0;it<40;it++)for(int col=0;col<2;col++){
     #pragma omp parallel for
     for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1+((j+k+col)&1);i<NX-1;i+=2){size_t e=I(i,j,k);if(f[c].w[e]<=1e-6f)continue;float X=(i+f[c].ox)*dx,Y=(j+f[c].oy)*dx,Z=(k+f[c].oz)*dx;
       if(sdf(X,Y,Z)<0){f[c].v[e]=(c==2&&inball(X,Y,Z))?bv:0;continue;}
       size_t nb[6]={e-1,e+1,e-NX,e+NX,e-(size_t)NX*NY,e+(size_t)NX*NY};float s=0;int m=0;for(int a=0;a<6;a++)if(f[c].w[nb[a]]>1e-6f){s+=f[c].v[nb[a]];m++;}f[c].v[e]=(q[e]+al*s)/(1+al*m);}}}}
   // face fractions
   #pragma omp parallel for
   for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)for(int c=0;c<3;c++)f[c].a[I(i,j,k)]=frac(sdf((i+f[c].ox)*dx,(j+f[c].oy)*dx,(k+f[c].oz)*dx));
   #define SV(c,i,j,k) ((c)==2&&inball((i+.5f)*dx,(j+.5f)*dx,(k)*dx)?(float)bv:0.f)
   double rz=0,r0=0;
   #pragma omp parallel for reduction(+:rz) reduction(max:r0)
   for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t e=I(i,j,k);pr[e]=d[e]=r[e]=0;if(!liq[e])continue;
     size_t X=e+1,Y=e+NX,Z=e+(size_t)NX*NY;float D=f[0].a[e]+f[0].a[X]+f[1].a[e]+f[1].a[Y]+f[2].a[e]+f[2].a[Z];dg[e]=D;if(D<1e-3f){liq[e]=0;continue;}
     float dv=f[0].a[X]*f[0].v[X]-f[0].a[e]*f[0].v[e]+f[1].a[Y]*f[1].v[Y]-f[1].a[e]*f[1].v[e]+f[2].a[Z]*f[2].v[Z]-f[2].a[e]*f[2].v[e]+(1-f[2].a[Z])*SV(2,i,j,k+1)-(1-f[2].a[e])*SV(2,i,j,k);
     r[e]=-dv;d[e]=r[e]/D;rz+=r[e]*d[e];if(fabsf(r[e])>r0)r0=fabsf(r[e]);}
   int it;for(it=0;it<300&&rz>0;it++){double dq=0;
     #pragma omp parallel for reduction(+:dq)
     for(int k=1;k<NZ-1;k++)for(size_t e=I(1,1,k);e<I(0,NY-1,k);e++)if(liq[e]){size_t X=e+1,Y=e+NX,Z=e+(size_t)NX*NY;
       q[e]=dg[e]*d[e]-f[0].a[X]*(liq[X]?d[X]:0)-f[0].a[e]*(liq[e-1]?d[e-1]:0)-f[1].a[Y]*(liq[Y]?d[Y]:0)-f[1].a[e]*(liq[e-NX]?d[e-NX]:0)-f[2].a[Z]*(liq[Z]?d[Z]:0)-f[2].a[e]*(liq[e-(size_t)NX*NY]?d[e-(size_t)NX*NY]:0);dq+=q[e]*d[e];}
     if(dq<=0)break;double al=rz/dq,rn=0,rm=0;
     #pragma omp parallel for reduction(+:rn) reduction(max:rm)
     for(size_t e=0;e<NC;e++)if(liq[e]){pr[e]+=al*d[e];r[e]-=al*q[e];zv[e]=r[e]/dg[e];rn+=r[e]*zv[e];if(fabsf(r[e])>rm)rm=fabsf(r[e]);}
     if(rm<r0*2e-3)break;double be=rn/rz;rz=rn;
     #pragma omp parallel for
     for(size_t e=0;e<NC;e++)if(liq[e])d[e]=zv[e]+be*d[e];}
   #pragma omp parallel for
   for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t e=I(i,j,k);size_t b[3]={e-1,e-NX,e-(size_t)NX*NY};
     for(int c=0;c<3;c++){if(liq[e]||liq[b[c]]){f[c].v[e]-=(liq[e]?pr[e]:0)-(liq[b[c]]?pr[b[c]]:0);f[c].w[e]=1;}if(f[c].a[e]<=0){f[c].v[e]=c==2?SV(2,i,j,k):0;}}}
   // extrapolate
   for(int c=0;c<3;c++)for(int L=0;L<4;L++){memcpy(q,f[c].v,NC*4);memcpy(zv,f[c].w,NC*4);
     #pragma omp parallel for
     for(int k=1;k<NZ-1;k++)for(int j=1;j<NY-1;j++)for(int i=1;i<NX-1;i++){size_t e=I(i,j,k);if(zv[e]>1e-6f)continue;size_t nb[6]={e-1,e+1,e-NX,e+NX,e-(size_t)NX*NY,e+(size_t)NX*NY};float s=0;int m=0;for(int a=0;a<6;a++)if(zv[nb[a]]>1e-6f){s+=q[nb[a]];m++;}if(m){f[c].v[e]=s/m;f[c].w[e]=1;f[c].old[e]=f[c].v[e];}}}
   // G2P + advect RK2
   #pragma omp parallel for
   for(size_t a=0;a<np;a++){float*p=P+3*a,*v=V+3*a,u[3],m[3];for(int c=0;c<3;c++){int i,j,k;float x,y,z;loc(&f[c],p,&i,&j,&k,&x,&y,&z);float nw=samp(f[c].v,x,y,z,i,j,k),ol=samp(f[c].old,x,y,z,i,j,k);v[c]=pic*nw+(1-pic)*(v[c]+nw-ol);u[c]=nw;}
     for(int c=0;c<3;c++)m[c]=p[c]+.5f*dt*u[c];vel(m,u);for(int c=0;c<3;c++)p[c]+=dt*u[c];
     for(int s=0;s<2;s++){float D=sdf(p[0],p[1],p[2]);if(D<.02f*dx){float e=.1f*dx,G[3]={sdf(p[0]+e,p[1],p[2])-D,sdf(p[0],p[1]+e,p[2])-D,sdf(p[0],p[1],p[2]+e)-D};float l=sqrtf(G[0]*G[0]+G[1]*G[1]+G[2]*G[2])+1e-9f;for(int c=0;c<3;c++)p[c]+=G[c]/l*(.05f*dx-D);}}
     for(int c=0;c<3;c++){float H=(c==2?NZ:NX)*dx;p[c]=fminf(fmaxf(p[c],2*dx),H-2.5f*dx);}}
   t+=dt;}
  if(fr%10==0)fprintf(stderr,"fr %d bz %.3f bv %.2f\n",fr,bz,bv);
 }}
