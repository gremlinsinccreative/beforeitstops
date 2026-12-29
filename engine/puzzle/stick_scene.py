import sys,os,math,random,time
sys.path.insert(0,'/home/claude/bis/engine/story')
from kit import *
import numpy as np, json
from mathutils import noise
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
L=4.0
def deck(x): return 0.0 if abs(x)>=L else -.55*(1-(x/L)**2)
FOG=(.012,.026,.055)
def fogmat(name,col,rough=.9,bump=.6,bscale=2.2,noise_=.5,nscale=.8,D=38,hz=1):
    m=mat(name,col,rough,noise=noise_,nscale=nscale,bump=bump,bscale=bscale,detail=5)
    n=m.node_tree.nodes;l=m.node_tree.links
    out=next(x for x in n if x.type=='OUTPUT_MATERIAL');p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    if any(x.type=='MIX_SHADER' for x in n): return m
    cd=n.new('ShaderNodeCameraData');g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],sp.inputs[0])
    def M(op,a,b=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: l.new(v,q.inputs[i])
        return q.outputs[0]
    d=M('SUBTRACT',1,M('EXPONENT',M('DIVIDE',cd.outputs['View Distance'],-D)))
    k=n.new('ShaderNodeMapRange');k.inputs[1].default_value=-3;k.inputs[2].default_value=-17;k.inputs[3].default_value=0;k.inputs[4].default_value=1;l.new(sp.outputs[2],k.inputs[0])
    f=M('MINIMUM',M('ADD',d,M('MULTIPLY',k.outputs[0],.85*hz)),.97)
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOG,1);e.inputs[1].default_value=1.5
    mx=n.new('ShaderNodeMixShader');l.new(f,mx.inputs[0]);l.new(p.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0]);return m
def fbm(p,o=5): return noise.fractal(Vector(p),1.0,2.1,o)
def cliff(sgn,m):
    # profile: top going out from edge, then down the face
    us=[('t',a) for a in np.r_[np.linspace(26,3,16),np.linspace(2.8,.0,14)]]+[('f',b) for b in np.r_[np.linspace(.25,6,24),np.linspace(6.6,34,34)]]
    ys=np.r_[np.linspace(-16,-4,20),np.linspace(-3.7,5,34),np.linspace(5.5,34,34)]
    V=[];F=[]
    for k,(t,a) in enumerate(us):
        for y in ys:
            if t=='t':
                x=L+a;z=.0+(fbm((x*.5,y*.5,sgn*7))*.10 if a>.3 else 0)+max(0,abs(y-.3)-3.2)*.10*(1+fbm((x*.3,y*.3,3)))+max(0,a-6)*.06
                if a<1: z-= .06*(1-a)
            else:
                r=fbm((a*.35,y*.35,sgn*11+2),6);s=abs(noise.noise(Vector((a*.12,y*.5,sgn*5))))
                x=L+.0+min(a,1.2)*.15*0-min(1,a/1.5)*(r*1.1+s*1.4-.35)+a*.05;z=-a-.06
                if abs(y)<1.3 and a<1.5: x=max(x,L-.02)
            V.append((sgn*x,y+fbm((x,y*.7,a*.4+9))*.12,z))
    n=len(ys)
    for i in range(len(us)-1):
        for j in range(n-1):
            q=(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j);F.append(q if sgn>0 else q[::-1])
    return mesh('cliff',V,F,m)
def mount(m,x0,x1,y,h,seed,zb=-30):
    xs=np.linspace(x0,x1,150);V=[];F=[]
    for x in xs:
        t=h*(.45+.9*abs(fbm((x*.035,seed,0),6)))
        for k in range(8): V.append((x+fbm((x*.2,k,seed))*1.2,y-(1-k/7)*14+fbm((x*.1,k*.6,seed+4))*3,zb+(t-zb)*(k/7)))
    for i in range(len(xs)-1):
        for k in range(7): F.append((i*8+k,(i+1)*8+k,(i+1)*8+k+1,i*8+k+1))
    return mesh('mt',V,F,m)
def capsule(a,b,r,m,seg=10):
    a,b=Vector(a),Vector(b);d=b-a;o=_cap(d.length,r,m,seg);o.rotation_mode='QUATERNION';o.location=a;o.rotation_quaternion=d.to_track_quat('Z','Y');return o
