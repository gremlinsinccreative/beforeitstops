import cv2,numpy as np,sys,os,subprocess,film7 as film
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; OFF=18; FP=24; NF=film.N; TAIL=104; rng=np.random.default_rng(3)
P='/usr/share/fonts/opentype/inter/'; 
def F(n,s): return ImageFont.truetype(P+n,s)
BK,SB=('InterDisplay-Black.otf','Inter-SemiBold.otf')
starts={};k=0
for n,L,s0 in film.SH: starts[n]=(k,L,s0); k+=L
import splash as SP
INFO=dict(d010=('10 cm drop','hits the water at 1.4 m/s',(120,240,230)),d050=('50 cm drop','hits the water at 3.1 m/s',(205,170,255)),d250=('2.5 m drop','hits the water at 7.0 m/s',(255,170,100)))
TIP={n:np.maximum.accumulate(SP.tip(n)) for n in INFO}; PK={n:float(TIP[n].max()) for n in INFO}
PKF={n:int(np.argmax(TIP[n]>=PK[n]-.05)) for n in INFO}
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
def meter(n,j):
    s=starts[n][2]+j; t=TIP[n]; return float(t[max(0,min(s,len(t)-1))]), s>=PKF[n]
def cm(v): return '%.0f cm'%v if v>=9.5 else '%.1f cm'%v
def overlay(i):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    if i<58:
        a=int(255*(1-eo((i-51)/7))); d.rounded_rectangle((W/2-455,240,W/2+455,584),64,fill=(12,10,24,int(195*a/255))); txt(d,(W/2,300),'Same ball. Same water.',F(BD,50),a=a); txt(d,(W/2,402),'Drop it higher:',F(BK,100),a=a); txt(d,(W/2,514),'how big a splash?',F(BK,92),a=a)
    for n,(nm,sub,col) in INFO.items():
        s,L,s0=starts[n]; j=i-s
        if not 0<=j<L: continue
        t0=58 if n=='d010' else 0
        if j<t0: continue
        e=eo((j-t0)/7)
        y=262; d.rounded_rectangle((W/2-400,y-62+30*(1-e),W/2+400,y+268),60,fill=(12,10,24,int(195*e))); txt(d,(W/2,y+30*(1-e)),nm,F(BK,112),col,int(255*e)); txt(d,(W/2,y+90),sub,F(BD,44),a=int(255*e))
        c,done=meter(n,j); bw=420; d.rounded_rectangle((W/2-bw/2,y+142,W/2+bw/2,y+252),55,fill=(12,10,24,int(165*e))); txt(d,(W/2-10,y+197),'Splash '+cm(c),F(BK,64),(255,255,255),int(255*e))
        def verdict(j0,s1,ok,c2):
            q=eo((j-j0)/6)
            if q<=0: return
            g2=F(BK,80); w=d.textlength(s1,font=g2); yy=1430 if n=='d250' else y+330; d.rounded_rectangle((W/2-w/2-88,yy-60,W/2+w/2+80,yy+60),60,fill=(12,10,24,int(170*q))); txt(d,(W/2+48,yy),s1,g2,a=int(255*q)); mark(d,W/2+48-w/2-70,yy,42*q+.1,ok,c2,q)
        jf=PKF[n]-s0
        if n=='d010': verdict(max(jf+2,46),'Just a plop',False,RED)
        if n=='d050': verdict(jf+2,'%.1fx higher'%(PK['d050']/PK['d010']),False,RED)
        if n=='d250':
            if 14<=j<jf: q3=eo((j-14)/6); d.rounded_rectangle((W/2-380,1370,W/2+380,1490),60,fill=(12,10,24,int(170*q3))); txt(d,(W/2,1430),'Still rising...',F(BK,84),a=int(255*q3))
            verdict(jf+2,'%.0fx higher!'%(PK['d250']/PK['d010']),True,GRN)
    if i>=NF:
        j=i-NF; e=eo(j/7); txt(d,(W/2,300),'Splash height',F(BK,92),a=int(255*e))
        rows=[(INFO[k][0].replace(' drop',''),cm(PK[k]),PK[k],INFO[k][2]) for k in ('d010','d050','d250')]
        for r,(nm,v,l,col) in enumerate(rows):
            q=eo((j-3-r*6)/9); y=520+r*200
            if q<=0: continue
            g=F(BK,66); txt(d,(110,y-58),nm+' drop',g,a=int(255*q),anchor='lm'); txt(d,(955,y-58),v,g,col,int(255*q),'rm')
            d.rounded_rectangle((110,y-8,955,y+40),24,fill=(255,255,255,int(46*q))); d.rounded_rectangle((110,y-8,110+max(48,845*l/PK['d250']*q),y+40),24,fill=(*col,255))
        q=eo((j-22)/8)
        if q>0: txt(d,(W/2,1135),'5x faster hit, %.0fx higher splash'%(PK['d250']/PK['d010']),F(BD,48),a=int(255*q))
        q=eo((j-32)/9)
        if q>0: txt(d,(W/2,1265),'What happens',F(BK,76),a=int(255*q)); txt(d,(W/2,1350),'from 10 metres?',F(BK,76),a=int(255*q))
        txt(d,(W/2,1450),'Physics simulation: 2.7 cm steel ball, 8 cm of water.',F(SB,30),(235,235,245),int(225*e)); txt(d,(W/2,1490),'Impact speed v = √(2gh), air drag ignored.',F(SB,30),(235,235,245),int(225*e))
    return np.array(lay)
