import cv2,numpy as np,sys,os,subprocess,film10 as film
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FP=24; NF=film.N; TAIL=96; rng=np.random.default_rng(3)
P='/usr/share/fonts/opentype/inter/'; 
def F(n,s): return ImageFont.truetype(P+n,s)
BK,SB=('InterDisplay-Black.otf','Inter-SemiBold.otf')
starts={};k=0
for n,L,s0 in film.SH: starts[n]=(k,L,s0); k+=L
import times10 as TM
INFO=dict(b16=('16 lb ball','7.3 kg · 1.38 g/cm³',(215,180,255)),b11=('11 lb ball','5.0 kg · 0.95 g/cm³',(120,240,200)),b08=('8 lb ball','3.6 kg · 0.69 g/cm³',(150,205,255)))
EV={n:TM.events(n) for n in INFO}
BD='Inter-Bold.otf'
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
def mark(d,x,y,r,ok,col,p):
    d.ellipse((x-r,y-r,x+r,y+r),fill=(*col,255)); w=max(6,int(r*.24))
    if ok: pts=[(x-r*.45,y+r*.02),(x-r*.12,y+r*.36),(x+r*.48,y-r*.34)]; d.line(pts,fill=(255,255,255,255),width=w,joint='curve')
    else:
        q=r*.36; d.line((x-q,y-q,x+q,y+q),fill=(255,255,255,255),width=w); d.line((x-q,y+q,x+q,y-q),fill=(255,255,255,255),width=w)
RED,GRN=(235,52,64),(24,178,98)
def simf(n,j): return film.sim(n,starts[n][2],j)
def jat(n,f): return f-starts[n][2]  # STEP 1
def panel(d,y,w,s1,q,g=None):
    g=g or F(BK,80); d.rounded_rectangle((W/2-w/2,y-60,W/2+w/2,y+60),60,fill=(12,10,24,int(170*q))); txt(d,(W/2,y),s1,g,a=int(255*q))
def overlay(i):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    if i<33:
        a=int(255*(1-eo((i-26)/7))); d.rounded_rectangle((W/2-470,150,W/2+470,500),64,fill=(12,10,24,int(195*a/255))); txt(d,(W/2,208),'Same size. 3 weights.',F(BD,52),a=a); txt(d,(W/2,312),'Which bowling',F(BK,100),a=a); txt(d,(W/2,424),'ball floats?',F(BK,100),a=a)
    for n,(nm,sub,col) in INFO.items():
        s,L,s0=starts[n]; j=i-s
        if not 0<=j<L: continue
        t0=32 if n=='b16' else 0; e=eo((j-t0)/7)
        y=262
        d.rounded_rectangle((W/2+300,1410,W/2+470,1470),30,fill=(255,255,255,200)); txt(d,(W/2+385,1440),'½ speed',F(BK,34),(20,20,30),230,sh=False)
        if e<=0: continue
        fs=118 if len(nm)<10 else 92
        d.rounded_rectangle((W/2-380,y-62+30*(1-e),W/2+380,y+128),60,fill=(12,10,24,int(195*e))); txt(d,(W/2,y+30*(1-e)),nm,F(BK,fs),col,int(255*e)); txt(d,(W/2,y+90),sub,F(BD,46),a=int(255*e))
        E=EV[n]
        def verdict(j0,s1,ok,c2,yy=y+250):
            q=eo((j-j0)/6)
            if q<=0: return
            g2=F(BK,80); w=d.textlength(s1,font=g2); d.rounded_rectangle((W/2-w/2-88,yy-60,W/2+w/2+80,yy+60),60,fill=(12,10,24,int(170*q))); txt(d,(W/2+48,yy),s1,g2,a=int(255*q)); mark(d,W/2+48-w/2-70,yy,42*q+.1,ok,c2,q)
        if n=='b16':
            jk=jat(n,E['k']); verdict(jk+2,'It sinks!',False,RED)
            q=eo((j-jk-20)/8)
            if q>0: panel(d,y+390,700,'straight to the bottom',q,F(BK,60))
        if n=='b11':
            jk=jat(n,E['k']); ju=jat(n,E['up'])
            q=eo((j-jk-2)/6)*(1-eo((j-ju+6)/5))
            if q>0: panel(d,y+250,620,'It hits the bottom…',q,F(BK,64))
            verdict(ju+2,'It floats back up!',True,GRN)
        if n=='b08':
            ju=jat(n,E['up']); verdict(ju+2,'It floats!',True,GRN)
            q=eo((j-ju-24)/8)
            if q>0: panel(d,y+390,600,'and rides high',q,F(BK,64))
    if i>=NF:
        j=i-NF; e=eo(j/7); txt(d,(W/2,300),'Density (g/cm³)',F(BK,88),a=int(255*e))
        rows=[('16 lb','1.38',1.377,INFO['b16'][2]),('11 lb','0.95',.947,INFO['b11'][2]),('8 lb','0.69',.689,INFO['b08'][2])]
        x0,x1=110,955; sc=lambda v:(v/1.5)*(x1-x0)
        for r,(nm,v,l,col) in enumerate(rows):
            q=eo((j-3-r*6)/9); y=520+r*200
            if q<=0: continue
            g=F(BK,66); txt(d,(x0,y-58),nm,g,a=int(255*q),anchor='lm'); txt(d,(x1,y-58),v,g,col,int(255*q),'rm')
            d.rounded_rectangle((x0,y-8,x1,y+40),24,fill=(255,255,255,int(46*q))); d.rounded_rectangle((x0,y-8,x0+max(48,sc(l)*q),y+40),24,fill=(*col,255))
        q=eo((j-20)/8)
        if q>0:
            xi=x0+sc(1.0); d.line((xi,430,xi,980),fill=(255,255,255,int(235*q)),width=6); d.rounded_rectangle((xi-160,975,xi+160,1045),35,fill=(235,245,255,int(235*q))); txt(d,(xi,1010),'Water 1.00',F(BK,46),(20,30,50),int(255*q),sh=False)
        q=eo((j-28)/8)
        if q>0: txt(d,(W/2,1130),'Lighter than water? It floats.',F(BD,50),a=int(255*q))
        q=eo((j-38)/9)
        if q>0: txt(d,(W/2,1265),'A 12 lb ball:',F(BK,76),a=int(255*q)); txt(d,(W/2,1350),'float or sink?',F(BK,76),a=int(255*q))
        txt(d,(W/2,1450),'Physics simulation: same 21.6 cm (8.5 in) balls, water, ½ speed.',F(SB,30),(235,235,245),int(225*e)); txt(d,(W/2,1490),'Ball size: USBC spec (8.5-8.595 in), via bowlingball.com.',F(SB,30),(235,235,245),int(225*e))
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
        pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FP} -i - -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p silent10.mp4'.split(),stdin=subprocess.PIPE)
        last=cv2.imread(f'fr10/{NF-1:04d}.png')
        for i in range(NF+TAIL): pr.stdin.write(frame(i,cv2.imread(f'fr10/{i:04d}.png') if i<NF else last).tobytes())
        pr.stdin.close(); pr.wait(); print('ok')
