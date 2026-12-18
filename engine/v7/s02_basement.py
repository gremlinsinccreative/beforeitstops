from kit import *
from kit import _CF
ROOT=49; SPP=3
LINES=[
("In nineteen sixty-three, a man in Turkey knocked down a wall in his basement.","In *1963,* a man in Turkey *knocked* *down* a wall in his *basement.*","smash",.05),
("Behind it, he found a tunnel.","Behind it, he found a *tunnel.*","hole",.08),
("That tunnel led to more tunnels. And then, to an entire city.","That tunnel led to *more* *tunnels.* And then, to an entire *city.*","tunnel",.12),
("It goes up to eighteen levels deep. Two hundred and eighty feet, straight down.","It goes up to *18* *levels* deep. *280* *feet,* straight down.","city",.10),
("There was room for twenty thousand people,","There was room for *20,000* *people,*","crowd",.05),
("with churches, a wine press, and space for their animals.","with *churches,* a *wine* *press,* and space for their *animals.*","rooms",.10),
("Thousands of tiny shafts brought fresh air down from the surface.","*Thousands* of tiny *shafts* brought *fresh* *air* down from the surface.","shafts",.08),
("And they could seal it from the inside, by rolling giant stones across the tunnels.","And they could *seal* *it* from the inside, by rolling *giant* *stones* across the tunnels.","stone",.12),
("And the man who found it? No report even gives his name.","And the man who found it? No report even gives his *name.*","man",.35)]
SFX={'smash':[('whoosh',.10,.5,.4),('crumble',.22,.7),('crumble',.62,.8)],'hole':[('rumble',0,1.3,.14)],'tunnel':[('steps',.02,3,.2),('thud',.72,.8)],'city':[('rumble',0,4,.16),('ting',.05,.12,660),('ting',.3,.12,742),('ting',.55,.12,832),('thud',.85,.8)],'crowd':[('ting',.2,.12)],'rooms':[('ting',.05,.14,784),('ting',.36,.14,880),('ting',.68,.14,988)],'shafts':[('whoosh',.1,1.6,.22)],'stone':[('grind',.12,2.9,.2),('thud',.74,1.0)],'man':[('thud',.0,.6),('ting',.6,.12,520)]}
WARM=(1,.70,.40)
PLASTER=lambda:mat('plaster',(.62,.58,.50),.95,noise=.35,nscale=1.2,bump=.35,bscale=10)
STONE=lambda:mat('stoneb',(.50,.40,.30),.95,noise=.4,nscale=3,bump=.9,bscale=9)
WOOD=lambda:mat('wood',(.26,.14,.07),.7,noise=.45,nscale=5,bump=.4,bscale=18)
def rough(o,sub=3,amp=.12,scale=.9,seed=0):
    """make a surface look hand-carved"""
    m=o.modifiers.new('sub','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=m.render_levels=sub
    t=bpy.data.textures.new('c%d'%seed,'CLOUDS'); t.noise_scale=scale; t.noise_depth=2
    d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=amp; d.texture_coords='GLOBAL'; return o
def tube(path,r=1.0,flat=.0,m=None,seg=28,amp=.16,seed=1,caps=False,sub=1):
    """carved tunnel: rings along path (list of Vectors), flat floor"""
    V=[];F=[];n=len(path); rnd=random.Random(seed)
    for i,p in enumerate(path):
        a=path[min(i+1,n-1)]-path[max(i-1,0)]; a.normalize(); side=a.cross(Vector((0,0,1))).normalized(); up=side.cross(a)
        for k in range(seg):
            t=2*math.pi*k/seg; x=math.cos(t)*r; z=math.sin(t)*r*1.15
            z=max(z,-r*.85); V.append(p+side*x+up*z)
    for i in range(n-1):
        for k in range(seg): j=(k+1)%seg; F.append((i*seg+k,i*seg+j,(i+1)*seg+j,(i+1)*seg+k))
    if caps: F.append(tuple(reversed(range(seg)))); F.append(tuple((n-1)*seg+k for k in range(seg)))
    o=mesh('tube',V,F,m or ROCK(),True); rough(o,sub,amp,.55,seed); return o
def lamp(loc,p=18):
    cyl(.07,.05,(loc[0],loc[1],loc[2]),mat('clay',(.35,.16,.08),.8),seg=20,r2=.09); s=sphere(.028,(loc[0],loc[1],loc[2]+.06),GLOW('flame',(1,.55,.15),60),12); s.scale=(1,1,1.9); point((loc[0],loc[1],loc[2]+.16),p,WARM,.05)
def brickwall(n,f_hit,f_fall):
    rnd=random.Random(5); bw,bh=.42,.20
    for j in range(13):
        for i in range(-5,6):
            x=i*bw+(bw/2 if j%2 else 0); z=.1+j*bh
            d=math.hypot(x-.05,(z-1.25)*.85); o=box((bw-.018,.2,bh-.016),(x,0,z),STONE(),.018)
            if d<.78:
                f0=f_hit if d<.34 else f_fall+int(rnd.uniform(0,3)); v=Vector((rnd.uniform(-.7,.7)+x*.8,rnd.uniform(1.0,2.6),rnd.uniform(-.3,1.5))); w=[rnd.uniform(-7,7) for _ in range(3)]
                o.keyframe_insert('location',frame=max(0,f0-1)); o.keyframe_insert('rotation_euler',frame=max(0,f0-1)); fl=None
                for f in range(f0,n+1):
                    t=(f-f0)/FPS; zz=z+v.z*t-4.9*t*t
                    if zz<.1:
                        if fl is None: fl=t
                        t=fl+ (1-math.exp(-(t-fl)*5))*.1; zz=.1
                    o.location=(x+v.x*t,v.y*t,zz); o.rotation_euler=[a*t for a in w]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    box((12,.2,.8),(0,0,3.0),STONE())
def basement():
    box((9,7,.1),(0,-3.4,-.05),CONCRETE()); box((9,7,.15),(0,-3.4,2.75),WOOD())
    for y in (-.8,-2.2,-3.6): box((9,.16,.2),(0,y,2.6),WOOD())
    for s in (1,-1): box((.2,7,3),(s*2.4,-3.4,1.4),PLASTER())
    for z in (.5,1.0,1.5): box((.35,1.6,.04),(-2.15,-1.5,z),WOOD())
    for y,z,c in ((-1.0,.52,(.45,.16,.08)),(-1.5,.52,(.2,.3,.2)),(-1.9,1.02,(.5,.4,.25)),(-1.2,1.02,(.45,.16,.08)),(-1.6,1.52,(.3,.3,.35))): cyl(.1,.24,(-2.12,y,z+.13),mat('jar%s'%(c,),c,.45),seg=24,bev=.02,r2=.085)
    cyl(.3,.75,(1.95,-.75,.38),WOOD(),seg=28,bev=.02); [torus(.305,.012,(1.95,-.75,z),DARKSTEEL()) for z in (.15,.6)]
    sphere(.05,(.9,-1.7,2.3),GLOW('bulb',(1,.8,.5),40),16); cyl(.006,.4,(.9,-1.7,2.52),DARKSTEEL(),seg=8); point((.9,-1.7,2.2),95,(1,.74,.45),.08)
def digger(loc,rz,uid='d'): return Human('man2' if 0 else 'man',loc,rz,uid=uid,shirt=(.62,.58,.50),pants=(.16,.10,.06),skin=(.55,.32,.20),hair=(.015,.01,.008))
def hammer(h):
    a=h.J['hand_r'][0]; b=h.J['hand_r'][1]; d=Vector(b-a).normalized()
    o=cyl(.018,.95,(0,0,0),WOOD(),seg=14); k=box((.11,.22,.11),(0,0,.45),DARKSTEEL(),.015)
    for x in (o,k): x.parent=h.arm; x.parent_type='BONE'; x.parent_bone='hand_r'
    return o,k
def smash(n):
    new_scene((.03,.03,.04),.6); basement(); f1=int(n*.24); f2=int(n*.62); brickwall(n,f1,f2)
    box((6,.2,4),(0,3.0,1.5),mat('void',(.01,.008,.006),1)); point((.2,2.0,1.4),30,WARM,.2)
    h=digger((.62,-1.15,0),150); hm=hammer(h)
    hm[0].location=(0,.02,.30); hm[1].location=(0,.02,.30) 
    hm[0].rotation_euler=(R(0),0,0)
    up,dn=-128,-52
    pts=[(0,up*.8),(max(1,f1-6),up),(f1,dn),(f1+5,dn),(f2-9,up),(f2-5,up),(f2,dn),(n,dn*.8)]
    for sd in 'lr':
        h.key('upperarm_'+sd,[(f,(1,0,0),a) for f,a in pts]); h.rot('lowerarm_'+sd,(1,0,0),-32); h.rot('lowerarm_'+sd,(0,0,1),-30 if sd=='l' else 30)
    tw=[(0,(1,0,0),-6),(f1-6,(1,0,0),-10),(f1,(1,0,0),16),(f1+5,(1,0,0),14),(f2-9,(1,0,0),-10),(f2-5,(1,0,0),-10),(f2,(1,0,0),18),(n,(1,0,0),8)]
    h.key('spine_02',tw); h.rot('thigh_l',(1,0,0),-16); h.rot('thigh_r',(1,0,0),14); h.rot('calf_r',(1,0,0),8)
    area((-1.6,-3.4,2.3),(.2,0,1.2),80,1.2,(.75,.85,1))
    camera([(0,(-1.15,-3.9,1.45),(.35,0,1.2)),(1,(-.75,-3.4,1.4),(.42,0,1.2))],24,n,shake=.008)
def hole(n):
    new_scene((.02,.02,.03),.5); basement(); brickwall(1,-40,-40)
    for o in list(bpy.data.objects):
        if o.animation_data and o.animation_data.action and o.name.startswith('box'):
            bpy.context.scene.frame_set(1); 
    path=[Vector((.05+.25*math.sin(y*.3),.1+y*.55,1.0-.02*y)) for y in range(0,22)]; tube(path,.95,seed=3)
    for y in (3.2,7.2): lamp((.62,y,.75),34)
    camera([(0,(.1,-2.6,1.45),(.05,1,1.2)),(1,(.05,.15,1.3),(.2,6,1.0))],23,n,shake=.006)
def tunnel(n):
    new_scene((.015,.013,.012),.5)
    path=[Vector((1.4*math.sin(i*.26),i*.6,-.05*i)) for i in range(0,34)]; T=[(path,1.02,4)]
    for a in (9,15): # side tunnels branch off; overlapping wall faces are removed on both sides
        p=path[a]; s=-1 if a==9 else 1; T.append(([p+Vector((s*.5*k,.30*k,0)) for k in range(0,10)],.78,a)); lamp(tuple(p+Vector((s*2.6,1.75,-.45))),26)
    obs=[apply(tube(pt,r,seed=sd,sub=3)) for pt,r,sd in T]
    for i,o in enumerate(obs):
        for j,(pt,r,_) in enumerate(T):
            if i==j: continue
            Q=np.array([q[:] for a_,b_ in zip(pt,pt[1:]) for q in (a_,a_.lerp(b_,.33),a_.lerp(b_,.66))]); me=o.data
            C=np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('center',C); C=C.reshape(-1,3)
            dist=np.sqrt(((C[:,None]-Q[None])**2).sum(2)).min(1); kill=set(np.where(dist<r*.965)[0].tolist())
            import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[k] for k in kill],context='FACES'); bm.to_mesh(me); bm.free()
    for i,s in ((4,1),(10,-1),(17,1),(24,-1)): lamp(tuple(path[i]+Vector((s*.72,0,-.3))),30)
    h=digger((path[3].x,path[3].y,path[3].z-.87),180,'d2'); 
    f=lambda k:(path[min(33,int(k))].lerp(path[min(33,int(k)+1)],k-int(k)))
    h.walk(0,n,0.0)
    for i in range(n+1):
        k=3.2+i/n*5.2; p=f(k); q=f(k+.3); h.arm.location=(p.x,p.y,p.z-.87); h.arm.rotation_euler=(0,0,math.atan2(q.x-p.x,-(q.y-p.y))); h.arm.keyframe_insert('location',frame=i); h.arm.keyframe_insert('rotation_euler',frame=i)
    h.rot('upperarm_r',(1,0,0),-55)
    t=point((0,0,0),26,WARM,.05); fl=sphere(.035,(0,0,0),GLOW('flame',(1,.55,.15),60),12)
    for i in range(n+1):
        k=4.1+i/n*5.2; p=f(k)+Vector((.28,0,.25)); 
        for o in (t,fl): o.location=p; o.keyframe_insert('location',frame=i)
    camera([(0,tuple(f(.4)+Vector((0,0,.35))),tuple(f(5)+Vector((0,0,.1)))),(1,tuple(f(5.2)+Vector((0,0,.35))),tuple(f(10.5)+Vector((0,0,.05))))],23,n,shake=.006)