def whip(i,src):
    # replace the rendered pan (which shows only sky mid-way) with a whip between the last frame of shot A and the first of shot B: a jar is always in view
    for p in ('pan1','pan2'):
        s,L,_=starts[p]
        if s<=i<s+L:
            k=i-s; t=(k+1)/(L+1); t=t*t*(3-2*t); A=cv2.imread(f'{SRC}/{s-1:04d}.png'); B=cv2.imread(f'{SRC}/{s+L:04d}.png')
            if A is None or B is None: return src
            w=A.shape[1]; sa=int(-t*w*.7); sb=int((1-t)*w*.7); bl=max(1,int(70*np.sin(np.pi*t)))|1
            a=cv2.blur(np.roll(A,sa,1),(bl,1)); b=cv2.blur(np.roll(B,sb,1),(bl,1)); return cv2.addWeighted(a,1-t,b,t,0)
    return src
SRC='fr7'
def frame(i,src):
    src=whip(i,src)
    if i<NF: u=finish(src,i)
    else:
        j=i-NF; e=eo(j/8); u=finish(cv2.GaussianBlur(src,(0,0),.1+13*e),i); u=cv2.convertScaleAbs(u,alpha=1-.50*e)
    o=overlay(i); a=o[...,3:4].astype(np.float32)/255; return (u*(1-a)+o[...,2::-1].astype(np.float32)*a).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':
        out=[]; g=[int(x) for x in sys.argv[2].split(',')]; src=sys.argv[3]; SRC=src
        for i in g:
            k=min(i,NF-1); fs=sorted(int(x[:4]) for x in os.listdir(src)); k=min(fs,key=lambda q:abs(q-k)); out.append(cv2.resize(frame(i,cv2.imread(f'{src}/{k:04d}.png')),(360,640),interpolation=cv2.INTER_AREA))
        cv2.imwrite('p.jpg',np.hstack(out),[1,88])
    else:
        pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FP} -i - -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p silent7.mp4'.split(),stdin=subprocess.PIPE)
        last=cv2.imread(f'fr7/{NF-1:04d}.png')
        for i in range(OFF,NF+TAIL): pr.stdin.write(frame(i,cv2.imread(f'fr7/{i:04d}.png') if i<NF else last).tobytes())
        pr.stdin.close(); pr.wait(); print('ok')
