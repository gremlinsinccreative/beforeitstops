"""Before It Stops #16: Stanislav Petrov, 26 Sep 1983. petrov.py W H SPP test|full SHOTS [fractions a/b/c]
Sets: Soviet early-warning bunker (wall map, consoles, phone), orbit (satellite over the night/dawn Earth), sunlit cloud tops.
White stick figures; the hero carries the only amber light (duty lantern on his belt)."""
import sys,os,math,random,time,json
sys.path.insert(0,'/home/claude/bis/engine/story/caird')
from shack import *
import shack
import numpy as np
from mathutils import noise
HERE=os.path.dirname(os.path.abspath(__file__))
AMB=(1,.50,.14)
def smooth(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def lv(a,b,u):return Vector(a).lerp(Vector(b),u)
def camfn(fn,N,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=5000;c.clip_start=.03
    o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop
    pq=None
    for f in range(-1,N+2):
        l,t=fn(f);o.location=Vector(l);aim(o,t)
        if pq is not None and pq.dot(o.rotation_quaternion)<0:o.rotation_quaternion.negate()
        pq=o.rotation_quaternion.copy();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if fstop:c.dof.focus_distance=(Vector(l)-Vector(t)).length if focus is None else focus(f);c.dof.keyframe_insert('focus_distance',frame=f)
    return o
def imgmat(name,path,strength=1.0):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
    t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(path);e=n.new('ShaderNodeEmission');e.inputs[1].default_value=strength;o=n.new('ShaderNodeOutputMaterial')
    l.new(t.outputs[0],e.inputs[0]);l.new(e.outputs[0],o.inputs[0]);return m,e
def plane(w,h,loc,m,rot=(R(90),0,0),name='pl'):
    o=mesh(name,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],m,loc=loc);uv=o.data.uv_layers.new(name='u')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=c
    o.rotation_euler=rot;return o
def emat(name,col,e):
    m=mat(name,(0,0,0),.5);p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=e;return m
# ---------------- bunker ----------------
SCR={}
def bunker():
    shack.FOGC[0]=(.012,.02,.035)
    new_scene((0.002,0.003,0.006),1)
    con=fm('concrete',(.19,.20,.21),.85,D=22,noise=.35,nscale=1.4,bump=.3,bscale=7,detail=4)
    flo=fm('bfloor',(.07,.075,.08),.55,D=22,noise=.3,nscale=.8,bump=.08,bscale=3)
    box((14,11,.1),(0,0,-.05),flo);box((14,11,.1),(0,0,5.05),con)
    box((14,.2,5.1),(0,5.35,2.5),con);box((14,.2,5.1),(0,-5.5,2.5),con);box((.2,11,5.1),(-6.6,0,2.5),con);box((.2,11,5.1),(6.6,0,2.5),con)
    for x in (-4.5,-1.5,1.5,4.5):box((.5,11,.35),(x,0,4.8),con)   # ceiling beams
    for y in (-4,-1,2):box((13,.08,.06),(0,y,4.6),emat('strip',(.55,.7,1),2.0))
    # wall map (3 variants stacked, emission keyframed)
    m=bpy.data.materials.new('maps');m.use_nodes=True;nn=m.node_tree.nodes;ll=m.node_tree.links;nn.clear();prev=None
    for k in ('map','mapw','mapm'):
        t=nn.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{HERE}/{k}.png');e=nn.new('ShaderNodeEmission');e.inputs[1].default_value=0;ll.new(t.outputs[0],e.inputs[0]);SCR[k]=e
        if prev is None:prev=e.outputs[0]
        else:a=nn.new('ShaderNodeAddShader');ll.new(prev,a.inputs[0]);ll.new(e.outputs[0],a.inputs[1]);prev=a.outputs[0]
    o_=nn.new('ShaderNodeOutputMaterial');ll.new(prev,o_.inputs[0]);plane(7.2,3.6,(0,5.2,2.75),m,rot=(0,0,0))
    fr=mat('mframe',(.05,.055,.06),.5,.6);box((7.6,.15,.2),(0,5.2,.88),fr);box((7.6,.15,.2),(0,5.2,4.62),fr)
    # consoles
    pn=fm('panel',(.05,.06,.065),.5,D=22,bump=.05,bscale=40);bt=[emat('b1',(.3,.8,1),2.5),emat('b2',(.8,.9,1),2.0),emat('b3',(.2,1,.6),1.6),emat('b4',(.1,.25,.5),1.0)]
    crt=emat('crt',(.35,.85,.9),1.2);rnd=random.Random(7)
    def desk(x,y,w=1.7,mon=True,mx=0):
        box((w,.85,.06),(x,y,.76),pn,.01);box((w,.6,.7),(x,y+.1,.38),pn);box((w,.35,.32),(x,y+.32,.95),pn,rot=(R(-35),0,0))
        for i in range(int(w*14)):
            bx=x-w/2+.06+rnd.random()*(w-.12);by=y+.22+rnd.random()*.18;bz=.88+(by-y-.22)*.75
            box((.03,.03,.015),(bx,by,bz+.03),rnd.choice(bt),rot=(R(-35),0,0))
        if mon:
            box((.5,.42,.42),(x+mx,y+.3,1.32),pn,.03);plane(.38,.3,(x+mx,y+.08,1.34),crt,rot=(0,0,0))
    desk(0,1.25,mx=-.6);desk(-2.6,2.0);desk(2.6,2.0);desk(-5.3,-1,mon=True);desk(5.3,-1)
    for x in (-5.9,5.9):
        box((.6,8,2.2),(x,0,1.1),pn)
        for i in range(120):
            box((.02,.035,.035),(x+(.31 if x<0 else -.31),rnd.uniform(-3.8,3.8),rnd.uniform(.6,2.0)),rnd.choice(bt))
    # phone on the hero's desk
    ph=mat('phone',(.03,.03,.035),.35);box((.24,.2,.09),(.3,1.0,.835),ph,.02)
    hs=capsule(Vector((.19,.97,.9)),Vector((.41,.97,.9)),.03,ph)
    # wall clock
    cf=emat('clockf',(.7,.78,.85),.6);cyl(.34,.04,(-4.4,5.2,3.4),cf,rot=(R(90),0,0),seg=48)
    hd=mat('hand',(.02,.02,.02),.5);CL=[box((.03,.02,.2),(-4.4,5.16,3.4),hd),box((.02,.02,.3),(-4.4,5.155,3.4),hd)]
    # lights: cold fill from the strips + the map glow
    area((0,0,4.5),(0,0,0),80,8,(.55,.68,1),sy=6);area((-4,-3,3),(0,1,1),120,2,(.5,.6,1))
    area((0,4.6,2.7),(0,0,1.2),0,6,(.6,.8,1),sy=3);SCR['glow']=bpy.context.scene.objects[-1]
    alarm=[point((x,4.6,4.5),0,(.85,.92,1),.15) for x in (-3,3)]
    return hs,CL,alarm
def chair(x,y):
    c=mat('chair',(.06,.065,.07),.7,bump=.2,bscale=30);P=[box((.5,.5,.09),(0,0,.46),c,.03),box((.5,.08,.6),(0,-.27,.82),c,.03),cyl(.03,.4,(0,0,.24),c,seg=10),cyl(.28,.03,(0,0,.04),c,seg=5)]
    return parent(P,(x,y,0))
def scr_keys(N,mode):
    """emission of map/warn/many + glow light per frame"""
    for f in range(-1,N+2):
        t=f/24;blink=1 if (int(t*3.2)%2==0) else .25
        w={'alarm':(0,2.2*blink,0),'calm':(1.4,0,0),'many':(1.2,0,1.6*smooth(8,20,f)*(1-smooth(34,46,f))),'warn_dim':(0,1.2*blink,0)}[mode]
        for k,v in zip(('map','mapw','mapm'),w):SCR[k].inputs[1].default_value=v;SCR[k].inputs[1].keyframe_insert('default_value',frame=f)
        g=SCR['glow'].data;g.energy=420*max(w);g.keyframe_insert('energy',frame=f)
def alarm_keys(alarm,N,on=True,k=1.):
    for f in range(-1,N+2):
        v=(900*k*(1 if int(f/24*3.2)%2==0 else .05)) if on else 0
        for a in alarm:a.data.energy=v;a.data.keyframe_insert('energy',frame=f)
def clock_keys(CL,N,m0,m1):
    for f in range(-1,N+2):
        m=m0+(m1-m0)*max(0,min(1,f/N))
        for o,a in ((CL[0],m/720*2*math.pi),(CL[1],m/60*2*math.pi)):
            L=.1 if o is CL[0] else .15;o.location=(-4.4+L*math.sin(a),5.15,3.4+L*math.cos(a));o.rotation_euler=(0,a,0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def hip_lantern(p,lan,f,face=90):
    hip=Vector(p.o['to'].location);h=R(face);sd=Vector((-math.sin(h),math.cos(h),0));fx=Vector((math.cos(h),math.sin(h),0))
    lan.at(f,hip-sd*.2+fx*.05+Vector((0,0,.02)))
def crew(f,A,B,mode='sit'):
    for p,x,i in ((A,-2.6,0),(B,2.6,1)):
        if mode=='sit':sit(p,f,x,1.25,90,.5,i,arm=(1.2+.05*math.sin(f/10+i),.5),arm2=(1.15,.55),lean=.1,bob=.02)
        else:stand(p,f,x+(.3 if i else -.3),1.0,90-(40 if i else -40)+8*math.sin(f/9+i),0,lean=.05,arm=(1.6+.5*math.sin(f/5+i),.9),arm2=(.4+.3*math.sin(f/6+i*2),.6))
# ---------------- orbit / clouds ----------------
def orbit(clouds_close=False):
    shack.FOGC[0]=(0,0,0)
    sky(top=(0,0,.001),mid=(0,.004,.02) if clouds_close else (0,0,.002),hor=(.06,.12,.3) if clouds_close else (0,0,.003),moon=(),stars=2200)
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=1
    if not clouds_close:
        e=mat('earth',(.002,.012,.05),.5,noise=.95,nscale=.16,col2=(.62,.70,.85),detail=8,bump=.2,bscale=.3);sphere(95,(0,0,-101),e,128)
        at=bpy.data.materials.new('atm');at.use_nodes=True;n=at.node_tree.nodes;l=at.node_tree.links;n.clear()
        lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.12;em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.25,.5,1,1)
        mu=n.new('ShaderNodeMath');mu.operation='POWER';l.new(lw.outputs['Facing'],mu.inputs[0]);mu.inputs[1].default_value=4
        tr=n.new('ShaderNodeBsdfTransparent');mx=n.new('ShaderNodeMixShader');o=n.new('ShaderNodeOutputMaterial')
        em.inputs[1].default_value=3;l.new(mu.outputs[0],mx.inputs[0]);l.new(tr.outputs[0],mx.inputs[1]);l.new(em.outputs[0],mx.inputs[2]);l.new(mx.outputs[0],o.inputs[0])
        sphere(96.6,(0,0,-101),at,128)
    else:
        cm=mat('cloudtop',(.78,.8,.86),.85,spec=.3,bump=.15,bscale=.8,sss=.0,noise=.3,nscale=.05,col2=(.55,.6,.72))
        def fn(x,y):
            v=fbm((x/22.,y/22.,3),6);w=fbm((x/5.,y/5.,8),3)
            return -6+3.0*max(-.3,v)+.5*w
        o=terrain(fn,-300,300,-300,300,320,320,cm,'cl');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
        box((400,400,.2),(0,0,-8.5),mat('sea',(.004,.012,.03),.2,spec=1))
    sun((R(82),0,R(70)),4.5 if clouds_close else 5.0,(1,.8,.6) if clouds_close else (1,.95,.9),.6)
    if clouds_close:sun((R(10),0,0),.6,(.45,.6,1),5)
    # satellite
    gold=mat('foil',(1,.62,.2),.22,1,bump=.3,bscale=30);pnl=mat('solar',(.02,.04,.12),.25,.3,bump=.05,bscale=80);st=mat('sst',(.5,.52,.55),.35,.8)
    P=[cyl(.35,1.3,(0,0,0),gold,rot=(0,R(90),0),seg=24),cyl(.2,.4,(.85,0,0),st,rot=(0,R(90),0),seg=24,r2=.32)]
    for sg in (1,-1):
        P.append(box((.05,.05,.9),(0,sg*.6,0),st,rot=(R(90),0,0)));P.append(box((1.0,2.2,.03),(0,sg*1.9,0),pnl,.01))
        for k in range(4):P.append(box((1.02,.02,.035),(0,sg*(1.0+.55*k+.27),0),st))
    for o in P:o.visible_shadow=not clouds_close
    return parent(P,(0,0,0))
GL=[]
def glints(pts,z=-3.7):
    for x,y in pts:
        o=sphere(.16,(x,y,z),emat('glint',(1,.95,.85),12),12);o.visible_shadow=False;GL.append(o)
# ---------------- shots ----------------
SHOTS=dict(p01=60,p02=52,p03=52,p04=52,p05=52,p06=52,p07=52,p08=60,p09=52,p10=44)
INFO={}
def build(n):
    N=SHOTS[n];INFO.clear();GL.clear();INFO['hero']=None
    if n in('p02','p08'):
        sat=orbit(clouds_close=(n=='p08'))
        if n=='p02':
            for f in range(-1,N+2):
                sat.location=(f/24*.5,0,0);sat.rotation_euler=(R(15),R(-8)+f*.002,R(20)+f*.004);sat.keyframe_insert('location',frame=f);sat.keyframe_insert('rotation_euler',frame=f)
            camfn(lambda f:(lv((-2.4,-3.6,1.1),(-1.8,-3.2,.8),ease(f/N))+Vector((f/24*.5,0,0)),lv((.9,4,-1.5),(1.0,4,-1.8),ease(f/N))+Vector((f/24*.5,0,0))),N,24)
            INFO['sat']=sat
            INFO['glints']=[(x,y,-101+math.sqrt(95**2-x*x-y*y)+.05) for x,y in ((-.5,8),(1,10),(2.2,7.5),(1.5,12),(3.2,9.5))]
            for x,y,z in INFO['glints']:o=sphere(.06,(x,y,z),emat('glint',(1,.95,.85),12),10);o.visible_shadow=False
        else:
            pts=[(-3,12),(1,15),(4,11),(-1,18),(6,16)]
            glints(pts,z=-3.2)
            for f in range(-1,N+2):
                sat.location=(-1.2+f/24*.3,2.0,3.0);sat.rotation_euler=(R(20),R(-10),R(40)+f*.003);sat.keyframe_insert('location',frame=f);sat.keyframe_insert('rotation_euler',frame=f)
            camfn(lambda f:(lv((-2.5,-4.2,4.6),(-1.8,-3.2,3.9),ease(f/N)),lv((1.5,13,-3.5),(1.6,14,-3.8),ease(f/N))),N,20)
            INFO['glints']=[(x,y,-3.2) for x,y in pts]
        return N
    hs,CL,alarm=bunker();p=P_('h');A=P_('w');B=P_('x');lan=Lantern(power=26);ch=chair(0,.35)
    mode={'p01':'alarm','p03':'alarm','p04':'warn_dim','p05':'warn_dim','p06':'many','p07':'warn_dim','p09':'calm','p10':'calm'}[n]
    scr_keys(N,mode);alarm_keys(alarm,N,on=n in('p01','p03'),k=1. if n=='p01' else .6)
    clock_keys(CL,N,*{'p01':(5,5.5),'p03':(6,6.5),'p04':(7,8),'p05':(8,12),'p06':(12,13),'p07':(14,16),'p09':(38,39),'p10':(40,40.5)}[n])
    def sitting(f,arm=None,arm2=None,lean=.15):
        sit(p,f,0,.42,90,.5,0,arm=arm or (1.25+.04*math.sin(f/12),.45),arm2=arm2 or (1.2,.5),lean=lean,bob=.01);hip_lantern(p,lan,f)
    def standing(f,x=0,y=.62,face=90,lean=.05,arm=None,arm2=None,crouch=0,ph=0,amp=0):
        stand(p,f,x,y,face,0,ph=ph,amp=amp,lean=lean,arm=arm,arm2=arm2,crouch=crouch);hip_lantern(p,lan,f,face)
    def chair_at(f,y,x=-.95):ch.location=(x,y,0);ch.keyframe_insert('location',frame=f)
    if n=='p01':
        for f in range(-1,N+2):
            k=ease(f/18)
            standing(f,y=.62,crouch=.75*(1-k),lean=.55-.45*k,arm=(.95-.2*k,.35+.25*k),arm2=(.9-.2*k,.4+.2*k));chair_at(f,.35-.45*ease(f/14),0)
            crew(f,A,B,'sit' if f<30 else 'stand')
        camfn(lambda f:(lv((1.25,-1.25,1.35),(1.05,-1.0,1.5),ease(f/N)),lv((-.35,1.8,1.35),(-.3,1.8,1.45),ease(f/N))),N,22)
    if n=='p03':
        for f in range(-1,N+2):standing(f,y=.62,arm=(.15,.3),arm2=(.1,.3));crew(f,A,B,'stand');chair_at(f,-.1)
        camfn(lambda f:(lv((.9,-3.8,1.6),(.6,-3.0,1.9),ease(f/N)),lv((0,5,2.4),(0,5,2.6),ease(f/N))),N,20)
    if n=='p04':
        for f in range(-1,N+2):
            k=.5+.5*math.sin(f/24*5);standing(f,y=.62,lean=.1,arm=(.8+.06*k,.5),arm2=(.2,.3));crew(f,A,B,'stand');chair_at(f,-.1)
        camfn(lambda f:(lv((1.35,2.0,1.55),(1.2,1.85,1.45),ease(f/N)),lv((.12,.8,1.05),(.12,.8,1.08),f/N)),N,24,2.8)
    if n=='p05':
        for f in range(-1,N+2):
            x=-.9+1.8*(.5-.5*math.cos(f/N*math.pi));standing(f,x=x,y=.0,face=0,ph=walkph(f,1.0),amp=.45);crew(f,A,B,'stand');chair_at(f,-1.1,-2.2)
        camfn(lambda f:(Vector((3.6*math.cos(R(-120+40*f/N)),-.2+3.6*math.sin(R(-120+40*f/N)),1.9)),Vector((0,.2,1.1))),N,22)
    if n=='p06':
        for f in range(-1,N+2):standing(f,y=.62,arm=(.1,.3),arm2=(.1,.3),lean=-.05);crew(f,A,B,'stand');chair_at(f,-.1)
        camfn(lambda f:(lv((-.6,-.4,2.4),(-.3,.3,2.3),ease(f/N)),lv((.5,5,2.9),(.3,5,2.8),ease(f/N))),N,18)
    if n=='p07':
        for f in range(-1,N+2):
            k=ease((f-6)/14);standing(f,y=.62,lean=.12,arm=(.8+1.1*k,.5+1.4*k),arm2=(.2,.3));crew(f,A,B,'stand');chair_at(f,-.1)
            hnd=p.hand['r'];rest=Vector((.19,.97,.9));q0=Vector((1,0,0)).to_track_quat('Z','Y');q1=Vector((0,-.3,1)).to_track_quat('Z','Y')
            u=smooth(0,.35,k);hs.location=rest.lerp(hnd-Vector((0,-.02,.12)),u);hs.rotation_quaternion=q0.slerp(q1,u)
            hs.keyframe_insert('location',frame=f);hs.keyframe_insert('rotation_quaternion',frame=f)
        camfn(lambda f:(lv((1.9,-1.6,1.5),(1.6,-1.3,1.6),ease(f/N)),lv((.1,.9,1.4),(.15,.9,1.5),ease(f/N))),N,24,2.8)
    if n in('p09','p10'):
        for f in range(-1,N+2):
            if n=='p09':standing(f,y=3.9,face=90,arm=(.18+.03*math.sin(f/9),.4),arm2=(.15,.45),lean=.04)
            else:standing(f,y=.62,lean=.18,arm=(.75,.55),arm2=(.7,.6))
            crew(f,A,B,'sit');chair_at(f,.35,0)
        if n=='p09':camfn(lambda f:(lv((-1.3,2.4,.9),(-.9,2.7,1.0),ease(f/N)),lv((.2,5,2.0),(.1,5,2.1),ease(f/N))),N,20)
        else:camfn(lambda f:(lv((.95,-.95,1.5),(1.25,-1.25,1.35),ease(f/N)),lv((-.3,1.8,1.45),(-.35,1.8,1.35),ease(f/N))),N,22)
    INFO['lan']=lan;return N
def project(N,n):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={'t':[],'g':[]}
    for f in range(N):
        s.frame_set(f)
        if 'lan' in INFO:out['t'].append([round(q,5) for q in W(s,s.camera,Vector(INFO['lan'].track[f]))]+[1])
        else:out['t'].append([0,0,-1,0])
        if 'glints' in INFO:out['g'].append([[round(q,5) for q in W(s,s.camera,Vector(g))] for g in INFO['glints']])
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
