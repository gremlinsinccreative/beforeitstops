"""Before It Stops story film: Halifax 1917. film.py W H SPP OUTDIR SHOT [frames]. Sets come from story.py, fire/smoke/steam are fluid-sim sprites (hx/sim.c)."""
import sys,re,json
src=open('story.py').read().split("{'office':office")[0]
src='\n'.join(l for l in src.split('\n') if not l.startswith('    camera(') and not l.startswith('W,H,SPP'))
src=re.sub(r"N\['\w+'\]",'NN',src); src=src.replace('FR=[int','_x=[int',1) if 0 else re.sub(r'^FR=.*$','',src,flags=re.M)
W,H,SPP,OUT,WHICH=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
FR=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
D=dict(s01=94,s02=64,s03=79,s04=58,s05=42,s06=42,s07=57,s08=62,s09=40,s10=74,s11=66,s12=26,s13=64,s14=52,s15=76,s16=68,s17=93,s18=82,s19=42)
NN=D[WHICH]
exec(src)
from kit import _CF
SPR='/home/claude/story/hx/spr/'
BB=[];TRK=[];LIT=[]
FOG=dict(col=(.62,.30,.16),d=.0045,k=.10)
def bb(kind,loc,h,off=0,flip=False,e=1.0,speed=1,n=100,asp=None,tint=(1,1,1),par=None,rate=1):
    im=bpy.data.images.load(f'{SPR}{kind}_000.png',check_existing=False); w=h*im.size[0]/im.size[1]; x=-1 if flip else 1
    o=mesh('bb',[(-w/2*x,0,0),(w/2*x,0,0),(w/2*x,0,h),(-w/2*x,0,h)],[(0,1,2,3)],loc=loc)
    uv=o.data.uv_layers.new(name='u'); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    m=bpy.data.materials.new('bb%d'%len(BB)); m.use_nodes=True; n_=m.node_tree.nodes; l=m.node_tree.links; n_.clear()
    t=n_.new('ShaderNodeTexImage'); t.image=im; t.extension='CLIP'; em=n_.new('ShaderNodeEmission'); tr=n_.new('ShaderNodeBsdfTransparent'); mx=n_.new('ShaderNodeMixShader'); ou=n_.new('ShaderNodeOutputMaterial')
    sp=n_.new('ShaderNodeSeparateColor'); l.new(t.outputs[0],sp.inputs[0]); mr=n_.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=1; mr.inputs[3].default_value=1*e; mr.inputs[4].default_value={'fire':3.2,'steam':1.15,'boom':1.55}[kind]*e
    l.new(sp.outputs[0],mr.inputs[0]); mu=n_.new('ShaderNodeMixRGB'); mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[2].default_value=(*tint,1); l.new(t.outputs[0],mu.inputs[1]); l.new(mu.outputs[0],em.inputs[0]); l.new(mr.outputs[0],em.inputs[1])
    l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],ou.inputs[0]); o.data.materials.append(m)
    o.visible_diffuse=False; o.visible_shadow=False
    if par: o.parent=par
    BB.append((o,im,kind,off,speed,n)); return o
def fire(loc,s=1,p=400):   # replaces the balloon fire
    bb('fire',(loc[0]+1.6*s,loc[1],loc[2]-.25*s),9*s,rnd.integers(0,99)); bb('fire',(loc[0]-.3*s,loc[1]+.5,loc[2]-.2*s),7*s,rnd.integers(0,99),True)
    L=point((loc[0],loc[1]-1.5*s,loc[2]+1.5*s),p,(1,.42,.12),.6*s); LIT.append((L,p)); TRK.append((loc[0],loc[1],loc[2]+1*s))
def smoke(loc,s=1,n=60): bb('fire',(loc[0]+3.6*s,loc[1]+1.2,loc[2]-4*s),30*s,40,e=.8)
def leaf_key(loc,big=1):
    kx,ky,z=loc; br=mat('brass',(.90,.55,.16),.22,1); bk=mat('blk',(.02,.02,.022),.4); S=big
    P=[box((.17,.10,.022),(0,.02,.011),wood('kb',(.10,.04,.02),.35),bev=.006),box((.15,.03,.006),(0,.02,.025),br,bev=.002)]
    P+=[cyl(.007,.034,(sx*.022,.03,.04),br,seg=32) for sx in (-1,1)]+[cyl(.012,.004,(sx*.022,.03,.058),br,seg=32) for sx in (-1,1)]+[cyl(.004,.05,(0,.03,.046),br,rot=(0,R(90),0),seg=24)]
    P+=[cyl(.009,.02,(.062*sx,.02,.036),br,seg=32) for sx in (-1,1)]+[cyl(.006,.022,(0,-.03,.036),br,seg=24)]
    lv=[box((.012,.135,.009),(0,-.002,.047),br,bev=.003),cyl(.021,.009,(0,-.066,.058),bk,seg=40,bev=.003),cyl(.006,.014,(0,-.066,.05),br,seg=20),cyl(.008,.012,(0,.055,.054),br,seg=24)]
    a=parent(lv,(0,.03,.046)); e=parent(P,(0,0,0)); a.parent=e; a.matrix_parent_inverse=Matrix.Identity(4); e.location=(kx,ky,z); e.scale=(S,)*3; return e,a
