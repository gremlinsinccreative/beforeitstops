"""Finishing for BIS #15 (well puzzle): upscale, grade, lantern glow (pulses in w05), particles, vignette, grain, text, day counter.
python3 comp.py t w01:0,w05:20 [out.jpg] -> contact sheet;  python3 comp.py v -> v.mp4"""
import cv2,numpy as np,json,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';F=lambda s:ImageFont.truetype(AN,int(s))
SH=[('w01',60),('w02',60),('w03',48),('w04',48),('w05',48),('w06',72),('w07',72),('w08',60),('w09',72),('w10',48),('w11',60)]
Y=(255,190,40);WH=(255,255,255)
TX={'w01':[(0,60,[('10 METERS DEEP.',150,WH),('HE CLIMBS 3 A DAY.',118,Y)])],
'w02':[(0,60,[('EVERY NIGHT',150,WH),('HE SLIPS BACK 2.',124,Y)])],
'w03':[(0,48,[('ON WHICH DAY',140,WH),('IS HE OUT?',150,Y)])],
'w04':[(0,48,[('THE OBVIOUS ANSWER:',108,WH),('DAY 10.',170,Y)])],
'w05':[(0,48,[('PAUSE AND TRY.',150,Y)])],
'w06':[],'w07':[],
'w08':[(0,60,[('AFTER NIGHT 7:',120,WH),('7 METERS UP. 3 TO GO.',104,Y)])],
'w09':[(0,40,[('DAY 8:',150,WH),('HE CLIMBS 3.',130,Y)]),(40,72,[('7 + 3 = 10.',130,WH),("HE'S OUT.",170,Y)])],
'w10':[(0,48,[('NOT DAY 10.',150,WH),('OUT BEFORE THE NIGHT SLIP.',96,Y)])],
'w11':[(0,60,[('DAY 8.',190,Y),('DID YOU GET IT?',124,WH)])]}
CYC={'w06':(1,4),'w07':(5,3)}
PART={'w01':'dust','w02':'dust','w03':'drip','w04':'drip','w05':'drip','w06':'dust','w07':'dust','w08':'dust','w09':'dust','w10':'pollen','w11':'pollen'}
GAIN={'w05':1.15,'w04':1.05}
def ease(x):x=min(max(x,0),1);return x*x*(3-2*x)
def txt(d,x,y,t,s,c,a=1,sw=9):
    while F(s).getbbox(t,stroke_width=sw)[2]>930: s*=.97
    f=F(s);d.text((x,y),t,font=f,fill=c+(int(255*a),),anchor='mm',stroke_width=sw,stroke_fill=(4,8,18,int(235*a)))
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.36*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.36)/.42,0,1)**2;vg8=cv2.merge([(vg*255).astype('u1')]*3)
rng=np.random.default_rng(3);gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(6)]
hq,hp=H//4,W//4;gy,gx=np.mgrid[0:hq,0:hp].astype('f4')
PP=rng.uniform(0,1,(420,4))
t_=np.arange(256)/255.
LUT=np.stack([np.clip((t_*1.06-.012+.05*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.04-.008+.03*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.0+.02*(1-t_)*t_*2)*255,0,255)],1).astype('u1')
def lut(u):
    b,g,r=cv2.split(u);return cv2.merge([cv2.LUT(b,LUT[:,0]),cv2.LUT(g,LUT[:,1]),cv2.LUT(r,LUT[:,2])])