_LV=None
def citycut(levels=18,dz=4.74,hseed=3):
    """cutaway: rock slab with rooms carved out of the front face, connected by stairs and shafts; 18 levels = 85.3 m (280 ft)"""
    r=random.Random(hseed); W=30
    rooms=[]
    for l in range(levels):
        x=-13.5
        while x<12.5:
            w=r.uniform(3.2,7); rooms.append((x+w/2,-(l+1)*dz+1.1,w,r.uniform(2.1,2.9))); x+=w+r.uniform(1.0,1.8)
    H=levels*dz+6
    # front face built as a boolean of one slab with arched prisms (fast: single joined cutter)
    V=[];F=[]
    def arch(cx,z0,w,h,y0,y1):
        k=len(V); pts=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(a),h*.62+h*.38*math.sin(a)) for a in [math.pi*i/8 for i in range(9)]]
        m=len(pts)
        for y in (y0,y1): V.extend([(cx+p[0],y,z0+p[1]) for p in pts])
        F.append(tuple(range(k,k+m))); F.append(tuple(reversed(range(k+m,k+2*m))))
        for i in range(m): j=(i+1)%m; F.append((k+i,k+m+i,k+m+j,k+j))
    for cx,z,w,h in rooms: arch(cx,z-1.0,w,h,-1,3.0)
    slab=box((W,12,H),(0,6,-H/2-.2),ROCK()); cut(slab,mesh('cut',V,F)); apply(slab)
    V2=[];F2=[]; V,F=V2,F2
    def corr(x0,x1,z): 
        k=len(V2); V2.extend([(x0,-1,z),(x1,-1,z),(x1,1.4,z),(x0,1.4,z),(x0,-1,z+1.8),(x1,-1,z+1.8),(x1,1.4,z+1.8),(x0,1.4,z+1.8)]); F2.extend([tuple(a+k for a in f) for f in _CF])
    for a,b in zip(rooms,rooms[1:]):
        if abs(a[1]-b[1])<.1 and r.random()<.8: corr(a[0]+a[2]/2-.3,b[0]-b[2]/2+.3,a[1]-.98)
    cut(slab,mesh('cut2',V2,F2)); apply(slab)
    for k in range(3): cut(slab,cyl(.55,H,(-9.3+k*9.1,.2,-H/2+2),seg=20))
    apply(slab); return rooms,H
