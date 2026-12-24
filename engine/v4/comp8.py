import cv2,numpy as np,sys,os,subprocess,film8 as film
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FP=24; NF=film.N; TAIL=96; rng=np.random.default_rng(3)
P='/usr/share/fonts/opentype/inter/'; 
def F(n,s): return ImageFont.truetype(P+n,s)
BK,SB=('InterDisplay-Black.otf','Inter-SemiBold.otf')
starts={};k=0
for n,L,s0 in film.SH: starts[n]=(k,L,s0); k+=L
import times8 as TM
INFO=dict(st=('Steel','7.8 g/cm³',(205,190,255)),gl=('Glass','2.5 g/cm³',(140,240,210)),ab=('Plastic','1.06 g/cm³',(255,120,100)))
TT={n:TM.times(n) for n in ('st','gl')}; FIN={n:TT[n][2] for n in TT}; RAT=FIN['gl']/FIN['st']
_b=film.v4.ball['ab']; ABE=next(i for i,v in enumerate(_b) if v-.17<=1.05)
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
def clock(n,j):
    s0=starts[n][2]; s=film.sim(n,s0,j); sl=TM.SL[n]
    if n=='ab':
        if s<ABE: return 0.,False
        return (s-ABE)/24/sl,False
    e,k,_=TT[n]
    if s<e: return 0.,False
    if s>=k: return FIN[n],True
    return min(FIN[n]*.999,(s-e)/24/sl),False
def overlay(i):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    if i<38:
        a=int(255*(1-eo((i-31)/7))); d.rounded_rectangle((W/2-455,240,W/2+455,584),64,fill=(12,10,24,int(195*a/255))); txt(d,(W/2,300),'Same honey. 3 different balls.',F(BD,50),a=a); txt(d,(W/2,402),'Which one',F(BK,104),a=a); txt(d,(W/2,514),'stops?',F(BK,104),a=a)
    for n,(nm,sub,col) in INFO.items():
        s,L,s0=starts[n]; j=i-s; ST=film.STEP[n]
        if not 0<=j<L: continue
        t0=38 if n=='st' else 0; e=eo((j-t0)/7)
        if e<=0: continue
        y=262; d.rounded_rectangle((W/2-330,y-62+30*(1-e),W/2+330,y+268),60,fill=(12,10,24,int(195*e))); txt(d,(W/2,y+30*(1-e)),nm,F(BK,118),col,int(255*e)); txt(d,(W/2,y+90),sub,F(BD,46),a=int(255*e))
        c,done=clock(n,j); g=F(BK,84)
        if n=='ab' and j>=(ABE-s0)//ST+14: v='never'
        else: v='%.2f s'%c
        bw=300; d.rounded_rectangle((W/2-bw/2,y+142,W/2+bw/2,y+252),55,fill=(12,10,24,int(165*e))); txt(d,(W/2,y+197),v,g,(255,255,255),int(255*e))
        if n=='gl': d.rounded_rectangle((W/2+182,y+168,W/2+318,y+226),29,fill=(255,255,255,int(215*e))); txt(d,(W/2+250,y+197),'2x',F(BK,40),(20,20,30),int(255*e),sh=False)
        def verdict(j0,s1,ok,c2):
            q=eo((j-j0)/6)
            if q<=0: return
            g2=F(BK,80); w=d.textlength(s1,font=g2); yy=y+330; d.rounded_rectangle((W/2-w/2-88,yy-60,W/2+w/2+80,yy+60),60,fill=(12,10,24,int(170*q))); txt(d,(W/2+48,yy),s1,g2,a=int(255*q)); mark(d,W/2+48-w/2-70,yy,42*q+.1,ok,c2,q)
        if n=='st':
            e0,k0,_=TT[n]; jf=(k0-s0)//ST; verdict(max(jf+2,42),'Straight through',False,RED)
        if n=='gl':
            e0,k0,_=TT[n]; jf=(k0-s0)//ST; js=(e0-s0)//ST+5
            if js<=j<jf: q3=eo((j-js)/6); d.rounded_rectangle((W/2-380,y+270,W/2+380,y+390),60,fill=(12,10,24,int(170*q3))); txt(d,(W/2,y+330),'Is it stopping?',F(BK,86),a=int(255*q3))
            verdict(jf+2,'%.1fx slower'%RAT,False,RED)
        if n=='ab': verdict((ABE-s0)//ST+14,'It floats!',True,GRN)
    if i>=NF:
        j=i-NF; e=eo(j/7); txt(d,(W/2,300),'Time to the bottom',F(BK,88),a=int(255*e))
        rows=[('Steel','%.2f s'%FIN['st'],FIN['st']/FIN['gl']*.8,INFO['st'][2]),('Glass','%.1f s'%FIN['gl'],.8,INFO['gl'][2]),('Plastic','never',1.0,INFO['ab'][2])]
        for r,(nm,v,l,col) in enumerate(rows):
            q=eo((j-3-r*6)/9); y=520+r*200
            if q<=0: continue
            g=F(BK,66); txt(d,(110,y-58),nm,g,a=int(255*q),anchor='lm'); txt(d,(955,y-58),v,g,col,int(255*q),'rm')
            d.rounded_rectangle((110,y-8,955,y+40),24,fill=(255,255,255,int(46*q))); d.rounded_rectangle((110,y-8,110+max(48,845*l*q),y+40),24,fill=(*col,255))
        q=eo((j-22)/8)
        if q>0: txt(d,(W/2,1120),'Honey: 1.42 g/cm³. Lighter balls float.',F(BD,46),a=int(255*q))
        q=eo((j-32)/9)
        if q>0: txt(d,(W/2,1265),'Would an acrylic ball',F(BK,76),a=int(255*q)); txt(d,(W/2,1350),'float or sink?',F(BK,76),a=int(255*q))
        txt(d,(W/2,1450),'Physics simulation: 2.7 cm balls, 8 cm of honey at 20 °C.',F(SB,30),(235,235,245),int(225*e)); txt(d,(W/2,1490),'Data: Anton Paar (honey), Engineering ToolBox (densities).',F(SB,30),(235,235,245),int(225*e))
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
        pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FP} -i - -c:v libx264 -preset medium -crf 21 -maxrate 16M -bufsize 24M -pix_fmt yuv420p silent8.mp4'.split(),stdin=subprocess.PIPE)
        last=cv2.imread(f'fr8/{NF-1:04d}.png')
        for i in range(NF+TAIL): pr.stdin.write(frame(i,cv2.imread(f'fr8/{i:04d}.png') if i<NF else last).tobytes())
        pr.stdin.close(); pr.wait(); print('ok')
