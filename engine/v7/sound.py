"""All sound is synthesised here (no licences): dark music bed, whoosh on each cut, per-shot effects, ducked under the voice."""
import numpy as np, soundfile as sf
from scipy.signal import butter,lfilter,sosfilt
SR=24000
rng=np.random.default_rng(7)
def env(n,a,r): e=np.ones(n); A=int(a*SR);Rr=int(r*SR); e[:A]=np.linspace(0,1,A); e[-Rr:]*=np.linspace(1,0,Rr)**2; return e
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def whoosh(d=.45,v=.22):
    n=int(d*SR);x=rng.standard_normal(n);t=np.linspace(0,1,n);y=bp(x,300,1400)*np.sin(np.pi*t)**2+.6*bp(x,1500,5000)*np.sin(np.pi*t)**6;return y*v
def thud(v=.8,f=52,d=.9):
    t=np.arange(int(d*SR))/SR; return v*(np.sin(2*np.pi*(f*t+30*(1-np.exp(-t*18))/18*1.2))*np.exp(-t*6)+.35*lp(rng.standard_normal(len(t)),900)*np.exp(-t*28))
def clank(v=.35):
    t=np.arange(int(.9*SR))/SR; return v*sum(np.sin(2*np.pi*f*t+i)*np.exp(-t*(6+i*2))/(i+1) for i,f in enumerate((212,507,811,1290,2110)))+np.pad(thud(v*.9),(0,0))[:len(t)]
def rumble(d,v=.3): n=int(d*SR);return lp(rng.standard_normal(n),140)*v*6*env(n,.15,.3)
def grind(d,v=.16): n=int(d*SR);t=np.arange(n)/SR;return (bp(rng.standard_normal(n),180,700)*(1+.5*np.sin(2*np.pi*9*t)))*v*env(n,.1,.25)+rumble(d,v)
def crumble(v=.5):
    y=np.zeros(int(1.5*SR)); 
    for k in range(38): i=int(abs(rng.normal(0,.32))*SR); n=int(rng.uniform(.02,.09)*SR); t=np.arange(n); g=bp(rng.standard_normal(n),250,2600)*np.exp(-t/n*5)*rng.uniform(.2,1); y[i:i+n]+=g[:max(0,len(y)-i)] if i+n<=len(y) else 0
    return y*v+np.pad(thud(v*1.6),(0,len(y)-int(.9*SR)))
def ting(v=.2,f=1320): t=np.arange(int(1.1*SR))/SR; return v*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.25*np.sin(2*np.pi*f*2.76*t))*np.exp(-t*5)
def buzz(v=.22): t=np.arange(int(.42*SR))/SR; return v*np.sign(np.sin(2*np.pi*155*t))*.5*((t<.17)|(t>.23))
def scan(d=1.2,v=.10): n=int(d*SR);t=np.arange(n)/SR;return v*(np.sin(2*np.pi*(220*t+60*t*t))+.4*np.sin(2*np.pi*(440*t+120*t*t))+.5*bp(rng.standard_normal(n),1500,4000))*env(n,.08,.2)
def steps(d,v=.22,p=.54):
    y=np.zeros(int(d*SR))
    for k in np.arange(.1,d-.2,p): i=int(k*SR);x=thud(v,90,.16)+bp(rng.standard_normal(int(.16*SR)),800,3000)*np.exp(-np.arange(int(.16*SR))/300)*v*.6; y[i:i+len(x)]+=x[:len(y)-i]
    return y
FX=dict(whoosh=whoosh,thud=thud,clank=clank,rumble=rumble,grind=grind,crumble=crumble,ting=ting,buzz=buzz,scan=scan,steps=steps)
def bed(T,root=55,bpm=92):
    n=int(T*SR);t=np.arange(n)/SR;y=np.zeros(n)
    for m,a in ((1,.10),(1.5,.05),(2,.05),(3,.02)): y+=a*np.sin(2*np.pi*root*m*t+.6*np.sin(2*np.pi*.11*m*t))*(.8+.2*np.sin(2*np.pi*.17*t))
    b=60/bpm; mel=[0,3,7,10,7,3,8,7]
    for k in range(int(T/(b/2))):
        i=int(k*b/2*SR); f=root*4*2**(mel[k%8]/12); m=int(.32*SR); tt=np.arange(m)/SR; x=.055*np.sin(2*np.pi*f*tt)*np.exp(-tt*11)+.02*np.sin(4*np.pi*f*tt)*np.exp(-tt*16); e=min(n,i+m); y[i:e]+=x[:e-i]
        if k%4==0: x=thud(.20,46,.4); e=min(n,i+len(x)); y[i:e]+=x[:e-i]
    return y
def make(mod,d,shots,T):
    v,sr=sf.read(d+'/voice.wav'); assert sr==SR; n=int(T*SR); v=np.pad(v,(0,max(0,n-len(v))))[:n]
    e=lp(np.abs(v),6); duck=1-.45*np.clip(e/.05,0,1)
    y=bed(T,getattr(mod,'ROOT',55))*duck
    def put(x,t): i=int(max(0,t)*SR); m=min(n,i+len(x)); y[i:m]+=x[:m-i]
    for s in shots:
        t0=s['f0']/24
        if s['i']: put(whoosh(),t0-.2)
        for nm,u,*a in mod.SFX.get(s['fn'],[]): put(FX[nm](*a),t0+u*s['n']/24)
    f=int(.12*SR); y[:200]*=np.linspace(0,1,200); m=v*1.0/np.abs(v).max()*.8+y; m[-f:]*=np.linspace(1,0,f)
    sf.write(d+'/mix.wav',np.stack([m,m],1)/max(1,np.abs(m).max()/.97),SR)
