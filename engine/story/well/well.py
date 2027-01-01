"""Before It Stops #15: the well puzzle (10 m deep, +3 m a day, -2 m a night). well.py W H SPP test|full SHOTS [fractions a/b/c]
One set seen from everywhere: above, below, inside, cutaway. Stone shaft with moss, water, painted height marks, meadow at sunrise.
White stick figure; the hero carries the only amber light (lantern on his belt)."""
import sys,os,math,random,time,json
sys.path.insert(0,'/home/claude/bis/engine/story/caird')
from shack import *
import shack
import numpy as np
from mathutils import noise
RW=1.1;DEPTH=10.0;PH=.62;PO=1.62;TH=R(72);TN=R(112)
AMB=(1,.50,.14)
def smooth(a,b,x):x=min(1,max(0,(x-a)/(b-a)));return x*x*(3-2*x)
def hsh(i,j,k=0):return ((math.sin(i*127.1+j*311.7+k*74.7)*43758.5453)%1.0)
NB=16;BW=2*math.pi*RW/NB;BH=.27
def stone_off(s,z,per,bw=BW,bh=BH):
    """radial offset for a brick wall: + = recessed (mortar), - = stone bulge"""
    row=math.floor((z+30)/bh);st=(row%2)*.5;u=(s/bw+st);col=math.floor(u)%per;uf=u%1;vf=((z+30)/bh)%1
    d=min(min(uf,1-uf)*bw,min(vf,1-vf)*bh);mort=.04*(1-smooth(0,.035,d))
    bul=.028*hsh(row,col)+.012*fbm((s*2.1,z*2.1,row*.3),3);return mort-bul,row,col
def wall(a0,a1,z0,z1,m,r=RW,inward=True,na=None,nz=None):
    na=na or int(170*(a1-a0)/(2*math.pi))+2;nz=nz or int((z1-z0)/.036)+2;V=[];F=[]
    closed=abs(a1-a0-2*math.pi)<1e-6
    A=np.linspace(a0,a1,na,endpoint=not closed);Z=np.linspace(z0,z1,nz)
    for z in Z:
        for a in A:
            o,_,_=stone_off(a*r,z,NB if abs(r-RW)<.01 else 22,bw=(BW if abs(r-RW)<.01 else 2*math.pi*r/22))
            rr=r+o if inward else r-o;V.append((rr*math.cos(a),rr*math.sin(a),z))
    n=len(A)
    for j in range(nz-1):
        for i in range(n if closed else n-1):
            i2=(i+1)%n;q=(j*n+i,j*n+i2,(j+1)*n+i2,(j+1)*n+i);F.append(q if not inward else q[::-1])
    o=mesh('wall',V,F,m,True);return o
def marks(m):
    """painted height marks 1..10 m on the wall (height above the water)"""
    for k in range(1,11):
        z=-DEPTH+k;a=TN;nx,ny=math.cos(a),math.sin(a);r=RW-.045
        text3d(str(k),(nx*r,ny*r,z+.13),.30,m,rot=(R(90),0,a-R(90)),ext=.012)
        b=box((.34,.018,.045),(nx*r,ny*r,z),m,rot=(0,0,a-R(90)))
        for d in (-.5,):
            zz=z+d;b=box((.16,.016,.025),(nx*r,ny*r,zz),m,rot=(0,0,a-R(90)))
SKY={}
def world(tod):
    if tod=='night':
        shack.FOGC[0]=(.006,.01,.022);s=sky(top=(.001,.002,.008),mid=(.006,.012,.03),hor=(.02,.03,.06),moon=((60,-180,380),),stars=1400)
    elif tod=='dawn':
        shack.FOGC[0]=(.05,.045,.05);s=sky(top=(.015,.03,.09),mid=(.10,.11,.2),hor=(.95,.42,.16),moon=(),stars=0)
    else:
        shack.FOGC[0]=(.03,.04,.06);s=sky(top=(.06,.14,.38),mid=(.22,.34,.6),hor=(.55,.62,.75),moon=(),stars=0)
    return s
