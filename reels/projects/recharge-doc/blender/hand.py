"""
Procedural human hand for Blender (no external assets).

Bones are posed with forward kinematics; every segment is a metaball capsule so the
palm, knuckles and finger pads blend into one organic surface, which is converted to
a mesh, smoothed and given skin + fingernails.

    build_hand(name, pose)  -> (root_empty, joints_dict_in_local_space)
Local frame (right hand, palm down): +Y toward the fingertips, +Z back of the hand,
-X thumb side. The root sits at the wrist.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion, Euler

# (knuckle x, knuckle y, segment lengths, radii at knuckle/mid/tip) — adult hand, metres
FINGERS = {
    "index":  (-0.023, 0.088, (0.040, 0.025, 0.021), (0.0098, 0.0088, 0.0079)),
    "middle": (-0.006, 0.092, (0.045, 0.028, 0.022), (0.0100, 0.0090, 0.0080)),
    "ring":   (0.011, 0.089, (0.042, 0.026, 0.021), (0.0094, 0.0084, 0.0076)),
    "pinky":  (0.026, 0.081, (0.032, 0.020, 0.018), (0.0084, 0.0076, 0.0068)),
}
THUMB = ((-0.022, 0.018, -0.006), (0.040, 0.032, 0.027), (0.0135, 0.0112, 0.0092))

POSES = {
    # flex angles in degrees for (MCP, PIP, DIP); spread in degrees; thumb: (abduct, flex1, flex2, flex3)
    "relaxed": dict(index=(15, 20, 10), middle=(18, 24, 12), ring=(22, 28, 14), pinky=(26, 32, 16), spread=(-4, 0, 4, 9), thumb=(40, 15, 10, 10), thumb_tip=(-0.064, 0.082, -0.01)),
    # thumb and index pads pinch something; middle supports; ring + pinky curled away
    "pinch": dict(index=(38, 42, 18), middle=(48, 52, 24), ring=(70, 85, 40), pinky=(75, 90, 45), spread=(-2, 2, 6, 10), thumb=(55, 28, 25, 18), thumb_tip="index"),
    # index extended to press, others curled into the palm, thumb tucked
    "point": dict(index=(8, 6, 4), middle=(75, 95, 50), ring=(80, 100, 55), pinky=(82, 100, 55), spread=(-3, 2, 5, 9), thumb=(30, 45, 35, 30), thumb_tip=(-0.02, 0.085, -0.03)),
}


def _rot(axis, deg):
    return Matrix.Rotation(math.radians(deg), 3, axis)


def joints_for(pose):
    p = POSES[pose] if isinstance(pose, str) else pose
    J = {}
    for i, (name, (kx, ky, lens, radii)) in enumerate(FINGERS.items()):
        base = Vector((kx, ky, 0.0))
        R = _rot("Z", -p["spread"][i])                  # spread around the knuckle
        pts = [base]
        d = Vector((0, 1, 0))
        acc = 0
        for seg, L in enumerate(lens):
            acc += p[name][seg]
            dir_ = R @ (_rot("X", -acc) @ d)            # flexing curls toward the palm (-Z)
            pts.append(pts[-1] + dir_ * L)
        J[name] = (pts, radii)
    # thumb: aim the tip at a target (explicit, or relative to the index tip) along a bent curve
    base = Vector(THUMB[0])
    tgt = p.get("thumb_tip")
    if tgt == "index":
        it = J["index"][0][3]
        tgt = it + Vector((0.002, -0.003, -0.0215))        # pads ~1.7 mm apart once finger radii are counted (a coin fits)
    elif tgt is None:
        tgt = Vector((-0.062, 0.085, -0.006))
    tgt = Vector(tgt)
    ctrl = base.lerp(tgt, 0.5) + Vector((-0.022, -0.01, -0.012))
    q = lambda u: (1 - u) ** 2 * base + 2 * (1 - u) * u * ctrl + u * u * tgt
    pts = [q(u) for u in (0.0, 0.38, 0.7, 1.0)]
    J["thumb"] = (pts, THUMB[2])
    return J


def _capsule(mb, a, b, r):
    e = mb.elements.new(type="CAPSULE")
    mid = (a + b) / 2; d = b - a; L = d.length
    e.co = mid; e.radius = r; e.size_x = max(1e-4, L / 2)
    e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
    e.stiffness = 2.0
    return e


def _ellipsoid(mb, c, size, r, rot=None):
    e = mb.elements.new(type="ELLIPSOID")
    e.co = c; e.radius = r; e.size_x, e.size_y, e.size_z = size
    if rot is not None:
        e.rotation = rot
    e.stiffness = 2.0
    return e


def skin_material():
    m = bpy.data.materials.get("handskin")
    if m:
        return m
    m = bpy.data.materials.new("handskin"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N["Principled BSDF"]
    # warm Indian skin tone; palms/fingertips slightly lighter via a gradient on local Z
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.012; mr.inputs["From Max"].default_value = 0.006
    L.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.25, 0.135, 0.085, 1)  # palm side
    mix.inputs["B"].default_value = (0.15, 0.075, 0.045, 1)  # back of hand
    L.new(mr.outputs["Result"], mix.inputs["Factor"]); L.new(mix.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.5
    p.inputs["Subsurface Weight"].default_value = 0.2
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25)
    p.inputs["Subsurface Scale"].default_value = 0.006
    pores = N.new("ShaderNodeTexNoise"); pores.inputs["Scale"].default_value = 1800; pores.inputs["Detail"].default_value = 6
    creases = N.new("ShaderNodeTexWave"); creases.inputs["Scale"].default_value = 160; creases.inputs["Distortion"].default_value = 8
    add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[2].default_value = 0.0
    L.new(creases.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = 0.25
    hsum = N.new("ShaderNodeMath"); hsum.operation = "ADD"
    L.new(pores.outputs["Fac"], hsum.inputs[0]); L.new(add.outputs["Value"], hsum.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0004
    L.new(hsum.outputs["Value"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def nail_material():
    m = bpy.data.materials.get("handnail")
    if m:
        return m
    m = bpy.data.materials.new("handnail"); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.36, 0.22, 0.18, 1); p.inputs["Roughness"].default_value = 0.25
    p.inputs["Coat Weight"].default_value = 0.5
    return m


def build_hand(name, pose="relaxed", sleeve=True):
    J = joints_for(pose)
    mbd = bpy.data.metaballs.new(name + "_mb")
    mbd.resolution = 0.0016; mbd.render_resolution = 0.0012; mbd.threshold = 0.6
    mbo = bpy.data.objects.new(name + "_mb", mbd); bpy.context.scene.collection.objects.link(mbo)
    # palm: two flattened ellipsoids + wrist + forearm
    _ellipsoid(mbd, Vector((0.0, 0.052, 0.0)), (0.95, 1.12, 0.36), 0.04)          # palm block
    _ellipsoid(mbd, Vector((-0.016, 0.03, -0.006)), (0.75, 0.95, 0.5), 0.028)     # thenar (thumb) pad
    _ellipsoid(mbd, Vector((0.02, 0.035, -0.004)), (0.6, 1.0, 0.45), 0.026)       # hypothenar pad
    _capsule(mbd, Vector((0.0, 0.012, 0.0)), Vector((0.0, -0.13, 0.006)), 0.025)  # wrist -> forearm
    for name_f, (pts, radii) in J.items():
        if name_f != "thumb":
            _capsule(mbd, Vector((pts[0].x * 0.9, pts[0].y - 0.035, 0.0)), pts[0], radii[0] * 1.25)   # metacarpal under the palm
        for s_ in range(3):
            _capsule(mbd, pts[s_], pts[s_ + 1], radii[min(s_, 2)] * 1.22)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg))
    bpy.data.objects.remove(mbo, do_unlink=True)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    me.materials.append(skin_material())
    sm = o.modifiers.new("smooth", "CORRECTIVE_SMOOTH") if False else None
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    o.parent = root
    # fingernails on the distal segments (back of the finger)
    nm = nail_material()
    for name_f, (pts, radii) in J.items():
        a, b = pts[2], pts[3]
        d = (b - a).normalized()
        up = Vector((0, 0, 1)) - d * d.z
        if up.length < 1e-6: up = Vector((0, 0, 1))
        up.normalize()
        c = a.lerp(b, 0.6) + up * radii[2] * 1.06
        nme = bpy.data.meshes.new(f"{name}_nail_{name_f}")
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=1.0); bm.to_mesh(nme); bm.free()
        no = bpy.data.objects.new(f"{name}_nail_{name_f}", nme); bpy.context.scene.collection.objects.link(no)
        side = d.cross(up).normalized()
        R = Matrix((side, d, up)).transposed()
        no.matrix_world = Matrix.Translation(c) @ R.to_4x4() @ Matrix.Diagonal((radii[2] * 0.72, radii[2] * 0.95, radii[2] * 0.14, 1))
        for f in nme.polygons: f.use_smooth = True
        nme.materials.append(nm)
        no.parent = root
    if sleeve:  # cotton shirt cuff hides the forearm's cut end
        sl = bpy.data.meshes.new(name + "_cuff")
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.034, radius2=0.032, depth=0.1); bm.to_mesh(sl); bm.free()
        so = bpy.data.objects.new(name + "_cuff", sl); bpy.context.scene.collection.objects.link(so)
        so.location = (0, -0.14, 0.006); so.rotation_euler = (math.radians(90), 0, 0)
        cm = bpy.data.materials.get("cuff") or bpy.data.materials.new("cuff"); cm.use_nodes = True
        cm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.22, 0.36, 1)
        cm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
        sl.materials.append(cm)
        for f in sl.polygons: f.use_smooth = True
        sol = so.modifiers.new("t", "SOLIDIFY"); sol.thickness = 0.003
        so.parent = root
    return root, J


def pinch_frame(J):
    """Pinch centre and axis (thumb tip -> index tip) in hand-local space."""
    T = J["thumb"][0][3]; I = J["index"][0][3]
    return (T + I) / 2, (I - T).normalized()


def place_hand(root, J, point_world, axis_world, forearm_dir_world, which="pinch"):
    """Orient + place a built hand so its pinch (or index tip) sits at point_world.
    axis_world: where the thumb->index axis (pinch) should point; forearm_dir_world: where the wrist/forearm should go."""
    if which == "pinch":
        P, a = pinch_frame(J)
    else:
        P = J["index"][0][3]; a = (J["index"][0][3] - J["index"][0][2]).normalized()
    a_w = Vector(axis_world).normalized()
    q1 = a.rotation_difference(a_w)
    fa = q1 @ Vector((0, -1, 0))                       # forearm direction after aligning the axis
    want = Vector(forearm_dir_world) - a_w * Vector(forearm_dir_world).dot(a_w)
    have = fa - a_w * fa.dot(a_w)
    if want.length > 1e-6 and have.length > 1e-6:
        q2 = have.normalized().rotation_difference(want.normalized())
    else:
        q2 = Quaternion()
    q = q2 @ q1
    M = Matrix.Translation(Vector(point_world)) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P)
    root.matrix_world = M
    return M
