"""BIS #11 Carpathia 1912. Stick-figure true story on a night sea.
python3 carp.py W H SPP test|full SHOTS [fracs a/b/c]
Sets: EXT (sea, ship, icebergs, lifeboats), BOIL (boiler room), WRECK (seabed). Sprites from sim.c in spr/."""
import sys,os,math,random,time,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
HERE=os.path.dirname(os.path.abspath(__file__)); SPR=HERE+'/spr/'
SHOTS=dict(s01=72,s02=60,s03=72,s04=64,s05=72,s06=48,s07=72,s08=72,s09=60,s10=72,s11=60,s12=72,s13=84,s14=72)
FOG=[(.010,.022,.048)]
V=8.7/24  # 17 knots in m per frame
# ---------------- fog on every material ----------------
def fogify(D=260,col=None):
    col=col or FOG[0]
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(('bb','lan','star','moon','fl','port_')): continue
        n=m.node_tree.nodes;l=m.node_tree.links
        out=next((x for x in n if x.type=='OUTPUT_MATERIAL'),None)
        if out is None or not out.inputs[0].links: continue
        src=out.inputs[0].links[0].from_socket
        cd=n.new('ShaderNodeCameraData');q=n.new('ShaderNodeMath');q.operation='DIVIDE';l.new(cd.outputs['View Distance'],q.inputs[0]);q.inputs[1].default_value=-D
        e=n.new('ShaderNodeMath');e.operation='EXPONENT';l.new(q.outputs[0],e.inputs[0])
        s=n.new('ShaderNodeMath');s.operation='SUBTRACT';s.inputs[0].default_value=1;l.new(e.outputs[0],s.inputs[1])
        mn=n.new('ShaderNodeMath');mn.operation='MINIMUM';l.new(s.outputs[0],mn.inputs[0]);mn.inputs[1].default_value=.93
        em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(*col,1);em.inputs[1].default_value=1.0
        mx=n.new('ShaderNodeMixShader');l.new(mn.outputs[0],mx.inputs[0]);l.new(src,mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0])
def skyramp(stops):
    w=bpy.context.scene.world;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background']
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB')
    e=r.color_ramp.elements;e[0].position,e[0].color=stops[0][0],(*stops[0][1],1);e[1].position,e[1].color=stops[-1][0],(*stops[-1][1],1)
    for p,c in stops[1:-1]: x=e.new(p);x.color=(*c,1)
    l.new(sp.outputs[2],r.inputs[0]);l.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1;return r
def stars(n=1100,seed=9,e=1.4):
    V_=[];F=[];r2=random.Random(seed)
    for i in range(n):
        az=r2.uniform(0,6.283);el=math.asin(r2.uniform(.03,.99));D=900;q=r2.choice((.6,.8,1.1,1.6))*(1+2*(r2.random()<.03));c=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));a1=c.cross(Vector((0,0,1))).normalized();a2=c.cross(a1)
        k=len(V_);V_+=[c*D+a1*q,c*D+a2*q,c*D-a1*q,c*D-a2*q];F.append((k,k+1,k+2,k+3))
    o=mesh('stars',V_,F,mat('star',(.75,.85,1),1,emit=e));o.visible_shadow=False;return o
# ---------------- sprites (fluid sim) ----------------
BB=[]
def bb(kind,loc,h,off=0,e=1.0,tint=(1,1,1),face=None,alpha=1.0,nfr=120,dark=False):
    im=bpy.data.images.load(f'{SPR}{kind}_000.png',check_existing=False);im.source='SEQUENCE';w=h*im.size[0]/im.size[1]
    o=mesh('bb',[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(0,1,2,3)],loc=loc);uv=o.data.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    m=bpy.data.materials.new('bb%d'%len(BB));m.use_nodes=True;n_=m.node_tree.nodes;l=m.node_tree.links;n_.clear()
    t=n_.new('ShaderNodeTexImage');t.image=im;t.extension='CLIP';u=t.image_user;u.frame_duration=nfr;u.frame_offset=-1;u.use_cyclic=True;u.use_auto_refresh=True;u.frame_start=-480-int(off)
    em=n_.new('ShaderNodeEmission');tr=n_.new('ShaderNodeBsdfTransparent');mx=n_.new('ShaderNodeMixShader');ou=n_.new('ShaderNodeOutputMaterial')
    mu=n_.new('ShaderNodeMixRGB');mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;mu.inputs[2].default_value=(*tint,1);l.new(t.outputs[0],mu.inputs[1]);l.new(mu.outputs[0],em.inputs[0]);em.inputs[1].default_value=e
    am=n_.new('ShaderNodeMath');am.operation='MULTIPLY';l.new(t.outputs[1],am.inputs[0]);am.inputs[1].default_value=alpha
    l.new(am.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs[0]);o.data.materials.append(m)
    o.visible_diffuse=False;o.visible_shadow=False;o.visible_glossy=False
    if face is not None: o.rotation_euler=(0,0,face)
    BB.append(o);return o
def face_cam():
    c=bpy.context.scene.camera
    for o in BB:
        if o.rotation_euler.z==0:
            k=o.constraints.new('LOCKED_TRACK');k.target=c;k.track_axis='TRACK_NEGATIVE_Y';k.lock_axis='LOCK_Z'
