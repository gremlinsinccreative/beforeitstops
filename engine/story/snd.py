import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from fin import D
SR=48000; FP=24.; st={};a=0
for s,n in D.items(): st[s]=a/FP; a+=n
DUR=a/FP; N=int(DUR*SR); rng=np.random.default_rng(5); BOOM=st['s13']+10/FP
def bus(): return np.zeros((N+SR*4,2))
MU,FX,VO=bus(),bus(),bus()
def put(B,x,t,v=1.,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,len(B)-i)]; B[i:i+len(x),0]+=x*v*np.cos((pan+1)*np.pi/4)*1.414; B[i:i+len(x),1]+=x*v*np.sin((pan+1)*np.pi/4)*1.414
tt=lambda d:np.arange(int(d*SR))/SR
def flt(x,lo=None,hi=None,o=2):
    if lo and hi: return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
    return sosfilt(butter(o,lo or hi,'high' if lo else 'low',fs=SR,output='sos'),x)
no=lambda d:rng.standard_normal(int(d*SR))
f=lambda m:440*2**((m-69)/12)
def pizz(m,d=.6):
    t=tt(d); return sum(np.sin(2*np.pi*f(m)*k*t*(1+.0003*k*k)+k)*k**-1.25*np.exp(-t*(5+k*2.4)) for k in range(1,11))*np.minimum(t/.003,1)+flt(no(d),600,3000)*np.exp(-t*140)*.18
def stac(m,d=.22):
    t=tt(d+.08); x=sum(((t*f(m)*q)%1-.5) for q in (.996,1.,1.004))/2; x=flt(x,hi=min(3200,f(m)*9)); return x*np.minimum(t/.008,1)*np.exp(-t*9)
def brass(m,d=.35):
    t=tt(d+.1); x=sum(((t*f(m)*q)%1-.5) for q in (.997,1.003,.5)); return flt(x,hi=1500)*np.minimum(t/.02,1)*np.minimum(np.maximum((d+.1-t)/.12,0),1)
def bell(m,d=2.6):
    t=tt(d); return (np.sin(2*np.pi*f(m)*t)+.42*np.sin(2*np.pi*f(m)*2.0*t)*np.exp(-t*3)+.20*np.sin(2*np.pi*f(m)*5.4*t)*np.exp(-t*9))*np.exp(-t*2.1)*np.minimum(t/.002,1)
def e808(m,d=.9): t=tt(d); g=f(m)*(1+1.6*np.exp(-t/.022)); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(g)/SR)*np.exp(-t*3.0))
def snare(): t=tt(.28); return flt(no(.28),900,8000)*np.exp(-t*17)*.8+np.sin(2*np.pi*190*t)*np.exp(-t*28)*.6
def hat(o=0): d=.05 if not o else .22; t=tt(d); return flt(no(d),7500)*np.exp(-t*(75 if not o else 15))
def hit(): t=tt(1.8); return np.tanh(2*np.sin(2*np.pi*(38*t+40*.05*(1-np.exp(-t/.05))))*np.exp(-t*3.0))+flt(no(1.8),200,2500)*np.exp(-t*8)*.25
# melody of "In the Hall of the Mountain King" (Grieg, 1875, public domain): (beat, semitone, length)
PH=[(0,0,.5),(.5,2,.5),(1,3,.5),(1.5,5,.5),(2,7,.5),(2.5,3,.5),(3,7,1),(4,6,.5),(4.5,2,.5),(5,6,1),(6,5,.5),(6.5,1,.5),(7,5,1),(8,0,.5),(8.5,2,.5),(9,3,.5),(9.5,5,.5),(10,7,.5),(10.5,3,.5),(11,7,.5),(11.5,12,.5),(12,10,.5),(12.5,7,.5),(13,3,.5),(13.5,7,.5),(14,10,2)]
END=st['s12']; B0,B1=108/60.,2*64/END-108/60.
def T_(b): A=(B1-B0)/(2*END); return (-B0+np.sqrt(B0*B0+4*A*b))/(2*A)
print('bpm',B0*60,round(B1*60),'dur',DUR,'boom',BOOM)
for p in range(4):
    base=45+(7 if p==2 else 0); 
    for b,n_,l in PH:
        t=T_(p*16+b); put(MU,pizz(base+n_),t,.50,-.15); put(MU,pizz(base+12+n_,.4),t,.13+.10*p,.25)
        if p>=1: put(MU,stac(base+n_),t,.20+.08*p,.1)
        if p>=2: put(MU,stac(base+12+n_),t,.16+.10*(p-2),-.3)
        if p==3: put(MU,brass(base+n_,.28 if l<1 else .5),t,.12,.2); put(MU,pizz(base+24+n_,.3),t,.15,.4)
    root=33+(7 if p==2 else 0)
    for bar in range(4):
        b=p*16+bar*4; r=root if bar%2==0 else root+(6 if bar==1 else 3)
        if p==0: put(MU,e808(root if bar<2 else root,1.0),T_(b),.34)
        else:
            for q in ((0,1.5,2.75) if p<3 else (0,.75,1.5,2.5,3.25)): put(MU,e808(r if r>30 else r+12),T_(b+q),.42)
            put(MU,snare(),T_(b+2),.26); 
            for h in range(8 if p<3 else 16): put(MU,hat(),T_(b+h*(.5 if p<3 else .25)),(.10 if h%2 else .15),.35)
            if p>=2: [put(MU,hat(),T_(b+3.5+k/8.),.10+.02*k,.35) for k in range(4)]
