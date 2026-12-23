# layered, physically modelled foley for v4. Times come from the film's own frame map.
import numpy as np, film7 as film, v7 as v4, splash as SP
from scipy.signal import butter,sosfilt,fftconvolve
import soundfile as sf
SR=48000; FP=24; TAIL=104/24+.25; N=int((film.N/FP+TAIL)*SR); rng=np.random.default_rng(7); L=np.zeros(N); RV=np.zeros(N)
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
def splashsnd(t,g,big):
    d=.5+.9*big; add(bp(noise(d),300,9000)*env(T(d),.002,.06+.18*big),t,1.0*g)   # sheet tearing
    add(lp(noise(.6),400)*env(T(.6),.003,.12),t,.9*g)                               # body of the water slap
    for _ in range(int(10+40*big)): add(bubble(rng.uniform(300,1400),rng.uniform(.008,.025)),t+.03+rng.exponential(.12+.5*big),rng.uniform(.06,.2)*g)   # droplets
    for _ in range(int(4+20*big)): add(bp(noise(.02),2000,9000)*env(T(.02),.001,.006),t+.2+rng.uniform(0,.6+1.6*big),rng.uniform(.1,.35)*g,.3) # drops landing
for n,f,gn,big in (('d010',70,.55,0.),('d050',60,.8,.25),('d250',48,1.25,1.)):
    b=v4.ball[n]; hit=film.HIT[n]; te=E1(n,hit); fl=next(i for i in range(hit,len(b)) if b[i]<.26); tk=E1(n,fl)
    d=.45 if n!='d010' else .9; t=T(d); sw=(t/d)**2; add(bp(noise(d),500,5000)*sw*.9+np.sin(2*np.pi*(700*t+500*t*t))*sw*.12,te-d,.45*gn,.2)   # fall whoosh
    drop(te,f,gn); splashsnd(te,gn,big)
    if tk and tk>te: floorhit(tk,.5+.5*big)
    if n=='d250': rise(te+.1,E1(n,SP.np.argmax(SP.np.maximum.accumulate(SP.tip(n))>=17.7)))
    pk=E1(n,int(SP.np.argmax(SP.np.maximum.accumulate(SP.tip(n))>=SP.tip(n).max()-.05)))
    if pk: add(modal([523,784,1047,1568],[.5,.45,.4,.3],[.3,.28,.22,.1],1.6),pk+.25,.25+.25*big,.6)
# whooshes on the camera moves and fly-by
for s in ('pan1','pan2'):
    d=.62; t=T(d); e=np.sin(np.pi*t/d)**2; add(bp(noise(d),250,2600)*e,start(s)-.08,.55); add(lp(noise(d),180)*e,start(s)-.08,1.6)
# chart ticks
c=film.N/FP
for k,q in enumerate((.12,.37,.62)): add(clank(),c+q,.35+.1*k,.3); add(thump(92-12*k,.08),c+q,.6+.25*k)
t=T(N/SR); bed=sum(g*np.sin(2*np.pi*f*t+p)*(1+.35*np.sin(2*np.pi*r*t+p)) for f,g,r,p in ((55,.5,.11,0),(82.4,.35,.17,1),(110.3,.22,.13,2),(164.8,.09,.21,3))); L[:len(bed)]+=.055*bed*np.minimum(1,np.minimum(t/.4,(N/SR-t)/.5))
add(modal([392,523,659,1047],[.9,.8,.7,.4],[.3,.3,.25,.1],2.),c+1.28,.45,.6); add(thump(60,.2),c+1.28,.6)
ir=noise(.9)*np.exp(-T(.9)/.16); ir=bp(ir,250,7000); ir/=np.sqrt((ir**2).sum()); wet=fftconvolve(RV,ir)[:N]
x=L+wet*.9+.004*lp(noise(N/SR+.01)[:N],300)*3
x=np.tanh(x*1.25/np.percentile(np.abs(x),99.9)*.9); x=.92*x/np.abs(x).max(); d=int(.011*SR); R=np.concatenate([np.zeros(d),wet])[:N]; st=np.stack([x,x],1); st[:,1]+=.12*R/max(1e-6,np.abs(R).max()); st[:,0]-=.12*R/max(1e-6,np.abs(R).max())
sf.write('v7.wav',np.clip(st,-.98,.98),SR)
print('len',N/SR)
