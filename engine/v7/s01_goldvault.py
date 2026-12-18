from kit import *
ROOT=55
LINES=[  # (spoken, caption (*=yellow), shot, pause)
("This is the largest known gold vault on Earth.","This is the *largest* known *gold* *vault* on Earth.","aisle",.06),
("And it has no door.","And it has *no* *door.*","closed",.18),
("It sits eighty feet under the streets of New York.","It sits *80* *feet* under the streets of *New* *York.*","descent",.10),
("You get in through a tunnel, cut into a ninety-ton steel cylinder.","You get in through a *tunnel,* cut into a *90-ton* steel cylinder.","walkin",.08),
("When the vault closes, the whole cylinder turns sideways.","When the vault closes, the whole cylinder *turns* *sideways.*","turn",.08),
("Now the tunnel leads nowhere.","Now the tunnel leads *nowhere.*","pov",.12),
("It drops three eighths of an inch, and seals the vault airtight, until the next business day.","It drops *3/8* of an inch, and seals the vault *airtight,* until the next business day.","seal",.10),
("Inside are about five hundred and seven thousand gold bars.","Inside are about *507,000* *gold* *bars.*","hall",.10),
("But the bank guarding them doesn't own a single one.","But the bank guarding them *doesn't* *own* a *single* *one.*","guard",.15),
("They belong to governments and central banks around the world.","They belong to *governments* and central banks *around* *the* *world.*","trolley",.25)]
SFX={'aisle':[('thud',0,.9),('ting',.1)],'closed':[('clank',.0)],'descent':[('rumble',0,2.6)],'walkin':[('steps',.05,3)],'turn':[('grind',.1,2.6),('clank',.92)],'pov':[('grind',0,1.2),('clank',.8,.5)],'seal':[('grind',.05,.9),('thud',.22,.9),('clank',.55,.25),('clank',.62,.25),('clank',.69,.25)],'hall':[('ting',.35),('ting',.55,.2,1760)],'guard':[('thud',.0,.4)],'trolley':[('rumble',0,2,.1)]}
BLUE=lambda:mat('bluebar',(.10,.17,.30),.35,.7)
FLOOR=lambda:mat('floor',(.30,.31,.33),.22,0,noise=.25,nscale=2,bump=.04,bscale=12)
def cell(x,y,side,seed,nz=14,var=5):
    """a caged compartment 2.0 m wide facing the aisle"""
    r=random.Random(seed)
    for k in range(2): goldstack(2,9,nz-r.randint(0,var),(x+side*(.40),y-.46+k*.92,.06),0,miss=.4,seed=seed*7+k)
    box((1.3,.10,2.7),(x+side*.5,y-1.0,1.35),BLUE())
    for i in range(7):
        if i%1==0: cyl(.011,2.5,(x-side*.22,y-.85+i*.285,1.3),STEEL(),seg=10)
    for z in (.5,1.5,2.5): box((.02,1.9,.035),(x-side*.22,y,z),STEEL())
def vault(nc=7,nz=24,w=1.25):
    L=nc*2+2
    box((8,L+6,.1),(0,L/2-1,-.05),FLOOR()); box((8,L+6,.2),(0,L/2-1,2.95),CONCRETE())
    for s in (1,-1):
        box((.3,L+6,3),(s*(w+1.05),L/2-1,1.5),CONCRETE())
        for i in range(nc): cell(s*w,1+i*2,s,10*i+s+3,nz)
    box((8,.3,3),(0,L+1,1.5),CONCRETE())
    for i in range(nc):
        box((.5,1.1,.03),(0,1+i*2,2.84),GLOW('tube',(1,.93,.8),7)); area((0,1+i*2,2.78),(0,1+i*2,0),60,.6,(1,.88,.68),1.2)
def aisle(n):
    new_scene((.05,.05,.06),.5); vault(6,42)
    for i in range(6):
        for s in (1,-1): area((s*.2,1+i*2,1.6),(s*1.6,1+i*2,.9),22,.5,(1,.85,.6))
    camera([(0,(-.35,.35,1.35),(1.25,2.0,1.0)),(1,(-.05,2.6,1.5),(.75,6.0,1.0))],24,n,shake=.004)
