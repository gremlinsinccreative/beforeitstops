import numpy as np,soundfile as sf,subprocess,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(5);SH=[('A',60),('B',84),('C',84),('D',96),('E',48),('S1',54),('S2',36),('S3',72),('S4',36),('S5',60),('G',84)]
T0={};g=0
for n,N in SH:T0[n]=g/24;g+=N
D=g/24;n_=int(D*SR);M=np.zeros(n_);X=np.zeros(n_)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR;no=lambda d:r.standard_normal(int(d*SR))
def add(B,x,s,v=1.):
    i=int(max(0,s)*SR);x=x[:max(0,n_-i)];B[i:i+len(x)]+=v*x
def taiko(f=62,d=.9):q=tt(d);return np.sin(2*np.pi*(f*q+f*.9*.045*(1-np.exp(-q/.045))))*np.exp(-q*5.2)+.4*bp(no(d),120,900)*np.exp(-q*30)+.12*bp(no(d),1500,5000)*np.exp(-q*90)
def pluck(f,d=.5):
    q=tt(d);return sum(np.sin(2*np.pi*f*k*q+k)*np.exp(-q*(6+2.6*k))/k**1.15 for k in range(1,8))*np.minimum(1,q/.003)
def strings(fs,d,cut,at=.12,rl=.35):
    q=tt(d);y=np.zeros(len(q))
    for f in fs:
        for dt in(-.006,-.002,.003,.007):ph=(f*(1+dt)*q+.0009*f*np.sin(2*np.pi*5.1*q+dt*900)/5+r.random())%1;y+=2*ph-1
    return lp(y,cut)*np.minimum(1,q/at)*np.minimum(1,(d-q)/rl)/len(fs)
N=lambda m:440*2**((m-69)/12)
bt=.5;die=T0['D']+62/24;e0=T0['E'];s1=T0['S1'];g0=T0['G']
# tension level over time
def lev(t):
    if t<e0:return .35+.35*t/e0
    if t<s1:return .22
    return .55+.45*(t-s1)/(g0-s1)
ost=[50,57,62,57,53,57,62,65];ost2=[46,53,58,53,50,53,58,62];ost3=[43,50,55,50,46,50,55,58];ost4=[45,52,57,52,49,52,57,61]
prog=[ost,ost,ost2,ost4,ost,ost3,ost2,ost4]
k=0;t=0
while t<g0:
    if not die-.1<t<e0+.25:
        bar=int(t/2)%8;m=prog[bar][k%8]+(12 if t>T0['S3'] and k%2 else 0);add(M,pluck(N(m)),t,.17*lev(t)*(1.25 if k%4==0 else 1))
        if t>=s1 and k%2==0:add(M,pluck(N(m-12),.4),t,.13*lev(t))
    k+=1;t+=bt/2
for b in range(int(D/2)+1):
    t=b*2.
    if t<die-.3 or t>=s1-.6 and t<g0:
        P=prog[b%8];d=min(2.25,(die if t<die else g0+.15)-t)
        if d>.6:add(M,strings([N(P[0]),N(P[1]),N(P[2])],d,500+2600*lev(t)**2),t,.060*lev(t)*(1.6 if t>=s1 else 1.))
        if t>=T0['S3'] and d>.6:add(M,strings([N(P[2]+12),N(P[4]+12)],d,3400),t,.034*lev(t))
t=0;k=0
while t<g0:
    if t<die-.2 and k%4==0:add(M,taiko(),t,.30+.25*t/die)
    if t>=s1:
        hit={0:1,3:.5,4:.8,6:.55,7:.5}.get(k%8,0) if t<T0['S5'] else {0:1,1:.4,2:.7,3:.5,4:1,5:.4,6:.8,7:.7}[k%8]
        if hit:add(M,taiko(62 if hit>.7 else 84,.6),t,.62*hit*lev(t))
    k+=1;t+=bt/2
