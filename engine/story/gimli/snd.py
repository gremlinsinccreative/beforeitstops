"""Own score + effects for BIS #14 Gimli Glider (no samples, all synthesised). Writes s.wav"""
import numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(13)
SH=[('s01',72),('s02',60),('s03',72),('s04',72),('s05',60),('s06',72),('s07',72),('s08',60),('s09',72),('s10',60),('s11',72),('s12',72),('s13',72)]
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
    if t<T0['s03']:return .4
    if t<T0['s05']:return .3
    if t<T0['s08']:return .4+.25*(t-T0['s05'])/(T0['s08']-T0['s05'])
    if t<T0['s09']:return .65
    if t<T0['s12']:return .75+.25*(t-T0['s09'])/(T0['s12']-T0['s09'])
    return 1.
bt=.5
pk=T0['s12'];end=T0['s13']
b=0;t=0.
while t<pk:
    P=prog[b%4];d=min(2.1,pk-t)
    if d>.6:
        add(M,strings([N(P[0]-12),N(P[0]),N(P[1]),N(P[2])],d+.3,400+2400*lev(t)**2),t,.07*(.4+lev(t)))
        if t>=T0['s07']:add(M,strings([N(P[2]+12),N(P[1]+12)],d+.3,3000),t,.03*lev(t))
    b+=1;t+=2.
k=0;t=T0['s05']
while t<pk-.1:
    P=prog[int(t/2)%4];m=[P[0],P[1],P[2],P[1]+12][k%4]+12;add(M,pluck(N(m)),t,.10*lev(t)*(1.3 if k%4==0 else 1));k+=1;t+=bt/2
k=0;t=0.
while t<pk:
    L=lev(t)
    if t<T0['s05']:
        if k%8==0:add(M,taiko(46,1.4),t,.35)
    elif t<T0['s09']:
        hit={0:1,3:.45,4:.7,6:.5}.get(k%8,0)
        if hit:add(M,taiko(58 if hit>.6 else 80,.7),t,.55*hit*L)
    elif t<T0['s11']:
        hit={0:1,1:.4,2:.7,3:.5,4:1,5:.45,6:.8,7:.7}[k%8]
        add(M,taiko(58 if hit>.6 else 84,.6),t,.7*hit*L)
    k+=1;t+=bt/2
add(M,taiko(38,2.0),T0['s09'],1.0);add(M,strings([N(38),N(41),N(44)],3.0,900,.02,1.5),T0['s09'],.14)   # twist: racetrack
add(M,taiko(38,2.0),T0['s08']+1.5,.7)      # nose wheel will not lock
q=tt(2.0);add(M,(q/2.0)**2*bp(no(2.0),300,6000),T0['s11']-2.0,.12)
add(M,taiko(40,2.2),T0['s11']+.5,1.0)      # touchdown hit
add(M,taiko(40,2.2),pk,1.15);add(M,strings([N(38),N(50),N(54),N(57),N(62),N(66)],5.5,2600,.03,2.6),pk,.22)
add(M,horn(N(62),2.2,.10),pk+.05);add(M,horn(N(66),1.6,.08),pk+1.0);add(M,horn(N(69),2.6,.09),pk+2.0)
for j,m in enumerate((74,78,81,86)):add(M,pluck(N(m),1.4),pk+.5+j*.18,.10)
for j,m in enumerate((62,69,66,62,57)):add(M,pluck(N(m),1.8),end+.4+j*.55,.08)
add(M,strings([N(50),N(57),N(62)],3.0,1200,.4,1.5),end,.05)
# ---------------- effects ----------------
def env(seg,v):
    e=np.zeros(n_)
    for a,b_ in seg:
        m=(tax>=a)&(tax<b_);e[m]=v
    return e
# air rush outside (no engines: only wind)
rush=lp(no(D),900)*(.7+.3*np.sin(2*np.pi*.13*tax))*.07
X+=rush*lp(env([(T0['s01'],T0['s02']),(T0['s06'],T0['s09']),(T0['s13'],D)],1)+env([(T0['s02'],T0['s03']),(T0['s05'],T0['s06'])],.25)+env([(T0['s04'],T0['s05'])],.35),3)
def tone(f0,f1,d,v=1):q=tt(d);f=f0*(f1/f0)**(q/d);ph=2*np.pi*np.cumsum(f)/SR;return (np.sin(ph)+.3*np.sin(2*ph))*v
# s01 engines spool down: two whines falling
for j,(a,b_) in enumerate(((1800,140),(1400,110))):
    q=tt(2.6);add(X,tone(a,b_,2.6)*np.exp(-q*1.1)*np.minimum(1,q/.05),T0['s01']+.15+j*.5,.05)
    add(X,lp(no(2.6),300)*np.exp(-q*1.2),T0['s01']+.15+j*.5,.08)