def drum(angle=0,passage=True):
    """cylinder r 1.45, h 2.75 with a 1.0 x 2.2 m passage; frame block with round hole"""
    c=cyl(1.45,2.75,(0,0,1.375),mat('drum',(.60,.62,.65),.27,1,bump=.03,bscale=7),seg=96)
    if passage: cut(c,box((1.05,4,2.15),(0,0,1.12),mat('pass',(.35,.37,.40),.35,.9)))
    apply(c); bevel(c,.015)
    c.rotation_euler=(0,0,angle); return c
def frame(top=3.6,h=None,y=3.0,corr=1.0,ceil=True):
    b=box((6.5,y,h or top),(0,0,(h or top)/2),mat('frame',(.34,.35,.36),.6,.25,noise=.25,nscale=1.5,bump=.2,bscale=10))
    cut(b,cyl(1.47,10,(0,0,0),seg=96)); apply(b)
    cut(b,box((1.25,10,2.3),(0,0,1.15))); apply(b); return b
def rivets(y,z0=2.5):
    for i in range(13):
        a=math.pi*i/12; sphere(.035,(1.0*math.cos(a),y,1.55+1.0*math.sin(a)),DARKSTEEL(),12)
def lobby(gold=True):
    box((8,12,.1),(0,0,-.05),FLOOR()); box((8,4.4,.1),(0,-3.6,3.3),CONCRETE())
    for s in (1,-1): box((.2,4.4,3.4),(s*2.4,-3.6,1.7),mat('wall',(.36,.42,.45),.6,noise=.15,nscale=1))
    for s in (1,-1): box((.12,2.0,.12),(s*1.6,-3.4,3.2),GLOW('tube2',(.9,.95,1),5))
    area((0,-3.4,3.1),(0,-2.2,0),130,2.4,(.88,.94,1),2)
    for s in (1,-1): box((.10,.03,2.42),(s*.68,-1.52,1.21),mat('yel',(.9,.62,.05),.4)) 
    box((1.46,.03,.10),(0,-1.52,2.40),mat('yel'))
    if gold:
        for x in (-.6,0,.6): goldstack(2,5,20,(x,2.9,0),0,.4,int(x*10)+20)
        area((0,2.1,2.6),(0,3,.6),140,1.2,(1,.8,.45)); box((6,.2,3.3),(0,3.7,1.6),CONCRETE())
def closed(n):
    new_scene((.06,.07,.09),.6); lobby(False); frame(); drum(R(90)); 
    g=Human('man',(1.08,-2.15,0),14,uid='g',hat='cap',shirt=(.06,.08,.16)); g.key('head',[(0,(0,0,1),0),(n,(0,0,1),28)])
    point((0,-1.75,2.65),14,(1,.15,.08)); box((.22,.06,.12),(0,-1.55,2.62),GLOW('red',(1,.08,.04),14))
    camera([(0,(.1,-5.5,1.45),(.42,0,1.35)),(1,(.2,-4.7,1.45),(.42,0,1.38))],24,n,shake=.004)