# ---------------- ship (Carpathia-like: one funnel, four masts) ----------------
HL=78;DK=11.0
def hull_mesh(m,L=HL,B=10.5,Hh=DK,sheer=1.8,zb=-7,name='hull'):
    xs=np.linspace(-L,L,60);V_=[];F=[];ring=12
    for x in xs:
        u=x/L;w=B*(1-max(0,u-.55)**1.6/(.45**1.6))*.995 if u>.55 else B*(1-max(0,-u-.75)**2/(.25**2)*.55)
        w=max(w,.05);top=Hh+sheer*(u*u)*(1.2 if u>0 else .8)
        for k in range(ring):
            a=k/(ring-1);ang=math.pi*a;y=-math.cos(ang)*w;z=top-(top-zb)*math.sin(ang)**.35 if 0<a<1 else top
            if 0<a<1: y=-math.cos(ang)*w*(1-.12*math.sin(ang)**6);
            V_.append((x,y,z))
    for i in range(len(xs)-1):
        for k in range(ring-1): F.append((i*ring+k,(i+1)*ring+k,(i+1)*ring+k+1,i*ring+k+1))
    F.append(tuple(range(ring))[::-1]);F.append(tuple((len(xs)-1)*ring+k for k in range(ring)))
    return mesh(name,V_,F,m,True)
def ship(loc=(0,0,0),rot=0,broken=False,lit=True):
    P=[];hm=mat('hull',(.035,.038,.045),.45,noise=.25,nscale=.3,bump=.08,bscale=2)
    P.append(hull_mesh(hm))
    wt=mat('white',(.62,.62,.60),.6,noise=.2,nscale=1.5,bump=.1,bscale=4);dk=mat('deck',(.22,.17,.12),.8,noise=.4,nscale=4,bump=.2,bscale=25)
    P.append(box((150,19.6,.3),(0,0,DK+.05),dk))
    P.append(box((150,.15,1.1),(0,9.85,DK+.6),wt));P.append(box((150,.15,1.1),(0,-9.85,DK+.6),wt))
    for x0,x1,z0,h,w in ((-34,26,DK,3.2,16),(-26,22,DK+3.2,3.0,14),(10,24,DK+6.2,3.0,11)):
        P.append(box((x1-x0,w,h),((x0+x1)/2,0,z0+h/2),wt,.05))
    P.append(box((4,25,.35),(22.5,0,DK+9.3),dk))     # bridge wings
    for s in (-1,1):
        P.append(box((4,.07,.07),(22.5,s*12.4,DK+10.5),wt));P.append(box((4,.05,.05),(22.5,s*12.4,DK+10.0),wt))
        for xx in np.arange(20.6,24.5,.65): P.append(box((.06,.06,1.05),(xx,s*12.4,DK+9.95),wt))
    fn=mat('funnel',(.42,.10,.05),.55,noise=.2,nscale=2);bk=mat('fblack',(.015,.015,.018),.5)
    P.append(cyl(3.0,15,(-6,0,DK+6.2+7.5),fn,seg=40));P.append(cyl(3.05,3.2,(-6,0,DK+6.2+15-1.6),bk,seg=40))
    for i in range(5): P.append(torus(3.04,.09,(-6,0,DK+8+i*2.4),bk))
    ms=mat('mast',(.24,.17,.11),.6)
    for x,h in ((52,30),(30,32),(-38,30),(-60,28)): P.append(cyl(.35,h,(x,0,DK+h/2),ms,seg=12,r2=.16));P.append(cyl(.12,9,(x,0,DK+h*.72),ms,rot=(R(90),0,0),seg=8))
    rp=mat('rig',(.05,.05,.05),.8)
    def line(a,b,r=.05):
        a,b=Vector(a),Vector(b);d=b-a;o=cyl(r,d.length,(a+b)/2,rp,seg=6);o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return o
    P+=[line((52,0,DK+30),(30,0,DK+32)),line((30,0,DK+32),(-38,0,DK+30)),line((-38,0,DK+30),(-60,0,DK+28)),line((52,0,DK+30),(HL+1.5,0,DK+2.5)),line((-60,0,DK+28),(-HL+1,0,DK+2))]
    for x in (52,30,-38,-60):
        for s in (-1,1):P.append(line((x,0,DK+22),(x-4,s*9.6,DK+1)))
    # lifeboats on davits
    lb=mat('lboat',(.55,.55,.52),.6)
    for x in (-28,-20,-12,0,8,16):
        for s in (-1,1): o=box((6.5,1.8,1.1),(x,s*7.2,DK+7.0),lb,.4);P.append(o)
    # portholes: cold, dim (the only amber light belongs to the hero)
    pm=mat('port_',(.55,.68,.85),.5,emit=.55 if lit else 0)
    V_=[];F=[]
    for row,z in ((0,DK-2.2),(1,DK-4.4)):
        for x in np.arange(-60,62,3.1):
            if random.Random(int(x*10+row)).random()<.45: continue
            u=x/HL;w=10.5*(1-max(0,u-.55)**1.6/(.45**1.6)) if u>.55 else 10.5*(1-max(0,-u-.75)**2/(.25**2)*.55)
            for s in (-1,1):
                y=s*(w*.99+.06);k=len(V_);r=.32;V_+=[(x-r,y,z-r),(x+r,y,z-r),(x+r,y,z+r),(x-r,y,z+r)];F.append((k,k+1,k+2,k+3) if s<0 else (k+3,k+2,k+1,k))
    for x in np.arange(-32,25,2.4):
        for s in (-1,1):
            if random.Random(int(x*7+s)).random()<.4: continue
            for z in (DK+1.7,DK+4.8):
                y=s*(8.03 if z<DK+3.2 else 7.03);k=len(V_);V_+=[(x-.35,y,z-.3),(x+.35,y,z-.3),(x+.35,y,z+.3),(x-.35,y,z+.3)];F.append((k,k+1,k+2,k+3) if s<0 else (k+3,k+2,k+1,k))
    if lit or broken: P.append(mesh('ports',V_,F,pm))
    e=parent(P);e.location=loc;e.rotation_euler=(0,0,rot);return e