# s02 warning chimes + screens clicking off
def chime(f=740,d=.9):q=tt(d);return (np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.5*q))*np.exp(-q*4)
for t in (.15,1.1,2.05):add(X,chime(),T0['s02']+t,.09)
for j in range(4):q=tt(.04);add(X,bp(no(.04),2000,7000)*np.exp(-q*150),T0['s02']+14/24+j*4/24,.16)
# s03 ramp: pump hum, metal dipstick clinks, distant ramp noise
q=tt(3.0);add(X,(np.sin(2*np.pi*58*q)+.4*np.sin(2*np.pi*116*q))*.5+.3*lp(no(3.0),200),T0['s03'],.05)
def clink(f=2100):q=tt(.4);return sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(9+4*k)) for k in (1,2.76,5.4))
for t in (.5,1.0,1.9,2.4):add(X,clink(r.uniform(1800,2500)),T0['s03']+t,.05)
# s04 cabin: hush + one seat creak
X+=lp(no(D),400)*.03*env([(T0['s04'],T0['s05'])],1)
# s05 yoke creak + breath
q=tt(.7);add(X,bp(no(.7),300,1200)*np.sin(np.pi*q/.7)**2,T0['s05']+.6,.06)
# s06-s08 whooshes past camera
for n,t in (('s06',.6),('s07',1.2),('s08',.3)):q=tt(1.6);add(X,bp(no(1.6),300,3000)*np.sin(np.pi*q/1.6)**3,T0[n]+t,.14)
# s08 gear: door thump, main gear lock clunk, nose gear clank + rattle (not locking)
def thunk(f=70,d=.5):q=tt(d);return np.sin(2*np.pi*f*q)*np.exp(-q*12)+.5*bp(no(d),200,2500)*np.exp(-q*30)
add(X,thunk(55,.6),T0['s08']+.15,.35);add(X,thunk(80,.5),T0['s08']+26/24,.45)
for j in range(5):add(X,clink(900+j*40)*.6,T0["s08"]+(36+j*3.5)/24,.12*(1-.15*j));add(X,thunk(120,.2)*.4,T0['s08']+(36+j*3.5)/24,.12*(1-.15*j))
# s09 karts (buzzing two-strokes passing) + crowd, gasp at f26
for j in range(3):
    q=tt(3.0);f=150+j*23+30*np.sin(2*np.pi*q/3.0+j);ph=2*np.pi*np.cumsum(f)/SR;y=bp(np.sign(np.sin(ph))+.3*no(3.0),200,3000);add(X,y*np.sin(np.pi*q/3.0)**2,T0['s09'],.025)
for j in range(30):
    t=T0['s09']+r.uniform(0,3.0);q=tt(.35);f0=r.uniform(170,300);v=np.sin(2*np.pi*f0*q)+.5*np.sin(4*np.pi*f0*q);add(X,bp(v+.4*no(.35),400,2000)*np.sin(np.pi*q/.35)**2,t,.02+(.03 if t>T0['s09']+26/24 else 0))
# s10 the silent jet roars past (only air) + screams
q=tt(2.5);add(X,lp(no(2.5),1400)*(q/2.5)**2*np.minimum(1,(2.5-q)/.2),T0['s10'],.35)
for j in range(20):
    t=T0['s10']+.5+r.uniform(0,1.8);q=tt(.5);f0=r.uniform(300,520);add(X,bp(np.sin(2*np.pi*f0*q*(1+.15*q))+.3*no(.5),500,3000)*np.sin(np.pi*q/.5)**2,t,.03)
# s11 tyre burst, then grinding scrape with sparks
add(X,bp(no(.3),80,4000)*np.exp(-tt(.3)*14),T0['s11']+8/24,.6)
d=72/24-14/24;q=tt(d);sc=bp(no(d),300,5000)*(.6+.4*np.sin(2*np.pi*37*q))+.5*bp(no(d),2500,9000)*(r.random(len(q))<.02)
add(X,sc*np.minimum(1,q/.1)*np.exp(-q*.4),T0['s11']+14/24,.22);add(X,lp(no(d),150)*np.exp(-q*.6),T0['s11']+14/24,.35)
# s12 cheers + slide whoosh + steps
for j in range(30):
    t=T0['s12']+.3+r.uniform(0,2.5);q=tt(.4);f0=r.uniform(180,320);v=np.sin(2*np.pi*f0*q*(1+.1*q))+.5*np.sin(4*np.pi*f0*q);add(X,bp(v+.4*no(.4),400,2200)*np.sin(np.pi*q/.4)**2,t,.03)
for t in (.6,1.5,2.3):q=tt(.6);add(X,bp(no(.6),600,4000)*np.sin(np.pi*q/.6)**2,T0['s12']+t,.06)
for n,_ in SH[1:]:q=tt(.35);add(X,bp(no(.35),500,4500)*np.sin(np.pi*q/.35)**2,T0[n]-.18,.05)
# ---------------- mix ----------------
ir=np.exp(-tt(1.6)*4.0)*no(1.6);ir=bp(ir,200,5000);ir/=np.sqrt((ir**2).sum())
m=M+X*.9;wl=fftconvolve(m,ir)[:n_];wr=fftconvolve(m,ir*np.sign(no(1.6)))[:n_]
S=np.stack([M+X+.18*wl,M+X+.18*wr],1);S*=np.minimum(1,(D-tax)/.4)[:,None];S*=np.minimum(1,tax/.05)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.8)*.8
sf.write('s.wav',S,SR);print('dur',D)