def surface():
    box((60,30,.4),(0,15,-.05),mat('grass',(.40,.36,.18),1,noise=.4,nscale=.7,bump=.5,bscale=4))
    for x,w,h,c in ((-9,5,3.4,(.72,.62,.48)),(-2.5,4.6,4.4,(.66,.52,.38)),(3.2,4.2,3.2,(.76,.68,.55)),(9,5.4,3.8,(.62,.5,.38))):
        box((w,4,h),(x,5,h/2),mat('h%s'%x,c,.95,noise=.25,nscale=1.5,bump=.3,bscale=6)); box((w+.4,4.4,.25),(x,5,h+.1),mat('roof',(.36,.17,.10),.9))
        box((.9,.1,1.9),(x-1,2.97,.95),WOOD()); box((.8,.1,.8),(x+1,2.97,1.9),GLOW('hw',(1,.75,.4),2.5))
def city(n):
    new_scene((.28,.36,.5),.7); rooms,H=citycut(); surface(); r=random.Random(1)
    for cx,z,w,h in rooms:
        if r.random()<.62: point((cx+r.uniform(-.2,.2)*w,1.2,z+.55),r.uniform(90,170),WARM,.15); sphere(.10,(cx,1.6,z+.2),GLOW('flame2',(1,.6,.2),25),10)
    men=[Human('man' if i%2 else 'woman',(0,-900,0),0,uid='c%d'%i,shirt=c) for i,c in enumerate(((.5,.2,.1),(.2,.28,.4),(.55,.45,.25)))]
    for j,(cx,z,w,h) in enumerate(rooms[:60]):
        if r.random()<.5: people(men[j%3],(cx+r.uniform(-.3,.3)*w,1.0,z-1.0),r.uniform(-60,60))
    for l in range(1,18,1):
        if l%3==0: text3d(f'{round(l*280/18/10)*10} FT',(0,-.55,-l*4.74-.55),1.25,GLOW('lab',(1,.85,.1),2.5))
    text3d('280 FT',(0,-.6,-85.3-1.0),2.0,GLOW('lab',(1,.85,.1),2.5))
    sun((R(55),0,R(-30)),2.2); area((0,-30,-40),(0,0,-45),9000,30,(.7,.8,1))
    camera([(0,(2,-19,4),(0,3,1)),(.15,(1.5,-18,0),(0,3,-3)),(.85,(0,-17,-76),(0,3,-78)),(1,(0,-16.5,-79),(0,3,-80.5))],28,n)