# ---------------- sea, ice ----------------
def sea(col=(.004,.012,.026),bump=.35,sc=.09,size=3000):
    m=mat('sea',col,.07,bump=bump,bscale=sc,spec=.9)
    n=m.node_tree.nodes;l=m.node_tree.links;t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.1;t.inputs['Detail'].default_value=6;g=n.new('ShaderNodeNewGeometry');l.new(g.outputs['Position'],t.inputs['Vector'])
    b=next(x for x in n if x.type=='BUMP');b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.25;b2.inputs['Distance'].default_value=.02;l.new(t.outputs[0],b2.inputs['Height']);l.new(b.outputs[0],b2.inputs['Normal'])
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED');l.new(b2.outputs[0],p.inputs['Normal'])
    return box((size,size,.1),(0,0,-.05),m)
def iceberg(loc,s=10,seed=0,h=.7):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1,location=(0,0,0));o=bpy.context.object
    r=random.Random(seed);off=Vector((r.uniform(0,99),r.uniform(0,99),r.uniform(0,99)))
    for v in o.data.vertices:
        p=v.co.copy();d=1+.55*noise.fractal(p*1.3+off,.9,2.2,5)+.25*abs(noise.noise(p*3+off))
        p*=d;p.z=p.z*h*1.6 if p.z>0 else p.z*1.2;p.x*=1+.3*r.random();v.co=p
    for p in o.data.polygons: p.use_smooth=False
    o.scale=(s,s*r.uniform(.6,1),s);o.location=loc;o.rotation_euler=(0,0,r.uniform(0,6.28))
    o.data.materials.append(mat('ice',(.62,.74,.86),.55,noise=.25,nscale=.15,bump=.6,bscale=.6,sss=0));return o
def icefield(n=30,seed=3,R0=120,R1=900,avoid=None,big=(6,26)):
    r=random.Random(seed);L=[]
    for i in range(n):
        a=r.uniform(0,6.283);d=r.uniform(R0,R1);x,y=math.cos(a)*d,math.sin(a)*d
        if avoid and avoid(x,y): continue
        L.append(iceberg((x,y,-1),r.uniform(*big),seed*100+i,r.uniform(.4,.9)))
    return L
# ---------------- stick figures ----------------
WHITE=lambda:mat('white_f',(.86,.86,.88),.42)
class Stick:
    def __init__(s,sc=1.0,cap=False,shovel=False):
        s.sc=sc;W=WHITE();c=sc;r=.052*c
        s.len=dict(th=.44*c,sh=.44*c,to=.56*c,ua=.29*c,fa=.29*c,ft=.13*c)
        s.o={n:_cap(s.len[n[:2]],r*(1.25 if n=='to' else 1),W) for n in ('thl','thr','shl','shr','to','ual','uar','fal','far','ftl','ftr')}
        s.o['hd']=sphere(.175*c,(0,0,0),W,28)
        for o in s.o.values():o.rotation_mode='QUATERNION'
        s.cap=None;s.sh=None;s.pos={}
        if cap:
            a=cyl(.19*c,.11*c,(0,0,0),mat('capc',(.03,.035,.06),.6),seg=24);b=cyl(.23*c,.02*c,(.06*c,0,-.05*c),mat('capc',(.03,.035,.06),.6),seg=24)
            s.cap=parent([a,b]);s.cap.rotation_mode='XYZ'
        if shovel:
            st=_cap(1.0*c,.032*c,mat('shaft',(.62,.45,.28),.7));bl=box((.34*c,.07*c,.38*c),(0,0,1.12*c),mat('blade',(.55,.55,.58),.35,1));s.sh=parent([st,bl]);s.sh.rotation_mode='QUATERNION'
    def pose(s,f,x,y,face,ph=0,amp=0,lean=0,arm=None,arm2=None,crouch=0,z=0,side=0,head=0):
        c=s.sc;h=R(face);fx=Vector((math.cos(h),math.sin(h),0));sd=Vector((-math.sin(h),math.cos(h),0));up=Vector((0,0,1))
        D=lambda a:fx*math.sin(a)-up*math.cos(a)
        legs={}
        for n,p in (('l',0),('r',math.pi)):
            t=amp*.62*math.sin(ph+p)+crouch;k=-(amp*1.0*max(0,math.sin(ph+p+1.95))+.05+crouch*2);legs[n]=(t,t+k)
        hz=max(s.len['th']*math.cos(a)+s.len['sh']*math.cos(b) for a,b in legs.values())+.05*c
        hip=Vector((x,y,z+hz))
        def put(n,a,d):
            q=d.to_track_quat('Z','Y');o=s.o[n]
            if n in s.pos and s.pos[n].dot(q)<0:q.negate()
            s.pos[n]=q.copy();o.location=a;o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);return a+d.normalized()*s.len[n[:2]]
        for n,q in (('l',.075),('r',-.075)):
            a,b=legs[n];kn=put('th'+n,hip+sd*q*c,D(a));an=put('sh'+n,kn,D(b));put('ft'+n,an,(fx*math.cos(b*.6)+up*math.sin(b*.6)*.9))
        ln=lean;tv=(up*math.cos(ln)+fx*math.sin(ln)+sd*math.sin(side)).normalized()
        sh=put('to',hip,tv);hb=Vector(sh)+tv*.19*c+fx*(math.sin(ln)*.04)
        o=s.o['hd'];o.location=hb;o.keyframe_insert('location',frame=f)
        if s.cap:
            s.cap.location=hb+tv*.15*c;s.cap.rotation_euler=(0,0,h+R(head));s.cap.keyframe_insert('location',frame=f);s.cap.keyframe_insert('rotation_euler',frame=f)
        hands={}
        for n,q,ov in (('l',.13,arm2),('r',-.13,arm)):
            sw=-amp*.75*math.sin(ph+(0 if n=='l' else math.pi));a,e=ov if ov else (sw+.05,.35+amp*.9)
            el=put('ua'+n,sh+sd*q*c-tv*.05*c,D(a)+sd*(.22 if n=='l' else -.22));hands[n]=put('fa'+n,el,D(a+e)+sd*(.05 if n=='l' else -.05))
        s.hb=hb;s.hand=hands;s.fx=fx;s.sd=sd;return hb
    def shovel_at(s,f,tip_dir):
        a=(s.hand['l']+s.hand['r'])/2;d=Vector(tip_dir).normalized();o=s.sh;o.location=a-d*.35*s.sc;q=d.to_track_quat('Z','Y')
        o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
