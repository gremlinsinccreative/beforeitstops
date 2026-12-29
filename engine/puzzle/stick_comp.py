import cv2,numpy as np,json,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf';F=lambda s:ImageFont.truetype(AN,int(s))
SH=[('A',60),('B',84),('C',84),('D',96),('E',48),('S1',54),('S2',36),('S3',72),('S4',36),('S5',60),('G',84)]
Y=(255,190,40);WH=(255,255,255);RD=(255,92,70)
TX={'A':[(0,60,[('4 PEOPLE. 1 TORCH.',118,WH),('IT DIES IN 17 MINUTES.',104,Y)])],
'B':[(4,84,[('MINUTES EACH ONE',104,WH),('NEEDS TO CROSS:',104,WH)])],
'C':[(0,42,[('ONLY 2 AT A TIME,',112,WH),('AT THE SLOWER PACE.',104,Y)]),(42,84,[('SOMEONE MUST BRING',104,WH),('THE TORCH BACK.',118,Y)])],
'D':[(0,50,[('THE OBVIOUS WAY',112,WH),('TAKES 19 MINUTES.',116,Y)]),(60,96,[('TOO LATE.',170,RD)])],
'E':[(6,48,[('CAN YOU DO IT IN 17?',112,WH),('PAUSE AND TRY.',118,Y)])],
'S1':[(0,54,[('1 + 2 CROSS',132,WH)])],'S2':[(0,36,[('1 RUNS BACK',132,WH)])],
'S3':[(0,72,[('5 + 10 GO TOGETHER',116,Y)])],'S4':[(0,36,[('2 RUNS BACK',132,WH)])],'S5':[(0,60,[('1 + 2 CROSS AGAIN',124,WH)])],
'G':[(4,84,[('17 MINUTES. EXACTLY.',112,Y)]),(34,84,[None,('DID YOU GET IT?',124,WH)])]}
CK={'S1':(0,2),'S2':(2,3),'S3':(3,13),'S4':(13,15),'S5':(15,17)}
MV={'S1':('1','2'),'S2':('1',),'S3':('5','10'),'S4':('2',),'S5':('1','2')}
RIGHT={'S1':set(),'S2':{'1','2'},'S3':{'2'},'S4':{'2','5','10'},'S5':{'5','10'}}
def ease(x):x=min(max(x,0),1);return x*x*(3-2*x)
def txt(d,x,y,t,s,c,a=1,sw=9):
    f=F(s);d.text((x,y),t,font=f,fill=c+(int(255*a),),anchor='mm',stroke_width=sw,stroke_fill=(4,8,18,int(235*a)))