def _cap(h,r,m,seg=16):
    V=[];F=[];rs=5
    R_=[(math.sin(a)*r,-math.cos(a)*r) for a in np.linspace(.0001,math.pi/2,rs)]+[(math.sin(a)*r,h-math.cos(a)*r) for a in np.linspace(math.pi/2,math.pi-.0001,rs)]
    for q,z in R_:
        for i in range(seg): t=2*math.pi*i/seg;V.append((q*math.cos(t),q*math.sin(t),z))
    for k in range(len(R_)-1):
        for i in range(seg): j=(i+1)%seg;F.append((k*seg+i,k*seg+j,(k+1)*seg+j,(k+1)*seg+i))
    return mesh('cap',V,F,m,True)
def rope(pts,r,m):
    c=bpy.data.curves.new('r','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('r',c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def world_set():
    s=new_scene();w=s.world;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background']
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB')
    e=r.color_ramp.elements;e[0].position=.0;e[0].color=(*[x*1.6 for x in FOG],1);e[1].position=.75;e[1].color=(.002,.004,.014,1);x=e.new(.22);x.color=(.012,.03,.075,1)
    l.new(sp.outputs[2],r.inputs[0]);l.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.0
    rk=fogmat('rk',(.20,.205,.22));cliff(-1,rk);cliff(1,rk)
    mk=fogmat('mk',(.10,.12,.15),D=60,hz=.4);mount(mk,-70,70,70,14,3.3);mount(fogmat('mk2',(.08,.1,.14),D=48,hz=.4),-90,90,105,30,8.1)
    rnd=random.Random(4);wd=mat('wd',(.30,.19,.11),.85,noise=.55,nscale=5,bump=.5,bscale=30);rp=mat('rp',(.42,.33,.21),.95,bump=.6,bscale=60)
    x=-L+.12
    while x<L-.1:
        wdt=rnd.uniform(.17,.235)
        if rnd.random()>.045:
            sl=math.atan(.55*2*x/L**2);box((wdt,1.35+rnd.uniform(-.1,.1),.05),(x,rnd.uniform(-.04,.04),deck(x)-.03),wd,.008,rot=(rnd.uniform(-.02,.02),-sl+rnd.uniform(-.03,.03),rnd.uniform(-.035,.035)))
        x+=wdt+rnd.uniform(.03,.06)
    xs=np.linspace(-L-.35,L+.35,50)
    for y in (-.66,.66):
        hr=lambda q:deck(max(-L,min(L,q)))+.98-.12*(1-(q/L)**2)
        rope([(q,y,hr(q)) for q in xs],.028,rp);rope([(q,y,deck(q)-.05) for q in xs],.03,rp)
        for q in np.arange(-L+.4,L,.62): rope([(q,y,hr(q)),(q+.03,y,deck(q)-.05)],.012,rp)
        for sx in (-1,1):
            cyl(.085,1.7,(sx*(L+.35),y,.55),wd,seg=14,r2=.07);rope([(sx*(L+.35),y,1.0),(sx*(L+2.1),y*1.6,.03)],.022,rp)
    for i in range(70):
        sx=rnd.choice((-1,1));o=sphere(rnd.uniform(.05,.28),(sx*(L+rnd.uniform(.8,9)),rnd.choice((-1,1))*rnd.uniform(1.6,6)+.3,.0),rk,10);o.scale=(1,rnd.uniform(.6,1.2),rnd.uniform(.4,.8));
        for p in o.data.polygons:p.use_smooth=False
    V=[];F=[];r2=random.Random(9)
    for i in range(900):
        az=r2.uniform(0,6.283);el=math.asin(r2.uniform(.06,.98));D=400;q=r2.choice((.28,.36,.5,.8))*(1+(r2.random()<.03));c=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));a1=c.cross(Vector((0,0,1))).normalized();a2=c.cross(a1)
        k=len(V);V+=[c*D+a1*q,c*D+a2*q,c*D-a1*q,c*D-a2*q];F.append((k,k+1,k+2,k+3))
    st=mesh('stars',V,F,mat('star',(.7,.82,1),1,emit=1.3))
    for mx,my,mz in ((45,382,66),(-388,60,72)): sphere(11,(mx,my,mz),mat('moon',(.78,.88,1),1,emit=1.5),32)
    sun((R(-52),R(14),0),2.0,(.42,.60,1.0),1.0)      # moon from behind
    area((-3,-16,14),(0,0,0),260,12,(.35,.5,1.0))
    return s
