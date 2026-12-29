"""Finish BIS #11: upscale, grade, lantern glow, particles, text, miles counter -> v.mp4 (silent). python3 comp.py t s01:0,s02:30 for a contact sheet."""
import cv2,numpy as np,json,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';FT={}
def F(s):
    s=int(s)
    if s not in FT: FT[s]=ImageFont.truetype(AN,s)
    return FT[s]
SH=[('s01',72),('s02',60),('s03',72),('s04',64),('s05',72),('s06',48),('s07',72),('s08',72),('s09',60),('s10',72),('s11',60),('s12',72),('s13',84),('s14',72)]
Y=(255,190,40);WH=(255,255,255);RD=(255,92,70)
TX={'s01':[(0,72,[('TITANIC IS SINKING.',124,WH),("HE'S 58 MILES AWAY.",118,Y)])],
's02':[(0,60,[('CAPTAIN ARTHUR ROSTRON',104,WH),('TURNS HIS SHIP AROUND.',104,Y)])],
's03':[(0,72,[('HE NEEDS MORE SPEED',110,WH),('THAN SHE WAS BUILT FOR.',100,Y)])],
's04':[(0,64,[('SO HE CUTS',130,WH),('THE HEATING.',150,Y)])],
's05':[(0,72,[('EXTRA STOKERS',124,WH),('SHOVEL MORE COAL.',118,Y)])],
's06':[(0,48,[('THE STEAM GOES',118,WH),('TO THE ENGINES.',124,Y)])],
's07':[(0,72,[('PAST HER LIMIT:',118,WH),('17 KNOTS.',190,Y)])],
's08':[(0,72,[('IN THE DARK OF NIGHT:',112,WH),('ICEBERGS EVERYWHERE.',110,Y)])],
's09':[(0,60,[('HE STEERS AROUND',118,WH),('THEM, AGAIN AND AGAIN.',104,Y)])],
's10':[(0,72,[('STILL HOURS AWAY...',118,WH),('TITANIC GOES DOWN.',118,RD)])],
's11':[(0,60,[("HE DOESN'T",130,WH),('SLOW DOWN.',170,Y)])],
's12':[(0,72,[('4 A.M.',150,WH),('LIFEBOATS. PEOPLE ALIVE.',104,Y)])],
's13':[(0,84,[('705 SURVIVORS',150,Y),('REACH NEW YORK.',124,WH)])],
's14':[(0,38,[('HER WRECK STILL LIES',112,WH),('IN THE ATLANTIC.',124,Y)]),(38,72,[('WOULD YOU HAVE',118,WH),('RISKED THE ICE?',140,Y)])]}
# miles-to-go counter: 58 at the turn (s02) down to 0 on arrival (s12); illustrative progress
MI={'s02':(58,58),'s03':(58,55),'s07':(55,47),'s08':(47,44),'s09':(44,40),'s10':(40,27),'s11':(27,14),'s12':(3,0)}
PART={'s04':'ember','s05':'ember','s06':'ember','s14':'snow_sea','s12':'mist','s13':'mist'}
def ease(x):x=min(max(x,0),1);return x*x*(3-2*x)
def txt(d,x,y,t,s,c,a=1,sw=9):
    d.text((x,y),t,font=F(s),fill=c+(int(255*a),),anchor='mm',stroke_width=sw,stroke_fill=(4,8,18,int(235*a)))
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.40*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.36)/.42,0,1)**2;vg8=cv2.merge([(vg*255).astype('u1')]*3)
# darken behind text for legibility
tg=(255*(1-.30*np.clip(1-(yy-120)/520,0,1)*(yy<640))).astype('u1');tg8=cv2.merge([tg]*3)
rng=np.random.default_rng(3);gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(6)]
hq,hp=H//4,W//4;gy,gx=np.mgrid[0:hq,0:hp].astype('f4')
dust=rng.uniform(0,1,(140,6));emb=[]
GAIN={'s03':1.55,'s07':1.35,'s11':1.45,'s14':1.25,'s09':1.2,'s08':1.15}
def frame(n,i,g):
    J=JS[n];im=cv2.imread(f'fr/{n}_{i:03d}.jpg');u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    if n in GAIN: u=cv2.convertScaleAbs(u,alpha=GAIN[n])
    if n in ('s04','s05','s06'):   # burnt furnace mouths -> fire colours
        f=u.astype('f4');lum=f.mean(2,keepdims=True);m=np.clip((lum-150)/90,0,1)
        f=f*(1-m)+m*np.array([30,120,250],'f4')*(.75+.25*lum/255);u=np.clip(f,0,255).astype('u1')
    u=cv2.addWeighted(u,1.45,cv2.GaussianBlur(u,(0,0),2.2),-.45,0);u=cv2.LUT(u,LUT)
    tx,ty,tz,pw=J['t'][i];cx,cy=tx*hp,(1-ty)*hq;sc=1/max(tz,.8)
    q=cv2.resize(u,(hp,hq),interpolation=cv2.INTER_AREA);hi=cv2.subtract(q,(200,200,200,0));bl=cv2.addWeighted(cv2.GaussianBlur(hi,(0,0),4),.6,cv2.GaussianBlur(hi,(0,0),18),.9,0).astype('f4')
    if tz>0 and pw>.01 and -.2<tx<1.2:
        r=np.hypot(gx-cx,gy-cy);fl=pw*(.93+.07*math.sin(g*2.3));R=70*sc*6
        k=(np.exp(-(r/R)**2*3)*40+np.exp(-r/(R*.25))*80+np.exp(-(r/(R*.06))**2)*90)*fl;bl+=k[...,None]*np.array([.10,.46,1.],'f4')
    u=cv2.add(u,cv2.resize(np.clip(bl,0,255).astype('u1'),(W,H),interpolation=cv2.INTER_LINEAR))
    ov=np.zeros((H//2,W//2,3),'u1');pk=PART.get(n,'ice')
    if pk=='ember':
        for _ in range(rng.poisson(2.2)): emb.append([rng.uniform(0,W/2),H/2*rng.uniform(.55,.8),rng.normal(.3,1.2),-rng.uniform(2,5),rng.uniform(14,34),0,rng.uniform(.8,2)])
    for e in emb:
        x0,y0=e[0],e[1];e[0]+=e[2]*.6+math.sin(e[5]*.5+e[4])*1.3;e[1]+=e[3]*.6;e[5]+=1;a=max(0,1-e[5]/e[4]);cv2.line(ov,(int(x0),int(y0)),(int(e[0]),int(e[1])),(int(40*a),int(150*a),int(255*a)),max(1,int(e[6])),cv2.LINE_AA)
    emb[:]=[e for e in emb if e[5]<e[4]]
    for a,b,c,d_,e,f_ in dust:
        if pk=='snow_sea': x=((a+.002*math.sin(g*.03+e*6))%1)*W/2;y=((b+g*.0011*(.3+d_))%1)*H/2;v=int(40+70*c);col=(int(v*.85),v,int(v*.8))
        elif pk=='ember': x=((a+g*.001*(.4+c))%1)*W/2;y=((b-g*.0015*d_)%1)*H/2;v=int(30+50*c);col=(int(v*.4),int(v*.7),v)
        else: x=((a-g*.0018*(.4+c))%1)*W/2;y=((b+.01*math.sin(g*.05+e*6)+g*.0009*d_)%1)*H/2;v=int(28+55*c*(.6+.4*math.sin(g*.13+e*9)));col=(v,int(v*.92),int(v*.85))
        cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.6+1.6*c*c)),col,-1,cv2.LINE_AA,3)
    ov=cv2.GaussianBlur(ov,(0,0),.9);u=cv2.add(u,cv2.resize(ov,(W,H)));u=cv2.multiply(u,vg8,scale=1/255.);u=cv2.multiply(u,tg8,scale=1/255.)
    u=np.clip(u.astype('i2')+(gr[g%6]*2.6)[...,None].astype('i2'),0,255).astype('u1')
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    for a,b,LL in TX[n]:
        if a<=i<b:
            k=ease((i-a+1)/5) if not (n=='s01' and a==0) else 1;y=255
            for q_ in LL:
                txt(d,W/2,y+q_[1]*.1,q_[0],q_[1]*(1+.10*(1-k)),q_[2],min(1,k*1.5));y+=int(q_[1]*1.18)
    if n in MI:
        a,b=MI[n];N=dict(SH)[n];v=a+(b-a)*ease(i/(N-1));m=int(round(v));pul=.5+.5*math.sin(g*.5)
        y=1690;txt(d,W/2,y,f'{m}',120,Y,1,8);txt(d,W/2,y+92,'MILES TO GO',46,WH,.92,5)
    a=np.asarray(L);bb=L.getbbox()
    if bb:
        x0,y0,x1,y1=bb;A=a[y0:y1,x0:x1,3:].astype('f4')/255;u[y0:y1,x0:x1]=(u[y0:y1,x0:x1]*(1-A)+a[y0:y1,x0:x1,2::-1]*A).astype('u1')
    return u
t_=np.arange(256)/255.;LUT=np.clip((1.12*t_**1.05+.10*np.sin(t_*math.pi)*t_)*255,0,255).astype('u1')
JS={}
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='t':
        O=[]
        for a in sys.argv[2].split(','):
            n,i=a.split(':');JS[n]=json.load(open(f'fr/{n}.json'));emb.clear()
            O.append(cv2.resize(frame(n,int(i),int(i)),(360,640),interpolation=cv2.INTER_AREA))
        while len(O)%5: O.append(np.zeros_like(O[0]))
        cv2.imwrite('cs.jpg',np.vstack([np.hstack(O[i:i+5]) for i in range(0,len(O),5)]));sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p v.mp4'.split(),stdin=subprocess.PIPE);g=0
    for n,N in SH:
        JS[n]=json.load(open(f'fr/{n}.json'));emb.clear()
        for i in range(N): p.stdin.write(frame(n,i,g).tobytes());g+=1
    p.stdin.close();p.wait();print('frames',g)
