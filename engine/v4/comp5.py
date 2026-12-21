import cv2,numpy as np,sys,os,subprocess,film5 as film
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FP=24; NF=film.N; TAIL=62; rng=np.random.default_rng(3)
P='/usr/share/fonts/opentype/inter/'; 
def F(n,s): return ImageFont.truetype(P+n,s)
BK,SB=('InterDisplay-Black.otf','Inter-SemiBold.otf')
starts={};k=0
for n,L,s0 in film.SH: starts[n]=(k,L,s0); k+=L
INFO=dict(steel=('STEEL','7.9x heavier than water',(160,240,255)),lead=('LEAD','11.3x heavier than water',(255,225,150)),gold=('GOLD','19.3x heavier than water',(255,205,60)))
BD='Inter-Bold.otf'
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.30*np.clip((np.hypot((xx-W/2)/W*1.05,(yy-H/2)/H*1.1)-.33)/.45,0,1)**2; vg=(vg*255).astype(np.uint8); vg3=cv2.merge([vg]*3)
gr=[cv2.resize(rng.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H)) for _ in range(6)]
gr=[(np.clip(g*2.0,-8,8)).astype(np.int8) for g in gr]
def finish(im,i):
    u=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(u,(0,0),1.6); u=cv2.addWeighted(u,1.45,b,-.45,0)
    s=cv2.resize(u,(W//4,H//4),interpolation=cv2.INTER_AREA); hi=cv2.subtract(s,(165,165,165,0)); bl=cv2.add(cv2.GaussianBlur(hi,(0,0),7),cv2.GaussianBlur(hi,(0,0),26)); u=cv2.add(u,cv2.resize(cv2.convertScaleAbs(bl,alpha=1.15),(W,H)))
    u=cv2.multiply(u,vg3,scale=1/255.); g=gr[(i*5)%6]; g=np.roll(g,(i*97)%H,0); return np.clip(u.astype(np.int16)+g[...,None],0,255).astype(np.uint8)
def eo(t): t=max(0,min(1,t)); return 1-(1-t)**3
def txt(d,xy,s,f,fill=(255,255,255),a=255,anchor='mm',sh=True):
    if sh: d.text((xy[0],xy[1]+4),s,font=f,fill=(0,0,0,int(a*.55)),anchor=anchor,stroke_width=7,stroke_fill=(0,0,0,int(a*.30)))
    d.text(xy,s,font=f,fill=(*fill,a),anchor=anchor)
def mark(d,x,y,r,ok,col,p):
    d.ellipse((x-r,y-r,x+r,y+r),fill=(*col,255)); w=max(6,int(r*.24))
    if ok: pts=[(x-r*.45,y+r*.02),(x-r*.12,y+r*.36),(x+r*.48,y-r*.34)]; d.line(pts,fill=(255,255,255,255),width=w,joint='curve')
    else:
        q=r*.36; d.line((x-q,y-q,x+q,y+q),fill=(255,255,255,255),width=w); d.line((x-q,y+q,x+q,y-q),fill=(255,255,255,255),width=w)
RED,GRN=(235,52,64),(24,178,98)
def overlay(i):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    if i<36:
        a=int(255*(1-eo((i-29)/7))); txt(d,(W/2,235),'Which ball floats',F(BK,100),a=a); txt(d,(W/2,345),'on mercury?',F(BK,100),a=a)
    for n,(nm,sub,col) in INFO.items():
        s,L,s0=starts[n]; j=i-s
        if not 0<=j<L: continue
        f=lambda v: next(q for q in range(L) if film.sim(n,s0,q)>=v)
        t0=36 if n=='steel' else 0; e=eo((j-t0)/7)
        if e<=0: continue
        y=200; txt(d,(W/2,y+30*(1-e)),nm,F(BK,112),col,int(255*e))
        h=0 if n=='steel' else f(6); u=eo((j-max(h,t0))/7)
        if u>0: txt(d,(W/2,y+88),sub,F(BD,48),a=int(255*u))
        def verdict(j0,s1,ok,c):
            v=eo((j-j0)/6)
            if v<=0: return
            g=F(BK,92); w=d.textlength(s1,font=g); d.rounded_rectangle((W/2-w/2-92,y+146,W/2+w/2+84,y+272),62,fill=(12,10,24,int(170*v))); txt(d,(W/2+52,y+209),s1,g,a=int(255*v)); mark(d,W/2+52-w/2-74,y+209,44*v+.1,ok,c,v)
        if n=='steel': verdict(f(49)+3,'It floats!',True,GRN)
        if n=='lead':
            if f(16)<=j<f(62): txt(d,(W/2,y+205),'Gone?',F(BK,112),a=int(255*eo((j-f(16))/5)))
            verdict(f(62)+2,'Floats too!',True,GRN)
        if n=='gold':
            if f(16)<=j<62: txt(d,(W/2,y+205),'Gone?',F(BK,112),a=int(255*eo((j-f(16))/5)))
            verdict(66,'It sinks!',False,RED)
            if j>=66: txt(d,(W/2,1585),'see-through view',F(BD,40),a=int(210*eo((j-66)/8)))
    if i>=NF:
        j=i-NF; e=eo(j/7); txt(d,(W/2,300),'Weight of 1 cm³',F(BK,92),a=int(255*e))
        rows=[('Steel','7.9 g',7.9,INFO['steel'][2],'floats'),('Lead','11.3 g',11.3,INFO['lead'][2],'floats'),('Mercury','13.5 g',13.5,(235,235,245),''),('Gold','19.3 g',19.3,INFO['gold'][2],'sinks')]
        for r,(nm,v,l,col,w) in enumerate(rows):
            q=eo((j-3-r*6)/9); y=500+r*190
            if q<=0: continue
            g=F(BK,64); txt(d,(110,y-56),nm,g,a=int(255*q),anchor='lm'); txt(d,(955,y-56),v,g,col,int(255*q),'rm')
            if w: txt(d,(110+d.textlength(nm,font=g)+26,y-52),w,F(BD,44),(130,240,170) if w=='floats' else (255,130,130),int(255*q),'lm')
            d.rounded_rectangle((110,y-8,955,y+38),23,fill=(255,255,255,int(46*q))); d.rounded_rectangle((110,y-8,110+845*l/19.3*q,y+38),23,fill=(*col,255))
        q=eo((j-30)/9)
        if q>0: txt(d,(W/2,1270),'What should we',F(BK,74),a=int(255*q)); txt(d,(W/2,1352),'drop in next?',F(BK,74),a=int(255*q))
        txt(d,(W/2,1446),'Physics simulation: 2.7 cm balls, 8 cm of mercury.',F(SB,30),(235,235,245),int(225*e)); txt(d,(W/2,1486),'Mercury is toxic: never try this.',F(SB,30),(235,235,245),int(225*e))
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
        for i in g:
            k=min(i,NF-1); fs=sorted(int(x[:4]) for x in os.listdir(src)); k=min(fs,key=lambda q:abs(q-k)); out.append(cv2.resize(frame(i,cv2.imread(f'{src}/{k:04d}.png')),(360,640),interpolation=cv2.INTER_AREA))
        cv2.imwrite('p.jpg',np.hstack(out),[1,88])
    else:
        pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FP} -i - -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p silent5.mp4'.split(),stdin=subprocess.PIPE)
        last=cv2.imread(f'fr5/{NF-1:04d}.png')
        for i in range(NF+TAIL): pr.stdin.write(frame(i,cv2.imread(f'fr5/{i:04d}.png') if i<NF else last).tobytes())
        pr.stdin.close(); pr.wait(); print('ok')
