from kit import *
from kit import _CF
import note as N
ROOT=52
LINES=[
("Some photocopiers refuse to copy money.","Some photocopiers *refuse* to copy *money.*","refuse",.12),
("And the reason is hidden on the note itself.","And the reason is *hidden* on the note *itself.*","dive",.06),
("Look closely, and you'll find a cluster of tiny rings.","Look closely, and you'll find a cluster of *tiny* *rings.*","macro",.08),
("They look like decoration. But it's the same five-ring pattern, repeated across the note.","They look like *decoration.* But it's the same *five-ring* *pattern,* repeated across the note.","pattern",.10),
("When the machine spots it, it simply stops.","When the machine *spots* *it,* it simply *stops.*","scanner",.15),
("It's been printed on euros, dollars, pounds, and yen.","It's been printed on *euros,* *dollars,* *pounds,* and *yen.*","four",.10),
("A researcher only uncovered it in two thousand and two, when a copier refused his ten-euro note.","A researcher only uncovered it in *2002,* when a copier *refused* his *ten-euro* note.","researcher",.08),
("And how it works exactly? Still secret.","And how it works exactly? *Still* *secret.*","secret",.15),
("So check your wallet.","So check your *wallet.*","wallet",.45)]
SFX={'refuse':[('scan',.02,1.1),('buzz',.62)],'dive':[('whoosh',.0,1.4,.2)],'macro':[('ting',.45)],'pattern':[('ting',.40,.16,784),('ting',.48,.16,880),('ting',.56,.16,988),('ting',.64,.16,1174),('ting',.72,.2,1318)],'scanner':[('scan',.02,1.3,.13),('buzz',.70,.3),('clank',.74,.4)],'four':[('ting',.28,.15,660),('ting',.45,.15,784),('ting',.62,.15,880),('ting',.80,.15,1046)],'researcher':[('scan',.35,.9,.07),('buzz',.62,.22)],'secret':[('clank',.55,.6),('thud',.55,.9)],'wallet':[('thud',0,.5),('ting',.35),('ting',.45,.18,1760)]}
CUR={'eur':('€','10',(150,44,38),(236,206,190)),'usd':('$','20',(34,84,52),(206,220,200)),'gbp':('£','20',(86,44,118),(222,208,232)),'jpy':('¥','1000',(26,74,128),(204,218,234))}
_N={}
def notemat(k):
    nm='note_'+k
    p=f'/tmp/bis7_note_{k}.jpg'; s,n,c1,c2=CUR[k]; _N[k]=N.note(p,s,n,c1,c2)
    if nm in MATS: return MATS[nm]
    m=mat(nm,(1,1,1),.6); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); t.extension='EXTEND'; u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'
    pr=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); nt.links.new(u.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],pr.inputs['Base Color']); return m
def banknote(k='eur',w=1.0,curl=.02,loc=(0,0,0),rot=(0,0,0),wave=1.0,bend=None):
    """w = width in metres; lies in XY, face up"""
    nx,ny=48,24; V=[];F=[];uv=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny; x=(u-.5)*w; y=(v-.5)*w/2; z=curl*w*(math.sin(u*5*wave+.6)*.6+math.sin(v*4+u*2)*.4)
            if bend: x,y,z=bend(x,y,z)
            V.append((x,y,z)); uv.append((u,v))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; F.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh('note',V,F,notemat(k),True,loc); o.rotation_euler=rot; L=o.data.uv_layers.new(name='uv')
    for p in o.data.polygons:
        for li,vi in zip(p.loop_indices,p.vertices): L.data[li].uv=uv[vi]
    return o
def ringpos(k,w,curl=.02): # world (x,y,z) of each ring for a flat note at origin
    out=[]
    for u,v in _N[k]: v=1-v; out.append(((u-.5)*w,(v-.5)*w/2,curl*w*(math.sin(u*5+.6)*.6+math.sin(v*4+u*2)*.4)))
    return out
