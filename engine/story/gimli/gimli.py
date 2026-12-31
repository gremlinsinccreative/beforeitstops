"""Before It Stops #14: The Gimli Glider, 1983. gimli.py W H SPP test|full SHOTS [fractions a/b/c]
Sets: dusk sky above a cloud deck, cockpit, cabin, night ramp, Manitoba lake + old air base turned racetrack.
White stick figures; the hero (Capt. Pearson) carries the only amber light (his panel lamp / the cockpit glow)."""
import sys,os,math,random,time,json
sys.path.insert(0,'/home/claude/bis/engine/story/caird')
from shack import *          # kit, Stick helpers, fogify, sky, terrain, crowd, camera ...
import shack
import numpy as np
from mathutils import noise
AMB=(1,.50,.14)
DUSK=dict(top=(.003,.008,.03),mid=(.03,.05,.12),hor=(.20,.15,.24))
def dusk(stars=400,moon=((-200,700,520),)):
    shack.FOGC[0]=(.07,.075,.13);sky(top=DUSK['top'],mid=DUSK['mid'],hor=DUSK['hor'],moon=moon,stars=stars)
def lights_dusk(k=1.):
    sun((R(-70),R(4),R(-100)),2.6*k,(1,.72,.62),1.5)          # very low sun from the west, pink-white
    sun((R(-40),R(-20),R(60)),.5*k,(.45,.6,1.0),2)             # cool sky fill