def people(h,loc,rz):
    """cheap posed copies: bakes the current pose to one mesh per part and instances it"""
    if not hasattr(h,'baked'):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); h.baked=[]
        al=h.arm.location.copy(); h.arm.location=(0,0,0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        for o in list(bpy.data.objects):
            if o.parent==h.arm: me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); h.baked.append((me,o.matrix_world.copy()))
        h.arm.location=al
    for me,mw in h.baked:
        o=bpy.data.objects.new('pp',me); bpy.context.collection.objects.link(o); o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(R(rz),4,'Z')@mw
def room(w=9,d=12,h=4.2,seed=2):
    for a in ((w,d,.3,0,0,-.15,0),(w,d,.6,0,0,h+.3,0)): rough(box(a[:3],a[3:6],ROCK()),5,.10,.8,seed)
    for s in (1,-1): rough(box((.8,d,h+.6),(s*(w/2+.2),0,h/2),ROCK()),5,.45,.9,seed+1)
    b=box((w+2,.8,h+.6),(0,d/2,h/2),ROCK()); V=cyl(.9,3,(0,d/2,1.2),rot=(R(90),0,0),seg=24); cut(b,V); apply(b); cut(b,box((1.8,3,1.2),(0,d/2,.6))); apply(b); rough(b,3,.3,.9,seed+2)
    box((4,.1,4),(0,d/2+2,1.5),mat('void',(.01,.008,.006),1))
