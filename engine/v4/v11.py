import bpy,math,sys,os,time,json
import numpy as np
from mathutils import Vector
import mesh6 as mesh
R=.172; JX=dict(air=0.,wa=2.,gy=4.,ho=6.,pi=8.); NN=dict(air=52,wa=52,gy=52,ho=52,pi=52); MESH=dict(wa='wa',gy='gy',ho='ho',pi='ho')
ball={n:[float(x) for x in open(f'out/{n}_ball.txt')] for n in JX}
def setup(w=540,h=960,spp=10):
    global S,D,glass,mats,cam,camo,tgt,B,liq
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; D=bpy.data; S.render.fps=24
    def mat(n,**k):
        m=D.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
        return m
    def liquid(n,col,dens,ior):
        m=mat(n,Base_Color=(1,1,1,1),Roughness=0.0,IOR=ior,Transmission_Weight=1.0); t=m.node_tree; a=t.nodes.new('ShaderNodeVolumeAbsorption'); a.inputs['Color'].default_value=(*col,1); a.inputs['Density'].default_value=dens
        t.links.new(a.outputs[0],next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL').inputs['Volume']); return m
    glass=mat('glass',Base_Color=(1,1,1,1),Roughness=0.0,IOR=1.30,Transmission_Weight=1.0)
    W_=liquid('water',(.42,.76,1),1.1,1.333); GY=liquid('gly',(.93,.97,1.),.35,1.47); HO=liquid('honey',(1,.50,.03),1.35,1.36)
    PI=mat('pitch',Base_Color=(.008,.007,.006,1),Roughness=.16,Coat_Weight=.35,Coat_Roughness=.10); t=PI.node_tree; p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; bm=t.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=.08; t.links.new(nz.outputs['Fac'],bm.inputs['Height']); t.links.new(bm.outputs[0],p.inputs['Normal'])
    mats=dict(wa=W_,gy=GY,ho=HO,pi=PI)
    ST=mat('steel',Base_Color=(.86,.87,.9,1),Metallic=1.0,Roughness=.12)
    hole=mat('hole',Base_Color=(.01,.01,.01,1),Roughness=.6)
    def lathe(n,prof,m,x,seg=96):
        v=[];f=[]
        for r,z in prof:
            for i in range(seg): a=2*math.pi*i/seg; v.append((r*math.cos(a),r*math.sin(a),z))
        for j in range(len(prof)-1):
            for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
        me=D.meshes.new(n); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(f)); o=D.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m); o.location.x=x; return o
    GP=[(0.001,0),(.48,0),(.515,.03),(.522,.08),(.522,1.42),(.511,1.435),(.5,1.42),(.5,.1),(.47,.06),(0.001,.06)]
    liq={}
    for n,x in JX.items():
        jr=lathe('jar_'+n,GP,glass,x); jr.visible_shadow=False; liq[n]=D.objects.new('L_'+n,D.meshes.new('e')); S.collection.objects.link(liq[n]); liq[n].location.x=x; liq[n].visible_shadow=False  # v10: lights reach the ball through glass and water (no refractive caustics in Cycles), so the ball keeps its colour under water
    B={}
    for n,x in JX.items():
        bpy.ops.mesh.primitive_uv_sphere_add(radius=R,segments=96,ring_count=48,location=(x,0,3)); b=bpy.context.object; b.data.materials.append(ST); bpy.ops.object.shade_smooth(); B[n]=b
    # floor that fades into the sky gradient
    fm=mat('floor',Base_Color=(.02,.17,.21,1),Roughness=.18); t=fm.node_tree; out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL'); p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    g=t.nodes.new('ShaderNodeNewGeometry'); l=t.nodes.new('ShaderNodeVectorMath'); l.operation='DISTANCE'; l.inputs[1].default_value=(0,0,0); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=3.2; mr.inputs[2].default_value=9; mr.interpolation_type='SMOOTHSTEP'
    tr=t.nodes.new('ShaderNodeBsdfTransparent'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Position'],l.inputs[0]); t.links.new(l.outputs['Value'],mr.inputs[0]); t.links.new(mr.outputs[0],mx.inputs[0]); t.links.new(p.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(fm)
    wd=D.worlds.new('w'); S.world=wd; wd.use_nodes=True; t=wd.node_tree; bg=next((x for x in t.nodes if x.type=='BACKGROUND'),None) or t.nodes.new('ShaderNodeBackground'); wo=next((x for x in t.nodes if x.type=='OUTPUT_WORLD'),None) or t.nodes.new('ShaderNodeOutputWorld'); t.links.new(bg.outputs[0],wo.inputs[0])
    tc=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); rp=t.nodes.new('ShaderNodeValToRGB'); mp=t.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; mp.inputs[2].default_value=1
    t.links.new(tc.outputs['Generated'],sp.inputs[0]); t.links.new(sp.outputs['Z'],mp.inputs[0]); t.links.new(mp.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],bg.inputs[0])
    e=rp.color_ramp.elements; e[0].position=.30; e[0].color=(.01,.16,.20,1); e[1].position=.95; e[1].color=(.10,.30,.45,1)
    for q,c in ((.44,(.02,.30,.34,1)),(.505,(1.0,.33,.05,1)),(.56,(1.0,.20,.10,1)),(.66,(.10,.20,.34,1))): k=e.new(q); k.color=c
    bg.inputs[1].default_value=1.15
    global FP,FD,RE; FP=p; FD=l; RE=sorted(rp.color_ramp.elements,key=lambda q:q.position)
    def area(loc,tg,size,en,col,cam=True):
        L=D.lights.new('a','AREA'); L.energy=en; L.size=size; L.color=col; o=D.objects.new('a',L); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_transmission=False; return o
    for x in JX.values(): area((x-1.9,-2.2,3.4),(x,0,.9),1.3,170,(1,.96,.9)); q=area((x+1.5,2.0,2.3),(x,0,.9),.9,190,(1,.7,.42)); q.visible_glossy=False
    cam=D.cameras.new('c'); camo=D.objects.new('c',cam); S.collection.objects.link(camo); S.camera=camo; cam.dof.use_dof=True
    S.render.engine='CYCLES'; y=S.cycles; y.device='CPU'; y.samples=spp; y.use_denoising=True; y.max_bounces=10; y.transmission_bounces=10; y.glossy_bounces=4; y.diffuse_bounces=1; y.transparent_max_bounces=8; y.sample_clamp_indirect=5; y.caustics_refractive=False; y.caustics_reflective=False; y.use_adaptive_sampling=True; y.adaptive_threshold=.06; S.render.use_persistent_data=True
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'
    try: S.view_settings.look='AgX - High Contrast'
    except Exception: pass