BODY=lambda:mat('body',(.74,.75,.74),.45)
GREY=lambda:mat('grey',(.18,.19,.21),.5)
def copier(lid=62):
    box((1.05,.70,.62),(0,0,.31),BODY(),.03); box((1.12,.74,.30),(0,0,.80),BODY(),.03); box((.80,.03,.12),(0,-.36,.50),GREY(),.01); box((.80,.03,.12),(0,-.36,.33),GREY(),.01); box((.80,.03,.12),(0,-.36,.16),GREY(),.01)
    box((.86,.56,.012),(-.06,0,.955),mat('glass',(.02,.03,.035),.06)); 
    for a in ((1.06,.08,.03,0,.32,.962),(1.06,.08,.03,0,-.33,.962),(.08,.7,.03,-.52,0,.962),(.18,.7,.03,.46,0,.962)): box(a[:3],a[3:],BODY(),.008)
    p=box((.34,.20,.03),(.36,-.46,.96),GREY(),.01,(R(24),0,0)); 
    l=box((1.08,.68,.06),(0,-.34,.03),BODY(),.02); l2=box((.92,.56,.02),(0,-.34,-.005),mat('pad',(.9,.9,.88),.8)); e=parent([l,l2]); e.location=(0,.36,.985); e.rotation_euler=(R(-lid),0,0)
    t=box((.42,.46,.02),(-.72,0,.62),BODY(),.005,(0,R(18),0)); return e
def office():
    box((9,9,.1),(0,0,-.05),mat('carpet',(.15,.19,.24),1,bump=.3,bscale=90)); box((9,.2,3.2),(0,1.6,1.6),mat('owall',(.36,.43,.46),.9)); 
    for i in range(3): box((1.0,.05,1.3),(-1.9+i*1.5,1.48,1.95),GLOW('window',(.5,.68,1),1.6)); box((1.1,.07,.05),(-1.9+i*1.5,1.46,1.27),BODY())
    cyl(.17,.35,(1.35,.9,.18),mat('pot',(.55,.3,.2),.8),r2=.21); r=random.Random(2)
    for i in range(16): a=r.uniform(0,6.28); o=sphere(.09,(1.35+.2*math.cos(a)*r.random(),.9+.2*math.sin(a)*r.random(),.55+r.random()*.6),mat('leaf',(.08,.26,.08),.5),12); o.scale=(.5,1.2,1.5); o.rotation_euler=(r.random()*2,r.random()*2,a)
def beam(n,f0,f1,x0=-.42,x1=.34,z=.975,stop=None,col=(.75,1,.9)):
    b=box((.022,.50,.006),(x0,0,z),GLOW('beam',col,38)); p=area((x0,0,z+.03),(x0,0,z+1),8,.05,col,.5)
    for f in range(n+1):
        k=min(max((f-f0)/(f1-f0),0),stop or 1); x=x0+(x1-x0)*k
        for o in (b,p): o.location.x=x; o.keyframe_insert('location',index=0,frame=f)
    return b,p