def crowd(n):
    new_scene((.02,.017,.015),.5); room(9,15,4.2)
    for x in (-2.4,2.4):
        for y in (-3,1,5): rough(box((.8,.8,4.3),(x,y,2.1),ROCK()),4,.2,.6,3); lamp((x*.78,y-.5,1.5),42)
    cs=((.45,.2,.12),(.22,.28,.36),(.55,.45,.28),(.3,.34,.2),(.5,.46,.40))
    ks=('man','woman','man3','oldman','woman'); sk=((.6,.36,.23),(.66,.42,.29),(.55,.32,.2),(.6,.4,.28),(.5,.3,.19))
    hs=[Human(k,(0,-900,0),0,uid='k%d'%i,shirt=c,pants=tuple(x*.5 for x in c),skin=s,hair=(.5,.48,.45) if k=='oldman' else (.02,.014,.01)) for i,(k,c,s) in enumerate(zip(ks,cs,sk))]
    for i,h in enumerate(hs): h.rot('lowerarm_l',(1,0,0),-30-12*i); h.rot('head',(0,0,1),(-25,20,-10,30,5)[i])
    r=random.Random(11); P=[]
    while len(P)<54:
        p=(r.uniform(-3.9,3.9),r.uniform(-3.4,7))
        if all(math.hypot(p[0]-q[0],p[1]-q[1])>.62 for q in P) and not any(abs(p[0]-x)<.75 and abs(p[1]-y)<.75 for x in (-2.4,2.4) for y in (-3,1,5)) and not (abs(p[0])<.5 and p[1]<0): P.append(p); people(hs[len(P)%5],(p[0],p[1],0),r.uniform(-75,75))
    area((0,-6,3.6),(0,0,1),190,2.5,(1,.8,.6))
    camera([(0,(0,-6.6,2.0),(0,2,1.25)),(1,(0,-5.0,2.6),(0,3,1.2))],23,n,shake=.004)
