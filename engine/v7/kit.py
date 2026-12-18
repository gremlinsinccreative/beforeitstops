"""Before It Stops v7 kit: Blender (pip bpy) Cycles CPU. Units metres, Z up. One shot = one scene function."""
import bpy, math, json, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__))
FPS=24
R=math.radians

# ---------- scene ----------
def new_scene(world=(0.02,0.025,0.035), strength=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=FPS
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=(*world,1); bg.inputs[1].default_value=strength
    MATS.clear(); return s
def setup_render(w=540,h=960,spp=4):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=0.05
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    try: c.denoising_prefilter='FAST'
    except Exception: pass
    c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=3; c.transparent_max_bounces=6
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    c.use_fast_gi=False; s.render.use_persistent_data=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95
    s.view_settings.view_transform='AgX'
    for look in ('AgX - High Contrast','High Contrast'):
        try: s.view_settings.look=look; break
        except Exception: pass
# ---------- materials ----------
MATS={}
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,emit=0,noise=0,nscale=8,bump=0,bscale=20,sss=0,alpha=1,col2=None,spec=.5,detail=2):
    """noise = colour variation (mix to col2 or darker), bump = normal noise strength. Uses object coords (metres)."""
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Alpha'].default_value=alpha; p.inputs['Specular IOR Level'].default_value=spec
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.02,.008,.004); p.inputs['Subsurface Scale'].default_value=1
    if emit: p.inputs['Emission Color'].default_value=(*col,1); p.inputs['Emission Strength'].default_value=emit
    if noise or bump:
        g=n.new('ShaderNodeNewGeometry')
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=nscale; t.inputs['Detail'].default_value=detail; l.new(g.outputs['Position'],t.inputs['Vector'])
        r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68
        c2=col2 or tuple(c*(1-noise) for c in col)
        r.color_ramp.elements[0].color=(*c2,1); r.color_ramp.elements[1].color=(*col,1)
        l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color'])
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=2.5; l.new(g.outputs['Position'],t.inputs['Vector'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.05
        l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    MATS[name]=m; return m
def GOLD(): return mat('gold',(1.0,.62,.16),.24,1,bump=.12,bscale=14)
def STEEL(): return mat('steel',(.55,.58,.62),.3,1,bump=.05,bscale=9)
def DARKSTEEL(): return mat('dsteel',(.16,.18,.21),.38,.9,bump=.05,bscale=9)
def CONCRETE(): return mat('concrete',(.42,.41,.39),.9,noise=.3,nscale=1.6,bump=.35,bscale=9)
def ROCK(): return mat('rock',(.62,.44,.27),.95,noise=.45,nscale=.9,bump=.9,bscale=3.5)
def SOIL(): return mat('soil',(.20,.125,.08),1,noise=.55,nscale=1.2,bump=1,bscale=3)
def GLOW(name,col,e): return mat(name,col,.5,emit=e)
# ---------- mesh helpers ----------
def mesh(name,verts,faces,m=None,smooth=False,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],[tuple(f) for f in faces]); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def bevel(o,w=.02,seg=2):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; return o
_CF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(size,loc=(0,0,0),m=None,bev=.0,rot=(0,0,0),name='box'):
    x,y,z=[s/2 for s in size]
    o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],_CF,m,loc=loc)
    o.rotation_euler=rot
    if bev: bevel(o,bev)
    return o
def cyl(r,h,loc=(0,0,0),m=None,rot=(0,0,0),seg=64,bev=0,r2=None,name='cyl'):
    r2=r if r2 is None else r2
    v=[];f=[]
    for i in range(seg):
        a=2*math.pi*i/seg; v+= [(r*math.cos(a),r*math.sin(a),-h/2),(r2*math.cos(a),r2*math.sin(a),h/2)]
    for i in range(seg): j=(i+1)%seg; f.append((2*i,2*j,2*j+1,2*i+1))
    f.append(tuple(2*i for i in reversed(range(seg)))); f.append(tuple(2*i+1 for i in range(seg)))
    o=mesh(name,v,f,m,loc=loc); o.rotation_euler=rot
    for p in o.data.polygons[:seg]: p.use_smooth=True
    if bev: bevel(o,bev)
    return o