for s in ('s01','s05','s07','s08','s10','s13'): put(FX,hit(),st[s],.42 if s!='s13' else 0)
r=tt(1.6); x=flt(no(1.6),400,6000)*(r/1.6)**3; put(FX,x,st['s12']-.45,.34)
# after the blast: music box
q=60/86.; t0=st['s14']+.15
for p in range(2):
    for b,n_,l in PH:
        t=t0+(p*16+b)*q
        if t<DUR-.4: put(MU,bell(69+n_),t,.17,.2*np.sin(b)); put(MU,pizz(45+n_,.7),t,.10*(1+p),-.2)
    for bar in range(4):
        for m_ in ((45,52,60),(44,50,59),(45,52,60),(48,55,64))[bar]:
            t=tt(4*q+.6); x=(np.sin(2*np.pi*f(m_)*t)+.5*np.sin(2*np.pi*f(m_)*1.004*t)+.25*np.sin(4*np.pi*f(m_)*t))*np.minimum(t/.8,1)*np.minimum((4*q+.6-t)/.8,1); put(MU,x,t0+(p*16+bar*4)*q,.035+.012*p)
        if t0+(p*16+bar*4)*q<DUR-.5 and (p or bar>1): put(MU,e808(33,1.4),t0+(p*16+bar*4)*q,.20)
# effects
def bed(s0,s1,lo,hi,v,mod=.4):
    d=s1-s0; x=flt(no(d),lo,hi); t=tt(d); x*=(1-mod+mod*np.sin(2*np.pi*.23*t+s0)*np.sin(2*np.pi*.11*t))*np.minimum(np.minimum(t/.06,(d-t)/.06),1); put(FX,x,s0,v)
S=lambda k:st[k]; 
bed(S('s01'),S('s04'),120,900,.16); bed(S('s01'),S('s04'),40,140,.25)
for _ in range(210): t=rng.uniform(0,S('s04')); put(FX,flt(no(.02),1500,8000)*np.exp(-tt(.02)*220),t,rng.uniform(.05,.34),rng.uniform(-.6,.6))
bed(S('s05'),S('s08'),250,1400,.09); bed(S('s09'),S('s11'),250,1300,.10); bed(S('s14'),S('s18'),200,1100,.12)
def chuff(a,b,r0,r1,v0,v1):
    t=a;k=0
    while t<b: u=(t-a)/(b-a); put(FX,flt(no(.16),160,1700)*np.exp(-tt(.16)*17),t,(v0+(v1-v0)*u)*(1. if k%4==0 else .6),-.2+.4*u); t+=r0+(r1-r0)*u; k+=1
chuff(S('s05'),S('s07'),.17,.14,.25,.8); chuff(S('s17'),S('s18'),.24,.17,.12,.55)
def whistle(t0,v,d=1.1): t=tt(d); put(FX,(sum(np.sin(2*np.pi*q_*t*(1+.004*np.sin(30*t))) for q_ in (311,370,466,554))+flt(no(d),1500,5000)*.5)*np.minimum(t/.07,1)*np.minimum((d-t)/.35,1),t0,v)
whistle(S('s05')+.55,.085); whistle(S('s17')+1.6,.045,1.4)
for k in range(8): put(FX,flt(no(.12),500,4500)*np.exp(-tt(.12)*32),S('s07')+.08+k*17/2/FP,.30,-.1+.03*k)
MO=[1,1,0,1,0,0,1,1,1,0,1,0,1,1,0,0]
def clicks(a,b,v):
    k=0
    while a+k*3/FP<b:
        if MO[k%16]: t=tt(.05); put(FX,flt(no(.05),1200,6500)*np.exp(-t*120)+.5*np.sin(2*np.pi*2300*t)*np.exp(-t*90),a+k*3/FP,v)
        k+=1
