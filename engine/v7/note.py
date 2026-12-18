"""Fictional banknote faces (SPECIMEN, invented portrait-free design). Never a real note."""
from PIL import Image,ImageDraw,ImageFont
import math,os,random
H=os.path.dirname(os.path.abspath(__file__))
R5=[(0,0),(-.92,.36),(.40,.95),(.98,-.30),(-.28,-1.0)]   # five-ring pattern, illustrative, not to scale
def note(path,sym,num,c1,c2,seed=1,scale=1):
    W,Hh=2400,1200; im=Image.new('RGB',(W,Hh),c2); d=ImageDraw.Draw(im,'RGBA'); r=random.Random(seed)
    f=lambda s:ImageFont.truetype(H+'/../../fonts/InterDisplay-Black.otf',s)
    for k in range(90):  # guilloche
        a=40+k*6; pts=[(x,600+a*math.sin(x/210+k*.07)*math.cos(x/530+k*.03)) for x in range(0,W+12,12)]; d.line(pts,fill=(*c1,60),width=3)
    for k in range(60):
        R=80+k*6; pts=[(1750+(R+46*math.sin(9*t/60+k*.10))*math.cos(t/60),600+(R+46*math.sin(9*t/60+k*.10))*math.sin(t/60)) for t in range(0,380,3)]; d.line(pts,fill=(*c1,110),width=3)
    for x in (0,1): d.rectangle((24+x*14,24+x*14,W-24-x*14,Hh-24-x*14),outline=(*c1,255),width=8-3*x)
    d.text((110,90),f'{num}',font=f(260),fill=(*c1,255)); d.text((W-110,Hh-70),f'{sym}{num}',font=f(230),fill=(*c1,255),anchor='rs')
    d.text((1750,600),sym,font=f(430),fill=(*c1,255),anchor='mm'); d.text((120,Hh-90),'SPECIMEN',font=f(110),fill=(*c1,200),anchor='ls')
    d.rectangle((1180,24,1216,Hh-24),fill=(150,160,170,150))
    rings=[]
    for cx,cy,a in ((620,600,.2),(980,330,1.4),(330,690,2.6),(930,880,.9),(2180,300,1.9),(1400,250,.5)):
        for x,y in R5:
            X=cx+105*(x*math.cos(a)-y*math.sin(a)); Y=cy+105*(x*math.sin(a)+y*math.cos(a)); d.ellipse((X-17,Y-17,X+17,Y+17),outline=(214,150,20,255),width=8); rings.append((X/W,Y/Hh))
        for k in range(5):
            X=cx+r.uniform(-190,190);Y=cy+r.uniform(-170,170); q=r.choice((7,9)); d.ellipse((X-q,Y-q,X+q,Y+q),fill=(*c1,120))
    im.save(path,quality=94); return rings
