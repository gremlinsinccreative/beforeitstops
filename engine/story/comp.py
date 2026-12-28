import cv2,numpy as np,subprocess,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,sosfilt
W,H,FP=1080,1920,24; F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf',s)
SH=[('harbour',66),('train',66),('office',84)]; Y=(255,196,40); WH=(255,255,255)
T=[(0,66,[('HALIFAX, 1917.',74,WH),('THIS SHIP IS ABOUT',112,WH),('TO EXPLODE.',150,Y)]),(66,132,[('UP TO 300 PEOPLE',128,Y),('ARE HEADING RIGHT FOR IT.',88,WH)]),(132,172,[('HE COULD RUN.',140,WH)]),(172,216,[('HE SAT BACK DOWN.',126,Y)])]
def lay(L,k):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=250
    for t,s,c in L:
        f=F(int(s*(1+.10*(1-k)))); d.text((W/2,y),t,font=f,fill=c+(int(255*min(1,k*1.6)),),anchor='mt',stroke_width=9,stroke_fill=(0,0,0,int(255*min(1,k*1.6)))); y+=int(s*1.22)
    a=np.array(im); return a[...,2::-1],a[...,3:]
yy,xx=np.mgrid[0:H,0:W]; vg=(255*(1-.36*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.36)/.40,0,1)**2)).astype('u1'); vg=cv2.merge([vg]*3); rng=np.random.default_rng(1); gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(5)]
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FP} -i - -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p s.mp4'.split(),stdin=subprocess.PIPE); g=0
for n,N in SH:
    for i in range(N):
        u=cv2.resize(cv2.imread(f'fr/{n}_{i:03d}.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4); u=cv2.addWeighted(u,1.35,cv2.GaussianBlur(u,(0,0),1.7),-.35,0)
        q=cv2.resize(u,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(q,(205,205,205,0)); u=cv2.addWeighted(u,.94,cv2.resize(cv2.add(cv2.GaussianBlur(hi,(0,0),6),cv2.GaussianBlur(hi,(0,0),24)),(W,H)),.75,0); u=cv2.multiply(u,vg,scale=1/255.); u=np.clip(u.astype('i2')+(gr[g%5]*2.2)[...,None].astype('i2'),0,255).astype('u1')
        for a,b,L in T:
            if a<=g<b:
                k=min(1,(g-a+1)/5); c,al=lay(L,k); u=(u*(1-al/255.)+c*(al/255.)).astype('u1')
        p.stdin.write(u[...,::-1].tobytes()); g+=1
p.stdin.close(); p.wait()
SR=48000; D=g/FP; n=int(D*SR); t=np.arange(n)/SR; A=np.zeros(n)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def add(x,s,v=1.):
    i=int(s*SR); x=x[:n-i]; A[i:i+len(x)]+=v*x
no=lambda d:rng.standard_normal(int(d*SR)); tt=lambda d:np.arange(int(d*SR))/SR
for f,v in ((55,.10),(82.4,.06),(110,.04),(130.8,.03)): A+=v*np.sin(2*np.pi*f*t+f)*(1+.3*np.sin(2*np.pi*.25*t+f))
for k in range(int(D*2)): q=tt(.35); add(np.sin(2*np.pi*(48*q+20*.03*(1-np.exp(-q/.03))))*np.exp(-q*11),k*.5,.55)       # heartbeat pulse
for c in (0,66/FP,132/FP): q=tt(1.1); add(np.sin(2*np.pi*(40*q+34*.05*(1-np.exp(-q/.05))))*np.exp(-q*4),c,1.0); add(bp(no(.5),300,3000)*np.exp(-tt(.5)*9),c,.35)
fi=bp(no(66/FP),120,900); fi*=.5+.5*np.abs(sosfilt(butter(2,9,fs=SR,output='sos'),rng.standard_normal(len(fi))))*14; add(fi,0,.13)
for _ in range(70): add(bp(no(.02),1500,8000)*np.exp(-tt(.02)*220),rng.uniform(0,2.6),rng.uniform(.1,.5))
for k in range(17): s=66/FP+k*.16; add(bp(no(.15),180,1500)*np.exp(-tt(.15)*17),s,(.22+.55*k/17)*(1. if k%4==0 else .6))
q=tt(1.3); add(sum(np.sin(2*np.pi*f*q) for f in (311,370,466,554))*np.minimum(q/.08,1)*np.minimum((1.3-q)/.4,1),66/FP+.75,.07)                # whistle
MO=[1,1,0,1,0,0,1,1,1,0,1,0,1,1,0,0]
for k in range(28):
    if MO[k%16]: q=tt(.05); add(bp(no(.05),1200,6500)*np.exp(-q*120)+.5*np.sin(2*np.pi*2300*q)*np.exp(-q*90),132/FP+k*3/FP,.55)
A*=np.minimum(1,(D-t)/.25); A=np.tanh(A*1.3); sf.write('s.wav',np.stack([A,A],1)*.8,SR)
subprocess.run('ffmpeg -v error -y -i s.mp4 -i s.wav -c:v copy -af loudnorm=I=-14:TP=-2,aresample=48000 -c:a aac -b:a 192k -shortest -movflags +faststart Halifax_1917_sample.mp4',shell=True)
