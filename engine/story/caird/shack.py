"""Before It Stops #13: The James Caird, 1916. shack.py W H SPP test|full SHOTS [fractions a/b/c]
Sets: sea (Gerstner swell, lifeboat), island beach, snow mountains, museum. White stick figures; the hero (Shackleton) carries the only amber light."""
import sys,os,math,random,time,json
sys.path.insert(0,'/home/claude/bis/engine/story');sys.path.insert(0,'/home/claude/bis/engine/puzzle')
from stick_scene import _cap,capsule,rope,fbm,SC,Stick
from kit import *
import numpy as np
from mathutils import noise
SC.update({'h':1.0,'w':.97,'c':1.03,'x':.95,'y':1.0,'z':.98})
FOGC=[(.012,.026,.055)]
def fogify(m,D=40,col=None,hz=0):
    n=m.node_tree.nodes;l=m.node_tree.links
    if any(x.type=='MIX_SHADER' for x in n): return m
    out=next(x for x in n if x.type=='OUTPUT_MATERIAL');p=next(x for x in n if x.type in('BSDF_PRINCIPLED','EMISSION'))
    cd=n.new('ShaderNodeCameraData')
    q=n.new('ShaderNodeMath');q.operation='DIVIDE';l.new(cd.outputs['View Distance'],q.inputs[0]);q.inputs[1].default_value=-D
    e_=n.new('ShaderNodeMath');e_.operation='EXPONENT';l.new(q.outputs[0],e_.inputs[0])
    s_=n.new('ShaderNodeMath');s_.operation='SUBTRACT';s_.inputs[0].default_value=.97;l.new(e_.outputs[0],s_.inputs[1])
    c=s_.outputs[0]
    if hz:
        g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Position'],sp.inputs[0])
        k=n.new('ShaderNodeMapRange');k.inputs[1].default_value=hz[0];k.inputs[2].default_value=hz[1];k.inputs[3].default_value=hz[2];k.inputs[4].default_value=0;l.new(sp.outputs[2],k.inputs[0])
        a=n.new('ShaderNodeMath');a.operation='ADD';l.new(c,a.inputs[0]);l.new(k.outputs[0],a.inputs[1]);mn=n.new('ShaderNodeMath');mn.operation='MINIMUM';l.new(a.outputs[0],mn.inputs[0]);mn.inputs[1].default_value=.97;c=mn.outputs[0]
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*(col or FOGC[0]),1);e.inputs[1].default_value=1.5
    mx=n.new('ShaderNodeMixShader');l.new(c,mx.inputs[0]);l.new(p.outputs[0],mx.inputs[1]);l.new(e.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],out.inputs[0]);return m
def fm(name,col,rough=.8,D=40,hz=0,**k): return fogify(mat(name,col,rough,**k),D,hz=hz)
def sky(top=(.002,.004,.014),mid=(.012,.03,.075),moon=((60,420,90),),stars=900,hor=None):
    s=new_scene();w=s.world;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background']
    tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Generated'],sp.inputs[0]);r=n.new('ShaderNodeValToRGB')
    e=r.color_ramp.elements;e[0].position=.0;e[0].color=(*(hor or [x*1.6 for x in FOGC[0]]),1);e[1].position=.75;e[1].color=(*top,1);x=e.new(.24);x.color=(*mid,1)
    l.new(sp.outputs[2],r.inputs[0]);l.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=1.0
    V=[];F=[];r2=random.Random(9)
    for i in range(stars):
        az=r2.uniform(0,6.283);el=math.asin(r2.uniform(.08,.98));D=600;q=r2.choice((.4,.55,.75,1.2))*(1+(r2.random()<.03));c=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)));a1=c.cross(Vector((0,0,1))).normalized();a2=c.cross(a1)
        k=len(V);V+=[c*D+a1*q,c*D+a2*q,c*D-a1*q,c*D-a2*q];F.append((k,k+1,k+2,k+3))
    if stars: mesh('stars',V,F,mat('star',(.7,.82,1),1,emit=1.3))
    for mp in moon: sphere(14,mp,mat('moon',(.78,.88,1),1,emit=1.6),32)
    return s
# ---------------- sea ----------------
WAVES=[]
def setwaves(scale=1.,seed=2,dirn=0):
    WAVES.clear();r=random.Random(seed)
    for i in range(22):
        if i<3: lam=(70,52,38)[i]*scale;A=lam*.03
        elif i<10: lam=r.uniform(9,22)*scale;A=lam*.022*r.uniform(.6,1.1)
        else: lam=r.uniform(1.8,6)*max(.6,scale**.5);A=lam*.028*r.uniform(.5,1.1)
        th=R(dirn)+r.gauss(0,.25 if i<3 else .5 if i<10 else .9)
        WAVES.append((A,2*math.pi/lam,th,.8 if i>=3 else .5,r.uniform(0,6.3)))
def gerst(X,Y,t):
    dx=np.zeros_like(X);dy=np.zeros_like(X);z=np.zeros_like(X);J=np.ones_like(X)
    for A,k,th,Q,ph in WAVES:
        c,s=math.cos(th),math.sin(th);w=math.sqrt(9.81*k);a=k*(c*X+s*Y)-w*t+ph;ca,sa=np.cos(a),np.sin(a)
        dx+=Q*A*c*ca;dy+=Q*A*s*ca;z+=A*sa;J-=Q*A*k*sa
    return dx,dy,z,J
def gz(x,y,t):
    X=np.array([[x]],'f8');Y=np.array([[y]],'f8');dx,dy,z,J=gerst(X,Y,t)
    return float(z[0,0])