MO=[1,1,0,1,0,0,1,1,1,0,1,0,1,1,0,0]
def tapkey(a,n):
    v=0
    for g in range(n+1): t=MO[(g//3)%16]; v+=(t-v)*.65; a.rotation_euler=(R(3.2*v),0,0); a.keyframe_insert('rotation_euler',frame=g)
def pulses(path,n,cnt=40,r=.011,v=3,gap=1):
    P=[sphere(r,(0,0,-90),GLOW('pulse',(1,.30,.015),1.5),12) for _ in range(cnt)]
    for g in range(n+1):
        for i,o in enumerate(P):
            t=(i+(g%v)/v)/cnt; k=(g//v-i)%16; o.location=path(t); o.scale=(1,1,1) if MO[k] else (.001,)*3; o.keyframe_insert('location',frame=g); o.keyframe_insert('scale',frame=g)
def dress(m,cap=True,tash=True):
    ao=m.arm; ec=m.ec; J=m.J['neck_01'][0]
    c=torus(.072,.014,(0,J[1]-.004,J[2]+.012),mat('collar',(.86,.86,.84),.8),rot=(R(14),0,0)); c.scale=(1,1.06,1.5); m._bind(c,ao,'spine_03' if 'spine_03' in m.J else 'neck_01')
    if tash:
        for sx in (-1,1):
            t=sphere(.017,(sx*.0145,ec[1]-.026,ec[2]-.0655),mat('tash',(.05,.028,.016),.7),20); t.scale=(1.15,.5,.42); t.rotation_euler=(0,R(16*sx),0); m._bind(t,ao,'head')
def hut(loc=(0,0,0)):
    wd=wood('hutw',(.30,.075,.04),.8); tr=wood('hutt',(.72,.62,.48),.7); sn=mat('snow',(.62,.70,.80),.75,noise=.10,nscale=.6,bump=.4,bscale=1.4); X,Y,Z=loc
    P=[box((5,3.6,2.7),(0,0,1.35),wd)]
    for i in range(12): P.append(box((5.05,3.65,.018),(0,0,.12+i*.225),mat('gap',(.10,.02,.012),.9)))
    P.append(mesh('gable',[(-2.5,-1.8,2.7),(2.5,-1.8,2.7),(2.5,1.8,2.7),(-2.5,1.8,2.7),(-2.5,0,3.9),(2.5,0,3.9)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],wd))
    for s_ in (-1,1): P.append(box((5.7,2.45,.13),(0,s_*1.02,3.36),sn,rot=(R(-33.7*s_),0,0),bev=.05)); P.append(box((5.6,2.40,.06),(0,s_*1.04,3.26),tr,rot=(R(-33.7*s_),0,0)))
    for x in (-1.45,1.5): P+= [box((1.15,.06,1.15),(x,-1.82,1.6),GLOW('hw',(1,.55,.18),5.5)),box((.07,.1,1.2),(x,-1.86,1.6),tr),box((1.2,.1,.07),(x,-1.86,1.6),tr)]+[box((1.36,.12,.10),(x,-1.86,z),tr) for z in (1.0,2.2)]+[box((.10,.12,1.3),(x+dx,-1.86,1.6),tr) for dx in (-.63,.63)]
    P+=[box((.95,.08,2.0),(.02,-1.82,1.0),wood('door',(.09,.17,.15),.6)),box((.5,.03,.5),(.02,-1.87,1.55),GLOW('hw',(1,.55,.18),5.5)),box((.5,.5,1.3),(1.6,.5,4.0),wood('brick',(.24,.07,.045),.9)),box((.6,.6,.12),(1.6,.5,4.68),sn)]
    P.append(box((2.6,.10,.42),(0,-1.92,2.52),mat('sign',(.03,.04,.05),.5)))
    e=parent(P,(0,0,0)); e.location=loc; t=text3d('RICHMOND',(X,Y-1.99,Z+2.52),.30,GLOW('signt',(.92,.86,.70),.35),ext=.004,font='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
    for x in (-1.45,1.5): point((X+x,Y-2.7,Z+1.4),45,(1,.60,.25),.4)
    return e
def pole(x,y,h=6.4): pl=wood('pole',(.075,.045,.03),.9); cyl(.10,h,(x,y,h/2),pl); box((1.5,.10,.12),(x,y,h-.5),pl)
def snowground(m=1): return mat('snow',(.62,.70,.80),.75,noise=.10,nscale=.6,bump=.5,bscale=1.4)
def rails(y0=-20,y1=90,x0=0):
    for x in (-.72,.72): box((.08,y1-y0,.12),(x0+x,(y0+y1)/2,.10),STEEL())
    for i in range(int((y1-y0)/.72)): box((2.4,.24,.10),(x0,y0+i*.72,.03),mat('tie',(.07,.045,.03),.9))
def firs(n=60,xmin=6,xmax=30,ymin=6,ymax=75):
    for i in range(n):
        x=rnd.choice([-1,1])*rnd.uniform(xmin,xmax); y=rnd.uniform(ymin,ymax); h=rnd.uniform(3,6.5)
        for k in range(4): cyl(h*.26*(1-k*.22),h*.36,(x,y,h*(.24+k*.21)),mat('fir',(.018,.045,.045),.95),r2=.05,seg=12); cyl(h*.20*(1-k*.22),h*.10,(x,y,h*(.34+k*.21)),mat('firs',(.40,.50,.60),.9),r2=.03,seg=12)
def car(y0,x=0,broken=False):
    b=mat('car',(.16,.045,.035),.45); bk=mat('loco',(.022,.026,.034),.32,.5,bump=.05); P=[box((2.5,8.8,2.5),(x,y0,2.35),b,bev=.05),box((2.7,9.0,.2),(x,y0,3.7),bk,bev=.05),box((2.4,9.0,.16),(x,y0,3.86),snowground(),bev=.06)]
    for k in range(7):
        y=y0-3.5+k*1.17; P+=[box((2.54,.62,.72),(x,y,2.85),GLOW('win',(1,.62,.24),6 if not broken else 3.2))]
        for sx in (-1,1):
            P+=[box((.03,.70,.05),(x+sx*1.275,y,2.85+dz),mat('gold2',(.75,.48,.14),.3,1)) for dz in (-.38,.38)]
            if broken:
                for q in range(5): a=q*1.256+k; P.append(mesh('sh',[(x+sx*1.285,y+.31*math.cos(a),2.85+.36*math.sin(a)),(x+sx*1.285,y+.33*math.cos(a+.7),2.85+.37*math.sin(a+.7)),(x+sx*1.285,y+rnd.uniform(.03,.14)*math.cos(a+.35),2.85+rnd.uniform(.03,.16)*math.sin(a+.35))],[(0,1,2)],mat('shard',(.05,.10,.13),.08,spec=1)))
    for sx in (-1,1):
        P.append(box((.02,8.6,.05),(x+sx*1.262,y0,2.2),mat('gold2',(.75,.48,.14),.3,1)))
        for yy in (-3.2,-2.2,2.2,3.2): P+=[cyl(.42,.10,(x+sx*.95,y0+yy,.55),bk,rot=(0,R(90),0)),cyl(.14,.13,(x+sx*.96,y0+yy,.55),STEEL(),rot=(0,R(90),0))]
    return P
def folk(y0,x,seed=0):
    q_=random.Random(seed); P=[]; m=mat('sil',(.035,.02,.018),.9)
    for k in range(7):
        if q_.random()<.85:
            y=y0-3.5+k*1.17+q_.uniform(-.1,.1)
            for sx in (-1,1): h=sphere(.105,(x+sx*1.292,y,2.86),m,20); h.scale=(.10,1.35,1.25); b=sphere(.22,(x+sx*1.292,y,2.55),m,20); b.scale=(.05,1.35,.8); hat=q_.random()<.6; c=box((.02,.38 if hat else .24,.03),(x+sx*1.297,y,2.945 if hat else 2.96),m); d_=box((.02,.22,.10),(x+sx*1.297,y,3.0),m); P+=[d_] if hat else []; P+=[h,b,c]
    return P
def newcars(TR):
    y_=TR.location.y; TR.location.y=0; bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.parent==TR and o.data.materials and o.data.materials[0].name in('car','win'): bpy.data.objects.remove(o,do_unlink=True)
    for i in range(4):
        for o in car(15.5+i*9.6)+folk(15.5+i*9.6,0,i): o.parent=TR
    TR.location.y=y_
def strip_steam():   # old bead steam -> sprite
    for o in list(bpy.data.objects):
        if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name in('steam','smk'): bpy.data.objects.remove(o,do_unlink=True)
def seated():
    m=Human('man',loc=(0,.96,-.35),shirt=(.74,.79,.88),pants=(.05,.055,.075),vest=(.20,.045,.035),hair=(.045,.025,.015),skin=(.74,.46,.33),hat='cap',hatcol=(.035,.05,.11),uid='v'); dress(m); return m
def quiet_office():
    """office without its old pulses; returns the set's man"""
    office(); box((7,8,.1),(0,-1.5,3.45),wood('ceil',(.12,.10,.075),.8)); [box((.16,8,.2),(x,-1.5,3.33),wood('trim',(.20,.10,.045))) for x in (-1.9,0,1.9)]
    for o in list(bpy.data.objects):
        if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name=='pulse': bpy.data.objects.remove(o,do_unlink=True)
# patch the set's own man so he wears the cap, collar and moustache
_H0=Human
class Human(_H0):
    def __init__(s,*a,**k):
        if k.get('uid') in('v','c'): k['hat']='cap'; k['hatcol']=(.035,.05,.11)
        super().__init__(*a,**k)
        if k.get('uid') in('v','c'): dress(s)
        MEN.append(s)
MEN=[]
def wpos(m,b,tail=True):
    bpy.context.view_layer.update(); pb=m.arm.pose.bones[b]; return m.arm.matrix_world@(pb.tail if tail else pb.head)
def twist(m,sd,deg,f=None):
    a=m.J['hand_'+sd][0]-m.J['lowerarm_'+sd][0]; a=a/np.linalg.norm(a); q=Quaternion(Vector(a),R(deg)); b='lowerarm_'+sd; m.acc[b]=m.acc.get(b,Quaternion())@q; m.rot(b,(1,0,0),0)
def reach(m,sd,tgt,f=1,tip='index_03_'):
    """small numeric solve: put the fingertip on tgt using shoulder and elbow angles"""
    P=np.zeros(4); ub,lb='upperarm_'+sd,'lowerarm_'+sd; base={b:m.acc[b].copy() for b in (ub,lb)}
    def st(p):
        for b in (ub,lb): m.acc[b]=base[b].copy()
        for b,ax,d in ((ub,(1,0,0),p[0]),(ub,(0,0,1),p[1]),(lb,(1,0,0),p[2]),(lb,(0,0,1),p[3])): m.rot(b,ax,float(d))
        return np.array(wpos(m,tip+sd)-Vector(tgt))
    for ub_ in (0,):
        for b in (ub,lb):
            if m.arm.animation_data and m.arm.animation_data.action: pass
    for it in range(14):
        e=st(P); Jm=np.array([(st(P+4*np.eye(4)[i])-e)/4 for i in range(4)]).T; P=P-np.linalg.solve(Jm.T@Jm+2e-7*np.eye(4),Jm.T@e+2e-7*P); P=np.clip(P,-95,95)
    e=st(P); print('REACH',sd,np.round(e,3),np.round(P))
    return P
def hands(m,key,rest):
    if m.arm.animation_data: m.arm.animation_data_clear()
    for b in ('head','neck_01','spine_01','spine_02','thigh_l','thigh_r','calf_l','calf_r'): pass
    m.acc.clear(); m.relax()
    for sd in ('l','r'): m.rot('thigh_'+sd,(1,0,0),-86); m.rot('calf_'+sd,(1,0,0),86)
    m.rot('spine_01',(1,0,0),9); m.rot('spine_02',(1,0,0),10); m.rot('neck_01',(1,0,0),10); m.rot('head',(1,0,0),4)
    for sd,k in (('l',1),('r',-1)):
        m.rot('upperarm_'+sd,(1,0,0),-40); m.rot('lowerarm_'+sd,(1,0,0),-14); twist(m,sd,TW*k)
        for j in ('01','02'): m.rot(f'index_{j}_{sd}',(0,1,0),-9*k)
    reach(m,'r',key); reach(m,'l',rest,tip='middle_03_')
def swapkey():
    for o in list(bpy.data.objects):
        if o.type=='MESH' and abs(o.location.x+.17)<.05 and abs(o.location.y-.24)<.1 and o.location.z>.79 and not o.parent: bpy.data.objects.remove(o,do_unlink=True)
def press(m,n):
    b=m.acc.get('hand_r',Quaternion()).copy(); v=0
    for g in range(n+1): t=MO[(g//3)%16]; v+=(t-v)*.65; m.acc['hand_r']=b.copy(); m.rot('hand_r',(1,0,0),3.0*v,g); m.rot('head',(0,0,1),5*math.sin(g*.05),g); m.rot('spine_02',(1,0,0),(0 if WHICH=='s08' else 1.0)*math.sin(g*.13),g)
TW=float(os.environ.get('TW','75'))
n=NN; MBLUR=.45; PART='snow'; NEAR=9
if WHICH=='s01':
    harbour(); camera([(0,(-2.6,-8.6,3.6),(.6,16,4.2)),(1,(.1,-3.6,2.2),(1.6,16,5.2))],lens=27,n=n,fstop=4,focus=20.,shake=.015); PART='ember'
if WHICH=='s02':
    harbour(); camera([(0,(9.5,-3.5,.55),(2.2,16,3.2)),(1,(4.6,.5,.75),(1.6,16,4.4))],lens=30,n=n,fstop=4,focus=16.,shake=.03); PART='ember'
def station(shipd=24):
    new_scene((.03,.05,.08),.6); sky((.008,.05,.11),(.66,.25,.10),1.0)
    box((300,16,.4),(0,2,-.2),snowground(),bev=.15); box((300,200,.1),(0,108,-.6),mat('sea',(.006,.030,.060),.16,bump=.55,bscale=1.3,spec=1))
    hut((0,4,0)); rails2=[box((120,.08,.12),(0,y,.10),STEEL()) for y in (-1.9,-.5)]; [box((.24,2.4,.10),(-30+i*.72,-1.2,.03),mat('tie',(.07,.045,.03),.9)) for i in range(84)]
    ship((-4,shipd,-1.0),1.25); fire((-1.6,shipd-1.6,2.6),2.2,6500); smoke((-1.4,shipd+.4,5.),1.25,90)
    for i in range(40): x=-70+i*3.6; h=2+rnd.uniform(0,3.5); box((3,2,h),(x,92,h/2-.6),mat('far',(.03,.045,.06),.9))
    for x in (-9,8.5): pole(x,1.4)
    for dy in (0,): 
        for sx in (-.6,.6): pass
    for i in range(3): cyl(.34,.9,(3.4+.75*i,1.6-.1*i,.45),mat('barrel',(.36,.05,.03),.45),bev=.03)
    for i in range(3): box((.8,.8,.8),(-3.7-(i%2)*.85,1.7,.4+.8*(i//2)),wood('crate',(.26,.13,.055),.7),bev=.02,rot=(0,0,R(7*i)))
    bb('steam',(2.1,4.5,4.7),4.5,30)
    area((-8,-8,7),(0,3,1),800,4,(.45,.66,1)); area((6,14,8),(0,3,2),2600,4,(1,.36,.10))
if WHICH=='s03':
    station(); camera([(0,(4.6,-9.0,1.3),(.2,8,3.3)),(1,(7.6,-9.4,4.9),(-.8,12,3.7))],lens=25,n=n,fstop=5.6,focus=12.,shake=.01)
if WHICH=='s07':
    station(); m=Human('man',loc=(-1.05,-4.3,0),rotz=180-15,shirt=(.74,.79,.88),pants=(.05,.055,.075),vest=(.20,.045,.035),hair=(.045,.025,.015),skin=(.74,.46,.33),uid='c')
    for f in (0,): m.rot('spine_01',(1,0,0),9,f)
    m.walk(0,n+1,speed=1.75,period=17,amp=1.35)
    camera([(0,(-1.9,-7.6,1.0),(-.5,1.0,1.95)),(1,(-1.3,-5.2,1.3),(-.2,4,2.35))],lens=27,n=n,fstop=4,focus=4.2,shake=.035)
if WHICH in('s04','s11','s19'):
    PART='dust'; MBLUR=0; NEAR=3
    if WHICH=='s04':
        _seat=office.__code__; quiet_office()
        for o in [o for o in bpy.data.objects if o.name.startswith('v') and o.type=='ARMATURE']: 
            for c in list(o.children): bpy.data.objects.remove(c,do_unlink=True)
            bpy.data.objects.remove(o,do_unlink=True)
        MEN.clear(); m=Human('man',loc=(.42,.80,0),rotz=-32,shirt=(.74,.79,.88),pants=(.05,.055,.075),vest=(.20,.045,.035),hair=(.045,.025,.015),skin=(.74,.46,.33),uid='c')
        q=Human('man',loc=(-.50,-.42,0),rotz=150,shirt=(.045,.065,.13),pants=(.04,.05,.09),hair=(.02,.015,.01),skin=(.66,.40,.28),hat='cap',hatcol=(.03,.04,.08),uid='sa')
        m.rot('spine_02',(1,0,0),4,0); m.key('head',[(0,(0,0,1),8),(20,(0,0,1),8),(38,(0,0,1),58)]); m.key('spine_02',[(0,(0,0,1),0),(24,(0,0,1),0),(44,(0,0,1),20)])
        m.rot('upperarm_r',(1,0,0),-22,0); m.rot('lowerarm_r',(1,0,0),-52,0); m.rot('lowerarm_l',(1,0,0),-18,0)
        q.key('upperarm_r',[(0,(1,0,0),-30),(14,(1,0,0),-88)]); q.key('lowerarm_r',[(0,(1,0,0),-50),(14,(1,0,0),-6)]); q.rot('spine_01',(1,0,0),6,0)
        camera([(0,(.62,-2.35,1.60),(-.08,.7,1.50)),(1,(.34,-1.95,1.62),(.06,.7,1.53))],lens=25,n=n,fstop=2.8,focus=3.1,shake=.012)
    if WHICH=='s11':
        quiet_office(); swapkey(); e,a=leaf_key((-.17,.27,.79)); tapkey(a,n); hands(MEN[-1],(-.17,.205,.862),(.13,.22,.812)); press(MEN[-1],n); kx,ky=-.17,.24; pulses(lambda t:(kx+(1.05-kx)*t,.28+1.15*t,.86+.62*t*t+.03*math.sin(t*6)),n,r=.008)
        m=MEN[-1]
        camera([(0,(.95,-1.05,1.22),(-.02,.72,1.24)),(1,(.40,-.72,1.27),(-.03,.74,1.29))],lens=30,n=n,fstop=2.4,focus=1.75,shake=.006)
    if WHICH=='s19':
        quiet_office()
        for o in [o for o in bpy.data.objects if o.type=='ARMATURE']:
            for c in list(o.children): bpy.data.objects.remove(c,do_unlink=True)
            bpy.data.objects.remove(o,do_unlink=True)
        MEN.clear(); wd=wood('chair',(.16,.07,.03),.5); box((.46,.44,.05),(0,.98,.46),wd,bev=.02)
        for x in (-.2,.2): box((.045,.045,.95),(x,1.18,.50),wd); box((.045,.045,.46),(x,.80,.23),wd)
        for z in (.72,.86,.97): box((.42,.03,.07),(0,1.18,z),wd,bev=.01)
        camera([(0,(.10,-.55,1.14),(-.13,.55,.95)),(1,(.32,-1.75,1.36),(-.08,.7,1.08))],lens=28,n=n,fstop=2.8,focus=1.4,shake=.004)
if WHICH in('s05','s06','s16'):
    train(); strip_steam()
    TR=max((o for o in bpy.data.objects if o.type=='EMPTY'),key=lambda o:len(o.children)); newcars(TR)
    if WHICH=='s16':
        TR.animation_data_clear(); TR.location=(0,1.4,0)
        for o in list(bpy.data.objects):
            if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name=='pulse': bpy.data.objects.remove(o,do_unlink=True)
        camera([(0,(-3.6,-6.4,2.3),(0,3.5,2.3)),(1,(-1.7,-4.6,1.6),(.1,3.5,2.4))],lens=27,n=n,fstop=4,focus=8,shake=.01); bb('steam',(0,4.55,4.2),6,20,par=None); bb('steam',(-1.3,2.6,.2),3,60,flip=True)
    else:
        s1=bb('steam',(0,3.2,3.9),7.5,10,par=TR,speed=2); s2=bb('steam',(-.4,7.5,4.4),10,50,par=TR,speed=2); s3=bb('steam',(-1.5,2.4,.1),2.6,70,par=TR,speed=2); s4=bb('steam',(1.5,2.6,.1),2.6,30,flip=True,par=TR,speed=2)
        if WHICH=='s05':
            for g in range(n+1): TR.location.y=16-17.5*g/n; TR.keyframe_insert('location',index=1,frame=g)
            camera([(0,(-2.5,-5.6,.75),(.75,3.5,3.0)),(1,(-2.2,-5.0,1.05),(.15,3.0,2.5))],lens=25,n=n,fstop=4,focus=8.,shake=.045)
        else:
            MBLUR=.10
            for g in range(n+1): TR.location.y=-11-13*g/n; TR.keyframe_insert('location',index=1,frame=g)
            camera([(0,(-5.4,-1.2,1.9),(0,5.5,2.7)),(1,(-4.6,-.2,2.1),(0,5.0,2.75))],lens=27,n=n,fstop=2.8,focus=6.,shake=.03)
            
if WHICH=='s08':
    PART='dust'; NEAR=.8; MBLUR=0
    quiet_office(); 
    swapkey()
    e,a=leaf_key((-.17,.27,.79)); tapkey(a,n); hands(MEN[-1],(-.166,.191,.8605),(.46,.42,.83)); press(MEN[-1],n); s_=bpy.context.scene; s_.frame_set(30); print('TIP',wpos(MEN[-1],'index_03_r'),'HEAD',wpos(MEN[-1],'hand_r')); pulses(lambda t:(-.17+.02*math.sin(t*9)+.55*t*t,.33+.9*t,.81+.02*math.sin(t*7)+.25*t*t),n,cnt=46,r=.0052)
    m=MEN[-1]
    point((-.44,.10,1.00),.45,(1,.62,.28),.05)
    camera([(0,(-.36,-.06,.945),(-.165,.235,.840)),(1,(-.27,-.035,.905),(-.165,.225,.846))],lens=34,n=n,fstop=5.6,focus=.33,shake=.0012)
if WHICH=='s09':
    train(); strip_steam()
    for o in list(bpy.data.objects):
        if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name=='pulse': bpy.data.objects.remove(o,do_unlink=True)
    TR=max((o for o in bpy.data.objects if o.type=='EMPTY'),key=lambda o:len(o.children)); newcars(TR); TR.animation_data_clear(); TR.location=(0,300,0)
    def pth(t): y=-3.4+t*44; u=((y+3.4)/8)%1; return (2.35,y,6.0-1.0*4*u*(1-u)*.55)
    pulses(pth,n,cnt=130,r=.075,v=1)
    [box((2.4,.24,.10),(0,36+i*.72,.03),mat('tie',(.07,.045,.03),.9)) for i in range(70)]; camera([(0,(1.2,-3.5,7.0),(2.4,9,5.4)),(1,(1.3,15.5,6.5),(2.5,30,5.1))],lens=24,n=n,fstop=5.6,focus=9,shake=.03); MBLUR=.6
if WHICH=='s10':
    new_scene((.03,.05,.08),.6); sky((.008,.05,.11),(.50,.22,.14),.9); box((160,200,.2),(0,60,-.1),snowground()); rails(-14,110); firs(46,6.5,30,4,80)
    for i in range(4):
        y=4+i*11; x=2.3; cyl(.09,5.6,(x,y,2.8),mat('sig',(.70,.70,.66),.6)); cyl(.13,.25,(x,y,5.7),mat('red',(.42,.03,.02),.4),r2=.02); box((.22,.2,.34),(x,y-.02,4.75),mat('loco',(.022,.026,.034),.32,.5,bump=.05))
        A=parent([box((1.5,.05,.26),(x-.78,y-.10,5.05),mat('arm',(.75,.035,.02),.4),bev=.01),box((.16,.055,.265),(x-1.25,y-.102,5.05),mat('white',(.85,.84,.80),.5))],(x,y-.1,5.05))
        f0=8+i*13
        anim(A,'rotation_euler',[(0,(0,R(-48),0)),(f0,(0,R(-48),0)),(f0+5,(0,R(4),0)),(f0+8,(0,0,0)),(max(n,f0+9),(0,0,0))])
        g_=sphere(.10,(x,y-.14,4.75),GLOW('grn',(.03,.9,.35),5),16); r_=sphere(.125,(x,y-.15,4.75),GLOW('redl',(1,.03,.015),14),16); pl=point((x-.2,y-.8,4.6),0,(1,.06,.03),.12)
        for g in range(n+1):
            on=g>=f0+4; g_.scale=(.001,)*3 if on else (1,)*3; r_.scale=(1,)*3 if on else (.001,)*3; g_.keyframe_insert('scale',frame=g); r_.keyframe_insert('scale',frame=g); pl.data.energy=170 if on else 0; pl.data.keyframe_insert('energy',frame=g)
        box((1.6,1.6,1.7),(5.6,y+3,.85),wood('hutw',(.30,.075,.04),.8)); box((1.9,1.9,.14),(5.6,y+3,1.76),snowground(),bev=.05); box((.5,.04,.5),(5.3,y+2.18,1.0),GLOW('hw',(1,.55,.18),5.5)); point((5.2,y+1.6,1.),14,(1,.6,.25),.2)
    area((-7,-5,7),(0,8,2),1500,4,(.45,.66,1)); area((9,24,7),(0,10,3),3200,5,(1,.42,.16))
    camera([(0,(-.7,-6.5,1.5),(1.2,6,4.1)),(1,(-.5,4.5,2.6),(1.2,18,4.3))],lens=25,n=n,fstop=5.6,focus=10,shake=.012)
if WHICH=='s12':
    PART='dust'; NEAR=1; MBLUR=0
    new_scene((.03,.05,.08),.5); wl=wood('wall',(.13,.22,.21),.7); box((6,.1,6),(0,.2,0),wl); br=mat('brass',(.90,.55,.16),.22,1); bk=mat('blk',(.02,.02,.022),.4)
    cyl(.50,.12,(0,.10,0),wood('trim',(.20,.10,.045)),rot=(R(90),0,0),bev=.03,seg=96); cyl(.435,.10,(0,.075,0),br,rot=(R(90),0,0),seg=96); cyl(.41,.105,(0,.07,0),mat('face',(.85,.80,.68),.5),rot=(R(90),0,0),seg=96)
    F='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
    for i in range(60): a=R(6*i); q=i%5==0; box((.012 if q else .005,.006,.05 if q else .025),(math.sin(a)*.375,.014,math.cos(a)*.375),bk,rot=(0,a,0))
    for i,s_ in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')): a=R(30*i); text3d(s_,(math.sin(a)*.295,.012,math.cos(a)*.295),.07,bk,rot=(R(90),0,0),ext=.001,font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
    def hand(l,w,ang,y): 
        o=mesh('hnd',[(-w,0,-.05),(w,0,-.05),(w*.35,0,l),(-w*.35,0,l),(-w,-.006,-.05),(w,-.006,-.05),(w*.35,-.006,l),(-w*.35,-.006,l)],_CF,bk,loc=(0,y,0)); o.rotation_euler=(0,R(ang),0); return o
    hand(.20,.016,272.5,.006); mh=hand(.32,.011,24,-.002); sh=hand(.34,.004,0,-.010); sh.data.materials.clear(); sh.data.materials.append(mat('red',(.42,.03,.02),.4)); cyl(.02,.03,(0,-.005,0),br,rot=(R(90),0,0),seg=32)
    for g in range(n+1):
        k=min(1,max(0,(g-2)/20)); st=math.floor(k*5); fr_=k*5-st; v=st+min(1,fr_*4) if k<1 else 5; sh.rotation_euler=(0,R(330+6*v),0); sh.keyframe_insert('rotation_euler',frame=g); mh.rotation_euler=(0,R(29.4+.6*v/5),0); mh.keyframe_insert('rotation_euler',frame=g)
    L=area((1.1,-1.0,.9),(0,0,0),26,.5,(1,.42,.12)); area((-1.2,-1.3,.6),(0,0,0),9,.8,(.45,.68,1)); LIT.append((L,26))
    camera([(0,(.34,-1.30,-.30),(.02,0,.02)),(1,(.10,-.88,-.06),(.01,0,.06))],lens=30,n=n,fstop=4,focus=1.1,shake=.004)
if WHICH=='s13':
    PART='ember'
    new_scene((.03,.05,.08),.6); sky((.008,.045,.10),(.58,.21,.09),.9); box((400,300,.1),(0,150,-.6),mat('sea',(.006,.030,.060),.16,bump=.55,bscale=.7,spec=1)); box((400,30,.4),(0,-8,-.2),snowground(),bev=.15)
    for i in range(46):
        x=-40+i*1.9+rnd.uniform(-.4,.4); y=rnd.uniform(-6,4.5); h=rnd.uniform(1.2,2.4); w=rnd.uniform(1.3,2.0); box((w,1.6,h),(x,y,h/2),wood('hs%d'%(i%4),[(.20,.07,.05),(.12,.13,.14),(.25,.17,.10),(.08,.12,.13)][i%4],.8)); 
        for s_ in (-1,1): box((w+.2,1.1,.10),(x,y+s_*.42,h+.27),snowground(),rot=(R(-32*s_),0,0))
        box((.3,.05,.35),(x+.2,y-.82,h*.55),GLOW('hw',(1,.55,.18),5.5))
    for i in range(60): x=-95+i*3.3; h=2+rnd.uniform(0,4); box((3,2,h),(x,120,h/2-.6),mat('far',(.03,.045,.06),.9))
    ship((-1,40,-.6),.8); bb('fire',(1.4,38.5,1.2),12,30)
    B=bb('boom',(0,38,-.8),70,-10,n=72,e=1.25); L=point((0,33,9),0,(1,.50,.18),4)
    for g in range(n+1):
        k=g-10; L.data.energy=0 if k<0 else 260000*min(1,k/3)*math.exp(-max(0,k-10)/14); L.data.keyframe_insert('energy',frame=g)
    TRK.append((0,38,8)); area((-20,-18,16),(0,0,1),4000,8,(.45,.66,1))
    camera([(0,(-3,-19,7.2),(0,30,8.5)),(1,(-2.6,-21.5,8.2),(0,30,12))],lens=22,n=n,fstop=8,focus=40,shake=.02); MBLUR=.4
if WHICH=='s14':
    PART='ember'; NEAR=1.4; MBLUR=0
    new_scene((.03,.05,.08),.5); sky((.012,.05,.09),(.30,.13,.08),.7); sn=mat('ash',(.60,.64,.70),.85,noise=.35,nscale=9,bump=.45,bscale=22)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120,y_subdivisions=120,size=3); g_=bpy.context.object; g_.data.materials.append(sn)
    for v in g_.data.vertices: x,y=v.co.x,v.co.y; v.co.z=.030*math.sin(x*7+1)*math.cos(y*6)+.012*math.sin(x*23+y*17)+.35*max(0,y-.5)**2 -.03*math.exp(-(x*x+y*y)/.012)
    for p in g_.data.polygons: p.use_smooth=True
    au=mat('silver',(.62,.60,.56),.25,1,bump=.15,bscale=60); bk=mat('blk',(.02,.02,.022),.4)
    P=[cyl(.075,.022,(0,0,0),au,seg=96,bev=.006),torus(.071,.006,(0,0,.012),au),cyl(.065,.006,(0,0,.0105),mat('dial',(.78,.72,.60),.6,noise=.45,nscale=40,col2=(.32,.24,.17)),seg=96),cyl(.009,.02,(0,.086,0),au,rot=(R(90),0,0),seg=24),torus(.017,.0035,(0,.107,0),au),cyl(.004,.004,(0,0,.015),bk,seg=20)]
    for i in range(12): a=R(30*i); P.append(box((.0035,.012,.001),(math.sin(a)*.054,math.cos(a)*.054,.0142),bk,rot=(0,0,-a)))
    for i in range(60): a=R(6*i); P.append(box((.001,.004,.001),(math.sin(a)*.060,math.cos(a)*.060,.0142),bk,rot=(0,0,-a)))
    for i in range(9): P.append(torus(.0085,.0022,(.012*math.sin(i*.9),.126+i*.0135,-.002),au,rot=(R(70 if i%2 else 0),0,0)))
    e=parent(P,(0,0,0)); e.location=(0,0,.022); e.rotation_euler=(R(20),R(-9),R(24))
    for i in range(26):
        x,y=rnd.uniform(-.75,.75),rnd.uniform(-.1,1.1)
        if x*x+y*y>.045: box((rnd.uniform(.03,.22),rnd.uniform(.015,.05),rnd.uniform(.01,.03)),(x,y,.03+.3*max(0,y-.5)**2),wood('char',(.05,.03,.022),.9),rot=(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.uniform(0,3)),bev=.003)
    for x,y,h in ((-.30,.62,.42),(.40,.78,.46)): bb('fire',(x,y,.05),h,rnd.integers(0,99)); L=point((x,y-.1,.2),2.2,(1,.42,.12),.05); LIT.append((L,2.2))
    area((-.8,-.5,.9),(0,0,0),11,.5,(.5,.70,1)); area((.7,.6,.5),(0,0,.02),13,.3,(1,.45,.15))
    camera([(0,(.12,-.62,.34),(0,.12,.05)),(1,(-.03,-.38,.21),(0,.06,.045))],lens=30,n=n,fstop=5.6,focus=.52,shake=.002)
if WHICH=='s15':
    new_scene((.03,.05,.08),.6); sky((.012,.055,.11),(.42,.22,.15),.9); box((160,200,.2),(0,60,-.1),snowground()); rails(-20,60); firs(40,9,34,2,60)
    for i in range(4): car(-6+i*9.4,broken=True); folk(-6+i*9.4,0,i)
    for i in range(70): x=-1.5-abs(rnd.normal(0,.5)); y=rnd.uniform(-8,12); mesh('gl',[(0,0,0),(rnd.uniform(.04,.14),0,.02),(.03,rnd.uniform(.04,.14),.03)],[(0,1,2)],mat('glsh',(.45,.62,.70),.05,spec=1),loc=(x,y,.02))
    for y in (-3,2,7): point((-2.0,y,2.7),60,(1,.6,.25),.3)
    area((-8,-3,6),(0,3,2),900,3,(.45,.66,1)); area((-4,22,6),(0,4,2.5),2000,4,(1,.45,.18));
    camera([(0,(-3.5,-7.5,1.5),(-.4,3,2.5)),(1,(-3.0,-2.6,2.1),(-.6,6,2.6))],lens=25,n=n,fstop=2.8,focus=5.5,shake=.012)
if WHICH=='s17':
    train(); strip_steam(); TR=max((o for o in bpy.data.objects if o.type=='EMPTY'),key=lambda o:len(o.children)); newcars(TR); NEAR=16
    for g in range(n+1): TR.location.y=26-24*g/n; TR.keyframe_insert('location',index=1,frame=g)
    for k in range(3): bb('steam',(0-.6*k,3.2+2.6*k,3.9+.6*k),8+1.5*k,10+27*k,flip=k%2,par=TR,speed=2)
    camera([(0,(-6.5,-9.0,8.8),(.6,16,2.0)),(1,(-3.6,-6.5,2.3),(.3,6,2.9))],lens=24,n=n,fstop=5.6,focus=14,shake=.02)
if WHICH=='s18':
    PART='dust'; NEAR=1.2; MBLUR=0; FOG.update(d=0)
    new_scene((.010,.014,.022),.5); box((14,14,.1),(0,0,-1.05),mat('mfl',(.05,.035,.03),.18)); box((14,.2,7),(0,5,2),mat('mw',(.045,.085,.10),.8))
    box((.78,.62,.9),(0,0,-.55),mat('pl',(.055,.05,.05),.35),bev=.01); bpy.ops.mesh.primitive_grid_add(x_subdivisions=60,y_subdivisions=60,size=1); q=bpy.context.object; q.scale=(.62,.46,1); q.location=(0,0,-.075); q.data.materials.append(mat('velvet',(.10,.010,.018),.95,bump=.25,bscale=90))
    for v in q.data.vertices: r=max(abs(v.co.x),abs(v.co.y))*2; v.co.z=.055*(1-r**6)+.004*math.sin(v.co.x*30)*math.cos(v.co.y*26)
    for p in q.data.polygons: p.use_smooth=True
    e,a=leaf_key((0,-.01,-.022),1.75); e.rotation_euler=(0,0,R(-26)); br=mat('brass',(.90,.55,.16),.22,1)
    box((.24,.012,.075),(0,-.262,-.035),br,rot=(R(-28),0,0),bev=.004); F='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; text3d('HALIFAX 1917',(0,-.2715,-.034),.026,mat('blk',(.02,.02,.022),.4),rot=(R(62),0,0),ext=.0012,font='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
    for sx in (-1,1):
        for sy in (-1,1): box((.012,.012,.62),(sx*.375,sy*.295,.20),br)
        box((.012,.60,.012),(sx*.375,0,.51),br); box((.76,.012,.012),(0,sx*.295,.51),br)
    for i in range(9): x=-3.6+i*.9; 0 and sphere(.035,(x,4.2+.3*math.sin(i*2),(.25+.38*(i%3))),GLOW('bok',(1,.55,.2),16),12); box((.5,.05,.7),(x,4.85,.55),mat('fr%d'%(i%3),[(.30,.20,.09),(.10,.18,.20),(.32,.12,.06)][i%3],.6))
    [area((x,3.6,2.4),(x,5,.4),26,.3,(1,.62,.32)) for x in (-2.7,-.9,.9,2.7)]; area((.05,-1.0,.5),(0,-.27,-.03),3,.3,(1,.8,.6))
    area((.25,-.15,1.5),(0,0,0),44,.18,(1,.82,.60)); area((-1.2,.6,.5),(0,0,0),12,.5,(.35,.62,1)); area((1.3,.7,.4),(0,0,0),12,.4,(1,.42,.12)); TRK.append((.25,-.1,1.5))
    camera([(0,(-.72,-1.02,.26),(0,0,.09)),(1,(.30,-.74,.17),(0,-.01,.085))],lens=30,n=n,fstop=5.6,focus=.95,shake=.002)
# ---- shared: fog, billboards, flicker, camera log, render
for n_ in ('pulse',):
    if n_ in MATS:
        q=next(x for x in MATS[n_].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Specular IOR Level'].default_value=0
if PART!='dust' and FOG['d'] and WHICH!='s14':
    for m_ in bpy.data.materials:
        if m_.name.startswith('bb') or not m_.use_nodes: continue
        nt=m_.node_tree; n_=nt.nodes; l=nt.links; ou=next((x for x in n_ if x.type=='OUTPUT_MATERIAL'),None)
        if not ou or not ou.inputs[0].links: continue
        s0=ou.inputs[0].links[0].from_socket; cd=n_.new('ShaderNodeCameraData'); ge=n_.new('ShaderNodeNewGeometry'); sp=n_.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Position'],sp.inputs[0])
        def M(op,a,b=None):
            q=n_.new('ShaderNodeMath'); q.operation=op
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: l.new(v,q.inputs[i])
            return q.outputs[0]
        hh=M('EXPONENT',M('MULTIPLY',M('MAXIMUM',sp.outputs[2],0),-FOG['k'])); f=M('SUBTRACT',1,M('EXPONENT',M('MULTIPLY',M('MULTIPLY',cd.outputs['View Distance'],-FOG['d']),hh)))
        lp=n_.new('ShaderNodeLightPath'); f=M('MULTIPLY',f,lp.outputs['Is Camera Ray']); em=n_.new('ShaderNodeEmission'); em.inputs[0].default_value=(*FOG['col'],1); em.inputs[1].default_value=.85; mx=n_.new('ShaderNodeMixShader'); l.new(f,mx.inputs[0]); l.new(s0,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],ou.inputs[0])
for o in bpy.data.objects:
    if o.type=='MESH' and o.dimensions.y>60 and o.dimensions.x<.2: o.visible_shadow=False
setup_render(W,H,SPP); s=bpy.context.scene; s.cycles.transparent_max_bounces=12; cam=s.camera
s.render.use_motion_blur=MBLUR>0; s.render.motion_blur_shutter=MBLUR or .3
from bpy_extras.object_utils import world_to_camera_view as w2c
LOG=[]
for g in range(n+1):
    s.frame_set(g); M_=cam.matrix_world.inverted(); LOG.append(dict(m=[list(r) for r in M_],lens=cam.data.lens,l=[list(w2c(s,cam,Vector(p))) for p in TRK]))
os.makedirs(OUT,exist_ok=True); json.dump(dict(part=PART,near=NEAR,log=LOG),open(f'{OUT}/{WHICH}.json','w'))
import time; t0=time.time(); c=0
for g in (FR or range(n)):
    f=f'{OUT}/{WHICH}_{g:03d}.jpg'
    if os.path.exists(f): continue
    for L,p in LIT: L.data.energy=p*(1+.22*math.sin(g*.9+p)+.12*math.sin(g*2.1))
    for o,im,k,off,sp,N_ in BB:
        i=int(off+g*sp)
        if k=='boom': o.hide_render=i<0; i=min(max(i,0),N_-1)
        else: i=min(i,199 if k=='fire' else 259)
        im.filepath=f'{SPR}{k}_{i:03d}.png'; im.reload()
        if o.animation_data is None: d=cam.matrix_world.translation-o.matrix_world.translation; o.rotation_euler=(0,0,math.atan2(d.x,-d.y))
    s.frame_set(g); s.render.filepath=f; bpy.ops.render.render(write_still=True); c+=1
print('DONE',WHICH,c,round((time.time()-t0)/max(1,c),1))