cur={}
def put(n,f):
    if n=='air': return
    f=max(0,min(f,len(ball[n])-1))
    if n=='pi': f=0
    if cur.get(n)==f: return
    V,T=mesh.load(MESH[n],f,NN[n]); me=D.meshes.new('L'); me.from_pydata(V.tolist(),[],T.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mats[n]); o=liq[n].data; liq[n].data=me; D.meshes.remove(o); cur[n]=f
# palettes: floor, then 6 sky colours (nadir, below, horizon, above, high, zenith)
PAL={0.:((.50,.53,.58),(.48,.52,.58),(.62,.68,.78),(.45,.53,.72),(.25,.32,.50),(.14,.18,.32),(.07,.09,.20)),
 2.:((.46,.55,.66),(.44,.54,.68),(.55,.72,.92),(.30,.56,.95),(.10,.34,.80),(.08,.22,.55),(.04,.10,.38)),
 4.:((.46,.60,.56),(.44,.60,.56),(.60,.85,.82),(.50,.90,.85),(.10,.60,.65),(.03,.30,.38),(.02,.15,.25)),
 6.:((.66,.56,.46),(.64,.54,.44),(.85,.72,.55),(.98,.64,.30),(.70,.30,.10),(.38,.12,.06),(.18,.05,.04)),
 8.:((.62,.58,.54),(.60,.56,.52),(.80,.70,.62),(.85,.48,.30),(.45,.16,.10),(.20,.06,.05),(.09,.03,.03)),}
def tint(x):
    k=sorted(PAL); x=max(k[0],min(k[-1],x)); i=min(int(x//2),len(k)-2); t=(x-k[i])/2; t=t*t*(3-2*t)
    c=[tuple(a*(1-t)+b*t for a,b in zip(u,w)) for u,w in zip(PAL[k[i]],PAL[k[i+1]])]
    FP.inputs['Base Color'].default_value=(*c[0],1); FD.inputs[1].default_value=(x,0,0)
    for e,q in zip(RE,c[1:]): e.color=(*q,1)
def look(pos,tg,lens,fstop,focus=None):
    tint(tg[0])
    camo.location=pos; camo.rotation_euler=(Vector(tg)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.dof.focus_distance=(Vector(focus or tg)-Vector(pos)).length; cam.dof.aperture_fstop=fstop
def shoot(out): S.render.filepath=out; bpy.ops.render.render(write_still=True)