def sphere(r,loc=(0,0,0),m=None,seg=32,name='sph'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; o.name=name
    if m: o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o
def torus(R_,r,loc=(0,0,0),m=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,location=loc,rotation=rot,major_segments=64,minor_segments=16); o=bpy.context.object
    if m:o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o
def cut(a,b,op='DIFFERENCE',hide=True):
    md=a.modifiers.new('cut','BOOLEAN'); md.object=b; md.operation=op; md.solver='EXACT'
    if hide: b.hide_render=True; b.hide_viewport=True
    return a
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def inst(o,loc,rot=(0,0,0),scale=1):
    n=o.copy(); bpy.context.collection.objects.link(n); n.location=loc; n.rotation_euler=rot; n.scale=(scale,)*3; return n
def parent(objs,loc=(0,0,0)):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); e.location=loc
    bpy.context.view_layer.update()
    for o in objs: o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted()
    return e
def goldbar(): # trapezoid bar, about 0.25 x 0.085 x 0.045 m
    if 'GB' in bpy.data.objects: return bpy.data.objects['GB']
    L,W,H,t=.125,.043,.045,.010
    o=mesh('GB',[(-L,-W,0),(L,-W,0),(L,W,0),(-L,W,0),(-L+t,-W+t,H),(L-t,-W+t,H),(L-t,W-t,H),(-L+t,W-t,H)],_CF,GOLD()); apply(bevel(o,.005,2)); o.location=(0,0,-500); return o
def goldstack(nx,ny,nz,loc,rotz=0,miss=0,seed=0):
    """one merged mesh of bars (fast). nx along length."""
    rnd=random.Random(seed); g=goldbar().data
    gv=np.array([v.co[:] for v in g.vertices]); gf=[tuple(p.vertices) for p in g.polygons]
    V=[];F=[];k=0
    for z in range(nz):
        for x in range(nx):
            for y in range(ny):
                if z==nz-1 and rnd.random()<miss: continue
                a=rnd.uniform(-.02,.02); ca,sa=math.cos(a),math.sin(a)
                p=gv.copy(); p=np.c_[p[:,0]*ca-p[:,1]*sa,p[:,0]*sa+p[:,1]*ca,p[:,2]]
                p+=[(x-(nx-1)/2)*.262+rnd.uniform(-.004,.004),(y-(ny-1)/2)*.092+rnd.uniform(-.002,.002),z*.0458]
                V.append(p); F+= [tuple(i+k for i in f) for f in gf]; k+=len(gv)
    o=mesh('stack',np.concatenate(V),F,GOLD(),loc=loc); o.rotation_euler=(0,0,rotz); return o
# ---------- lights / camera ----------
def area(loc,target,power,size=1.5,col=(1,1,1),sy=None):
    L=bpy.data.lights.new('a','AREA'); L.energy=power; L.size=size; L.color=col
    if sy: L.shape='RECTANGLE'; L.size_y=sy
    o=bpy.data.objects.new('a',L); bpy.context.collection.objects.link(o); o.location=loc; aim(o,target); o.visible_camera=False; return o
def point(loc,power,col=(1,.7,.4),r=.08):
    L=bpy.data.lights.new('p','POINT'); L.energy=power; L.color=col; L.shadow_soft_size=r
    o=bpy.data.objects.new('p',L); bpy.context.collection.objects.link(o); o.location=loc; o.visible_camera=False; return o
def sun(rot,power,col=(1,.95,.85),ang=2):
    L=bpy.data.lights.new('s','SUN'); L.energy=power; L.color=col; L.angle=R(ang)
    o=bpy.data.objects.new('s',L); bpy.context.collection.objects.link(o); o.rotation_euler=rot; return o
