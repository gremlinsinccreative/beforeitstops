# layered, physically modelled foley for v4. Times come from the film's own frame map.
import numpy as np, film11 as film
import comp11 as C
from scipy.signal import butter,sosfilt,fftconvolve
import soundfile as sf
SR=48000; FP=24; TAIL=C.TAIL/24+.25; N=int((film.N/FP+TAIL)*SR); rng=np.random.default_rng(7); L=np.zeros(N); RV=np.zeros(N)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,min(b,23000)],'bandpass',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f,'lowpass',fs=SR,output='sos'),x)
def add(s,t,g=1.,rv=.18):
    i=int(t*SR); 
    if i<0: s=s[-i:]; i=0
    s=s[:max(0,N-i)]; L[i:i+len(s)]+=g*s; RV[i:i+len(s)]+=g*rv*s
def T(d): return np.arange(int(d*SR))/SR
def env(t,a,d): return np.minimum(t/a,1)*np.exp(-t/d)
def noise(d): return rng.standard_normal(int(d*SR))
def modal(fs,ds,gs,d=1.2):
    t=T(d); return sum(g*np.exp(-t/q)*np.sin(2*np.pi*f*t+rng.uniform(0,6)) for f,q,g in zip(fs,ds,gs))
def bubble(f,d,rise=.6): t=T(d*6); return np.sin(2*np.pi*f*(t+rise*t*t/(2*d*6)))*env(t,.002,d)
def glass(g=1): return g*modal([1830,3010,4475,6120,8240],[.30,.20,.13,.08,.05],[.5,.42,.3,.2,.12])
def thump(f=70,d=.16): t=T(d*5); return np.sin(2*np.pi*(f*t+f*.9*.03*(1-np.exp(-t/.03))))*env(t,.002,d)
def clank(): return modal([2650,4130,6900,9800],[.05,.04,.025,.015],[.6,.5,.35,.2],.4)+.4*bp(noise(.03),1500,9000).repeat(1)[:int(.03*SR)].sum()*0
def ev(shot,cond):
    k=0
    for n,Ln,s0 in film.SH:
        if n==shot:
            for i in range(Ln):
                if cond(film.sim(n,s0,i)): return (k+i)/FP
        k+=Ln
def start(shot):
    k=0
    for n,Ln,_ in film.SH:
        if n==shot: return k/FP
        k+=Ln
shim=lambda d: modal([740,1190,1715,2390,3320],[.55,.42,.33,.22,.15],[.4,.38,.3,.2,.12],d)
def drop(m,f,g):
    add(thump(f,.30),m,1.7*g); add(bp(noise(.9),250,3500)*env(T(.9),.002,.09),m,.9*g); add(shim(1.6),m,.35*g,.5)
    for _ in range(14): add(bubble(rng.uniform(260,900),rng.uniform(.012,.035)),m+.05+rng.exponential(.25),rng.uniform(.08,.22)*g)
def floorhit(t,g): add(thump(60,.10),t,1.0*g); add(glass(.6),t,.4*g,.4); add(clank(),t,.35*g,.3)
def rise(a,b):
    d=max(b-a,.3); t=T(d); r=t/d; add((np.sin(2*np.pi*(38*t+16*t*t))*.8+.25*bp(noise(d+.01)[:len(t)],200,1400)*r)*r**2,a,.7,.3)
def popup(t,f,g): add(thump(f,.16),t,1.4*g); add(bp(noise(.8),350,6000)*env(T(.8),.002,.07),t,.95*g); add(shim(1.8),t,.6*g,.6); add(bubble(170,.08,1.6),t+.04,.9*g)
E1=lambda n,v: ev(n,lambda s:s>=v)
def gloop(a,b,f0,g):
    # thick-liquid drag: slow low groan with sticky bubble pops
    d=max(b-a,.2); t=T(d); r=t/d
    add((np.sin(2*np.pi*(f0*t-8*t*t))*.7+.3*bp(noise(d+.01)[:len(t)],120,700))*np.sin(np.pi*np.minimum(r,1))**.7,a,.55*g,.25)
    for _ in range(int(3+6*d)): add(bubble(rng.uniform(140,320),rng.uniform(.03,.06),.3),a+rng.uniform(0,d),rng.uniform(.10,.22)*g)
def whoosh_in(n,te,g):
    d=min(.45,te-start(n)+.02); d=max(d,.2); t=T(d); sw=(t/d)**2.2
    add(bp(noise(d),500,5000)*sw*.9+np.sin(2*np.pi*(900*t+500*t*t))*sw*.12,te-d,.6*g,.2)
def plop(m,f,g):
    add(thump(f,.22),m,1.3*g); add(bp(noise(.6),300,4200)*env(T(.6),.002,.07),m,.8*g); add(bubble(rng.uniform(380,520),.05,1.5),m+.03,.8*g); add(shim(1.2),m,.25*g,.5)
    for _ in range(10): add(bubble(rng.uniform(300,1000),rng.uniform(.01,.03)),m+.04+rng.exponential(.2),rng.uniform(.07,.18)*g)
