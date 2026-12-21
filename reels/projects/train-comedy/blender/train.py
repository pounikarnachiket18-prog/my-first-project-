"""Locomotive and coach models (original design)."""
import math
import os

import bmesh
import bpy
from mathutils import Vector

import lib
from lib import box, cyl, empty, mat, sphere
from spec import AC_WIN, COACH, DOOR, GEN_WIN, GAUGE, LOCO, RAIL_TOP

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "tex")


def srgb(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(x) for x in c)


# ------------------------------------------------------------------ shared materials
def M():
    return dict(
        steel=mat("steel", (0.35, 0.36, 0.38), rough=0.35, metal=1.0),
        wheel=mat("wheel", (0.42, 0.42, 0.42), rough=0.3, metal=1.0, bump=(80, 0.05)),
        rust=mat("bogie", (0.06, 0.06, 0.065), rough=0.55, metal=0.4, bump=(30, 0.15)),
        black=mat("blackrubber", (0.02, 0.02, 0.022), rough=0.8),
        spring=mat("spring", (0.55, 0.12, 0.05), rough=0.45, metal=0.6),
        glass=mat("glass_dark", (0.02, 0.025, 0.03), rough=0.03, metal=0.0, coat=1.0),
        interior=mat("interior", (0.10, 0.09, 0.08), rough=0.8),
        seat=mat("seat_blue", (0.06, 0.10, 0.22), rough=0.7),
        lamp=mat("headlamp", (1, 1, 1), emit=(1.0, 0.93, 0.78), emit_strength=60.0),
        lamp_red=mat("lamp_red", (1, 0.1, 0.1), emit=(1, 0.05, 0.03), emit_strength=8.0),
        chrome=mat("chrome", (0.9, 0.9, 0.9), rough=0.08, metal=1.0),
        insul=mat("insulator", (0.85, 0.85, 0.82), rough=0.25, coat=0.6),
        bellow=mat("bellow", (0.03, 0.03, 0.03), rough=0.9, bump=(4, 0.4)),
        bars=mat("bars", (0.25, 0.27, 0.26), rough=0.4, metal=0.8),
        roofgrey=mat("roofgrey", (0.26, 0.27, 0.28), rough=0.5, metal=0.6),
        ceiling=mat("ceiling_light", (1, 1, 1), emit=(1.0, 0.95, 0.85), emit_strength=3.0),
    )


# ------------------------------------------------------------------ body shell
def profile(W, zb, ze, zr, n_roof=10, tumble=0.04):
    """Closed cross-section (y,z) loop, counter-clockwise."""
    pts = []
    hw = W / 2
    pts.append((-hw + tumble, zb))
    pts.append((hw - tumble, zb))
    pts.append((hw, zb + 0.35))
    pts.append((hw, ze))
    # roof arc from (hw, ze) to (-hw, ze) peaking at zr
    for i in range(1, n_roof):
        t = i / n_roof
        a = math.pi * t
        y = hw * math.cos(a)
        z = ze + (zr - ze) * math.sin(a) ** 0.7
        pts.append((y, z))
    pts.append((-hw, ze))
    pts.append((-hw, zb + 0.35))
    return pts


def extrude_profile(name, pts, xs, warp=None):
    """Loft the (y,z) profile through x stations; warp(x,y,z)->(x,y,z) optional."""
    bm = bmesh.new()
    rings = []
    for x in xs:
        ring = []
        for (y, z) in pts:
            p = (x, y, z) if warp is None else warp(x, y, z)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    n = len(pts)
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b = rings[i][j], rings[i][(j + 1) % n]
            c, d = rings[i + 1][(j + 1) % n], rings[i + 1][j]
            bm.faces.new((a, b, c, d))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ------------------------------------------------------------------ bogies
