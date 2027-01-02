"""Own score + effects for BIS #16 Petrov 1983 (no samples, all synthesised). Writes s.wav"""
import numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(16)
SH=[('p01',60),('p02',52),('p03',52),('p04',52),('p05',52),('p06',52),('p07',52),('p08',60),('p09',52),('p10',44)]
T0={};g=0
for n,N in SH:T0[n]=g/24;g+=N
D=g/24;n_=int(D*SR);M=np.zeros(n_);X=np.zeros(n_);tax=np.arange(n_)/SR
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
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
prog=[(45,48,52),(41,45,48),(43,47,50),(40,44,47)]   # Am F G E
PK=T0['p08']        # the reveal
def lev(t):
    if t<T0['p04']:return .55
    if t<PK:return .55+.45*(t-T0['p04'])/(PK-T0['p04'])
    return 1.
t=0.;b=0
while t<PK:
    P=prog[b%4];d=min(2.1,PK-t)
    if d>.5:add(M,strings([N(P[0]-12),N(P[0]),N(P[1]),N(P[2])],d+.3,400+2400*lev(t)**2),t,.07*(.4+lev(t)))
    if t>=T0['p05'] and d>.5:add(M,strings([N(P[2]+12),N(P[1]+12)],d+.3,3000),t,.03*lev(t))
    b+=1;t+=2.
bt=60/120;k=0;t=T0['p02']
while t<PK-.1:
    P=prog[int(t/2)%4];m=[P[0],P[1],P[2],P[1]+12][k%4]+12;add(M,pluck(N(m)),t,.08*lev(t)*(1.3 if k%4==0 else 1));k+=1;t+=bt/2
k=0;t=0.
while t<PK:
    L=lev(t)
    if t<T0['p04']:
        if k%8==0:add(M,taiko(46,1.4),t,.45)
        if k%8==4:add(M,taiko(70,.6),t,.22)
    else:
        hit={0:1,3:.45,4:.7,6:.5,7:.35} if t<T0['p07'] else {0:1,1:.4,2:.7,3:.5,4:1,5:.45,6:.8,7:.7}
        h=hit.get(k%8,0)
        if h:add(M,taiko(58 if h>.6 else 84,.6),t,.7*h*L)
    k+=1;t+=bt/2
q=tt(1.6);add(M,(q/1.6)**2*bp(no(1.6),300,6000),PK-1.6,.12)
add(M,taiko(40,2.2),PK,1.2);add(M,strings([N(33),N(45),N(52),N(57),N(60),N(64)],4.5,2600,.03,2.2),PK,.24)
add(M,horn(N(57),2.0,.10),PK+.05);add(M,horn(N(64),1.6,.08),PK+.8);add(M,horn(N(69),2.2,.09),PK+1.6)
for j,m in enumerate((69,72,76,81)):add(M,pluck(N(m),1.4),PK+.4+j*.18,.09)
for j,m in enumerate((57,64,60,57)):add(M,pluck(N(m),1.8),T0['p09']+.5+j*.6,.08)
add(M,strings([N(45),N(52),N(57)],4.0,1100,.5,1.6),T0['p09']+.3,.05)
# ---------------- effects ----------------
def siren(d):q=tt(d);f=650+250*np.sign(np.sin(2*np.pi*1.6*q));ph=np.cumsum(f)/SR;return (np.sign(np.sin(2*np.pi*ph))*.5+np.sin(2*np.pi*ph))*np.minimum(1,q/.02)
def tick(f=2400):q=tt(.05);return np.sin(2*np.pi*f*q)*np.exp(-q*120)+.3*bp(no(.05),3000,8000)*np.exp(-q*200)
def beep(f=1200,d=.09):q=tt(d);return np.sin(2*np.pi*f*q)*np.minimum(1,(d-q)/.01)*np.minimum(1,q/.005)
def click(d=.08):q=tt(d);return bp(no(d),1500,8000)*np.exp(-q*80)+.5*np.sin(2*np.pi*180*q)*np.exp(-q*60)
def thunk(f=70,d=.5):q=tt(d);return np.sin(2*np.pi*f*q)*np.exp(-q*12)+.5*bp(no(d),200,2500)*np.exp(-q*30)
def roll(d):q=tt(d);return bp(no(d),150,1200)*(.6+.4*np.sin(2*np.pi*31*q))*np.minimum(1,q/.05)*np.minimum(1,(d-q)/.2)
def step():q=tt(.12);return bp(no(.12),100,1500)*np.exp(-q*40)
def whoosh(d):q=tt(d);return bp(no(d),300,3000)*np.sin(np.pi*q/d)**2
for a,b_,v in ((T0['p01'],T0['p02'],.08),(T0['p03'],T0['p04'],.05),(T0['p04'],T0['p05'],.03),(T0['p05'],T0['p06'],.03),(T0['p07'],T0['p08'],.02)):
    add(X,lp(siren(b_-a),3000),a,v)
add(X,thunk(55,.6),0,.5);add(X,roll(.8),.05,.25)          # jolt up, chair rolls back
for t in np.arange(T0['p01']+.2,T0['p01']+2.4,.31):add(X,beep(r.choice((900,1200,1500))),t,.06)
hum=lp(no(D),200)*.03;hs=np.zeros(n_);hs[(tax<T0['p02'])|((tax>=T0['p03'])&(tax<T0['p08']))|(tax>=T0['p09'])]=1;X+=hum*lp(hs,3)
# orbit: low drone, detection pings
q=tt(D);dr=(np.sin(2*np.pi*55*q)+.5*np.sin(2*np.pi*82.5*q))*.04;os_=np.zeros(n_);os_[((tax>=T0['p02'])&(tax<T0['p03']))|((tax>=T0['p08'])&(tax<T0['p09']))]=1;X+=dr*lp(os_,3)
for j in range(5):add(X,beep(1800,.12),T0['p02']+(4+3*j)/24,.12)
for t in np.arange(T0['p04'],T0['p06'],.5):add(X,tick(2400 if int(t*2)%2==0 else 1900),t,.2)
for t in np.arange(T0['p05']+.1,T0['p06'],.42):add(X,step(),t,.25)
add(X,whoosh(1.2),T0['p06']+.3,.08)
add(X,click(),T0['p07']+.35,.5);add(X,thunk(120,.25),T0['p07']+.4,.2)   # handset lifted
for j in range(6):add(X,tick(),T0['p09']+.2+j*.5,.08)
for n,_ in SH[1:]:add(X,whoosh(.3),T0[n]-.15,.05)
# ---------------- mix ----------------
ir=np.exp(-tt(.9)*4.0)*no(.9);ir=bp(ir,200,6000);ir/=np.sqrt((ir**2).sum())
m=M+X;wl=fftconvolve(m,ir)[:n_]*.10
S=np.stack([m+wl,m+fftconvolve(m,ir*np.sign(no(.9)))[:n_]*.10],1)
S*=np.minimum(1,(D-tax)/.4)[:,None];S*=np.minimum(1,tax/.01)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.8)*.8
sf.write('s.wav',S,SR);print('dur',D,'peak at',PK)