def blink(o,frames_on,n):
    for f in range(n+1): o.hide_render=not (f>=frames_on and ((f-frames_on)//4)%2==0 or f>frames_on+16); o.keyframe_insert('hide_render',frame=f)
def refuse(n):
    new_scene((.25,.3,.36),.5); office(); copier(66); banknote('eur',.42,.004,(-.06,-.02,.968))
    beam(n,0,int(n*.52),stop=.98); f=int(n*.60)
    s=box((.26,.004,.12),(.36,-.505,1.0),GLOW('scr',(.25,.7,1),2),rot=(R(24-90),0,0)); s2=box((.27,.004,.13),(.36,-.508,1.003),GLOW('scrr',(1,.05,.03),9),rot=(R(24-90),0,0)); blink(s2,f,n); pl=point((.36,-.62,1.12),16,(1,.08,.05),.05); blink(pl,f,n)
    area((-1.6,-1.8,2.6),(0,0,.9),95,1.2,(1,.93,.84)); area((1.9,-.6,2.2),(0,0,.9),55,1,(.6,.78,1))
    camera([(0,(-.55,-1.75,1.95),(-.02,-.02,.92)),(1,(-.28,-1.30,1.75),(.04,-.06,.93))],30,n,shake=.002)
def dive(n):
    new_scene((.14,.17,.2),.5); box((6,6,.1),(0,0,-.10),mat('glass2',(.02,.03,.035),.08)); banknote('eur',1.0,.02); area((-1,-1,1.6),(0,0,0),50,.8,(1,.95,.88)); area((1.4,.6,1),(0,0,0),18,.5,(.6,.8,1))
    camera([(0,(.10,-.72,1.0),(0,0,0)),(1,(-.24,-.20,.30),(-.235,.0,.01))],30,n)
def ringlit(k,w,n,f0,step,groups=range(6),rr=.0072,lines=True):
    P=ringpos(k,w); g=GLOW('rg',(1,.74,.10),9)
    for gi,G in enumerate(groups):
        ps=P[G*5:G*5+5]
        for j,p in enumerate(ps):
            t=torus(rr*w,.0017*w,(p[0],p[1],p[2]+.003*w),g); anim(t,'scale',[(0,(0,0,0)),(f0+gi*step+j*2,(0,0,0)),(f0+gi*step+j*2+5,(1,1,1)),(max(n,f0+gi*step+j*2+6),(1,1,1))])
        if lines:
            for a,b in ((0,1),(0,2),(0,3),(0,4)):
                A,B=Vector(ps[a]),Vector(ps[b]); d=B-A; L=d.length-2*rr*w; m=(A+B)/2+Vector((0,0,.003*w)); c=cyl(.0007*w,L,m,g,seg=8); c.rotation_mode='QUATERNION'; c.rotation_quaternion=d.to_track_quat('Z','Y'); q=f0+gi*step+12; anim(c,'scale',[(0,(0,0,0)),(q,(0,0,0)),(q+6,(1,1,1)),(max(n,q+7),(1,1,1))])
def macro(n):
    new_scene((.12,.15,.18),.5); banknote('eur',1.0,.02); ringlit('eur',1.0,n,int(n*.50),0,[0],lines=False)
    area((-.5,-.5,.5),(-.24,0,0),9,.3,(1,.94,.86)); area((.3,.3,.25),(-.24,0,0),3,.2,(.6,.8,1))
    camera([(0,(-.40,-.30,.26),(-.26,.0,.012)),(1,(-.20,-.20,.33),(-.243,.005,.012))],32,n,fstop=2.0,focus=.39)
def pattern(n):
    new_scene((.10,.12,.15),.5); box((6,6,.1),(0,0,-.10),mat('glass2',(.02,.03,.035),.08)); banknote('eur',1.0,.02); ringlit('eur',1.0,n,int(n*.36),int(n*.07))
    area((-.9,-1,1.2),(0,0,0),26,.7,(1,.95,.88)); area((1.2,.6,1),(0,0,0),9,.5,(.6,.8,1))
    camera([(0,(-.22,-.17,.30),(-.24,0,.01)),(.35,(-.23,-.20,.36),(-.24,0,.01)),(1,(-.03,-.55,1.0),(0,-.03,0))],30,n)
def scanner(n):
    """from under the glass, looking up at the note as the scan bar passes"""
    new_scene((.02,.03,.04),.5); banknote('eur',1.0,.006,(0,0,.02),(R(180),0,0)); N_=ringpos('eur',1.0)
    box((3,3,.03),(0,0,.10),mat('lidw',(.5,.5,.5),.8)); st=.60
    col=(.7,1,.9); b=box((.03,1.4,.02),(-.8,0,-.06),GLOW('beam',col,16)); a=area((-.8,0,-.05),(-.8,0,1),14,.12,col,1.2); rl=box((.10,1.5,.03),(-.8,0,-.10),STEEL())
    for f in range(n+1):
        x=-.75+1.15*min(f/(n*.66),1)**1.0*1.0
        for o in (b,a,rl): o.location.x=x; o.keyframe_insert('location',index=0,frame=f)
    for s in (1,-1): box((3,.05,.05),(0,s*.66,-.10),STEEL())
    g=GLOW('rr',(1,.10,.05),12)
    for i,p in enumerate(N_): 
        x,y=p[0],-p[1]; q=int((x+.75)/1.15*n*.66)+1
        if q<n*.68: t=torus(.0085,.0022,(x,y,.005),g); anim(t,'scale',[(0,(0,0,0)),(q,(0,0,0)),(q+4,(1.2,1.2,1.2)),(max(n,q+5),(1,1,1))])
    r=area((0,-.3,-.5),(0,0,0),30,1.2,(1,.06,.04)); f0=int(n*.70); blink(r,f0,n)
    for o in (b,a): 
        for f in (0,f0-1): o.hide_render=False; o.keyframe_insert('hide_render',frame=f)
        o.hide_render=True; o.keyframe_insert('hide_render',frame=f0)
    area((.4,-.8,-.9),(0,0,0),7,.6,(.6,.8,1))
    camera([(0,(-.28,-.62,-.95),(-.05,0,0)),(1,(.05,-.5,-.88),(-.02,0,0))],28,n)
def four(n):
    new_scene((.05,.06,.08),.6); box((14,.1,14),(0,3,0),mat('bk',(.07,.085,.11),.9))
    for i,k in enumerate(('eur','usd','gbp','jpy')):
        z=1.32-i*.62; o=banknote(k,1.05,.025,(0,0,z),(R(82),0,0)); f0=int(n*(.22+.17*i))
        pts=[(0,(2.2 if i%2 else -2.2,0,z)),(max(0,f0-7),(2.2 if i%2 else -2.2,0,z)),(f0+3,(0,0,z)),(n,(0,0,z))]
        if i==0: pts=[(0,(-.5,0,z)),(6,(0,0,z)),(n,(0,0,z))]
        anim(o,'location',pts); anim(o,'rotation_euler',[(0,(R(82),R(-12),R(10))),(n,(R(84),R(3),R(-6)))])
        P=ringpos(k,1.05,.025); g=GLOW('rg',(1,.74,.10),9)
        for j,p in enumerate(P): t=torus(.0085,.0019,(p[0],p[1],p[2]+.004),g); t.parent=o; q=f0+6+j//5; anim(t,'scale',[(0,(0,0,0)),(q,(0,0,0)),(q+4,(1,1,1)),(max(n,q+5),(1,1,1))])
    area((-1.4,-2,2.2),(0,0,.4),120,1,(1,.94,.86)); area((1.8,-1.4,.2),(0,0,.4),48,.8,(.55,.75,1))
    camera([(0,(.12,-3.0,.2),(0,0,.12)),(1,(-.08,-2.85,.16),(0,0,.10))],29,n)
def researcher(n):
    new_scene((.25,.3,.36),.5); office(); copier(66); nt=banknote('eur',.30,.004,(-.10,-.02,.968))
    h=Human('man',(-.12,-.78,0),180,uid='r',shirt=(.55,.62,.70),pants=(.12,.12,.15),hair=(.10,.055,.03)); h.arm.location=(-.62,-.62,0); h.arm.rotation_euler=(0,0,R(152))
    f=int(n*.62)
    for s in 'lr': h.rot('upperarm_'+s,(1,0,0),-34); h.rot('lowerarm_'+s,(1,0,0),-30)
    h.key('head',[(0,(1,0,0),26),(f,(1,0,0),26),(f+9,(1,0,0),14),(n,(1,0,0),16)]); h.rot('spine_02',(1,0,0),12)
    h.key('upperarm_r',[(0,(1,0,0),0),(f+4,(1,0,0),0),(f+16,(1,0,0),-38),(n,(1,0,0),-40)]); h.key('lowerarm_r',[(0,(1,0,0),0),(f+4,(1,0,0),0),(f+16,(1,0,0),-62),(n,(1,0,0),-64)])
    beam(n,int(n*.30),int(n*.60),stop=.98); s2=box((.27,.004,.13),(.36,-.508,1.003),GLOW('scrr',(1,.05,.03),9),rot=(R(24-90),0,0)); blink(s2,f,n); pl=point((.36,-.62,1.12),14,(1,.08,.05),.05); blink(pl,f,n)
    cal=box((.36,.03,.34),(.35,1.46,1.98),mat('cal',(.9,.9,.86),.8)); text3d('2002',(.35,1.43,1.98),.125,mat('ink',(.6,.05,.04),.6),ext=.004)
    area((-1.9,-1.6,2.6),(-.3,-.3,1.1),100,1.2,(1,.93,.84)); area((2.0,-.8,2.2),(0,0,1),70,1,(.6,.78,1))
    camera([(0,(1.55,-2.5,1.75),(-.02,-.1,1.15)),(1,(1.15,-2.15,1.70),(-.02,-.1,1.2))],28,n,shake=.003)
def secret(n):
    """the note goes into a safe and the door shuts"""
    new_scene((.03,.035,.045),.6); box((8,8,.1),(0,0,-.05),CONCRETE()); box((8,.2,5),(0,1.3,2.5),CONCRETE())
    b=box((1.5,1.1,1.6),(0,.4,.85),mat('safe',(.10,.15,.17),.35,.6),.03); c=box((1.2,1.1,1.3),(0,.2,.85)); cut(b,c); 
    banknote('eur',.75,.02,(0,.22,.72),(R(78),0,0)); P=ringpos('eur',.75); point((0,-.02,1.35),9,(1,.8,.45),.06); box((1.2,.7,.03),(0,.3,.46),STEEL())
    d=box((1.24,.14,1.34),(.62,0,0),mat('safe',(.10,.15,.17),.35,.6),.03); dd=box((1.0,.02,1.1),(.62,-.075,0),DARKSTEEL(),.01); w=torus(.17,.018,(.62,-.17,.05),STEEL(),rot=(R(90),0,0)); hub=cyl(.05,.12,(.62,-.12,.05),STEEL(),rot=(R(90),0,0),seg=32); sp=[cyl(.011,.34,(.62,-.17,.05),STEEL(),rot=(0,R(a),0),seg=10) for a in (0,60,120)]; dl=cyl(.075,.05,(.30,-.10,.05),STEEL(),rot=(R(90),0,0),seg=48,bev=.008)
    e=parent([d,dd,w,hub,dl]+sp); e.location=(-.62,-.22,.85); k=int(n*.55); anim(e,'rotation_euler',[(0,R(-104)),(int(n*.12),R(-100)),(k,0),(n,0)],2)
    area((-1.6,-2.4,2.6),(0,0,.8),120,1,(1,.92,.8)); area((2.2,-1.6,1.6),(0,0,.8),90,.8,(.5,.72,1))
    camera([(0,(.35,-3.3,1.35),(0,0,.88)),(1,(.05,-2.55,1.1),(0,0,.88))],30,n)
def wallet(n):
    new_scene((.12,.13,.15),.6); box((6,6,.1),(0,0,-.05),mat('table',(.22,.115,.055),.4,noise=.4,nscale=3,bump=.15,bscale=14))
    le=lambda:mat('leather',(.12,.05,.028),.45,bump=.5,bscale=70)
    b=box((1.12,.60,.05),(0,.0,.03),le(),.025); f=box((1.12,.44,.035),(0,-.10,.12),le(),.017); f.rotation_euler=(R(3),0,0)
    for i,(k,dy,dr) in enumerate((('jpy',.17,2),('usd',.12,-2),('eur',.06,1))):
        o=banknote(k,.98,.008,(0,dy-.18,.075+.006*i),(0,0,R(dr))); y0=dy-.18; y1=dy+.16-.05*i; anim(o,'location',[(0,(0,y0+.05,.075+.008*i)),(int(n*.45),(0,y1,.082+.008*i)),(n,(0,y1+.01,.082+.008*i))])
        P=ringpos(k,.98,.008); g=GLOW('rg',(1,.74,.10),9)
        for j,p in enumerate(P): t=torus(.0075,.0017,(p[0],p[1],p[2]+.003),g); t.parent=o; q=int(n*.42)+2*i+j//5; anim(t,'scale',[(0,(0,0,0)),(q,(0,0,0)),(q+4,(1,1,1)),(max(n,q+5),(1,1,1))])
    area((-1.2,-1.2,1.7),(0,0,0),42,.8,(1,.92,.8)); area((1.4,.5,1.2),(0,0,0),22,.5,(.6,.8,1))
    camera([(0,(.12,-.95,1.45),(0,.07,.05)),(1,(0,-.70,1.28),(0,.10,.05))],30,n)