def _cap(h,r,m,seg=12):
    V_=[];F=[];rs=5
    R_=[(math.sin(a)*r,-math.cos(a)*r) for a in np.linspace(.0001,math.pi/2,rs)]+[(math.sin(a)*r,h-math.cos(a)*r) for a in np.linspace(math.pi/2,math.pi-.0001,rs)]
    for q,z in R_:
        for i in range(seg): t=2*math.pi*i/seg;V_.append((q*math.cos(t),q*math.sin(t),z))
    for k in range(len(R_)-1):
        for i in range(seg): j=(i+1)%seg;F.append((k*seg+i,k*seg+j,(k+1)*seg+j,(k+1)*seg+i))
    return mesh('cap',V_,F,m,True)
class Lantern:
    """the hero's amber light"""
    def __init__(s):
        gl=mat('lan_g',(1,.5,.1),1);p=next(x for x in gl.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Color'].default_value=(1,.45,.08,1);p.inputs['Emission Strength'].default_value=3.2
        fr=mat('lan_f',(.05,.04,.03),.5,.8)
        s.parts=[cyl(.075,.16,(0,0,0),gl,seg=16),cyl(.09,.025,(0,0,.09),fr,seg=16),cyl(.09,.025,(0,0,-.09),fr,seg=16),torus(.05,.008,(0,0,.14),fr,rot=(R(90),0,0))]
        for o in s.parts: o.visible_shadow=False
        s.e=parent(s.parts);s.l=point((0,0,0),1,(1,.48,.14),.05);s.track={}
    def at(s,f,hand,pw=1.0):
        t=f/24;p=hand-Vector((0,0,.24));s.e.location=p;s.e.keyframe_insert('location',frame=f)
        fl=.9+.06*math.sin(t*19)+.05*math.sin(t*31.3);s.l.location=p;s.l.data.energy=140*fl*pw;s.l.keyframe_insert('location',frame=f);s.l.data.keyframe_insert('energy',frame=f)
        s.track[f]=(tuple(p),pw)
def idle(p,f,x,y,face,i,z=0,**k):
    return p.pose(f,x,y,face,lean=k.pop('lean',.03)+.02*math.sin(f/24*1.7+i),arm=k.pop('arm',(.06+.05*math.sin(f/24*1.3+i),.22)),arm2=k.pop('arm2',(.05+.05*math.sin(f/24*1.1+i*2),.2)),z=z,**k)
def walkph(f,spd,st=1.45): return 2*math.pi*spd*f/24/st
def lerp(a,b,u): return a+(b-a)*u
LANTERN_ARM=(1.15,.55)   # lantern held forward at chest
# ---------------- EXT world ----------------
def ext_world(dawn=0.0,ice=True,boats=False):
    s=new_scene()
    night=[(0,(.006,.018,.040)),(.50,(.014,.035,.070)),(.53,(.010,.026,.058)),(.75,(.002,.005,.014))]
    if 0<dawn<1: night=[(0,(.01,.015,.03)),(.50,(.16,.065,.04)),(.53,(.06,.045,.07)),(.62,(.02,.03,.07)),(.85,(.003,.006,.018))]
    if dawn>=1: night=[(0,(.03,.03,.05)),(.50,(.75,.36,.15)),(.53,(.30,.20,.24)),(.62,(.06,.08,.16)),(.85,(.008,.014,.04))]
    skyramp(night);stars(e=1.4 if dawn<1 else .35);sea()
    sun((R(-38),R(20),R(30)),1.1 if dawn==0 else 1.6,(.45,.62,1.0) if dawn==0 else (1,.60,.36),3)
    a=area((0,-300,200),(0,0,0),3e5 if dawn==0 else 6e5,200,(.35,.5,1.0));a.visible_glossy=False
    sun((R(-70),R(-25),R(200)),.7 if dawn==0 else .4,(.5,.65,1.0),4)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN': o.visible_glossy=False
    return s
CAM={}
def mkcam(keys,lens,n,fs=None,foc=None,shake=.01):
    c=camera(keys,lens,n,fs,foc,shake);CAM['o']=c;return c
def follow_ship(e,n,x0,v=V,rot=0):
    for f in range(-2,n+3): e.location=(x0+f*v*math.cos(rot),f*v*math.sin(rot),0);e.keyframe_insert('location',frame=f)
    for fc in e.animation_data.action.fcurves if e.animation_data and hasattr(e.animation_data.action,'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
def wake(xstern,y=0,L=300,col=(.55,.62,.70),par=None,strength=1.0):
    m=bpy.data.materials.new('wake');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    g=n.new('ShaderNodeTexCoord');t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=.18;t.inputs['Detail'].default_value=8;l.new(g.outputs['Object'],t.inputs['Vector'])
    gr=n.new('ShaderNodeTexGradient');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['UV'],sp.inputs[0])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.52;r.color_ramp.elements[1].position=.72;l.new(t.outputs[0],r.inputs[0])
    mu=n.new('ShaderNodeMath');mu.operation='MULTIPLY';l.new(r.outputs[0],mu.inputs[0]);l.new(sp.outputs[0],mu.inputs[1])
    mu2=n.new('ShaderNodeMath');mu2.operation='MULTIPLY';l.new(mu.outputs[0],mu2.inputs[0]);mu2.inputs[1].default_value=strength
    d=n.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*col,1);tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');o=n.new('ShaderNodeOutputMaterial')
    l.new(mu2.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(d.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
    V_=[];F=[];K=40
    for i in range(K):
        u=i/(K-1);x=xstern-u*L;w=9+u*55
        V_+=[(x,y-w,.05),(x,y-w*.55,.05),(x,y+w*.55,.05),(x,y+w,.05)]
    for i in range(K-1):
        for j in range(3): F.append((i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j))
    o=mesh('wake',V_,F);uv=o.data.uv_layers.new(name='u')
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            vi=o.data.loops[li].vertex_index;i=vi//4;j=vi%4;uv.data[li].uv=((1-i/(K-1))*(1 if j in (0,3) else .45),0)
    o.data.materials.append(m)
    if par: o.parent=par
    return o
def bowfoam(par,s=1.0,speed=1.0):
    for sd in (-1,1):
        o=bb('steam',(HL-3,sd*4,-3.5),11*s,off=random.randint(0,90),e=.55,tint=(.75,.82,.92),alpha=.9)
        o.parent=par
def funnelsmoke(par,s=1.0):
    o=bb('steam',(-6,0,DK+20.5),26*s,off=11,e=.18,tint=(.35,.36,.40),alpha=.9);o.parent=par;o.rotation_euler=(0,R(-58),0)
    o.rotation_mode='XYZ'
    return o
def lifeboat(loc,rot=0,people=5,seed=0,lights=True):
    lb=mat('lb2',(.50,.50,.47),.7,noise=.3,nscale=2)
    h=hull_mesh(lb,L=4.2,B=1.1,Hh=.55,sheer=.25,zb=-.35,name='lb');h.location=loc;h.rotation_euler=(0,0,rot)
    r=random.Random(seed);P=[]
    for i in range(people):
        p=Stick(.95);xx=-3+i*1.3;c,sn=math.cos(rot),math.sin(rot);x=loc[0]+c*xx;y=loc[1]+sn*xx
        for f in range(-1,90): p.pose(f,x,y+r.uniform(-.3,.3),math.degrees(rot)+r.choice((0,180)),crouch=.75,lean=.25+.04*math.sin(f/24*1.4+i),z=loc[2]-.2,arm=(.4,1.2),arm2=(.4,1.2))
        P.append(p)
    if lights:
        q=sphere(.07,(loc[0]+math.cos(rot)*3.5,loc[1]+math.sin(rot)*3.5,loc[2]+1.1),mat('port_lb',(.8,.9,1),1,emit=6),12);point(q.location,25,(.75,.85,1),.05)
    return h
# ---------------- shots ----------------
LAB={}
def shot_ext(n,N):
    T=None;lab={}
    if n in ('s01','s02','s10'):
        ext_world();icefield(26,3,200,1200)
        e=ship();follow_ship(e,N,0,V*.6 if n!='s02' else V*.3)
        cp=Stick(1.0,cap=True);T=Lantern()
        wx=22.5;wz=DK+9.48
        if n=='s02':
            op=Stick(.95)
        for f in range(-2,N+3):
            sx=e.location.x if False else f*(V*.6 if n!='s02' else V*.3)
            if n=='s01':
                a=(LANTERN_ARM[0]+.08*math.sin(f/24*1.6),LANTERN_ARM[1]);idle(cp,f,sx+wx-.3,-10.6,-62+6*math.sin(f/24*.7),0,z=wz,arm=a,head=0)
            if n=='s10':
                u=f/N;a=(LANTERN_ARM[0]+.25*ease((f-20)/18),LANTERN_ARM[1]);idle(cp,f,sx+wx+.2,-11.0,lerp(-30,-75,ease(u*1.2)),0,z=wz,arm=a,lean=.06)
            if n=='s02':
                u=f/N;k=ease((f-6)/30);x=lerp(sx+wx-1.6,sx+wx-.25,k);y=lerp(-3.0,-9.8,k)
                op.pose(f,x,y,-90+20*k,walkph(f,2.6,1.6),1.1*(1-ease((f-32)/8)),.25*(1-k),arm=(1.3*ease((f-30)/8)+.0,.3) if f>28 else None,z=wz)
                turn=ease((f-34)/16);idle(cp,f,sx+wx+.1,-10.9,lerp(-60,150,turn),0,z=wz,arm=(LANTERN_ARM[0],LANTERN_ARM[1]),arm2=(.9*ease((f-36)/8),.6) if f>34 else None)
            T.at(f,cp.hand['r'],1.0 if n!='s10' else (1.0 if f<24 else .55+.45*(.5+.5*math.cos((f-24)*.6))))
            lab['hero']=lab.get('hero',{});lab['hero'][f]=tuple(cp.hb)
        if n=='s01': iceberg((-260,-520,-2),40,5,.8);mkcam([(0,(25.8,-14.9,DK+10.9),(19.0,-7.0,DK+10.7)),(1,(25.1,-14.0,DK+10.8),(19.4,-7.0,DK+10.8))],28,N,2.4,4.8,.012)
        if n=='s02': mkcam([(0,(25.0,-16.6,DK+11.2),(22.4,-9.6,DK+10.2)),(1,(24.4,-16.0,DK+11.1),(22.4,-9.6,DK+10.3))],28,N,2.4,6.0,.012)
        if n=='s10': mkcam([(0,(27.5,-13.9,DK+10.9),(22.5,-10.8,DK+10.5)),(1,(28.6,-13.0,DK+10.8),(22.9,-10.9,DK+10.5))],35,N,2.2,5.5,.01)
        # camera rides with the ship
        c=CAM['o'];sp=V*.6 if n!='s02' else V*.3
        fcs=c.animation_data.action.fcurves if c.animation_data and hasattr(c.animation_data.action,'fcurves') else None
        _ride(c,N,sp)
        funnelsmoke(e);wake(-HL,par=e,strength=.4)
    elif n=='s03':
        ext_world();icefield(40,5,200,1400)
        e=ship();funnelsmoke(e,1.2)
        # turn: arc of radius 300
        Rr=300
        for f in range(-2,N+3):
            a=R(-20)+f*V*2.5/Rr;e.location=(Rr*math.sin(a),Rr-Rr*math.cos(a),0);e.rotation_euler=(0,0,a);e.keyframe_insert('location',frame=f);e.keyframe_insert('rotation_euler',frame=f)
        w=wake(-HL,par=e,strength=.9);mkcam([(0,(-170,-120,190),(-70,40,0)),(1,(-140,-120,175),(-50,50,0))],30,N,None,None,.0)
    elif n in ('s07','s11'):
        ext_world();icefield(36 if n=='s07' else 90,7 if n=='s07' else 11,150 if n=='s07' else 70,1500 if n=='s07' else 800,big=(6,30),avoid=(lambda x,y:abs(y)<40 or (y<-60 and x<80)) if n=='s11' else None)
        e=ship();follow_ship(e,N,0,V);bowfoam(e);funnelsmoke(e);wake(-HL,par=e,strength=1.0)
        if n=='s07': mkcam([(0,(HL+20,-27,3.0),(HL-28,0,9)),(1,(HL+24,-22,2.2),(HL-22,0,10))],24,N,None,None,.025);_ride(CAM['o'],N,V)
        else: mkcam([(0,(-90,-150,55),(50,0,10)),(1,(-50,-155,50),(80,0,10))],30,N,None,None,.0)
    elif n in ('s08','s09'):
        ext_world();icefield(30,13,300,1400)
        e=ship();follow_ship(e,N,0,V*.8);bowfoam(e);funnelsmoke(e);wake(-HL,par=e,strength=.9)
        if n=='s08':
            big=iceberg((HL+150,14,-2),20,77,.85)
            L1=Stick(.95);L2=Stick(.95)
            for f in range(-2,N+3):
                sx=f*V*.8;pt=ease((f-14)/10)
                L1.pose(f,sx+HL-6,-1.2,35,lean=.08,arm=(lerp(.3,1.9,pt),.0),arm2=(.1,.3),z=DK+1.4);idle(L2,f,sx+HL-7.5,1.4,lerp(-20,15,pt),1,z=DK+1.4,arm=(lerp(.1,1.0,pt),.6))
            mkcam([(0,(HL-13.5,-.2,DK+3.6),(HL+60,6,DK+3)),(1,(HL-12.5,0,DK+3.5),(HL+60,8,DK+3.5))],30,N,4.0,6.5,.015);_ride(CAM['o'],N,V*.8)
        else:
            iceberg((55,30,-2),11,91,.8);iceberg((-70,70,-2),8,92,.6)
            for f in range(-2,N+3):
                a=R(-6)*math.sin(min(1,f/N)*math.pi*.8);e.rotation_euler=(0,0,a);e.keyframe_insert('rotation_euler',frame=f)
            mkcam([(0,(110,105,12),(-10,0,10)),(1,(100,108,11),(10,0,10))],24,N,None,None,.01)
    elif n=='s12':
        ext_world(dawn=.3)
        icefield(50,17,150,1300,big=(5,22))
        for i,(x,y,r) in enumerate(((0,0,.3),(14,-9,1.2),(-18,8,2.2),(30,12,.8),(-35,-14,2.6))): lifeboat((x,y,.15),r,4+i%2,i,lights=True)
        e=ship(loc=(-420,140,0),rot=R(-18));funnelsmoke(e)
        mkcam([(0,(5,-10.5,2.2),(-1,0,.9)),(1,(8,-9.5,1.8),(-3,1,1.0))],28,N,3.0,10,.012)
    elif n=='s13':
        ext_world(dawn=1.0);icefield(60,19,160,1300,big=(6,26))
        e=ship();cr=[]
        r=random.Random(5)
        for i in range(36):
            p=Stick(r.uniform(.92,1.03));x=r.uniform(28,62);cr.append((p,x,r.uniform(2.0,9.0),i))
        cl=[Stick(.95) for _ in range(4)];T=None
        cp=Stick(1.0,cap=True);T=Lantern()
        lifeboat((40,-17,.15),0,4,1,lights=False);lifeboat((26,-19.5,.15),.2,5,2,lights=False)
        rp=mat('rig2',(.6,.55,.45),.8)
        for k,x in enumerate((32,38,44,50)):
            for s_ in (-.35,.35): cyl(.03,DK+1.6,(x+s_,-10.55,(DK-1.5)/2),rp,seg=6)
            for z in np.arange(-.8,DK,.45): box((.75,.04,.04),(x,-10.55,z),rp)
        for f in range(-2,N+3):
            for p,x,y,i in cr: idle(p,f,x,-y,-90+r.uniform(-30,30)*0+15*math.sin(i),i,z=DK+.2,arm=(.4+1.9*max(0,math.sin(f/24*2+i))*(i%3==0),.3))
            for k,p in enumerate(cl):
                x=(32,38,44,50)[k];z=-.6+((f*.045+k*2.3)%7.5);ph=f*.35+k
                p.pose(f,x,-10.95,90,lean=.0,arm=(2.6+.25*math.sin(ph),.2),arm2=(2.6-.25*math.sin(ph),.2),crouch=.25+.2*math.sin(ph),z=z)
            idle(cp,f,22.5,-11.4,-60,0,z=DK+9.48,arm=LANTERN_ARM);T.at(f,cp.hand['r'],.8)
        mkcam([(0,(62,-34,14),(36,-8,8)),(1,(55,-36,15),(32,-8,8.5))],26,N,None,None,.01)
    return T,lab
def _ride(c,N,sp):
    base={f:None for f in range(N+1)}
    s=bpy.context.scene;locs=[]
    for f in range(N+1): s.frame_set(f);locs.append(c.location.copy())
    c.animation_data_clear()
    for f in range(N+1): c.location=locs[f]+Vector((f*sp,0,0));c.keyframe_insert('location',frame=f)
    return c
def _wakearc(Rr,a0,N):
    m=None
    pts=[]
    for i in range(60):
        a=a0-i*.012;pts.append((Rr*math.sin(a),Rr-Rr*math.cos(a)))
    w=wake(0,strength=.8);w.rotation_euler=(0,0,a0+math.pi*0);return w
def shot_boil(n,N):
    s=new_scene((.0,.0,.0),0);T=None;lab={}
    wl=mat('bwall',(.10,.085,.07),.55,.6,noise=.5,nscale=.6,bump=.5,bscale=6);fl=mat('bfloor',(.05,.045,.04),.8,.4,noise=.4,nscale=1,bump=.6,bscale=8)
    box((40,16,.2),(0,0,-.1),fl);box((40,.4,9),(0,7,4.5),wl);box((40,.4,9),(0,-8,4.5),wl);box((40,16,.3),(0,0,9),wl)
    fr=mat('furn',(.06,.055,.05),.5,.8,bump=.3,bscale=10)
    for i,x in enumerate(np.arange(-12,13,4.0)):
        box((3.2,2.2,4.5),(x,5.8,2.25),fr,.08);box((1.1,.3,.9),(x,4.62,1.25),mat('hole',(1,.22,.03),1,emit=.45))
        bb('fire',(x,4.42,.55),1.75,off=i*17,e=1.6,face=0,nfr=120)
        L=point((x,4.0,1.4),260,(1,.40,.10),.3)
        for f in range(-1,N+2): L.data.energy=230*(1+.25*math.sin(f*.9+i*2)+.12*math.sin(f*2.3+i));L.data.keyframe_insert('energy',frame=f)
        cyl(.25,4,(x,6.2,6.8),mat('pipe',(.22,.20,.18),.4,1,bump=.2,bscale=20),seg=16)
    for k in range(3): cyl(.35,40,(0,4.6-k*1.1,8.2),mat('pipe',(.22,.20,.18),.4,1),rot=(0,R(90),0),seg=20)
    cm=mat('coal',(.02,.02,.022),.35,bump=.8,bscale=40);r=random.Random(2)
    for i in range(160):
        o=sphere(r.uniform(.12,.3),(r.uniform(-16,16),r.uniform(-7.5,-5)+r.random()*r.random()*3,0),cm,8);o.scale=(1,1,.6)
    area((0,-2,8.5),(0,0,0),900,10,(.35,.5,1.0))    # cold ceiling bounce
    bb('steam',(9.5,4.0,6.5),4,off=30,e=.5,tint=(.6,.65,.75),alpha=.6)
    if n in ('s05','s06'):
        P=[Stick(1.0,shovel=True) for _ in range(3)]
        for f in range(-2,N+3):
            for i,(p,x) in enumerate(zip(P,(-8,-4,0))):
                ph=(f/24*1.25+i*.33)%1;sw=math.sin(ph*2*math.pi)
                # scoop (back, crouched) -> swing (forward) -> throw (arms up toward furnace)
                cr=.35*max(0,-sw);arm=(lerp(.4,1.45,.5+.5*sw),.25);ln=.35*max(0,-sw)+.05
                hb=p.pose(f,x,2.2,90,lean=ln,crouch=cr,arm=arm,arm2=(arm[0]-.15,arm[1]+.25))
                p.shovel_at(f,(.15,.9,lerp(-.85,.30,.5+.5*sw)))
        if n=='s05': mkcam([(0,(-10.5,-2.2,2.1),(-4,3.5,1.4)),(1,(-9.2,-2.6,1.9),(-3,3.5,1.4))],24,N,3.2,6,.012)
        else: mkcam([(0,(-2.6,-.6,1.2),(-4,4.6,1.3)),(1,(-3.2,-.4,1.0),(-4.2,4.6,1.4))],30,N,2.0,4.2,.015)
    if n=='s04':
        vm=mat('valve',(.35,.30,.22),.35,1);
        cyl(.18,6,(14,-1.5,3.0),mat('pipe',(.22,.20,.18),.4,1),seg=16);cyl(.14,1.6,(14,-1.2,1.45),mat('pipe',(.22,.20,.18),.4,1),rot=(R(90),0,0),seg=16)
        wh=[torus(.42,.04,(0,0,0),vm)]+[box((.84,.05,.05),(0,0,0),vm,rot=(0,0,R(a))) for a in (0,60,120)]
        for o in wh: o.rotation_euler=(R(90),o.rotation_euler.z,0) if o.type=='MESH' and len(o.data.vertices)>8 else o.rotation_euler
        wh_=parent(wh);wh_.location=(14,-.45,1.45);wh_.rotation_mode='XYZ'
        for o in wh[1:]: o.rotation_euler=(R(90),0,0);o.rotation_euler.rotate_axis('Y',R(0))
        cyl(.08,.7,(14,-.7,1.45),vm,rot=(R(90),0,0),seg=12);point((15.5,-2.5,3),120,(1,.42,.12),.3)
        en=Stick(1.0);
        for f in range(-2,N+3):
            a=f*.09*ease(f/10);wh_.rotation_euler=(0,a,0);wh_.keyframe_insert('rotation_euler',frame=f)
            t=a;hr=Vector((14+.42*math.cos(t),-.9,3.0+.62*math.sin(t)));hl=Vector((14+.62*math.cos(t+math.pi),-.9,3.0+.62*math.sin(t+math.pi)))
            # pose so hands reach the rim: arms forward, raised to wheel height
            en.pose(f,14,.32,-90,lean=.12,arm=(1.30+.30*math.sin(t),.25),arm2=(1.30-.30*math.sin(t),.25),side=.04*math.sin(t))
        mkcam([(0,(11.6,-2.9,2.0),(14,-.2,1.35)),(1,(12.2,-2.7,1.9),(14,-.2,1.4))],30,N,2.2,3.4,.012)
        bb('steam',(14.6,-1.5,5.4),2.4,off=50,e=.6,tint=(.6,.65,.75),alpha=.7)
    return T,lab
def shot_wreck(n,N):
    s=new_scene((.0,.0,.0),0);FOG[0]=(.004,.03,.045)
    skyramp([(0,(.002,.02,.03)),(.5,(.006,.05,.07)),(.8,(.02,.12,.15))])
    sb=mat('sand',(.13,.14,.12),.95,noise=.4,nscale=.08,bump=.8,bscale=.25);box((2000,2000,.1),(0,0,-7),sb)
    e=ship(loc=(0,0,-2.5),rot=0,broken=True,lit=False);e.rotation_euler=(R(14),R(-3),R(0))
    for o in bpy.data.objects:
        if o.name.startswith(('stars',)): o.hide_render=True
    r=random.Random(4);rk=mat('rock2',(.08,.09,.08),.95,bump=.8,bscale=3)
    for i in range(60): o=sphere(r.uniform(.3,2.2),(r.uniform(-120,140),r.uniform(-60,60),-7),rk,10);o.scale=(1,1,.5)
    sun((R(-8),R(5),0),3.0,(.35,.75,.85),12);area((30,-60,80),(30,0,0),4e4,40,(.3,.7,.8))
    mkcam([(0,(75,-62,10),(0,0,2)),(1,(68,-58,8),(-5,0,2))],24,N,None,None,.006)
    return None,{}
def build(n):
    N=SHOTS[n];BB.clear()
    if n in ('s04','s05','s06'): T,lab=shot_boil(n,N);D=60
    elif n=='s14': T,lab=shot_wreck(n,N);D=85
    else: T,lab=shot_ext(n,N);D=900 if n not in ('s12','s13') else 700
    face_cam();fogify(D);return N,T,lab
def project(N,T,n):
    from bpy_extras.object_utils import world_to_camera_view as W_
    s=bpy.context.scene;out={'t':[]}
    for f in range(N):
        s.frame_set(f)
        if T: p,pw=T.track[f];out['t'].append([round(q,5) for q in W_(s,s.camera,Vector(p))]+[pw])
        else: out['t'].append([0,0,-1,0])
    json.dump(out,open(f'fr/{n}.json','w'))
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);test=sys.argv[4]=='test';os.makedirs('fr',exist_ok=True);os.makedirs('te',exist_ok=True)
    for n in sys.argv[5].split(','):
        N,T,lab=build(n);setup_render(w,h,spp);s=bpy.context.scene;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5;s.frame_start=0;s.frame_end=N
        project(N,T,n)
        frs=[int(float(q)*(N-1)) for q in sys.argv[6].split('/')] if test else range(N)
        for f in frs:
            o=os.path.abspath(f'te/{n}_{f:03d}.jpg' if test else f'fr/{n}_{f:03d}.jpg')
            if not test and os.path.exists(o): continue
            t=time.time();s.frame_set(f);s.render.filepath=o;bpy.ops.render.render(write_still=True);print('T',n,f,round(time.time()-t,1),flush=True)