def wheelset(name, parent, x, r, m, axle_len=GAUGE + 0.3):
    ws = empty(name, (x, 0, r), parent)
    cyl(name + "_axle", 0.08, axle_len, (0, 0, 0), m["steel"], axis="Y", parent=ws, verts=16)
    for s in (1, -1):
        y = s * GAUGE / 2
        w = cyl(name + "_w%d" % s, r, 0.14, (0, y, 0), m["wheel"], axis="Y", parent=ws, verts=40,
                bevel=0.01)
        # flange on inner side
        cyl(name + "_f%d" % s, r + 0.035, 0.025, (0, y - s * 0.08, 0), m["wheel"], axis="Y",
            parent=ws, verts=40)
        # hub / disc detail on outer face
        cyl(name + "_h%d" % s, r * 0.45, 0.03, (0, y + s * 0.08, 0), m["rust"], axis="Y",
            parent=ws, verts=24)
        # spoke-like marks so rotation reads on camera
        for k in range(3):
            b_ = box(name + "_mk%d%d" % (s, k), (r * 1.5, 0.012, 0.05), (0, y + s * 0.072, 0),
                     m["rust"], parent=ws, rot=(0, k * math.pi / 3, 0))
    return ws


def helix(name, parent, loc, r, h, turns, wire, m):
    pts = []
    n = int(turns * 16)
    for i in range(n + 1):
        a = 2 * math.pi * turns * i / n
        pts.append((loc[0] + r * math.cos(a), loc[1] + r * math.sin(a), loc[2] + h * i / n))
    return lib.curve_tube(name, pts, wire, m, parent=parent)


def bogie(name, parent, x, axles, spacing, r, m, frame_z=None):
    bg = empty(name, (x, 0, 0), parent)
    fz = r + 0.12 if frame_z is None else frame_z
    span = spacing * (axles - 1) + 1.6
    for s in (1, -1):
        y = s * (GAUGE / 2 + 0.22)
        box(name + "_side%d" % s, (span, 0.16, 0.34), (0, y, fz), m["rust"], bevel=0.03, parent=bg)
        # coil springs over each axle box
        for i in range(axles):
            ax = -spacing * (axles - 1) / 2 + i * spacing
            box(name + "_ab%d%d" % (s, i), (0.34, 0.24, 0.26), (ax, y, r), m["rust"], bevel=0.02,
                parent=bg)
            helix(name + "_sp%d%d" % (s, i), bg, (ax + 0.18, y, r + 0.12), 0.09, 0.3, 4.5, 0.018,
                  m["spring"])
            helix(name + "_sq%d%d" % (s, i), bg, (ax - 0.18, y, r + 0.12), 0.09, 0.3, 4.5, 0.018,
                  m["spring"])
        # damper
        cyl(name + "_dmp%d" % s, 0.05, 0.5, (0.25, y + s * 0.1, fz + 0.25), m["black"], parent=bg,
            rot=(0, 0.5, 0))
    box(name + "_bolster", (0.5, GAUGE + 0.5, 0.3), (0, 0, fz + 0.05), m["rust"], bevel=0.03,
        parent=bg)
    wss = []
    for i in range(axles):
        ax = -spacing * (axles - 1) / 2 + i * spacing
        wss.append(wheelset(name + "_ws%d" % i, bg, ax, r, m))
    return bg, wss


