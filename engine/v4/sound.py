# layered, physically modelled foley for v4. Times come from the film's own frame map.
import numpy as np, film, v4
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
z=v4.ball
# WATER: slap, cavity, bubbles, floor hit, jet plop
w=ev('water',lambda s:s>=5); fl=ev('water',lambda s:s>=16); cl=ev('water',lambda s:s>=24)
t=T(1.4); add(bp(noise(1.4),500,9000)*(env(t,.001,.05)+.25*env(t,.03,.35)),w,.9); add(thump(95,.10),w,1.1); add(lp(noise(1.2),700)*env(T(1.2),.01,.25),w,1.1)
add(glass(.35),w,.5,.4); add(thump(120,.06),fl,1.0); add(glass(.8),fl,.75,.4); add(clank(),fl,.5,.3)
add(bubble(210,.07,1.4),cl+.05,1.1); add(bubble(330,.04,1.2),cl+.22,.7)
for _ in range(70): add(bubble(rng.uniform(500,2600),rng.uniform(.008,.03)),fl+rng.exponential(.5),rng.uniform(.05,.28))
# HONEY: dull thick slap, long viscous gloops following the slow sink, soft knock at the bottom
h=ev('honey',lambda s:s>=3); hb=ev('honey',lambda s:s>=62)
add(thump(62,.20),h,1.3); add(lp(noise(.6),420)*env(T(.6),.006,.10),h,2.2); add(bp(noise(.5),300,1500)*env(T(.5),.01,.06),h,.5)
for q,f in ((.30,120),(.62,95),(1.05,135),(1.50,88),(1.95,110)):
    t=T(.55); s=np.sin(2*np.pi*np.cumsum(f*(1+.9*(t/.55)**2))/SR)*np.sin(np.pi*t/.55)**2; add(s+.35*lp(noise(.55),500)*np.sin(np.pi*t/.55)**2,h+q,.42)
add(thump(85,.09),hb,.9); add(glass(.5),hb,.35,.3); add(bubble(150,.09,1.0),hb+.25,.5)
# MERCURY: heavy metallic slosh, sub drop, suspense, burst out, plops
m=ev('merc',lambda s:s>=4); mb=ev('merc',lambda s:s>=14); up=ev('merc',lambda s:s>=49); dn=ev('merc',lambda s:s>=72); up2=ev('merc',lambda s:s>=117)
shim=lambda d: modal([740,1190,1715,2390,3320],[.55,.42,.33,.22,.15],[.4,.38,.3,.2,.12],d)
add(thump(48,.30),m,1.7); add(bp(noise(.9),250,3500)*env(T(.9),.002,.09),m,.9); add(shim(1.6),m,.35,.5); add(thump(60,.10),mb,1.0); add(glass(.5),mb,.35,.4)
t=T(up-mb-.1) if up-mb>.3 else T(.4); r=t/t[-1]; add((np.sin(2*np.pi*(38*t+16*t*t))*.8+.25*bp(noise(len(t)/SR+.01)[:len(t)],200,1400)*r)*r**2,mb+.08,.75,.3)
add(thump(70,.16),up,1.4); add(bp(noise(.8),350,6000)*env(T(.8),.002,.07),up,.95); add(shim(1.8),up,.6,.6); add(bubble(170,.08,1.6),up+.04,.9)
add(thump(55,.2),dn,1.1); add(bp(noise(.6),250,2500)*env(T(.6),.004,.08),dn,.6); add(shim(1.2),dn,.25,.5); add(thump(62,.16),up2,.7)
# whooshes on the camera moves and fly-by
for s in ('pan1','pan2'):
    d=.62; t=T(d); e=np.sin(np.pi*t/d)**2; add(bp(noise(d),250,2600)*e,start(s)-.08,.55); add(lp(noise(d),180)*e,start(s)-.08,1.6)
# chart ticks
c=film.N/FP
for k,q in enumerate((.12,.42,.72)): add(clank(),c+q,.35+.1*k,.3); add(thump(90-12*k,.08),c+q,.6+.25*k)
ir=noise(.9)*np.exp(-T(.9)/.16); ir=bp(ir,250,7000); ir/=np.sqrt((ir**2).sum()); wet=fftconvolve(RV,ir)[:N]
x=L+wet*.9+.004*lp(noise(N/SR+.01)[:N],300)*3
x=np.tanh(x*1.25/np.percentile(np.abs(x),99.9)*.9); x=.92*x/np.abs(x).max(); d=int(.011*SR); R=np.concatenate([np.zeros(d),wet])[:N]; st=np.stack([x,x],1); st[:,1]+=.12*R/max(1e-6,np.abs(R).max()); st[:,0]-=.12*R/max(1e-6,np.abs(R).max())
sf.write('v4.wav',np.clip(st,-.98,.98),SR)
print(dict(water=(w,fl,cl),honey=(h,hb),merc=(m,mb,up,dn,up2),end=c,total=N/SR))
