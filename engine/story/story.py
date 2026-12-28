import sys
from kit import *
W,H,SPP,OUT,WHICH=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]
FR=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
N=dict(harbour=66,train=66,office=84)
FLK=[]
rnd=np.random.default_rng(4)
def wood(n,c,r=.55): return mat(n,c,r,noise=.55,nscale=3,bump=.05,bscale=30)
def fire(loc,s=1,p=400):
    for i in range(26):
        a=rnd.uniform(0,6.28); q=rnd.uniform(0,1); z=q*2.6*s; r=(1-q)*.75*s
        o=sphere((.42*(1-q)+.10)*s,(loc[0]+math.cos(a)*r,loc[1]+math.sin(a)*r*.6,loc[2]+z),GLOW('fl%d'%(i%3),[(1,.10,.008),(1,.25,.02),(1,.48,.08)][i%3],[.9,1.15,1.5][i%3]),16); o.scale=(1,1,1.7); FLK.append(o)
    point((loc[0],loc[1]-1.5*s,loc[2]+1.5*s),p,(1,.42,.12),.6*s)
def smoke(loc,s=1,n=60):
    m=mat('smk',(.035,.03,.035),1,noise=.5,nscale=.8,bump=.6,bscale=3)
    for i in range(n):
        q=i/n; o=sphere((.5+2.6*q)*s,(loc[0]+q*q*9*s+rnd.normal(0,.6*s*(.3+q)),loc[1]+rnd.normal(0,.5*s),loc[2]+q*13*s+rnd.normal(0,.3*s)),m,20); o.scale=(1,1,.85)