def descent(n):
    new_scene((.16,.26,.42),.9); D=24.4
    for s,w in ((1,16),(-1,16)): pass
    # earth block with a cut face; the vault box sits inside it
    e=box((44,14,34),(0,9,-17),SOIL()); cut(e,box((9.5,8,3.6),(0,3,-D+1.5))); apply(e)
    ro=box((44,13.9,20),(0,9.2,-24.02),mat('bed',(.30,.31,.34),.95,noise=.5,nscale=.35,bump=1,bscale=1.4)); ro.location.y=8.98; cut(ro,box((9.5,8,3.6),(0,3,-D+1.5))); apply(ro)
    box((44,14,.5),(0,9,.1),mat('road',(.07,.07,.075),.85,noise=.3,nscale=2))
    box((44,3,.3),(0,4.2,.45),mat('walk',(.45,.44,.42),.9,noise=.2,nscale=2))
    r=random.Random(4); win=GLOW('win',(1,.75,.4),2.2)
    for i in range(9):
        x=-20+i*5; h=r.uniform(12,30); c=r.choice([(.36,.2,.14),(.42,.38,.33),(.24,.26,.3),(.5,.42,.32)])
        box((4.7,6,h),(x,8.8,h/2),mat('b%d'%i,c,.8,noise=.2,nscale=.6))
        V=[];F=[]
        for a in range(4):
            for b in range(int(h/1.9)-1):
                if r.random()<.62: k=len(V); X=x-1.65+a*1.1; Z=2.4+b*1.9; V+= [(X-.3,5.78,Z),(X+.3,5.78,Z),(X+.3,5.78,Z+1.0),(X-.3,5.78,Z+1.0)]; F.append((k,k+1,k+2,k+3))
        mesh('w',V,F,win)
    for x,c in ((-6,(.9,.6,.05)),(1.5,(.9,.6,.05)),(7,(.25,.03,.03))):
        b=box((3.6,1.5,.75),(x,3.4-1.2,.95),mat('car%s'%(x),c,.25,.1),bev=.18); box((1.9,1.35,.6),(x-.1,2.2,1.5),mat('glass',(.02,.025,.03),.08),bev=.15)
        for q in (-1.1,1.1): cyl(.33,.2,(x+q,1.5,.62),mat('tyre',(.02,.02,.02),.8),rot=(R(90),0,0),seg=24)
        for k in range(0,n+1,4): pass
    for i in range(5): goldstack(4,8,9+i%3*2,(-3.4+i*1.7,2.6,-D-.28),0,.4,i).scale=(1.35,1.35,2.6)
    box((9.6,8,.2),(0,3,-D-.35),FLOOR()); area((0,1.2,-D+3.0),(0,3,-D),1500,6,(1,.78,.42),2); point((0,0,-D+1.8),260,(1,.75,.4),.5)
    box((9.5,.2,4),(0,6.9,-D+1.5),CONCRETE())
    for ft in (20,40,60,80): # depth labels, true scale: 1 ft = 0.3048 m
        z=-ft*.3048; box((2.2,.06,.10),(-1.75,1.95,z),GLOW('ruler',(1,.85,.1),3)) if ft<80 else None
        text3d(f'{ft} FT',(1.0,1.9,z) if ft<80 else (0,1.9,-D+4.2),1.1 if ft<80 else 1.7,GLOW('lab',(1,.85,.1),3))
    # subway tunnel on the way down
    for o in (e,): cut(o,cyl(2.3,9,(1.8,3,-9.2),rot=(R(90),0,0),seg=48)); apply(o)
    box((9,1,6),(1.8,7.2,-9.2),mat('dark',(.03,.03,.035),.9)); torus(2.32,.14,(1.8,2.0,-9.2),CONCRETE(),rot=(R(90),0,0)); area((1.8,-1.5,-7.6),(1.8,3,-9.4),45,1.5,(1,.85,.6))
    box((2.5,4,2.6),(1.8,4.6,-9.3),mat('train',(.30,.34,.40),.4,0),.2); box((1.9,.1,.9),(1.8,2.56,-8.8),GLOW('tw',(1,.92,.7),5)); [sphere(.14,(1.8+x,2.58,-10.0),GLOW('tl',(1,.95,.85),16),12) for x in (-.85,.85)]
    sun((R(52),0,R(-28)),2.6,(1,.85,.68)); area((0,-18,-12),(0,2,-13),5200,14,(.75,.85,1))
    camera([(0,(3,-13,7.5),(0,4,5)),(.18,(2.5,-13,5),(0,4,2)),(.86,(0,-10.5,-D+2.4),(0,3,-D+1.9)),(1,(0,-9.6,-D+2.2),(0,3,-D+1.7))],30,n)