# ------------------------------------------------------------------ coaches
def coach(name, kind, m, people_slots=None):
    """kind: 'ac' or 'gen'. Returns dict(root, wheelsets, doors, body)."""
    L, W, zb, ze, zr = COACH["L"], COACH["W"], COACH["zb"], COACH["ze"], COACH["zr"]
    root = empty(name, (0, 0, RAIL_TOP))
    pts = profile(W, zb, ze, zr)
    xs = [-L / 2 + i * L / 22 for i in range(23)]
    me = extrude_profile(name + "_body", pts, xs)
    body = lib._finish(name + "_body", me, None, parent=root)
    # hollow it (5 cm wall) so windows look into a real interior
    inner = lib.box(name + "_cav", (L - 0.3, W - 0.12, (ze - 0.05) - (zb + 0.07)),
                    (0, 0, (zb + 0.07 + ze - 0.05) / 2), None)
    inner.parent = root
    lib.boolean_cut(body, inner)
    win = AC_WIN if kind == "ac" else GEN_WIN
    cut_parts = []
    for (x, w) in win["items"]:
        c = box("cutw", (w, W + 0.4, win["z1"] - win["z0"]), (x, 0, (win["z0"] + win["z1"]) / 2),
                bevel=0.06 if kind == "ac" else 0.02, segs=3)
        cut_parts.append(c)
    for x in DOOR["xs"]:
        c = box("cutd", (DOOR["w"], W + 0.4, DOOR["z1"] - DOOR["z0"]),
                (x, 0, (DOOR["z0"] + DOOR["z1"]) / 2))
        cut_parts.append(c)
    # merge cutters into one object for a single boolean
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for c in cut_parts:
        tmp = bpy.data.meshes.new_from_object(c.evaluated_get(dg))
        tmp.transform(c.matrix_basis)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bpy.data.objects.remove(c)
    cme = bpy.data.meshes.new("cutall")
    bm.to_mesh(cme)
    bm.free()
    cutter = bpy.data.objects.new("cutall", cme)
    lib.link(cutter)
    cutter.parent = root
    lib.boolean_cut(body, cutter)
    if kind == "ac":
        livery = lib.image_mat("livery_ac", os.path.join(TEX, "coach_ac.png"), rough=0.32,
                               coat=0.5, length=L, height=ze - zb, x0=-L / 2, z0=zb,
                               base=srgb((30, 56, 112)), roof=(0.11, 0.1, 0.095), grime=0.3)
    else:
        livery = lib.image_mat("livery_gen", os.path.join(TEX, "coach_gen.png"), rough=0.4,
                               coat=0.25, length=L, height=ze - zb, x0=-L / 2, z0=zb,
                               base=srgb((110, 30, 26)), roof=(0.09, 0.075, 0.065), grime=0.7)
    body.data.materials.clear()
    body.data.materials.append(livery)
    body.data.materials.append(m["interior"])
    # interior faces (normals pointing inward toward centre) get interior material
    for p in body.data.polygons:
        c = p.center
        n = p.normal
        inward = (abs(c.y) < W / 2 - 0.03 and c.z < zr - 0.06 and c.z > zb + 0.03 and
                  abs(c.x) < L / 2 - 0.1)
        p.material_index = 1 if inward else 0
        p.use_smooth = abs(n.x) < 0.3 and c.z > ze - 0.05
    md = body.modifiers.new("bev", "BEVEL")
    md.width = 0.015
    md.segments = 2
    md.limit_method = "ANGLE"
    # interior: floor, seats, ceiling lights
    box(name + "_floor", (L - 0.4, W - 0.2, 0.08), (0, 0, zb + 0.1), m["interior"], parent=root)
    box(name + "_ceil", (L - 1.0, 0.25, 0.03), (0, 0, zr - 0.2), m["ceiling"], parent=root)
    for (x, w) in win["items"]:
        for s in (1, -1):
            box(name + "_seat%d_%d" % (int(x * 10), s), (0.5, 0.9, 0.5),
                (x + 0.35, s * 0.85, zb + 0.45), m["seat"], bevel=0.05, parent=root)
            box(name + "_back%d_%d" % (int(x * 10), s), (0.12, 0.9, 0.8),
                (x + 0.62, s * 0.85, zb + 0.85), m["seat"], bevel=0.04, parent=root)
    # glazing / bars
    for (x, w) in win["items"]:
        zc = (win["z0"] + win["z1"]) / 2
        h = win["z1"] - win["z0"]
        for s in (1, -1):
            if kind == "ac":
                box(name + "_gl%d%d" % (int(x * 10), s), (w - 0.04, 0.02, h - 0.04),
                    (x, s * (W / 2 - 0.05), zc), m["glass"], parent=root)
            else:
                nb = 5
                for k in range(nb):
                    bx = x - w / 2 + (k + 1) * w / (nb + 1)
                    cyl(name + "_bar%d%d%d" % (int(x * 10), s, k), 0.012, h,
                        (bx, s * (W / 2 - 0.03), zc), m["bars"], parent=root, verts=8)
                # half-raised shutter
                box(name + "_sh%d%d" % (int(x * 10), s), (w, 0.03, 0.18),
                    (x, s * (W / 2 - 0.06), win["z1"] - 0.09), m["bars"], parent=root)
    # doors (hinged on the end side of the opening; open outward)
    doors = []
    for i, x in enumerate(DOOR["xs"]):
        for s in (1, -1):
            sign_end = 1 if x > 0 else -1
            hinge_x = x + sign_end * DOOR["w"] / 2
            hg = empty(name + "_hinge%d%d" % (i, s), (hinge_x, s * (W / 2 - 0.02), 0), root)
            d = box(name + "_door%d%d" % (i, s), (DOOR["w"] - 0.02, 0.05, DOOR["z1"] - DOOR["z0"]),
                    (-sign_end * DOOR["w"] / 2, 0, (DOOR["z0"] + DOOR["z1"]) / 2), livery,
                    bevel=0.01, parent=hg)
            box(name + "_dwin%d%d" % (i, s), (0.36, 0.06, 0.5),
                (-sign_end * DOOR["w"] / 2, 0, 2.5), m["glass"], parent=hg)
            # door footstep
            box(name + "_step%d%d" % (i, s), (DOOR["w"], 0.3, 0.04),
                (x, s * (W / 2 + 0.08), 0.55), m["steel"], parent=root)
            box(name + "_step2%d%d" % (i, s), (DOOR["w"], 0.3, 0.04),
                (x, s * (W / 2 + 0.06), 0.15 + 0.0), m["steel"], parent=root)
            # grab rails
            for gx in (x - DOOR["w"] / 2 - 0.05, x + DOOR["w"] / 2 + 0.05):
                cyl(name + "_grab%d%d%d" % (i, s, int(gx * 10)), 0.02, 1.4,
                    (gx, s * (W / 2 + 0.07), 1.9), m["chrome"], parent=root, verts=10)
            doors.append(dict(hinge=hg, x=x, side=s, end=sign_end))
    # bellows at both ends
    for s in (1, -1):
        box(name + "_bel%d" % s, (0.5, 2.3, 2.8), (s * (L / 2 + 0.22), 0, 2.35), m["bellow"],
            bevel=0.08, parent=root)
        # coupler
        box(name + "_cpl%d" % s, (0.6, 0.3, 0.3), (s * (L / 2 + 0.25), 0, 0.45), m["rust"],
            bevel=0.04, parent=root)
    # underframe & equipment
    box(name + "_uf", (L - 1.0, W - 0.5, 0.25), (0, 0, zb - 0.1), m["rust"], parent=root)
    for x in (-3.5, 0.2, 3.6):
        box(name + "_eq%d" % int(x * 10), (1.8, 1.8, 0.55), (x, 0, zb - 0.45), m["rust"],
            bevel=0.03, parent=root)
    # roof equipment
    if kind == "ac":
        for x in (-7.5, 7.5):
            box(name + "_acu%d" % int(x), (2.6, 1.8, 0.35), (x, 0, zr - 0.02), m["roofgrey"],
                bevel=0.06, parent=root)
            for fx in (-0.6, 0.6):
                cyl(name + "_fan%d%d" % (int(x), int(fx * 10)), 0.33, 0.05,
                    (x + fx, 0, zr + 0.17), m["black"], parent=root)
    else:
        for i in range(8):
            x = -8.75 + i * 2.5
            cyl(name + "_vent%d" % i, 0.16, 0.18, (x, 0, zr + 0.02), m["roofgrey"], parent=root,
                verts=16)
            sphere(name + "_ventc%d" % i, 0.19, (x, 0, zr + 0.11), m["roofgrey"],
                   scale=(1, 1, 0.35), parent=root, segs=16, rings=8)
    # bogies
    wss = []
    for bx in (-7.6, 7.6):
        bg, w = bogie(name + "_bg%d" % int(bx), root, bx, 2, 2.56, 0.46, m)
        wss += w
    return dict(root=root, ws=wss, wr=0.46, doors=doors, body=body, L=L, kind=kind)