def lights(tod,k=1.):
    L={}
    if tod=='night':
        L['sun']=sun((R(28),R(-14),0),.55*k,(.45,.6,1.0),1.5);L['fill']=area((0,0,-.4),(0,0,-6),55*k,2.2,(.45,.6,1.))
    elif tod=='dawn':
        L['sun']=sun((R(80),0,R(180)),4.2*k,(1,.55,.25),2.5);L['sky']=sun((R(30),R(20),R(60)),.6*k,(.45,.55,.9),20)
        L['fill']=area((0,0,-.4),(0,0,-6),45*k,2.2,(1,.7,.5))
    else:
        L['sun']=sun((R(24),R(10),R(-30)),1.9*k,(1,.93,.82),1.5);L['fill']=area((0,0,-.4),(0,0,-6),120*k,2.2,(.6,.75,1.))
    return L
def set_(tod,cut=False,outside=True,trees=True):
    world(tod)
    st=fm('stone',(.26,.245,.22),.7,D=26,noise=.5,nscale=1.3,col2=(.10,.14,.06),bump=.3,bscale=9,detail=4)
    wet=fm('stonew',(.20,.21,.19),.55,D=26,noise=.6,nscale=1.5,col2=(.05,.10,.04),bump=.28,bscale=9,detail=4)
    a0,a1=(0,math.pi) if cut else (0,2*math.pi)
    wall(a0,a1,-DEPTH-.6,-4.0,wet);wall(a0,a1,-4.0+1e-3,PH,st)
    # parapet: outer face + top
    top=fm('ptop',(.13,.125,.115),.8,D=60,noise=.4,nscale=2,bump=.5,bscale=7)
    wall(a0,a1,0-.4,PH,top,r=PO,inward=False,na=int(200*(a1-a0)/(2*math.pi))+2,nz=32)
    A=np.linspace(a0,a1,int(160*(a1-a0)/(2*math.pi))+1);V=[];F=[]
    for a in A:
        for rr in (RW-.03,(RW+PO)/2,PO+.03):V.append((rr*math.cos(a),rr*math.sin(a),PH+.04*fbm((a*4,rr,1),2)+.02*(rr==(RW+PO)/2)))
    for i in range(len(A)-1):
        for j in range(2):F.append((i*3+j,(i+1)*3+j,(i+1)*3+j+1,i*3+j+1))
    mesh('ptop',V,F,top,True)
    # water
    wt=fm('water',(.008,.02,.025),.06,D=30,spec=.8);
    if cut:mesh('wat',[(math.cos(a)*RW*1.05,math.sin(a)*RW*1.05,-DEPTH) for a in np.linspace(0,math.pi,40)],[tuple(range(40))],wt)
    else:cyl(RW+.05,.05,(0,0,-DEPTH-.025),wt,seg=64)
    pm=mat('paint',(.82,.80,.74),.7);marks(fogify(pm,26))
    # moss tufts + hanging roots near the top, drips
    rnd=random.Random(5);moss=fm('moss',(.035,.07,.025),.9,D=26,bump=.8,bscale=30)
    for i in range(90):
        a=rnd.uniform(a0+.05,a1-.05);z=rnd.uniform(-DEPTH+.1,-.2) if rnd.random()<.6 else rnd.uniform(-2.5,-.1)
        if abs(a-TN)<.35 and (z+DEPTH)%1<.45:continue
        r=RW-.02;o=sphere(rnd.uniform(.04,.09),(r*math.cos(a),r*math.sin(a),z),moss,8);o.scale=(1.4,1.4,.35);o.rotation_euler=(0,R(90),a)
    rt=fm('root',(.12,.08,.05),.9,D=40)
    for i in range(14):
        a=rnd.uniform(a0+.1,a1-.1);L=rnd.uniform(.5,1.6);r=RW-.03;p0=Vector((r*math.cos(a),r*math.sin(a),-.15))
        rope([tuple(p0+Vector((0,0,-L*t))-Vector((math.cos(a),math.sin(a),0))*(.08*math.sin(t*3))) for t in np.linspace(0,1,8)],.009,rt)
    if cut:
        soil=fm('soil',(.19,.115,.065),.95,D=40,noise=.6,nscale=.6,col2=(.07,.05,.035),bump=.9,bscale=4,detail=5)
        box((8,10,15),(-RW-4,5,-7.5),soil);box((8,10,15),(RW+4,5,-7.5),soil);box((2*RW+.1,10,4.6),(0,5,-DEPTH-2.55),soil)
        rk=fm('rk2',(.11,.10,.09),.9,D=40)
        for i in range(60):
            x=rnd.choice((-1,1))*rnd.uniform(PO+.1,7);z=rnd.uniform(-14,-.3);o=sphere(rnd.uniform(.08,.35),(x,.06,z),rk,8);o.scale=(1,.5,rnd.uniform(.5,.9))
            for p in o.data.polygons:p.use_smooth=False
        # grass lip on the cut section
        box((16,.12,.12),(0,.0,-.02),fm('grassedge',(.06,.10,.035),.9,D=60))
    if outside:
        gm=fm('grass',(.07,.12,.04),.95,D=90,noise=.6,nscale=.08,col2=(.16,.15,.06),bump=.7,bscale=6,detail=4)
        def gfn(x,y):
            r=math.hypot(x,y)
            if r<PO:return -.05
            return .35*fbm((x*.08,y*.08,2),4)*min(1,max(0,(r-2)/6))+ (0.02*fbm((x*2,y*2,5),2))+.004*r
        y0=-.0 if cut else -60
        holed(gfn,-60,60,y0,60,300,300 if not cut else 150,gm)
        A=np.linspace(0,math.pi if cut else 2*math.pi,161);RR=np.linspace(PO-.06,2.6,8);V=[];F=[]
        for a_ in A:
            for rr in RR:x,y=rr*math.cos(a_),rr*math.sin(a_);V.append((x,y,max(0,gfn(x,y))+.01))
        for i in range(len(A)-1):
            for j in range(len(RR)-1):F.append((i*8+j,(i+1)*8+j,(i+1)*8+j+1,i*8+j+1))
        mesh('gring',V,F,gm,True)
        # distant hills + trees
        hm=fm('hill',(.05,.08,.05),.95,D=260)
        holed(lambda x,y:max(0,22*(.6+fbm((x*.01,y*.01,7),4))*min(1,(math.hypot(x,y)-90)/60)) if math.hypot(x,y)>90 else -1,-400,400,-400 if not cut else 0,400,120,120,hm,rh=75)
        if trees:
            tm=fm('tree',(.03,.06,.03),.9,D=120,bump=.6,bscale=3);tk=fm('trunk',(.1,.07,.05),.9,D=120)
            for i in range(70):
                a=rnd.uniform(0,6.28);r=rnd.uniform(12,70);x,y=r*math.cos(a),r*math.sin(a)
                if cut and y<2:continue
                h=rnd.uniform(4,9);cyl(.15,h*.35,(x,y,h*.17),tk,seg=8);cyl(h*.28,h*.8,(x,y,h*.35+h*.4),tm,seg=10,r2=.02)
            rk=fm('rk3',(.32,.31,.29),.9,D=80)
            for i in range(26):
                a=rnd.uniform(0,6.28);r=rnd.uniform(2.2,9)
                if cut and r*math.sin(a)<.6:continue
                o=sphere(rnd.uniform(.08,.35),(r*math.cos(a),r*math.sin(a),0),rk,8);o.scale=(1,rnd.uniform(.6,1.2),rnd.uniform(.35,.6))
                for p in o.data.polygons:p.use_smooth=False
            # old wooden posts of a collapsed winch frame (no rope)
            wd=fm('wood',(.22,.14,.08),.85,D=60,noise=.5,nscale=4,bump=.4,bscale=20)
    return
