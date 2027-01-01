"""Own score + effects for BIS #15 well puzzle (no samples, all synthesised). Writes s.wav"""
import numpy as np,soundfile as sf,math,json
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;r=np.random.default_rng(15)
SH=[('w01',60),('w02',60),('w03',48),('w04',48),('w05',48),('w06',72),('w07',72),('w08',60),('w09',72),('w10',48),('w11',60)]
T0={};g=0
for n,N in SH:T0[n]=g/24;g+=N
D=g/24;n_=int(D*SR);M=np.zeros(n_);X=np.zeros(n_);tax=np.arange(n_)/SR
GRAB=T0['w09']+json.load(open('fr/w09.json')).get('grab',40)/24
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
prog=[(50,53,57),(46,50,53),(48,52,55),(45,49,52)]   # Dm Bb C A
def lev(t):
    if t<T0['w05']:return .45
    if t<T0['w06']:return .15
    if t<T0['w09']:return .5+.4*(t-T0['w06'])/(T0['w09']-T0['w06'])
    return 1.
pk=GRAB;bt=.5
t=0.;b=0
while t<pk:
    P=prog[b%4];d=min(2.1,pk-t)
    if d>.6 and not(T0['w05']<=t<T0['w06']):
        add(M,strings([N(P[0]-12),N(P[0]),N(P[1]),N(P[2])],d+.3,400+2400*lev(t)**2),t,.07*(.4+lev(t)))
        if t>=T0['w07']:add(M,strings([N(P[2]+12),N(P[1]+12)],d+.3,3000),t,.03*lev(t))
    b+=1;t+=2.
k=0;t=T0['w02']
while t<pk-.1:
    if not(T0['w05']<=t<T0['w06']):
        P=prog[int(t/2)%4];m=[P[0],P[1],P[2],P[1]+12][k%4]+12;add(M,pluck(N(m)),t,.09*lev(t)*(1.3 if k%4==0 else 1))
    k+=1;t+=bt/2
k=0;t=0.
while t<pk:
    L=lev(t)
    if t<T0['w05']:
        if k%8==0:add(M,taiko(46,1.4),t,.4)
        if k%8==4:add(M,taiko(70,.6),t,.2)
    elif t<T0['w06']:pass
    elif t<T0['w09']:
        hit={0:1,3:.45,4:.7,6:.5,7:.35}.get(k%8,0)
        if hit:add(M,taiko(58 if hit>.6 else 82,.7),t,.55*hit*L)
    else:
        hit={0:1,1:.4,2:.7,3:.5,4:1,5:.45,6:.8,7:.7}[k%8];add(M,taiko(58 if hit>.6 else 84,.6),t,.75*hit)
    k+=1;t+=bt/2
# day hits in the count (one drum per day)
for n,(n0,days,cf) in (('w06',(1,4,.6)),('w07',(5,3,.58))):
    dl=dict(SH)[n]/24/days
    for d in range(days):add(M,taiko(44,1.2),T0[n]+d*dl,.75)
add(M,taiko(38,2.0),T0['w04'],.9);add(M,strings([N(38),N(41),N(44)],2.2,900,.02,1.2),T0['w04'],.12)   # wrong answer sting
q=tt(1.8);add(M,(q/1.8)**2*bp(no(1.8),300,6000),pk-1.8,.12)
add(M,taiko(40,2.2),pk,1.2);add(M,strings([N(38),N(50),N(54),N(57),N(62),N(66)],5.0,2600,.03,2.4),pk,.24)
add(M,horn(N(62),2.0,.10),pk+.05);add(M,horn(N(66),1.5,.08),pk+.8);add(M,horn(N(69),2.6,.09),pk+1.6)
for j,m in enumerate((74,78,81,86)):add(M,pluck(N(m),1.4),pk+.4+j*.18,.10)
for j,m in enumerate((62,69,66,62)):add(M,pluck(N(m),1.8),T0['w11']+.3+j*.55,.08)
add(M,strings([N(50),N(57),N(62)],2.6,1200,.4,1.3),T0['w11'],.05)
# ---------------- effects ----------------
ir=np.exp(-tt(1.2)*3.0)*no(1.2);ir=bp(ir,200,6000);ir/=np.sqrt((ir**2).sum())   # well echo
E=np.zeros(n_)   # goes through the well echo
def drip(d=.25):q=tt(d);f=900+600*np.exp(-q*40);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*28)
inside=[(T0['w01'],T0['w09']+1.2)]
for a,b_ in inside:
    t=a
    while t<b_:add(E,drip(),t,.05*r.uniform(.4,1));t+=r.uniform(.35,.9)
