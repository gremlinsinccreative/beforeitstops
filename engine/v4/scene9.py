"""Before It Stops #9 (28 Dec 2026): quicksand, struggle or stay still? Blender Cycles scene.
python3 scene9.py W H SPP OUTDIR f0 f1 [step]   or   ... list 0,30,60
Depths from phys9.py (MakeHuman base, body 1 g/ml in quicksand 2 g/ml -> half the volume under = 1.06 m)."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import Euler

DEEP = 1.06      # half-volume depth (phys9.py)
SHIN = 0.30      # first sink on stepping in
RISE = 0.12      # after waiting and wriggling (Nature 2005: buoyancy brings you up; depth shown is illustrative)

def sand_mat(name, col, rough, wet=0.):
    m = mat(name, col, rough, noise=.35, nscale=3.0, bump=.12, bscale=14, spec=.25 + wet)
    return m

def qs_mat():
    m = mat('qs', (.27, .20, .12), .42, noise=.45, nscale=4, bump=.10, bscale=22, spec=.45)
    n = m.node_tree.nodes; l = m.node_tree.links; p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    tc = n.new('ShaderNodeTexCoord'); vl = n.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; l.new(tc.outputs['Object'], vl.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 1.1; mr.inputs[2].default_value = 2.1; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0
    l.new(vl.outputs['Value'], mr.inputs[0]); l.new(mr.outputs[0], p.inputs['Alpha']); return m

def sky():
    w = bpy.context.scene.world; n = w.node_tree.nodes; l = w.node_tree.links; bg = n.get('Background')
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Window'], sp.inputs[0])
    cr = n.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = .45; e[0].color = (1.0, .78, .58, 1); e[1].position = 1.0; e[1].color = (.22, .38, .70, 1)
    l.new(sp.outputs['Y'], cr.inputs[0]); l.new(cr.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8

def build():
    new_scene((.42, .55, .78), .55); sky()
    # sky gradient via world: simple sky colour + low warm sun
    sun((R(74), 0, R(200)), 3.2, (1, .86, .66), 3)
    area((-3.5, -4.0, 3.0), (0, 0, .6), 260, 3.0, (.75, .85, 1.0))
    area((3.0, 2.5, 2.2), (0, 0, 1.0), 180, 1.5, (1, .8, .6))     # rim light from behind
    # tidal flat
    flat = box((80, 80, .2), (0, 10, -.1), sand_mat('sand', (.50, .38, .24), .9))
    flat.visible_shadow = True
    # quicksand patch: darker, wetter, shinier disc
    qs = cyl(2.1, .004, (0, 0, .002), qs_mat(), seg=96)
    qs.scale = (1.0, .82, 1)
    # puddles
    # sea far away
    box((300, 120, .1), (0, 85, .02), mat('sea', (.06, .12, .18), .06, bump=.06, bscale=2, spec=1))
    # slurry ring that follows the body at the surface
    rm = mat('slurry', (.16, .12, .08), .22, bump=.25, bscale=40, spec=.6)
    n = rm.node_tree.nodes; l = rm.node_tree.links; p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    tc = n.new('ShaderNodeTexCoord'); vl = n.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; l.new(tc.outputs['Object'], vl.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .2; mr.inputs[2].default_value = .36; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0
    l.new(vl.outputs['Value'], mr.inputs[0]); l.new(mr.outputs[0], p.inputs['Alpha'])
    ring = cyl(.36, .004, (0, 0, .006), rm, seg=64)
    ring.scale = (1, .8, 1)
    h = Human('man', loc=(0, 2.2, 0), rotz=0, shirt=(.80, .30, .06), pants=(.08, .10, .17), skin=(.70, .45, .32),
              hair=(.05, .035, .02), short_sleeve=True, uid='m')
    return h, ring

def Q(axes):
    q = Quaternion()
    for ax, d in axes: q = Quaternion(Vector(ax), R(d)) @ q
    return q

def pose(h, bone, axes, f):
    q = Q(axes)
    if bone in h.acc: q = q @ h.acc[bone]
    B = h.rest[bone]; pb = h.arm.pose.bones[bone]
    pb.rotation_quaternion = (B.inverted() @ q.to_matrix() @ B).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)

def smooth(x): return ease(x)

def animate(h, ring):
    o = h.arm
    # --- hook: walk in 0-46, step into quicksand, sink to the shin by 58
    h.walk(0, 44, speed=1.15, period=22, amp=.9)
    end = Vector((0, 2.2 - 1.15 * 44 / FPS, 0))
    T = []   # (frame, x, y, z) body path
    for f in range(45, 470):
        if f < 46: z = 0
        if f <= 60: z = -SHIN * smooth((f - 40) / 18)
        elif f <= 175: z = -SHIN - (DEEP - SHIN) * (1 - (1 - (f - 60) / 115) ** 2.2) + .025 * math.sin(f * .9) * (1 - (f - 60) / 115)
        elif f <= 255: z = -DEEP
        elif f <= 270: z = -SHIN
        elif f <= 400: z = -SHIN + (SHIN - RISE) * smooth((f - 270) / 130)
        else: z = -RISE
        T.append((f, z))
    for f in range(30, 46):  # sink starts during last steps
        o.location.z = -SHIN * smooth((f - 40) / 18) if f > 40 else 0
    for f, z in T:
        o.location = (end.x, end.y, z); o.keyframe_insert('location', frame=f)
    # sink during the last walk frames too
    for f in range(40, 45):
        fc = o.animation_data.action
    # --- legs neutral after walking
    for sd in ('l', 'r'):
        for f in (46, 470):
            pose(h, 'thigh_' + sd, [], f); pose(h, 'calf_' + sd, [], f); pose(h, 'foot_' + sd, [], f)
    # --- arms / torso
    for f in range(45, 61):   # surprise: arms out, look down
        k = smooth((f - 45) / 15)
        for sd, s in (('l', 1), ('r', -1)):
            pose(h, 'upperarm_' + sd, [((0, 1, 0), -38 * s * k), ((1, 0, 0), 10 * k)], f); pose(h, 'lowerarm_' + sd, [((1, 0, 0), -25 * k)], f)
        pose(h, 'neck_01', [((1, 0, 0), 14 * k)], f); pose(h, 'spine_02', [], f)
    for f in range(61, 256):  # STRUGGLE: flailing, twisting, pulling legs
        u = (f - 61) / 195; tire = 1 - .55 * smooth((f - 175) / 80)
        a = math.sin(f * .62); b = math.sin(f * .62 + 1.9); c = math.sin(f * .41)
        for sd, s, ph in (('l', 1, 0), ('r', -1, 2.4)):
            w = math.sin(f * .62 + ph)
            pose(h, 'upperarm_' + sd, [((0, 1, 0), (-55 - 35 * w) * s * tire), ((1, 0, 0), (25 * math.sin(f * .37 + ph)) * tire)], f)
            pose(h, 'lowerarm_' + sd, [((1, 0, 0), (-35 - 30 * math.sin(f * .62 + ph + 1)) * tire)], f)
            pose(h, 'thigh_' + sd, [((1, 0, 0), (-14 * math.sin(f * .5 + ph)) * tire)], f)
        pose(h, 'spine_02', [((0, 0, 1), 14 * c * tire), ((1, 0, 0), 6 * b * tire)], f)
        pose(h, 'neck_01', [((1, 0, 0), 10 + 6 * a * tire), ((0, 0, 1), -8 * c)], f)
    for f in range(256, 271):  # reset pose for round 2 (comp cuts here with a rewind)
        for sd, s in (('l', 1), ('r', -1)):
            pose(h, 'upperarm_' + sd, [((0, 1, 0), -38 * s), ((1, 0, 0), 10)], f); pose(h, 'lowerarm_' + sd, [((1, 0, 0), -25)], f)
            pose(h, 'thigh_' + sd, [], f)
        pose(h, 'spine_02', [], f); pose(h, 'neck_01', [((1, 0, 0), 14)], f)
    for f in range(271, 470):  # STAY STILL: arms out wide and calm, slow small leg wriggle
        k = smooth((f - 271) / 40)
        for sd, s, ph in (('l', 1, 0), ('r', -1, 1.6)):
            pose(h, 'upperarm_' + sd, [((0, 1, 0), (-38 - 30 * k) * s), ((1, 0, 0), 10 - 10 * k)], f)
            pose(h, 'lowerarm_' + sd, [((1, 0, 0), -25 + 15 * k)], f)
            wig = 5 * math.sin(f * .28 + ph) if f < 400 else 0
            pose(h, 'thigh_' + sd, [((1, 0, 0), wig)], f); pose(h, 'calf_' + sd, [((1, 0, 0), max(0, wig) * 1.4)], f)
        pose(h, 'spine_02', [((1, 0, 0), -4 * k)], f); pose(h, 'neck_01', [((1, 0, 0), 14 - 12 * smooth((f - 300) / 40))], f)
    # slurry ring: grows with depth, wobbles while struggling
    for f in range(0, 470):
        z = o.location.z if False else None
    return end

def ring_keys(ring, h):
    sc = bpy.context.scene
    for f in range(0, 470):
        sc.frame_set(f); z = h.arm.location.z
        on = 1 if z < -.02 else 0
        s = (.55 + .75 * min(1, -z / DEEP)) * on + .001
        wob = (.06 * math.sin(f * 1.3)) if 61 <= f < 256 else 0
        ring.scale = (s * (1 + wob), s * .8 * (1 - wob), 1); ring.location = (h.arm.location.x, h.arm.location.y, .012)
        ring.keyframe_insert('scale', frame=f); ring.keyframe_insert('location', frame=f)

def cam(end):
    c = bpy.data.cameras.new('c'); c.lens = 30; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 2000
    o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    y = end.y
    K = [(0, (.9, y - 4.4, 1.55), (0, y + .9, .95)),
         (58, (1.1, y - 3.4, 1.25), (0, y, .75)),
         (175, (.75, y - 2.3, .75), (0, y, .25)),
         (255, (.55, y - 2.0, .62), (0, y, .20)),
         (256, (-1.2, y - 3.2, 1.3), (0, y, .8)),
         (400, (-.8, y - 2.7, 1.1), (0, y, .75)),
         (469, (-.3, y - 7.5, 3.6), (0, y + 3.0, .6))]
    pq = None
    for f in range(0, 470):
        for a, b in zip(K, K[1:]):
            if f <= b[0]: k = ease((f - a[0]) / max(1, b[0] - a[0])); break
        l = Vector(a[1]).lerp(Vector(b[1]), k); t = Vector(a[2]).lerp(Vector(b[2]), k)
        if 61 <= f < 200: l += Vector((math.sin(f * .7) * .006, 0, math.sin(f * .9) * .006))
        o.location = l; aim(o, t)
        if pq is not None and pq.dot(o.rotation_quaternion) < 0: o.rotation_quaternion.negate()
        pq = o.rotation_quaternion.copy(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)

if __name__ == '__main__':
    W, Hh, spp, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if sys.argv[5] == 'list': frames = [int(x) for x in sys.argv[6].split(',')]
    else: frames = list(range(int(sys.argv[5]), int(sys.argv[6]) + 1, int(sys.argv[7]) if len(sys.argv) > 7 else 1))
    h, ring = build(); end = animate(h, ring); ring_keys(ring, h); cam(end)
    setup_render(W, Hh, spp); s = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    for f in frames:
        p = f'{out}/f{f:05d}.jpg'
        if os.path.exists(p): continue
        t = time.time(); s.frame_set(f); s.render.filepath = p[:-4] + '_t.jpg'; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '_t.jpg', p)
        print('F', f, round(time.time() - t, 1), flush=True)