def holed(fn,x0,x1,y0,y1,nx,ny,m,rh=1.45):
    xs=np.linspace(x0,x1,nx);ys=np.linspace(y0,y1,ny);V=[];F=[]
    for y in ys:
        for x in xs:V.append((x,y,fn(x,y)))
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i;q=(a,a+1,a+nx+1,a+nx)
            if max(math.hypot(V[k][0],V[k][1]) for k in q)<rh+.6 and min(math.hypot(V[k][0],V[k][1]) for k in q)<rh:continue
            F.append(q)
    return mesh('g',V,F,m,True)
# ---------------- hero ----------------
def wpos(a,r):return Vector((r*math.cos(a),r*math.sin(a),0))
def hero(p,lan,f,h,mode='climb',ph=0,a=TH,k=0.,lant_up=False):
    """h = feet height above the water (m). mode climb/slide/cling/slip/pull"""
    c=wpos(a,RW-.40);face=math.degrees(a);z=-DEPTH+h;t=f/24
    if mode=='climb':
        p.pose(f,c.x,c.y,face,ph,.55,.2,(2.75+.2*math.sin(ph),.18+.2*max(0,-math.sin(ph))),(2.8-.2*math.sin(ph),.18+.2*max(0,math.sin(ph))),0,.22,z)
    elif mode=='slide':
        j=.06*math.sin(f*1.7);p.pose(f,c.x,c.y,face,0,.12,.08+j*.5,(2.85+j,.08),(2.78-j,.12),0,.03,z)
    elif mode=='cling':
        b=.05*math.sin(t*2.2);p.pose(f,c.x,c.y,face,1.2,.35,.2+b*.3,(2.62+b*.5,.3),(2.74-b*.5,.3),0,.25,z)
    elif mode=='slip':   # k: 0..1 left hand off the wall and back
        b=.05*math.sin(t*2.2);p.pose(f,c.x,c.y,face,1.2+k*.8,.35+k*.2,.2-.12*k,(2.62+b*.5,.3),(2.74-1.5*k,.3+.5*k),0,.25-.1*k,z)
    elif mode=='pull':   # k: 0 hang on the top, 1 pushed up (arms straight down on the parapet)
        p.pose(f,c.x,c.y,face,ph,.35*(1-k),.3+.1*k,(2.35-.55*k,.55-.62*k),(2.35-.55*k,.55-.62*k),0,.2,z)
    hip=Vector(p.o['to'].location);inw=-wpos(a,1);sd=Vector((-math.sin(a),math.cos(a),0))
    hand=hip+inw*.16+sd*.2+Vector((0,0,.02))
    if lant_up:hand=p.hand['r']
    lan.at(f,hand)