def walkin(n):
    new_scene((.06,.07,.09),.6); lobby(); frame(); drum(0)
    g=Human('man',(0,-2.9,0),180,uid='g',hat='cap',shirt=(.06,.08,.16)); g.walk(0,n+2,1.12)
    point((0,0,2.0),26,(1,.85,.6),.1)
    camera([(0,(.75,-5.6,1.75),(0,0,1.2)),(1,(.35,-3.6,1.6),(0,1,1.15))],26,n,shake=.005)
def turn(n):
    """cutaway from above: frame and drum sliced at 1.35 m"""
    new_scene((.10,.12,.16),.8)
    f=frame(h=1.35,y=3.6); d=drum(0); cut(d,box((6,6,4),(0,0,3.35))); apply(d)
    for s in (1,-1): box((2.6,4.6,1.35),(s*1.95,s*0-4.1,.67),mat('wall',(.36,.42,.45),.6)); 
    for s in (1,-1): box((2.6,4.6,1.35),(s*1.95,4.1,.67),CONCRETE())
    box((9,16,.1),(0,0,-.05),FLOOR())
    goldstack(3,6,14,(0,4.0,0),0,.4,3); goldstack(3,6,12,(0,5.2,0),0,.4,4)
    cap=torus(1.465,.03,(0,0,1.36),GLOW('ring',(1,.55,.08),3))
    anim(d,'rotation_euler',[(0,0),(int(n*.12),0),(int(n*.9),R(90)),(n,R(90))],2)
    area((2,-4,6),(0,0,0),650,3,(1,.95,.88)); area((-5,3,4),(0,0,.5),300,2,(.5,.7,1)); area((0,4.4,3.5),(0,4.4,0),140,1.5,(1,.8,.45))
    camera([(0,(2.6,-5.6,6.4),(0,.1,.4)),(1,(-1.2,-5.2,7.0),(0,.1,.4))],30,n)
def pov(n):
    new_scene((.04,.045,.06),.5); lobby(); frame(); d=drum(0)
    anim(d,'rotation_euler',[(0,R(12)),(int(n*.72),R(90)),(n,R(90))],2); point((0,-2.4,2.2),30,(.8,.9,1),.2)
    camera([(0,(0,-3.1,1.5),(0,0,1.25)),(1,(0,-2.7,1.5),(0,0,1.3))],25,n,shake=.006)
def seal(n):
    new_scene((.05,.06,.08),.6)
    d=cyl(1.45,2.4,(0,0,.86),mat('drum',(.60,.62,.65),.27,1,bump=.03,bscale=7),seg=128,bev=.02)
    fr=box((6,6,1.2),(0,0,-.6),mat('frame',(.34,.35,.36),.6,.25,noise=.25,nscale=1.5,bump=.2,bscale=10)); cut(fr,cyl(1.50,4,(0,0,0),seg=128)); apply(fr); bevel(fr,.03)
    torus(1.56,.035,(0,0,.005),mat('brass',(.75,.5,.2),.3,1))
    k=int(n*.22); anim(d,'location',[(0,.93),(3,.93),(k,.80),(n,.80)],2)
    for i in range(5):
        a=R(-90+(i-2)*24); x,y=math.cos(a),math.sin(a)
        box((.34,.36,.30),(x*2.02,y*2.02,.15),DARKSTEEL(),.03,(0,0,a)); b=cyl(.075,.7,(0,0,.18),mat('bolt',(.8,.8,.82),.16,1),rot=(0,R(90),a),seg=32,bev=.015)
        f0=int(n*(.50+.06*abs(i-2))); anim(b,'location',[(0,(x*2.2,y*2.2,.17)),(f0,(x*2.2,y*2.2,.17)),(f0+5,(x*1.72,y*1.72,.17)),(n,(x*1.72,y*1.72,.17))])
    area((-2.5,-3.5,3),(0,-1.4,.2),330,1.6,(1,.86,.66)); area((3.5,-2.5,2),(0,-1.4,.2),260,1.2,(.5,.7,1)); area((0,-5,.8),(0,-1,.5),90,2)
    camera([(0,(-1.3,-3.7,1.25),(0,-1.4,.22)),(1,(.75,-3.35,.95),(.1,-1.45,.2))],32,n)
