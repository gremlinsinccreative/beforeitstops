"""Finishing for BIS #16 (Petrov 1983): upscale, grade, lantern glow, detection brackets / sun glints, dust, vignette, grain, text.
python3 comp.py t p01:0,p05:20 [out.jpg] -> contact sheet;  python3 comp.py v -> v.mp4"""
import cv2,numpy as np,json,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';F=lambda s:ImageFont.truetype(AN,int(s))
SH=[('p01',60),('p02',52),('p03',52),('p04',52),('p05',52),('p06',52),('p07',52),('p08',60),('p09',52),('p10',44)]
Y=(255,190,40);WH=(255,255,255)
TX={'p01':[(0,60,[('1983. THE SCREEN SAYS:',112,WH),('5 US MISSILES INCOMING.',112,Y)])],
'p02':[(0,52,[('SOVIET SATELLITES REPORT',100,WH),('5 LAUNCHES FROM THE US.',108,Y)])],
'p03':[(0,52,[('HIS JOB:',130,WH),('PASS IT UP THE LINE.',124,Y)])],
'p04':[(0,52,[('PASS IT ON,',130,WH),('AND THEY MAY STRIKE BACK.',104,Y)])],
'p05':[(0,52,[('HE HAD',130,WH),('MINUTES.',190,Y)])],
'p06':[(0,52,[('A REAL FIRST STRIKE:',112,WH),('HUGE. NOT 5.',150,Y)])],
'p07':[(0,52,[('HE CALLED IT:',130,WH),('FALSE ALARM.',160,Y)])],
'p08':[(0,60,[("THE 5 'MISSILES':",120,WH),('SUNLIGHT ON CLOUDS.',124,Y)])],
'p09':[(0,26,[('HIS REWARD:',130,WH),('A REPRIMAND.',150,Y)]),(26,52,[('30 YEARS LATER:',124,WH),('A PEACE PRIZE.',150,Y)])],
'p10':[(0,44,[('WOULD YOU HAVE',130,WH),('PASSED IT ON?',150,Y)])]}
PART={k:'dust' for k,_ in SH};PART['p02']=PART['p08']='none'
def ease(x):x=min(max(x,0),1);return x*x*(3-2*x)
def txt(d,x,y,t,s,c,a=1,sw=9):
    while F(s).getbbox(t,stroke_width=sw)[2]>960: s*=.97
    f=F(s);d.text((x,y),t,font=f,fill=c+(int(255*a),),anchor='mm',stroke_width=sw,stroke_fill=(4,8,18,int(235*a)))
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.38*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.34)/.42,0,1)**2;vg8=cv2.merge([(vg*255).astype('u1')]*3)
rng=np.random.default_rng(16);gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(6)]
hq,hp=H//4,W//4;gy,gx=np.mgrid[0:hq,0:hp].astype('f4')
PP=rng.uniform(0,1,(420,4))
t_=np.arange(256)/255.
LUT=np.stack([np.clip((t_*1.02+.04*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.02+.02*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.0+.03*(1-t_)*t_*2)*255,0,255)],1).astype('u1')
def lut(u):
    b,g,r=cv2.split(u);return cv2.merge([cv2.LUT(b,LUT[:,0]),cv2.LUT(g,LUT[:,1]),cv2.LUT(r,LUT[:,2])])
def particles(kind,g):
    ov=np.zeros((H//2,W//2,3),'u1')
    if kind=='dust':
        for a,b,c,d_ in PP[:80]:
            x=((a+g*.0007*(.3+c))%1)*W/2;y=((b+.01*math.sin(g*.04+d_*6)+g*.0002)%1)*H/2;v=int(22+40*c)
            cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.6+1.6*c*c)),(v,int(v*.9),int(v*.8)),-1,cv2.LINE_AA,3)
    return ov