def ship(loc,s=1):
    hull=mesh('hull',[(-9,-1.3,0),(8,-1.3,0),(10.5,0,0),(8,1.3,0),(-9,1.3,0),(-9.4,-1.6,2.6),(8.6,-1.6,2.6),(12,0,3.1),(8.6,1.6,2.6),(-9.4,1.6,2.6)],[(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(5,6,7,8,9)],mat('hull',(.03,.035,.045),.6))
    P=[hull,box((4.6,2.4,1.6),(-1,0,3.3),mat('sup',(.36,.33,.30),.7)),box((2.4,2.2,.9),(-1,0,4.5),mat('sup',(.36,.33,.30),.7)),cyl(.55,3.2,(-2.2,0,5.9),mat('fun',(.10,.06,.05),.6)),cyl(.09,6,(5.5,0,5.4),mat('fun',(.10,.06,.05),.6)),cyl(.09,6,(-7,0,5.4),mat('fun',(.10,.06,.05),.6))]
    for i in range(7): P.append(sphere(.16,(-2.8+i*.6,-1.25,3.5),GLOW('port',(1,.7,.3),6),12))
    e=parent(P,(0,0,0)); e.scale=(s,s,s); e.location=loc
def sky(top,hor,e=1.0):
    w=bpy.context.scene.world; n=w.node_tree.nodes; l=w.node_tree.links; bg=n.get('Background') or next(x for x in n if x.type=='BACKGROUND')
    tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); cr=n.new('ShaderNodeValToRGB'); q=cr.color_ramp.elements
    q[0].position=.49; q[0].color=(*hor,1); q[1].position=.78; cr.color_ramp.interpolation='EASE'; q[1].color=(*top,1); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; l.new(sp.outputs['Z'],mr.inputs[0]); l.new(mr.outputs[0],cr.inputs[0]); l.new(cr.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=e
def office():
    new_scene((.03,.06,.09),.6); sky((.012,.07,.12),(.42,.20,.10),.9)
    wl=wood('wall',(.13,.22,.21),.7); tr=wood('trim',(.20,.10,.045)); dk=wood('desk',(.26,.115,.045),.38)
    box((7,6,.1),(0,-.6,-.05),wood('floor',(.14,.075,.04),.45))
    # back wall with window opening
    box((1.6,.14,3.4),(-1.95,1.5,1.7),wl); box((1.6,.14,3.4),(1.95,1.5,1.7),wl); box((2.4,.14,.95),(0,1.5,.47),wl); box((2.4,.14,.75),(0,1.5,3.1),wl)
    for x in (-1.18,0,1.18): box((.07,.18,1.85),(x,1.44,1.85),tr)
    for z in (.95,1.85,2.72): box((2.45,.18,.075),(0,1.44,z),tr)
    box((2.7,.34,.06),(0,1.32,.93),tr)
    box((.14,6,3.4),(-2.6,-.8,1.7),wl); box((7,.05,.16),(0,1.40,.08),tr)
    # harbour
    box((200,140,.1),(0,76,-2.0),mat('sea',(.012,.045,.065),.18,bump=.5,bscale=1.1,spec=1))
    ship((-10.5,24,-1.9),.62); fire((-9.6,23.5,.1),1.0,2600); smoke((-9.5,24.2,1.8),.62,70)
    for i in range(22): 
        hx=-34+i*3.2; hh=2.2+rnd.uniform(0,2.2); box((2.7,2,hh),(hx,58,-2+hh/2),mat('far',(.03,.045,.06),.9))
    # desk
    box((1.9,.75,.06),(0,.30,.76),dk,bev=.012)
    for x in (-.85,.85): box((.10,.6,.74),(x,.30,.37),dk,bev=.01)
    # telegraph key + sounder + papers + lamp
    br=mat('brass',(.90,.55,.16),.22,1); bk=mat('blk',(.02,.02,.022),.4)
    kx,ky=-.17,.24
    box((.17,.10,.022),(kx,ky+.02,.80),wood('kb',(.10,.04,.02),.35),bev=.006); lv=box((.13,.013,.012),(kx,ky,.835),br,bev=.003); lv.rotation_euler=(0,0,R(90)); cyl(.021,.012,(kx,ky-.065,.848),bk,seg=32); cyl(.011,.03,(kx+.03,ky+.03,.825),br); cyl(.011,.03,(kx-.03,ky+.03,.825),br)
    box((.16,.10,.03),(.36,.36,.805),wood('kb',(.10,.04,.02),.35),bev=.006); cyl(.024,.07,(.33,.36,.85),mat('coil',(.35,.03,.02),.5)); cyl(.024,.07,(.39,.36,.85),mat('coil',(.35,.03,.02),.5)); box((.12,.02,.012),(.36,.36,.895),br)
    pp=mat('pap',(.80,.72,.56),.9)
    for i,(x,y,a) in enumerate(((.24,.10,12),(.27,.13,-7),(-.52,.20,20))): box((.20,.27,.003),(x,y,.794+.003*i),pp,rot=(0,0,R(a)))
    cyl(.075,.02,(-.62,.42,.80),br); cyl(.012,.34,(-.62,.42,.97),br); sh=cyl(.15,.10,(-.62,.36,1.17),mat('shade',(.02,.16,.09),.25),r2=.06); sphere(.045,(-.62,.36,1.12),GLOW('bulb',(1,.66,.28),40),16)
    point((-.62,.30,1.06),26,(1,.62,.28),.06)
    # wall clock 9:04
    cyl(.20,.05,(-1.75,1.40,2.35),tr,rot=(R(90),0,0)); cyl(.172,.055,(-1.75,1.395,2.35),mat('face',(.85,.80,.68),.5),rot=(R(90),0,0))
    for ang,ln,w in ((-272,.09,.016),(-24,.135,.011)): h=box((w,.01,ln),(-1.75+math.sin(R(-ang))*ln/2*(-1 if 0 else 1),1.36,2.35+math.cos(R(ang))*ln/2),bk,rot=(0,R(-ang),0))
    # wire: amber pulses running from the key to the window
    PU=[]
    for i in range(0):
        t=i/25; x=kx+(1.02-kx)*t; y=.16+1.20*t; z=.83+.55*math.sin(t*1.45)*t+.04*math.sin(t*6)
        on=(i%5) not in (0,); s_=.016 if i%5==1 else .010
        if on: sphere(s_,(x,y,z),GLOW('pulse',(1,.30,.015),1.5),12)
    m=Human('man',loc=(0,.96,-.35),rotz=0,shirt=(.74,.79,.88),pants=(.05,.055,.075),vest=(.20,.045,.035),hair=(.045,.025,.015),skin=(.74,.46,.33),uid='v')
    f=1
    for sd,s_ in (('l',1),('r',-1)):
        m.rot('thigh_'+sd,(1,0,0),-86,f); m.rot('calf_'+sd,(1,0,0),86,f)
    m.rot('spine_01',(1,0,0),7,f); m.rot('spine_02',(1,0,0),9,f)
    m.rot('upperarm_r',(1,0,0),-46,f); m.rot('lowerarm_r',(1,0,0),-14,f)
    m.rot('upperarm_l',(1,0,0),-44,f); m.rot('lowerarm_l',(1,0,0),-16,f)
    m.rot('neck_01',(1,0,0),6,f); m.rot('head',(0,0,1),-24,f)
    area((-1.6,-1.7,2.3),(0,.7,1.2),70,1.2,(1,.80,.60)); area((1.9,.9,2.2),(0,.9,1.2),120,.7,(1,.40,.12)); area((0,3.2,2.6),(0,.4,1.1),240,1.6,(.42,.68,1.0))
    camera([(0,(.60,-1.30,1.18),(-.10,.70,1.13)),(1,(.42,-.92,1.14),(-.12,.70,1.12))],lens=30,n=N['office'],fstop=4,focus=2.0,shake=.004)
    MO=[1,1,0,1,0,0,1,1,1,0,1,0,1,1,0,0]
    P=[sphere(.011,(0,0,0),GLOW('pulse',(1,.30,.015),1.5),12) for _ in range(40)]
    for g in range(0,N['office']+1):
        tap=MO[(g//3)%16]; m.rot('hand_r',(1,0,0),9*tap,g); m.rot('lowerarm_r',(1,0,0),-14+2.5*tap,g); m.rot('head',(0,0,1),-24+20*ease((g-46)/14),g); m.rot('neck_01',(1,0,0),6-4*ease((g-46)/14),g)
        for i,o in enumerate(P):
            t=(i+(g%3)/3)/40; k=(g//3-i)%16; x=kx+(1.05-kx)*t; y=.28+1.15*t; z=.86+.62*t*t+.03*math.sin(t*6); o.location=(x,y,z); o.scale=(1,1,1) if MO[k] else (.001,)*3
            o.keyframe_insert('location',frame=g); o.keyframe_insert('scale',frame=g)
def train():
    new_scene((.03,.05,.08),.6); sky((.012,.075,.15),(.70,.33,.17),1.0); sn=mat('snow',(.62,.70,.80),.75,noise=.10,nscale=.6,bump=.5,bscale=1.4)
    box((160,160,.2),(0,40,-.1),sn); bk=mat('loco',(.022,.026,.034),.32,.5,bump=.05); br=mat('brass',(.90,.55,.16),.22,1); rd=mat('red',(.42,.03,.02),.4)
    for x in (-.72,.72): box((.08,120,.12),(x,30,.10),STEEL())
    for i in range(70): box((2.4,.24,.10),(0,-14+i*.72,.03),mat('tie',(.07,.045,.03),.9))
    b0=set(bpy.data.objects); Y=2
    cyl(.98,6.4,(0,Y+3.6,2.15),bk,rot=(R(90),0,0),bev=.04); cyl(1.02,.16,(0,Y+.42,2.15),br,rot=(R(90),0,0)); cyl(.90,.12,(0,Y+.34,2.15),bk,rot=(R(90),0,0)); cyl(.13,.10,(0,Y+.26,2.15),br,rot=(R(90),0,0))
    for y in (2,3.6,5.2): cyl(1.005,.09,(0,Y+y,2.15),br,rot=(R(90),0,0))
    cyl(.24,1.2,(0,Y+1.2,3.5),bk,r2=.36); cyl(.38,.10,(0,Y+1.2,4.1),br); sphere(.42,(0,Y+3.3,3.05),br); cyl(.32,.5,(0,Y+4.8,3.2),bk)
    box((2.3,2.0,2.5),(0,Y+7.6,2.6),bk,bev=.05); box((2.7,2.4,.12),(0,Y+7.5,3.92),rd,bev=.03)
    for x in (-.78,.78): box((.42,.05,.6),(x,Y+6.59,3.1),GLOW('cab',(1,.58,.2),9))
    box((2.5,8,.16),(0,Y+4,1.12),rd,bev=.02); box((2.6,.24,.42),(0,Y-.1,1.0),rd,bev=.03)
    for i in range(9): x=-1.0+i*.25; q=cyl(.035,.95,(x*.9,Y-.55+abs(x)*.35,.52),rd,rot=(R(-38),0,0))
    for s_ in (-1,1):
        for y in (1.2,2.2): torus(.36,.06,(s_*.95,Y+y,.52),rd,rot=(0,R(90),0)); cyl(.33,.05,(s_*.95,Y+y,.52),bk,rot=(0,R(90),0))
        for y in (3.8,5.5,7.2): torus(.66,.08,(s_*1.0,Y+y,.80),rd,rot=(0,R(90),0)); cyl(.16,.12,(s_*1.02,Y+y,.80),br,rot=(0,R(90),0))
        box((.08,3.6,.12),(s_*1.14,Y+5.5,.62),STEEL())
    cyl(.27,.3,(0,Y+.30,3.35),br,rot=(R(90),0,0)); cyl(.22,.04,(0,Y+.13,3.35),GLOW('lamp',(1,.82,.5),60),rot=(R(90),0,0)); 
    for i in range(4):
        y0=Y+13.5+i*9.6; box((2.5,8.8,2.5),(0,y0,2.35),mat('car',(.16,.045,.035),.45),bev=.05); box((2.7,9.0,.2),(0,y0,3.7),bk,bev=.05)
        for k in range(7): box((2.54,.62,.72),(0,y0-3.5+k*1.17,2.85),GLOW('win',(1,.62,.24),7))
    st=mat('steam',(.55,.52,.53),1,noise=.2,nscale=.7,bump=.5,bscale=2)
    for i in range(46): q=i/46; sphere(.34+1.8*q,(rnd.normal(0,.2+.5*q)-q*2.2,Y+1.2+q*20,4.4+3.2*q**.7+rnd.normal(0,.15)),st,18)
    TR=parent([o for o in bpy.data.objects if o not in b0]+[point((0,Y-1.2,3.3),700,(1,.78,.45),.2)],(0,0,0)); ST=[o for o in bpy.data.objects if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name=='steam']
    pl=wood('pole',(.075,.045,.03),.9)
    PW=[]
    for i in range(7):
        y=-3.4+i*8; cyl(.10,6.4,(2.9,y,3.2),pl); box((1.5,.10,.12),(2.9,y,5.9),pl)
    for sx in (2.35,3.45):
        for i in range(6):
            for k in range(24):
                t=k/24; y=-3.4+(i+t)*8; z=6.0-1.0*4*t*(1-t)*.55; cyl(.014,.36,(sx,y+.17,z),pl,rot=(R(90)+math.atan(-(1-2*t)*2.2/8),0,0),seg=6)
                if sx<3: PW.append((i*24+k,sphere(.075,(sx,y,z),GLOW('pulse',(1,.30,.015),1.5),10)))
    for i in range(60):
        x=rnd.choice([-1,1])*rnd.uniform(6,30); y=rnd.uniform(6,75); h=rnd.uniform(3,6.5); tm=mat('fir',(.018,.045,.045),.95)
        for k in range(3): cyl(h*.24*(1-k*.25),h*.42,(x,y,h*(.28+k*.25)),tm if k<2 else mat('firs',(.40,.50,.60),.9),r2=.02,seg=10)
    area((-6,-3,5),(0,4,2),900,3,(.45,.68,1)); area((7,10,5),(0,6,2.5),1700,3,(1,.45,.16)); sun((R(62),0,R(-140)),.8,(1,.6,.4),4)
    camera([(0,(-2.5,-5.4,1.0),(.75,3.5,3.1)),(1,(-2.75,-5.6,1.15),(.35,3.0,2.8))],lens=26,n=N['train'],fstop=5.6,focus=9.,shake=.02)
    for g in range(N['train']+1):
        TR.location.y=15*(1-g/N['train'])-1.6; TR.keyframe_insert('location',index=1,frame=g)
        for i,o in enumerate(ST):
            q=((i+g*.8)%46)/46; sc=(.34+1.8*q)/(.34+1.8*i/46); o.location=(math.sin(i*2.1)*(.15+.4*q)-q*2.2,Y+1.2+q*20,4.4+3.2*q**.7); o.scale=(sc,)*3; o.keyframe_insert('location',frame=g); o.keyframe_insert('scale',frame=g)
        for i,o in PW:
            v=1 if [1,1,0,1,0,0,1,0][((i+g)//2)%8] else .001; o.scale=(v,)*3; o.keyframe_insert('scale',frame=g)
def harbour():
    new_scene((.03,.05,.08),.6); sky((.008,.05,.10),(.62,.22,.08),1.0)
    box((300,200,.1),(0,90,0),mat('sea',(.006,.030,.060),.16,bump=.55,bscale=1.3,spec=1))
    ship((0,17,-.5),1.0); fire((1.6,15.9,2.4),1.55,4200); fire((4.4,16.2,2.2),1.0,1500); smoke((1.8,17.2,5.0),1.0,90)
    sn=mat('snow',(.62,.70,.80),.75,noise=.10,nscale=.6,bump=.4,bscale=1.4); pl=wood('pier',(.10,.055,.03),.85)
    for i in range(24): box((9,.42,.16),(-5.6,-7+i*.46,1.05),pl,rot=(0,0,R(rnd.normal(0,.6))))
    for y in (-6,-2,2,3.6): cyl(.20,3,(-1.3,y,.2),pl); cyl(.24,.12,(-1.3,y,1.74),sn)
    box((3.2,9,.10),(-7.6,-2.4,1.16),sn)
    for i,(x,y,z) in enumerate(((-3.6,1.6,1.55),(-2.75,1.9,1.5),(-3.3,2.0,2.35),(-4.7,.5,1.5))): box((.8,.8,.8),(x,y,z),wood('crate',(.26,.13,.055),.7),bev=.02,rot=(0,0,R(8*i-9)))
    for i in range(3): cyl(.34,.9,(-2.2-.75*i,.2+.2*i,1.58),mat('barrel',(.36,.05,.03),.45),bev=.03); torus(.345,.025,(-2.2-.75*i,.2+.2*i,1.8),STEEL())
    for i in range(40):
        x=-60+i*3.1; h=2+rnd.uniform(0,3.5); box((2.8,2,h),(x,75,h/2),mat('far',(.03,.045,.06),.9))
        if i%3: box((.5,.05,.5),(x,73.9,h*.6),GLOW('fw',(1,.55,.2),4))
    area((-9,-6,7),(-3,1,1),900,3,(.45,.66,1)); area((3,9,6),(-3,1,1.5),2200,3,(1,.36,.10))
    camera([(0,(-1.0,-7.8,2.7),(.7,16,5.0)),(1,(-.2,-4.6,2.45),(1.0,16,4.7))],lens=27,n=N['harbour'],fstop=5.6,focus=20.,shake=.012)
    SM=[o for o in bpy.data.objects if o.name.startswith('sph') and o.data.materials and o.data.materials[0].name=='smk']
    B=[tuple(o.location) for o in SM]
    for g in range(N['harbour']+1):
        for i,o in enumerate(SM): o.location=(B[i][0]+g*.012*(1+i*.03),B[i][1],B[i][2]+g*.010*(1+i*.02)); o.keyframe_insert('location',frame=g)
{'office':office,'train':train,'harbour':harbour}[WHICH]()
if FLK:
    for i,o in enumerate(FLK):
        for g in range(N[WHICH]+1): a=1+.24*math.sin(g*.9+i*1.7)+.12*math.sin(g*1.7+i); o.scale=(a*.95,a*.95,1.7*a); o.keyframe_insert('scale',frame=g)
for n_ in ('fl0','fl1','fl2','pulse'):
    if n_ in MATS:
        q=next(x for x in MATS[n_].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Specular IOR Level'].default_value=0
setup_render(W,H,SPP); s=bpy.context.scene
s.render.use_motion_blur=WHICH=='train'; s.render.motion_blur_shutter=.35
import time; os.makedirs(OUT,exist_ok=True); t0=time.time(); c=0
for g in (FR or range(N[WHICH])):
    f=f'{OUT}/{WHICH}_{g:03d}.jpg'
    if os.path.exists(f): continue
    s.frame_set(g); s.render.filepath=f; bpy.ops.render.render(write_still=True); c+=1
print('DONE',WHICH,c,round((time.time()-t0)/max(1,c),1))