def hall(n):
    new_scene((.05,.05,.06),.5)
    box((26,34,.1),(0,10,-.05),FLOOR()); box((26,.3,9),(0,24,4.5),CONCRETE()); 
    for s in (1,-1): box((.3,34,9),(s*9,10,4.5),CONCRETE())
    P=[goldstack(5,12,h,(0,0,-300-h),0,.35,h) for h in (16,22,28)]
    r=random.Random(2)
    for i in range(11):
        for j in range(12):
            if i==5: continue
            o=inst(r.choice(P),((i-5)*1.62,1+j*1.75,0),(0,0,R(90)*0)); o.scale=(1,1,r.choice([.8,1,1.25]))
    for i in range(4):
        for x in (-4.5,0,4.5): area((x,2+i*6,7.5),(x,2+i*6,0),420,2,(1,.86,.62))
    g=Human('man',(0,6.4,0),180,uid='g',hat='cap',shirt=(.06,.08,.16)); g.walk(0,n+2,.9)
    camera([(0,(0,-.6,1.2),(0,6,1.0)),(1,(0,-2.6,5.0),(0,8,.9))],24,n)
def guard(n):
    new_scene((.05,.06,.08),.6)
    box((8,8,.1),(0,0,-.05),FLOOR()); box((8,.2,4),(0,1.9,2),CONCRETE())
    for x in (-1.3,-.65,0,.65,1.3): goldstack(2,7,30,(x,1.25,0),0,.4,int(x*10)+30)
    g=Human('man',(.05,0,0),0,uid='g',hat='cap',shirt=(.06,.08,.16))
    for s in 'lr': g.rot('upperarm_'+s,(1,0,0),-18); g.rot('lowerarm_'+s,(1,0,0),-50); g.rot('lowerarm_'+s,(0,0,1),-38 if s=='l' else 38)
    g.key('head',[(0,(0,0,1),-38),(int(n*.35),(0,0,1),-38),(int(n*.6),(0,0,1),0),(n,(0,0,1),3)])
    area((-1.8,-2.2,2.6),(0,0,1.5),130,1.2,(1,.9,.78)); area((2.2,.3,2.4),(0,0,1.5),120,.8,(.5,.7,1)); area((0,.6,3.2),(0,1.2,.8),150,2,(1,.8,.45))
    camera([(0,(.35,-2.3,1.62),(0.02,0,1.42)),(1,(.10,-1.45,1.66),(0.04,0,1.58))],32,n,shake=.003)
def trolley(n):
    new_scene((.05,.05,.06),.5); vault(6)
    t=[box((.62,1.0,.06),(0,0,.28),DARKSTEEL(),.01),cyl(.02,.8,(-.28,-.5,.68),STEEL(),seg=12),cyl(.02,.8,(.28,-.5,.68),STEEL(),seg=12),cyl(.02,.6,(0,-.5,1.06),STEEL(),rot=(0,R(90),0),seg=12),goldstack(3,6,7,(0,.05,.31),R(90),.3,5)]
    for x in (-.25,.25):
        for y in (-.38,.38): t.append(cyl(.12,.05,(x,y,.12),mat('tyre',(.02,.02,.02),.7),rot=(0,R(90),0),seg=24))
    e=parent(t); e.rotation_euler=(0,0,math.pi)
    g=Human('man3',(0,5.95,0),0,uid='w',shirt=(.16,.22,.30),pants=(.05,.05,.06)); g.walk(0,n+2,.85,arms=False)
    for s in 'lr': g.rot('upperarm_'+s,(1,0,0),-30); g.rot('lowerarm_'+s,(1,0,0),-2); g.rot('lowerarm_'+s,(0,0,1),-12 if s=='l' else 12)
    for f in range(n+1): e.location=(0,4.98-.85*f/FPS,0); e.keyframe_insert('location',frame=f)
    camera([(0,(.35,-.1,1.0),(0,5,.85)),(1,(-.2,.3,1.45),(0,3.0,.85))],26,n,shake=.004)
