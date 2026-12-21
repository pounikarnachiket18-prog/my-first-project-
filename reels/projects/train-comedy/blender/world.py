"""Indian countryside railway environment: fields, double line, OHE, trees, village, sky."""
import math
import random

import bmesh
import bpy
from mathutils import Vector, noise

import lib
from lib import box, cyl, empty, mat, sphere
from spec import GAUGE, RAIL_TOP

TRACK_Y = (0.0, -5.3)      # our line, the other line
X0, X1 = -1100.0, 600.0     # track extent
SUN_ELEV = 12.5
SUN_AZ = 58.0              # degrees, direction TO the sun (0 = +x, 90 = +y)


def sun_dir():
    e, a = math.radians(SUN_ELEV), math.radians(SUN_AZ)
    return Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))


def sky_and_sun():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(SUN_ELEV)
    # Blender's sky: rotation 0 puts the sun toward -Y; rotate to match our azimuth
    sky.sun_rotation = math.radians(SUN_AZ - 270.0)
    sky.sun_disc = True
    sky.sun_intensity = 0.6
    sky.air_density = 1.3
    sky.aerosol_density = 1.8
    nt.links.new(sky.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.16
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 6.5
    sun.color = (1.0, 0.7, 0.45)
    sun.angle = math.radians(1.2)
    so = bpy.data.objects.new("Sun", sun)
    lib.link(so)
    so.rotation_euler = (-sun_dir()).to_track_quat("-Z", "Y").to_euler()
    return so


# ------------------------------------------------------------------ ground
FLAT_SPOTS = []     # (x, y, radius) kept flat (office, village)


def terrain_z(x, y):
    d = abs(y + 2.6)
    k = min(1.0, max(0.0, (d - 70) / 300))
    for (fx, fy, fr) in FLAT_SPOTS:
        dd = math.hypot(x - fx, y - fy)
        k *= min(1.0, max(0.0, (dd - fr) / (fr * 0.8)))
    z = k * (noise.noise(Vector((x / 260, y / 260, 0.3))) * 9 +
             noise.noise(Vector((x / 70, y / 70, 1.7))) * 2)
    return z - 0.02


def ground():
    n = 140
    size = 3200.0
    verts, faces = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -size / 2 + size * i / n - 200
            y = -size / 2 + size * j / n
            verts.append((x, y, terrain_z(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            faces.append((a, a + 1, a + n + 2, a + n + 1))
    o = lib.mesh_from_pydata("Ground", verts, faces, smooth=True)
    o.data.materials.append(field_material())
    return o


def field_material():
    m = bpy.data.materials.new("fields")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.2
    tc = N.new("ShaderNodeTexCoord")
    # distort coordinates a bit so field borders aren't perfect polygons
    dn = N.new("ShaderNodeTexNoise"); dn.inputs["Scale"].default_value = 0.02
    L.new(tc.outputs["Object"], dn.inputs["Vector"])
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "MULTIPLY_ADD"
    L.new(dn.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (14, 14, 0)
    L.new(tc.outputs["Object"], vm.inputs[2])
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.018
    vor.feature = "F1"
    L.new(vm.outputs[0], vor.inputs["Vector"])
    sepc = N.new("ShaderNodeSeparateColor")
    L.new(vor.outputs["Color"], sepc.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    pal = [(0.0, (0.07, 0.2, 0.03)), (0.16, (0.16, 0.3, 0.04)), (0.30, (0.75, 0.55, 0.02)),
           (0.40, (0.10, 0.25, 0.04)), (0.52, (0.30, 0.19, 0.09)), (0.62, (0.05, 0.16, 0.03)),
           (0.74, (0.80, 0.60, 0.03)), (0.84, (0.20, 0.33, 0.06)), (0.93, (0.36, 0.30, 0.10))]
    els = ramp.color_ramp.elements
    els[0].position = pal[0][0]; els[0].color = pal[0][1] + (1,)
    els[1].position = pal[1][0]; els[1].color = pal[1][1] + (1,)
    for p, c in pal[2:]:
        e = els.new(p); e.color = c + (1,)
    L.new(sepc.outputs[0], ramp.inputs["Fac"])
    # crop rows (wave) per field, oriented by cell
    wave = N.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 0.9
    wave.inputs["Distortion"].default_value = 1.5
    L.new(tc.outputs["Object"], wave.inputs["Vector"])
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 0.6
    fine.inputs["Detail"].default_value = 10
    L.new(tc.outputs["Object"], fine.inputs["Vector"])
    mixv = N.new("ShaderNodeMix"); mixv.data_type = "RGBA"; mixv.blend_type = "MULTIPLY"
    mixv.inputs["Factor"].default_value = 0.35
    L.new(ramp.outputs["Color"], lib.mixin(mixv, "A"))
    L.new(fine.outputs["Color"], lib.mixin(mixv, "B"))
    # track-side verge: dry grass/dirt near the line
    sepxyz = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sepxyz.inputs[0])
    absy = N.new("ShaderNodeMath"); absy.operation = "ABSOLUTE"
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = 2.65
    L.new(sepxyz.outputs[1], add.inputs[0]); L.new(add.outputs[0], absy.inputs[0])
    vr = N.new("ShaderNodeMapRange")
    L.new(absy.outputs[0], vr.inputs["Value"])
    vr.inputs["From Min"].default_value = 14; vr.inputs["From Max"].default_value = 26
    vr.inputs["To Min"].default_value = 1; vr.inputs["To Max"].default_value = 0
    verge = N.new("ShaderNodeMix"); verge.data_type = "RGBA"
    L.new(vr.outputs["Result"], verge.inputs["Factor"])
    L.new(lib.mixin(mixv, "R"), lib.mixin(verge, "A"))
    gn = N.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 1.2
    gn.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], gn.inputs["Vector"])
    gr = N.new("ShaderNodeValToRGB")
    gr.color_ramp.elements[0].color = (0.13, 0.085, 0.05, 1)
    gr.color_ramp.elements[0].position = 0.3
    gr.color_ramp.elements[1].color = (0.36, 0.25, 0.14, 1)
    gr.color_ramp.elements[1].position = 0.7
    L.new(gn.outputs["Fac"], gr.inputs["Fac"])
    L.new(gr.outputs["Color"], lib.mixin(verge, "B"))
    L.new(lib.mixin(verge, "R"), b.inputs["Base Color"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.03
    peb = N.new("ShaderNodeTexVoronoi"); peb.inputs["Scale"].default_value = 18
    L.new(tc.outputs["Object"], peb.inputs["Vector"])
    grit = N.new("ShaderNodeTexNoise"); grit.inputs["Scale"].default_value = 60
    grit.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], grit.inputs["Vector"])
    pb = N.new("ShaderNodeMath"); pb.operation = "SUBTRACT"; pb.inputs[0].default_value = 1.0
    L.new(peb.outputs["Distance"], pb.inputs[1])
    pg = N.new("ShaderNodeMath"); pg.operation = "ADD"
    L.new(pb.outputs[0], pg.inputs[0]); L.new(grit.outputs["Fac"], pg.inputs[1])
    pv = N.new("ShaderNodeMath"); pv.operation = "MULTIPLY"
    L.new(pg.outputs[0], pv.inputs[0]); L.new(vr.outputs["Result"], pv.inputs[1])
    bmx0 = N.new("ShaderNodeMath"); bmx0.operation = "ADD"
    L.new(wave.outputs["Fac"], bmx0.inputs[0]); L.new(fine.outputs["Fac"], bmx0.inputs[1])
    bmx = N.new("ShaderNodeMath"); bmx.operation = "ADD"
    L.new(bmx0.outputs[0], bmx.inputs[0]); L.new(pv.outputs[0], bmx.inputs[1])
    L.new(bmx.outputs[0], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], b.inputs["Normal"])
    lib.add_haze(m, start=40, end=1400, amount=0.8)
    return m


def ballast_height(y):
    """Ground/ballast surface height at lateral offset y (for characters & props)."""
    yc = y + 2.65
    top = 0.36
    half_top = 5.9
    half_bot = 7.3
    a = abs(yc)
    if a <= half_top:
        return top
    if a >= half_bot:
        return 0.0
    return top * (half_bot - a) / (half_bot - half_top)


def track():
    ballast_m = bpy.data.materials.new("ballast")
    ballast_m.use_nodes = True
    nt = ballast_m.node_tree
    b = nt.nodes["Principled BSDF"]
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 12
    vor.feature = "F1"
    tcb = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tcb.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
    ramp.color_ramp.elements[1].color = (0.24, 0.215, 0.19, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3
    nt.links.new(tcb.outputs["Object"], nz.inputs["Vector"])
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MULTIPLY"
    mixc.inputs["Factor"].default_value = 0.5
    nt.links.new(ramp.outputs["Color"], lib.mixin(mixc, "A"))
    nt.links.new(nz.outputs["Color"], lib.mixin(mixc, "B"))
    nt.links.new(lib.mixin(mixc, "R"), b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(vor.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.9
    lib.add_haze(ballast_m, start=40, end=1400, amount=0.8)
    yc = -2.65
    L_ = X1 - X0
    xc = (X0 + X1) / 2
    verts = [(X0, yc - 7.3, 0), (X0, yc - 5.9, 0.36), (X0, yc + 5.9, 0.36), (X0, yc + 7.3, 0),
             (X1, yc - 7.3, 0), (X1, yc - 5.9, 0.36), (X1, yc + 5.9, 0.36), (X1, yc + 7.3, 0)]
    faces = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)]
    bal = lib.mesh_from_pydata("Ballast", verts, faces, ballast_m)
    # sleepers via array
    conc = mat("concrete", (0.48, 0.46, 0.43), rough=0.8, bump=(25, 0.3), haze=True)
    steel = mat("railsteel", (0.36, 0.33, 0.3), rough=0.35, metal=1.0, haze=True)
    for k, ty in enumerate(TRACK_Y):
        sl = box("Sleepers%d" % k, (0.25, 2.75, 0.2), (X0 + 1, ty, 0.395), conc, bevel=0.02, segs=1)
        arr = sl.modifiers.new("arr", "ARRAY")
        arr.count = int((L_ - 2) / 0.6)
        arr.relative_offset_displace = (0.6 / 0.25, 0, 0)
        for s in (1, -1):
            y = ty + s * GAUGE / 2
            # rail profile: foot, web, head
            prof = [(-0.07, 0.0), (0.07, 0.0), (0.07, 0.015), (0.012, 0.03), (0.012, 0.11),
                    (0.036, 0.12), (0.036, 0.155), (-0.036, 0.155), (-0.036, 0.12),
                    (-0.012, 0.11), (-0.012, 0.03), (-0.07, 0.015)]
            bm = bmesh.new()
            r0 = [bm.verts.new((X0, y + py, RAIL_TOP - 0.155 + pz)) for (py, pz) in prof]
            r1 = [bm.verts.new((X1, y + py, RAIL_TOP - 0.155 + pz)) for (py, pz) in prof]
            n = len(prof)
            for i in range(n):
                bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
            bm.faces.new(r0); bm.faces.new(list(reversed(r1)))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new("rail")
            bm.to_mesh(me); bm.free()
            ro = lib._finish("Rail%d%d" % (k, s), me, steel)
    return bal


def ohe():
    galv = mat("galv", (0.5, 0.52, 0.53), rough=0.45, metal=0.9, haze=True)
    wire = mat("wire", (0.25, 0.18, 0.12), rough=0.4, metal=1.0, haze=True)
    insul = mat("ohe_ins", (0.6, 0.35, 0.2), rough=0.3, coat=0.5, haze=True)
    col = lib.coll("OHE_mast_proto")
    proto = []
    # mast (I-section approximated) + cantilever for one track
    m1 = box("mast", (0.28, 0.22, 9.2), (0, 0, 4.6), galv, coll_=col)
    arm = cyl("cant", 0.04, 4.2, (0, -2.0, 7.4), galv, axis="Y", coll_=col)
    arm2 = cyl("cant2", 0.035, 4.6, (0, -2.0, 6.8), galv, rot=(math.radians(82), 0, 0), coll_=col)
    ins = cyl("ins", 0.06, 0.5, (0, -0.2, 7.4), insul, axis="Y", coll_=col)
    reg = cyl("reg", 0.025, 1.0, (0, -3.4, 6.9), galv, rot=(math.radians(70), 0, 0), coll_=col)
    base = box("mbase", (0.7, 0.7, 0.5), (0, 0, 0.25), mat("concrete"), coll_=col)
    col.hide_render = False
    # exclude prototype collection from view layer
    lc = bpy.context.view_layer.layer_collection.children.get(col.name)
    if lc:
        lc.exclude = True
    spacing = 58.0
    x = X0 + 10
    i = 0
    while x < X1 - 10:
        for ty, side in ((TRACK_Y[0], 1), (TRACK_Y[1], -1)):
            inst = bpy.data.objects.new("Mast%d_%d" % (i, side), None)
            inst.instance_type = "COLLECTION"
            inst.instance_collection = col
            inst.location = (x + (0 if side > 0 else 29), ty + side * 3.6, 0)
            inst.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
            lib.link(inst)
        x += spacing
        i += 1
    # contact + messenger wires (slight zig-zag ignored)
    for ty in TRACK_Y:
        cyl("contact_%d" % int(ty), 0.011, X1 - X0, ((X0 + X1) / 2, ty, RAIL_TOP + 6.15), wire,
            axis="X", verts=8)
        cyl("messenger_%d" % int(ty), 0.013, X1 - X0, ((X0 + X1) / 2, ty, RAIL_TOP + 7.3), wire,
            axis="X", verts=8)
    # field-side low-tension poles with sagging wires (village feel)
    wood = mat("pole", (0.33, 0.3, 0.27), rough=0.8, haze=True)
    xs = [X0 + 40 + k * 45 for k in range(int((X1 - X0 - 80) / 45))]
    prev = None
    for k, xx in enumerate(xs):
        p = cyl("ltpole%d" % k, 0.12, 8.5, (xx, 34, 4.25), wood, verts=10)
        box("ltx%d" % k, (0.15, 1.6, 0.12), (xx, 34, 8.2), wood)
        if prev is not None:
            for dy in (-0.7, 0.0, 0.7):
                pts = []
                for t in range(9):
                    u = t / 8
                    pts.append((prev + (xx - prev) * u, 34 + dy, 8.25 - 0.8 * math.sin(math.pi * u)))
                lib.curve_tube("ltw%d_%d" % (k, int(dy * 10)), pts, 0.01, wire)
        prev = xx


# ------------------------------------------------------------------ trees
def tree_protos():
    col = lib.coll("TreeProtos")
    lc = bpy.context.view_layer.layer_collection.children.get(col.name)
    bark = mat("bark", (0.12, 0.09, 0.07), rough=0.9, bump=(8, 0.5))
    leaves = []
    for i, c in enumerate([(0.05, 0.16, 0.03), (0.09, 0.2, 0.03), (0.06, 0.13, 0.04),
                           (0.12, 0.19, 0.04)]):
        lm = bpy.data.materials.new("leaf%d" % i)
        lm.use_nodes = True
        nt = lm.node_tree
        b = nt.nodes["Principled BSDF"]
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 6
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = tuple(v * 0.45 for v in c) + (1,)
        rp.color_ramp.elements[1].color = tuple(min(1, v * 1.7) for v in c) + (1,)
        nt.links.new(vor.outputs["Distance"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8
        nt.links.new(vor.outputs["Distance"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Roughness"].default_value = 0.7
        b.inputs["Sheen Weight"].default_value = 0.6
        b.inputs["Subsurface Weight"].default_value = 0.2
        b.inputs["Subsurface Radius"].default_value = (0.3, 0.8, 0.2)
        lib.add_haze(lm, start=40, end=1400, amount=0.8)
        leaves.append(lm)
    protos = []
    rnd = random.Random(11)
    for t in range(6):
        tc = lib.coll("Tree%d" % t, col)
        h = rnd.uniform(4.5, 8.5)
        tall = t == 5
        if tall:
            h = 12
        cyl("trunk%d" % t, 0.22 if not tall else 0.18, h * 0.65, (0, 0, h * 0.32), bark,
            r2=0.12, coll_=tc, verts=10)
        nb = rnd.randint(5, 8)
        for k in range(nb):
            if tall:
                r = rnd.uniform(1.2, 1.9)
                p = (rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), h * rnd.uniform(0.55, 0.95))
            else:
                r = rnd.uniform(1.6, 2.6)
                a = rnd.uniform(0, 2 * math.pi)
                d = rnd.uniform(0.3, 2.0)
                p = (d * math.cos(a), d * math.sin(a), h * 0.62 + rnd.uniform(-0.5, 1.5))
            bm = bmesh.new()
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
            for v in bm.verts:
                nv = noise.noise(v.co * 0.9 + Vector((t * 3.1, k * 1.7, 0)))
                v.co *= 1 + 0.28 * nv
                v.co.z *= 0.78
            me = bpy.data.meshes.new("blob")
            bm.to_mesh(me); bm.free()
            o = lib._finish("blob%d_%d" % (t, k), me, leaves[(t + k) % 4], loc=p, smooth=True,
                            coll_=tc)
        protos.append(tc)
    if lc:
        lc.exclude = True
    return protos


def scatter_trees(protos, exclude=()):
    rnd = random.Random(5)
    placed = 0
    # clumps + singles over fields, kept off the railway corridor
    def ok(x, y):
        if abs(y + 2.6) < 22:
            return False
        for (ex, ey, er) in exclude:
            if (x - ex) ** 2 + (y - ey) ** 2 < er * er:
                return False
        return True
    pts = []
    for c in range(130):
        cx, cy = rnd.uniform(-1000, 500), rnd.choice([-1, 1]) * rnd.uniform(30, 650)
        for k in range(rnd.randint(1, 7)):
            x, y = cx + rnd.gauss(0, 14), cy + rnd.gauss(0, 14)
            if ok(x, y):
                pts.append((x, y))
    # a tree line along the field boundary parallel to track
    for x in range(-1000, 500, 23):
        y = 46 + rnd.uniform(-3, 3)
        if ok(x, y) and rnd.random() < 0.6:
            pts.append((x + rnd.uniform(-6, 6), y))
        y = -60 + rnd.uniform(-3, 3)
        if ok(x, y) and rnd.random() < 0.7:
            pts.append((x + rnd.uniform(-6, 6), y))
        y = 95 + rnd.uniform(-4, 4)
        if ok(x, y) and rnd.random() < 0.55:
            pts.append((x + rnd.uniform(-6, 6), y))
    for i, (x, y) in enumerate(pts):
        inst = bpy.data.objects.new("tree%d" % i, None)
        inst.instance_type = "COLLECTION"
        inst.instance_collection = rnd.choice(protos)
        s = rnd.uniform(0.75, 1.35)
        inst.scale = (s, s, s * rnd.uniform(0.9, 1.15))
        inst.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        inst.location = (x, y, terrain_z(x, y) - 0.1)
        lib.link(inst)
    # low bushes on the verge
    bush = mat("bush", (0.1, 0.17, 0.04), rough=0.8, sheen=0.5, bump=(4, 0.6), haze=True)
    for i in range(160):
        x = rnd.uniform(-700, 300)
        y = rnd.choice([1, -1]) * rnd.uniform(10.5, 22) - 2.6
        if y > 0 and -90 < x < 40:
            continue   # keep the action-side verge clear for the hero cameras
        r = rnd.uniform(0.4, 1.1)
        sphere("bush%d" % i, r, (x, y, r * 0.3), bush, scale=(1.3, 1.1, 0.7), segs=12, rings=8)


def village(cx, cy, n=14, seed=3):
    rnd = random.Random(seed)
    cols = [(0.85, 0.75, 0.55), (0.8, 0.55, 0.45), (0.65, 0.75, 0.82), (0.9, 0.85, 0.7),
            (0.7, 0.8, 0.6)]
    for i in range(n):
        w, d, h = rnd.uniform(5, 9), rnd.uniform(5, 8), rnd.uniform(3, 6.5)
        x, y = cx + rnd.uniform(-45, 45), cy + rnd.uniform(-25, 25)
        m_ = mat("house%d" % (i % 5), cols[i % 5], rough=0.9, bump=(3, 0.2), haze=True)
        box("house%d" % i, (w, d, h), (x, y, h / 2), m_, bevel=0.05, segs=1,
            rot=(0, 0, rnd.uniform(-0.2, 0.2)))
        box("roofp%d" % i, (w + 0.2, d + 0.2, 0.25), (x, y, h + 0.12),
            mat("parapet", (0.6, 0.58, 0.55), rough=0.9, haze=True), segs=1)
        # water tank on some roofs
        if rnd.random() < 0.5:
            cyl("tank%d" % i, 0.6, 1.0, (x + 1, y, h + 0.7), mat("tank", (0.05, 0.05, 0.05),
                rough=0.6, haze=True), verts=14)
    # temple spire
    sp = cyl("spire", 2.4, 9, (cx + 10, cy - 30, 4.5), mat("temple", (0.95, 0.9, 0.82), rough=0.7,
             haze=True), r2=0.25, verts=8)
    cyl("flagpole", 0.04, 3, (cx + 10, cy - 30, 10.5), mat("pole"), verts=6)
    box("flag", (0.02, 0.8, 0.5), (cx + 10, cy - 29.6, 11.6), mat("flag", (0.95, 0.4, 0.05),
        haze=True))


def hills():
    hm = mat("hills", (0.18, 0.22, 0.2), rough=0.9, haze=False)
    lib.add_haze(hm, start=200, end=2600, amount=0.82)
    for side in (1, -1):
        verts, faces = [], []
        nx, ny = 80, 8
        for j in range(ny + 1):
            for i in range(nx + 1):
                x = -2200 + 3400 * i / nx
                t = j / ny
                y = side * (1300 + 500 * t)
                z = (math.sin(math.pi * t) * (60 + 70 * noise.noise(Vector((x / 400, side, 0))))
                     + 25 * noise.noise(Vector((x / 120, t * 3, side))))
                verts.append((x, y, max(0, z)))
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i
                faces.append((a, a + 1, a + nx + 2, a + nx + 1))
        lib.mesh_from_pydata("Hills%d" % side, verts, faces, hm, smooth=True)


def signals():
    black = mat("sigblack", (0.02, 0.02, 0.02), rough=0.5)
    pole = mat("sigpole", (0.75, 0.75, 0.72), rough=0.5, metal=0.5)
    # colour-light signal beside our line, some way before the crash site
    for x, lit in ((-160, "green"), (-1.5 + 40, "red")):
        cyl("sigpost%d" % x, 0.09, 5.2, (x, 3.0, 2.6), pole, verts=12)
        box("sighead%d" % x, (0.3, 0.55, 1.4), (x + 0.1, 3.0, 5.4), black, bevel=0.05)
        for k, (c, z) in enumerate((((1, 0.05, 0.02), 5.85), ((1, 0.7, 0.05), 5.4),
                                     ((0.1, 1, 0.3), 4.95))):
            on = (lit == "red" and k == 0) or (lit == "green" and k == 2)
            cyl("siglamp%d_%d" % (x, k), 0.12, 0.05, (x + 0.27, 3.0, z),
                mat("sl%d%d" % (k, on), c, emit=c, emit_strength=25 if on else 0.05), axis="X")
    # km post and whistle board
    wp = mat("kmpost", (0.95, 0.85, 0.2), rough=0.6)
    box("kmpost", (0.2, 0.5, 1.0), (-40, 3.5, 0.6), wp, bevel=0.03)
    box("wboard", (0.05, 0.6, 0.6), (-90, 3.6, 2.0), mat("wb", (0.95, 0.85, 0.2)), bevel=0.01)
    cyl("wbpost", 0.04, 2.0, (-90, 3.6, 1.0), black, verts=8)


# ------------------------------------------------------------------ vegetation (instanced)
def _blade_clump(name, rnd, n, h0, h1, spread, mat_, coll_, flowers=None, fmat=None):
    """A clump of tapered, bent grass blades; optional tiny flower heads."""
    bm = bmesh.new()
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(0, spread)
        bx, by = r0 * math.cos(a), r0 * math.sin(a)
        h = rnd.uniform(h0, h1)
        w = rnd.uniform(0.008, 0.016) * (h / 0.4) ** 0.3
        lean = rnd.uniform(0.15, 0.55)
        fa = rnd.uniform(0, 2 * math.pi)        # blade facing
        dx, dy = math.cos(a), math.sin(a)
        px, py = -math.sin(fa), math.cos(fa)
        rows = []
        for k in range(4):
            t = k / 3
            z = h * t
            off = lean * h * t * t
            ww = w * (1 - t * 0.92)
            cx, cy = bx + dx * off, by + dy * off
            rows.append((bm.verts.new((cx - px * ww, cy - py * ww, z)),
                         bm.verts.new((cx + px * ww, cy + py * ww, z))))
        for k in range(3):
            bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
        if flowers and rnd.random() < flowers:
            fz = h * 0.98
            off = lean * h * 0.96
            c = Vector((bx + dx * off, by + dy * off, fz))
            res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.012, 0.02))
            for v in res["verts"]:
                v.co += c
            for fc in {f for v in res["verts"] for f in v.link_faces}:
                fc.material_index = 1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = lib._finish(name, me, mat_, coll_=coll_)
    if fmat is not None:
        me.materials.append(fmat)
    return o


def _veg_mat(name, base, tip, trans=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    b.inputs["Specular IOR Level"].default_value = 0.35
    oi = N.new("ShaderNodeObjectInfo")
    gm = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    tc = N.new("ShaderNodeTexCoord")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = tuple(base) + (1,)
    rp.color_ramp.elements[1].color = tuple(tip) + (1,)
    L.new(sep.outputs["Z"], rp.inputs["Fac"])
    hue = N.new("ShaderNodeHueSaturation")
    mr = N.new("ShaderNodeMapRange")
    L.new(oi.outputs["Random"], mr.inputs["Value"])
    mr.inputs["To Min"].default_value = 0.47; mr.inputs["To Max"].default_value = 0.53
    L.new(mr.outputs["Result"], hue.inputs["Hue"])
    mr2 = N.new("ShaderNodeMapRange")
    L.new(oi.outputs["Random"], mr2.inputs["Value"])
    mr2.inputs["To Min"].default_value = 0.75; mr2.inputs["To Max"].default_value = 1.2
    L.new(mr2.outputs["Result"], hue.inputs["Value"])
    L.new(rp.outputs["Color"], hue.inputs["Color"])
    L.new(hue.outputs["Color"], b.inputs["Base Color"])
    out = N["Material Output"]
    tl = N.new("ShaderNodeBsdfTranslucent")
    L.new(hue.outputs["Color"], tl.inputs["Color"])
    ms = N.new("ShaderNodeMixShader"); ms.inputs["Fac"].default_value = trans
    L.new(b.outputs[0], ms.inputs[1]); L.new(tl.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    lib.add_haze(m, start=40, end=1400, amount=0.8)
    return m


def veg_protos():
    """Collections of instance prototypes: 'grass', 'dry', 'short', 'mustard'."""
    rnd = random.Random(77)
    root = lib.coll("VegProtos")
    gmat = _veg_mat("grass_green", (0.03, 0.08, 0.01), (0.22, 0.34, 0.06))
    dmat = _veg_mat("grass_dry", (0.12, 0.09, 0.03), (0.62, 0.5, 0.24))
    smat = _veg_mat("grass_mustard", (0.04, 0.1, 0.02), (0.18, 0.3, 0.05))
    yflower = mat("flower_y", (0.95, 0.68, 0.02), rough=0.5, sheen=0.4, haze=True)
    wflower = mat("flower_w", (0.9, 0.88, 0.8), rough=0.5, haze=True)
    sets = {}
    c = lib.coll("V_grass", root)
    for i in range(5):
        _blade_clump("gclump%d" % i, rnd, rnd.randint(14, 22), 0.12, 0.38, 0.07, gmat, c)
    _blade_clump("gflow0", rnd, 14, 0.15, 0.35, 0.06, gmat, c, flowers=0.4, fmat=yflower)
    _blade_clump("gflow1", rnd, 14, 0.15, 0.35, 0.06, gmat, c, flowers=0.4, fmat=wflower)
    for i in range(3):
        _blade_clump("gdry%d" % i, rnd, rnd.randint(10, 16), 0.3, 0.6, 0.08, dmat, c)
    sets["grass"] = c
    c = lib.coll("V_dry", root)
    for i in range(4):
        _blade_clump("dclump%d" % i, rnd, rnd.randint(12, 18), 0.25, 0.65, 0.09, dmat, c)
    _blade_clump("dgreen", rnd, 14, 0.15, 0.35, 0.07, gmat, c)
    sets["dry"] = c
    c = lib.coll("V_short", root)
    for i in range(3):
        _blade_clump("sclump%d" % i, rnd, rnd.randint(5, 9), 0.03, 0.09, 0.05,
                     dmat if i else gmat, c)
    sets["short"] = c
    c = lib.coll("V_mustard", root)
    for i in range(4):
        _blade_clump("mplant%d" % i, rnd, rnd.randint(7, 11), 0.55, 1.0, 0.05, smat, c,
                     flowers=1.0, fmat=yflower)
        # flower heads: extra clusters of tiny yellow balls on top
        bm = bmesh.new()
        for _ in range(rnd.randint(5, 9)):
            cc = Vector((rnd.gauss(0, 0.08), rnd.gauss(0, 0.08), rnd.uniform(0.6, 1.0)))
            for _k in range(6):
                res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.018)
                off = Vector((rnd.gauss(0, 0.03), rnd.gauss(0, 0.03), rnd.gauss(0, 0.02)))
                for v in res["verts"]:
                    v.co += cc + off
        me = bpy.data.meshes.new("mhead%d" % i)
        bm.to_mesh(me); bm.free()
        lib._finish("mhead%d" % i, me, yflower, coll_=c)
    sets["mustard"] = c
    lc = bpy.context.view_layer.layer_collection.children.get(root.name)
    if lc:
        lc.exclude = True
    return sets


def _sid(socks, ident):
    return next(x for x in socks if x.identifier == ident)


def _scatter_group(name, coll_, density, smin, smax, patch=0.0, patch_scale=0.15, seed=0):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    dist.inputs["Density"].default_value = density
    dist.inputs["Seed"].default_value = seed
    L.new(gi.outputs[0], dist.inputs["Mesh"])
    if patch > 0:
        pos = N.new("GeometryNodeInputPosition")
        tn = N.new("ShaderNodeTexNoise"); tn.inputs["Scale"].default_value = patch_scale
        tn.inputs["Detail"].default_value = 3
        L.new(pos.outputs[0], tn.inputs["Vector"])
        cmp_ = N.new("FunctionNodeCompare"); cmp_.data_type = "FLOAT"; cmp_.operation = "GREATER_THAN"
        L.new(tn.outputs["Fac"], cmp_.inputs[0]); cmp_.inputs[1].default_value = patch
        L.new(cmp_.outputs[0], dist.inputs["Selection"])
    ci = N.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = coll_
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    ci.transform_space = "ORIGINAL"
    iop = N.new("GeometryNodeInstanceOnPoints")
    iop.inputs["Pick Instance"].default_value = True
    L.new(dist.outputs["Points"], iop.inputs["Points"])
    L.new(ci.outputs[0], iop.inputs["Instance"])
    ri = N.new("FunctionNodeRandomValue"); ri.data_type = "INT"
    _sid(ri.inputs, "Min_002").default_value = 0
    _sid(ri.inputs, "Max_002").default_value = 100
    ri.inputs["Seed"].default_value = seed + 3
    L.new(_sid(ri.outputs, "Value_002"), iop.inputs["Instance Index"])
    rr = N.new("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"
    rr.inputs["Min"].default_value = (-0.12, -0.12, 0)
    rr.inputs["Max"].default_value = (0.12, 0.12, 6.283)
    rr.inputs["Seed"].default_value = seed + 1
    e2r = N.new("FunctionNodeEulerToRotation")
    L.new(rr.outputs["Value"], e2r.inputs[0])
    L.new(e2r.outputs[0], iop.inputs["Rotation"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"
    _sid(rs.inputs, "Min_001").default_value = smin
    _sid(rs.inputs, "Max_001").default_value = smax
    rs.inputs["Seed"].default_value = seed + 2
    L.new(_sid(rs.outputs, "Value_001"), iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    return ng


def veg_patch(name, x0, x1, y0, y1, coll_, density, smin=0.7, smax=1.3, patch=0.0,
              patch_scale=0.15, seed=0, z=None):
    """Flat rectangle (following terrain) carrying instanced vegetation."""
    nx = max(1, int((x1 - x0) / 10)); ny = max(1, int((y1 - y0) / 10))
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            y = y0 + (y1 - y0) * j / ny
            verts.append((x, y, terrain_z(x, y) if z is None else z(x, y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = lib.mesh_from_pydata(name, verts, faces)
    md = o.modifiers.new("veg", "NODES")
    md.node_group = _scatter_group(name + "_ng", coll_, density, smin, smax, patch, patch_scale,
                                   seed)
    return o
