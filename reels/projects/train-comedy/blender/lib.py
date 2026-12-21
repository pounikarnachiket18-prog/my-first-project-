"""Shared helpers for the train-comedy Blender build: materials, primitives, keyframes."""
import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

FPS = 30
_MATS = {}


# ------------------------------------------------------------------ collections
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


_CUR = {"coll": None}


def set_coll(c):
    _CUR["coll"] = c


def link(o, c=None):
    (c or _CUR["coll"] or bpy.context.scene.collection).objects.link(o)
    return o


# ------------------------------------------------------------------ materials
def mixin(node, which):
    """Socket of a ShaderNodeMix by role: 'A','B','R' using its data type."""
    t = {"FLOAT": "Float", "RGBA": "Color", "VECTOR": "Vector"}[node.data_type]
    if which == "R":
        return next(o for o in node.outputs if o.identifier == "Result_" + t)
    return next(i for i in node.inputs if i.identifier == which + "_" + t)


def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, coat=0.0, emit=None,
        emit_strength=0.0, sss=0.0, sheen=0.0, alpha=1.0, transmission=0.0, ior=1.45,
        bump=None, haze=False):
    """Principled material, cached by name. bump=(scale, strength) adds noise bump."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    col = tuple(color) + (1.0,) if len(color) == 3 else tuple(color)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Tint"].default_value = tuple(min(1.0, c * 0.6 + 0.12) for c in color[:3]) + (1.0,)
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = ior
    if emit is not None:
        b.inputs["Emission Color"].default_value = tuple(emit) + (1.0,)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    if bump:
        sc, st = bump
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        tco = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tco.outputs["Object"], n.inputs["Vector"])
        n.inputs["Detail"].default_value = 6
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = st
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if haze:
        add_haze(m)
    _MATS[name] = m
    return m


HAZE_COLOR = (0.78, 0.72, 0.62)


def add_haze(m, start=60.0, end=900.0, amount=0.75):
    start, amount = start * 1.6, amount * 0.75
    """Aerial perspective: blend the surface toward haze color with camera distance."""
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    src = out.inputs["Surface"].links[0].from_socket
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = start
    mr.inputs["From Max"].default_value = end
    mr.inputs["To Max"].default_value = amount
    nt.links.new(cam.outputs["View Distance"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = HAZE_COLOR + (1,)
    em.inputs["Strength"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])


def image_mat(name, path, rough=0.45, metal=0.0, coat=0.3, length=1.0, height=1.0,
              x0=0.0, z0=0.0, side_only=True, base=(0.5, 0.5, 0.5), roof=None,
              grime=0.0):
    """Livery material: image projected on the object's local XZ plane.

    The image spans local x in [x0, x0+length] and z in [z0, z0+height]. On -Y faces
    the u axis is flipped so lettering reads correctly on both sides. Faces facing
    up use `roof` color; faces facing +-X use `base`.
    """
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = _bsdf(m)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    # u = (x - x0)/length ; v = (z - z0)/height
    u = N.new("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"
    L.new(sep.outputs[0], u.inputs[0]); u.inputs[1].default_value = 1.0 / length
    u.inputs[2].default_value = -x0 / length
    v = N.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"
    L.new(sep.outputs[2], v.inputs[0]); v.inputs[1].default_value = 1.0 / height
    v.inputs[2].default_value = -z0 / height
    # flip on +Y side so lettering reads correctly from outside
    geo = N.new("ShaderNodeNewGeometry")
    # object-space normal via Vector Transform
    vt = N.new("ShaderNodeVectorTransform")
    vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"
    L.new(geo.outputs["Normal"], vt.inputs[0])
    nsep = N.new("ShaderNodeSeparateXYZ")
    L.new(vt.outputs[0], nsep.inputs[0])
    neg = N.new("ShaderNodeMath"); neg.operation = "GREATER_THAN"
    L.new(nsep.outputs[1], neg.inputs[0]); neg.inputs[1].default_value = 0.0
    oneminus = N.new("ShaderNodeMath"); oneminus.operation = "SUBTRACT"
    oneminus.inputs[0].default_value = 1.0
    L.new(u.outputs[0], oneminus.inputs[1])
    uf = N.new("ShaderNodeMix"); uf.data_type = "FLOAT"
    L.new(neg.outputs[0], uf.inputs["Factor"])
    L.new(u.outputs[0], uf.inputs["A"]); L.new(oneminus.outputs[0], uf.inputs["B"])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(uf.outputs["Result"], comb.inputs[0]); L.new(v.outputs[0], comb.inputs[1])
    img = N.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(path, check_existing=True)
    img.extension = "EXTEND"
    img.interpolation = "Cubic"
    L.new(comb.outputs[0], img.inputs["Vector"])
    col = img.outputs["Color"]
    # side mask: |ny| > 0.5
    absy = N.new("ShaderNodeMath"); absy.operation = "ABSOLUTE"
    L.new(nsep.outputs[1], absy.inputs[0])
    side = N.new("ShaderNodeMath"); side.operation = "GREATER_THAN"
    L.new(absy.outputs[0], side.inputs[0]); side.inputs[1].default_value = 0.35
    mixb = N.new("ShaderNodeMix"); mixb.data_type = "RGBA"
    L.new(side.outputs[0], mixb.inputs["Factor"])
    mixin(mixb, "A").default_value = tuple(base) + (1,)
    L.new(col, mixin(mixb, "B"))
    last = mixin(mixb, "R")
    if roof is not None:
        up = N.new("ShaderNodeMath"); up.operation = "GREATER_THAN"
        L.new(nsep.outputs[2], up.inputs[0]); up.inputs[1].default_value = 0.55
        mixr = N.new("ShaderNodeMix"); mixr.data_type = "RGBA"
        L.new(up.outputs[0], mixr.inputs["Factor"])
        L.new(last, mixin(mixr, "A")); mixin(mixr, "B").default_value = tuple(roof) + (1,)
        last = mixin(mixr, "R")
    if grime > 0:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
        nz.inputs["Detail"].default_value = 8
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        # more grime low on the body
        gz = N.new("ShaderNodeMapRange")
        L.new(sep.outputs[2], gz.inputs["Value"])
        gz.inputs["From Min"].default_value = z0
        gz.inputs["From Max"].default_value = z0 + height * 0.6
        gz.inputs["To Min"].default_value = grime
        gz.inputs["To Max"].default_value = grime * 0.25
        gm = N.new("ShaderNodeMath"); gm.operation = "MULTIPLY"
        L.new(nz.outputs["Fac"], gm.inputs[0]); L.new(gz.outputs["Result"], gm.inputs[1])
        mixg = N.new("ShaderNodeMix"); mixg.data_type = "RGBA"
        L.new(gm.outputs[0], mixg.inputs["Factor"])
        L.new(last, mixin(mixg, "A")); mixin(mixg, "B").default_value = (0.12, 0.1, 0.07, 1)
        last = mixin(mixg, "R")
        rr = N.new("ShaderNodeMapRange")
        L.new(gm.outputs[0], rr.inputs["Value"])
        rr.inputs["To Min"].default_value = rough
        rr.inputs["To Max"].default_value = 0.85
        L.new(rr.outputs["Result"], b.inputs["Roughness"])
    L.new(last, b.inputs["Base Color"])
    # alpha channel of the texture drives metallic-ish highlight (stripes): skip
    _MATS[name] = m
    return m


# ------------------------------------------------------------------ geometry
def _finish(name, me, mat_=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False,
            coll_=None):
    o = bpy.data.objects.new(name, me)
    link(o, coll_)
    if mat_ is not None:
        me.materials.append(mat_)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


def box(name, size, loc=(0, 0, 0), mat_=None, bevel=0.0, segs=3, parent=None, rot=(0, 0, 0),
        coll_=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = _finish(name, me, mat_, loc, rot, parent, smooth=bevel > 0, coll_=coll_)
    if bevel > 0:
        md = o.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = segs
        md.limit_method = "ANGLE"
        md.harden_normals = True
    return o


def cyl(name, r, depth, loc=(0, 0, 0), mat_=None, axis="Z", verts=32, parent=None, r2=None,
        bevel=0.0, rot=None, coll_=None, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=r, radius2=r if r2 is None else r2, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if rot is None:
        rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    o = _finish(name, me, mat_, loc, rot, parent, smooth=smooth, coll_=coll_)
    if bevel > 0:
        md = o.modifiers.new("bev", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
        md.harden_normals = True
    return o


def sphere(name, r, loc=(0, 0, 0), mat_=None, scale=(1, 1, 1), parent=None, segs=32,
           rings=16, rot=(0, 0, 0), coll_=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return _finish(name, me, mat_, loc, rot, parent, smooth=True, coll_=coll_)


def capsule(name, r, length, loc=(0, 0, 0), mat_=None, parent=None, axis_down=True,
            r_bottom=None, coll_=None, segs=20):
    """Capsule whose origin is at the TOP end, extending -Z by `length` (a limb)."""
    rb = r if r_bottom is None else r_bottom
    bm = bmesh.new()
    rings = 10
    verts_rows = []
    # build profile: top hemisphere, cylinder, bottom hemisphere
    prof = []
    for i in range(rings + 1):
        a = (math.pi / 2) * (1 - i / rings)
        prof.append((r * math.cos(a), r * math.sin(a)))
    for i in range(rings + 1):
        a = (math.pi / 2) * (i / rings)
        prof.append((rb * math.cos(a), -length - rb * math.sin(a)))
    for (pr, pz) in prof:
        row = []
        for j in range(segs):
            t = 2 * math.pi * j / segs
            row.append(bm.verts.new((pr * math.cos(t), pr * math.sin(t), pz)))
        verts_rows.append(row)
    for i in range(len(verts_rows) - 1):
        for j in range(segs):
            a = verts_rows[i][j]; b2 = verts_rows[i][(j + 1) % segs]
            c = verts_rows[i + 1][(j + 1) % segs]; d = verts_rows[i + 1][j]
            try:
                bm.faces.new((a, d, c, b2))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return _finish(name, me, mat_, loc, (0, 0, 0), parent, smooth=True, coll_=coll_)


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), coll_=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.3
    link(o, coll_)
    o.location = loc
    o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


def mesh_from_pydata(name, verts, faces, mat_=None, loc=(0, 0, 0), parent=None, smooth=False,
                     coll_=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    return _finish(name, me, mat_, loc, (0, 0, 0), parent, smooth, coll_=coll_)


def subsurf(o, lvl=2):
    md = o.modifiers.new("sub", "SUBSURF")
    md.levels = lvl
    md.render_levels = lvl
    return md


def boolean_cut(target, cutter, apply=True):
    md = target.modifiers.new("cut", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = cutter
    md.solver = "EXACT"
    if apply:
        dg = bpy.context.evaluated_depsgraph_get()
        # temporarily disable other modifiers after boolean? boolean is last; evaluate all
        ev = target.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        old = target.data
        target.modifiers.clear()
        target.data = me
        bpy.data.meshes.remove(old)
        bpy.data.objects.remove(cutter)
    return target


def curve_tube(name, pts, radius, mat_=None, parent=None, coll_=None, res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0], c[1], c[2], 1)
    o = bpy.data.objects.new(name, cu)
    link(o, coll_)
    if mat_:
        cu.materials.append(mat_)
    if parent:
        o.parent = parent
    return o


# ------------------------------------------------------------------ animation
def key(o, path, f, value=None, index=-1, interp=None):
    if value is not None:
        if index >= 0:
            getattr(o, path)[index] = value
        else:
            setattr(o, path, value)
    o.keyframe_insert(path, frame=f, index=index)


def key_loc(o, f, v):
    o.location = v
    o.keyframe_insert("location", frame=f)


def key_rot(o, f, v):
    o.rotation_euler = v
    o.keyframe_insert("rotation_euler", frame=f)


def key_scale(o, f, v):
    o.scale = v
    o.keyframe_insert("scale", frame=f)


def set_interp(o, kind="BEZIER"):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = kind


def _fcurves(action):
    # Blender 5 layered actions
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def key_vis(o, f, visible):
    o.hide_render = not visible
    o.keyframe_insert("hide_render", frame=f)
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


def visible_only(o, ranges, total=(0, 600)):
    """Make object render only inside the given [a,b) frame ranges."""
    key_vis(o, total[0], False)
    for a, b in ranges:
        key_vis(o, a, True)
        key_vis(o, b, False)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = max(0.0, min(1.0, t))
    return t ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def smoothnoise(seed, t):
    """Cheap 1D value noise in [-1,1]."""
    i = math.floor(t)
    f = t - i
    def h(n):
        random.seed(seed * 1000003 + n)
        return random.uniform(-1, 1)
    return lerp(h(i), h(i + 1), f * f * (3 - 2 * f))


def look_at_rot(src, dst, roll=0.0):
    d = Vector(dst) - Vector(src)
    q = d.to_track_quat("-Z", "Y")
    e = q.to_euler()
    if roll:
        m = q.to_matrix() @ Matrix.Rotation(roll, 3, "Z")
        e = m.to_euler()
    return e
