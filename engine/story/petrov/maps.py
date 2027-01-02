"""War-room wall map textures for BIS #16 (stylised: two landmasses, grid, 5 tracks; 'many' = imagined full strike)."""
from PIL import Image,ImageDraw,ImageFont
import math,random
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
W,H=2048,1024
NA=[(60,250),(180,170),(330,150),(470,190),(560,260),(610,330),(580,420),(520,470),(470,560),(420,610),(360,590),(300,520),(230,470),(150,420),(90,350)]
EU=[(1150,180),(1350,120),(1600,110),(1820,150),(1980,220),(1990,330),(1900,400),(1760,430),(1640,500),(1500,520),(1380,480),(1260,520),(1170,470),(1120,380),(1130,260)]
def base(many=False,warn=False):
    im=Image.new('RGB',(W,H),(4,14,30));d=ImageDraw.Draw(im)
    for x in range(0,W,64):d.line([(x,0),(x,H)],fill=(10,34,60),width=2)
    for y in range(0,H,64):d.line([(0,y),(W,y)],fill=(10,34,60),width=2)
    for P,c in ((NA,(30,90,130)),(EU,(30,90,130))):
        d.polygon(P,fill=(12,40,66),outline=c);d.line(P+[P[0]],fill=(70,150,200),width=5)
    f=ImageFont.truetype(AN,70);d.text((360,520),'USA',font=f,fill=(140,200,240),anchor='mm');d.text((1560,450),'USSR',font=f,fill=(140,200,240),anchor='mm')
    r=random.Random(4)
    def arc(a,b,h,col,w):
        pts=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-h*math.sin(math.pi*t)) for t in [i/60 for i in range(61)]]
        for i in range(0,60,2):d.line([pts[i],pts[i+1]],fill=col,width=w)
        d.ellipse([b[0]-10,b[1]-10,b[0]+10,b[1]+10],outline=col,width=4)
    if many:
        for i in range(160):arc((r.uniform(120,560),r.uniform(220,520)),(r.uniform(1180,1950),r.uniform(160,480)),r.uniform(150,330),(70,110,140),3)
    for i,(a,b) in enumerate((((180,300),(1450,260)),((230,340),(1380,320)),((280,380),(1500,360)),((330,410),(1600,300)),((400,440),(1700,380)))):
        arc(a,b,230+20*i,(235,245,255),9)
    if warn:
        f2=ImageFont.truetype(AN,150);d.rectangle([700,700,1350,900],outline=(255,255,255),width=10);d.text((1025,800),'LAUNCH',font=f2,fill=(255,255,255),anchor='mm')
    return im
for nm,k in (('map',{}),('mapw',{'warn':True}),('mapm',{'many':True})):base(**k).save(nm+'.png')