clicks(S('s08'),S('s09'),.34); clicks(S('s09'),S('s10'),.17); clicks(S('s11'),S('s12'),.20)
for i in range(4): t=tt(.5); put(FX,(np.sin(2*np.pi*210*t)*np.exp(-t*18)+.6*np.sin(2*np.pi*987*t)*np.exp(-t*13)+flt(no(.5),400,4000)*np.exp(-t*40)*.8),S('s10')+(13+13*i)/FP,.40-.05*i,.1+.12*i)
for k in range(6): t=tt(.07); put(FX,flt(no(.07),900,5000)*np.exp(-t*90)+.7*np.sin(2*np.pi*1250*t)*np.exp(-t*80),S('s12')+(2+4*k)/FP,.62)
t=tt(4.6); boom=np.tanh(3*(np.sin(2*np.pi*(27*t+60*.09*(1-np.exp(-t/.09))))*np.exp(-t*1.0)))*1.0+np.tanh(flt(no(4.6),30,900)*2.6)*np.exp(-t*1.25)*.75+flt(no(4.6),1500,7000)*np.exp(-t*5)*.5; put(FX,boom,BOOM,1.05)
t=tt(3.4); put(FX,np.sin(2*np.pi*3150*t)*np.minimum(t/.5,1)*np.exp(-t*1.1),BOOM+.7,.035)
for _ in range(16): t=tt(.5); fr=rng.uniform(2200,6500); put(FX,(np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*1.51*t))*np.exp(-t*rng.uniform(14,30)),S('s15')+rng.exponential(.5),rng.uniform(.02,.07),rng.uniform(-.7,.7))
bed(S('s16'),S('s17'),1800,7000,.035); t=tt(1.2); put(FX,flt(no(1.2),200,900)*np.exp(-t*4),S('s18'),.10)
# reverb
def rev(X,d,v,lo=250,hi=5000):
    t=tt(d); o=X.copy()
    for c in (0,1): ir=flt(rng.standard_normal(len(t)),lo,hi)*np.exp(-t*6.5/d); ir/=np.sqrt((ir**2).sum()); o[:,c]+=v*fftconvolve(X[:,c],ir)[:len(X)]
    return o
MU=rev(MU,1.7,.30); FX=rev(FX,1.3,.16)
# music stops dead for the clock
t=np.arange(len(MU))/SR; MU*=np.where((t>st['s12']-.02)&(t<st['s14']-.0),np.maximum(0,1-(t-st['s12']+.02)/.12),1)[:,None]
# voice
LN=['s01','s02','s03','s04','s05','s07','s08','s09','s10','s11','s14','s15','s16','s17','s18','s19']; prev=0; rep=[]
for i,s in enumerate(LN):
    x,sr=sf.read(f'vo/l{i:02d}.wav'); x=resample_poly(x,2,1); x=flt(x,85); x=x+.35*flt(x,2500,7000); x/=np.abs(x).max(); x=np.tanh(x*1.9)/np.tanh(1.9)
    t=max(st[s]+(.06 if i else .0),prev+.05); put(VO,x,t,.62); prev=t+len(x)/48000; rep.append((s,round(t-st[s],2),round(prev,2),round(st[s]+D[s]/FP,2)))
print(*rep,sep='\n')
env=np.abs(VO[:,0]); w=int(.12*SR); env=np.convolve(env,np.ones(w)/w,'same'); duck=1/(1+np.minimum(env*14,3.2))
VO=rev(VO,.5,.05)
t=np.arange(len(MU))/SR; MU*=np.interp(t,[0,END*.25,END*.5,END,END+1,DUR],[.72,.78,.95,1.25,1.0,1.0])[:,None]
mix=MU*.62*duck[:,None]+FX*.62*(.25+.75*duck[:,None])+VO*1.35
mix=mix[:N]; mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.12)[:,None]; mix=np.tanh(mix*1.15); sf.write('mix.wav',mix*.8,SR)

def lufs(p): 
    o=subprocess.run(f"ffmpeg -hide_banner -nostats -i {p} -af loudnorm=print_format=json -f null - 2>&1",shell=True,capture_output=True,text=True).stdout; import json; return json.loads(o[o.rindex('{'):])
g=-14-float(lufs('mix.wav')['input_i'])
for _ in range(3):
    subprocess.run(f"ffmpeg -v error -y -i mix.wav -af volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=90:level=0,aresample=48000 a.wav",shell=True); L=lufs('a.wav'); g+=-14-float(L['input_i'])
print({k:L[k] for k in ('input_i','input_tp','input_lra')})
rest=(MU[:N,0]*.62*duck[:N]+FX[:N,0]*.62*(.25+.75*duck[:N])); v=VO[:N,0]
for (s_,o_,e_,_) in rep:
    a_,b_=int((st[s_]+o_)*SR),int(e_*SR); bp=lambda x:flt(x,300,4000); print(s_,round(10*np.log10((bp(v[a_:b_])**2).mean()/(bp(rest[a_:b_])**2).mean()),1),end=' | ')