SEA=[]
def sea(cx,cy,sx=90,sy=140,nx=220,ny=300,col=(.006,.03,.042),D=55):
    xs=np.linspace(-sx/2,sx/2,nx)+cx;ys=np.linspace(-sy*.25,sy*.75,ny)**1.0+cy
    X,Y=np.meshgrid(xs,ys);V=np.c_[X.ravel(),Y.ravel(),np.zeros(X.size)];F=[]
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i;F.append((a,a+1,a+nx+1,a+nx))
    m=mat('sea',col,.16,spec=.6);n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    at=n.new('ShaderNodeAttribute');at.attribute_name='foam';tx=n.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=1.6;tx.inputs['Detail'].default_value=8
    g=n.new('ShaderNodeNewGeometry');l.new(g.outputs['Position'],tx.inputs['Vector'])
    mm=n.new('ShaderNodeMath');mm.operation='MULTIPLY';l.new(at.outputs['Fac'],mm.inputs[0]);l.new(tx.outputs[0],mm.inputs[1])
    mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=.26;mr.inputs[2].default_value=.5;l.new(mm.outputs[0],mr.inputs[0])
    mx=n.new('ShaderNodeMixRGB');l.new(mr.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(*col,1);mx.inputs[2].default_value=(.30,.36,.42,1);l.new(mx.outputs[0],p.inputs['Base Color'])
    rr=n.new('ShaderNodeMapRange');rr.inputs[3].default_value=.05;rr.inputs[4].default_value=.8;l.new(mr.outputs[0],rr.inputs[0]);l.new(rr.outputs[0],p.inputs['Roughness'])
    b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.6;t2=n.new('ShaderNodeTexNoise');t2.inputs['Scale'].default_value=1.4;t2.inputs['Detail'].default_value=6;l.new(g.outputs['Position'],t2.inputs['Vector']);l.new(t2.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    fogify(m,D)
    o=mesh('sea',V,F,m,True);o.data.attributes.new('foam','FLOAT','POINT');SEA.append((o,X,Y))
    x0,x1,y0,y1=xs[0]+1,xs[-1]-1,ys[0]+1,ys[-1]-1;B=3000
    V2=[(-B,-B,0),(B,-B,0),(B,B,0),(-B,B,0),(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]
    far=mesh('far',V2,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m);return o
def sea_at(f,t0=0):
    t=t0+f/24
    for o,X,Y in SEA:
        dx,dy,z,J=gerst(X,Y,t);V=np.c_[(X+dx).ravel(),(Y+dy).ravel(),z.ravel()].astype('f4')
        old=o.data;me=old.copy();me.vertices.foreach_set('co',V.ravel());me.attributes['foam'].data.foreach_set('value',np.clip((1.0-J.ravel())*1.6,0,1).astype('f4'));me.update();o.data=me;bpy.data.meshes.remove(old)
# ---------------- boat ----------------
def hull(m,deck=None,L=6.9,B=1.85,Dp=.95,canvas=True):
    xs=np.linspace(-L/2,L/2,28);V=[];F=[];nr=11
    for x in xs:
        u=x/(L/2);w=B/2*max(.02,(1-abs(u)**2.2))**.55;sh=.12*u*u+.05*u;d=Dp*(1-.25*u*u)
        for k in range(nr):
            a=math.pi*k/(nr-1);V.append((x,-math.cos(a)*w,sh-math.sin(a)*d*(.35+.65*math.sin(a)**.5)))
    for i in range(len(xs)-1):
        for k in range(nr-1): a=i*nr+k;F.append((a,a+nr,a+nr+1,a+1))
    o=mesh('hull',V,F,m,True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.045
    P=[o]
    if canvas:
        cv=[];cf=[]
        for i,x in enumerate(xs):
            u=x/(L/2);w=B/2*max(.02,(1-abs(u)**2.2))**.55;sh=.12*u*u+.05*u
            for k in range(5): cv.append((x,-w+2*w*k/4,sh+.02+.05*math.sin(math.pi*k/4)))
        for i in range(len(xs)-1):
            for k in range(4):
                a=i*5+k
                if not(-1.9<xs[i]<-.2 and k in (1,2)): cf.append((a,a+5,a+6,a+1))
        P.append(mesh('canvas',cv,cf,deck,True))
    return P
def mkboat(sail=True):
    wd=fm('boatw',(.28,.17,.09),.75,D=60,noise=.4,nscale=4,bump=.4,bscale=25);cvm=fm('canv',(.34,.32,.27),.95,D=60,bump=.3,bscale=30)
    P=hull(wd,cvm);rp=fm('bt',(.40,.32,.2),.9)
    P.append(cyl(.05,3.4,(.9,0,1.75),wd,seg=12));P.append(cyl(.04,2.4,(-2.3,0,1.2),wd,seg=12))
    if sail:
        sv=[(.95,0,.5),(.95,0,3.2),(2.8,.15,2.6),(3.0,.25,.55)];P.append(mesh('sail',sv,[(0,1,2,3)],fm('sailc',(.42,.40,.34),.95,bump=.4,bscale=12)))
        P.append(mesh('sail2',[(-2.28,0,.5),(-2.28,0,2.3),(-1.3,.12,1.9),(-1.2,.18,.5)],[(0,1,2,3)],MATS['sailc']))
    P.append(rope([(.9,0,3.4),(3.4,0,.2)],.012,rp));P.append(rope([(.9,0,3.4),(-3.3,0,.25)],.012,rp))
    e=parent(P,(0,0,0));return e
class Lantern:
    def __init__(s,par=None,power=60):
        fr=mat('lf',(.05,.04,.03),.5,.8);gl=mat('lg',(0,0,0),1);p=next(x for x in gl.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(1,.48,.08,1);p.inputs['Emission Strength'].default_value=7
        s.b=box((.11,.11,.15),(0,0,0),gl);s.t=cyl(.075,.05,(0,0,0),fr,seg=16,r2=.02);s.h=torus(.04,.006,(0,0,0),fr,rot=(R(90),0,0))
        for o in (s.b,s.t,s.h): o.visible_shadow=False;o.rotation_mode='XYZ'
        s.l=point((0,0,0),power,(1,.50,.16),.06);s.P=power;s.track={}
        if par:
            for o in (s.b,s.t,s.h,s.l): o.parent=par
    def at(s,f,hand,pw=1):
        sw=.08*math.sin(f/24*3.1);c=Vector(hand)-Vector((0,0,.17))
        s.h.location=Vector(hand)-Vector((0,0,.02));s.b.location=c;s.t.location=c+Vector((0,0,.1))
        for o in (s.b,s.t,s.h):o.rotation_euler=(sw,sw*.5,0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
        fl=.9+.06*math.sin(f*1.3)+.05*math.sin(f*2.9);s.l.location=c;s.l.data.energy=s.P*fl*pw;s.l.keyframe_insert('location',frame=f);s.l.data.keyframe_insert('energy',frame=f);s.track[f]=c
# ---------------- people ----------------
def P_(k,par=None):
    p=Stick(k)
    if par:
        for o in list(p.o.values())+list(p.x.values()): o.parent=par
    return p
def sit(p,f,x,y,face,z,i=0,arm=None,arm2=None,lean=.25,bob=.05):
    """sitting: hips at z, thighs forward, shins down"""
    c=p.sc;h=R(face);fx=Vector((math.cos(h),math.sin(h),0));sd=Vector((-math.sin(h),math.cos(h),0));up=Vector((0,0,1))
    D=lambda a:fx*math.sin(a)-up*math.cos(a);hip=Vector((x,y,z))
    def put(n,a,d):
        q=d.to_track_quat('Z','Y');o=p.o[n]
        if n in p.pos and p.pos[n].dot(q)<0:q.negate()
        p.pos[n]=q.copy();o.location=a;o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f);return a+d.normalized()*p.len[n[:2]]
    for n,q in (('l',.085),('r',-.085)):
        kn=put('th'+n,hip+sd*q*c,D(1.45));an=put('sh'+n,kn,D(.15));put('ft'+n,an,fx)
    ln=lean+bob*math.sin(f/24*1.6+i)
    sh=put('to',hip,up*math.cos(ln)+fx*math.sin(ln));hb=Vector(sh)+up*.19*c+fx*(math.sin(ln)*.15)
    o=p.o['hd'];o.location=hb;o.keyframe_insert('location',frame=f);hands={}
    for n,q,ov in (('l',.13,arm2),('r',-.13,arm)):
        a,e=ov if ov else (.9+.05*math.sin(f/24+i),.9)
        el=put('ua'+n,sh+sd*q*c-up*.05*c,D(a)+sd*(.15 if n=='l' else -.15));hands[n]=put('fa'+n,el,D(a+e)+sd*(-.1 if n=='l' else .1))
    p.hb=hb;p.hand=hands;return hb
def stand(p,f,x,y,face,z,ph=0,amp=0,lean=0,arm=None,arm2=None,crouch=0):
    return p.pose(f,x,y,face,ph,amp,lean,arm,arm2,0,crouch,z)
def walkph(f,spd,st=1.45): return 2*math.pi*spd*f/24/st
# ---------------- terrain ----------------
def terrain(fn,x0,x1,y0,y1,nx,ny,m,name='ter'):
    xs=np.linspace(x0,x1,nx);ys=np.linspace(y0,y1,ny);V=[];F=[]
    for y in ys:
        for x in xs: V.append((x,y,fn(x,y)))
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i;F.append((a,a+1,a+nx+1,a+nx))
    return mesh(name,V,F,m,True)
def snowmat(name='snow',D=60,col=(.70,.78,.90),thr=(.78,.90)):
    m=mat(name,col,.55,noise=.12,nscale=.4,bump=.35,bscale=3,detail=4);n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    g=n.new('ShaderNodeNewGeometry');sp=n.new('ShaderNodeSeparateXYZ');l.new(g.outputs['Normal'],sp.inputs[0])
    tx=n.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=.05;tx.inputs['Detail'].default_value=3;l.new(g.outputs['Position'],tx.inputs['Vector'])
    tm=n.new('ShaderNodeMath');tm.operation='MULTIPLY';l.new(tx.outputs[0],tm.inputs[0]);tm.inputs[1].default_value=.5
    a=n.new('ShaderNodeMath');a.operation='ADD';l.new(sp.outputs[2],a.inputs[0]);l.new(tm.outputs[0],a.inputs[1])
    mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=thr[0];mr.inputs[2].default_value=thr[1];l.new(a.outputs[0],mr.inputs[0])
    src=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
    mx=n.new('ShaderNodeMixRGB');l.new(mr.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=(.06,.065,.075,1)
    if src: l.new(src,mx.inputs[2])
    else: mx.inputs[2].default_value=(*col,1)
    l.new(mx.outputs[0],p.inputs['Base Color']);p.inputs['Subsurface Weight'].default_value=.08;return fogify(m,D)
def rocks(n,area,m,seed=1,s=(.2,1.4),zf=lambda x,y:0):
    r=random.Random(seed)
    for i in range(n):
        x=r.uniform(*area[0]);y=r.uniform(*area[1]);o=sphere(r.uniform(*s),(x,y,zf(x,y)),m,8);o.scale=(1,r.uniform(.6,1.3),r.uniform(.35,.7));o.rotation_euler=(r.random(),r.random(),r.random())
        for p in o.data.polygons:p.use_smooth=False
def crowd(n,cx,cy,seed=3,spread=(5,2),face=-90,zf=lambda x,y:0,wave=None):
    r=random.Random(seed);out=[]
    for i in range(n):
        k='xyz'[i%3];p=Stick(k);x=cx+r.uniform(-spread[0],spread[0]);y=cy+r.uniform(-spread[1],spread[1]);out.append((p,x,y,face+r.uniform(-25,25),i))
    return out
def crowd_pose(C,f,zf,wave=0):
    for p,x,y,fc,i in C:
        if wave and i%2==0:
            a=(2.7+.25*math.sin(f/24*7+i),.3);stand(p,f,x,y,fc,zf(x,y),arm=a,arm2=(2.6+.25*math.sin(f/24*7+i+1),.3) if i%4==0 else None)
        else: stand(p,f,x,y,fc,zf(x,y),lean=.05+.03*math.sin(f/24*1.4+i),arm=(.08+.05*math.sin(f/24+i),.25))
# ---------------- sprites (steam, from sim.c) ----------------
SPR='/home/claude/shack/spr/';BB=[]
def steam(loc,h,off=0,e=1.0,flip=False):
    im=bpy.data.images.load(f'{SPR}steam_000.png',check_existing=False);w=h*im.size[0]/im.size[1];x=-1 if flip else 1
    o=mesh('bb',[(-w/2*x,0,0),(w/2*x,0,0),(w/2*x,0,h),(-w/2*x,0,h)],[(0,1,2,3)],loc=loc);uv=o.data.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    m=bpy.data.materials.new('bb%d'%len(BB));m.use_nodes=True;n_=m.node_tree.nodes;l=m.node_tree.links;n_.clear()
    t=n_.new('ShaderNodeTexImage');t.image=im;t.extension='CLIP';em=n_.new('ShaderNodeEmission');tr=n_.new('ShaderNodeBsdfTransparent');mx=n_.new('ShaderNodeMixShader');ou=n_.new('ShaderNodeOutputMaterial')
    l.new(t.outputs[0],em.inputs[0]);em.inputs[1].default_value=e;l.new(t.outputs[1],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],ou.inputs[0]);o.data.materials.append(m)
    o.visible_diffuse=False;o.visible_shadow=False;BB.append((o,im,off));return o
def bb_at(f):
    for o,im,off in BB:
        im.filepath=f'{SPR}steam_{(f+off)%240:03d}.png';im.reload()
        cam=bpy.context.scene.camera.matrix_world.translation;d=cam-o.location;o.rotation_euler=(0,0,math.atan2(d.y,d.x)-math.pi/2)
# ---------------- shots ----------------
SHOTS=dict(s01=72,s02=72,s03=60,s04=72,s05=72,s06=72,s07=72,s08=72,s09=60,s10=48,s11=72,s12=72,s13=72,s14=72)
PRE={}   # per-frame python callbacks (sea, sprites)
def boat_motion(E,N,bx,by,t0,heading=90,adv=0):
    for f in range(-1,N+2):
        t=t0+f/24;x=bx+adv*f/24*math.cos(R(heading));y=by+adv*f/24*math.sin(R(heading))
        z=gz(x,y,t);zf=gz(x+2.6*math.cos(R(heading)),y+2.6*math.sin(R(heading)),t);zb=gz(x-2.6*math.cos(R(heading)),y-2.6*math.sin(R(heading)),t)
        zl=gz(x-.9*math.sin(R(heading)),y+.9*math.cos(R(heading)),t);zr=gz(x+.9*math.sin(R(heading)),y-.9*math.cos(R(heading)),t)
        E.location=(x,y,z+.42);E.rotation_euler=(math.atan2(zl-zr,1.8)*.8,-math.atan2(zf-zb,5.2)*.85,R(heading));E.keyframe_insert('location',frame=f);E.keyframe_insert('rotation_euler',frame=f)
def crew(E,f,hero_stand=False,sext=False,lant=None,point=False):
    """six men in boat-local coords (x along boat)"""
    P=crew.P
    if hero_stand: stand(P['h'],f,-2.55,0,0,.05,lean=.12+.05*math.sin(f/24*2),arm=(.62,.22),arm2=(.3,.4))
    else: sit(P['h'],f,-2.6,0,0,.22,0,arm=(1.15,.55),arm2=(.6,.8))
    if sext: stand(P['w'],f,-1.35,-.15,-35,.05,lean=.05,arm=(2.0,1.15),arm2=(1.85,1.25))
    else: sit(P['w'],f,-1.35,.25,0,.22,1)
    sit(P['c'],f,.2,.35,180,.2,2,lean=.45);sit(P['x'],f,1.4,-.3,180,.2,3,lean=.5)
    if point: stand(P['y'],f,2.2,.2,10,.05,arm=(1.75,.05),arm2=(.2,.3))
    else: sit(P['y'],f,2.3,.25,170,.2,4,lean=.55)
    sit(P['z'],f,.9,-.35,10,.22,5,lean=.6)
    if lant: lant.at(f,P['h'].hand['r'])
def sea_shot(n,N):
    global crew
    FOGC[0]=(.010,.022,.045);sky(top=(.001,.003,.01),mid=(.01,.025,.06),moon=((-120,520,160),))
    setwaves(1.0 if n!='s04' else 1.55,seed=2,dirn=95)
    E=mkboat();crew.P={k:P_(k,E) for k in 'hwcxyz'};lan=Lantern(E,45)
    t0=40;bx,by=0,0
    sea(0,0,110,190,230,320,D=48)
    sun((R(-62),R(8),R(165)),4.0,(.45,.62,1.0),1.5);area((-20,-30,25),(0,0,0),2500,20,(.35,.5,1.));area((8,30,8),(0,0,1),3000,10,(.5,.65,1.))
    if n=='s01':
        boat_motion(E,N,bx,by,t0,12,1.4)
        for f in range(-1,N+2): crew(E,f,True,lant=lan)
        camera([(0,(-6.5,-9.5,2.6),(0,0,1.0)),(1,(-3.2,-7.4,2.2),(2.2,.4,1.3))],26,N,2.8,9,.03);ride(N,t0,.7)
    if n=='s03':
        boat_motion(E,N,bx,by,t0+10,80,1.2)
        for f in range(-1,N+2): crew(E,f,True,lant=lan)
        cam_follow(E,N,[(0,(-5.6,-2.6,2.3),(-2.4,0,1.6)),(1,(-4.6,-1.8,2.0),(-2.4,0,1.7))],30,2.4,3.4)
    if n=='s04':
        boat_motion(E,N,bx,by,t0+3,100,1.8)
        for f in range(-1,N+2): crew(E,f,False,lant=lan)
        camera([(0,(-5,-8.5,.4),(0,1,2.6)),(1,(-2.5,-7.2,.6),(0,4,3.4))],20,N,4,9,.05);ride(N,t0+3,.6,.2)
    if n=='s05':
        boat_motion(E,N,bx,by,t0+20,80,1.0)
        cam_follow(E,N,[(0,(1.6,-3.2,1.2),(-1.4,.2,2.1)),(1,(.8,-2.7,1.1),(-1.4,.2,2.3))],26,2.2,3.6)
        sd=sphere(2.2,(-30,28,16),mat('sunw',(1,.97,.9),1,emit=8),24);sd.parent=E
        sx=box((.12,.04,.1),(0,0,0),mat('sext',(.75,.7,.55),.3,1));sx.parent=E;sx.rotation_mode='XYZ'
        for f in range(-1,N+2):
            crew(E,f,False,sext=True,lant=lan);P=crew.P['w'];sx.location=(P.hand['l']+P.hand['r'])/2;sx.keyframe_insert('location',frame=f)
        sun((R(-79),0,R(-25)),.8,(1,.95,.88),.7)
    if n=='s06':
        FOGC[0]=(.03,.045,.07)
        boat_motion(E,N,bx,by,t0+30,80,1.4)
        for f in range(-1,N+2): crew(E,f,False,point=True,lant=lan)
        sg=snowmat('sg',D=230,col=(.72,.80,.92),thr=(.55,.75));rk=fm('rk',(.06,.065,.07),.9,D=230)
        terrain(lambda x,y:max(-3,(220-abs(x)*.25-(y-260)*1.4))*.0+mtn(x,y,260,95),-260,260,200,380,160,60,sg)
        camera([(0,(-1.0,-9.5,3.4),(1.2,25,3.5)),(1,(-.2,-7.8,3.6),(1.5,25,5))],30,N,5,30,.03);ride(N,t0+30,.7,.4)
    PRE[n]=lambda f:sea_at(f,PRE['t0'])
    PRE['t0']=t0 if n=='s01' else t0+{'s03':10,'s04':3,'s05':20,'s06':30}[n]
    return lan
def mtn(x,y,y0,h):
    d=max(0,y-y0);r=abs(noise.noise(Vector((x*.012,y*.012,1.7))));b=fbm((x*.02,y*.02,4),6)
    return min(h,d*1.2)*(.55+.6*(1-r)+.25*b)-4
def ride(N,t0,k=.65,lift=0):
    o=bpy.context.scene.camera;sc=bpy.context.scene;L=[]
    for f in range(N+1):
        sc.frame_set(f);L.append((o.location.copy(),o.rotation_quaternion.copy()))
    zs=[gz(l.x,l.y,t0+f/24) for f,(l,q) in enumerate(L)];zs=[sum(zs[max(0,i-4):i+5])/len(zs[max(0,i-4):i+5]) for i in range(len(zs))]
    for f,(l,q) in enumerate(L):
        o.location=l+Vector((0,0,k*zs[f]+lift));o.rotation_quaternion=q;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
def cam_follow(E,N,keys,lens,fs,fd):
    """camera keys in boat-local coords, smoothed so the camera floats with the boat"""
    o=camera(keys,lens,N,fs,fd,0);o.parent=E;o.matrix_parent_inverse=Matrix.Identity(4)
    return o
def island(n,N):
    FOGC[0]=(.026,.04,.065);sky(top=(.004,.007,.02),mid=(.02,.04,.08),moon=((-150,400,110),),stars=500)
    setwaves(.35,seed=5,dirn=80);sea(0,-10,120,120,200,200,D=70)
    zf=lambda x,y:-.4+(y-2)*.07+.25*fbm((x*.15,y*.15,1))+max(0,y-14)**1.6*.25+ (max(0,y-30)*1.0)
    sn=snowmat('isn',D=90,col=(.55,.6,.7));terrain(zf,-60,60,-2,90,170,140,sn)
    rk=fm('rk',(.05,.05,.055),.9,D=90);rocks(70,((-30,30),(2,22)),rk,4,(.2,1.2),zf)
    for sx in (-1,1):terrain(lambda x,y,sx=sx:zf(x,y)+max(0,60-abs(x-sx*55)*1.2)*max(0,(y-20))/70*1.6,sx*25,sx*90,0,90,60,60,sn,'cl')
    bt=hull(fm('ubw',(.25,.16,.09),.8,D=90),canvas=False)[0];bt.location=(-3,9.5,zf(-3,9.5)+.82);bt.rotation_euler=(math.pi,0,R(8))
    bt2=hull(MATS['ubw'],canvas=False,L=6.0)[0];bt2.location=(4.5,10.5,zf(4.5,10.5)+.76);bt2.rotation_euler=(math.pi,0,R(-12))
    sun((R(-55),R(-12),R(200)),1.3,(.45,.62,1.0),1.5);area((0,-30,30),(0,6,0),2500,30,(.4,.55,1))
    C=crowd(22,0,6.6,spread=(9,1.7),face=-90)
    PRE['t0']=12;PRE[n]=lambda f:sea_at(f,12)
    if n=='s02':
        E=mkboat();crew.P={k:P_(k,E) for k in 'hwcxyz'};lan=Lantern(E,45)
        for f in range(-1,N+2):
            crowd_pose(C,f,zf,wave=1);t=12+f/24;x,y=-1.0+f/24*.5,.8-f/24*.9;E.location=(x,y,gz(x,y,t)+.42);E.rotation_euler=(0,0,R(-100));E.keyframe_insert('location',frame=f);E.keyframe_insert('rotation_euler',frame=f)
            crew(E,f,True,lant=lan)
        camera([(0,(3.0,11.5,2.6),(-.5,-1,.9)),(1,(1.6,10.2,2.3),(0,-2.5,.9))],28,N,3.5,10,.02);return lan
    if n=='s13':
        hl=fm('yh',(.04,.04,.045),.5,D=110);sh=[box((22,4,3),(0,0,0),hl,bev=.4),box((7,3,3),(-1,0,2.8),fm('yw',(.5,.5,.48),.6,D=110),bev=.2),cyl(.8,4,(1,0,5.5),hl),cyl(.12,10,(-6,0,6),hl),cyl(.12,9,(6,0,5.5),hl)]
        e=parent(sh,(0,0,0));e.rotation_euler=(0,0,R(10))
        for f in range(-1,N+2):
            crowd_pose(C,f,zf,wave=1);e.location=(-30+f/24*1.2,-55,gz(-30,-55,12+f/24)+.6);e.keyframe_insert('location',frame=f)
        camera([(0,(5,13,4.5),(-8,-40,2)),(1,(3,12.5,4.0),(-9,-40,2.5))],28,N,5,14,.02);return None
def peaks(x,y,base=0):
    r=1-abs(noise.noise(Vector((x*.018,y*.018,3.3))));r2=1-abs(noise.noise(Vector((x*.05,y*.05,7.1))))
    return base+r**2*55+r2**2*9+fbm((x*.1,y*.1,2),4)*1.5
def mountains(n,N):
    moon=((-180,600,180),)
    if n=='s12': FOGC[0]=(.10,.09,.11);sky(top=(.02,.035,.08),mid=(.25,.18,.20),hor=(.9,.42,.22),moon=(),stars=60)
    else: FOGC[0]=(.016,.03,.06);sky(top=(.002,.004,.014),mid=(.014,.032,.075),moon=moon,stars=900)
    sn=snowmat('msn',D=110);H=Stick('h');W=Stick('w');C=Stick('c');lan=Lantern(None,55);rp=mat('rope',(.40,.30,.18),.9)
    mn=sun((R(-60),R(15),R(195)),1.8,(.45,.62,1.0),1.2);area((0,-40,40),(0,0,0),2200,30,(.35,.5,1.))
    if n=='s07':
        FOGC[0]=(.03,.045,.07)
        setwaves(.4,7,90);sea(0,-62,160,80,170,120,D=90);bpy.data.objects.remove(bpy.data.objects['far'])
        def zf(x,y):
            v=-.5+y*.06
            if y>9: v+=min(60,(y-9)**1.3*1.6)*(.55+.7*(1-abs(noise.noise(Vector((x*.035,y*.02,1))))))+max(0,y-40)*.3*fbm((x*.05,y*.05,6))*4+(fbm((x*.22,y*.12,8),5)*3.5+abs(noise.noise(Vector((x*.5,y*.08,2))))*2.5 if y>11 else 0)
            return v+fbm((x*.2,y*.2,4))*.25
        sn=snowmat('s7',D=200,col=(.52,.6,.72),thr=(.86,.96));terrain(zf,-120,120,-3,90,240,260,sn);rocks(20,((-20,-3.5),(0,9)),fm('rk',(.05,.05,.055),.9),3,(.3,1.4),zf);rocks(20,((5,20),(0,9)),MATS['rk'],4,(.3,1.4),zf)
        sun((R(58),0,R(-20)),.7,(.45,.62,1.0),1.2)
        b=mkboat(sail=False);b.location=(-6,1.2,zf(-6,1.2)+.25);b.rotation_euler=(0,R(-8),R(20))
        PRE['t0']=5;PRE[n]=lambda f:sea_at(f,5)
        for f in range(-1,N+2):
            stand(H,f,0,4,90,zf(0,4),lean=-.1,arm=(.2,.3));stand(W,f,-1.0,3.6,85,zf(-1,3.6),lean=-.12);stand(C,f,1.0,3.5,95,zf(1,3.5),lean=-.1,arm=(1.6+.1*math.sin(f*.1),.05));lan.at(f,H.hand['r'])
        camera([(0,(2.4,-.2,1.6),(0,10,3.2)),(1,(1.6,.9,1.2),(0,14,7.0))],20,N,4,4.5,.01);return lan
    if n=='s08':
        sky(top=(.002,.004,.014),mid=(.014,.032,.075),moon=((-520,60,110),),stars=900)
        sn=snowmat('msn',D=110);H=Stick('h');W=Stick('w');C=Stick('c');lan=Lantern(None,55)
        mn=sun((R(-60),R(15),R(195)),1.8,(.45,.62,1.0),1.2);area((0,-40,40),(0,0,0),2200,30,(.35,.5,1.));area((-30,0,6),(0,0,4),3000,15,(.5,.65,1.))
        terrain(lambda x,y:peaks(x,y,-80)*1.3,-420,-70,-200,300,120,160,sn,'bg')
        zf=lambda x,y:6+y*.28-x*x*.22+fbm((x*.15,y*.15,3))*.35
        terrain(zf,-14,14,-30,40,110,200,sn);rocks(14,((3,12),(-20,30)),fm('rk',(.05,.05,.055),.9),8,(.2,.8),zf)
        for f in range(-1,N+2):
            u=f/N;y0=-1.5+u*3.4;ph=walkph(f,.8,1.1)
            for p,dy,i in ((H,0,0),(W,-1.5,1),(C,-3.0,2)):
                y=y0+dy;stand(p,f,0,y,90,zf(0,y),ph+i*1.3,.45,.28,arm=(1.05,.9) if p is H else (.5+.3*math.sin(ph+i),.6))
            lan.at(f,H.hand['r'])
        camera([(0,(4.0,-3.4,zf(0,-3.4)-1.7),(0,-1.6,zf(0,-1.6)+1.5)),(1,(3.6,-.8,zf(0,-.8)-1.6),(0,1.0,zf(0,1.0)+1.7))],24,N,3.2,4.5,.02);return lan
    if n in ('s09','s10','s11'):
        zf=lambda x,y:-(y*.85 if y>0 else y*.25)+fbm((x*.12,y*.12,2))*.35+abs(x)**1.5*.03
        terrain(lambda x,y:peaks(x,y,-75)*1.1,-260,260,40,380,280,190,sn,'bg')
        terrain(zf,-30,30,-15,70,130,190,sn);rocks(18,((-25,25),(5,60)),fm('rk',(.05,.05,.055),.9),9,(.3,1.2),zf)
        if n=='s09':
            for f in range(-1,N+2):
                stand(H,f,0,-.4,90,zf(0,-.4),lean=.15,arm=(.9,.6));stand(W,f,-1.1,-1.3,70,zf(-1.1,-1.3),lean=.1);stand(C,f,1.1,-1.4,110,zf(1.1,-1.4),lean=.12,arm=(1.6,.1));lan.at(f,H.hand['r'])
            camera([(0,(-1.5,-6.5,2.6),(0,-.5,1.0)),(1,(-.5,-5.0,2.1),(0,-.5,.9))],27,N,3,5.5,.015)
            c=bpy.context.scene.camera
        if n=='s10':
            for f in range(-1,N+2):
                for p,yy,i in ((H,0,0),(W,-.85,1),(C,-1.7,2)):
                    z=zf(0,yy);sit(p,f,0,yy,90,z+.12,i,lean=.35,arm=(.7,.7) if p is not H else (1.1,.5),arm2=(.6,.8))
                lan.at(f,H.hand['r'])
            for k,yy in enumerate((0,-.85,-1.7)):
                for j in range(3): t=torus(.22-j*.05,.03,(0,yy-.1,zf(0,yy)+.05+j*.04),rp)
            camera([(0,(-3.2,-2.6,1.3),(0,-.6,.6)),(1,(-2.5,-1.8,1.0),(0,-.6,.6))],26,N,2.4,3.4,.012)
        if n=='s11':
            sun((R(-50),0,R(-60)),1.6,(.5,.65,1.),2)
            Y=lambda f:(f/N)**1.25*55
            for f in range(-1,N+2):
                y0=Y(max(0,f))
                for p,dy,i in ((H,0,0),(W,-.85,1),(C,-1.7,2)):
                    yy=y0+dy;sit(p,f,0,yy,90,zf(0,yy)+.12+.05*math.sin(f*.9+i),i,lean=-.25,arm=(1.3,.4) if p is H else (.9,.6),arm2=(.5,.6),bob=.12)
                lan.at(f,H.hand['r'])
            o=camera([(0,(0,0,0),(0,1,0)),(1,(0,0,0),(0,1,0))],24,N,4,5,0)
            for f in range(N+1):
                y=Y(f)-.8;l=Vector((-1.9-.3*f/N,y-2.6+.6*f/N,zf(0,y-2.6)+1.25));t=Vector((0,y+1.5,zf(0,y+1.5)+.5));l+=Vector((math.sin(f*.9)*.04,0,math.sin(f*1.3)*.04*(f/N)))
                o.location=l;aim(o,t);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        return lan
    if n=='s12':
        mn.data.energy=.4;sun((R(-78),R(-6),0),3.5,(1,.55,.25),2)
        zf=lambda x,y:(-(y-4)*.55 if y>4 else 0)+fbm((x*.1,y*.1,3))*.4
        terrain(zf,-50,50,-10,60,140,160,sn);terrain(lambda x,y:peaks(x,y,-60),-260,260,60,380,170,110,sn,'bg')
        setwaves(.25,4,80);so=sea(0,70,160,90,150,100,D=140);so.location.z=zf(0,52)-.5;bpy.data.objects['far'].location.z=zf(0,52)-.5;PRE['t0']=0
        YS=36
        for i,x in enumerate((-9,-1,8)):
            box((7,4,3.4),(x,YS+i*1.5,zf(x,YS+i*1.5)+1.2),fm('shed',(.20,.08,.05),.8,D=140));box((7.6,4.6,.4),(x,YS+i*1.5,zf(x,YS+i*1.5)+3.0),fm('roofsn',(.6,.65,.75),.7,D=140))
        cyl(.5,8,(3,YS+1,zf(3,YS+1)+4),fm('chim',(.12,.06,.04),.8,D=140))
        for k in range(3): box((.1,30,.1),(-3+k*1.5,YS+14,zf(0,YS+14)+.3),fm('jetty',(.15,.1,.06),.8,D=140))
        steam((3,YS+1,zf(3,YS+1)+7.8),9,0,1.2);steam((3.4,YS+1.4,zf(3,YS+1)+8),8,90,.9,True)
        PRE[n]=lambda f:(sea_at(f,0),bb_at(f))
        for f in range(-1,N+2):
            stand(H,f,-.5,2,90,zf(-.5,2),lean=-.05,arm=(1.0,.4));stand(W,f,-1.9,1.4,80,zf(-1.9,1.4),lean=0,arm=(2.6,.2) if f>30 else None);stand(C,f,1.7,1.3,100,zf(1.7,1.3),lean=.05);lan.at(f,H.hand['r'],.6)
        camera([(0,(.6,-3.6,4.4),(0,30,-12)),(1,(.3,-2.2,4.0),(0,36,-15))],26,N,6,8,.012);return lan
def ropes_at(f,P,m):
    pass
def museum(n,N):
    FOGC[0]=(.01,.01,.012);new_scene((.002,.002,.003));fl=mat('mfl',(.05,.045,.04),.18,bump=.05,bscale=10);wl=mat('mwl',(.12,.13,.15),.85,bump=.1,bscale=6)
    box((30,30,.1),(0,0,-.05),fl);box((30,.2,9),(0,9,4.5),wl);box((.2,30,9),(-10,0,4.5),wl);box((.2,30,9),(10,0,4.5),wl)
    for x in (-6,0,6): box((.3,18,.4),(x,0,8.6),mat('beam',(.1,.1,.11),.6))
    pl=mat('plinth',(.06,.06,.065),.4);box((7.6,2.6,.5),(0,2,.25),pl,bev=.05)
    E=mkboat(sail=False);E.location=(0,2,1.35);E.rotation_euler=(0,0,R(0))
    for x in (-4.2,4.2):cyl(.04,.9,(x,-.2,.45),mat('post',(.6,.55,.4),.3,1),seg=16)
    rope([(-4.2,-.2,.85),(0,-.2,.6),(4.2,-.2,.85)],.025,mat('vel',(.25,.03,.03),.7))
    box((1.2,.05,.8),(5.5,8.89,2.2),mat('plaque',(.75,.7,.6),.6))
    a=area((0,-2,7),(0,2,1),900,3,(1,.62,.3));area((-6,-6,6),(0,2,1),500,6,(.5,.6,.8));area((7,-3,5),(0,2,1),300,4,(.8,.85,1))
    camera([(0,(5.5,-7.5,3.6),(0,2,1.4)),(1,(3.4,-4.8,2.5),(-.4,2,1.4))],26,N,3.5,8,.006);return None
def build(n):
    N=SHOTS[n];PRE.clear();BB.clear();WAVES.clear();SEA.clear()
    if n in ('s01','s03','s04','s05','s06'): lan=sea_shot(n,N)
    elif n in ('s02','s13'): lan=island(n,N)
    elif n=='s14': lan=museum(n,N)
    else: lan=mountains(n,N)
    return N,lan
def project(N,lan,n):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={'t':[],'cam':[]}
    for f in range(N):
        s.frame_set(f)
        if lan and f in lan.track:
            p=lan.track[f];mw=lan.l.parent.matrix_world if lan.l.parent else Matrix.Identity(4);out['t'].append([round(q,5) for q in W(s,s.camera,mw@Vector(p))]+[1])
        else: out['t'].append([0,0,-1,0])
        out['cam'].append([list(r) for r in s.camera.matrix_world])
    json.dump(out,open(f'fr/{n}.json','w'))
if __name__=='__main__':
    w,h,spp=map(int,sys.argv[1:4]);test=sys.argv[4]=='test';os.makedirs('fr',exist_ok=True);os.makedirs('te',exist_ok=True)
    for n in sys.argv[5].split(','):
        N,lan=build(n);setup_render(w,h,spp);s=bpy.context.scene;s.render.use_persistent_data=False
        for o in s.objects:
            if o.type=='LIGHT' and o.data.type=='AREA': o.visible_glossy=False
        s.render.use_motion_blur=True;s.render.motion_blur_shutter=.5
        if not test: project(N,lan,n)
        frs=[min(N-1,int(float(q)*N)) for q in sys.argv[6].split('/')] if test else [f for f in range(N) if f%int(os.environ.get('STEP','1'))==int(os.environ.get('OFF','0'))]
        for f in frs:
            o=os.path.abspath(f'te/{n}_{f:03d}.jpg' if test else f'fr/{n}_{f:03d}.jpg')
            if not test and os.path.exists(o): continue
            t=time.time();s.frame_set(f)
            if n in PRE: PRE[n](f);bpy.context.view_layer.update()
            s.render.filepath=o;bpy.ops.render.render(write_still=True);print('T',n,f,round(time.time()-t,1),flush=True)