def aim(o,t): o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(t)-o.location).to_track_quat('-Z','Y')
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def camera(keys,lens=28,n=72,fstop=None,focus=None,shake=.0):
    """keys: [(frame_fraction, loc, target)]; baked per frame, eased between keys"""
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=2000
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or 2
    pq=None
    for f in range(n+1):
        u=f/n
        for a,b in zip(keys,keys[1:]):
            if u<=b[0]+1e-9:
                k=(u-a[0])/(b[0]-a[0]); k=ease(k) if len(keys)>2 else .35*ease(k)+.65*k; break
        l=Vector(a[1]).lerp(Vector(b[1]),k); t=Vector(a[2]).lerp(Vector(b[2]),k)
        if shake: l+=Vector((math.sin(f*.31)*shake,math.sin(f*.23+1)*shake,math.sin(f*.39+2)*shake))
        o.location=l; aim(o,t)
        if pq is not None and pq.dot(o.rotation_quaternion)<0: o.rotation_quaternion.negate()
        pq=o.rotation_quaternion.copy()
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    return o
def anim(o,path,pts,idx=-1,lin=False):
    """pts [(frame,value)], smooth eased and baked"""
    f0,f1=pts[0][0],pts[-1][0]
    for f in range(int(f0),int(f1)+1):
        for a,b in zip(pts,pts[1:]):
            if f<=b[0]: k=(f-a[0])/max(1e-6,(b[0]-a[0])); break
        k=k if lin else ease(k)
        v=[x+(y-x)*k for x,y in zip(a[1],b[1])] if isinstance(a[1],(tuple,list)) else a[1]+(b[1]-a[1])*k
        tgt=o
        if idx>=0: getattr(tgt,path)[idx]=v
        else: setattr(tgt,path,v)
        tgt.keyframe_insert(path,frame=f,index=idx)