JS={}
RO=np.clip(np.where(t_*255>170,170+(t_*255-170)*.5,t_*255),0,255).astype('u1')
def frame(n,i,g):
    J=JS.setdefault(n,json.load(open(f'fr/{n}.json')));im=cv2.imread(f'fr/{n}_{i:03d}.jpg');u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    if n=='p03':
        z=1+.16*ease(i/52);cx,cy=W*.5,H*.58;M_=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]]);u=cv2.warpAffine(u,M_,(W,H),flags=cv2.INTER_LINEAR)
        J=dict(J);tx,ty,tz,pw=J['t'][i];J['t']=list(J['t']);J['t'][i]=[(tx*W*z+cx*(1-z))/W,1-((1-ty)*H*z+cy*(1-z))/H,tz,pw];JS['_p03']=J
    u=cv2.LUT(u,RO)
    u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),2.2),-.45,0);u=lut(u)
    q=cv2.resize(u,(hp,hq),interpolation=cv2.INTER_AREA);th=140;hi=cv2.subtract(q,(th,th,th,0));bl=cv2.add(cv2.GaussianBlur(hi,(0,0),4),cv2.GaussianBlur(hi,(0,0),18)).astype('f4')
    if n=='p03':J=JS['_p03']
    tx,ty,tz,pw=J['t'][i]
    if tz>0 and -.1<tx<1.1 and -.1<ty<1.1:
        cx,cy=tx*hp,(1-ty)*hq;sc=min(2.2,max(.35,3.0/max(tz,1.0)));r=np.hypot(gx-cx,gy-cy);fl=.93+.07*math.sin(g*2.3)
        if n in('p04','p05'):fl*=.7+.5*(.5+.5*math.sin(i/24*2*math.pi*1.6))
        Rr=60*sc;k=(np.exp(-(r/Rr)**2*3)*40+np.exp(-r/(Rr*.32))*50+np.exp(-(r/(Rr*.09))**2)*45)*fl;bl+=k[...,None]*np.array([.06,.42,1.],'f4')*1.4
    if J.get('g') and n=='p08':
        for gx_,gy_,gz_ in J['g'][i]:
            if gz_>0:
                cx,cy=gx_*hp,(1-gy_)*hq;r=np.hypot(gx-cx,gy-cy);tw=.8+.2*math.sin(g*.9+gx_*40)
                k=(np.exp(-(r/5)**2)*200+np.exp(-r/10)*60)*tw;bl+=k[...,None]*np.array([.75,.9,1.],'f4')
                bl[int(max(0,min(hq-1,cy))),:,:]+=0
                ln=np.exp(-((gy-cy)/.9)**2)*np.exp(-np.abs(gx-cx)/28)*70*tw;bl+=ln[...,None]*np.array([.8,.9,1.],'f4')
    u=cv2.add(u,cv2.resize(np.clip(bl,0,255).astype('u1'),(W,H),interpolation=cv2.INTER_LINEAR))
    if PART[n]!='none':u=cv2.add(u,cv2.resize(particles(PART[n],g),(W,H)))
    u=cv2.multiply(u,vg8,scale=1/255.);u=np.clip(u.astype('i2')+(gr[g%6]*2.6)[...,None].astype('i2'),0,255).astype('u1')
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    if n=='p02' and J.get('g'):
        for j,(gx_,gy_,gz_) in enumerate(J['g'][i]):
            if gz_>0 and i>=4+3*j:
                x,y=gx_*W,(1-gy_)*H;s_=44;a=min(1,(i-4-3*j)/3);c=(255,255,255,int(230*a))
                for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    d.line([(x+dx*s_,y+dy*s_),(x+dx*s_*.45,y+dy*s_)],fill=c,width=5);d.line([(x+dx*s_,y+dy*s_),(x+dx*s_,y+dy*s_*.45)],fill=c,width=5)
    for a,b,LL in TX[n]:
        if a<=i<b:
            k=1. if (n=='p01' and i<6) else ease((i-a+1)/5);y={'p04':1400}.get(n,260)
            for j,q_ in enumerate(LL):
                txt(d,W/2,y,q_[0],q_[1]*(1+.08*(1-k)),q_[2],min(1,k*1.5))
                if j+1<len(LL):y+=int((q_[1]+LL[j+1][1])/2*1.1)
    a=np.asarray(L);bb=L.getbbox()
    if bb:
        x0,y0,x1,y1=bb;A=a[y0:y1,x0:x1,3:].astype('f4')/255;u[y0:y1,x0:x1]=(u[y0:y1,x0:x1]*(1-A)+a[y0:y1,x0:x1,2::-1]*A).astype('u1')
    return u
if __name__=='__main__':
    if sys.argv[1]=='t':
        O=[];T0={};g=0
        for n,N in SH:T0[n]=g;g+=N
        for a in sys.argv[2].split(','):
            n,i=a.split(':');O.append(cv2.resize(frame(n,int(i),T0[n]+int(i)),(360,640),interpolation=cv2.INTER_AREA))
        rows=[np.hstack(O[k:k+6]+[np.zeros_like(O[0])]*(6-len(O[k:k+6]))) for k in range(0,len(O),6)];cv2.imwrite(sys.argv[3] if len(sys.argv)>3 else 'c.jpg',np.vstack(rows));sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE);g=0
    for n,N in SH:
        for i in range(N): p.stdin.write(frame(n,i,g).tobytes());g+=1
    p.stdin.close();p.wait();print('frames',g)
