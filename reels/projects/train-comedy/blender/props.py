"""Luggage, ticket, arrows, dust/debris FX and the planning-office set."""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import lib
from lib import box, cyl, empty, mat, sphere

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "build", "tex")
FONT = os.path.join(HERE, "..", "fonts", "Poppins-Black.ttf")
G = 9.81


# ------------------------------------------------------------------ luggage
def tex_mat(name, path, rough=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tc.outputs["Generated"], img.inputs["Vector"])
    nt.links.new(img.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    return m


def bag(kind, name, color, scale=1.0):
    """Returns (root, half_extents) with root origin at the item's centre."""
    root = empty(name)
    blk = mat("bag_black", (0.02, 0.02, 0.02), rough=0.5)
    if kind == "suitcase":
        sx, sy, sz = 0.46 * scale, 0.26 * scale, 0.66 * scale
        shell = mat("case_" + name, color, rough=0.25, coat=0.6, bump=(6, 0.05))
        box(name + "_b", (sx, sy, sz), (0, 0, 0), shell, bevel=0.05 * scale, parent=root)
        for k in range(3):
            box(name + "_rib%d" % k, (sx * 0.02, sy * 1.02, sz * 0.9),
                (-sx * 0.25 + k * sx * 0.25, 0, 0), shell, bevel=0.005, parent=root)
        box(name + "_h", (0.16 * scale, 0.04, 0.04), (0, 0, sz / 2 + 0.03 * scale), blk,
            bevel=0.015, parent=root)
        for xx in (-1, 1):
            for yy in (-1, 1):
                cyl(name + "_wh%d%d" % (xx, yy), 0.03 * scale, 0.025, (xx * sx * 0.4,
                    yy * sy * 0.35, -sz / 2 - 0.02 * scale), blk, axis="X", parent=root, verts=10)
        return root, (sx / 2, sy / 2, sz / 2 + 0.03 * scale)
    if kind == "pinkcase":
        sx, sy, sz = 0.36, 0.2, 0.46
        pm = tex_mat("pinkcase", os.path.join(TEX, "pinkcase.png"), rough=0.3, coat=0.7)
        box(name + "_b", (sx, sy, sz), (0, 0, 0), pm, bevel=0.05, parent=root)
        box(name + "_h", (0.13, 0.03, 0.03), (0, 0, sz / 2 + 0.03), mat("pinkhandle",
            (0.9, 0.3, 0.6), rough=0.4), bevel=0.012, parent=root)
        return root, (sx / 2, sy / 2, sz / 2)
    if kind == "trunk":
        sx, sy, sz = 0.78, 0.42, 0.34
        tm = mat("trunk_" + name, color, rough=0.35, metal=0.6, coat=0.3, bump=(40, 0.03))
        box(name + "_b", (sx, sy, sz), (0, 0, 0), tm, bevel=0.015, parent=root)
        box(name + "_lid", (sx + 0.02, sy + 0.02, 0.05), (0, 0, sz / 2 - 0.02), tm, bevel=0.01,
            parent=root)
        steel = mat("chrome")
        for xx in (-0.2, 0.2):
            box(name + "_latch%d" % int(xx * 10), (0.05, 0.02, 0.08), (xx, sy / 2 + 0.01, sz / 2 - 0.05),
                steel, parent=root)
        for xx in (-1, 1):
            box(name + "_hd%d" % xx, (0.02, 0.12, 0.04), (xx * (sx / 2 + 0.01), 0, 0.05), blk,
                parent=root)
        return root, (sx / 2, sy / 2, sz / 2)
    if kind == "backpack":
        bm_ = mat("bp_" + name, color, rough=0.7, sheen=0.4, bump=(90, 0.15))
        sphere(name + "_b", 0.2, (0, 0, 0), bm_, scale=(1.1, 0.65, 1.35), parent=root)
        sphere(name + "_p", 0.13, (0, 0.11, -0.08), bm_, scale=(1.1, 0.5, 0.9), parent=root)
        return root, (0.22, 0.15, 0.27)
    if kind == "bedroll":
        bm_ = mat("roll_" + name, color, rough=0.8, sheen=0.5, bump=(60, 0.2))
        cyl(name + "_b", 0.2, 0.8, (0, 0, 0), bm_, axis="X", parent=root, verts=24, bevel=0.04)
        for xx in (-0.22, 0.22):
            cyl(name + "_strap%d" % int(xx * 10), 0.207, 0.05, (xx, 0, 0), mat("strap",
                (0.35, 0.2, 0.08), rough=0.6), axis="X", parent=root, verts=24)
        return root, (0.4, 0.2, 0.2)
    if kind == "duffel":
        dm = mat("duf_" + name, color, rough=0.65, sheen=0.4, bump=(80, 0.12))
        lib.capsule(name + "_b", 0.17, 0.4, (0.37, 0, 0), dm, parent=root).rotation_euler = (
            0, math.pi / 2, 0)
        return root, (0.37, 0.17, 0.17)
    if kind == "sack":
        sm = mat("sack", (0.55, 0.45, 0.28), rough=0.95, bump=(120, 0.4))
        sphere(name + "_b", 0.26, (0, 0, 0), sm, scale=(1.0, 0.85, 1.1), parent=root)
        cyl(name + "_tie", 0.06, 0.12, (0, 0, 0.3), sm, parent=root)
        return root, (0.26, 0.22, 0.29)
    raise ValueError(kind)


def toss(root, half, f0, p0, v0, ground_fn, quarter_turns=2, yaw_total=0.4, start_rot=(0, 0, 0),
         visible_from=None, end_frame=600, mu=0.55, bounce=0.22, fps=30, spin_axis="X"):
    """Parametric throw: flight with constant spin that lands flat, a small hop, then a slide.

    ground_fn(x, y) -> ground height. Keys every frame from f0 to end_frame.
    Returns the rest position.
    """
    x, y, z = p0
    vx, vy, vz = v0
    dt = 1.0 / fps
    # rest height when flat depends on which face is down: spin about X swaps y/z extents
    def rest_h(q):
        if spin_axis == "X":
            return half[2] if q % 2 == 0 else half[1]
        return half[2] if q % 2 == 0 else half[0]
    gh = ground_fn(x, y)
    # flight time to the ground (rest height for the landing orientation)
    zr = gh + rest_h(quarter_turns)
    disc = vz * vz + 2 * G * (z - zr)
    T = (vz + math.sqrt(max(0.0, disc))) / G
    # iterate once with the ground height at the landing point
    lx, ly = x + vx * T, y + vy * T
    zr = ground_fn(lx, ly) + rest_h(quarter_turns)
    disc = vz * vz + 2 * G * (z - zr)
    T = (vz + math.sqrt(max(0.0, disc))) / G
    rot0 = list(start_rot)
    rot_land = quarter_turns * math.pi / 2
    if visible_from is not None:
        for o in [root] + list(root.children_recursive):
            lib.key_vis(o, -5, False)
            lib.key_vis(o, visible_from, True)
    t = 0.0
    f = f0
    phase = "fly"
    hop_t = 0.0
    hop_vz = 0.0
    slide_v = Vector((0, 0))
    pos = Vector((x, y, z))
    ang = 0.0
    yaw = start_rot[2]
    while f <= end_frame:
        if phase == "fly":
            tt = min(t, T)
            pos = Vector((x + vx * tt, y + vy * tt, z + vz * tt - 0.5 * G * tt * tt))
            ang = rot_land * (tt / T)
            yaw = start_rot[2] + yaw_total * 0.7 * (tt / T)
            if t >= T:
                phase = "hop"
                hop_t = 0.0
                hop_vz = abs(vz - G * T) * bounce
                slide_v = Vector((vx, vy)) * 0.55
                base = Vector((pos.x, pos.y))
                hop_T = 2 * hop_vz / G
        elif phase == "hop":
            hop_t += dt
            base = base + slide_v * dt
            zz = ground_fn(base.x, base.y) + rest_h(quarter_turns)
            h = max(0.0, hop_vz * hop_t - 0.5 * G * hop_t * hop_t)
            pos = Vector((base.x, base.y, zz + h))
            yaw += yaw_total * 0.15 / max(1, hop_T * fps)
            if hop_t >= hop_T:
                phase = "slide"
        else:
            sp = slide_v.length
            if sp > 0:
                nsp = max(0.0, sp - mu * G * dt)
                slide_v = slide_v * (nsp / sp)
                base = base + slide_v * dt
                yaw += yaw_total * 0.15 * (nsp / max(0.01, abs(vy) + abs(vx))) * dt * fps * 0.2
            pos = Vector((base.x, base.y, ground_fn(base.x, base.y) + rest_h(quarter_turns)))
        # slope tilt (about X) for items resting on the ballast shoulder
        slope = 0.0
        if phase != "fly" or t >= T * 0.85:
            e = 0.05
            slope = math.atan2(ground_fn(pos.x, pos.y + e) - ground_fn(pos.x, pos.y - e), 2 * e)
            if phase == "fly":
                slope *= (t - T * 0.85) / (T * 0.15)
        if spin_axis == "X":
            root.rotation_euler = (rot0[0] + ang + slope, rot0[1], yaw)
        else:
            root.rotation_euler = (rot0[0] + slope, rot0[1] + ang, yaw)
        root.location = pos
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        t += dt
        f += 1
    return pos


# ------------------------------------------------------------------ ticket
def ticket():
    m = tex_mat("ticket", os.path.join(TEX, "ticket.png"), rough=0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
    bm = bmesh.new()
    w, h = 0.09, 0.052
    nx, ny = 12, 6
    vs = [[bm.verts.new((-w / 2 + w * i / nx, -h / 2 + h * j / ny, 0)) for i in range(nx + 1)]
          for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new("ticket")
    bm.to_mesh(me); bm.free()
    o = lib._finish("Ticket", me, m, smooth=True)
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.0006
    # gentle paper curl
    bend = o.modifiers.new("bend", "SIMPLE_DEFORM")
    bend.deform_method = "BEND"; bend.angle = 0.5; bend.deform_axis = "Y"
    return o


# ------------------------------------------------------------------ on-screen arrow
def arrow(name, color=(1.0, 0.78, 0.15)):
    root = empty(name)
    m = mat("arrow", color, rough=0.3, emit=color, emit_strength=3.0)
    # chevron shaft + head pointing down (-Z), extruded in Y
    pts = [(-0.6, 3.0), (0.6, 3.0), (0.6, 1.3), (1.5, 1.3), (0.0, 0.0), (-1.5, 1.3), (-0.6, 1.3)]
    bm = bmesh.new()
    f_ = [bm.verts.new((x, -0.25, z)) for (x, z) in pts]
    b_ = [bm.verts.new((x, 0.25, z)) for (x, z) in pts]
    bm.faces.new(f_)
    bm.faces.new(list(reversed(b_)))
    n = len(pts)
    for i in range(n):
        bm.faces.new((f_[i], b_[i], b_[(i + 1) % n], f_[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = lib._finish(name + "_m", me, m, parent=root)
    md = o.modifiers.new("bev", "BEVEL"); md.width = 0.12; md.segments = 3
    return root


def qmark(name, color=(1, 0.85, 0.2)):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = "?"
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.extrude = 0.08
    cu.bevel_depth = 0.02
    cu.align_x = "CENTER"
    cu.size = 1.0
    o = bpy.data.objects.new(name, cu)
    lib.link(o)
    cu.materials.append(mat("qmark", color, rough=0.3, emit=color, emit_strength=2.5))
    o.rotation_euler = (math.pi / 2, 0, 0)
    return o


# ------------------------------------------------------------------ FX
def dust_material():
    """Cheap surface 'billboard' dust: soft, view-facing opacity x noise x object alpha.
    (A true volume looked nice but cost 5-10x render time on CPU.)"""
    m = bpy.data.materials.get("dust")
    if m:
        return m
    m = bpy.data.materials.new("dust")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N["Principled BSDF"])
    out = N["Material Output"]
    dif = N.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (0.66, 0.55, 0.40, 1)
    tl = N.new("ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.75, 0.62, 0.45, 1)
    sm = N.new("ShaderNodeMixShader"); sm.inputs["Fac"].default_value = 0.35
    L.new(dif.outputs[0], sm.inputs[1]); L.new(tl.outputs[0], sm.inputs[2])
    tr = N.new("ShaderNodeBsdfTransparent")
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 5
    nz.inputs["Roughness"].default_value = 0.62
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    shp = N.new("ShaderNodeMapRange")
    L.new(nz.outputs["Fac"], shp.inputs["Value"])
    shp.inputs["From Min"].default_value = 0.35
    shp.inputs["From Max"].default_value = 0.72
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], inv.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
    L.new(inv.outputs[0], pw.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L.new(pw.outputs[0], mul.inputs[0]); L.new(shp.outputs["Result"], mul.inputs[1])
    oi = N.new("ShaderNodeObjectInfo")
    mul2 = N.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; mul2.use_clamp = True
    L.new(mul.outputs[0], mul2.inputs[0]); L.new(oi.outputs["Alpha"], mul2.inputs[1])
    mul3 = N.new("ShaderNodeMath"); mul3.operation = "MULTIPLY"; mul3.use_clamp = True
    L.new(mul2.outputs[0], mul3.inputs[0]); mul3.inputs[1].default_value = 1.15
    ms = N.new("ShaderNodeMixShader")
    L.new(mul3.outputs[0], ms.inputs["Fac"])
    L.new(tr.outputs[0], ms.inputs[1]); L.new(sm.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    return m


def dust_puff(name, f0, pos, r0, r1, vel=(0, 0, 0), life=60, dens=1.0, seed=0):
    o = sphere(name, 1.0, pos, dust_material(), segs=16, rings=8)
    o.visible_shadow = False
    rnd = random.Random(seed)
    o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
    lib.key_vis(o, 0, False)
    lib.key_vis(o, f0, True)
    lib.key_vis(o, f0 + life + 1, False)
    lib.set_interp(o, "CONSTANT")
    for k in range(0, life + 1, 2):
        t = k / life
        r = r0 + (r1 - r0) * (1 - (1 - t) ** 2.2)
        o.scale = (r, r, r * 0.8)
        drag = (1 - math.exp(-3 * t)) / 3
        o.location = (pos[0] + vel[0] * drag * life / 30, pos[1] + vel[1] * drag * life / 30,
                      max(r * 0.5, pos[2] + vel[2] * drag * life / 30))
        a = dens * (min(1.0, t * 8) * (1 - t) ** 1.3)
        o.color = (1, 1, 1, a)
        o.keyframe_insert("scale", frame=f0 + k)
        o.keyframe_insert("location", frame=f0 + k)
        o.keyframe_insert("color", frame=f0 + k)
    return o


def debris(name, f0, pos, n=40, seed=1, ground_fn=None, spread=4.0):
    rnd = random.Random(seed)
    stone = mat("stone", (0.35, 0.33, 0.3), rough=0.9)
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.03, 0.07))
        for v in bm.verts:
            v.co *= rnd.uniform(0.7, 1.2)
        me = bpy.data.meshes.new("st")
        bm.to_mesh(me); bm.free()
        o = lib._finish("%s%d" % (name, i), me, stone)
        p = (pos[0] + rnd.uniform(-1.5, 1.5), pos[1] + rnd.uniform(-1, 1), pos[2])
        v = (rnd.uniform(0.5, 4) , rnd.uniform(-1.0, spread), rnd.uniform(2, 6))
        lib.key_vis(o, 0, False)
        lib.key_vis(o, f0, True)
        lib.set_interp(o, "CONSTANT")
        x, y, z = p
        vx, vy, vz = v
        for k in range(0, 50):
            t = k / 30
            zz = z + vz * t - 0.5 * G * t * t
            gh = ground_fn(x + vx * t, y + vy * t) + 0.04
            if zz < gh:
                zz = gh
                vx *= 0.9; vy *= 0.9
            o.location = (x + vx * min(t, 0.9), y + vy * min(t, 0.9), zz)
            o.rotation_euler = (t * 9, t * 7, t * 5)
            o.keyframe_insert("location", frame=f0 + k)
            o.keyframe_insert("rotation_euler", frame=f0 + k)


# ------------------------------------------------------------------ office
def office(origin):
    """Railway planning office interior. origin = floor centre (world)."""
    ox, oy, oz = origin
    root = empty("Office", origin)
    W, D, H = 6.0, 5.0, 3.3
    wall = mat("office_wall", (0.55, 0.68, 0.55), rough=0.85, bump=(8, 0.1))
    wall_low = mat("office_wall_low", (0.32, 0.42, 0.32), rough=0.6, coat=0.2)
    floor = bpy.data.materials.new("office_floor")
    floor.use_nodes = True
    nt = floor.node_tree
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 6
    chk.inputs["Color1"].default_value = (0.45, 0.38, 0.3, 1)
    chk.inputs["Color2"].default_value = (0.62, 0.56, 0.48, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
    nt.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.3
    box("of_floor", (W, D, 0.1), (0, 0, -0.05), floor, parent=root)
    box("of_ceil", (W, D, 0.1), (0, 0, H + 0.05), mat("ceil", (0.85, 0.84, 0.8), rough=0.9),
        parent=root)
    # back wall (+y) with a window on the right
    wx0, wx1, wz0, wz1 = 1.0, 2.6, 1.0, 2.5
    box("of_bw_l", (wx0 + W / 2, 0.2, H), ((-W / 2 + wx0) / 2, D / 2, H / 2), wall, parent=root)
    box("of_bw_r", (W / 2 - wx1, 0.2, H), ((W / 2 + wx1) / 2, D / 2, H / 2), wall, parent=root)
    box("of_bw_b", (wx1 - wx0, 0.2, wz0), ((wx0 + wx1) / 2, D / 2, wz0 / 2), wall, parent=root)
    box("of_bw_t", (wx1 - wx0, 0.2, H - wz1), ((wx0 + wx1) / 2, D / 2, (H + wz1) / 2), wall,
        parent=root)
    # dado band
    box("of_dado", (W, 0.02, 1.0), (0, D / 2 - 0.11, 0.5), wall_low, parent=root)
    for sx in (1, -1):
        box("of_sw%d" % sx, (0.2, D, H), (sx * W / 2, 0, H / 2), wall, parent=root)
        box("of_sdado%d" % sx, (0.02, D, 1.0), (sx * (W / 2 - 0.11), 0, 0.5), wall_low, parent=root)
    box("of_fw", (W, 0.2, H), (0, -D / 2, H / 2), wall, parent=root)
    # window grill & frame
    frame = mat("winframe", (0.2, 0.32, 0.4), rough=0.5, metal=0.4)
    for k in range(7):
        cyl("of_grill%d" % k, 0.012, wz1 - wz0, (wx0 + (k + 0.5) * (wx1 - wx0) / 7, D / 2 - 0.02,
            (wz0 + wz1) / 2), frame, parent=root, verts=8)
    box("of_wsill", (wx1 - wx0 + 0.1, 0.3, 0.05), ((wx0 + wx1) / 2, D / 2 - 0.1, wz0), frame,
        parent=root)
    # curtain
    box("of_curtain", (0.5, 0.06, 1.6), (wx0 + 0.1, D / 2 - 0.15, 1.75), mat("curtain",
        (0.7, 0.55, 0.25), rough=0.8, sheen=0.6, bump=(30, 0.3)), bevel=0.02, parent=root)
    # planning board on back wall (left)
    pb = tex_mat("planboard", os.path.join(TEX, "planboard.png"), rough=0.25, coat=0.6)
    board = box("of_board", (2.1, 0.04, 1.35), (-1.0, D / 2 - 0.12, 1.9), pb, parent=root)
    _uv_front(board)
    box("of_boardframe", (2.2, 0.03, 1.45), (-1.0, D / 2 - 0.1, 1.9), mat("alu", (0.7, 0.7, 0.7),
        rough=0.3, metal=1.0), parent=root)
    cal = tex_mat("calendar", os.path.join(TEX, "calendar.png"), rough=0.5)
    c = box("of_cal", (0.45, 0.02, 0.63), (-2.55, D / 2 - 0.11, 1.8), cal, parent=root)
    _uv_front(c)
    # wall clock
    cyl("of_clock", 0.22, 0.05, (0.3, D / 2 - 0.12, 2.75), mat("clockface", (0.95, 0.95, 0.9),
        rough=0.3), axis="Y", parent=root)
    cyl("of_clockrim", 0.24, 0.04, (0.3, D / 2 - 0.1, 2.75), mat("clockrim", (0.1, 0.1, 0.1)),
        axis="Y", parent=root)
    hand = mat("clockhand", (0.05, 0.05, 0.05))
    box("of_ch1", (0.015, 0.01, 0.16), (0.3, D / 2 - 0.155, 2.8), hand, parent=root, rot=(0, 0.6, 0))
    box("of_ch2", (0.01, 0.01, 0.2), (0.3, D / 2 - 0.16, 2.75), hand, parent=root, rot=(0, -1.9, 0))
    # desk
    wood = mat("desk_wood", (0.22, 0.11, 0.05), rough=0.35, coat=0.5, bump=(4, 0.05))
    green_top = mat("desk_baize", (0.05, 0.18, 0.1), rough=0.85, sheen=0.6)
    box("of_desk", (2.2, 1.0, 0.06), (0, 0.2, 0.78), wood, bevel=0.01, parent=root)
    box("of_desktop", (1.6, 0.7, 0.005), (0, 0.2, 0.812), green_top, parent=root)
    for sx in (1, -1):
        box("of_pedestal%d" % sx, (0.5, 0.95, 0.75), (sx * 0.8, 0.2, 0.375), wood, bevel=0.01,
            parent=root)
    box("of_modesty", (1.1, 0.04, 0.6), (0, 0.65, 0.45), wood, parent=root)
    # files stack
    fcols = [(0.75, 0.62, 0.42), (0.55, 0.42, 0.25), (0.8, 0.7, 0.5), (0.35, 0.45, 0.6)]
    rnd = random.Random(3)
    for st, (sx_, sy_) in enumerate(((-0.85, 0.05), (-0.75, 0.45))):
        z = 0.81
        for k in range(rnd.randint(6, 10)):
            h = rnd.uniform(0.025, 0.05)
            box("of_file%d_%d" % (st, k), (0.36, 0.27, h), (sx_ + rnd.uniform(-0.02, 0.02),
                sy_ + rnd.uniform(-0.02, 0.02), z + h / 2), mat("file%d" % (k % 4), fcols[k % 4],
                rough=0.8), parent=root, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
            z += h
        box("of_tape%d" % st, (0.02, 0.28, z - 0.81 + 0.004), (sx_, sy_, (z + 0.81) / 2),
            mat("redtape", (0.6, 0.05, 0.05)), parent=root)
    # telephone
    ph = mat("phone", (0.02, 0.02, 0.02), rough=0.2, coat=0.8)
    box("of_phone", (0.22, 0.18, 0.08), (0.75, 0.05, 0.85), ph, bevel=0.03, parent=root)
    box("of_handset", (0.24, 0.06, 0.05), (0.75, 0.05, 0.915), ph, bevel=0.02, parent=root)
    # nameplate
    npm = tex_mat("nameplate", os.path.join(TEX, "nameplate.png"), rough=0.3, coat=0.6)
    npl = box("of_nameplate", (0.5, 0.02, 0.12), (0.2, -0.22, 0.88), npm, parent=root,
              rot=(-0.35, 0, 0))
    _uv_front(npl)
    # chai glass on desk (cutting chai) + saucer
    glass = mat("chaiglass", (0.9, 0.92, 0.95), rough=0.02, transmission=1.0, ior=1.5)
    chai = mat("chai", (0.45, 0.25, 0.12), rough=0.15, sss=0.3)
    g1 = cyl("of_chaiglass", 0.035, 0.09, (0.45, -0.05, 0.86), glass, r2=0.04, parent=root, verts=20)
    c1 = cyl("of_chai", 0.032, 0.065, (0.45, -0.05, 0.85), chai, r2=0.036, parent=root, verts=20)
    # chair
    leather = mat("chair", (0.08, 0.05, 0.04), rough=0.35, coat=0.4)
    box("of_chairseat", (0.6, 0.55, 0.12), (0, 1.25, 0.5), leather, bevel=0.05, parent=root)
    box("of_chairback", (0.62, 0.12, 0.85), (0, 1.55, 1.0), leather, bevel=0.06, parent=root,
        rot=(-0.12, 0, 0))
    # ceiling fan
    fan = empty("of_fan", (0, 0.3, H - 0.45), root)
    fm = mat("fan", (0.8, 0.78, 0.7), rough=0.4)
    cyl("of_fanrod", 0.02, 0.4, (0, 0.3, H - 0.2), fm, parent=root)
    cyl("of_fanhub", 0.1, 0.08, (0, 0, 0), fm, parent=fan)
    for k in range(3):
        b = box("of_blade%d" % k, (0.6, 0.12, 0.01), (0.38, 0, 0), fm, parent=empty(
            "of_bl%d" % k, (0, 0, 0), fan, rot=(0, 0, k * 2 * math.pi / 3)))
        b.rotation_euler = (0.12, 0, 0)
    # tube light on wall
    cyl("of_tube", 0.02, 1.2, (-1.0, D / 2 - 0.15, 2.85), mat("tube", (1, 1, 1), emit=(1, 0.97, 0.9),
        emit_strength=12), axis="X", parent=root)
    # outside, beyond the window: bright hazy backdrop
    bd = box("of_backdrop", (6, 0.05, 4), ((wx0 + wx1) / 2, D / 2 + 1.5, 1.8), mat(
        "backdrop", (0.9, 0.85, 0.7), emit=(1.0, 0.92, 0.75), emit_strength=2.5), parent=root)
    # lights
    al = bpy.data.lights.new("of_area", "AREA")
    al.energy = 220; al.size = 2.0; al.color = (1.0, 0.92, 0.8)
    alo = bpy.data.objects.new("of_area", al); lib.link(alo)
    alo.parent = root; alo.location = (0, -0.6, H - 0.15)
    fl = bpy.data.lights.new("of_fill", "AREA")
    fl.energy = 160; fl.size = 1.5; fl.color = (0.85, 0.9, 1.0)
    flo = bpy.data.objects.new("of_fill", fl); lib.link(flo)
    flo.parent = root; flo.location = (-1.6, -1.6, 1.8)
    flo.rotation_euler = lib.look_at_rot((-1.6, -1.6, 1.8), (0, 1.0, 1.3))
    wl = bpy.data.lights.new("of_window", "AREA")
    wl.energy = 400; wl.size = 1.6; wl.color = (1.0, 0.85, 0.6)
    wlo = bpy.data.objects.new("of_window", wl); lib.link(wlo)
    wlo.parent = root; wlo.location = ((wx0 + wx1) / 2, D / 2 + 0.3, 1.9)
    wlo.rotation_euler = lib.look_at_rot(((wx0 + wx1) / 2, D / 2 + 0.3, 1.9), (0, 0.8, 1.2))
    return dict(root=root, fan=fan, glass=g1, chai=c1, W=W, D=D, H=H)


def _uv_front(o, flip=False):
    """Map Generated coords so the image faces -Y (towards the room)."""
    for ms in o.material_slots:
        m = ms.material
        nt = m.node_tree
        img = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage")
        tc = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        if flip:
            inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(sep.outputs[0], inv.inputs[1])
            nt.links.new(inv.outputs[0], comb.inputs[0])
        else:
            nt.links.new(sep.outputs[0], comb.inputs[0])
        nt.links.new(sep.outputs[2], comb.inputs[1])
        nt.links.new(comb.outputs[0], img.inputs["Vector"])
        img.extension = "EXTEND"


# ------------------------------------------------------------------ FX v2: cards, sparks, birds
def dust_card_material():
    m = bpy.data.materials.get("dustcard")
    if m:
        return m
    m = bpy.data.materials.new("dustcard")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.remove(N["Principled BSDF"])
    out = N["Material Output"]
    oi = N.new("ShaderNodeObjectInfo")
    tc = N.new("ShaderNodeTexCoord")
    # radial falloff on the card (object coords span -1..1)
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Object"], sep.inputs[0])
    cx = N.new("ShaderNodeCombineXYZ")
    L.new(sep.outputs["X"], cx.inputs["X"]); L.new(sep.outputs["Y"], cx.inputs["Y"])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
    L.new(cx.outputs[0], ln.inputs[0])
    fall = N.new("ShaderNodeMapRange"); fall.interpolation_type = "SMOOTHSTEP"
    L.new(ln.outputs["Value"], fall.inputs["Value"])
    fall.inputs["From Min"].default_value = 1.0
    fall.inputs["From Max"].default_value = 0.15
    # billowing noise; evolves with the object's colour.r (keyed over its life)
    sepc = N.new("ShaderNodeSeparateColor")
    L.new(oi.outputs["Color"], sepc.inputs[0])
    w = N.new("ShaderNodeMath"); w.operation = "MULTIPLY_ADD"
    L.new(sepc.outputs[0], w.inputs[0]); w.inputs[1].default_value = 2.5
    L.new(oi.outputs["Random"], w.inputs[2])
    w2 = N.new("ShaderNodeMath"); w2.operation = "MULTIPLY"
    L.new(oi.outputs["Random"], w2.inputs[0]); w2.inputs[1].default_value = 37.0
    wsum = N.new("ShaderNodeMath"); wsum.operation = "ADD"
    L.new(w.outputs[0], wsum.inputs[0]); L.new(w2.outputs[0], wsum.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 1.4
    nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.6
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(wsum.outputs[0], nz.inputs["W"])
    shp = N.new("ShaderNodeMapRange")
    L.new(nz.outputs["Fac"], shp.inputs["Value"])
    shp.inputs["From Min"].default_value = 0.32
    shp.inputs["From Max"].default_value = 0.68
    a1 = N.new("ShaderNodeMath"); a1.operation = "MULTIPLY"
    L.new(fall.outputs["Result"], a1.inputs[0]); L.new(shp.outputs["Result"], a1.inputs[1])
    a2 = N.new("ShaderNodeMath"); a2.operation = "MULTIPLY"; a2.use_clamp = True
    L.new(a1.outputs[0], a2.inputs[0]); L.new(oi.outputs["Alpha"], a2.inputs[1])
    col = (0.78, 0.63, 0.45, 1)
    dif = N.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = col
    tl = N.new("ShaderNodeBsdfTranslucent"); tl.inputs["Color"].default_value = (0.95, 0.75, 0.5, 1)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = col
    em.inputs["Strength"].default_value = 0.35
    m1 = N.new("ShaderNodeMixShader"); m1.inputs["Fac"].default_value = 0.4
    L.new(dif.outputs[0], m1.inputs[1]); L.new(tl.outputs[0], m1.inputs[2])
    ad = N.new("ShaderNodeAddShader")
    L.new(m1.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent")
    ms = N.new("ShaderNodeMixShader")
    L.new(a2.outputs[0], ms.inputs["Fac"])
    L.new(tr.outputs[0], ms.inputs[1]); L.new(ad.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"
    except Exception:
        pass
    return m


_CARD_MESH = {}


def _card_mesh():
    if "m" not in _CARD_MESH:
        me = bpy.data.meshes.new("dustcard")
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(dust_card_material())
        _CARD_MESH["m"] = me
    return _CARD_MESH["m"]


def dust_card(name, f0, pos, r0, r1, vel=(0, 0, 0), life=60, dens=1.0, seed=0, target=None,
              rise=0.4):
    """Camera-facing billboard dust puff that grows, drifts, rises and fades."""
    o = bpy.data.objects.new(name, _card_mesh())
    lib.link(o)
    o.visible_shadow = False
    if target is not None:
        c = o.constraints.new("DAMPED_TRACK")
        c.target = target
        c.track_axis = "TRACK_Z"
    lib.key_vis(o, 0, False)
    lib.key_vis(o, f0, True)
    lib.key_vis(o, f0 + life + 1, False)
    for k in range(0, life + 1, 2):
        t = k / life
        r = r0 + (r1 - r0) * (1 - (1 - t) ** 2.4)
        o.scale = (r, r, r)
        drag = (1 - math.exp(-3 * t)) / 3
        o.location = (pos[0] + vel[0] * drag * life / 30, pos[1] + vel[1] * drag * life / 30,
                      max(r * 0.45, pos[2] + vel[2] * drag * life / 30 + rise * r * t))
        a = dens * (min(1.0, t * 7) * (1 - t) ** 1.2)
        o.color = (min(1.0, t), 1, 1, a)
        o.keyframe_insert("scale", frame=f0 + k)
        o.keyframe_insert("location", frame=f0 + k)
        o.keyframe_insert("color", frame=f0 + k)
    return o


def spark_material():
    m = mat("spark", (1.0, 0.5, 0.1), rough=0.5, emit=(1.0, 0.55, 0.15), emit_strength=60)
    try:
        m.cycles.emission_sampling = "NONE"
    except Exception:
        pass
    return m


def sparks(name, emitter, f0, f1, rate=4.0, seed=0, ground=0.4, speed=(3.0, 9.0), spread=None,
           life=(5, 12)):
    """Ballistic glowing sparks. emitter(f) -> (pos Vector, base_dir Vector). Motion blur
    turns each tiny sphere into a streak."""
    rnd = random.Random(seed)
    sm = spark_material()
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.018)
    bm.to_mesh(me); bm.free()
    me.materials.append(sm)
    k = 0
    acc = 0.0
    g = 9.81 / 900.0
    for f in range(f0, f1):
        fall_off = 1.0 - (f - f0) / max(1, f1 - f0)
        acc += rate * fall_off
        while acc >= 1.0:
            acc -= 1.0
            pos, base = emitter(f)
            o = bpy.data.objects.new("%s%d" % (name, k), me)
            lib.link(o)
            o.visible_shadow = False
            k += 1
            sp = rnd.uniform(*speed) / 30.0
            d = Vector(base).normalized()
            d = (d + Vector((rnd.gauss(0, 0.5), rnd.gauss(0, 0.5), abs(rnd.gauss(0.4, 0.4)))))
            d.normalize()
            v = d * sp
            p = Vector(pos)
            ln = rnd.randint(*life)
            lib.key_vis(o, 0, False)
            lib.key_vis(o, f, True)
            lib.key_vis(o, f + ln, False)
            for s in range(ln + 1):
                o.location = p
                o.keyframe_insert("location", frame=f + s)
                p = p + v
                v = v - Vector((0, 0, g))
                if p.z < ground and v.z < 0:
                    p.z = ground
                    v = Vector((v.x * 0.5, v.y * 0.5, -v.z * 0.3))
    return k


def bird(name, perch, f_go, heading, seed=0, f_end=480):
    """A crow that sits on a wire and flaps away at f_go along `heading` (xy unit vector)."""
    rnd = random.Random(seed)
    blk = mat("crow", (0.015, 0.015, 0.018), rough=0.5, sheen=0.3)
    beak = mat("crowbeak", (0.05, 0.04, 0.03), rough=0.4)
    root = lib.empty(name)
    body = sphere(name + "_b", 0.09, (0, 0, 0), blk, scale=(1.0, 2.0, 0.9), parent=root,
                  segs=10, rings=6)
    sphere(name + "_h", 0.06, (0, 0.17, 0.05), blk, parent=root, segs=10, rings=6)
    cyl(name + "_k", 0.02, 0.06, (0, 0.24, 0.05), beak, axis="Y", r2=0.002, parent=root, verts=6)
    lib.box(name + "_t", (0.09, 0.14, 0.01), (0, -0.22, 0.0), blk, parent=root)
    wings = []
    for sx in (-1, 1):
        piv = lib.empty(name + "_wp%d" % sx, (sx * 0.06, 0.02, 0.04), root)
        lib.box(name + "_w%d" % sx, (0.32, 0.14, 0.012), (sx * 0.16, 0, 0), blk, parent=piv)
        wings.append((piv, sx))
    hx, hy = heading
    yaw0 = math.atan2(-hx, hy)
    p = Vector(perch)
    climb = rnd.uniform(0.9, 1.4)
    turn = rnd.uniform(-0.5, 0.5)
    sp = rnd.uniform(5.5, 8.0) / 30.0
    flap_rate = rnd.uniform(0.9, 1.2)
    for f in range(max(0, f_go - 2), f_end + 1, 1):
        t = f - f_go
        if t <= 0:
            root.location = p
            root.rotation_euler = (0, 0, yaw0)
            for piv, sx in wings:
                piv.rotation_euler = (0, -sx * 1.25, 0)     # folded down
                piv.keyframe_insert("rotation_euler", frame=f)
        else:
            yaw = yaw0 + turn * min(1.0, t / 40)
            hd = Vector((-math.sin(yaw), math.cos(yaw), 0))
            p = p + hd * sp * min(1.0, t / 6) + Vector((0, 0, sp * climb * math.exp(-t / 50)))
            root.location = p
            root.rotation_euler = (-0.25 * math.exp(-t / 30), 0, yaw)
            ang = 0.9 * math.sin(t * flap_rate * 1.9)
            for piv, sx in wings:
                piv.rotation_euler = (0, sx * ang, 0)
                piv.keyframe_insert("rotation_euler", frame=f)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
    return root