# ---------------- generic baked camera ----------------
def camfn(fn,N,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=30000;c.clip_start=.05
    o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop
    pq=None
    for f in range(-1,N+2):
        l,t=fn(f);o.location=Vector(l);aim(o,t)
        if pq is not None and pq.dot(o.rotation_quaternion)<0:o.rotation_quaternion.negate()
        pq=o.rotation_quaternion.copy();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if fstop:c.dof.focus_distance=(Vector(l)-Vector(t)).length if focus is None else focus(f);c.dof.keyframe_insert('focus_distance',frame=f)
    return o
def lerpv(a,b,u):return Vector(a).lerp(Vector(b),u)
# ---------------- the 767 (plain livery, no brand) ----------------
class Plane:
    def __init__(s,gear=1.0,nose=1.0,dent=False):
        bw=fm('pbody',(.70,.72,.75),.32,D=4000,metal=.15,bump=.04,bscale=3);bl=fm('pbelly',(.42,.44,.47),.4,D=4000,metal=.2)
        tl=fm('ptail',(.07,.08,.11),.35,D=4000);eg=fm('peng',(.55,.57,.6),.3,D=4000,metal=.5);dk=fm('pdark',(.02,.02,.025),.5,D=4000)
        P=[]
        # fuselage loft
        xs=np.r_[np.linspace(-24,-12,14),np.linspace(-11,16,10),np.linspace(16.8,24,16)];seg=28;V=[];F=[]
        def prof(x):
            if x>16.5:u=(x-16.5)/7.5;return 2.55*max(.015,1-u**2.2)**.5,-.5*u**1.5
            if x<-11.5:u=(-11.5-x)/12.5;return max(.18,2.55*(1-u)**.85),1.75*u**1.2
            return 2.55,0
        for x in xs:
            r,zc=prof(x)
            for k in range(seg):a=2*math.pi*k/seg;V.append((x,r*math.cos(a),zc+r*math.sin(a)*1.04))
        for i in range(len(xs)-1):
            for k in range(seg):j=(k+1)%seg;F.append((i*seg+k,i*seg+j,(i+1)*seg+j,(i+1)*seg+k))
        o=mesh('fus',V,F,bw,True);o.data.materials.append(bl)
        for p in o.data.polygons:
            c=sum((o.data.vertices[v].co for v in p.vertices),Vector())/4
            if c.z<-1.0 and -12<c.x<16:p.material_index=1
        P.append(o)
        # wing / tail surfaces: loft an airfoil between root and tip
        def surf(root,tip,c0,c1,t0,t1,m,vert=False):
            af=[(1,0),(.75,.045),(.45,.075),(.2,.08),(.05,.055),(0,0),(.05,-.03),(.2,-.04),(.45,-.035),(.75,-.02)]
            V=[];F=[]
            for (P0,c,t) in ((root,c0,t0),(tip,c1,t1)):
                for u,w in af:
                    if vert:V.append((P0[0]-u*c,P0[1]+w*c*t/0.08*.5,P0[2]))
                    else:V.append((P0[0]-u*c,P0[1],P0[2]+w*c*t/0.08*.5))
            n=len(af)
            for k in range(n):j=(k+1)%n;F.append((k,j,n+j,n+k))
            F.append(tuple(range(n)));F.append(tuple(range(2*n-1,n-1,-1)))
            return mesh('srf',V,F,m,True)
        for sg in (1,-1):
            P.append(surf((5.2,sg*2.4,-1.45),(-7.6,sg*23.6,.95),9.2,2.3,.14,.10,bw))
            P.append(surf((-18.2,sg*1.2,1.5),(-23.4,sg*9.0,2.2),4.6,1.6,.10,.08,bw))
            # engine nacelle + pylon + fan
            ex,ey,ez=4.6,sg*8.0,-2.75
            n_=cyl(1.42,4.6,(ex-1,ey,ez),eg,rot=(0,R(90),0),seg=40,r2=1.25);P.append(n_)
            P.append(cyl(1.22,.4,(ex+1.25,ey,ez),dk,rot=(0,R(90),0),seg=40))
            P.append(box((3.8,.35,1.6),(ex-1.2,ey,ez+1.4),bw,.1))
        P.append(surf((-15.2,0,2.3),(-22.6,0,11.6),7.6,3.2,.11,.09,tl,vert=True))
        # windows: cabin (cool, dim) and cockpit (amber = the hero is in there)
        cw=mat('cwin',(.55,.65,.8),.5,emit=.55);aw=mat('awin',(0,0,0),.5);p=next(x for x in aw.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(*AMB,1);p.inputs['Emission Strength'].default_value=3.2
        rnd=random.Random(3)
        for sg in (1,-1):
            for x in np.arange(-10,14.5,.95):
                if rnd.random()<.12:continue
                b=box((.22,.05,.32),(x,sg*2.52,.55),cw);P.append(b)
            for k,(x,z) in enumerate(((21.2,.55),(20.5,.62))):
                b=box((.62,.06,.32),(x,sg*(1.55+.35*k),z),aw,rot=(sg*R(-35),0,0));P.append(b)
        P.append(box((.5,1.5,.3),(21.85,0,.42),aw,rot=(0,R(28),0)))
        s.E=parent(P,(0,0,0))
        # gear on pivots (rotation about Y: 0 = down, 90 deg = stowed)
        tyre=fm('tyre',(.02,.02,.022),.8,D=4000);st=fm('strut',(.5,.52,.55),.3,D=4000,metal=.8)
        s.piv={}
        for key,loc,nw in (('L',(0,4.6,-1.6),2),('R',(0,-4.6,-1.6),2),('N',(18.6,0,-1.9),1)):
            pv=bpy.data.objects.new('pv',None);bpy.context.collection.objects.link(pv);pv.location=loc;pv.parent=s.E;pv.rotation_mode='XYZ'
            L=1.9 if key!='N' else 1.7;q=[cyl(.14,L,(0,0,-L/2),st,seg=12)]
            for a in ((-.6,.6) if nw==2 else (0,)):
                for b in (-.45,.45):q.append(cyl(.58,.36,(a,b,-L),tyre,rot=(R(90),0,0),seg=24))
            for x in q:x.parent=pv
            s.piv[key]=pv
        s.set_gear(0,gear,nose)
    def set_gear(s,f,g,nz):
        for k,pv in s.piv.items():
            v=nz if k=='N' else g;pv.rotation_euler=(0,R(95*(1-v))*(1 if k=='N' else -1),0);pv.keyframe_insert('rotation_euler',frame=f)
    def at(s,f,loc,rot=(0,0,0)):
        s.E.location=loc;s.E.rotation_euler=rot;s.E.keyframe_insert('location',frame=f);s.E.keyframe_insert('rotation_euler',frame=f)
    def w(s,v):  # local point -> world (after frame_set)
        return s.E.matrix_world@Vector(v)
# ---------------- sets ----------------
def clouds(z=-650,size=14000,amp=140,seed=2):
    m=fm('cloud',(.62,.64,.75),1.0,D=9000,bump=.5,bscale=.02)
    def fn(x,y):
        v=fbm((x/1400.,y/1400.,seed),5);w=abs(noise.noise(Vector((x/500.,y/500.,seed+3))))
        return z+amp*(v*1.2+.6*w)
    o=terrain(fn,-size/2,size/2,-size/2,size/2,240,240,m,'cl');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));return o
