import cv2,numpy as np,sys,os,subprocess,film11 as film
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FP=24; NF=film.N; TAIL=110; rng=np.random.default_rng(3)
P='/usr/share/fonts/opentype/inter/'
def F(n,s): return ImageFont.truetype(P+n,s)
BK,SB,BD=('InterDisplay-Black.otf','Inter-SemiBold.otf','Inter-Bold.otf')
starts={};k=0
for n,L,s0 in film.SH: starts[n]=(k,L,s0); k+=L
SLOW=dict(air=12,wa=12,gy=8,ho=3)
INFO=dict(air=('Round 1','AIR','no liquid',(220,228,245)),wa=('Round 2','WATER','1× (baseline)',(150,205,255)),gy=('Round 3','GLYCERINE','1,500× thicker',(130,240,215)),
          ho=('Round 4','HONEY','14,000× thicker',(255,196,90)),pi=('Round 5','PITCH','~30 billion× thicker',(235,170,255)))
def tr(n): return [float(x) for x in open(f'out/{n}_ball.txt')]
EV={}
for n in INFO:
    b=tr(n); e=next(i for i,v in enumerate(b) if v-.17<=1.05)
    k=next((i for i,v in enumerate(b) if v<({'pi':1.2081,'air':.27}.get(n,.26))),None); EV[n]=dict(e=e,k=k)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.30*np.clip((np.hypot((xx-W/2)/W*1.05,(yy-H/2)/H*1.1)-.33)/.45,0,1)**2; vg=(vg*255).astype(np.uint8); vg3=cv2.merge([vg]*3)
gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H)) for _ in range(6)]
gr=[(np.clip(g*2.0,-8,8)).astype(np.int8) for g in gr]
def finish(im,i):
    u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(u,(0,0),1.6); u=cv2.addWeighted(u,1.45,b,-.45,0)
    s=cv2.resize(u,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(s,(200,200,200,0)); bl=cv2.add(cv2.GaussianBlur(hi,(0,0),7),cv2.GaussianBlur(hi,(0,0),26)); u=cv2.add(u,cv2.resize(cv2.convertScaleAbs(bl,alpha=1.15),(W,H)))
    u=cv2.multiply(u,vg3,scale=1/255.); g=gr[(i*5)%6]; g=np.roll(g,(i*97)%H,0); return np.clip(u.astype(np.int16)+g[...,None],0,255).astype(np.uint8)
def eo(t): t=max(0,min(1,t)); return 1-(1-t)**3
def txt(d,xy,s,f,fill=(255,255,255),a=255,anchor='mm',sh=True):
    if sh: d.text((xy[0],xy[1]+4),s,font=f,fill=(0,0,0,int(a*.55)),anchor=anchor,stroke_width=7,stroke_fill=(0,0,0,int(a*.30)))
    d.text(xy,s,font=f,fill=(*fill,a),anchor=anchor)
def pill(d,cx,cy,s,f,q,fill=(255,255,255),bg=(12,10,24),ba=180,pad=60,h=60):
    w=d.textlength(s,font=f); d.rounded_rectangle((cx-w/2-pad,cy-h,cx+w/2+pad,cy+h),h,fill=(*bg,int(ba*q))); txt(d,(cx,cy),s,f,fill,int(255*q))
def fmt_t(t): return f'{t:.2f} s' if t<0.995 else f'{t:.1f} s'
def overlay(i):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    hook=0
    if i<34:
        a=1-eo((i-27)/7); hook=a
        d.rounded_rectangle((W/2-480,170,W/2+480,560),64,fill=(12,10,24,int(195*a))); txt(d,(W/2,232),'Same steel ball. Thicker every round.',F(BD,44),a=int(255*a))
        txt(d,(W/2,350),'Guess where',F(BK,108),a=int(255*a)); txt(d,(W/2,468),'it stops.',F(BK,108),(255,214,90),int(255*a))
    for n,(rd,nm,sub,col) in INFO.items():
        s,L,s0=starts[n]; j=i-s
        if not 0<=j<L: continue
        E=EV[n]; y=262
        e=eo((j-(32 if n=='air' else 0))/7)
        if n in SLOW: d.rounded_rectangle((W/2+270,1410,W/2+470,1470),30,fill=(255,255,255,205)); txt(d,(W/2+370,1440),f'1/{SLOW[n]} speed',F(BK,32),(20,20,30),235,sh=False)
        else:
            if j<40: d.rounded_rectangle((W/2+270,1410,W/2+470,1470),30,fill=(255,255,255,205)); txt(d,(W/2+370,1440),'1/12 speed',F(BK,32),(20,20,30),235,sh=False)
            lp=j>=40
            if lp: d.rounded_rectangle((W/2+250,1410,W/2+470,1470),30,fill=(255,214,90,225)); txt(d,(W/2+360,1440),'TIME-LAPSE',F(BK,32),(20,20,30),240,sh=False)
        if n=='air' and j<34:
            q=eo(j/5); pill(d,W/2,650,'Round 1 · AIR',F(BK,56),q,col,h=52)
        if e>0:
            d.rounded_rectangle((W/2-400,y-92+30*(1-e),W/2+400,y+128),60,fill=(12,10,24,int(195*e)))
            txt(d,(W/2,y-50+30*(1-e)),rd.upper(),F(BD,38),(200,200,215),int(255*e)); txt(d,(W/2,y+22+30*(1-e)),nm,F(BK,104),col,int(255*e)); txt(d,(W/2,y+92),sub,F(BD,44),a=int(255*e))
        if n in SLOW:
            te=E['e']; tk=E['k']; f=film.sim(n,s0,j)
            t=max(0,min(f,tk)-te)/(24*SLOW[n]); done=f>=tk
            if f>=te-1:
                q=eo((f-te+2)/4); fill=(120,255,160) if done else (255,255,255)
                pill(d,W/2,1600,'to the bottom: '+fmt_t(t),F(BK,64 if not done else 72),q,fill,ba=190)
            if done:
                q=eo((f-tk-1)/5)
                if q>0 and n=='ho': pill(d,W/2,y+290,'It still hits the bottom.',F(BK,58),q)
                if q>0 and n=='air' and j>=40: q=eo((j-40)/5); pill(d,W/2,y+290,'Nothing stops it.',F(BK,62),q)
                if q>0 and n=='gy': pill(d,W/2,y+290,'Almost 2× slower.',F(BK,58),q)
                if q>0 and n=='wa': pill(d,W/2,y+290,'Barely slower.',F(BK,62),q)
        if n=='pi':
            tk=E['k']
            if j>=tk+1 and j<40:
                q=eo((j-tk-1)/5); pill(d,W/2,y+290,'It STOPS…',F(BK,80),q,(255,214,90))
            if j>=40:
                q=eo((j-40)/5); pill(d,W/2,y+290,'…but it sinks.',F(BK,72),q)
                day=21*min(1,(j-40)/56); done=j>=96
                lab=f'Day {day:.0f}' if not done else 'Bottom: ≈ 3 weeks'
                pill(d,W/2,1600,lab,F(BK,80 if not done else 70),q,(120,255,160) if done else (255,255,255),ba=190)
            if j>=40:
                gx,g0,g1=W/2+400,700,1250; q=eo((j-40)/5); dep=min(1,(j-40)/56)
                d.rounded_rectangle((gx-34,g0-70,gx+34,g1+30),34,fill=(12,10,24,int(170*q))); d.rectangle((gx-14,g0,gx+14,g1),fill=(40,30,30,int(255*q)))
                d.line((gx-22,g0,gx+22,g0),fill=(255,255,255,int(220*q)),width=4); d.line((gx-22,g1,gx+22,g1),fill=(255,255,255,int(220*q)),width=4)
                yb=g0+(g1-g0)*dep; d.ellipse((gx-20,yb-20,gx+20,yb+20),fill=(230,232,240,int(255*q))); txt(d,(gx,g0-40),'depth',F(BD,26),a=int(230*q))
            if j>=96:
                q=eo((j-96)/5); txt(d,(W/2,1730),'up to ~6 months if the pitch is colder',F(BD,38),a=int(235*q))
    if i>=NF:
        j=i-NF; e=eo(j/7); txt(d,(W/2,300),'Time to the bottom',F(BK,84),a=int(255*e))
        rows=[('Air','0.03 s',.031,INFO['air'][3]),('Water','0.04 s',.038,INFO['wa'][3]),('Glycerine','0.07 s',.068,INFO['gy'][3]),('Honey','0.8 s',.81,INFO['ho'][3]),('Pitch','3 weeks+',1.8e6,INFO['pi'][3])]
        x0,x1=110,970; lo,hi=np.log10(.02),np.log10(3)
        def sc(v): return (np.clip((np.log10(v)-lo)/(hi-lo),0,1))*(x1-x0)
        for r,(nm,v,l,col) in enumerate(rows):
            q=eo((j-3-r*6)/9); yv=490+r*160
            if q<=0: continue
            g=F(BK,58); txt(d,(x0,yv-50),nm,g,a=int(255*q),anchor='lm'); txt(d,(x1,yv-50),v,g,col,int(255*q),'rm')
            d.rounded_rectangle((x0,yv-6,x1,yv+34),20,fill=(255,255,255,int(46*q))); bw=max(40,sc(l)*q) if nm!='Pitch' else (x1-x0)*q
            d.rounded_rectangle((x0,yv-6,x0+bw,yv+34),20,fill=(*col,255))
            if nm=='Pitch' and q>.9: txt(d,(x1-150,yv+14),'off the scale →',F(BK,34),(30,20,40),240,sh=False)
        q=eo((j-36)/9)
        if q>0: txt(d,(W/2,1300),'Round 6:',F(BK,80),a=int(255*q)); txt(d,(W/2,1395),'what should we drop it in?',F(BK,64),(255,214,90),int(255*q))
        txt(d,(W/2,1500),'Physics simulation: 2.7 cm steel ball, 6.4 cm drop through each, 20 °C.',F(SB,28),(235,235,245),int(225*e))
        txt(d,(W/2,1540),'Viscosity: HyperPhysics, Anton Paar, Univ. of Queensland pitch drop.',F(SB,28),(235,235,245),int(225*e))
        txt(d,(W/2,1580),"Pitch time: Stokes' law, 2.7×10⁷–2.3×10⁸ Pa·s (3 weeks–6 months).",F(SB,28),(235,235,245),int(225*e))
    return np.array(lay)
def frame(i,src):
    if i<NF: u=finish(src,i)
    else:
        j=i-NF; e=eo(j/8); u=finish(cv2.GaussianBlur(src,(0,0),.1+13*e),i); u=cv2.convertScaleAbs(u,alpha=1-.50*e)
    o=overlay(i); a=o[...,3:4].astype(np.float32)/255; return (u*(1-a)+o[...,2::-1].astype(np.float32)*a).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':
        out=[]; g=[int(x) for x in sys.argv[2].split(',')]; src=sys.argv[3]
        fs=sorted(int(x[:4]) for x in os.listdir(src) if x.endswith('.png'))
        for i in g:
            k=min(fs,key=lambda q:abs(q-min(i,NF-1))); out.append(cv2.resize(frame(i,cv2.imread(f'{src}/{k:04d}.png')),(360,640),interpolation=cv2.INTER_AREA))
        rows=[np.hstack(out[r:r+6]+[np.zeros((640,360,3),np.uint8)]*(6-len(out[r:r+6]))) for r in range(0,len(out),6)]
        cv2.imwrite(sys.argv[4] if len(sys.argv)>4 else 'p.jpg',np.vstack(rows),[1,85])
    else:
        src=sys.argv[2]
        pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FP} -i - -c:v libx264 -preset medium -crf 20 -maxrate 16M -bufsize 24M -pix_fmt yuv420p silent11.mp4'.split(),stdin=subprocess.PIPE)
        last=cv2.imread(f'{src}/{NF-1:04d}.png')
        for i in range(NF+TAIL): pr.stdin.write(frame(i,cv2.imread(f'{src}/{i:04d}.png') if i<NF else last).tobytes())
        pr.stdin.close(); pr.wait(); print('ok')