def particles(kind,g,i):
    ov=np.zeros((H//2,W//2,3),'u1')
    if kind in('dust','pollen'):
        n=90 if kind=='dust' else 60
        for a,b,c,d_ in PP[:n]:
            x=((a+g*.0009*(.3+c))%1)*W/2;y=((b+.01*math.sin(g*.04+d_*6)-g*.0003)%1)*H/2;v=int(30+50*c)
            col=(int(v*.7),int(v*.85),v) if kind=='dust' else (int(v*.45),int(v*.75),v)
            cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.6+1.6*c*c)),col,-1,cv2.LINE_AA,3)
        return ov
    # drips: a few bright falling streaks
    for a,b,c,d_ in PP[:9]:
        z=.4+c*1.6;vy=16*z;x=a*W/2;y=(b*H/2+g*vy)%(H/2+120)-60;v=int(25+45*c)
        cv2.line(ov,(int(x*8),int(y*8)),(int(x*8),int((y-vy*.9)*8)),(v,int(v*.95),int(v*.85)),max(1,int(1+1.5*c)),cv2.LINE_AA,3)
    for a,b,c,d_ in PP[100:160]:
        x=((a+g*.0006*(.3+c))%1)*W/2;y=((b+.008*math.sin(g*.04+d_*6))%1)*H/2;v=int(25+40*c);cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.5+1.2*c*c)),(int(v*.6),int(v*.8),v),-1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(ov,(0,0),.8)
JS={}
RO=np.clip(np.where(t_*255>150,150+(t_*255-150)*.5,t_*255),0,255).astype('u1')
ROLL={'w01','w03','w04','w06','w07','w11'}
def frame(n,i,g):
    J=JS.setdefault(n,json.load(open(f'fr/{n}.json')));im=cv2.imread(f'fr/{n}_{i:03d}.jpg');u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    if n in GAIN: u=cv2.multiply(u,(GAIN[n],)*3+(0,))
    if n in ROLL: u=cv2.LUT(u,RO)
    fl={'w09':ease((i-36)/14)*.4,'w10':.35,'w11':.35}.get(n,0)
    if fl: u=np.clip(u.astype('f4')*(1+fl)*np.array([1-.25*fl,1,1+.35*fl],'f4')+np.array([0,6,14],'f4')*fl,0,255).astype('u1')
    u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),2.2),-.45,0);u=lut(u)
    q=cv2.resize(u,(hp,hq),interpolation=cv2.INTER_AREA);th=150;hi=cv2.subtract(q,(th,th,th,0));bl=cv2.add(cv2.GaussianBlur(hi,(0,0),4),cv2.GaussianBlur(hi,(0,0),18)).astype('f4')
    tx,ty,tz,pw=J['t'][i]
    if tz>0 and -.1<tx<1.1 and -.1<ty<1.1:
        cx,cy=tx*hp,(1-ty)*hq;sc=min(2.2,max(.35,3.5/max(tz,1.2)));r=np.hypot(gx-cx,gy-cy);fl=.93+.07*math.sin(g*2.3)
        if n=='w05':fl*=.75+.5*(.5+.5*math.sin(i/24*2*math.pi*1.6))
        Rr=60*sc;k=(np.exp(-(r/Rr)**2*3)*45+np.exp(-r/(Rr*.32))*60+np.exp(-(r/(Rr*.09))**2)*55)*fl;bl+=k[...,None]*np.array([.06,.42,1.],'f4')*1.5
    u=cv2.add(u,cv2.resize(np.clip(bl,0,255).astype('u1'),(W,H),interpolation=cv2.INTER_LINEAR))
    u=cv2.add(u,cv2.resize(particles(PART[n],g,i),(W,H)))
    u=cv2.multiply(u,vg8,scale=1/255.);u=np.clip(u.astype('i2')+(gr[g%6]*2.6)[...,None].astype('i2'),0,255).astype('u1')
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    for a,b,LL in TX[n]:
        if a<=i<b:
            k=1. if (n=='w01' and i<3) else ease((i-a+1)/5);y=270
            for j,q_ in enumerate(LL):
                txt(d,W/2,y,q_[0],q_[1]*(1+.08*(1-k)),q_[2],min(1,k*1.5))
                if j+1<len(LL):y+=int((q_[1]+LL[j+1][1])/2*1.1)
    if n in CYC:
        n0,days=CYC[n];N=dict(SH)[n];dd=min(days-1,int(days*i/N));day=n0+dd;fr=days*i/N-dd
        k=ease(fr*6);txt(d,W/2,300,f'DAY {day}',200*(1+.12*(1-k)),WH if day<7 else Y,1,10)
        txt(d,W/2,470,'+3 BY DAY, -2 BY NIGHT',62,WH,.9,6)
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