def land(z=0,size=30000,lakex=1800):
    """Manitoba: dark forest and fields, Lake Winnipeg to the east (+x)"""
    gm=fm('grass',(.045,.075,.035),.95,D=14000,noise=.7,nscale=.0012,bump=.6,bscale=.4,col2=(.035,.05,.03),detail=4)
    def fn(x,y):
        d=lakex+380*fbm((y/1700.,0,4),3)-x;fl=min(1,max(0,(math.hypot(x,y)-1200)/1500))
        return z+fbm((x/900.,y/900.,1))*6*fl*(1 if d>0 else 0)+min(0,d)*.06
    terrain(fn,-size/2,lakex+2500,-size/2,size/2,240,240,gm,'land')
    wt=fm('lake',(.02,.035,.06),.45,D=20000,spec=.7,bump=.05,bscale=.3);box((size,size,1),(lakex+size/2-900,0,z-1.6),wt,name='lake')
def base(z=0):
    """old RCAF base: two crossing runways; racetrack on the west runway"""
    cm=fm('rwy',(.34,.34,.35),.85,D=14000,noise=.3,nscale=.08,bump=.2,bscale=.5)
    box((2000,46,.3),(0,0,z+.15),cm,name='rw1');box((1700,46,.3),(150,0,z+.14),cm,rot=(0,0,R(58)),name='rw2')
    lm=mat('lines',(.75,.75,.72),.6)
    for x in np.arange(-950,950,60):box((30,.9,.05),(x,0,z+.32),lm)
    return cm
CARS=[]
def cars(n,cx,cy,sx,sy,seed=4,face=90,z=0,lit=.6):
    r=random.Random(seed);cols=[(.5,.07,.05),(.08,.12,.25),(.6,.6,.58),(.1,.1,.1),(.25,.28,.2)]
    hl=mat('hl',(.9,.93,1),.5,emit=6*lit);tl_=mat('tl',(.9,.05,.03),.5,emit=2.5*lit)
    for i in range(n):
        x=cx+r.uniform(-sx,sx);y=cy+r.uniform(-sy,sy);h=R(face+r.uniform(-25,25));c=fm(f'car{i%5}',cols[i%5],.3,D=3000,metal=.6)
        P=[box((4.4,1.8,.75),(0,0,.55),c,.15),box((2.3,1.6,.6),(-.3,0,1.15),c,.15)]
        for sgy in (-.6,.6):P+=[box((.06,.3,.15),(2.22,sgy,.7),hl),box((.06,.3,.12),(-2.22,sgy,.75),tl_)]
        e=parent(P,(x,y,z));e.rotation_euler=(0,0,h);CARS.append(e)
