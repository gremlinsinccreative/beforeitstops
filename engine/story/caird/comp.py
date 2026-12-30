"""Finishing for BIS #13: upscale, grade, lantern glow, 2D particles (spray / snow / dust), vignette, grain, text, miles counter.
python3 comp.py t s01:10,s05:40   -> c.jpg contact sheet;  python3 comp.py v -> v.mp4"""
import cv2,numpy as np,json,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';F=lambda s:ImageFont.truetype(AN,int(s))
SH=[('s01',72),('s02',72),('s03',60),('s04',72),('s05',72),('s06',72),('s07',72),('s08',72),('s09',60),('s10',48),('s11',72),('s12',72),('s13',72),('s14',72)]
Y=(255,190,40);WH=(255,255,255)
TX={'s01':[(0,72,[('800 MILES OF ANTARCTIC SEA.',96,WH),('ONE 22-FOOT BOAT.',132,Y)])],
's02':[(0,72,[('22 MEN STAYED BEHIND.',108,WH),('ON ELEPHANT ISLAND.',112,Y)])],
's03':[(0,60,[('SHACKLETON TOOK 5 MEN',104,WH),('TO FETCH HELP.',130,Y)])],
's04':[(0,72,[('16 DAYS OF STORMS.',124,WH)])],
's05':[(0,72,[('THE SUN SHOWED 4 TIMES.',104,WH),('ONE MISS = OPEN OCEAN.',104,Y)])],
's06':[(0,72,[('DAY 14: LAND.',140,WH),('THEY FOUND IT.',120,Y)])],
's07':[(0,72,[('WRONG SIDE OF THE ISLAND.',100,WH),('HELP: ACROSS THE MOUNTAINS.',94,Y)])],
's08':[(0,72,[('NO MAP. NEVER CROSSED.',108,WH),('3 MEN WALKED.',132,Y)])],
's09':[(0,60,[('HIGH IN THE MOUNTAINS.',108,WH),('THEY HAD TO GET DOWN.',108,Y)])],
's10':[(0,48,[('SO THEY SAT DOWN...',124,WH)])],
's11':[(0,72,[('AND SLID.',190,Y),('DOWN IN 2-3 MINUTES.',100,WH)])],
's12':[(0,72,[('7 A.M.: A WHISTLE.',124,WH),('36 HOURS. THEY MADE IT.',108,Y)])],
's13':[(0,72,[('ALL 22 WERE SAVED.',130,Y),('EVERY SINGLE ONE.',108,WH)])],
's14':[(0,72,[('THE BOAT STILL EXISTS.',112,WH),('DULWICH COLLEGE, LONDON.',100,Y)])]}
MILES={'s01':(800,770),'s03':(740,700),'s04':(650,520),'s05':(470,330),'s06':(120,0)}
PART={'s01':'spray','s03':'spray','s04':'spray','s05':'spray','s06':'spray','s02':'snow','s13':'snow','s07':'snow','s08':'snow','s09':'snow','s10':'snow','s11':'snowfast','s12':'snowlite','s14':'dust'}
def ease(x):x=min(max(x,0),1);return x*x*(3-2*x)
def txt(d,x,y,t,s,c,a=1,sw=9):
    while F(s).getbbox(t,stroke_width=sw)[2]>930: s*=.97
    f=F(s);d.text((x,y),t,font=f,fill=c+(int(255*a),),anchor='mm',stroke_width=sw,stroke_fill=(4,8,18,int(235*a)))
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.36*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.36)/.42,0,1)**2;vg8=cv2.merge([(vg*255).astype('u1')]*3)
rng=np.random.default_rng(3);gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(6)]
hq,hp=H//4,W//4;gy,gx=np.mgrid[0:hq,0:hp].astype('f4')
PP=rng.uniform(0,1,(420,4))
t_=np.arange(256)/255.
LUT=np.stack([np.clip((t_*1.06-.012+.05*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.04-.008+.03*np.sin(t_*math.pi)*t_)*255,0,255),np.clip((t_*1.0+.02*(1-t_)*t_*2)*255,0,255)],1).astype('u1')   # BGR order: b,g,r
def lut(u):
    b,g,r=cv2.split(u);return cv2.merge([cv2.LUT(b,LUT[:,0]),cv2.LUT(g,LUT[:,1]),cv2.LUT(r,LUT[:,2])])