# ---------- people (MakeHuman CC0 base, engine/v7/human/base_cc0.npz) ----------
_H=None
def _conv(v): return np.c_[v[:,0],-v[:,2],v[:,1]]*.1
class Human:
    """h=Human('man',shirt=(..),pants=(..),shoes,skin,hair=(..)|None,hat='cap'|'hard'|None); h.rot('upperarm_l',(0,1,0),40,frame)"""
    def __init__(s,kind='man',loc=(0,0,0),rotz=0,shirt=(.1,.12,.2),pants=(.06,.065,.09),shoes=(.03,.025,.02),skin=(.72,.43,.30),hair=(.03,.02,.015),hat=None,hatcol=(.05,.06,.12),short_sleeve=False,uid='h',vest=None,tie=None):
        global _H
        if _H is None: _H=dict(np.load(HERE+'/human/base_cc0.npz'))
        H=_H; V=H['V']+H['T_'+kind]; P=_conv(V)
        g=lambda n:H['F_'+n]
        feet=P[np.unique(g('body').ravel()[g('body').ravel()>=0])][:,2].min(); P=P-[0,0,feet]
        rig=json.loads(str(H['rig'])); s.J={b:(P[d['h']].mean(0),P[d['t']].mean(0)) for b,d in rig.items()}
        arm=bpy.data.armatures.new(uid); ao=bpy.data.objects.new(uid,arm); bpy.context.collection.objects.link(ao); s.arm=ao
        bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
        for b in rig:
            e=arm.edit_bones.new(b); h,t=s.J[b]
            if np.linalg.norm(t-h)<1e-3: t=h+[0,0,.05]
            e.head=h; e.tail=t
        for b,d in rig.items():
            if d['p']: arm.edit_bones[b].parent=arm.edit_bones[d['p']]
        bpy.ops.object.mode_set(mode='OBJECT')
        W=np.zeros((len(P),len(H['bn'])),'f4'); np.add.at(W,(H['wi'],H['wb']),H['ww'])
        s.parts=[]
        nrm=s._normals(P,np.concatenate([g('body')])); 
        tn=s._normals(P,g('helper-tights'))
        waist=s.J['spine_01'][0][2]-.005; neck=s.J['neck_01'][0][2]; ankle=s.J['foot_l'][0][2]
        eye=P[np.unique(g('helper-l-eye').ravel())]; eye=eye[(eye[:,2]>neck)]; ec=(eye.min(0)+eye.max(0))/2; s.ec=ec; er=(eye[:,2].max()-eye[:,2].min())/2
        bf=g('body'); c=np.array([P[f[f>=0]].mean(0) for f in bf])
        wristx=abs(s.J['hand_l'][0][0]); elbow=abs(s.J['lowerarm_l'][0][0])
        ax=np.abs(c[:,0])
        lim=elbow*.93 if short_sleeve else wristx*.985
        headm=(c[:,2]>neck-.035)&(ax<.14); hand=(ax>lim-.02)&(c[:,2]>waist-.2)
        foot=c[:,2]<ankle+.02
        # drop inner mouth etc is fine
        sk=s._skin(uid,skin,ec,hair)
        s._part('head',P,bf[headm|hand],W,ao,sk,sub=1)
        sh=s._part('shoe',P+nrm*.012,bf[foot],W,ao,mat(uid+'shoe',shoes,.35),sub=1); sm=sh.modifiers.new('sm','SMOOTH'); sm.factor=.5; sm.iterations=14
        tf=g('helper-tights'); tc=np.array([P[f[f>=0]].mean(0) for f in tf]); tx=np.abs(tc[:,0])
        arms=((tx>.21)&(tc[:,2]>waist-.02))|((tx>.30)&(tc[:,2]>.6))
        top=((tc[:,2]>waist-.058)|arms)&(tx<lim)&(tc[:,2]<neck+.022)
        leg=(~arms)&(tc[:,2]<waist+.03)&(tc[:,2]>ankle-.03)
        # loose fit: push clothes out, more at the hem and cuffs, with soft folds
        z=P[:,2]; fold=.5+.5*np.sin(P[:,2]*62+P[:,0]*25)*np.cos(P[:,1]*40+P[:,2]*17)
        so=P+tn*(.012+.006*fold)[:,None]; po=P+tn*(.010+.012*np.clip((.55-z)/.5,0,1)+.005*fold)[:,None]
        s._part('pants',po,tf[leg],W,ao,mat(uid+'pants',pants,.85,bump=.15,bscale=60),sub=1,solid=.006)
        s._part('shirt',so,tf[top],W,ao,mat(uid+'shirt',shirt,.8,bump=.15,bscale=60),sub=1,solid=.006)
        hx=np.unique(tf[leg][tf[leg]>=0]); q=so[hx]; q=q[np.abs(q[:,2]-(waist-.05))<.04]; q=q[np.abs(q[:,0])<.2]
        cx=(q.min(0)+q.max(0))/2; bl=cyl(1,.055,(0,cx[1],waist-.056),mat(uid+'belt',(.02,.016,.012),.35),seg=48); bl.scale=((q[:,0].max()-q[:,0].min())/2+.014,(q[:,1].max()-q[:,1].min())/2+.014,1); s._bind(bl,ao,'pelvis')
        bk=box((.05,.012,.045),(0,cx[1]-(q[:,1].max()-q[:,1].min())/2-.014,waist-.056),GOLD()); s._bind(bk,ao,'pelvis')
        if vest:
            vt=(tc[:,2]>waist-.05)&(tx<.185)&(tc[:,2]<neck-.02)
            s._part('vest',P+tn*.026,tf[vt],W,ao,mat(uid+'vest',vest,.7),sub=1,solid=.006)
        if hair is not None:
            hc=(c[:,2]>ec[2]+.02)&(((c[:,1]-ec[1])*.55+(c[:,2]-ec[2]))>.062)&(ax<.2)|((c[:,2]>ec[2]-.045)&(c[:,1]>ec[1]+.115)&(c[:,2]>neck+.06)&(ax<.2))
            s._part('hair',P+nrm*(.011+.004*np.sin(P[:,0]*300+P[:,2]*200))[:,None],bf[hc],W,ao,mat(uid+'hair',hair,.55,bump=.8,bscale=220),sub=1,solid=.008)
        for sx in (1,-1):
            e=sphere(er*1.0,(ec[0]*sx,ec[1],ec[2]),s._eye(uid),24,'eye'); s._bind(e,ao,'head')
        top_=P[np.unique(bf.ravel()[bf.ravel()>=0])][:,2].max(); s.height=top_; hy=ec[1]+.095
        if hat=='cap':
            hm=mat(uid+'hat',hatcol,.7); a=cyl(.108,.03,(0,hy,top_-.052),hm); a.scale=(.93,1.12,1)
            b=cyl(.095,.012,(0,hy-.085,top_-.05),mat(uid+'brim',tuple(x*.4 for x in hatcol),.25),rot=(R(10),0,0)); b.scale=(.95,.85,1)
            w_=cyl(.111,.05,(0,hy,top_-.035),hm); w_.scale=(.94,1.13,1); d=cyl(.115,.05,(0,hy,top_+.012),hm,r2=.142); d.scale=(.95,1.1,1)
            badge=sphere(.014,(0,hy-.128,top_-.018),GOLD(),16)
            for o in (a,b,w_,d,badge): s._bind(o,ao,'head')
        ao.location=loc; ao.rotation_euler=(0,0,R(rotz))
        for pb in ao.pose.bones: pb.rotation_mode='QUATERNION'
        s.rest={b:arm.bones[b].matrix_local.to_3x3() for b in rig}
        s.acc={}
        s.relax()
    def _normals(s,P,F):
        N=np.zeros_like(P); a=P[F[:,1]]-P[F[:,0]]; b=P[F[:,2]]-P[F[:,0]]; n=np.cross(a,b); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        for k in range(4):
            m=F[:,k]>=0; np.add.at(N,F[m,k],n[m])
        return N/(np.linalg.norm(N,axis=1)[:,None]+1e-9)
    def _part(s,name,P,F,W,ao,m,sub=0,solid=0):
        ix=np.unique(F[F>=0]); mp=np.full(len(P),-1); mp[ix]=np.arange(len(ix))
        o=mesh(name,P[ix],[[mp[i] for i in f if i>=0] for f in F],m,True)
        at=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',P[ix].astype('f4').ravel())
        bn=_H['bn']; w=W[ix]
        for b in np.where(w.max(0)>0)[0]:
            vg=o.vertex_groups.new(name=str(bn[b]))
            for i in np.where(w[:,b]>0)[0]: vg.add([int(i)],float(w[i,b]),'REPLACE')
        o.parent=ao; a=o.modifiers.new('a','ARMATURE'); a.object=ao
        if solid: d=o.modifiers.new('s','SOLIDIFY'); d.thickness=solid; d.offset=0
        if sub: d=o.modifiers.new('ss','SUBSURF'); d.levels=sub; d.render_levels=sub
        s.parts.append(o); return o
    def _bind(s,o,ao,b):
        o.parent=ao; g=o.vertex_groups.new(name=b); g.add(list(range(len(o.data.vertices))),1,'REPLACE'); a=o.modifiers.new('a','ARMATURE'); a.object=ao
    def _eye(s,uid):
        if uid+'eye' in MATS: return MATS[uid+'eye']
        m=mat(uid+'eye',(.9,.88,.85),.12); n=m.node_tree.nodes; l=m.node_tree.links; p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
        t=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Generated'],sx.inputs[0])
        r=n.new('ShaderNodeValToRGB'); cr=r.color_ramp; cr.interpolation='LINEAR'
        e=cr.elements; e[0].position=0.016; e[0].color=(.004,.004,.004,1); e[1].position=.024; e[1].color=(.10,.05,.02,1)
        for pos,c in ((.075,(.16,.08,.03,1)),(.09,(.03,.015,.01,1)),(.105,(.86,.83,.80,1))): x=e.new(pos); x.color=c
        l.new(sx.outputs['Y'],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color']); return m
    def _skin(s,uid,skin,ec,hair):
        m=mat(uid+'skin',skin,.48,sss=.12); n=m.node_tree.nodes; l=m.node_tree.links; p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
        a=n.new('ShaderNodeAttribute'); a.attribute_name='rest'; sp=n.new('ShaderNodeSeparateXYZ'); l.new(a.outputs['Vector'],sp.inputs[0])
        def M(op,x,y=None):
            q=n.new('ShaderNodeMath'); q.operation=op
            for i,v in enumerate((x,y)):
                if v is None: continue
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: l.new(v,q.inputs[i])
            return q.outputs[0]
        X=M('ABSOLUTE',sp.outputs[0]); Y=sp.outputs[1]; Z=sp.outputs[2]
        def blob(cx,cz,rx,rz,soft=.35,ymax=ec[1]+.02,arch=0):
            dx=M('DIVIDE',M('SUBTRACT',X,cx),rx); zz=M('SUBTRACT',Z,cz)
            if arch: zz=M('ADD',zz,M('MULTIPLY',M('MULTIPLY',dx,dx),arch))
            dz=M('DIVIDE',zz,rz); d=M('SQRT',M('ADD',M('MULTIPLY',dx,dx),M('MULTIPLY',dz,dz)))
            k=n.new('ShaderNodeMapRange'); k.inputs[1].default_value=1-soft; k.inputs[2].default_value=1+soft; k.inputs[3].default_value=1; k.inputs[4].default_value=0; l.new(d,k.inputs[0])
            return M('MULTIPLY',k.outputs[0],M('LESS_THAN',Y,ymax))
        cur=None
        def mix(f,c,strength):
            nonlocal cur
            q=n.new('ShaderNodeMixRGB'); l.new(M('MULTIPLY',f,strength),q.inputs[0])
            if cur is None: q.inputs[1].default_value=(*skin,1)
            else: l.new(cur,q.inputs[1])
            q.inputs[2].default_value=(*c,1); cur=q.outputs[0]
        e0=float(ec[0]); ez=float(ec[2])
        mix(blob(e0+.012,ez-.045,.022,.018,.9),(skin[0]*1.0,skin[1]*.62,skin[2]*.55),.5)      # cheeks
        mix(blob(0,ez-.079,.027,.0085,.35),(skin[0]*.72,skin[1]*.42,skin[2]*.40),.75)          # lips
        bc=tuple(x*1.0 for x in (hair or (.05,.035,.025)))
        mix(blob(e0+.003,ez+.0245,.0245,.0042,.45,arch=.006),bc,.92)                             # brows
        l.new(cur,p.inputs['Base Color']); return m
    # posing: rotations about world axes of the rest pose (character faces -Y; its left is +X)
    def rot(s,bone,axis,deg,f=None,add=True):
        q=Quaternion(Vector(axis),R(deg)); k=bone
        if add and k in s.acc: q=q@s.acc[k]
        if f is None: s.acc[k]=q
        B=s.rest[bone]; pb=s.arm.pose.bones[bone]; pb.rotation_quaternion=(B.inverted()@q.to_matrix()@B).to_quaternion()
        if f is not None: pb.keyframe_insert('rotation_quaternion',frame=f)
    def relax(s):
        for sd,k in (('l',1),('r',-1)):
            s.rot('upperarm_'+sd,(0,1,0),43*k); s.rot('lowerarm_'+sd,(0,1,0),5*k); s.rot('lowerarm_'+sd,(1,0,0),-14)
            for fg in ('index','middle','ring','pinky'):
                for j in ('01','02'): s.rot(f'{fg}_{j}_{sd}',(0,1,0),14*k)
    def key(s,bone,pts):
        """pts [(frame,(ax),deg)] eased; relative to current pose"""
        for a,b in zip(pts,pts[1:]):
            for f in range(int(a[0]),int(b[0])+1):
                k=ease((f-a[0])/max(1,b[0]-a[0])); s.rot(bone,a[1],a[2]+(b[2]-a[2])*k,f)
    def walk(s,f0,f1,speed=1.15,period=26,amp=1.0,arms=True):
        """walks along its facing direction; caller sets start location"""
        o=s.arm; l0=o.location.copy(); d=Vector((math.sin(o.rotation_euler.z),-math.cos(o.rotation_euler.z),0))
        for f in range(f0,f1+1):
            p=2*math.pi*(f-f0)/period
            o.location=l0+d*speed*(f-f0)/FPS+Vector((0,0,.018*math.cos(2*p)-.018)); o.keyframe_insert('location',frame=f)
            for sd,ph in (('l',0),('r',math.pi)):
                a=math.sin(p+ph); kn=max(0,math.sin(p+ph+1.9))
                s.rot('thigh_'+sd,(1,0,0),-26*amp*a,f); s.rot('calf_'+sd,(1,0,0),(8+46*kn)*amp,f); s.rot('foot_'+sd,(1,0,0),(-6+14*max(0,-a))*amp*.7,f)
                if arms: s.rot('upperarm_'+sd,(1,0,0),22*amp*a,f); s.rot('lowerarm_'+sd,(1,0,0),-10,f)
def text3d(txt,loc,size,m,rot=(R(90),0,0),ext=.01,font=None):
    c=bpy.data.curves.new('t','FONT'); c.body=txt; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'; c.bevel_depth=ext*.15
    c.font=bpy.data.fonts.load(font or HERE+'/../../fonts/Inter-Black.otf'); o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m); return o