def sheep(loc,rz,s=1):
    P=[]; w=mat('wool',(.75,.70,.60),1,bump=1,bscale=26); d=mat('sface',(.05,.04,.035),.8)
    b=sphere(.34,(0,0,.62),w,24); b.scale=(.85,1.3,.85); P.append(b); r=random.Random(3)
    for i in range(26): a=r.uniform(0,6.28); t=r.uniform(-.9,1.2); q=sphere(.13,(.27*math.cos(a)*math.cos(t*.5),r.uniform(-.38,.38),.64+.25*math.sin(a)),w,12); P.append(q)
    h=sphere(.13,(0,-.54,.80),d,20); h.scale=(.8,1.35,.95); P.append(h); P.append(sphere(.13,(0,-.44,.93),w,14))
    for x in (-1,1): e=sphere(.05,(x*.15,-.46,.86),d,10); e.scale=(1.6,.6,.6); P.append(e); P.append(sphere(.018,(x*.075,-.64,.85),mat('se',(.8,.7,.3),.2),10))
    for x in (-.15,.15):
        for y in (-.28,.28): P.append(cyl(.035,.42,(x,y,.2),d,seg=12))
    e=parent(P); e.location=loc; e.rotation_euler=(0,0,R(rz)); e.scale=(s,)*3; return e
