"""BIS #11 sound: own music (drums + strings, peak at s13) and an effect for every visible action. No samples, no songs."""
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(11)
SH=[('s01',72),('s02',60),('s03',72),('s04',64),('s05',72),('s06',48),('s07',72),('s08',72),('s09',60),('s10',72),('s11',60),('s12',72),('s13',84),('s14',72)]
T0={};g=0
for n,N in SH:T0[n]=g/24;g+=N
D=g/24;n_=int(D*SR)+SR;M=np.zeros(n_);X=np.zeros(n_);tax=np.arange(n_)/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR;no=lambda d:r.standard_normal(int(d*SR))
def add(B,x,s,v=1.):
    i=int(max(0,s)*SR);x=x[:max(0,n_-i)];B[i:i+len(x)]+=v*x
def taiko(f=60,d=.9):q=tt(d);return np.sin(2*np.pi*(f*q+f*.9*.045*(1-np.exp(-q/.045))))*np.exp(-q*5.2)+.4*bp(no(d),120,900)*np.exp(-q*30)+.12*bp(no(d),1500,5000)*np.exp(-q*90)
def pluck(f,d=.5):q=tt(d);return sum(np.sin(2*np.pi*f*k*q+k)*np.exp(-q*(6+2.6*k))/k**1.15 for k in range(1,8))*np.minimum(1,q/.003)
def strings(fs,d,cut,at=.15,rl=.4):
    q=tt(d);y=np.zeros(len(q))
    for f in fs:
        for dt in(-.006,-.002,.003,.007):ph=(f*(1+dt)*q+.0009*f*np.sin(2*np.pi*5.1*q+dt*900)/5+r.random())%1;y+=2*ph-1
    return lp(y,cut)*np.minimum(1,q/at)*np.minimum(1,np.maximum(0,d-q)/rl)/len(fs)
N_=lambda m:440*2**((m-69)/12)
pk=T0['s13'];end=T0['s14']
def lev(t):
    if t<T0['s04']: return .35+.15*t/T0['s04']
    if t<T0['s10']: return .5+.3*(t-T0['s04'])/(T0['s10']-T0['s04'])
    if t<T0['s12']: return .8+.2*(t-T0['s10'])/(T0['s12']-T0['s10'])
    if t<pk: return .55
    if t<end: return 1.0
    return .3
bt=60/96   # 96 bpm
ost=[50,57,62,57,53,57,62,65];ost2=[46,53,58,53,50,53,58,62];ost3=[48,55,60,55,52,55,60,64];ost4=[45,52,57,52,49,52,57,61]
prog=[ost,ost,ost2,ost4,ost,ost3,ost2,ost4]
k=0;t=0
while t<end+1.2:
    bar=int(t/(bt*4))%8;m=prog[bar][k%8]+(12 if t>T0['s07'] and k%2 else 0)
    if t<pk-.3 or t>pk+.1: add(M,pluck(N_(m)),t,.15*lev(t)*(1.25 if k%4==0 else 1))
    k+=1;t+=bt/2
for b in range(int(D/(bt*4))+2):
    t=b*bt*4;P=prog[b%8];d=bt*4+.3
    if t<end: add(M,strings([N_(P[0]-12),N_(P[0]),N_(P[2])],d,500+2600*lev(t)**2),t,.07*lev(t)*(1.5 if t>=pk else 1))
    if T0['s07']<t<end: add(M,strings([N_(P[2]+12),N_(P[4]+12)],d,3400),t,.03*lev(t))
t=0;k=0
while t<end:
    if t<T0['s05']:
        if k%4==0: add(M,taiko(),t,.28)
    elif t<pk-.4 or t>=pk:
        hit={0:1,3:.5,4:.8,6:.55,7:.5}.get(k%8,0) if t<T0['s10'] else {0:1,1:.4,2:.7,3:.5,4:1,5:.4,6:.8,7:.7}[k%8]
        if hit: add(M,taiko(60 if hit>.7 else 82,.6),t,.55*hit*lev(t))
    k+=1;t+=bt/2
q=tt(2.0);add(M,(q/2.0)**2*bp(no(2.0),400,5000),pk-2.0,.12)     # riser into the peak
add(M,taiko(40,2.2),pk,1.2);add(M,strings([N_(38),N_(50),N_(57),N_(62),N_(65)],3.4,2200,.03,1.4),pk,.16)
add(M,strings([N_(50),N_(57),N_(62),N_(66)],3.2,900,1.2,1.6),end,.13)   # quiet D major under the wreck
for j,m in enumerate((74,78,81)):add(M,pluck(N_(m),1.6),end+1.0+j*.18,.08)
# ---- effects ----
sea=lp(no(D+1),500)*.9+bp(no(D+1),200,1200)*.5;sea*=(.6+.4*np.sin(2*np.pi*.11*tax[:len(sea)]))[:len(sea)];X[:len(sea)]+=sea*.05
def seg(n):return T0[n],T0[n]+dict(SH)[n]/24
def rumble(a,b,v,f0=45):
    q=tt(b-a);y=np.sin(2*np.pi*f0*q)*(.6+.4*np.sin(2*np.pi*f0/9*q))+lp(no(b-a),150)*2;add(X,y*np.minimum(1,q/.2)*np.minimum(1,(b-a-q)/.2),a,v)