def tents(n,cx,cy,sx,sy,seed=5,z=0):
    r=random.Random(seed);cs=[(.15,.25,.35),(.35,.12,.10),(.25,.3,.2),(.5,.5,.48)]
    for i in range(n):
        c=fm(f'tent{i%4}',cs[i%4],.9,D=3000);s_=r.uniform(1.6,2.6);o=cyl(s_,s_*.9,(cx+r.uniform(-sx,sx),cy+r.uniform(-sy,sy),z+s_*.45),c,seg=4,r2=.02);o.rotation_euler=(0,0,r.uniform(0,1.5))
    for i in range(n//2):point((cx+r.uniform(-sx,sx),cy+r.uniform(-sy,sy),z+1.2),40,(.8,.85,1),.3)
def karts(z=0):
    c=fm('kart',(.6,.6,.62),.3,D=3000,metal=.5);K=[]
    for i in range(3):
        P=[box((1.8,1.1,.35),(0,0,.3),c,.08),box((.4,.9,.08),(-.9,0,.55),MATS['pdark'] if 'pdark' in MATS else c)]
        e=parent(P,(0,0,z));K.append(e)
    return K
# ---------------- interiors ----------------
def cockpit():
    """origin at cockpit floor centre, nose = +x. Captain left seat (+y)."""
    pn=mat('panel',(.035,.037,.042),.6,bump=.05,bscale=40);fr=mat('frame',(.18,.19,.21),.5);st=mat('seat',(.08,.08,.09),.8,bump=.2,bscale=30)
    box((3.4,2.6,.08),(0,0,0),mat('cfloor',(.05,.05,.055),.8));box((.9,2.4,.9),(1.55,0,.55),pn,.03)        # pedestal / lower panel
    box((.35,2.3,.42),(1.35,0,1.12),pn,.02,rot=(0,R(-25),0))                                               # main panel
    box((.6,2.4,.12),(1.45,0,1.38),fr,.04)                                                                  # glare shield
    box((1.0,.5,.25),(.65,0,.62),pn,.02)                                                                    # throttle quadrant
    for sg in (1,-1):
        box((.12,.12,1.1),(1.95,sg*.75,1.95),fr,.02,rot=(sg*R(-12),R(-25),0));box((.1,.1,1.0),(1.7,sg*1.2,1.85),fr,.02,rot=(sg*R(-30),R(-15),0))
        box((3.4,.1,1.2),(0,sg*1.32,.6),mat('cwall',(.10,.105,.115),.8,bump=.1,bscale=12))
        box((2.4,.1,.6),(-.3,sg*1.25,2.0),MATS['cwall'],rot=(sg*R(30),0,0))
        box((.55,.55,.12),(0,sg*.55,.45),st,.05);box((.12,.55,.75),(-.28,sg*.55,.85),st,.05,rot=(0,R(-10),0))
        # yoke
        cyl(.03,.55,(.62,sg*.55,.55),fr,seg=10);torus(.13,.02,(.58,sg*.55,.86),fr,rot=(0,R(90),0))
    box((3.4,2.6,.08),(0,0,2.45),MATS['cwall'])
    box((.5,2.4,.08),(2.2,0,1.55),fr)   # lower sill outside the windscreen
    # cool screens (go dark)
    scr=[];sm=mat('scr',(.35,.55,.85),.4,emit=2.2)
    for y in (.8,.35,-.35,-.8):
        b=box((.04,.28,.22),(1.155,y,1.13),sm,rot=(0,R(-25),0));scr.append(b)
    # amber warning lamp in front of the captain = the hero's light
    lamp=box((.05,.07,.05),(1.24,.62,1.33),mat('lampa',(0,0,0),.5));p=next(x for x in MATS['lampa'].node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(*AMB,1);p.inputs['Emission Strength'].default_value=12
    L=point((.45,.3,1.55),40,AMB,.05)
    return scr,lamp,L
def pilots(f,cap,fo,work=0):
    a=(1.18+.04*math.sin(f/24*2.1),.42);b=(1.15+.05*math.sin(f/24*1.7+1),.45)
    sit(cap,f,-.05,.55,0,.52,0,arm=a,arm2=b,lean=.12+.03*math.sin(f/24*1.3),bob=.01)
    sit(fo,f,-.05,-.55,0,.52,1,arm=(1.2,.4) if not work else (1.5+.3*math.sin(f*.3),.3),arm2=(1.1,.5),lean=.14,bob=.01)
def cabin(rows=11):
    """tube interior, origin floor centre, nose +x"""
    wm=mat('cab',(.30,.31,.33),.7,bump=.05,bscale=10);V=[];F=[];seg=36;xs=np.linspace(-14,4,2)
    for x in xs:
        for k in range(seg):a=2*math.pi*k/seg;V.append((x,2.45*math.cos(a),1.0+2.45*math.sin(a)))
    for k in range(seg):j=(k+1)%seg;F.append((k+seg,j+seg,j,k))
    mesh('tube',V,F,wm,True)
    box((18,4.4,.1),(-5,0,0),mat('carpet',(.06,.06,.08),.95,bump=.3,bscale=60))
    sm=mat('cseat',(.08,.10,.16),.85,bump=.2,bscale=40);C=[]
    win=mat('cabw',(.25,.32,.45),.5,emit=1.2)
    for i in range(rows):
        x=2.5-i*.82
        for y in (-1.75,-1.27,-.48,0,.48,1.27,1.75):
            box((.5,.44,.1),(x,y,.48),sm,.03);box((.12,.44,.72),(x-.25,y,.88),sm,.03,rot=(0,R(-8),0))
            C.append((x,y,i))
        for sg in (1,-1):box((.05,.24,.34),(x-.1,sg*2.25,1.45),win,rot=(sg*R(-20),0,0))
    for x in np.arange(3,-14,-1.8):box((.6,.08,.03),(x,0,.06),mat('floorl',(.7,.8,1),.5,emit=3))  # floor path lights
    box((18,.5,.05),(-5,1.05,2.85),mat('bin',(.2,.21,.23),.6));box((18,.5,.05),(-5,-1.05,2.85),MATS['bin'])
    return C
# ---------------- shots ----------------
SHOTS=dict(s01=72,s02=60,s03=72,s04=72,s05=60,s06=72,s07=72,s08=60,s09=72,s10=60,s11=72,s12=72,s13=72)
PRE={};HERO={};NOSE={}
V_=95.0
def sky_shot(n,N):
    dusk(stars=700);lights_dusk();clouds()
    pl=Plane(gear=0,nose=0)
    for f in range(-1,N+2):
        t=f/24;x=V_*t
        if n=='s01':pl.at(f,(x,0,-2.5*t),(R(-1.5),R(-1.2),0))
        else:pl.at(f,(x,0,0),(R(1.5),R(-.5),0))
    if n=='s01':
        k=[(0,(46,-92,-20),(2,0,7)),(1,(22,-84,-16),(0,0,7))]
    else:
        k=[(0,(-10,90,-14),(-1,0,7)),(1,(18,96,-18),(1,0,7))]
    def fn(f):
        u=ease(f/N);t=f/24;off=Vector((V_*t,0,(-2.5*t if n=='s01' else 0)))
        return lerpv(k[0][1],k[1][1],u)+off,lerpv(k[0][2],k[1][2],u)+off
    camfn(fn,N,30,5.6)
    HERO[n]=lambda f:pl.w((21.3,1.0,.6))
def cockpit_shot(n,N):
    dusk(stars=900);lights_dusk(.6);clouds(z=-700)
    scr,lamp,L=cockpit();cap=P_('h');fo=P_('w')
    area((3,0,2.6),(0,0,1),35,1.5,(.45,.6,1.))
    for f in range(-1,N+2):
        pilots(f,cap,fo,work=(n=='s02'))
        pw=(.65+.35*abs(math.sin(f/24*math.pi*1.6)))
        L.data.energy=40*pw;L.data.keyframe_insert('energy',frame=f)
        for i,b in enumerate(scr):
            on=not(n=='s02' and f>14+4*i and not(f in (18+4*i,19+4*i)))
            if n=='s05':on=(i%2==0)
            b.hide_render=not on;b.keyframe_insert('hide_render',frame=f)
    if n=='s02':camfn(lambda f:(lerpv((-1.75,-.75,2.05),(-1.4,-.6,1.95),ease(f/N)),lerpv((1.4,.25,1.0),(1.4,.25,1.0),f/N)),N,19,2.8)
    else:camfn(lambda f:(lerpv((1.05,-.35,1.32),(.95,-.25,1.3),ease(f/N)),lerpv((-.05,.55,1.12),(-.05,.55,1.14),f/N)),N,24,2.2)
    HERO[n]=lambda f:Vector((1.24,.62,1.33))
def ramp_shot(n,N):
    shack.FOGC[0]=(.02,.025,.04);sky(top=(.001,.002,.008),mid=(.01,.015,.035),hor=(.05,.05,.07),moon=(),stars=200)
    cm=fm('apron',(.14,.14,.15),.6,D=500,noise=.3,nscale=.15,bump=.15,bscale=1.5);box((900,900,.2),(0,0,-.1),cm)
    for x in np.arange(-200,200,12):box((6,.3,.03),(x,-30,.01),mat('ylw',(.55,.55,.5),.6))
    pl=Plane(gear=1,nose=1)
    for f in range(-1,N+2):pl.at(f,(0,0,4.1))
    # terminal block behind, cool floodlights
    tm=fm('term',(.12,.13,.15),.7,D=500);box((160,30,14),(-20,60,7),tm)
    for x in range(-90,70,8):box((5,.2,3),(x,44.9,7),mat('twin',(.6,.7,.85),.5,emit=1.5))
    for x in (-40,30):cyl(.25,22,(x,40,11),tm,seg=8);area((x,40,22),(x*.3,8,0),4500,4,(.75,.85,1.))
    area((10,-30,20),(0,0,3),2500,10,(.5,.6,.9));area((-1,10.6,9),(-1,10.6,3.7),300,1.5,(.8,.85,1.))
    # fuel truck under the left wing + a man with a dipstick on the wing
    tk=fm('trk',(.45,.46,.5),.35,D=500,metal=.5);cb=fm('trkc',(.12,.25,.45),.4,D=500)
    T=[box((3,2.4,2.6),(4.2,0,1.6),cb,.15),cyl(1.2,7,(-1.2,0,2.0),tk,rot=(0,R(90),0),seg=24)]
    for x in (-3.6,-1.5,3.8):
        for y in (-1.15,1.15):T.append(cyl(.5,.4,(x,y,.5),MATS['tyre'],rot=(R(90),0,0),seg=16))
    e=parent(T,(2,13.5,0));e.location=(4,26.5,0)
    hose=rope([(0,12.4,2.0),(-.5,11,1.0),(-1,9.5,3.0)],.06,fm('hose',(.03,.03,.03),.7))
    A=P_('y');B=P_('z');dip=cyl(.02,1.6,(0,0,0),mat('dip',(.7,.7,.72),.3,1),seg=8)
    for f in range(-1,N+2):
        stand(A,f,-1.5,10.6,-90,3.68,lean=.35+.15*math.sin(f/24*2),arm=(.9+.4*math.sin(f/24*2),.3),arm2=(.9,.6))
        stand(B,f,-5.5,16.5,-60,0,lean=.05,arm=(.6+.1*math.sin(f/24),.6))
        h=A.hand['r'];dip.location=h-Vector((0,0,.6));dip.keyframe_insert('location',frame=f)
    camfn(lambda f:(lerpv((8.5,22,2.6),(7,20.5,2.8),ease(f/N)),lerpv((-1.5,11,3.4),(-1.5,11,3.6),ease(f/N))),N,24,5)
    HERO[n]=None
def cabin_shot(n,N):
    new_scene((.0,.0,.0));shack.FOGC[0]=(.005,.006,.01)
    C=cabin();rnd=random.Random(7);P=[]
    ks='xyz'
    for x,y,i in C:
        if rnd.random()<.12:continue
        p=Stick(ks[len(P)%3]);P.append((p,x,y,i))
    area((0,0,3.2),(0,0,0),120,6,(.55,.65,.85),sy=1.2);area((-8,0,3.2),(-8,0,0),90,6,(.5,.6,.8),sy=1.2)
    for f in (0,N):
        for k,(p,x,y,i) in enumerate(P):
            sit(p,f,x-.08,y,0,.55,k,lean=.18+.06*math.sin(k*1.7),arm=(.6+.2*math.sin(k),.9),arm2=(.6,.9),bob=.0)
    camfn(lambda f:(lerpv((3.4,.15,1.95),(2.6,.05,1.85),ease(f/N)),lerpv((-8,-.1,.95),(-8,0,1.0),f/N)),N,22,3.5,lambda f:3.5)
    HERO[n]=None
GZ=0
def low_shot(n,N):
    """plane over Manitoba (s06), approach view (s07), gear (s08)"""
    dusk(stars=250,moon=((-900,1600,700),));lights_dusk(1.1);land();base();shack.FOGC[0]=(.10,.10,.16)
    cars(40,-300,60,140,14,lit=1);tents(14,-280,75,120,10)
    alt={'s06':1500,'s07':420,'s08':500}[n];x0={'s06':700,'s07':-2600,'s08':-3600}[n]
    pl=Plane(gear=0 if n!='s08' else 0,nose=0);dz={'s06':-28,'s07':-12,'s08':-8}[n]
    sg=-1 if n=='s07' else 1;x0=-x0 if n=='s07' else x0
    for f in range(-1,N+2):
        t=f/24;pl.at(f,(x0+sg*V_*t,0 if n=='s07' else 30,alt+dz*t),(R(4 if n=='s06' else 0),R(-2.5),R(180) if n=='s07' else 0))
    if n=='s08':
        for f in range(-1,N+2):
            g=ease((f-4)/22);nz=min(.5,ease((f-14)/22))-(.05*math.sin((f-36)*.9)*math.exp(-(f-36)*.12) if f>36 else 0)
            pl.set_gear(f,g,nz)
    def fn(f):
        t=f/24;o=Vector((x0+sg*V_*t,0 if n=='s07' else 30,alt+dz*t));u=ease(f/N)
        if n=='s06':return o+lerpv((-55,-80,40),(-30,-72,30),u),o+Vector((8,0,-14))
        if n=='s07':return o+lerpv((70,6,24),(58,5,20),u),Vector((-900,0,-40))
        return o+lerpv((32,-17,-8.5),(30,-15,-8.2),u),o+Vector((13,0,-3.8))
    camfn(fn,N,{'s06':30,'s07':30,'s08':24}[n],4 if n=='s08' else None)
    HERO[n]=lambda f:pl.w((21.3,1.0,.6))
def ground_shot(n,N):
    dusk(stars=350,moon=((-900,1600,700),));lights_dusk(1.0);land();base();shack.FOGC[0]=(.10,.10,.16)
    cars(46,-80,62,190,16,seed=8,lit=1);cars(14,-40,-60,140,8,seed=9,face=-90,lit=1);cars(9,-150,37,22,2,seed=12,face=0,lit=1);tents(18,-60,80,160,12)
    K=karts();zf=lambda x,y:.3
    crowd_spread={'s09':(14,3),'s10':(12,3)}
    pl=Plane(gear=1,nose=.5)
    if n=='s09':
        C=crowd(30,-170,32,seed=3,spread=(14,3),face=-90);C2=crowd(12,-140,-31,seed=6,spread=(10,2),face=90)
        for f in range(-1,N+2):
            t=f/24;w=f>26
            for p,x,y,fc,i in C+C2:
                if w and i%3!=2:stand(p,f,x,y,fc+60 if y>0 else fc-60,.3,lean=-.25,arm=(2.6+.15*math.sin(f*.4+i),.2) if i%2 else None)
                else:stand(p,f,x,y,fc,.3,lean=.04,arm=(.1,.3))
            for k,e in enumerate(K):e.location=(-260+t*(26+k*3)+k*14,(k-1)*6,.3);e.keyframe_insert('location',frame=f)
            pl.at(f,(420-V_*.95*t,0,42-5*t),(0,R(-2),R(180)))
        camfn(lambda f:(lerpv((-200,35,1.75),(-195,34.5,1.85),ease(f/N)),lerpv((300,-12,40),(300,-12,52),ease(f/N))),N,24,5.6,lambda f:22)
        HERO[n]=lambda f:pl.w((21.3,1.0,.6))
    if n=='s10':
        C=crowd(26,-48,29,seed=4,spread=(14,4),face=-90)
        for f in range(-1,N+2):
            t=f/24
            for p,x,y,fc,i in C:
                run=f>12;ph=walkph(f,2.6,1.5)
                stand(p,f,x-(t*3.5 if run else 0),y+(t*4 if run else 0),fc+70,.3,ph+i if run else 0,.9 if run else 0,.25 if run else 0)
            pl.at(f,(170-85*t,0,30-7*t),(0,R(-3),R(180)))
        camfn(lambda f:(lerpv((-70,36,1.7),(-71,35,1.8),f/N),Vector((170-85*f/24,0,30-7*f/24))+Vector((-6,0,2))),N,20,5)
        HERO[n]=lambda f:pl.w((21.3,1.0,.6))
def touchdown_shot(n,N):
    dusk(stars=350,moon=((-900,1600,700),));lights_dusk(1.0);land();base();shack.FOGC[0]=(.10,.10,.16)
    cars(40,-80,62,190,16,seed=8,lit=1);tents(16,-60,80,160,12)
    pl=Plane(gear=1,nose=.45)
    if n=='s11':
        C=crowd(18,-200,40,seed=5,spread=(12,3),face=-90)
        for p,x,y,fc,i in C:stand(p,0,x,y,fc+40,.3,lean=-.1)
        X=[]
        for f in range(-1,N+2):
            t=f/24;s_=min(t,2.6);x=180-(62*s_-9*s_*s_)
            pit=R(5.5)*(1-ease((f-14)/16));z=2.9+ (0 if f>8 else (8-f)*.12)-(pit*0)
            pl.at(f,(x,-4,z-2.2*(1-ease((f-14)/16))*0),(0,pit*-1 if False else -pit+R(5.5)*0,R(180)))
            X.append(x)
        # nose angle: after f14 the nose is on the ground -> pitch down
        for f in range(-1,N+2):
            k=ease((f-12)/14);pl.E.rotation_euler=(0,R(-1.5)+R(5.8)*k,R(180));pl.E.keyframe_insert('rotation_euler',frame=f)
            l=pl.E.location.copy();pl.E.location.z=4.1+(max(0,10-f)*.12);pl.E.location.x=X[f+1];pl.E.keyframe_insert('location',frame=f)
        camfn(lambda f:(lerpv((70,38,2.2),(64,36,2.6),ease(f/N)),Vector((X[f+1]-6,-4,1.5))),N,24,5,lambda f:max(10,(Vector((70,38,2.2))-Vector((X[f+1],-4,1.5))).length))
        NOSE[n]=lambda f:pl.w((22.2,0,-2.4))
    if n=='s12':
        for f in range(-1,N+2):pl.at(f,(40,-4,4.1),(0,R(4.3),R(180)))
        sl=fm('slide',(.55,.57,.6),.4,D=3000);o=box((6,2.2,.15),(40+11,-4-4.6,1.6),sl,.1,rot=(R(32),0,R(10)))
        C=crowd(30,-10,34,seed=7,spread=(30,4),face=-90);E=crowd(14,52,-16,seed=11,spread=(9,4),face=-90)
        for f in range(-1,N+2):
            t=f/24
            for p,x,y,fc,i in C:stand(p,f,x,y,fc+30,.3,lean=-.05,arm=(2.5+.2*math.sin(f*.5+i),.25) if i%3==0 else None,arm2=(2.4,.3) if i%5==0 else None)
            for p,x,y,fc,i in E:
                ph=walkph(f,1.4);stand(p,f,x-3+t*1.2,y-t*1.6,-60,.3,ph+i,.5,.08)
        camfn(lambda f:(lerpv((-8,-40,6),(4,-46,5),ease(f/N)),lerpv((38,-4,4),(40,-4,4),f/N)),N,24,7)
    HERO[n]=lambda f:pl.w((21.3,1.0,.6))
def build(n):
    N=SHOTS[n];PRE.clear();BB.clear();WAVES.clear();SEA.clear();CARS.clear();HERO.clear();NOSE.clear()
    if n in('s01','s13'):sky_shot(n,N)
    elif n in('s02','s05'):cockpit_shot(n,N)
    elif n=='s03':ramp_shot(n,N)
    elif n=='s04':cabin_shot(n,N)
    elif n in('s06','s07','s08'):low_shot(n,N)
    elif n in('s09','s10'):ground_shot(n,N)
    else:touchdown_shot(n,N)
    return N
def project(N,n):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={'t':[],'nose':[]}
    for f in range(N):
        s.frame_set(f)
        h=HERO.get(n);out['t'].append([round(q,5) for q in W(s,s.camera,h(f))]+[1] if h else [0,0,-1,0])
        k=NOSE.get(n);out['nose'].append([round(q,5) for q in W(s,s.camera,k(f))] if k else [0,0,-1])
    json.dump(out,open(f'fr/{n}.json','w'))
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);test=sys.argv[4]=='test';os.makedirs('fr',exist_ok=True);os.makedirs('te',exist_ok=True)
    for n in sys.argv[5].split(','):
        N=build(n);setup_render(w,h,spp);s=bpy.context.scene;s.render.use_persistent_data=False
        for o in s.objects:
            if o.type=='LIGHT' and o.data.type=='AREA':o.visible_glossy=False
        s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
        if not test:project(N,n)
        frs=[min(N-1,int(float(q)*N)) for q in sys.argv[6].split('/')] if test else [f for f in range(N) if f%int(os.environ.get('STEP','1'))==int(os.environ.get('OFF','0'))]
        for f in frs:
            o=os.path.abspath(f'te/{n}_{f:03d}.jpg' if test else f'fr/{n}_{f:03d}.jpg')
            if not test and os.path.exists(o):continue
            t=time.time();s.frame_set(f);s.render.filepath=o;bpy.ops.render.render(write_still=True);print('T',n,f,round(time.time()-t,1),flush=True)