def lanterns(power=55):
    L=Lantern(power=power);return L
# ---------------- cycles ----------------
def cyc_h(u,n0,days,climbf):
    """u in [0, days): day n0+int(u). within a cycle, first climbf of it climbing +3, rest sliding -2"""
    d=int(min(u,days-1e-6));w=u-d;h0=n0+d-1        # height at the start of day n0+d is (n0+d-1)
    if w<climbf:return h0+3*ease(w/climbf),'climb',d,w/climbf
    return h0+3-2*ease((w-climbf)/(1-climbf)),'slide',d,(w-climbf)/(1-climbf)
# ---------------- camera ----------------
def camfn(fn,N,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_end=3000;c.clip_start=.03
    o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    if fstop:c.dof.use_dof=True;c.dof.aperture_fstop=fstop
    pq=None
    for f in range(-1,N+2):
        l,t=fn(f);o.location=Vector(l);aim(o,t)
        if pq is not None and pq.dot(o.rotation_quaternion)<0:o.rotation_quaternion.negate()
        pq=o.rotation_quaternion.copy();o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if fstop:c.dof.focus_distance=(Vector(l)-Vector(t)).length if focus is None else focus(f);c.dof.keyframe_insert('focus_distance',frame=f)
    return o
def lv(a,b,u):return Vector(a).lerp(Vector(b),u)
SHOTS=dict(w01=60,w02=60,w03=48,w04=48,w05=48,w06=72,w07=72,w08=60,w09=72,w10=48,w11=60)
TOD=dict(w01='day',w02='night',w03='dawn',w04='day',w05='night',w06='day',w07='day',w08='dawn',w09='dawn',w10='dawn',w11='dawn')
INFO={}
def timelapse(L,N,n0,days,climbf,fn_u):
    """day/night light cycling: sun on while climbing, moon while sliding"""
    mo=sun((R(28),R(-14),0),0,(.45,.6,1.0),1.5);bg=bpy.context.scene.world.node_tree.nodes['Background']
    for f in range(-1,N+2):
        h,m,d,w=cyc_h(fn_u(f),n0,days,climbf);day=1 if m=='climb' else 0
        k=smooth(0,.25,w) if day else 1-smooth(0,.3,w)
        if not day:k=0 if w>.2 else 1-w/.2
        L['sun'].data.energy=2.4*k;L['sun'].data.keyframe_insert('energy',frame=f)
        L['fill'].data.energy=30+130*k;L['fill'].data.keyframe_insert('energy',frame=f)
        mo.data.energy=.6*(1-k);mo.data.keyframe_insert('energy',frame=f)
        bg.inputs[1].default_value=.06+.94*k;bg.inputs[1].keyframe_insert('default_value',frame=f)
def build(n):
    N=SHOTS[n];tod=TOD[n];INFO.clear()
    cut=n in('w02','w06','w07');outside=n in('w01','w09','w10','w11','w08') or cut
    set_(tod,cut=cut,outside=outside)
    L=lights(tod)
    if n=='w03':L['fill'].data.energy=140
    if cut:area((0,-7,-5),(0,0,-5),800 if tod=='night' else 700,7,(.5,.6,.9) if tod=='night' else (1,.9,.8),sy=9)
    p=P_('h');lan=lanterns(38 if tod!='day' else 30)
    hz=lambda h:-DEPTH+h
    if n=='w01':
        for f in range(-1,N+2):
            t=f/24;h=.6+.9*ease(f/28) if f<28 else (1.5-.3*ease((f-28)/6) if f<40 else 1.2+.25*ease((f-40)/20))
            if 28<=f<44:hero(p,lan,f,h,'slip',k=math.sin(math.pi*(f-28)/16))
            else:hero(p,lan,f,h,'climb',ph=2*math.pi*h/.55)
        camfn(lambda f:(lv((.05,-.25,4.2),(.03,-.1,1.6),ease(f/N)),(.2,.38,-8.4)),N,30)
    if n=='w02':
        H=lambda f:3.0 if f<8 else (1.0+2*(1-ease((f-8)/36)) if f<44 else 1.0)
        for f in range(-1,N+2):hero(p,lan,f,H(f),'cling' if (f<8 or f>=44) else 'slide')
        camfn(lambda f:(Vector((-.2,-6.4,hz(H(max(0,f)))+1.6+.25*f/N)),Vector((0,.6,hz(H(max(0,f)))+1.1))),N,26)
    if n=='w03':
        for f in range(-1,N+2):
            h=1.0+.15*ease((f-18)/16);hero(p,lan,f,h,'climb' if 18<=f<34 else 'cling',ph=1.2+math.pi*ease((f-18)/16))
        p.pose(0,0,0,0);hero(p,lan,-5,1.0,'cling');hw=(p.hand['r']+p.hand['l'])/2
        hd=Vector(p.hb)
        def fn(f):
            a=TH+R(180)-R(38)+R(14)*ease(f/N);q=wpos(a,RW-.22);return Vector((q.x,q.y,hd.z-.55+.15*ease(f/N))),hd+Vector((0,0,.35))
        camfn(fn,N,17,2.8)
    if n=='w04':
        for f in range(-1,N+2):h=1.3+.5*ease(f/N);hero(p,lan,f,h,'climb',ph=2*math.pi*h/.55)
        cp=wpos(TH+R(180),RW-.35)
        camfn(lambda f:(Vector((cp.x,cp.y,-DEPTH+.35+.08*f/N)),lv((0,0,PH+3),(.15,.25,PH+3),ease(f/N))),N,15)
    if n=='w05':
        for f in range(-1,N+2):hero(p,lan,f,2.0,'cling')
        c=wpos(TH,RW-.36)
        def fn(f):
            a=TH+R(180)-R(25)+R(35)*ease(f/N);q=wpos(a,.55);return Vector((q.x,q.y,hz(2.0)+2.6-.3*ease(f/N))),Vector((c.x,c.y,hz(2.0)+1.0))
        camfn(fn,N,17)
    if n in('w06','w07'):
        n0,days,cf=(1,4,.6) if n=='w06' else (5,3,.58)
        U=lambda f:max(0,min(days-1e-3,days*f/N))
        timelapse(L,N,n0,days,cf,U)
        for f in range(-1,N+2):
            h,m,d,w=cyc_h(U(f),n0,days,cf);hero(p,lan,f,h,m,ph=2*math.pi*h/.55)
        INFO['cyc']=(n0,days,cf)
        mh=lambda f:hz(n0+(days*max(0,min(N,f))/N)*1.0+.8)
        if n=='w06':camfn(lambda f:(Vector((-.35,-6.6,mh(f)+1.6)),Vector((-.05,.6,mh(f)+.9))),N,25)
        else:camfn(lambda f:(Vector((2.6,-4.6,mh(f)+4.0)),Vector((0,.55,mh(f)+.6))),N,24)
    if n=='w08':
        for f in range(-1,N+2):hero(p,lan,f,7.0,'cling')
        c=wpos(TH,RW-.36)
        camfn(lambda f:(lv((-.2,-.5,1.9),(-.15,-.35,1.3),ease(f/N)),Vector((c.x,c.y,hz(7)+1.2))),N,20)
    if n=='w09':
        def H(f):return 7.0+2.18*ease(min(1,f/60))
        for f in range(-1,N+2):
            h=H(f);k=smooth(8.8,9.18,h)
            if h<8.8:hero(p,lan,f,h,"climb",ph=2*math.pi*h/.55)
            else:hero(p,lan,f,h,'pull',ph=2*math.pi*h/.55,k=k)
        INFO["grab"]=next(f for f in range(N) if H(f)>=9.0)
        tg=Vector((RW*math.cos(TH),RW*math.sin(TH),PH))
        camfn(lambda f:(lv((-.2,-1.1,2.4),(-.35,-2.3,1.05),ease(f/N)),lv(tg+Vector((-.1,-.1,-2.6)),tg+Vector((0,0,.25)),ease(f/N))),N,22)
    if n in('w10','w11'):
        hp=Vector((1.25,1.75,0));
        for f in range(-1,N+2):
            t=f/24;up=(2.9+.05*math.sin(t*2),.1);p.pose(f,hp.x,hp.y,-65,0,0,.02+.02*math.sin(t*1.7),up,(.25+.05*math.sin(t*1.3),.3),0,0,0.03)
            lan.at(f,p.hand['r'])
        if n=='w10':
            camfn(lambda f:(lv((2.7,-.5,.5),(2.4,-.8,.6),ease(f/N)),lv((1.2,1.7,1.45),(1.25,1.75,1.5),f/N)),N,22,4.0)
        else:
            camfn(lambda f:(lv((.35,-.9,13.0),(.05,-.25,4.2),ease(f/N)),lv((.2,.3,0),(.18,.35,-8.6),ease(f/N)**2)),N,30)
    INFO['lan']=lan;return N
def project(N,n):
    from bpy_extras.object_utils import world_to_camera_view as W
    s=bpy.context.scene;out={'t':[]};lan=INFO['lan']
    for f in range(N):
        s.frame_set(f);out['t'].append([round(q,5) for q in W(s,s.camera,Vector(lan.track[f]))]+[1])
    if 'grab' in INFO:out['grab']=INFO['grab']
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
