"""Own score + effects for BIS #13 (no samples, all synthesised). Writes s.wav"""
import numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(13)
SH=[('s01',72),('s02',72),('s03',60),('s04',72),('s05',72),('s06',72),('s07',72),('s08',72),('s09',60),('s10',48),('s11',72),('s12',72),('s13',72),('s14',72)]
T0={};g=0
for n,N in SH:T0[n]=g/24;g+=N
D=g/24;n_=int(D*SR);M=np.zeros(n_);X=np.zeros(n_);tax=np.arange(n_)/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR;no=lambda d:r.standard_normal(int(d*SR))
def add(B,x,s,v=1.):
    i=int(max(0,s)*SR);x=x[:max(0,n_-i)];B[i:i+len(x)]+=v*x
def taiko(f=58,d=.9):q=tt(d);return np.sin(2*np.pi*(f*q+f*.9*.045*(1-np.exp(-q/.045))))*np.exp(-q*5.2)+.4*bp(no(d),120,900)*np.exp(-q*30)+.12*bp(no(d),1500,5000)*np.exp(-q*90)
def pluck(f,d=.5):q=tt(d);return sum(np.sin(2*np.pi*f*k*q+k)*np.exp(-q*(6+2.6*k))/k**1.15 for k in range(1,8))*np.minimum(1,q/.003)
def strings(fs,d,cut,at=.25,rl=.5):
    q=tt(d);y=np.zeros(len(q))
    for f in fs:
        for dt in(-.006,-.002,.003,.007):ph=(f*(1+dt)*q+.0009*f*np.sin(2*np.pi*5.1*q+dt*900)/5+r.random())%1;y+=2*ph-1
    return lp(y,cut)*np.minimum(1,q/at)*np.minimum(1,np.maximum(0,(d-q)/rl))/len(fs)
def horn(f,d,v=1):
    q=tt(d);y=sum(np.sin(2*np.pi*f*k*q)*(.7**k) for k in range(1,9));return lp(y,1800)*np.minimum(1,q/.35)*np.minimum(1,(d-q)/.6)*v
N=lambda m:440*2**((m-69)/12)
# --- harmony: D minor -> Bb -> F -> C ... release to D major at s13
prog=[(50,53,57),(46,50,53),(53,57,60),(48,52,55)]
def lev(t):   # tension 0..1
    if t<T0['s04']:return .35
    if t<T0['s07']:return .35+.35*(t-T0['s04'])/(T0['s07']-T0['s04'])
    if t<T0['s08']:return .5
    if t<T0['s11']:return .38+.2*(t-T0['s08'])/(T0['s11']-T0['s08'])
    if t<T0['s13']:return .75+.25*(t-T0['s11'])/(T0['s13']-T0['s11'])
    return 1.
bt=.5   # 120 bpm
pk=T0['s13'];end=T0['s14']
# strings bed
b=0;t=0.
while t<pk:
    P=prog[b%4];d=min(2.1,pk-t)
    if d>.6:
        add(M,strings([N(P[0]-12),N(P[0]),N(P[1]),N(P[2])],d+.3,400+2400*lev(t)**2),t,.07*(.4+lev(t)))
        if t>=T0['s08']:add(M,strings([N(P[2]+12),N(P[1]+12)],d+.3,3000),t,.03*lev(t))
    b+=1;t+=2.
# ostinato plucks from s03
k=0;t=T0['s03']
while t<pk-.1:
    P=prog[int(t/2)%4];m=[P[0],P[1],P[2],P[1]+12][k%4]+12;add(M,pluck(N(m)),t,.10*lev(t)*(1.3 if k%4==0 else 1));k+=1;t+=bt/2 if t>T0['s11'] else bt/2