def particles(kind,g,i):
    ov=np.zeros((H//2,W//2,3),'u1')
    if kind=='dust':
        for a,b,c,d_ in PP[:90]:
            x=((a+g*.0009*(.3+c))%1)*W/2;y=((b+.01*math.sin(g*.04+d_*6)+g*.0004)%1)*H/2;v=int(30+50*c);cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.6+1.6*c*c)),(int(v*.7),int(v*.85),v),-1,cv2.LINE_AA,3)
        return ov
    n={'spray':170,'snow':300,'snowfast':380,'snowlite':120}[kind]
    for a,b,c,d_ in PP[:n]:
        z=.3+c*1.7   # near = big/fast
        if kind=='spray': vx,vy,L=-9*z,4.5*z,2.6
        elif kind=='snowfast': vx,vy,L=1.5*z,-11*z,2.2
        else: vx,vy,L=1.2*z+.8*math.sin(g*.05+d_*9),2.2*z,1.0
        x=(a*W/2+g*vx)%(W/2+40)-20;y=(b*H/2+g*vy)%(H/2+40)-20;x2=x-vx*L*.5;y2=y-vy*L*.5
        v=int((35+70*c)*(.6 if kind=='snowlite' else 1));w=max(1,int(1+2.2*c*c))
        cv2.line(ov,(int(x*8),int(y*8)),(int(x2*8),int(y2*8)),(v,int(v*.97),int(v*.92)),w,cv2.LINE_AA,3)
    return cv2.GaussianBlur(ov,(0,0),.9)
JS={};GAIN={'s12':.80}
def frame(n,i,g):
    J=JS.setdefault(n,json.load(open(f'fr/{n}.json')));im=cv2.imread(f'fr/{n}_{i:03d}.jpg');u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    if n in GAIN: u=cv2.multiply(u,(GAIN[n],)*3+(0,))
    u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),2.2),-.45,0);u=lut(u)
    q=cv2.resize(u,(hp,hq),interpolation=cv2.INTER_AREA);th=190 if n=='s12' else 140;hi=cv2.subtract(q,(th,th,th,0));bl=cv2.add(cv2.GaussianBlur(hi,(0,0),4),cv2.GaussianBlur(hi,(0,0),18)).astype('f4')
    tx,ty,tz,pw=J['t'][i]
    if tz>0 and pw>0 and -.1<tx<1.1 and -.1<ty<1.1:
        cx,cy=tx*hp,(1-ty)*hq;sc=min(2.5,6/max(tz,1.5));r=np.hypot(gx-cx,gy-cy);fl=.93+.07*math.sin(g*2.3);Rr=60*sc
        k=(np.exp(-(r/Rr)**2*3)*55+np.exp(-r/(Rr*.32))*80+np.exp(-(r/(Rr*.09))**2)*70)*fl;bl+=k[...,None]*np.array([.10,.46,1.],'f4')
    u=cv2.add(u,cv2.resize(np.clip(bl,0,255).astype('u1'),(W,H),interpolation=cv2.INTER_LINEAR))
    u=cv2.add(u,cv2.resize(particles(PART[n],g,i),(W,H)))
    u=cv2.multiply(u,vg8,scale=1/255.);u=np.clip(u.astype('i2')+(gr[g%6]*2.6)[...,None].astype('i2'),0,255).astype('u1')
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    y=270
    for a,b,LL in TX[n]:
        if a<=i<b:
            k=1. if (n=='s01' and i<3) else ease((i-a+1)/5);y=270
            for q_ in LL:
                if q_: txt(d,W/2,y,q_[0],q_[1]*(1+.08*(1-k)),q_[2],min(1,k*1.5));y+=int(q_[1]*1.18)
    if n in MILES:
        a,b=MILES[n];N=dict(SH)[n];v=int(round(a+(b-a)*i/(N-1)))
        txt(d,W/2,y+10,f'{v} MILES TO GO',64,WH,.95,6)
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
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE);g=0
    for n,N in SH:
        for i in range(N): p.stdin.write(frame(n,i,g).tobytes());g+=1
    p.stdin.close();p.wait();print('frames',g)