def wind(a,b,v):q=tt(b-a);add(X,bp(no(b-a),300,1400)*(.6+.4*np.sin(2*np.pi*.4*q))*np.minimum(1,q/.3)*np.minimum(1,(b-a-q)/.3),a,v)
def whoosh(t,v=.18,d=.4):q=tt(d);add(X,bp(no(d),500,5000)*np.sin(np.pi*q/d)**2,t-d*.6,v)
def creak(t,d=.6,f=90,v=.08):q=tt(d);ph=2*np.pi*np.cumsum(f*(1+.25*np.sin(2*np.pi*1.3*q)))/SR;add(X,bp(np.sign(np.sin(ph))*.5+.2*no(d),350,1900)*np.sin(np.pi*q/d)**2,t,v)
def step(t,v):q=tt(.14);add(X,np.sin(2*np.pi*140*q)*np.exp(-q*40)+.7*bp(no(.14),250,1800)*np.exp(-q*45),t,v)
def hiss(t,d,v,decay=1.):q=tt(d);add(X,bp(no(d),2500,9000)*np.exp(-q*decay)*np.minimum(1,q/.05),t,v)
def scrape(t,v):q=tt(.35);add(X,bp(no(.35),900,4500)*np.sin(np.pi*q/.35),t,v)
def clatter(t,v):
    for j in range(9):q=tt(.05);add(X,bp(no(.05),1500,7000)*np.exp(-q*120),t+j*.025+r.uniform(0,.02),v*r.uniform(.4,1))
def roar(a,b,v):q=tt(b-a);add(X,(bp(no(b-a),80,700)+.3*bp(no(b-a),1000,4000))*np.minimum(1,q/.2)*np.minimum(1,(b-a-q)/.2),a,v)
def splash_run(a,b,v):q=tt(b-a);add(X,(bp(no(b-a),300,3000)+.5*lp(no(b-a),300))*np.minimum(1,q/.25)*np.minimum(1,(b-a-q)/.25),a,v)
def ice(t,v):q=tt(1.2);add(X,bp(no(1.2),60,400)*np.exp(-q*2)+np.sin(2*np.pi*(55+20*q)*q)*np.exp(-q*3)*.5,t,v)
for n in [s for s,_ in SH][1:]: whoosh(T0[n])
a,b=seg('s01');wind(a,b,.06);creak(a+.5,.8,70,.05);creak(a+2.0,.7,80,.04)
a,b=seg('s02')
for j in range(7): step(a+.2+j*.26,.22)
q=tt(.3);add(X,bp(no(.3),2000,8000)*np.sin(np.pi*q/.3)**2,a+1.45,.12)   # paper
wind(a,b,.05)
a,b=seg('s03');rumble(a,b,.10);wind(a,b,.04)
a,b=seg('s04');creak(a+.3,1.8,120,.12);hiss(a,2.6,.10,1.4);step(a+.1,.12)
a,b=seg('s05');roar(a,b,.12);rumble(a,b,.08)
for j in range(9): t=a+.15+j*.8/1.25*1.0;scrape(t,.16);clatter(t+.35,.16)
a,b=seg('s06');roar(a,b,.22);scrape(a+.2,.2);clatter(a+.6,.22);scrape(a+1.0,.2);clatter(a+1.4,.22)
for j in range(14): q=tt(.02);add(X,bp(no(.02),1200,7000)*np.exp(-q*250),a+r.uniform(0,2),r.uniform(.1,.3))
for n in ('s07','s08','s09','s11'): a,b=seg(n);rumble(a,b,.15,52);splash_run(a,b,.09 if n!='s07' else .16);wind(a,b,.05)
a,b=seg('s08');ice(a+.9,.25)
a,b=seg('s09');ice(a+.3,.32);whoosh(a+1.4,.2,.8)
a,b=seg('s10');wind(a,b,.05)
for j in range(6): q=tt(.5);add(X,np.sin(2*np.pi*48*q)*np.exp(-q*9),a+1.0+j*.42,.25)   # heartbeat with the lantern pulse
a,b=seg('s12')
for j in range(6): q=tt(.7);add(X,bp(no(.7),200,1500)*np.sin(np.pi*q/.7)**2,a+j*.5,.07)  # water lapping on boats
creak(a+.6,.9,60,.05)
a,b=seg('s13');splash_run(a,b,.05)
for j in range(10): creak(a+j*.33,.4,100+10*(j%3),.05)
q=tt(b-a);add(X,bp(no(b-a),250,1100)*(.5+.5*np.abs(np.sin(2*np.pi*1.7*q))),a,.05)   # murmur of the crowd
a,b=seg('s14');q=tt(b-a);add(X,lp(no(b-a),120)*2*np.minimum(1,q/.5),a,.10)
for j in range(12): q=tt(.08);add(X,np.sin(2*np.pi*(500+300*r.random())*q*(1+3*q))*np.exp(-q*40),a+r.uniform(0,3),.05)
ir=np.exp(-tt(1.4)*4.2)*no(1.4);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum())
m=M+X;wl=fftconvolve(m,ir)[:n_];wr=fftconvolve(m,ir[::-1].copy()*np.sign(no(1.4)))[:n_]
S=np.stack([m+.18*wl,m+.18*wr],1)[:int(D*SR)];S*=np.minimum(1,(D-tax[:len(S)])/.4)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.6)*.8
sf.write('s.wav',S,SR);print('dur',D)