# drums
k=0;t=0.
while t<pk:
    L=lev(t)
    if t<T0['s04']:
        if k%8==0:add(M,taiko(46,1.4),t,.35)
    elif t<T0['s07']:
        hit={0:1,3:.45,4:.7,6:.5}.get(k%8,0)
        if hit:add(M,taiko(58 if hit>.6 else 80,.7),t,.55*hit*L)
    elif t<T0['s08']:
        pass
    elif t<T0['s11']:
        if k%4==0:add(M,taiko(50,1.0),t,.4*L)
    else:
        hit={0:1,1:.4,2:.7,3:.5,4:1,5:.45,6:.8,7:.7}[k%8]
        add(M,taiko(58 if hit>.6 else 84,.6),t,.7*hit*L)
    k+=1;t+=bt/2
# twist hit at s07 (wrong side) + silence beat
add(M,taiko(38,2.0),T0['s07'],1.0);add(M,strings([N(38),N(41),N(44)],3.0,900,.02,1.5),T0['s07'],.14)
# riser into peak
q=tt(2.0);add(M,(q/2.0)**2*bp(no(2.0),300,6000),pk-2.0,.12)
# PEAK: D major
add(M,taiko(40,2.2),pk,1.15);add(M,strings([N(38),N(50),N(54),N(57),N(62),N(66)],5.5,2600,.03,2.6),pk,.22)
add(M,horn(N(62),2.2,.10),pk+.05);add(M,horn(N(66),1.6,.08),pk+1.0);add(M,horn(N(69),2.6,.09),pk+2.0)
for j,m in enumerate((74,78,81,86)):add(M,pluck(N(m),1.4),pk+.5+j*.18,.10)
# s14 quiet coda: solo plucks, echoes the opening
for j,m in enumerate((62,69,66,62,57)):add(M,pluck(N(m),1.8),end+.4+j*.55,.08)
add(M,strings([N(50),N(57),N(62)],3.0,1200,.4,1.5),end,.05)
# ---------------- effects ----------------
def env(seg,v):
    e=np.zeros(n_)
    for a,b_ in seg:
        m=(tax>=a)&(tax<b_);e[m]=v
    return e
sea_on=env([(T0['s01'],T0['s07']),(T0['s13'],T0['s14'])],1)+env([(T0['s02'],T0['s03']),(T0['s07'],T0['s08'])],-.4)
sea_on=lp(sea_on,3)
w=no(D);surf=lp(w,500)*(.55+.45*np.sin(2*np.pi*.17*tax)**2)*.09;X+=surf*sea_on
wind=bp(no(D),300,1400)*(.6+.4*np.sin(2*np.pi*.11*tax+1))*.035;wnd=env([(0,T0['s07'])],1.)+env([(T0['s07'],T0['s12'])],1.6)+env([(T0['s12'],T0['s14'])],.6);X+=wind*lp(wnd,2)
gust=bp(no(D),500,2600)*np.maximum(0,np.sin(2*np.pi*.23*tax))**4*.05;X+=gust*lp(env([(T0['s08'],T0['s11'])],1),2)
def crash(d=1.2):q=tt(d);return lp(no(d),1800)*np.exp(-q*3.2)*np.minimum(1,q/.04)+.3*bp(no(d),2500,8000)*np.exp(-q*7)
for n,ts in (('s01',[.6,2.1]),('s03',[.4,1.6]),('s04',[.3,1.2,2.2]),('s05',[1.0,2.4]),('s06',[.8,2.2])):
    for t in ts:add(X,crash(1.3),T0[n]+t,.30 if n!='s04' else .5)
# hull creak + lantern squeak on the boat
def creak(d,f):q=tt(d);ph=2*np.pi*np.cumsum(f*(1+.25*np.sin(2*np.pi*1.3*q)))/SR;return bp(np.sign(np.sin(ph))*.5+.2*no(d),350,1900)*np.sin(np.pi*q/d)**2
for n in ('s01','s03','s05'):add(X,creak(.9,85),T0[n]+.9,.07);add(X,creak(.5,140),T0[n]+2.0,.04)
# s02: distant shouts of the crowd (formant bursts)
for j in range(9):
    t=T0['s02']+.2+j*.31+r.uniform(0,.1);q=tt(.35);f0=r.uniform(160,260);v=np.sin(2*np.pi*f0*q)+.6*np.sin(2*np.pi*2*f0*q);add(X,bp(v+.3*no(.35),500,1600)*np.sin(np.pi*q/.35)**2,t,.05)
