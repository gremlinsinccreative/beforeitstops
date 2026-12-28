"""Finishing pass: python3 fin.py [preview frame list] -> out.mp4. Particles are real 3D points projected with the logged Blender camera."""
import cv2,numpy as np,json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
W,H,FP=1080,1920,24; D=dict(s01=94,s02=64,s03=79,s04=58,s05=42,s06=42,s07=57,s08=62,s09=40,s10=74,s11=66,s12=26,s13=64,s14=52,s15=76,s16=68,s17=93,s18=82,s19=42)
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; Y=(255,196,40); WH=(255,255,255)
T=dict(s01=[('HALIFAX, 1917.',78,WH),('THIS SHIP IS ABOUT',112,WH),('TO EXPLODE.',158,Y)],s02=[('PACKED WITH',104,WH),('EXPLOSIVES.',158,Y)],s03=[('HE WORKS',104,WH),('750 FEET AWAY.',150,Y)],s04=[('GET OUT. NOW.',150,WH)],s05=[('BUT A TRAIN',112,WH),('IS COMING.',158,Y)],s06=[('UP TO',100,WH),('300 PEOPLE.',158,Y)],s07=[('SO HE',112,WH),('GOES BACK.',158,Y)],s08=[('"HOLD UP',138,WH),('THE TRAIN."',150,Y)],s09=[('DOWN THE LINE.',132,WH)],s10=[('STATION AFTER STATION:',90,WH),('STOP.',190,(255,70,48))],s11=[('HIS LAST WORDS:',92,WH),('"GOOD-BYE, BOYS."',132,Y)],s12=[('9:05 A.M.',190,WH)],s13=[('NEARLY 2,000',138,WH),('PEOPLE DIED.',138,WH)],s14=[('HE DIED',112,WH),('AT HIS POST.',150,WH)],s15=[('THE PASSENGERS',112,WH),('LIVED.',180,Y)],s16=[('DID HE STOP IT?',122,WH),('STILL DEBATED.',122,Y)],s17=[('RELIEF TRAINS CAME',108,WH),('THAT SAME DAY.',138,Y)],s18=[('HIS KEY',112,WH),('STILL EXISTS.',150,Y)],s19=[('WOULD YOU HAVE',112,WH),('GONE BACK?',165,Y)])
TW=dict(s13=[28,28],s01=[-5,-5,5],s10=[0,40],s11=[0,30],s02=[0,14],s03=[14,34],s05=[0,12],s07=[0,28],s08=[18,30],s15=[36,44],s16=[0,28],s17=[24,60],s18=[4,34],s19=[0,10],s14=[8,20],s06=[0,6])
rng=np.random.default_rng(3); yy,xx=np.mgrid[0:H,0:W]
vg=(255*(1-.42*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.34)/.42,0,1)**2)).astype('u1'); vg=cv2.merge([vg]*3)
gr=[cv2.resize(np.clip(128+rng.normal(0,9,(H//2,W//2)),0,255).astype('u1'),(W,H)) for _ in range(7)]; gr=[cv2.merge([g]*3) for g in gr]
# grade: S-curve, teal shadows, warm highlights (rgb)
x=np.arange(256)/255.; s=x+.10*np.sin(2*np.pi*(x-.5))*-.5*-1*.9*(x*(1-x)*4)*0; s=np.clip(x-.034*np.sin(2*np.pi*x),0,1)
LUT=np.stack([np.clip(s*1.03+.020*x**2-.012*(1-x)**3,0,1),np.clip(s*1.0+.004*(1-x)**2,0,1),np.clip(s*.97+.030*(1-x)**2*(x>0)*x*4,0,1)],1); LUT=(LUT*255).astype('u1').reshape(256,1,3)
P0=rng.random((900,3)); PV=rng.normal(0,1,(900,3)); PH=rng.random(900)*6.28; PS=rng.random(900)
def proj(p,L):
    M=np.array(L['m']); c=(M[:3,:3]@p.T).T+M[:3,3]; z=-c[:,2]; f=L['lens']/36*960; z_=np.maximum(z,1e-3); return 270+f*c[:,0]/z_,480-f*c[:,1]/z_,z,f
def cam(L): M=np.array(L['m']); return -M[:3,:3].T@M[:3,3]
def parts(J,i):
    k=J['part']; near=J['near']; L=J['log'][i]; B=near*1.5; lay=np.zeros((960,540,3),'u1'); far=np.zeros((960,540,3),'u1'); n={'snow':900,'ember':760,'dust':260}[k]; C=cam(L)
    v={'snow':np.array([.9,-.35,-1.25]),'ember':np.array([.55,.0,.75]),'dust':np.array([.015,.0,.012])}[k]; am={'snow':.25,'ember':.35,'dust':.02}[k]
    def at(t): return P0[:n]*B+(v+PV[:n]*am*.6)*t[...,None]+np.stack([np.sin(PH[:n]+t*1.7),np.cos(PH[:n]*2+t*1.3),np.sin(PH[:n]*3+t*1.1)],1)*am*.35
    t=np.full(n,i/FP+5.); q=C+((at(t)-C)%B)-B/2; d=at(t)-at(t-.5/FP); L0=J['log'][max(0,i-1)]
    ax,ay,az,f=proj(q,L); bx,by,bz,_=proj(q-d,L); cx,cy,cz,_=proj(q-d,L0); bx=(bx+cx)/2; by=(by+cy)/2
    r0={'snow':.011,'ember':.007*min(1.,max(.16,near/9)),'dust':.0011*near}[k]
    for j in np.where((az>near*.05)&(az<near)&(ax>-30)&(ax<570)&(ay>-30)&(ay<990))[0]:
        coc=9*abs(near*.055/az[j]-.055/.6*.6)*(1 if k!='dust' else 1.5); r=f*r0*(.6+PS[j])/az[j]; R_=max(.7,r+min(9,coc)); a=min(1,(max(r,.7)/R_)**1.25)*min(1,(near-az[j])/near*3)
        if k=='ember': a*=.55+.45*np.sin(PH[j]*9+i*.7); c=(255,int(120+70*PS[j]),40)
        elif k=='snow': a*=.85; c=(225,232,245)
        else: a*=.42*(.5+.5*np.sin(PH[j]+i*.09)); c=(255,214,160)
        c=tuple(int(v_*max(0,a)) for v_ in c); p,q_=(int(ax[j]*8),int(ay[j]*8)),(int(bx[j]*8),int(by[j]*8))
        if np.hypot(p[0]-q_[0],p[1]-q_[1])>400: continue
        cv2.line(lay if R_>1.6 else far,p,q_,c,max(1,int(round(R_*1.7))),cv2.LINE_AA,3)
    lay=cv2.add(cv2.GaussianBlur(lay,(0,0),2.1),cv2.GaussianBlur(far,(0,0),.55)); return cv2.resize(lay,(W,H),interpolation=cv2.INTER_LINEAR)
def rays(q,lx,ly,amt):
    h,w=q.shape[:2]; m=cv2.subtract(q,(150,150,150,0)); o=m; z=1.
    for k in range(5):
        z=1+.055*2**k; M=np.float32([[z,0,lx*w*(1-z)],[0,z,(1-ly)*h*(1-z)]]); o=cv2.addWeighted(o,.62,cv2.warpAffine(o,M,(w,h)),.46,0)
    return cv2.GaussianBlur(o,(0,0),2.2)
TC={}
def text(s,i):
    L=T.get(s); 
    if not L: return None
    st=TW.get(s,[0]*len(L)); key=(s,tuple(min(4,max(-1,i-a)) for a in st))
    if key in TC: return TC[key]
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); y=235
    for (t,sz,c),a in zip(L,st):
        k=min(1,(i-a+1)/4)
        if k>0:
            f=ImageFont.truetype(AN,int(sz*(1+.16*(1-k)))); al=int(255*min(1,k*1.5)); d.text((W/2,y+sz*.55),t,font=f,fill=c+(al,),anchor='mm',stroke_width=8,stroke_fill=(8,8,12,al))
        y+=int(sz*1.20)
    a=np.array(im); al=a[...,3]; sh=cv2.GaussianBlur(al,(0,0),14); bx=cv2.boundingRect((sh>0).astype('u1')); 
    if bx[2]==0: TC[key]=None; return None
    X,Yy,w,h=bx; r=(bx,cv2.merge([255-al[Yy:Yy+h,X:X+w]]*3),(a[Yy:Yy+h,X:X+w,:3].astype('u2')*al[Yy:Yy+h,X:X+w,None]//255).astype('u1'),cv2.merge([255-(sh[Yy:Yy+h,X:X+w]*.55).astype('u1')]*3)); TC[key]=r; return r
def frame(s,i,g):
    n=D[s]; J=JS.setdefault(s,json.load(open(f'fr/{s}.json'))); im=cv2.imread(f'fr/{s}_{i:03d}.jpg')[...,::-1]; im=cv2.multiply(im,(GAIN[s],)*3+(0,)) if s in GAIN else im; u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),2),-.45,0)
    pt=parts(J,i); u=cv2.add(u,pt)
    q=cv2.resize(u,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(q,(185,185,185,0)); gl=cv2.addWeighted(cv2.GaussianBlur(hi,(0,0),5),.8,cv2.GaussianBlur(hi,(0,0),30),1.5,0); gl=cv2.multiply(gl,(1.,.72,.45,0)); st=cv2.multiply(cv2.GaussianBlur(hi,(0,0),40,sigmaY=.8),(.55,.75,1.,0))
    gl=cv2.addWeighted(gl,.75,st,.5,0)
    if J['log'][i]['l']:
        lx,ly,lz=J['log'][i]['l'][0]; gl=cv2.addWeighted(gl,1,cv2.multiply(rays(q,lx,ly,1),(1.,.66,.38,0)),.42 if s not in('s13',) else .55,0)
    u=cv2.add(cv2.multiply(u,(.96,.96,.96,0)),cv2.resize(gl,(W,H)))
    if s=='s13':
        k=i-10; r_,g_,b_=cv2.split(u); dd=cv2.subtract(cv2.subtract(r_,(60,0,0,0)),g_); g_=cv2.addWeighted(g_,1,dd,.42,0); u=cv2.merge([r_,g_,b_])
        if k>=0: fl=np.exp(-k/3.2)*1.1; u=cv2.addWeighted(u,1,np.full_like(u,(255,226,176)),min(1,fl),0); A=26*np.exp(-max(0,k-12)/11) if k>12 else 5*np.exp(-k/6); M=np.float32([[1.06,0,-.03*W+A*np.sin(k*2.3)],[0,1.06,-.03*H+A*np.cos(k*2.9)]]); u=cv2.warpAffine(u,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if s=='s14' and i<9: u=cv2.addWeighted(u,i/9.,np.zeros_like(u),0,0)
    u=cv2.LUT(cv2.merge([u[...,0],u[...,1],u[...,2]]),LUT); u=cv2.multiply(u,vg,scale=1/255.); u=cv2.addWeighted(u,1,gr[g%7],.40,-51)
    if s in CROP:
        z0,z1,cx,cy=CROP[s]; z=z0+(z1-z0)*i/n; u=cv2.warpAffine(u,np.float32([[z,0,W/2-cx*W*z],[0,z,H/2-cy*H*z]]),(W,H),flags=cv2.INTER_CUBIC)
    t=text(s,i)
    if t: (X,Yy,w,h),ia,c,sh=t; R=u[Yy:Yy+h,X:X+w]; R=cv2.multiply(R,sh,scale=1/255.); u=u.copy(); u[Yy:Yy+h,X:X+w]=cv2.add(cv2.multiply(R,ia,scale=1/255.),c)
    return u
GAIN=dict(s08=.80,s11=.88,s18=1.06); JS={}; CROP=dict(s04=(1.30,1.42,.53,.42))
if __name__=='__main__':
    if len(sys.argv)>1:
        for a in sys.argv[1:]: s,i=a.split(':'); cv2.imwrite(f'/tmp/f_{s}_{i}.jpg',frame(s,int(i),int(i))[...,::-1])
        sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FP} -i - -c:v libx264 -crf 20 -maxrate 9M -bufsize 18M -preset medium -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE); g=0
    for s,n in D.items():
        for i in range(n): p.stdin.write(np.ascontiguousarray(frame(s,i,g)).tobytes()); g+=1
    p.stdin.close(); p.wait(); print('frames',g,g/FP)