def rooms(n):
    """three carved rooms side by side, camera tracks across"""
    new_scene((.02,.017,.015),.5); V=[];F=[]
    slab=box((22,9,7),(0,4.5,2.5),ROCK())
    for x in (-5.2,0,5.2):
        c=cyl(2.0,7,(x,3,2.0),rot=(R(90),0,0),seg=40); cut(slab,c); apply(slab); cut(slab,box((4.0,7,2.0),(x,3,1.0))); apply(slab)
    # church
    for a in ((.28,.16,1.7,-5.2,6.35,1.9),(1.05,.18,.28,-5.2,6.34,2.25)): box(a[:3],a[3:],mat('cross',(.80,.66,.45),.9),.03)
    box((1.5,.6,.8),(-5.2,5.6,.4),STONE(),.04); [lamp((-5.2+s*.55,5.5,.85),26) for s in (1,-1)]
    for y in (1.6,2.8): [box((1.1,.3,.35),(-5.2+s*.95,y,.18),STONE(),.03) for s in (1,-1)]
    h=Human('woman',(-5.75,3.7,0),180,uid='w',shirt=(.22,.28,.36),pants=(.12,.14,.18)); [h.rot('lowerarm_'+s,(1,0,0),-75) for s in 'lr']; h.rot('head',(1,0,0),12)
    # wine press
    cyl(.95,.55,(0,3.6,.28),STONE(),seg=40,bev=.04); cyl(.8,.1,(0,3.6,.56),mat('wine',(.22,.01,.04),.08),seg=40); cyl(.07,2.2,(0,3.6,1.6),WOOD(),seg=16); box((2.3,.2,.2),(0,3.6,1.45),WOOD(),.02); cyl(.62,.16,(0,3.6,.78),WOOD(),seg=32)
    for x,y in ((-1.4,4.9),(1.45,4.8),(1.35,2.2)): a=cyl(.26,.7,(x,y,.4),mat('amph',(.50,.22,.11),.7,noise=.2),seg=28,r2=.34); cyl(.16,.3,(x,y,.88),mat('amph'),seg=24,r2=.13)
    h=Human('man',(-.95,2.35,0),205,uid='m',shirt=(.5,.42,.28),pants=(.2,.13,.08),skin=(.55,.32,.2)); h.rot('upperarm_r',(1,0,0),-60); h.rot('upperarm_l',(1,0,0),-50)
    lamp((1.6,5.6,1.6),30); lamp((-1.6,5.6,1.6),30)
    # animals
    for p,rz,s in (((4.5,3.0,0),25,1.1),((5.9,3.6,0),-30,1.15),((5.2,5.0,0),10,1.05),((4.2,4.9,0),60,1)): sheep(p,rz,s)
    box((1.6,.5,.4),(5.2,1.9,.2),WOOD(),.02); lamp((6.7,5.4,1.7),34); lamp((3.7,5.4,1.7),30)
    for x in (-5.2,0,5.2): area((x,-1.5,3.0),(x,3,.8),75,1.2,(1,.8,.58))
    camera([(0,(-5.5,-2.9,1.6),(-5.2,4,1.45)),(.24,(-5.0,-2.7,1.6),(-5.0,4,1.4)),(.42,(-.2,-2.7,1.55),(-.1,4,1.15)),(.60,(.3,-2.6,1.5),(.1,4,1.1)),(.78,(5.0,-2.5,1.4),(5.1,4,.95)),(1,(5.2,-2.0,1.3),(5.15,4,.85))],23,n)
def shafts(n):
    """cutaway: narrow shafts, air particles falling to a room"""
    new_scene((.30,.40,.55),.8); H=15
    s=box((16,8,H+8),(0,4,-H/2-4),ROCK()); r=random.Random(5)
    for i in range(9): cut(s,cyl(.13,H*2,(-5.2+i*1.3+r.uniform(-.2,.2),0,0),seg=14)); apply(s)
    c=cyl(2.3,6,(0,2.0,-H+2.6),rot=(R(90),0,0),seg=40); cut(s,c); apply(s); cut(s,box((4.6,6,2.0),(0,2.0,-H+1.6))); apply(s)
    box((40,20,.2),(0,10,.05),mat('grass',(.40,.36,.18),1,noise=.4,nscale=.7,bump=.5,bscale=4))
    m=GLOW('air',(.55,.85,1),5)
    base=sphere(.05,(0,0,-900),m,8)
    for i in range(54):
        x=[o for o in range(9)][i%9]; rr=random.Random(5); xs=[-5.2+k*1.3+rr.uniform(-.2,.2) for k in range(9)]; o=inst(base,(xs[x],-.05,0)); o.scale=(.8,.8,3.2); ph=r.uniform(0,16)
        for f in range(0,n+1,1): z=-((ph+f*.16)%16)+1; o.location=(xs[x],-.05,z if z>-H+.8 else -900); o.keyframe_insert('location',frame=f)
    hs=[Human('man',(-.9,.6,-H+.6),20,uid='a',shirt=(.5,.42,.28),skin=(.55,.32,.2)),Human('woman',(.8,.7,-H+.6),-25,uid='b',shirt=(.45,.2,.12))]
    for h in hs: h.rot('head',(1,0,0),-28)
    lamp((1.7,2.2,-H+1.5),60); lamp((-1.7,2.2,-H+1.5),60); area((0,-5,-H+4),(0,1,-H+1.5),260,2,(1,.85,.65)); area((0,-12,-5),(0,0,-6),900,8,(.75,.85,1)); sun((R(50),0,R(-25)),2)
    camera([(0,(.6,-7.5,2.4),(0,1,0)),(.15,(.5,-7.5,1.2),(0,1,-1.5)),(.85,(0,-6.4,-H+2.3),(0,1,-H+1.9)),(1,(0,-5.8,-H+2.1),(0,1,-H+1.8))],25,n)