# ---------------- stick people ----------------
SC={'1':.93,'2':1.0,'5':1.05,'10':1.0}
class Stick:
    def __init__(s,k,torch=False):
        s.k=k;s.sc=SC[k];W=mat('white',(.86,.86,.88),.42);c=s.sc;r=.052*c
        s.len=dict(th=.44*c,sh=.44*c,to=.56*c,ua=.29*c,fa=.29*c,ft=.13*c)
        s.o={n:_cap(s.len[n[:2]],r*(1.25 if n=='to' else 1),W) for n in ('thl','thr','shl','shr','to','ual','uar','fal','far','ftl','ftr')}
        s.o['hd']=sphere(.175*c,(0,0,0),W,28)
        for o in s.o.values():o.rotation_mode='QUATERNION'
        s.x={}
        if k=='5':
            pk=box((.26,.40,.46),(0,0,0),mat('pack',(.16,.15,.14),.9,bump=.6,bscale=40),.07);pk.rotation_mode='QUATERNION';s.x['pk']=pk
        if k=='10': s.x['cane']=_cap(.92,.02,mat('cane',(.25,.16,.09),.8));s.x['cane'].rotation_mode='QUATERNION'
        s.pos={}
    def pose(s,f,x,y,face,ph=0,amp=0,lean=0,arm=None,arm2=None,head=0,crouch=0,z=None):
        """face: heading deg (0=+X). arm/arm2: (shoulder deg fwd from down, elbow) for right/left"""
        c=s.sc;h=R(face);fx=Vector((math.cos(h),math.sin(h),0));sd=Vector((-math.sin(h),math.cos(h),0));up=Vector((0,0,1));z=deck(x) if z is None else z
        D=lambda a:fx*math.sin(a)-up*math.cos(a)
        legs={}
        for n,p in (('l',0),('r',math.pi)):
            t=amp*.62*math.sin(ph+p)+crouch;k=-(amp*1.0*max(0,math.sin(ph+p+1.95))+.05+crouch*2);legs[n]=(t,t+k)
        hz=max(s.len['th']*math.cos(a)+s.len['sh']*math.cos(b) for a,b in legs.values())+.05*c
        hip=Vector((x,y,z+hz));P={}
        def put(n,a,d):
            q=d.to_track_quat('Z','Y');o=s.o[n]
            if n in s.pos and s.pos[n].dot(q)<0:q.negate()
            s.pos[n]=q.copy();o.location=a;o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);return a+d.normalized()*s.len[n[:2]]
        for n,q in (('l',.075),('r',-.075)):
            a,b=legs[n];kn=put('th'+n,hip+sd*q*c,D(a));an=put('sh'+n,kn,D(b));put('ft'+n,an,(fx*math.cos(b*.6)+up*math.sin(b*.6)*.9))
        ln=lean+(.42 if s.k=='10' else 0)
        sh=put('to',hip,up*math.cos(ln)+fx*math.sin(ln));hb=Vector(sh)+up*.19*c+fx*(math.sin(ln)*.15)
        o=s.o['hd'];o.location=hb;o.keyframe_insert('location',frame=f)
        hands={}
        for n,q,ov in (('l',.13,arm2),('r',-.13,arm)):
            sw=-amp*.75*math.sin(ph+(0 if n=='l' else math.pi));a,e=ov if ov else (sw+.05,.35+amp*.9)
            el=put('ua'+n,sh+sd*q*c-up*.05*c,D(a)+sd*(.22 if n=='l' else -.22));hands[n]=put('fa'+n,el,D(a+e)+sd*(.05 if n=='l' else -.05))
        if 'pk' in s.x:
            o=s.x['pk'];o.location=hip+up*.33*c-fx*.2;o.rotation_quaternion=Quaternion(up,h)@Quaternion((0,1,0),ln);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if 'cane' in s.x:
            o=s.x['cane'];g=Vector((hands['r'].x,hands['r'].y,0))+fx*(.18+.12*math.sin(ph)*amp);g.z=deck(g.x)+.02;d=hands['r']-g;o.location=g;o.rotation_quaternion=d.to_track_quat('Z','Y');o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        s.hb=hb;s.hand=hands;return hb