# s05 sextant clicks
for t in (.9,1.6,2.3):q=tt(.03);add(X,bp(no(.03),3000,9000)*np.exp(-q*200),T0['s05']+t,.25)
# s07 boat scraping on stones (landed boat), then silence feel
q=tt(1.0);add(X,bp(no(1.0),200,1500)*np.exp(-q*3),T0['s07']+.05,.12)
# footsteps crunch in snow s07 (shuffle), s08 walking, s12 small steps
def crunch():q=tt(.18);return bp(no(.18),900,5000)*np.exp(-q*24)*(1+.5*np.sin(2*np.pi*60*q))
for n,a,b_,dt,v in (('s08',0,3.0,.55,.22),('s08',.27,3.0,.55,.18),('s08',.13,3.0,.55,.15),('s07',.4,1.2,.5,.08)):
    t=a
    while t<b_:add(X,crunch(),T0[n]+t+r.uniform(-.02,.02),v*r.uniform(.8,1.2));t+=dt
# s10 rope coil rustle
for t in (.2,.7,1.2,1.6):q=tt(.3);add(X,bp(no(.3),400,3000)*np.sin(np.pi*q/.3)**2,T0['s10']+t,.10)
# s11 slide whoosh: rising hiss + snow spray
q=tt(3.0);sl=bp(no(3.0),800,6000)*(q/3.0)**.6*np.minimum(1,(3.0-q)/.3);add(X,sl,T0['s11'],.28);add(X,lp(no(3.0),300)*(q/3.0),T0['s11'],.25)
# s12 steam whistle at 7 am (the factory whistle), with echo off the mountains
def whistle(d=2.0):
    q=tt(d);f=420+12*np.sin(2*np.pi*.7*q);ph=2*np.pi*np.cumsum(f)/SR;y=np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph)+.35*bp(no(d),300,3000)
    return y*np.minimum(1,q/.15)*np.minimum(1,(d-q)/.3)
wh=whistle(2.1);add(X,wh,T0['s12']+.5,.16);add(X,lp(wh,1500),T0['s12']+1.25,.06);add(X,lp(wh,900),T0['s12']+1.9,.03)
# s13 ship's horn + cheers
add(X,horn(98,1.8,.35),T0['s13']+.2)
for j in range(26):
    t=T0['s13']+.4+r.uniform(0,2.4);q=tt(.4);f0=r.uniform(180,320);v=np.sin(2*np.pi*f0*q*(1+.1*q))+.5*np.sin(4*np.pi*f0*q);add(X,bp(v+.4*no(.4),400,2200)*np.sin(np.pi*q/.4)**2,t,.035)
# s14 room tone + footsteps on stone (echoey)
X+=lp(no(D),200)*.02*env([(T0['s14'],D)],1)
for j in range(4):q=tt(.25);add(X,bp(no(.25),300,3000)*np.exp(-q*30),T0['s14']+.5+j*.6,.05)
# whoosh on cuts
for n,_ in SH[1:]:q=tt(.35);add(X,bp(no(.35),500,4500)*np.sin(np.pi*q/.35)**2,T0[n]-.18,.06)
# ---------------- mix ----------------
ir=np.exp(-tt(1.6)*4.0)*no(1.6);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum())
m=M+X*.9;wl=fftconvolve(m,ir)[:n_];wr=fftconvolve(m,ir*np.sign(no(1.6)))[:n_]
S=np.stack([M+X+.18*wl,M+X+.18*wr],1);S*=np.minimum(1,(D-tax)/.4)[:,None];S*=np.minimum(1,tax/.05)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.8)*.8
sf.write('s.wav',S,SR);print('dur',D)
