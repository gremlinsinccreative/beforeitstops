# layered, physically modelled foley for v4. Times come from the film's own frame map.
import numpy as np, film5 as film, v5 as v4
from scipy.signal import butter,sosfilt,fftconvolve
import soundfile as sf
SR=48000; FP=24; TAIL=2.6; N=int((film.N/FP+TAIL)*SR); rng=np.random.default_rng(7); L=np.zeros(N); RV=np.zeros(N)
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
w=E1('steel',5); drop(w,52,1.); floorhit(E1('steel',14),.7); rise(E1('steel',16),E1('steel',49)); popup(E1('steel',49),72,1.)
h=E1('lead',5); drop(h,46,1.05); floorhit(E1('lead',14),.8); rise(E1('lead',16),E1('lead',62)); popup(E1('lead',62),64,1.)
m=E1('gold',5); drop(m,40,1.15); floorhit(E1('gold',13),1.3); add(thump(44,.2),E1('gold',40),.7)
rv=start('gold')+59/FP; rise(E1('gold',18),rv); add(thump(38,.5),rv+.1,1.9); add(shim(2.2),rv+.1,.9,.8); add(modal([523,784,1047,1568],[.7,.6,.5,.35],[.35,.3,.25,.12],2.),rv+.12,.5,.6)
for n in ('lead','gold'): t=T(.09); add(bp(noise(.09),900,5000)*env(t,.002,.018),start(n)+14/FP,.35,.2)
# whooshes on the camera moves and fly-by
for s in ('pan1','pan2'):
    d=.62; t=T(d); e=np.sin(np.pi*t/d)**2; add(bp(noise(d),250,2600)*e,start(s)-.08,.55); add(lp(noise(d),180)*e,start(s)-.08,1.6)
# chart ticks
c=film.N/FP
for k,q in enumerate((.12,.37,.62,.87)): add(clank(),c+q,.35+.1*k,.3); add(thump(92-12*k,.08),c+q,.6+.25*k)
t=T(N/SR); bed=sum(g*np.sin(2*np.pi*f*t+p)*(1+.35*np.sin(2*np.pi*r*t+p)) for f,g,r,p in ((55,.5,.11,0),(82.4,.35,.17,1),(110.3,.22,.13,2),(164.8,.09,.21,3))); L[:len(bed)]+=.055*bed*np.minimum(1,np.minimum(t/.4,(N/SR-t)/.5))
add(modal([392,523,659,1047],[.9,.8,.7,.4],[.3,.3,.25,.1],2.),c+1.28,.45,.6); add(thump(60,.2),c+1.28,.6)
ir=noise(.9)*np.exp(-T(.9)/.16); ir=bp(ir,250,7000); ir/=np.sqrt((ir**2).sum()); wet=fftconvolve(RV,ir)[:N]
x=L+wet*.9+.004*lp(noise(N/SR+.01)[:N],300)*3
x=np.tanh(x*1.25/np.percentile(np.abs(x),99.9)*.9); x=.92*x/np.abs(x).max(); d=int(.011*SR); R=np.concatenate([np.zeros(d),wet])[:N]; st=np.stack([x,x],1); st[:,1]+=.12*R/max(1e-6,np.abs(R).max()); st[:,0]-=.12*R/max(1e-6,np.abs(R).max())
sf.write('v5.wav',np.clip(st,-.98,.98),SR)
print('len',N/SR,w,h,m,rv)