def stone(n):
    new_scene((.02,.017,.015),.5)
    b=rough(box((9,1.6,5),(0,1.6,2.2),ROCK()),0,0); b.modifiers.clear(); cut(b,cyl(.85,6,(0,1.6,1.15),rot=(R(90),0,0),seg=32)); apply(b); cut(b,box((1.7,6,1.15),(0,1.6,.57))); apply(b)
    rough(box((9,9,.2),(0,-2,-.1),ROCK()),5,.06,.7,4); rough(box((9,9,.4),(0,-2,3.7),ROCK()),5,.25,.9,5)
    for s in (1,-1): rough(box((.8,9,4.4),(s*3.4,-2,1.8),ROCK()),5,.45,.9,6)
    path=[Vector((0,2+.6*i,1.0)) for i in range(12)]; tube(path,.95,seed=8); point((0,6,1.4),70,(.55,.7,1),.2)
    d=cyl(1.12,.42,(0,0,0),mat('mill',(.60,.52,.42),.95,noise=.35,nscale=2.5,bump=1,bscale=8),rot=(0,0,0),seg=56,bev=.05); cut(d,cyl(.13,2,(0,0,0),seg=24)); apply(d)
    f0,f1=int(n*.10),int(n*.74); x0=-2.15; e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); d.parent=e; e.rotation_mode='XYZ'; d.rotation_euler=(R(90),0,0)
    h=Human('man',(0,0,0),90,uid='p',shirt=(.5,.42,.28),pants=(.2,.13,.08),skin=(.55,.32,.2)); h2=None
    h.walk(0,n,0,30,.6,arms=False)
    for s in 'lr': h.rot('upperarm_'+s,(1,0,0),-72); h.rot('lowerarm_'+s,(1,0,0),-6)
    h.rot('spine_01',(1,0,0),20)
    for f in range(n+1):
        k=ease((f-f0)/(f1-f0)); x=x0*(1-k); e.location=(x,.52,1.13); e.rotation_euler=(0,-x/1.12*-1,0); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_euler',frame=f)
        h.arm.location=(x-1.42,.42,0); h.arm.keyframe_insert('location',frame=f)
    lamp((1.75,.2,1.3),45); lamp((-2.6,-.6,1.5),40); area((1,-5,3),(0,0,1.1),170,1.6,(1,.82,.6))
    camera([(0,(1.0,-4.6,1.55),(-.55,0,1.15)),(1,(.3,-3.7,1.45),(-.15,0,1.15))],25,n,shake=.005)
def man(n):
    new_scene((.02,.018,.018),.5); rooms,H=citycut(7,4.4,9); b=box((16,14,.35),(0,-12.5,-13.2),ROCK()); rough(b,5,.2,.8,7); r=random.Random(3)
    for cx,z,w,h in rooms:
        if r.random()<.85: point((cx,1.2,z+.5),r.uniform(130,230),WARM,.15); sphere(.10,(cx,1.6,z+.2),GLOW('flame2',(1,.6,.2),25),10)
    h=digger((0,-8.2,-13.02),180,'d3'); h.rot('upperarm_r',(1,0,0),-35); h.rot('lowerarm_r',(1,0,0),-40); h.key('head',[(0,(0,0,1),-18),(n,(0,0,1),18)])
    hd=h.J['hand_r'][1]; point((.42,-8.75,-11.75),9,WARM,.05); sphere(.04,(.42,-8.75,-11.8),GLOW('flame',(1,.55,.15),60),12)
    area((0,-24,-8),(0,0,-14),2600,10,(.8,.8,.9))
    camera([(0,(0,-10.9,-11.45),(0,0,-12.2)),(1,(0,-13.6,-11.0),(0,0,-12.6))],24,n,shake=.004)