def grit(d=.12):q=tt(d);return bp(no(d),1200,7000)*np.exp(-q*35)
def scrape(d):q=tt(d);return bp(no(d),500,5000)*(.7+.3*np.sin(2*np.pi*23*q))*np.minimum(1,q/.05)*np.minimum(1,(d-q)/.15)
def thunk(f=70,d=.5):q=tt(d);return np.sin(2*np.pi*f*q)*np.exp(-q*12)+.5*bp(no(d),200,2500)*np.exp(-q*30)
def plop():q=tt(.5);f=400+900*np.exp(-q*18);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-q*9)+.3*bp(no(.5),500,4000)*np.exp(-q*20)
def grips(a,b_,rate,v):
    t=a
    while t<b_:add(E,grit(),t,v*r.uniform(.6,1));t+=1/rate*r.uniform(.8,1.2)
grips(T0['w01']+.1,T0['w01']+28/24,3,.18)
add(E,scrape(.5),T0['w01']+28/24,.35)
for j in range(5):add(E,grit(.08),T0['w01']+30/24+j*.06,.15)
add(E,plop(),T0['w01']+28/24+.75,.25)   # pebble hits the water
grips(T0['w01']+44/24,T0['w02'],3,.15)
add(E,scrape(36/24+.1),T0['w02']+8/24,.33);add(E,thunk(60,.5),T0['w02']+44/24,.4)
add(E,grit(.15),T0['w03']+18/24,.3);add(E,grit(.15),T0['w03']+26/24,.25);add(E,drip(),T0['w03']+.4,.12)
q=tt(2.0);add(E,lp(no(2.0),500)*np.sin(np.pi*q/2)*.6,T0['w04'],.12);add(E,plop(),T0['w04']+.6,.12)
def tick(f=2400):q=tt(.05);return np.sin(2*np.pi*f*q)*np.exp(-q*120)+.3*bp(no(.05),3000,8000)*np.exp(-q*200)
for j in range(4):add(X,tick(2400 if j%2==0 else 1900),T0['w05']+.05+j*.5,.22)
for n,(n0,days,cf) in (('w06',(1,4,.6)),('w07',(5,3,.58))):
    dl=dict(SH)[n]/24/days
    for d in range(days):
        a=T0[n]+d*dl;grips(a,a+cf*dl,7,.14);add(E,scrape((1-cf)*dl),a+cf*dl,.28)
q=tt(2.0)
def bird(t,v=.03):
    for j in range(r.integers(2,4)):
        q=tt(.09);f=r.uniform(3000,4200)+1500*np.sin(np.pi*q/.09);add(X,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*q/.09)**2,t+j*.12,v)
for t in np.arange(T0['w08']+.5,D,.7):bird(t+r.uniform(0,.3),.025 if t<T0['w10'] else .035)
grips(T0['w09'],pk,5,.2);add(E,thunk(85,.5),pk,.5);add(X,grit(.2),pk+.02,.3)
wind=lp(no(D),700)*(.7+.3*np.sin(2*np.pi*.11*tax))*.05
ws=np.zeros(n_)
for a,b_ in ((T0['w01'],T0['w01']+1.2),(T0['w09']+1.0,D)):ws[(tax>=a)&(tax<b_)]=1
X+=wind*lp(ws,3)
for n,_ in SH[1:]:q=tt(.3);add(X,bp(no(.3),500,4500)*np.sin(np.pi*q/.3)**2,T0[n]-.15,.04)
# ---------------- mix ----------------
wet=fftconvolve(E,ir)[:n_]
m=M+X;wl=fftconvolve(m,ir)[:n_]*.12
S=np.stack([M+X+E+.55*wet+wl,M+X+E+.55*fftconvolve(E,ir*np.sign(no(1.2)))[:n_]+wl],1)
S*=np.minimum(1,(D-tax)/.4)[:,None];S*=np.minimum(1,tax/.03)[:,None];S/=np.abs(S).max();S=np.tanh(S*1.8)*.8
sf.write('s.wav',S,SR);print('dur',D,'grab',pk)