class Torch:
    def __init__(s):
        s.st=_cap(.62,.024,mat('ts',(.22,.13,.07),.9));s.st.rotation_mode='QUATERNION';s.hd=sphere(.06,(0,0,0),mat('th',(.05,.03,.02),.9),12)
        fm=mat('fl',(1,.42,.07),1);p=next(x for x in fm.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Color'].default_value=(1,.36,.015,1);p.inputs['Emission Strength'].default_value=2.6
        fi=mat('fi',(1,.7,.3),1);p=next(x for x in fi.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(0,0,0,1);p.inputs['Emission Color'].default_value=(1,.70,.12,1);p.inputs['Emission Strength'].default_value=5
        s.b=[sphere(1,(0,0,0),fm if i<4 else fi,14) for i in range(6)]
        for o in s.b:o.visible_shadow=False;o.visible_diffuse=False
        s.l=point((0,0,0),1,(1,.50,.16),.10);s.track={}
    def at(s,f,hand,power=1,tilt=(0,0),t=None):
        t=f/24;d=Vector((tilt[0]+.12,tilt[1]-.05,1)).normalized();a=hand-d*.2;s.st.location=a;s.st.rotation_quaternion=d.to_track_quat('Z','Y');top=a+d*.62
        for o in (s.st,):o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        s.hd.location=top;s.hd.keyframe_insert('location',frame=f)
        fl=.86+.10*math.sin(t*23+1)+.08*math.sin(t*37.3)+.06*math.sin(t*11.1);pw=max(0,power)
        for i,o in enumerate(s.b):
            u=[0,.35,.7,1,.1,.42][i];w=(1-u*.72)*(.098 if i<4 else .058);ww=.07*u*u*math.sin(t*15+u*4)+.02*math.sin(t*31+i*2);k=pw**.45 if pw>.01 else 0
            o.location=top+Vector((ww,.5*ww,.05+u*.40*(.8+.25*math.sin(t*19+i))*k));o.scale=(w*k+1e-4,w*k+1e-4,w*1.75*k+1e-4);o.keyframe_insert('location',frame=f);o.keyframe_insert('scale',frame=f)
        s.l.location=top+Vector((0,0,.22));s.l.data.energy=250*fl*pw;s.l.keyframe_insert('location',frame=f);s.l.data.keyframe_insert('energy',frame=f);s.track[f]=(tuple(top+Vector((0,0,.2))),pw)
UP=(2.05,.75)   # torch arm: raised
def walkph(f,spd,st=1.45): return 2*math.pi*spd*f/24/st
def lerp(a,b,u): return a+(b-a)*u
def cam(keys,lens,n,f,foc,shake=.012): return camera(keys,lens,n,f,foc,shake)
SHOTS={'A':84,'B':96,'C':84,'D':96,'E':48,'S1':54,'S2':36,'S3':72,'S4':36,'S5':60,'G':84}
def idle(p,f,x,y,face,i,**k): p.pose(f,x,y,face,lean=.03+.025*math.sin(f/24*1.7+i),arm=k.pop('arm',(.06+.05*math.sin(f/24*1.3+i),.22)),arm2=k.pop('arm2',(.05+.05*math.sin(f/24*1.1+i*2),.2)),**k)
def build(n):
    world_set();N=SHOTS[n];P={k:Stick(k) for k in SC};T=Torch();lab={}
    a,b,c,d=P['1'],P['2'],P['5'],P['10']
    for f in range(-1,N+2):
        u=f/N;up=(UP[0]+.06*math.sin(f/24*2.1),UP[1])
        if n in 'AE':
            idle(a,f,-4.75,-.25,8,0,arm=up);idle(b,f,-5.45,.55,-10,1);idle(c,f,-6.15,-.35,5,2);idle(d,f,-6.95,.45,0,3,arm=(.55,.55))
            T.at(f,a.hand['r'],1 if n=='A' else min(1,max(0,(f-6)/10)))
        if n=='B':
            for i,(p,x) in enumerate(((a,-4.65),(b,-5.55),(c,-6.55),(d,-7.55))):
                idle(p,f,x,-.1+.12*(i%2),-78+4*i,i,**({'arm':up} if p is a else {'arm':(.55,.55)} if p is d else {}))
            T.at(f,a.hand['r'],1)
        if n=='C':
            x=lerp(-2.6,.9,u);ph=walkph(f,1.0);a.pose(f,x+.45,-.28,0,ph,.62,.07,arm=up);b.pose(f,x-.35,.26,0,ph+1.3,.62,.07);idle(c,f,-5.2,-.4,0,2);idle(d,f,-6.1,.4,0,3,arm=(.55,.55));T.at(f,a.hand['r'],1)
        if n=='D':
            v=min(f,60);x=lerp(-2.2,-.75,v/60) if f<60 else -.75;m=.33 if f<60 else 0;ph=walkph(v,.58,.95)
            a.pose(f,x+.85,-.28,0,ph*1.02,m,.05,arm=up);d.pose(f,x,.2,0,ph,m,.05,arm=(.55,.55));idle(b,f,4.9,.4,180,1);idle(c,f,5.7,-.4,180,2)
            T.at(f,a.hand['r'],1 if f<44 else max(0,1-(f-44)/18)*(1 if (f//2)%2 or f<50 else .45))
        if n=='S1':
            x=lerp(-1.6,3.6,u);ph=walkph(f,2.3,1.7);a.pose(f,x+.55,-.28,0,ph,.95,.2,arm=up);b.pose(f,x-.35,.26,0,ph+1.4,.95,.2);idle(c,f,-5.1,-.4,0,2);idle(d,f,-6.0,.4,0,3,arm=(.55,.55));T.at(f,a.hand['r'],1,(-.15,0))
        if n=='S2':
            x=lerp(2.6,-2.4,u);a.pose(f,x,-.05,180,walkph(f,3.33,1.95),1.15,.32,arm=up);idle(b,f,4.9,.3,180,1);idle(c,f,-5.0,-.4,0,2);idle(d,f,-5.8,.4,0,3,arm=(.55,.55));T.at(f,a.hand['r'],1,(.35,0))
        if n=='S3':
            x=lerp(-1.6,.7,u);ph=walkph(f,.77,1.0);c.pose(f,x+.75,-.24,0,ph,.42,.12,arm=up);d.pose(f,x-.15,.24,0,ph+1,.38,.05,arm=(.55,.55));idle(a,f,-4.9,-.3,0,0);idle(b,f,5.0,.3,180,1);T.at(f,c.hand['r'],.85)
        if n=='S4':
            x=lerp(2.3,-2.3,u);b.pose(f,x,0,180,walkph(f,3.1,1.95),1.1,.3,arm=up);idle(a,f,-4.7,-.2,0,0);idle(c,f,4.9,-.5,180,2);idle(d,f,5.6,.4,180,3,arm=(.55,.55));T.at(f,b.hand['r'],.7,(.35,0))
        if n=='S5':
            x=lerp(-2.6,3.7,u);ph=walkph(f,2.52,1.95);a.pose(f,x+.5,-.28,0,ph,1.15,.32,arm=up);b.pose(f,x-.4,.27,0,ph+1.5,1.15,.32);idle(c,f,5.3,1.25,185,2);idle(d,f,5.6,-1.35,175,3,arm=(.55,.55));T.at(f,a.hand['r'],(.62-.25*u)*(.75+.25*math.sin(f*1.9)),(-.3,0))
        if n=='G':
            v=min(1,max(0,(f-22)/14));chr_=lambda i:(2.6*v+.25*math.sin(f*.55+i)*v+.05,.3)
            idle(a,f,4.7,-.25,-50,0,arm=up);idle(b,f,5.55,.15,-70,1,arm=chr_(1),arm2=chr_(2));idle(c,f,6.4,-.1,-100,2,arm=chr_(3),arm2=chr_(4));idle(d,f,7.2,.1,-115,3,arm=(.55,.55),arm2=chr_(5))
            T.at(f,a.hand['r'],.42*max(0,1-f/20)**.8*(1 if f%3 else .5))
        for k,p in P.items(): lab.setdefault(k,{})[f]=tuple(p.hb+Vector((0,0,.36*p.sc)))
    C={'A':([(0,(-11.2,-2.5,4.3),(-1.2,.3,-.2)),(1,(-9.7,-2.0,3.1),(-1.0,.3,.1))],24,2.8,5.2),
     'B':([(0,(-7.1,-6.3,1.25),(-6.45,0,.95)),(1,(-5.5,-6.0,1.5),(-6.0,0,.95))],27,2.0,6.1),
     'C':([(0,(2.4,-1.9,1.35),(-2.2,0,.35)),(1,(4.6,-1.5,1.25),(.6,0,.35))],26,2.0,4.0),
     'D':([(0,(-2.6,-6.2,1.4),(-1.0,0,.55)),(1,(-1.2,-5.2,.9),(-.6,0,.6))],28,2.4,5.6),
     'E':([(0,(1.6,-2.6,2.7),(-5.0,0,.6)),(1,(.2,-2.0,2.1),(-5.2,0,.7))],27,2.8,6),
     'S1':([(0,(5.6,-1.9,1.9),(-1.2,0,.4)),(1,(6.6,-2.3,1.8),(2.6,0,.6))],25,2.8,5),
     'S2':([(0,(1.9,-4.9,.9),(1.9,0,.5)),(1,(-1.9,-4.7,.9),(-1.6,0,.5))],27,2.4,4.9),
     'S3':([(0,(1.5,-5.0,1.5),(-.9,0,.95)),(1,(3.0,-4.7,1.2),(1.0,0,.95))],25,2.4,5.4),
     'S4':([(0,(.6,-3.6,5.6),(1.2,0,-.4)),(1,(-1.4,-3.3,5.2),(-1.6,0,-.4))],25,3.2,6.3),
     'S5':([(0,(9.0,-.15,2.1),(-1,0,.1)),(1,(10.2,-.1,1.75),(3.5,0,.75))],27,2.8,7.5),
     'G':([(0,(6.5,-6.3,1.2),(5.9,0,1.35)),(1,(6.0,-7.6,1.7),(5.8,0,1.5))],25,3.2,6.8)}[n]
    if n=='G':
        for o in bpy.data.objects:
            if o.data and getattr(o.data,'materials',None) and o.data.materials and o.data.materials[0] and o.data.materials[0].name=='moon': o.hide_render=True
        el=next(x for x in bpy.context.scene.world.node_tree.nodes if x.type=='VALTORGB').color_ramp.elements;c0=[tuple(e.color) for e in el];c1=[(.95,.34,.07,1),(.16,.10,.13,1),(.012,.022,.06,1)]
        S=sun((R(-80),R(-9),0),0,(1,.52,.22),1.5)
        for f in range(-1,N+2):
            k=ease((f-14)/58)
            for e,p,q in zip(el,c0,c1): e.color=[lerp(i,j,k) for i,j in zip(p,q)];e.keyframe_insert('color',frame=f)
            S.data.energy=5.5*k;S.data.keyframe_insert('energy',frame=f)
        area((9,-9,5),(6,0,1),150,6,(1,.62,.38))
    cam(C[0],C[1],N,C[2],C[3]);return N,T,lab
def project(N,T,lab,n):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={'lab':{k:[] for k in lab},'t':[]}
    for f in range(N):
        s.frame_set(f);g=lambda p:[round(q,5) for q in W(s,s.camera,Vector(p))]
        for k in lab: out['lab'][k].append(g(lab[k][f]))
        out['t'].append(g(T.track[f][0])+[T.track[f][1]])
    json.dump(out,open(f'fr/{n}.json','w'))
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);test=sys.argv[4]=='test';os.makedirs('fr',exist_ok=True);os.makedirs('te',exist_ok=True)
    for n in sys.argv[5].split(','):
        N,T,lab=build(n);setup_render(w,h,spp);s=bpy.context.scene;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
        if not test: project(N,T,lab,n)
        for f in ([int(float(q)*N) for q in sys.argv[6].split('/')] if test else range(N)):
            o=os.path.abspath(f'te/{n}_{f:03d}.jpg' if test else f'fr/{n}_{f:03d}.jpg')
            if not test and os.path.exists(o): continue
            t=time.time();s.frame_set(f);s.render.filepath=o;bpy.ops.render.render(write_still=True);print('T',n,f,round(time.time()-t,1),flush=True)