yy,xx=np.mgrid[0:H,0:W].astype('f4');vg=1-.34*np.clip((np.hypot((xx-W/2)/W,(yy-H/2)/H)-.38)/.42,0,1)**2;vg8=cv2.merge([(vg*255).astype('u1')]*3)
rng=np.random.default_rng(3);gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype('f4'),(W,H)) for _ in range(6)]
hq,hp=H//4,W//4;gy,gx=np.mgrid[0:hq,0:hp].astype('f4')
dust=rng.uniform(0,1,(70,5));emb=[]
def frame(n,i,g):
    J=JS[n];im=cv2.imread(f'fr/{n}_{i:03d}.jpg');u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    u=cv2.addWeighted(u,1.5,cv2.GaussianBlur(u,(0,0),2.2),-.5,0)
    # grade: contrast curve, lift warm
    u=cv2.LUT(u,LUT)
    tx,ty,tz,pw=J['t'][i];cx,cy=tx*hp,(1-ty)*hq;sc=1/max(tz,.8)
    q=cv2.resize(u,(hp,hq),interpolation=cv2.INTER_AREA);hi=cv2.subtract(q,(150,150,150,0));bl=cv2.add(cv2.GaussianBlur(hi,(0,0),4),cv2.GaussianBlur(hi,(0,0),16)).astype('f4')
    if tz>0 and pw>.01:
        r=np.hypot(gx-cx,gy-cy);fl=pw*(.93+.07*math.sin(g*2.3));R=300*sc
        k=(np.exp(-(r/R)**2*3)*62+np.exp(-r/(R*.30))*95+np.exp(-(r/(R*.085))**2)*90)*fl;bl+=k[...,None]*np.array([.10,.46,1.],'f4')
    u=cv2.add(u,cv2.resize(np.clip(bl,0,255).astype('u1'),(W,H),interpolation=cv2.INTER_LINEAR))
    ov=np.zeros((H//2,W//2,3),'u1')
    if tz>0 and pw>.05:
        for _ in range(rng.poisson(1.5*pw)): emb.append([tx*W/2+rng.normal(0,14*sc),(1-ty)*H/2+rng.normal(0,18*sc),rng.normal(.5,1.2)*sc*5,-rng.uniform(2.5,6)*sc*5,rng.uniform(10,26),0,rng.uniform(.8,1.9)])
    for e in emb:
        x0,y0=e[0],e[1];e[0]+=e[2]*.45+math.sin(e[5]*.6+e[4])*1.2*sc*3;e[1]+=e[3]*.45;e[5]+=1;a=max(0,1-e[5]/e[4]);cv2.line(ov,(int(x0),int(y0)),(int(e[0]),int(e[1])),(int(40*a),int(150*a),int(255*a)),max(1,int(e[6]*min(2,sc*4))),cv2.LINE_AA)
    emb[:]=[e for e in emb if e[5]<e[4]]
    for a,b,c,d_,e in dust:
        x=((a+g*.0016*(.4+c))%1)*W/2;y=((b+.012*math.sin(g*.05+e*6)+g*.0007*d_)%1)*H/2;v=int(34+60*c*(.6+.4*math.sin(g*.13+e*9)));cv2.circle(ov,(int(x*8),int(y*8)),int(8*(.6+1.5*c*c)),(v,int(v*.85),int(v*.7)),-1,cv2.LINE_AA,3)
    ov=cv2.GaussianBlur(ov,(0,0),.8);u=cv2.add(u,cv2.resize(ov,(W,H)));u=cv2.multiply(u,vg8,scale=1/255.)
    u=np.clip(u.astype('i2')+(gr[g%6]*2.4)[...,None].astype('i2'),0,255).astype('u1')
    L=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(L)
    if n not in 'AEG':
        for z,(k,P) in enumerate(sorted(J['lab'].items(),key=lambda t:-t[1][i][2])):
            x,y,zz=P[i]
            if zz<.5 or not .04<x<.96 or not .05<y<.98: continue
            ord_=['1','2','5','10'].index(k);a=1
            if n=='B': a=ease((i-10-ord_*13)/5)
            if a<=0: continue
            if n in MV and k not in MV[n] and zz>6: continue
            ppm=H*26/36/zz;s=min(120,max(40,.40*ppm));X,Yy=x*W,(1-y)*H+.98*ppm
            if n=='B': s=92*(1+.5*(1-a));Yy=1300
            if n=='B': txt(d,X,Yy,k,s*1.45,Y,a,8);txt(d,X,Yy+s*1.02,'MIN',s*.5,WH,a,5)
            else: txt(d,X,Yy,k,s,Y if n!='D' else WH,.96,6)
    for a,b,LL in TX[n]:
        if a<=i<b:
            k=ease((i-a+1)/5);y=255
            for q_ in LL:
                if q_: txt(d,W/2,y,q_[0],q_[1]*(1+.10*(1-k)),q_[2],min(1,k*1.5))
                y+=142
    if n in CK:
        a,b=CK[n];N=dict(SH)[n];v=a+(b-a)*ease(i/(N-6));m=int(v+1e-6) if i<N-6 else b
        txt(d,W/2,403,f'{m} / 17 MIN',104,Y if b<17 or i<N-6 else Y,1,8)
        y=1385;d.rounded_rectangle((110,y-62,970,y+62),62,fill=(6,12,26,170));d.line((400,y,680,y),fill=(150,110,70,255),width=6)
        for q_ in range(400,681,28): d.line((q_,y-11,q_,y+11),fill=(150,110,70,255),width=5)
        S={'1':(355,920),'2':(290,855),'5':(225,790),'10':(160,725)}
        for k,(xl,xr) in S.items():
            on=k in RIGHT[n];p=1. if on else 0.
            if k in MV[n]: e=ease(i/(N-6));p=1-e if on else e
            x=xl+(xr-xl)*p;hot=k in MV[n];d.ellipse((x-30,y-30,x+30,y+30),fill=(Y if hot else (225,230,240))+(255,));f=F(38);d.text((x,y-1),k,font=f,fill=(8,14,28,255),anchor='mm')
    a=np.asarray(L);bb=L.getbbox()
    if bb:
        x0,y0,x1,y1=bb;A=a[y0:y1,x0:x1,3:].astype('f4')/255;u[y0:y1,x0:x1]=(u[y0:y1,x0:x1]*(1-A)+a[y0:y1,x0:x1,2::-1]*A).astype('u1')
    return u
t_=np.arange(256)/255.;LUT=np.clip((1.10*t_**1.02+.10*np.sin((t_-.0)*math.pi)*t_)*255,0,255).astype('u1')
JS={}
if __name__=='__main__':
    if sys.argv[1]=='t':
        O=[]
        for a in sys.argv[2].split(','):
            n,i=a.split(':');JS[n]=json.load(open(f'fr/{n}.json'));emb.clear()
            O.append(cv2.resize(frame(n,int(i),int(i)),(432,768),interpolation=cv2.INTER_AREA))
        cv2.imwrite('c.jpg',np.vstack([np.hstack(O[i:i+4]) for i in range(0,len(O)//4*4,4)]) if len(O)>3 else np.hstack(O));sys.exit()
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p v{sys.argv[2]}.mp4'.split(),stdin=subprocess.PIPE);g=0
    HF=SH[:5] if sys.argv[2]=='0' else SH[5:];g=0 if sys.argv[2]=='0' else sum(k for _,k in SH[:5])
    for n,N in HF:
        JS[n]=json.load(open(f'fr/{n}.json'));emb.clear()
        for i in range(N): p.stdin.write(frame(n,i,g)[...,::-1].tobytes());g+=1
    p.stdin.close();p.wait()