# ------------------------------------------------------------------ locomotive
NOSE_LEN = 0.0      # classic flat-fronted box cab


def nose_w(z):
    zb, ze, zr, hw = LOCO["zb"], LOCO["ze"], LOCO["zr"], LOCO["W"] / 2
    if z <= zb + 0.35:
        return hw - 0.02 * (1 - (z - zb) / 0.35)
    if z <= ze:
        return hw
    sa = min(1.0, ((z - ze) / (zr - ze)) ** (1 / 0.7))
    return max(0.05, hw * math.sqrt(max(0.0, 1 - sa * sa)))


def nose_rake(z):
    if z < 2.45:
        return 1.0
    return 1.0 - 0.62 * ((z - 2.45) / (LOCO["zr"] - 2.45)) ** 0.9


def nose_front_x(z):
    return LOCO["L"] / 2 - NOSE_LEN + NOSE_LEN * nose_rake(z)


def nose_point(L, y, z, s=1):
    return Vector((s * nose_front_x(z), y, z))


def nose_mesh(name, s):
    """Cab nose lofted from horizontal slices (rounded plan, raked windscreen)."""
    xf = LOCO["L"] / 2 - NOSE_LEN
    zb, zr = LOCO["zb"], LOCO["zr"]
    zs = [zb + (zr - 0.02 - zb) * (i / 22) ** 0.85 for i in range(23)]
    bm = bmesh.new()
    rings = []
    for z in zs:
        w = nose_w(z)
        xF = nose_front_x(z)
        rc = min(0.55 + 0.2 * (z - zb) / (zr - zb), w * 0.95, (xF - xf) * 0.9)
        pts = []
        for i in range(6):            # side (-y) going forward
            pts.append((xf + (xF - rc - xf) * i / 5, -w))
        for i in range(1, 7):         # corner
            a = -math.pi / 2 + (math.pi / 2) * i / 6
            pts.append((xF - rc + rc * math.cos(a), -w + rc + rc * math.sin(a)))
        for i in range(1, 9):         # front
            pts.append((xF, -w + rc + (2 * w - 2 * rc) * i / 9))
        for i in range(0, 7):         # corner
            a = (math.pi / 2) * i / 6
            pts.append((xF - rc + rc * math.cos(a), w - rc + rc * math.sin(a)))
        for i in range(1, 6):         # side (+y) going back
            pts.append((xF - rc - (xF - rc - xf) * i / 5, w))
        rings.append([bm.verts.new((s * x, y, z)) for (x, y) in pts])
    n = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(n):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n],
                          rings[i + 1][j]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def hazard_mat():
    m = bpy.data.materials.get("hazard")
    if m:
        return m
    m = bpy.data.materials.new("hazard")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(sep.outputs["Y"], ad.inputs[0]); nt.links.new(sep.outputs["Z"], ad.inputs[1])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 3.2
    nt.links.new(ad.outputs[0], mu.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
    nt.links.new(mu.outputs[0], fr.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"
    rp.color_ramp.elements[0].color = (0.75, 0.48, 0.02, 1)
    rp.color_ramp.elements[1].position = 0.5
    rp.color_ramp.elements[1].color = (0.02, 0.02, 0.02, 1)
    nt.links.new(fr.outputs[0], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    return m


def locomotive(name, m):
    L, W, zb, ze, zr = LOCO["L"], LOCO["W"], LOCO["zb"], LOCO["ze"], LOCO["zr"]
    root = empty(name, (0, 0, RAIL_TOP))
    pts = profile(W, zb, ze, zr, tumble=0.02)
    xf = L / 2
    xs = [-xf + i * (2 * xf) / 18 for i in range(19)]
    me = extrude_profile(name + "_body", pts, xs)
    body = lib._finish(name + "_body", me, None, parent=root)
    noses = []
    livery = lib.image_mat("livery_loco", os.path.join(TEX, "loco.png"), rough=0.28, coat=0.7,
                           length=L, height=ze - zb, x0=-L / 2, z0=zb,
                           base=srgb((128, 36, 28)), roof=(0.12, 0.11, 0.1), grime=0.5)
    # nose material: horizontal bands by height
    nose = bpy.data.materials.new("loco_nose")
    nose.use_nodes = True
    nt = nose.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.28
    b.inputs["Coat Weight"].default_value = 0.7
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = zb
    mr.inputs["From Max"].default_value = zr
    nt.links.new(sep.outputs[2], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    def zf(z):
        return (z - zb) / (zr - zb)
    cr.elements[0].color = srgb((30, 28, 28)) + (1,)
    cr.elements[1].position = zf(1.55)
    cr.elements[1].color = srgb((128, 36, 28)) + (1,)
    e = cr.elements.new(zf(2.15)); e.color = srgb((236, 228, 210)) + (1,)
    e = cr.elements.new(zf(2.35)); e.color = srgb((128, 36, 28)) + (1,)
    e = cr.elements.new(zf(3.4)); e.color = srgb((236, 228, 210)) + (1,)
    e = cr.elements.new(zf(3.48)); e.color = srgb((128, 36, 28)) + (1,)
    e = cr.elements.new(zf(3.8)); e.color = (0.12, 0.11, 0.1, 1)
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    for ob in [body] + noses:
        ob.data.materials.append(livery)
        ob.data.materials.append(nose)
        for p in ob.data.polygons:
            n = p.normal
            p.material_index = 1 if (abs(n.x) > 0.5 and n.z < 0.7) else 0
            p.use_smooth = True
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = 0.03
        md.segments = 3
        md.limit_method = "ANGLE"
        md.angle_limit = math.radians(50)
        md.harden_normals = True
    # windscreens (both cabs)
    for s in (1, -1):
        fx = s * (L / 2 + 0.012)
        for yc in (-0.66, 0.66):
            box(name + "_wsf%d%d" % (s, int(yc * 10)), (0.04, 1.02, 0.86), (fx, yc, 2.98),
                m["black"], bevel=0.02, parent=root)
            box(name + "_wsc%d%d" % (s, int(yc * 10)), (0.03, 0.9, 0.74), (fx + s * 0.012, yc, 2.98),
                m["glass"], parent=root)
            box(name + "_wiper%d%d" % (s, int(yc * 10)), (0.02, 0.5, 0.025),
                (fx + s * 0.035, yc + 0.1, 2.72), m["black"], parent=root, rot=(0.5, 0, 0))
        # sunshade visors over the windscreens
        box(name + "_visor%d" % s, (0.28, 2.5, 0.04), (fx + s * 0.12, 0, 3.45), m["rust"],
            parent=root, rot=(0, s * 0.12, 0))
        # headlights: lower pair + roof twin
        for y in (-0.78, 0.78):
            p = nose_point(L, y, 2.0, s)
            cyl(name + "_hlr%d%d" % (s, int(y * 10)), 0.16, 0.08, (p.x + s * 0.0, y, 2.0),
                m["chrome"], axis="X", parent=root)
            cyl(name + "_hl%d%d" % (s, int(y * 10)), 0.12, 0.04, (p.x + s * 0.045, y, 2.0),
                m["lamp"] if s > 0 else m["lamp_red"], axis="X", parent=root)
            # marker lights
            cyl(name + "_mk%d%d" % (s, int(y * 10)), 0.06, 0.04, (p.x + s * 0.03, y * 1.15, 1.62),
                m["lamp_red"] if s < 0 else m["lamp"], axis="X", parent=root)
        pr = nose_point(L, 0, 3.85, s)
        box(name + "_hlbox%d" % s, (0.3, 0.75, 0.24), (pr.x - s * 0.05, 0, 3.92), m["black"],
            bevel=0.04, parent=root)
        for y in (-0.18, 0.18):
            cyl(name + "_hlt%d%d" % (s, int(y * 10)), 0.08, 0.03, (pr.x + s * 0.11, y, 3.92),
                m["lamp"] if s > 0 else m["black"], axis="X", parent=root)
        # pilot / cow-catcher + buffers + coupler
        pf = nose_point(L, 0, 1.3, s)
        verts = [(0, -1.45, 0.35), (0, 1.45, 0.35), (0, 1.45, 1.25), (0, -1.45, 1.25),
                 (s * 0.55, -0.9, 0.16), (s * 0.55, 0.9, 0.16), (s * 0.35, 1.2, 1.0),
                 (s * 0.35, -1.2, 1.0)]
        verts = [(pf.x + v[0], v[1], v[2]) for v in verts]
        faces = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 4, 7, 3), (1, 5, 4, 0), (2, 6, 5, 1), (3, 7, 6, 2)]
        pil = lib.mesh_from_pydata(name + "_pilot%d" % s, verts, faces, hazard_mat(), parent=root)
        md = pil.modifiers.new("bev", "BEVEL"); md.width = 0.03; md.segments = 2
        for y in (-0.88, 0.88):
            cyl(name + "_buf%d%d" % (s, int(y * 10)), 0.11, 0.5, (pf.x + s * 0.3, y, 1.12),
                m["steel"], axis="X", parent=root)
            cyl(name + "_bufh%d%d" % (s, int(y * 10)), 0.2, 0.05, (pf.x + s * 0.56, y, 1.12),
                m["steel"], axis="X", parent=root)
        box(name + "_cpl%d" % s, (0.7, 0.32, 0.3), (pf.x + s * 0.35, 0, 0.95), m["rust"],
            bevel=0.04, parent=root)
        # cab grab rails & steps
        for y in (-1.5, 1.5):
            cyl(name + "_cgrab%d%d" % (s, int(y)), 0.02, 1.4, (s * 7.35, y * 1.03, 2.2), m["chrome"],
                parent=root, verts=10)
            box(name + "_cstep%d%d" % (s, int(y)), (0.6, 0.28, 0.04), (s * 7.0, y * 1.02, 0.6),
                m["steel"], parent=root)
        # cab side windows
        for sy in (1, -1):
            box(name + "_csw%d%d" % (s, sy), (0.85, 0.03, 0.6), (s * 8.25, sy * (W / 2 + 0.005), 2.98),
                m["glass"], bevel=0.02, parent=root)
            box(name + "_cdoor%d%d" % (s, sy), (0.68, 0.025, 1.9),
                (s * 7.0, sy * (W / 2 + 0.004), 2.4), m["glass"] if False else m["rust"],
                parent=root).scale = (1, 1, 1)
    # roof: pantograph, insulators, equipment
    box(name + "_roofeq", (6.0, 1.6, 0.25), (0, 0, zr + 0.05), m["roofgrey"], bevel=0.05,
        parent=root)
    for x in (-2.5, -1.0, 1.0, 2.5):
        cyl(name + "_ins%d" % int(x * 10), 0.07, 0.35, (x, 0.45, zr + 0.3), m["insul"], parent=root,
            verts=12)
        for k in range(4):
            cyl(name + "_insd%d%d" % (int(x * 10), k), 0.11, 0.02, (x, 0.45, zr + 0.18 + k * 0.08),
                m["insul"], parent=root, verts=16)
    panto = empty(name + "_panto", (5.0, 0, zr + 0.25), root)
    cyl(name + "_pbase", 0.06, 1.8, (0, 0, 0.0), m["steel"], axis="Y", parent=panto)
    for y in (-0.55, 0.55):
        cyl(name + "_parm1%d" % int(y * 10), 0.035, 1.9, (-0.75, y, 0.55), m["steel"], parent=panto,
            rot=(0, -1.0, 0))
        cyl(name + "_parm2%d" % int(y * 10), 0.03, 1.8, (-0.6, y * 0.6, 1.45), m["steel"],
            parent=panto, rot=(0, 1.15, 0))
    box(name + "_phead", (0.25, 1.9, 0.05), (0.15, 0, 1.85), m["chrome"], parent=panto)
    for y in (-0.95, 0.95):
        cyl(name + "_phorn%d" % int(y * 10), 0.02, 0.4, (0.15, y * 1.08, 1.78), m["chrome"],
            parent=panto, rot=(math.copysign(0.8, y), 0, 0))
    # horn
    for y in (-0.25, 0.25):
        cyl(name + "_horn%d" % int(y * 10), 0.06, 0.4, (8.0, y, zr + 0.12), m["chrome"], axis="X",
            parent=root, r2=0.12)
    # underframe tanks between bogies
    box(name + "_tank", (6.0, 2.2, 0.7), (0, 0, 0.85), m["rust"], bevel=0.12, parent=root)
    box(name + "_skirt", (L - 3.8, W - 0.1, 0.18), (0, 0, zb - 0.05), m["rust"], parent=root)
    wss = []
    for bx in (-6.2, 6.2):
        bg, w = bogie(name + "_bg%d" % int(bx), root, bx, 3, 1.9, 0.55, m)
        wss += w
    return dict(root=root, ws=wss, wr=0.55, body=body, L=L, panto=panto)


def freight_wagon(name, m):
    """Covered goods wagon (rusty red) that the train hits."""
    root = empty(name, (0, 0, RAIL_TOP))
    L = 14.5
    red = mat("wagon_red", (0.32, 0.07, 0.04), rough=0.6, metal=0.2, bump=(12, 0.2))
    box(name + "_body", (L, 3.15, 2.9), (0, 0, 2.55), red, bevel=0.04, parent=root)
    # vertical ribs
    for i in range(13):
        x = -L / 2 + 0.5 + i * (L - 1.0) / 12
        for s in (1, -1):
            box(name + "_rib%d%d" % (i, s), (0.08, 0.06, 2.8), (x, s * 1.6, 2.55), red,
                parent=root)
    # roof
    pts = profile(3.25, 3.95, 3.95, 4.3, tumble=0)
    me = extrude_profile(name + "_roof", [(y, z) for (y, z) in pts if z >= 3.95],
                         [-L / 2 - 0.05, L / 2 + 0.05])
    lib._finish(name + "_roof", me, red, parent=root)
    box(name + "_door1", (3.0, 0.08, 2.4), (0, 1.62, 2.4), mat("wagon_door", (0.25, 0.06, 0.04),
        rough=0.65, bump=(20, 0.2)), parent=root)
    box(name + "_uf", (L, 2.8, 0.35), (0, 0, 1.0), m["rust"], parent=root)
    for s in (1, -1):
        box(name + "_cpl%d" % s, (0.6, 0.3, 0.3), (s * (L / 2 + 0.25), 0, 0.95), m["rust"],
            parent=root)
        for y in (-0.88, 0.88):
            cyl(name + "_buf%d%d" % (s, int(y * 10)), 0.2, 0.05, (s * (L / 2 + 0.4), y, 1.12),
                m["steel"], axis="X", parent=root)
    wss = []
    for bx in (-4.8, 4.8):
        bg, w = bogie(name + "_bg%d" % int(bx), root, bx, 2, 2.0, 0.5, m)
        wss += w
    return dict(root=root, ws=wss, L=L)