def chime(t,g=.45): add(modal([523,784,1047,1568],[.7,.6,.5,.35],[.35,.3,.25,.12],2.),t,g,.6); add(shim(2.0),t-.05,.5,.7)
def bubbletrail(a,b,g):
    d=max(b-a,.2)
    for _ in range(int(6+14*d)): add(bubble(rng.uniform(250,700),rng.uniform(.015,.04),1.0),a+rng.uniform(0,d),rng.uniform(.08,.2)*g)
    rise(a,b)

EV=C.EV; SL=C.SLOW
def fr(n,f): return start(n)+(f-C.starts[n][2])/FP
for n in ('air','wa','gy','ho'):
    te=fr(n,EV[n]['e']); tk=fr(n,EV[n]['k'])
    whoosh_in(n,te,1.0)
    if n=='air':
        floorhit(tk,1.2); add(clank(),tk,.6,.4)
        b=[float(x) for x in open('out/air_ball.txt')]
        for f in range(EV[n]['k']+3,min(len(b)-1,C.starts[n][1])):
            if b[f]<.27 and b[f-1]>=.27: floorhit(fr(n,f),.7); add(clank(),fr(n,f),.4,.4)
    elif n=='wa': plop(te,52,1.3); add(thump(38,.35),te+.01,1.0); floorhit(tk,1.0); bubbletrail(tk+.1,tk+1.4,.8)
    elif n=='gy': plop(te,48,1.1); gloop(te+.05,tk,90,.8); floorhit(tk,.9); bubbletrail(tk+.1,tk+1.2,.5)
    else: plop(te,44,.9); gloop(te+.05,tk,70,1.1); floorhit(tk,.8); add(thump(40,.25),tk+.02,.9)
# pitch: hard knock on a solid-looking surface, then the time-lapse: clock ticks speeding up over a low swelling drone
tp=fr('pi',EV['pi']['e']); whoosh_in('pi',tp,1.0); add(thump(85,.09),tp,1.8); add(modal([1250,2100,3300],[.04,.03,.02],[.6,.4,.25],.3),tp,.7,.3); add(bp(noise(.05),800,6000)*env(T(.05),.001,.01),tp,1.0)
t40=start('pi')+40/FP; t96=start('pi')+96/FP; tt=t40; k=0
while tt<t96:
    add(bp(noise(.02),2000,9000)*env(T(.02),.0005,.004),tt,.5); add(thump(1400,.01),tt,.15); k+=1; tt+=max(.07,.32*0.93**k)
d=t96-t40; t=T(d); r=t/d; add((np.sin(2*np.pi*(45*t+10*t*t))*.6+.3*np.sin(2*np.pi*(67.5*t+15*t*t)))*r**1.5,t40,.45,.3)
chime(t96+.05,.55); add(thump(50,.3),t96,.8)
for s_ in ('z1','z2','z3','z4'):
    d=.62; t=T(d); e=np.sin(np.pi*t/d)**2; add(bp(noise(d),250,2600)*e,start(s_)-.08,.55); add(lp(noise(d),180)*e,start(s_)-.08,1.6)
c=film.N/FP
for k_,q in enumerate((.12,.37,.62,.87,1.12)): add(clank(),c+q,.3+.08*k_,.3); add(thump(96-10*k_,.08),c+q,.55+.2*k_)
add(modal([392,523,659,1047],[.9,.8,.7,.4],[.3,.3,.25,.1],2.),c+1.55,.5,.6); add(thump(60,.2),c+1.55,.6)
t=T(N/SR); bed=sum(g*np.sin(2*np.pi*f*t+p)*(1+.35*np.sin(2*np.pi*r*t+p)) for f,g,r,p in ((55,.5,.11,0),(82.4,.35,.17,1),(110.3,.22,.13,2),(164.8,.09,.21,3))); L[:len(bed)]+=.17*bed*np.minimum(1,np.minimum(t/.4,(N/SR-t)/.5))
ir=noise(.9)*np.exp(-T(.9)/.16); ir=bp(ir,250,7000); ir/=np.sqrt((ir**2).sum()); wet=fftconvolve(RV,ir)[:N]
x=L+wet*.9+.004*lp(noise(N/SR+.01)[:N],300)*3
x=np.tanh(x*1.25/np.percentile(np.abs(x),99.9)*.9); x=.92*x/np.abs(x).max(); d=int(.011*SR); R=np.concatenate([np.zeros(d),wet])[:N]; st=np.stack([x,x],1); st[:,1]+=.12*R/max(1e-6,np.abs(R).max()); st[:,0]-=.12*R/max(1e-6,np.abs(R).max())
sf.write('v11.wav',np.clip(st,-.98,.98),SR)
print('len',N/SR)