q=tt(2.4);add(M,(q/2.4)**2*bp(no(2.4),400,5000),g0-2.4,.10)
add(M,taiko(44,1.8),g0,1.0);add(M,strings([N(38),N(50),N(57),N(62),N(66)],3.4,1500,.03,2.4),g0,.13)       # D major release
for j,m in enumerate((74,78,81)):add(M,pluck(N(m),1.6),g0+1.4+j*.12,.10)
# clock ticks (1 per half second), alone in E
for j in range(int(D*2)):
    t=j*.5;v=.05 if t<e0 else .16 if t<s1 else .06
    if t<g0 and not die<t<e0:q=tt(.05);add(X,bp(no(.05),2500,7000)*np.exp(-q*150)+.5*np.sin(2*np.pi*(2100 if j%2 else 1750)*q)*np.exp(-q*110),t,v*2)
# wind + fire
w=no(D);wn=bp(w,180,700)*(.6+.4*np.sin(2*np.pi*.13*np.arange(n_)/SR))*.05;wn[int(die*SR):int(e0*SR)]*=2.4;X+=wn
pw=np.zeros(n_);tax=np.arange(n_)/SR
pw[(tax<T0['D']+44/24)]=1;m=(tax>=T0['D']+44/24)&(tax<die);pw[m]=1-(tax[m]-T0['D']-44/24)/(18/24);m=(tax>=e0+.3)&(tax<g0);pw[m]=.9;m=(tax>=g0)&(tax<g0+.8);pw[m]=.5*(1-(tax[m]-g0)/.8)
X+=bp(no(D),90,600)*pw*.045
for _ in range(int(D*9)):
    t=r.uniform(0,D-.1)
    if pw[int(t*SR)]>.1:add(X,bp(no(.02),1200,7000)*np.exp(-tt(.02)*260),t,r.uniform(.08,.35))
def hiss(d):q=tt(d);return bp(no(d),2500,9000)*np.exp(-q*3.2)
add(X,hiss(1.2),die-.05,.16);add(X,hiss(1.0),g0+.65,.10);q=tt(.7);add(X,bp(no(.7),200,2600)*np.sin(np.pi*q/.7)**2,e0+.2,.5)
add(X,taiko(38,1.6),die,1.1)
# steps on planks
def step(v,p=1.):q=tt(.16);return v*(np.sin(2*np.pi*150*p*q)*np.exp(-q*38)+.7*bp(no(.16),250,1600)*np.exp(-q*45))
def walk(n,spd,st,N0,N1,v,off=0):
    f=N0
    dt=24*st/spd/2
    while f<N1:add(X,step(v,r.uniform(.8,1.2)),T0[n]+f/24);f+=dt
walk('C',1.0,1.45,0,84,.22);walk('C',1.0,1.45,6,84,.18);walk('D',.58,.95,0,58,.2);walk('S1',2.3,1.7,0,54,.28);walk('S1',2.3,1.7,4,54,.22);walk('S2',3.33,1.95,0,36,.34);walk('S3',.77,1.0,0,72,.34);walk('S3',.77,1.0,7,72,.26);walk('S4',3.1,1.95,0,36,.34);walk('S5',2.52,1.95,0,60,.34);walk('S5',2.52,1.95,4,60,.3)
def creak(d,f):q=tt(d);ph=2*np.pi*np.cumsum(f*(1+.25*np.sin(2*np.pi*1.3*q)+.05*lp(no(d),20)*4))/SR;return bp(np.sign(np.sin(ph))*.5+.2*no(d),350,1900)*np.sin(np.pi*q/d)**2
for n,s,f in(('C',.4,95),('C',2.2,80),('D',.7,88),('S3',.3,70),('S3',1.6,78),('S1',.8,100)):add(X,creak(.8,f),T0[n]+s,.09)
for j in range(4):q=tt(.35);add(X,pluck(N(74+[0,3,7,12][j]),.6),T0['B']+(10+13*j)/24,.16);add(X,taiko(90,.25),T0['B']+(10+13*j)/24,.25)
for n in('B','C','E','S1','S2','S3','S4','S5'):q=tt(.35);add(X,bp(no(.35),500,4500)*np.sin(np.pi*q/.35)**2,T0[n]-.18,.10)
ir=np.exp(-tt(1.3)*4.6)*no(1.3);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum());m=M+X*.8
wet=fftconvolve(m,ir)[:n_];wet2=fftconvolve(m,ir[::-1][::-1]*np.sign(no(1.3)))[:n_]
Lc=M+X+.16*wet;Rc=M+X+.16*wet2;S=np.stack([Lc,Rc],1);S*=np.minimum(1,(D-tax)/.35)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.9)*.8
sf.write('s.wav',S,SR)
