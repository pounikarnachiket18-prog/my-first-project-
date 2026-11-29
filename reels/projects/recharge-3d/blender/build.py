"""
Blender scene builder + renderer for "How a ₹10 scratch card worked".

Every set is modelled procedurally (no downloaded assets). Each SHOT builds a
fresh scene and renders a frame range to renders/<shot>/####.png.

  python build.py <shot> [--preview] [--frames 1-10] [--still N]
  python build.py all

Shots run at 15 fps (the compositor holds each frame for two video frames).
Resolution 720x1280 (upscaled in the compositor; text overlays stay 1080p).
"""
import bpy, bmesh, math, json, os, sys, random, shutil
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TEX = os.path.join(PROJ, "textures", "out")
OUT = os.path.join(PROJ, "renders")
FPS = 15
PIN = "8413209755623108"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in args

# ===================================================================== core helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 4 if PREVIEW else 12
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.use_persistent_data = True
    sc.render.resolution_x = 270 if PREVIEW else 720
    sc.render.resolution_y = 480 if PREVIEW else 1280
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
        for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
            try:
                sc.view_settings.look = look
                break
            except Exception:
                pass
    except Exception:
        pass
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    return sc


def world(color, strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = strength


def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, emit=None, emit_strength=0.0, transmission=0.0, alpha=1.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit is not None:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_strength
    if transmission:
        p.inputs["Transmission Weight"].default_value = transmission
        p.inputs["IOR"].default_value = 1.45
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    if coat:
        p.inputs["Coat Weight"].default_value = coat
    return m


def img_mat(name, path, rough=0.45, emission=0.0, alpha=False, sequence=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    im = bpy.data.images.load(path)
    if sequence:
        im.source = "SEQUENCE"
        tex.image_user.frame_duration = sequence
        tex.image_user.frame_start = 1
        tex.image_user.frame_offset = 0
        tex.image_user.use_auto_refresh = True
    tex.image = im
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    if alpha:
        nt.links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
    if emission:
        nt.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emission
    p.inputs["Roughness"].default_value = rough
    return m


def link(obj, col=None):
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def box(name, size, loc=(0, 0, 0), m=None, bevel=0.0, segs=3, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = segs; b.limit_method = "NONE"; b.harden_normals = True
    if m: o.data.materials.append(m)
    for f in me.polygons: f.use_smooth = bool(bevel)
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, verts=48, bevel=0.0, rot=(0, 0, 0), r2=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"; b.harden_normals = True
    if m: o.data.materials.append(m)
    for f in me.polygons: f.use_smooth = abs(f.normal.z) < 0.5
    return o


def plane(name, w, h, loc=(0, 0, 0), m=None, rot=(0, 0, 0), thick=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UV")
    uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    o = link(bpy.data.objects.new(name, me))
    o.location = loc; o.rotation_euler = rot
    if thick:
        s = o.modifiers.new("solid", "SOLIDIFY"); s.thickness = thick; s.offset = -1
    if m: o.data.materials.append(m)
    return o


def text(name, body, size, loc, m, rot=(0, 0, 0), extrude=0.0, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = "CENTER"
    o = link(bpy.data.objects.new(name, cu))
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m)
    return o


def empty(name, loc=(0, 0, 0)):
    o = link(bpy.data.objects.new(name, None))
    o.location = loc
    return o


def camera(name, loc, target, lens=50, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.002
    cd.clip_end = 60
    cd.sensor_fit = "VERTICAL" if False else "AUTO"
    o = link(bpy.data.objects.new(name, cd))
    o.location = loc
    tgt = target if isinstance(target, bpy.types.Object) else empty(name + "_tgt", target)
    c = o.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_object = focus if focus is not None else tgt
    bpy.context.scene.camera = o
    return o, tgt


def key(o, f, interp=None, **props):
    for k, v in props.items():
        setattr(o, k, v)
        o.keyframe_insert(data_path=k, frame=f)
    if interp and o.animation_data and o.animation_data.action:
        set_interp(o, interp)


def set_interp(o, interp):
    act = o.animation_data.action
    fcs = []
    if hasattr(act, "fcurves"):
        fcs = list(act.fcurves)
    if not fcs and hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcs += list(cb.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def area_light(name, loc, target, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.energy = energy; ld.color = color
    o = link(bpy.data.objects.new(name, ld)); o.location = loc
    t = empty(name + "_t", target)
    c = o.constraints.new("TRACK_TO"); c.target = t; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o


def sun(rot, energy, color=(1, 1, 1), angle=0.03):
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = energy; ld.color = color; ld.angle = angle
    o = link(bpy.data.objects.new("sun", ld)); o.rotation_euler = rot
    return o


def project(points):
    """World points -> compositor pixel coords (1080x1920)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.frame_set(sc.frame_end)
    bpy.context.view_layer.update()
    out = {}
    for k, p in points.items():
        co = world_to_camera_view(sc, sc.camera, Vector(p))
        out[k] = [round(co.x * 1080, 1), round((1 - co.y) * 1920, 1)]
    return out


def render(shot, frames, meta=None):
    sc = bpy.context.scene
    d = os.path.join(OUT, shot + ("_preview" if PREVIEW else ""))
    os.makedirs(d, exist_ok=True)
    if "--frames" in args:
        a, b = args[args.index("--frames") + 1].split("-")
        frames = range(int(a), int(b) + 1)
    if "--still" in args:
        frames = [int(args[args.index("--still") + 1])]
    if meta is not None:
        with open(os.path.join(OUT, shot + ".json"), "w") as f:
            json.dump(meta, f, indent=1)
    for fr in frames:
        sc.frame_set(fr)
        sc.render.filepath = os.path.join(d, f"{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[{shot}] frame {fr} done", flush=True)


# ===================================================================== materials
def wood_mat():
    """Long-grain desk wood: stretched noise streaks + fine pores + soft lacquer."""
    m = bpy.data.materials.new("wood"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.7, 26.0, 1.0)
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 2.5; n1.inputs["Detail"].default_value = 9; n1.inputs["Distortion"].default_value = 1.2
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 140; n2.inputs["Detail"].default_value = 2
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.13, 0.05, 0.018, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.40, 0.18, 0.07, 1)
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.25
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], n1.inputs["Vector"])
    L.new(mp.outputs["Vector"], n2.inputs["Vector"])
    L.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], mix.inputs["A"])
    L.new(n2.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    L.new(n2.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Roughness"].default_value = 0.34
    p.inputs["Coat Weight"].default_value = 0.3
    return m


def grid_floor(size=30, color=(0.2, 0.75, 0.95), strength=0.5, scale=2.5, base=(0.008, 0.012, 0.02)):
    m = bpy.data.materials.new("gridfloor"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Roughness"].default_value = 0.22
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Color1"].default_value = (0, 0, 0, 1); br.inputs["Color2"].default_value = (0, 0, 0, 1)
    br.inputs["Mortar"].default_value = (*color, 1)
    br.offset = 0.0
    br.squash = 1.0
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    L.new(br.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = strength
    return plane("floor", size, size, (0, 0, 0), m)


def blueprint_override():
    """X-ray blueprint look: dark navy body with cyan glowing edges."""
    m = bpy.data.materials.new("blueprint"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N["Principled BSDF"])
    out = N["Material Output"]
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.004, 0.012, 0.03, 1)
    ramp.color_ramp.elements[1].color = (0.35, 0.85, 1.0, 1)
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 2.2
    L.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"], em.inputs["Color"])
    L.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


# ===================================================================== props
def make_card(name="card", tex="card_sealed.png", seq=None, loc=(0, 0, 0.0003), rotz=0.0, scale=1.0):
    w, h = 0.09 * scale, 0.04 * scale
    path = os.path.join(TEX, tex)
    m = img_mat(name + "_m", path, rough=0.42, sequence=seq)
    o = plane(name, w, h, loc, m, rot=(0, 0, rotz), thick=0.0005 * scale)
    return o


def card_local_to_world(card, px, py):
    """card texture coords (0..900, 0..400) -> world"""
    w, h = 0.09 * card.scale.x, 0.04 * card.scale.y
    v = Vector(((px / 900 - 0.5) * 0.09, (0.5 - py / 400) * 0.04, 0))
    return card.matrix_world @ v


def make_coin(name="coin", loc=(0, 0, 0)):
    metal = mat(name + "_m", (0.42, 0.43, 0.45), rough=0.3, metal=1.0)
    root = empty(name + "_root", loc)
    c = cyl(name, 0.0125, 0.0017, (0, 0, 0), metal, verts=64, bevel=0.0004)
    c.parent = root
    # knurled rim
    for i in range(90):
        a = i / 90 * math.tau
        r = box(f"{name}_k{i}", (0.0004, 0.0003, 0.0016), (math.cos(a) * 0.0126, math.sin(a) * 0.0126, 0), metal, rot=(0, 0, a))
        r.parent = root
    ring = cyl(name + "_ring", 0.0112, 0.0019, (0, 0, 0), metal, verts=64, r2=0.0112)
    ring.parent = root
    inner = cyl(name + "_in", 0.0105, 0.0018, (0, 0, 0.00012), metal, verts=64)
    inner.parent = root
    t1 = text(name + "_1", "1", 0.011, (0.0, -0.001, 0.00095), metal, extrude=0.00012)
    t1.parent = root
    t2 = text(name + "_r", "₹", 0.0042, (0.0, 0.0062, 0.00095), metal, extrude=0.0001)
    t2.parent = root
    return root


def make_phone(name="phone", loc=(0, 0, 0), rotz=0.0, lcd="lcd/idle.png", lcd_seq=None):
    root = empty(name + "_root", loc)
    root.rotation_euler = (0, 0, rotz)
    body_m = mat("ph_body", (0.06, 0.09, 0.2), rough=0.35, coat=0.4)
    face_m = mat("ph_face", (0.52, 0.58, 0.68), rough=0.3, metal=0.35)
    key_m = mat("ph_key", (0.78, 0.81, 0.86), rough=0.35)
    dark = mat("ph_dark", (0.02, 0.025, 0.03), rough=0.5)
    ink = mat("ph_ink", (0.04, 0.05, 0.08), rough=0.6)
    parts = {}
    b = box(name + "_body", (0.048, 0.112, 0.016), (0, 0, 0.008), body_m, bevel=0.0075, segs=6); b.parent = root
    f = box(name + "_face", (0.042, 0.06, 0.0016), (0, 0.022, 0.0162), face_m, bevel=0.0007, segs=4); f.parent = root
    bez = box(name + "_bez", (0.03, 0.027, 0.0006), (0, 0.025, 0.0172), dark, bevel=0.0012, segs=3); bez.parent = root
    lm = img_mat("ph_lcd", os.path.join(TEX, lcd_seq[0] if lcd_seq else lcd), rough=0.3, emission=0.55, sequence=lcd_seq[1] if lcd_seq else None)
    scr = plane(name + "_lcd", 0.0255, 0.02, (0, 0.025, 0.01755), lm); scr.parent = root
    spk = box(name + "_spk", (0.012, 0.0016, 0.0005), (0, 0.044, 0.0172), dark, bevel=0.0007); spk.parent = root
    nav = cyl(name + "_nav", 0.0085, 0.0024, (0, 0.0045, 0.0168), key_m, bevel=0.0008); nav.scale = (1.0, 0.42, 1); nav.parent = root
    for sx, col in ((-0.0135, (0.1, 0.5, 0.2)), (0.0135, (0.6, 0.1, 0.1))):
        k = cyl(name + f"_call{sx}", 0.0042, 0.0022, (sx, 0.0015, 0.0166), mat("ph_c", (0.7, 0.73, 0.78), 0.35), bevel=0.0007)
        k.scale = (1, 0.55, 1); k.parent = root
    labels = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"]
    keys = {}
    for i, lb in enumerate(labels):
        cx = (i % 3 - 1) * 0.0128
        cy = -0.0095 - (i // 3) * 0.0098
        kr = empty(name + f"_kroot{lb}", (cx, cy, 0.0164)); kr.parent = root
        k = cyl(name + f"_key{lb}", 0.0052, 0.0026, (0, 0, 0), key_m, bevel=0.0008); k.scale = (1.0, 0.62, 1); k.parent = kr
        t = text(name + f"_kt{lb}", lb, 0.0045, (0, -0.0002, 0.00135), ink); t.parent = kr
        keys[lb] = kr
    parts["keys"] = keys
    parts["nav"] = nav
    parts["root"] = root
    return parts


def make_desk_set(card_tex="card_sealed.png", card_seq=None, coin_on_desk=True, phone_lcd="lcd/idle.png", phone_seq=None, warm=1.0):
    sc = bpy.context.scene
    world((0.09, 0.06, 0.04), 0.5)
    desk = box("desk", (2.4, 1.4, 0.04), (0, 0.2, -0.02), wood_mat())
    wall = box("wall", (3.0, 0.05, 1.6), (0, 0.75, 0.8), mat("wall", (0.55, 0.46, 0.36), 0.9))
    # props in the background (soft in depth of field)
    book_cols = [(0.08, 0.25, 0.45), (0.55, 0.12, 0.1), (0.15, 0.4, 0.25), (0.7, 0.55, 0.2)]
    for i, c in enumerate(book_cols):
        box(f"book{i}", (0.2 - i * 0.01, 0.14, 0.022), (-0.26 + i * 0.004, 0.33, 0.011 + i * 0.022), mat(f"bk{i}", c, 0.6), bevel=0.002, rot=(0, 0, 0.08 * (i % 2 - 0.5)))
    cup = cyl("cup", 0.034, 0.1, (0.07, 0.36, 0.05), mat("cup", (0.55, 0.42, 0.25), 0.35, metal=0.6), bevel=0.002)
    for i, c in enumerate([(0.1, 0.2, 0.6), (0.8, 0.1, 0.1), (0.1, 0.1, 0.1), (0.1, 0.3, 0.7)]):
        a = i * 1.6
        cyl(f"pen{i}", 0.0045, 0.17, (0.07 + 0.012 * math.cos(a), 0.36 + 0.012 * math.sin(a), 0.11), mat(f"pen{i}", c, 0.4), rot=(0.12 * math.cos(a), 0.12 * math.sin(a), 0))
    # sun through a window on the left: frame bars cast long diagonal shadows across the desk
    sdir = Vector((-0.82, 0.1, 0.5)).normalized()
    origin = empty("sun_aim", (0.03, 0.03, 0))
    so = sun(Euler((0, 0, 0)), 4.6, (1.0, 0.74, 0.46) if warm >= 1 else (1.0, 0.8, 0.6), angle=0.03)
    so.location = sdir * 3
    c = so.constraints.new("TRACK_TO"); c.target = origin; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    frame_m = mat("frame", (0.1, 0.08, 0.06), 0.8)
    holder = empty("window", tuple(Vector((0.03, 0.03, 0)) + sdir * 0.75))
    c = holder.constraints.new("TRACK_TO"); c.target = origin; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for x in (-0.11, 0.0, 0.11):
        o = box(f"vbar{x}", (0.016, 0.7, 0.02), (x, 0, 0), frame_m); o.parent = holder
    for y in (-0.09, 0.09):
        o = box(f"hbar{y}", (0.7, 0.014, 0.02), (0, y, 0), frame_m); o.parent = holder
    for x in (-1, 1):
        o = box(f"wside{x}", (0.4, 1.2, 0.02), (x * 0.42, 0, 0), frame_m); o.parent = holder
        o = box(f"wtop{x}", (1.2, 0.4, 0.02), (0, x * 0.5, 0), frame_m); o.parent = holder
    area_light("fill", (0.4, -0.6, 0.5), (0, 0, 0), 0.6, 6, (1.0, 0.85, 0.7))
    card = make_card("card", card_tex, card_seq, loc=(0, 0, 0.00052), rotz=math.radians(-8))
    coin = make_coin("coin", (0.075, -0.03, 0.00085) if coin_on_desk else (0, 0, 0.02))
    ph = make_phone("phone", (0.17, 0.07, 0), math.radians(14), lcd=phone_lcd, lcd_seq=phone_seq)
    return card, coin, ph


# ===================================================================== HOOK SHOTS
def shot_h1():
    """0-2.5 s: wide dolly-in on the sealed card."""
    sc = reset()
    card, coin, ph = make_desk_set()
    cam, tgt = camera("cam", (0.03, -0.5, 0.36), (0.03, 0.02, 0), lens=42, fstop=3.2)
    foc = empty("focus", (0.0, 0.0, 0)); cam.data.dof.focus_object = foc
    n = 38
    key(cam, 1, location=Vector((0.06, -0.36, 0.26)))
    key(cam, n, location=Vector((0.02, -0.17, 0.13)))
    key(tgt, 1, location=Vector((0.04, 0.03, 0)))
    key(tgt, n, location=Vector((0.012, 0.0, 0)))
    sc.frame_start, sc.frame_end = 1, n
    render("h1", range(1, n + 1))


def scratch_frames():
    return 60


def shot_h2():
    """2.5-6.5 s: macro scratch. Coin follows the same path as the texture sequence."""
    sc = reset()
    card, coin, ph = make_desk_set(card_tex="scratch/0001.png", card_seq=60, coin_on_desk=False)
    bpy.context.view_layer.update()
    n = 60
    ease = lambda x: 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2
    path = lambda u: (330 + 22 + 496 * u, 92 + 58 + 40 * math.sin(u * math.tau * 7.5))
    coin.rotation_euler = (math.radians(-55), math.radians(18), math.radians(-20))
    for f in range(1, n + 1):
        p = ease((f - 1) / (n - 1))
        px, py = path(p)
        w = card_local_to_world(card, px, py)
        lift = 0.0112
        coin.location = (w.x + 0.0012, w.y + 0.0008, w.z + lift)
        coin.rotation_euler = (math.radians(8 + 4 * math.sin(f * 1.7)), math.radians(68), math.radians(-28 + 6 * math.sin(f * 0.9)))
        coin.keyframe_insert("location", frame=f)
        coin.keyframe_insert("rotation_euler", frame=f)
    set_interp(coin, "LINEAR")
    # silver flakes
    rnd = random.Random(4)
    fm = mat("flake", (0.85, 0.86, 0.88), 0.3, metal=0.9)
    for i in range(140):
        u = i / 140
        f0 = 1 + ease(u) * (n - 1)
        px, py = path(u)
        w = card_local_to_world(card, px + rnd.uniform(-12, 12), py + rnd.uniform(-10, 10))
        o = plane(f"flake{i}", rnd.uniform(0.0006, 0.0014), rnd.uniform(0.0004, 0.001), (w.x, w.y, w.z + 0.0004), fm)
        vx, vy, vz = rnd.uniform(-0.05, 0.05), rnd.uniform(-0.06, 0.02), rnd.uniform(0.02, 0.07)
        spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=max(1, int(f0) - 1))
        for k in range(0, 16):
            t = k / FPS
            fr = int(f0) + k
            z = w.z + 0.0004 + vz * t - 0.5 * 9.8 * t * t
            if z < 0.0006:
                z = 0.0006 + (0.0003 if k % 2 else 0)
            o.location = (w.x + vx * t, w.y + vy * t, z)
            o.rotation_euler = (spin * min(t, 0.3)).to_tuple()
            o.scale = (1, 1, 1)
            o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr); o.keyframe_insert("scale", frame=fr)
    panel_c = card_local_to_world(card, 600, 150)
    cam, tgt = camera("cam", (panel_c.x, panel_c.y - 0.06, 0.085), tuple(panel_c), lens=40, fstop=3.2)
    cam.data.dof.focus_object = coin
    key(cam, 1, location=Vector((panel_c.x - 0.006, panel_c.y - 0.064, 0.088)))
    key(cam, n, location=Vector((panel_c.x + 0.004, panel_c.y - 0.055, 0.078)))
    sc.frame_start, sc.frame_end = 1, n
    render("h2", range(1, n + 1))


def shot_h3():
    """6.5-8 s: rack focus from the scratched card to the phone."""
    sc = reset()
    card, coin, ph = make_desk_set(card_tex="card_scratched.png")
    cam, tgt = camera("cam", (0.0, -0.2, 0.13), (0, 0, 0), lens=50, fstop=2.0)
    foc = empty("focus", (0, 0, 0)); cam.data.dof.focus_object = foc
    n = 23
    key(cam, 1, location=Vector((-0.01, -0.19, 0.12)))
    key(cam, n, location=Vector((0.1, -0.12, 0.13)))
    key(tgt, 1, location=Vector((0.0, 0.0, 0)))
    key(tgt, n, location=Vector((0.165, 0.065, 0.01)))
    key(foc, 1, location=Vector((0.0, 0.0, 0)))
    key(foc, 7, location=Vector((0.0, 0.0, 0)))
    key(foc, n, location=Vector((0.165, 0.065, 0.012)))
    sc.frame_start, sc.frame_end = 1, n
    render("h3", range(1, n + 1))


def phone_lcd_sequence(n, frames_per_state):
    """Copy LCD state images into a per-frame sequence for the phone shot."""
    d = os.path.join(TEX, "lcd_seq")
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f in range(1, n + 1):
        src = frames_per_state(f)
        shutil.copy(os.path.join(TEX, "lcd", src), os.path.join(d, f"{f:04d}.png"))
    return "lcd_seq/0001.png"


def shot_phone():
    """8-13 s: keys pressed one by one, PIN appears, wait spinner, success."""
    sc = reset()
    n = 75  # 5 s at 15 fps
    t_type0, per = 4, 2.3       # first key at frame 4, one key every ~2.3 frames
    press = [(round(t_type0 + i * per), PIN[i]) for i in range(16)]
    ok_f = press[-1][0] + 6
    succ_f = ok_f + 16

    def state(f):
        if f >= succ_f: return "success.png"
        if f >= ok_f: return f"wait_{((f - ok_f) // 2) % 4}.png"
        typed = sum(1 for pf, _ in press if pf <= f)
        return f"type_{typed:02d}.png"
    first = phone_lcd_sequence(n, state)
    card, coin, ph = make_desk_set(card_tex="card_scratched.png", phone_lcd=first, phone_seq=(first, n))
    keys = ph["keys"]
    rest = {lb: k.location.copy() for lb, k in keys.items()}
    down = Vector((0, 0, 0.0011))
    for pf, d in press:
        k = keys[d]
        key(k, pf - 1, location=rest[d].copy())
        key(k, pf, location=rest[d] - down)
        key(k, pf + 2, location=rest[d].copy())
    # each key has a rest/pressed/rest triplet; recompute rest positions cleanly
    for lb, k in keys.items():
        if k.animation_data:
            set_interp(k, "LINEAR")
    nav = ph["nav"]
    rest = nav.location.copy()
    key(nav, ok_f - 1, location=rest); key(nav, ok_f, location=rest - Vector((0, 0, 0.0011))); key(nav, ok_f + 2, location=rest)
    root = ph["root"]
    bpy.context.view_layer.update()
    pc = root.matrix_world @ Vector((0, 0.0, 0.016))
    cam, tgt = camera("cam", (pc.x - 0.03, pc.y - 0.12, 0.13), tuple(pc), lens=55, fstop=7)
    key(cam, 1, location=Vector((pc.x - 0.035, pc.y - 0.125, 0.135)))
    key(cam, n, location=Vector((pc.x - 0.02, pc.y - 0.1, 0.115)))
    key(tgt, 1, location=Vector((pc.x, pc.y - 0.006, 0.016)))
    key(tgt, n, location=Vector((pc.x, pc.y + 0.012, 0.016)))
    sc.frame_start, sc.frame_end = 1, n
    render("phone", range(1, n + 1), meta={"ok_frame": ok_f, "success_frame": succ_f, "presses": press})


def shot_h6():
    """13-15 s: camera rises to a top-down view; plus a blueprint still of the final pose."""
    sc = reset()
    card, coin, ph = make_desk_set(card_tex="card_scratched.png", phone_lcd="lcd/success.png")
    cam, tgt = camera("cam", (0.05, -0.3, 0.25), (0.08, 0.03, 0), lens=35, fstop=5.6)
    n = 15
    key(cam, 1, location=Vector((0.12, -0.14, 0.16)))
    key(cam, n, location=Vector((0.08, -0.01, 0.46)))
    key(tgt, 1, location=Vector((0.16, 0.06, 0.0)))
    key(tgt, n, location=Vector((0.08, 0.05, 0.0)))
    sc.frame_start, sc.frame_end = 1, n
    render("h6", range(1, n + 1))
    if "--still" in args or "--frames" in args:
        return
    # blueprint version of the last frame
    sc.frame_set(n)
    bpm = blueprint_override()
    for o in list(bpy.data.objects):
        if o.name in ("desk", "wall"):
            o.hide_render = True
        elif o.type in ("MESH", "FONT") and o.data.materials:
            for i in range(len(o.data.materials)):
                o.data.materials[i] = bpm
    fl = grid_floor(size=4, scale=45.0, strength=0.55)
    fl.location.z = -0.0005
    world((0.0, 0.004, 0.012), 1.0)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.hide_render = True
    d = os.path.join(OUT, "blueprint" + ("_preview" if PREVIEW else ""))
    os.makedirs(d, exist_ok=True)
    sc.render.filepath = os.path.join(d, "0001.png")
    bpy.ops.render.render(write_still=True)


def shot_outro():
    """Warm wide desk with the scratched card and coin (still)."""
    sc = reset()
    card, coin, ph = make_desk_set(card_tex="card_scratched.png", phone_lcd="lcd/success.png", warm=1.0)
    cam, tgt = camera("cam", (0.08, -0.46, 0.3), (0.06, 0.04, 0), lens=40, fstop=2.8)
    foc = empty("focus", (0.02, 0.0, 0)); cam.data.dof.focus_object = foc
    render("outro", [1])


# ===================================================================== EXPLAINER SHOTS
def studio(world_col=(0.006, 0.01, 0.02)):
    world(world_col, 1.0)
    grid_floor()
    area_light("key", (2.5, -2.5, 4), (0, 0, 0.5), 3, 900, (0.75, 0.9, 1.0))
    area_light("rim", (-3, 3, 2.5), (0, 0, 0.5), 2, 700, (1.0, 0.65, 0.3))


def rack(name, loc, rnd, rotz=0.0):
    root = empty(name, loc); root.rotation_euler = (0, 0, rotz)
    b = box(name + "_b", (0.6, 0.7, 2.0), (0, 0, 1.0), mat("rack", (0.03, 0.035, 0.045), 0.35, metal=0.6), bevel=0.01); b.parent = root
    # LED field: brick texture with random emission
    m = bpy.data.materials.new(name + "_led"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.01, 0.01, 0.015, 1); p.inputs["Roughness"].default_value = 0.3
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 14
    br.inputs["Mortar Size"].default_value = 0.12
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    br.inputs["Color1"].default_value = (0.1, 1.0, 0.45, 1)
    br.inputs["Color2"].default_value = (0.3, 0.75, 1.0, 1)
    br.inputs["Bias"].default_value = rnd.uniform(-0.6, 0.6)
    vor = N.new("ShaderNodeTexWhiteNoise")
    mul = N.new("ShaderNodeMath"); mul.operation = "GREATER_THAN"; mul.inputs[1].default_value = 0.55
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    snap = N.new("ShaderNodeVectorMath"); snap.operation = "SNAP"; snap.inputs[1].default_value = (0.07, 0.035, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    L.new(tc.outputs["Object"], snap.inputs[0])
    L.new(snap.outputs["Vector"], vor.inputs["Vector"])
    L.new(vor.outputs["Value"], mul.inputs[0])
    L.new(mul.outputs["Value"], mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0, 0, 0, 1)
    L.new(br.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 6.0
    front = plane(name + "_f", 0.5, 1.8, (0, -0.352, 1.0), m, rot=(math.radians(90), 0, 0)); front.parent = root
    return root


def shot_servers():
    """Server room: wide corridor still (step 1) and a close rack still (step 5)."""
    sc = reset()
    world((0.004, 0.008, 0.016), 1.0)
    grid_floor(scale=5.0, strength=0.35)
    rnd = random.Random(7)
    for i in range(9):
        y = i * 0.75
        rack(f"rl{i}", (-0.85, y, 0), rnd, math.radians(90))
        rack(f"rr{i}", (0.85, y, 0), rnd, math.radians(-90))
    lm = mat("ceil", (1, 1, 1), emit=(0.7, 0.9, 1.0), emit_strength=8)
    for i in range(9):
        box(f"cl{i}", (0.12, 0.6, 0.02), (0, i * 0.75, 2.6), lm)
    area_light("warm", (0, 7.5, 1.6), (0, 0, 1), 1.5, 300, (1.0, 0.6, 0.25))
    cam, tgt = camera("cam", (0.0, -1.4, 0.95), (0.0, 3.0, 1.15), lens=22, fstop=2.2)
    foc = empty("focus", (0, 2.2, 1)); cam.data.dof.focus_object = foc
    render("servers", [1])
    # close-up of one rack face for "the check"
    cam2, tgt2 = camera("cam2", (0.35, 0.2, 1.25), (-0.8, 1.6, 1.15), lens=30, fstop=1.8)
    foc2 = empty("focus2", (-0.7, 1.3, 1.2)); cam2.data.dof.focus_object = foc2
    render("servers_close", [1])


def shot_layers():
    """Step 2: exploded view of the card's four layers."""
    sc = reset()
    studio()
    root = empty("stack", (0, 0, 0.55))
    S = 9.0  # scale the 9 cm card up to a hero size
    base = make_card("L0", "card_blank.png", scale=S); base.location = (0, 0, 0); base.parent = root
    pin = plane("L1", 0.09 * S, 0.04 * S, (0, 0, 0.004), img_mat("pinm", os.path.join(TEX, "card_pinonly.png"), alpha=True, emission=2.5)); pin.parent = root
    # panel region of the texture: x 330..870, y 92..208 of 900x400
    pcx = ((330 + 870) / 2 / 900 - 0.5) * 0.09 * S
    pcy = (0.5 - (92 + 208) / 2 / 400) * 0.04 * S
    pw, ph_ = (540 / 900) * 0.09 * S, (116 / 400) * 0.04 * S
    glass = box("L2", (pw, ph_, 0.004), (pcx, pcy, 0.008), mat("varnish", (0.7, 0.9, 1.0), 0.12, transmission=1.0, emit=(0.3, 0.8, 1.0), emit_strength=0.25), bevel=0.003); glass.parent = root
    silv = box("L3", (pw, ph_, 0.006), (pcx, pcy, 0.012), mat("silver", (0.78, 0.8, 0.83), 0.32, metal=1.0), bevel=0.003); silv.parent = root
    layers = [base, pin, glass, silv]
    n = 45
    for i, o in enumerate(layers):
        z0 = o.location.z
        key(o, 1, location=Vector((o.location.x, o.location.y, z0)))
        key(o, 8, location=Vector((o.location.x, o.location.y, z0)))
        key(o, 36, location=Vector((o.location.x, o.location.y, z0 + i * 0.15)))
    key(root, 1, rotation_euler=Euler((0, 0, math.radians(-10))))
    key(root, n, rotation_euler=Euler((0, 0, math.radians(8))))
    cam, tgt = camera("cam", (0.35, -1.75, 1.95), (0.0, 0.0, 0.82), lens=42, fstop=6)
    sc.frame_start, sc.frame_end = 1, n
    sc.frame_set(n)
    bpy.context.view_layer.update()
    pts = {f"L{i}": tuple(o.matrix_world @ Vector((0.09 * S * 0.5 - 0.02 if i == 0 else pcx + pw / 2, 0.04 * S * 0.5 - 0.02 if i == 0 else pcy + ph_ / 2, 0.0))) for i, o in enumerate(layers)}
    render("layers", range(1, n + 1), meta={"points": project(pts)})


def building(name, loc, size, m, win_m=None, roof=None):
    root = empty(name, loc)
    b = box(name + "_b", size, (0, 0, size[2] / 2), m, bevel=0.01); b.parent = root
    if win_m:
        rows = max(1, int(size[2] / 0.18))
        for r in range(rows):
            w = box(f"{name}_w{r}", (size[0] * 0.8, 0.01, 0.05), (0, -size[1] / 2 - 0.004, 0.12 + r * 0.17), win_m); w.parent = root
    return root


def shot_route():
    """Step 3: operator -> distributor -> shop -> you, a box travels and gets activated."""
    sc = reset()
    studio()
    concrete = mat("conc", (0.16, 0.18, 0.22), 0.6)
    win = mat("win", (1, 1, 1), emit=(1.0, 0.8, 0.45), emit_strength=4)
    P = {"op": (0.0, 3.2, 0), "dist": (1.0, 2.1, 0), "shop": (-0.8, 1.0, 0), "you": (0.3, -0.1, 0)}
    op = building("op", P["op"], (0.55, 0.45, 1.2), concrete, win)
    cyl("ant", 0.012, 0.5, (P["op"][0], P["op"][1], 1.45), mat("ant", (0.7, 0.7, 0.7), 0.3, metal=1))
    cyl("antlight", 0.03, 0.03, (P["op"][0], P["op"][1], 1.71), mat("red", (1, 0.1, 0.1), emit=(1, 0.1, 0.05), emit_strength=20))
    wh = building("wh", P["dist"], (0.7, 0.5, 0.35), mat("wh", (0.3, 0.32, 0.36), 0.6))
    roof = box("whroof", (0.74, 0.54, 0.06), (P["dist"][0], P["dist"][1], 0.38), mat("whr", (0.5, 0.15, 0.12), 0.5), bevel=0.01)
    dock = box("dock", (0.3, 0.02, 0.2), (P["dist"][0], P["dist"][1] - 0.26, 0.1), mat("dock", (0.05, 0.05, 0.05), 0.5))
    truck_m = mat("truck", (0.9, 0.9, 0.92), 0.4)
    box("truckb", (0.16, 0.34, 0.16), (P["dist"][0] - 0.5, P["dist"][1] - 0.05, 0.12), truck_m, bevel=0.01)
    box("truckc", (0.16, 0.12, 0.12), (P["dist"][0] - 0.5, P["dist"][1] - 0.29, 0.1), mat("cab", (0.8, 0.15, 0.1), 0.4), bevel=0.015)
    for dx in (-0.085, 0.085):
        for dy in (-0.28, 0.02):
            cyl(f"wheel{dx}{dy}", 0.035, 0.03, (P["dist"][0] - 0.5 + dx, P["dist"][1] + dy, 0.035), mat("tyre", (0.02, 0.02, 0.02), 0.8), rot=(0, math.radians(90), 0))
    shop = building("shop", P["shop"], (0.5, 0.36, 0.34), mat("shop", (0.85, 0.75, 0.55), 0.7))
    awn_m = bpy.data.materials.new("awning"); awn_m.use_nodes = True
    nt = awn_m.node_tree; wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_profile = "SAW" if False else "SIN"
    wv.inputs["Scale"].default_value = 6; wv.bands_direction = "X"
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.85, 0.08, 0.06, 1); ramp.color_ramp.elements[1].position = 0.5; ramp.color_ramp.elements[1].color = (0.95, 0.95, 0.92, 1)
    tcn = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tcn.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    aw = box("awn", (0.56, 0.2, 0.015), (P["shop"][0], P["shop"][1] - 0.25, 0.3), awn_m, rot=(math.radians(-22), 0, 0))
    sign = box("sign", (0.46, 0.02, 0.08), (P["shop"][0], P["shop"][1] - 0.19, 0.42), mat("sign", (0.1, 0.1, 0.1), emit=(1.0, 0.75, 0.2), emit_strength=3))
    text("signt", "RECHARGE", 0.055, (P["shop"][0], P["shop"][1] - 0.203, 0.42), mat("signtx", (0.05, 0.02, 0.0), 0.5), rot=(math.radians(90), 0, 0))
    house = building("house", P["you"], (0.36, 0.32, 0.26), mat("house", (0.75, 0.55, 0.42), 0.7))
    rf = cyl("roof", 0.27, 0.2, (P["you"][0], P["you"][1], 0.36), mat("roofm", (0.45, 0.16, 0.1), 0.6), verts=4, r2=0.0, rot=(0, 0, math.radians(45)))
    box("hwin", (0.08, 0.01, 0.08), (P["you"][0] + 0.08, P["you"][1] - 0.165, 0.14), win)
    # glowing path (bezier through the four places)
    cu = bpy.data.curves.new("path", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    pts = [P["op"], P["dist"], P["shop"], P["you"]]
    sp.bezier_points.add(len(pts) - 1)
    for bp_, p in zip(sp.bezier_points, pts):
        bp_.co = (p[0], p[1] - 0.32, 0.02)
        bp_.handle_left_type = bp_.handle_right_type = "AUTO"
    cu.bevel_depth = 0.012
    po = link(bpy.data.objects.new("path", cu))
    po.data.materials.append(mat("pathm", (0.05, 0.6, 0.9), emit=(0.05, 0.65, 1.0), emit_strength=1.6))
    # the box of cards follows the path
    bx = box("cbox", (0.12, 0.09, 0.07), (0, 0, 0.0), None, bevel=0.006)
    bm = mat("cboxm", (0.62, 0.42, 0.2), 0.75, emit=(1.0, 0.15, 0.1), emit_strength=0.0)
    bx.data.materials.append(bm)
    fp = bx.constraints.new("FOLLOW_PATH"); fp.target = po; fp.use_curve_follow = False; fp.use_fixed_location = True
    bx.location = (0, 0, 0.055)
    n = 60
    for f, v in ((1, 0.0), (6, 0.0), (20, 0.36), (32, 0.36), (46, 0.72), (58, 1.0), (60, 1.0)):
        fp.offset_factor = v
        fp.keyframe_insert("offset_factor", frame=f)
    emit_in = bm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    emit_col = bm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    emit_in.default_value = 1.2; emit_in.keyframe_insert("default_value", frame=1)
    emit_col.default_value = (1.0, 0.12, 0.08, 1); emit_col.keyframe_insert("default_value", frame=1)
    emit_col.keyframe_insert("default_value", frame=25)
    emit_col.default_value = (0.2, 1.0, 0.45, 1); emit_col.keyframe_insert("default_value", frame=26)
    emit_in.keyframe_insert("default_value", frame=24)
    emit_in.default_value = 4.0; emit_in.keyframe_insert("default_value", frame=27)
    emit_in.default_value = 1.6; emit_in.keyframe_insert("default_value", frame=34)
    cam, tgt = camera("cam", (0.1, -1.7, 3.0), (0.08, 1.45, 0.15), lens=33, fstop=8)
    sc.frame_start, sc.frame_end = 1, n
    labels = {"op": (P["op"][0], P["op"][1], 1.3), "dist": (P["dist"][0], P["dist"][1], 0.45), "shop": (P["shop"][0], P["shop"][1], 0.48), "you": (P["you"][0], P["you"][1], 0.4)}
    render("route", range(1, n + 1), meta={"points": project(labels), "activate_frame": 26})


def tower(loc, h=1.6, m=None):
    root = empty("tower", loc)
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = cyl(f"leg{sx}{sy}", 0.012, h, (sx * 0.09, sy * 0.09, h / 2), m, verts=8, rot=(-sy * 0.05, sx * 0.05, 0)); leg.parent = root
    for k in range(7):
        z = 0.1 + k * (h - 0.2) / 7
        for a in range(4):
            br = cyl(f"br{k}{a}", 0.006, 0.18, (0, 0, z), m, verts=6, rot=(math.radians(90), 0, a * math.pi / 2)); br.parent = root
            br.location = (math.cos(a * math.pi / 2) * 0.085, math.sin(a * math.pi / 2) * 0.085, z)
            br.rotation_euler = (math.radians(90), 0, a * math.pi / 2 + math.pi / 2)
    panel_m = mat("tpanel", (0.85, 0.86, 0.88), 0.4)
    for a in range(3):
        ang = a * math.tau / 3
        pn = box(f"tp{a}", (0.06, 0.02, 0.22), (math.cos(ang) * 0.11, math.sin(ang) * 0.11, h - 0.1), panel_m, bevel=0.005, rot=(0, 0, ang + math.pi / 2)); pn.parent = root
    bl = cyl("tlight", 0.025, 0.02, (0, 0, h + 0.02), mat("tl", (1, 0.1, 0.1), emit=(1, 0.1, 0.05), emit_strength=25)); bl.parent = root
    return root


def shot_network():
    """Step 4: the USSD request travels phone -> tower -> switch -> gateway -> operator."""
    sc = reset()
    studio()
    steel = mat("steel", (0.6, 0.62, 0.66), 0.35, metal=1)
    P = {"phone": (-0.55, -0.6, 0.0), "tower": (0.45, 0.6, 0), "switch": (-0.4, 1.7, 0), "gw": (0.6, 2.7, 0), "op": (-0.3, 3.7, 0)}
    ph = make_phone("phone", (0, 0, 0), 0.0, lcd="lcd/type_16.png")
    ph["root"].scale = (7, 7, 7)
    ph["root"].location = (P["phone"][0], P["phone"][1], 0.25)
    ph["root"].rotation_euler = (math.radians(62), 0, math.radians(18))
    stand = box("stand", (0.2, 0.2, 0.2), (P["phone"][0], P["phone"][1] + 0.12, 0.1), mat("st", (0.05, 0.06, 0.08), 0.4), bevel=0.02)
    tower(P["tower"], 1.6, steel)
    win = mat("win2", (1, 1, 1), emit=(0.55, 0.85, 1.0), emit_strength=3)
    building("switch", P["switch"], (0.6, 0.45, 0.55), mat("sw", (0.12, 0.14, 0.18), 0.5), win)
    building("gw", P["gw"], (0.45, 0.4, 0.75), mat("gw", (0.14, 0.12, 0.18), 0.5), mat("win3", (1, 1, 1), emit=(1.0, 0.7, 0.3), emit_strength=3))
    building("op2", P["op"], (0.8, 0.5, 1.3), mat("op2", (0.1, 0.12, 0.16), 0.5), win)
    # packet route as a curve with arcs
    tops = [(P["phone"][0], P["phone"][1] + 0.1, 0.75), (P["tower"][0], P["tower"][1], 1.65), (P["switch"][0], P["switch"][1], 0.6),
            (P["gw"][0], P["gw"][1], 0.8), (P["op"][0], P["op"][1], 1.35)]
    cu = bpy.data.curves.new("route", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(tops) - 1)
    for bp_, p in zip(sp.bezier_points, tops):
        bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
    for i in range(1, len(tops) - 1):
        pass
    cu.bevel_depth = 0.006
    ro = link(bpy.data.objects.new("route", cu))
    ro.data.materials.append(mat("routem", (0.05, 0.6, 0.9), emit=(0.05, 0.65, 1.0), emit_strength=1.4))
    pk_m = mat("packet", (1, 1, 1), emit=(1.0, 0.75, 0.3), emit_strength=40)
    n = 45
    for j, (r, lag) in enumerate([(0.045, 0.0), (0.03, 0.025), (0.022, 0.05), (0.015, 0.075)]):
        s = link(bpy.data.objects.new(f"pk{j}", bpy.data.meshes.new(f"pk{j}")))
        bm_ = bmesh.new(); bmesh.ops.create_uvsphere(bm_, u_segments=16, v_segments=8, radius=r); bm_.to_mesh(s.data); bm_.free()
        s.data.materials.append(pk_m)
        fp = s.constraints.new("FOLLOW_PATH"); fp.target = ro; fp.use_fixed_location = True
        for f, v in ((1, 0.0), (6, 0.0), (40, 1.0), (45, 1.0)):
            fp.offset_factor = max(0.0, min(1.0, v - lag))
            fp.keyframe_insert("offset_factor", frame=f)
        s.hide_render = False
        s.scale = (0, 0, 0); s.keyframe_insert("scale", frame=5)
        s.scale = (1, 1, 1); s.keyframe_insert("scale", frame=6)
        s.keyframe_insert("scale", frame=41)
        s.scale = (0, 0, 0); s.keyframe_insert("scale", frame=43)
    cam, tgt = camera("cam", (-0.12, -1.5, 3.7), (-0.15, 1.55, 0.35), lens=27, fstop=8)
    sc.frame_start, sc.frame_end = 1, n
    lab = {"phone": (P["phone"][0], P["phone"][1] - 0.05, 0.0), "tower": (P["tower"][0], P["tower"][1], 0.0), "switch": (P["switch"][0], P["switch"][1] - 0.25, 0.0),
           "gw": (P["gw"][0], P["gw"][1] - 0.22, 0.0), "op": (P["op"][0], P["op"][1] - 0.27, 0.0)}
    render("network", range(1, n + 1), meta={"points": project(lab)})


def shot_wallets():
    """Step 6: a talktime card drops into the balance vault, a data card into the data vault."""
    sc = reset()
    studio()
    glass = mat("jar", (0.9, 0.95, 1.0), 0.05, transmission=1.0)
    n = 30
    out = {}
    for side, (x, col, tex) in enumerate([(-0.45, (1.0, 0.62, 0.15), "card_sealed.png"), (0.45, (0.3, 0.8, 1.0), "card_data.png")]):
        cyl(f"jar{side}", 0.3, 0.55, (x, 0, 0.3), glass, verts=64, bevel=0.01)
        cyl(f"base{side}", 0.33, 0.06, (x, 0, 0.03), mat(f"jb{side}", (0.05, 0.06, 0.08), 0.3, metal=0.7), verts=64, bevel=0.008)
        fm = mat(f"fill{side}", col, 0.3, emit=col, emit_strength=0.3)
        fill = cyl(f"fill{side}", 0.26, 0.18, (x, 0, 0.15), fm, verts=64)
        es = fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        es.default_value = 0.4; es.keyframe_insert("default_value", frame=1); es.keyframe_insert("default_value", frame=14 + side * 4)
        es.default_value = 2.2; es.keyframe_insert("default_value", frame=18 + side * 4)
        es.default_value = 1.0; es.keyframe_insert("default_value", frame=26 + side * 4)
        c = make_card(f"c{side}", tex, scale=4.0)
        f0, f1 = 1 + side * 4, 16 + side * 4
        key(c, 1, location=Vector((x, 0, 1.25)), rotation_euler=Euler((math.radians(70), math.radians(20), 0)))
        key(c, f0, location=Vector((x, 0, 1.25)), rotation_euler=Euler((math.radians(70), math.radians(20), 0)))
        key(c, f1, location=Vector((x, 0, 0.36)), rotation_euler=Euler((math.radians(90), math.radians(-8), math.radians(10))))
        out[f"jar{side}"] = (x, 0, 0.62)
        out[f"base{side}"] = (x, -0.3, 0.0)
    cam, tgt = camera("cam", (0.0, -2.9, 1.5), (0.0, 0.0, 0.42), lens=34, fstop=5)
    sc.frame_start, sc.frame_end = 1, n
    render("wallets", range(1, n + 1), meta={"points": project(out)})


SHOTS = {"h1": shot_h1, "h2": shot_h2, "h3": shot_h3, "phone": shot_phone, "h6": shot_h6, "outro": shot_outro,
         "servers": shot_servers, "layers": shot_layers, "route": shot_route, "network": shot_network, "wallets": shot_wallets}

if __name__ == "__main__":
    name = args[0]
    for s in (SHOTS if name == "all" else [name]):
        SHOTS[s]()
