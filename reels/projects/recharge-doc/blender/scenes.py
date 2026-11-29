"""
Blender scenes for the upgraded recharge-card documentary.

Reuses the modelling helpers of v1 (projects/recharge-3d/blender/build.py) and
adds the new sets. Each shot renders to renders/<shot>/####.png.

  python scenes.py <shot> [--preview] [--still N] [--frames a-b]
  python scenes.py list
"""
import bpy, bmesh, math, os, sys, random, json
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
V1 = os.path.join(os.path.dirname(PROJ), "recharge-3d", "blender")
sys.path.insert(0, V1)
import build as B  # noqa: E402  (v1 helpers)

B.TEX = TEX = os.path.join(PROJ, "textures", "out")
# RECHARGE_WIDE=1 renders the 16:9 version (960x540 fast, split-screen panes 480x540) into renders_wide/
WIDE = os.environ.get("RECHARGE_WIDE") == "1"
B.OUT = OUT = os.path.join(PROJ, "renders_wide" if WIDE else "renders")
PX_W, PX_H = (1920, 1080) if WIDE else (1080, 1920)   # compositor pixel space for overlay anchor points
# 16:9 reframing: lens multiplier per shot (<1 = wider). With sensor_fit AUTO the long side keeps its
# field of view, so a portrait frame turned landscape loses height; these give it back where needed.
WIDE_LENS = {"s02b": 0.9, "s03d": 0.75, "s04b": 1.35, "s07a": 0.85}
CUR = [""]
PREVIEW = B.PREVIEW
args = B.args
SEQ = os.path.join(TEX, "seq")  # per-shot symlinked frame sequences

_render_orig = B.render


def _render_resume(shot, frames, meta=None):
    """Skip frames that already exist (so an interrupted queue picks up where it stopped)."""
    if not PREVIEW and "--still" not in args and "--frames" not in args:
        d = os.path.join(OUT, shot)
        todo = [f for f in frames if not (os.path.exists(os.path.join(d, f"{f:04d}.png")) and os.path.getsize(os.path.join(d, f"{f:04d}.png")) > 0)]
        if len(todo) < len(list(frames)):
            print(f"[{shot}] resuming: {len(todo)} frames left", flush=True)
        if not todo:
            if meta is not None:
                with open(os.path.join(OUT, shot + ".json"), "w") as fh:
                    json.dump(meta, fh, indent=1)
            return
        frames = todo
    bpy.context.scene.render.fps = SHOT_FPS[0]          # model imports (USD/FBX) can reset the scene fps
    if FAST and not PREVIEW and "--still" not in args and SHOT_FPS[0] == 24:
        fl = list(frames)
        last = fl[-1] if fl else None
        frames = [f for f in fl if f % 2 == 1] + ([last] if last and last % 2 == 0 else [])
    return _render_orig(shot, frames, meta)


B.render = _render_resume

_camera_orig = B.camera


def _camera_wide(name, loc, target, lens=50, fstop=None, focus=None):
    if WIDE:
        lens = lens * WIDE_LENS.get(CUR[0], 1.0)
    return _camera_orig(name, loc, target, lens=lens, fstop=fstop, focus=focus)


B.camera = _camera_wide


def _project_px(points):
    """World points -> compositor pixel coords (PX_W x PX_H)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    sc.frame_set(sc.frame_end)
    bpy.context.view_layer.update()
    return {k: [round(co.x * PX_W, 1), round((1 - co.y) * PX_H, 1)] for k, p in points.items()
            for co in [world_to_camera_view(sc, sc.camera, Vector(p))]}


B.project = _project_px
CARD_ROT = math.radians(-8)


FAST = True   # user asked for fast renders: 540x960, fewer samples, 24 fps shots on alternate frames


SHOT_FPS = [24]


def reset(fps=24, samples=11):
    sc = B.reset()
    sc.render.fps = fps
    SHOT_FPS[0] = fps
    if PREVIEW and WIDE:
        sc.render.resolution_x, sc.render.resolution_y = 480, 270
    if not PREVIEW:
        sc.cycles.samples = min(samples, 7) if FAST else samples
        if FAST:
            sc.render.resolution_x, sc.render.resolution_y = (960, 540) if WIDE else (540, 960)
            sc.cycles.max_bounces = 3; sc.cycles.adaptive_threshold = 0.06
    return sc


def seq_dir(name, n, src_for_frame):
    """Build renders-independent per-frame texture sequence via symlinks."""
    d = os.path.join(SEQ, name)
    os.makedirs(d, exist_ok=True)
    for f in range(1, n + 1):
        dst = os.path.join(d, f"{f:04d}.png")
        if os.path.lexists(dst):
            os.remove(dst)
        os.symlink(src_for_frame(f), dst)
    return os.path.join(d, "0001.png")


# ===================================================================== materials
def card_mat(name, color_path, mask_path, n=None):
    """Voucher face: printed paper + raised metallic latex coating (driven by a mask)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]

    def tex(path, noncolor=False):
        t = N.new("ShaderNodeTexImage")
        im = bpy.data.images.load(path)
        if n:
            im.source = "SEQUENCE"
            t.image_user.frame_duration = n
            t.image_user.frame_start = 1
            t.image_user.use_auto_refresh = True
        if noncolor:
            im.colorspace_settings.name = "Non-Color"
        t.image = im
        t.interpolation = "Cubic"
        return t
    col = tex(color_path)
    msk = tex(mask_path, True)
    fib = N.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 900; fib.inputs["Detail"].default_value = 10
    grain = N.new("ShaderNodeTexNoise"); grain.inputs["Scale"].default_value = 3000; grain.inputs["Detail"].default_value = 4
    tc = N.new("ShaderNodeTexCoord")
    L.new(tc.outputs["Object"], fib.inputs["Vector"]); L.new(tc.outputs["Object"], grain.inputs["Vector"])
    # colour: paper fibre tint
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 0.08
    L.new(col.outputs["Color"], mul.inputs["A"]); L.new(fib.outputs["Color"], mul.inputs["B"])
    L.new(mul.outputs["Result"], p.inputs["Base Color"])
    # metallic & roughness from the coating mask
    met = N.new("ShaderNodeMath"); met.operation = "MULTIPLY"; met.inputs[1].default_value = 0.85
    L.new(msk.outputs["Color"], met.inputs[0]); L.new(met.outputs["Value"], p.inputs["Metallic"])
    rough = N.new("ShaderNodeMapRange"); rough.inputs["To Min"].default_value = 0.62; rough.inputs["To Max"].default_value = 0.34
    L.new(msk.outputs["Color"], rough.inputs["Value"]); L.new(rough.outputs["Result"], p.inputs["Roughness"])
    # height: raised coating + coating grain + paper fibre
    h = N.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"; h.inputs[2].default_value = 0.0
    L.new(grain.outputs["Fac"], h.inputs[0]); L.new(msk.outputs["Color"], h.inputs[1])
    h2 = N.new("ShaderNodeMath"); h2.operation = "ADD"
    L.new(h.outputs["Value"], h2.inputs[0])
    mk = N.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; mk.inputs[1].default_value = 1.4
    L.new(msk.outputs["Color"], mk.inputs[0])
    h3 = N.new("ShaderNodeMath"); h3.operation = "ADD"
    L.new(h2.outputs["Value"], h3.inputs[0]); L.new(mk.outputs["Value"], h3.inputs[1])
    fb = N.new("ShaderNodeMath"); fb.operation = "MULTIPLY"; fb.inputs[1].default_value = 0.25
    L.new(fib.outputs["Fac"], fb.inputs[0]); L.new(fb.outputs["Value"], h2.inputs[1])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.00015
    L.new(h3.outputs["Value"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def make_card(name, color_path, mask_path, n=None, loc=(0, 0, 0.00052), rotz=CARD_ROT, scale=1.0):
    m = card_mat(name + "_m", color_path, mask_path, n)
    return B.plane(name, 0.09 * scale, 0.04 * scale, loc, m, rot=(0, 0, rotz), thick=0.00045 * scale)


def coin_mat(name="coin_v2"):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.62, 0.62, 0.64, 1)
    p.inputs["Metallic"].default_value = 1.0
    t = N.new("ShaderNodeTexImage")
    im = bpy.data.images.load(os.path.join(TEX, "coin_height.png")); im.colorspace_settings.name = "Non-Color"
    t.image = im; t.interpolation = "Cubic"
    wear = N.new("ShaderNodeTexNoise"); wear.inputs["Scale"].default_value = 400; wear.inputs["Detail"].default_value = 8
    r = N.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 0.42; r.inputs["To Max"].default_value = 0.22
    L.new(t.outputs["Color"], r.inputs["Value"])
    rr = N.new("ShaderNodeMath"); rr.operation = "MULTIPLY_ADD"; rr.inputs[2].default_value = 0.0
    L.new(wear.outputs["Fac"], rr.inputs[0]); rr.inputs[1].default_value = 0.12
    radd = N.new("ShaderNodeMath"); radd.operation = "ADD"
    L.new(r.outputs["Result"], radd.inputs[0]); L.new(rr.outputs["Value"], radd.inputs[1])
    L.new(radd.outputs["Value"], p.inputs["Roughness"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.9; b.inputs["Distance"].default_value = 0.0004
    L.new(t.outputs["Color"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def make_coin(name="coin", loc=(0, 0, 0), r=0.0125, h=0.0017):
    """Stainless ₹1: knurled rim + embossed reverse via height map."""
    root = B.empty(name + "_root", loc)
    steel = B.mat(name + "_steel", (0.6, 0.6, 0.62), rough=0.3, metal=1.0)
    body = B.cyl(name + "_body", r, h, (0, 0, 0), steel, verts=96, bevel=0.0003); body.parent = root
    # knurl as a ring of fine ridges
    for i in range(140):
        a = i / 140 * math.tau
        k = B.box(f"{name}_k{i}", (0.00028, 0.00022, h * 0.86), (math.cos(a) * r, math.sin(a) * r, 0), steel, rot=(0, 0, a)); k.parent = root
    # embossed faces (top + bottom) as UV-mapped discs
    fm = coin_mat(name + "_face")
    for side, z in (("t", h / 2 + 0.00002), ("b", -h / 2 - 0.00002)):
        me = bpy.data.meshes.new(f"{name}_{side}")
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=r * 0.985)
        uvl = bm.loops.layers.uv.new("UV")
        for f in bm.faces:
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x / (2 * r) + 0.5, lp.vert.co.y / (2 * r) + 0.5)
        bm.to_mesh(me); bm.free()
        o = B.link(bpy.data.objects.new(f"{name}_{side}", me)); o.location = (0, 0, z)
        if side == "b":
            o.rotation_euler = (math.pi, 0, 0)
        o.data.materials.append(fm); o.parent = root
    return root


def card_px_to_world(card, px, py):
    """card texture px (0..1800, 0..800 at 2x) -> world"""
    v = Vector(((px / 1800 - 0.5) * 0.09 * card.scale.x, (0.5 - py / 800) * 0.04 * card.scale.y, 0.00048))
    return card.matrix_world @ v


def scratch_path(u):  # same curve as textures.html (canvas px at 1x, panel origin 330,92)
    return (330 + 22 + 496 * u) * 2, (92 + 58 + 40 * math.sin(u * math.pi * 2 * 7.5)) * 2


ease = lambda x: 2 * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 2 / 2


# ===================================================================== NOKIA 6230 (user-supplied model)
NOKIA_DIR = os.path.join(PROJ, "assets", "nokia-6230")
NOKIA_SCALE = 0.103 / 0.134            # model is ~1.3x real size; real 6230 is 103 mm tall
LCD_DIR = "lcd_tft"                    # colour-screen textures (the 6230 had a colour TFT)
# key centres in the model's local space (x, z), measured from an orthographic front render
NOKIA_KEYS = {"1": (0.018, 0.039), "2": (0.002, 0.039), "3": (-0.016, 0.040),
              "4": (0.019, 0.031), "5": (0.002, 0.0306), "6": (-0.0166, 0.0316),
              "7": (0.019, 0.0226), "8": (0.0016, 0.022), "9": (-0.0166, 0.023),
              "*": (0.017, 0.014), "0": (0.0016, 0.0144), "#": (-0.0156, 0.014),
              "call": (0.017, 0.0494), "nav": (-0.001, 0.053)}
SCREEN = (0.0018, 0.0858, 0.0385, 0.0362)  # x, z, w, h (inside the bezel)


def _lcd_path(p):
    return p.replace("lcd/", LCD_DIR + "/") if p and not os.path.isabs(p) else p


def nokia(name, loc=(0, 0, 0), rotz=0.0, lcd="lcd/idle.png", lcd_seq=None, lying=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(NOKIA_DIR, "source", "NOKIA_6230.fbx"))
    for im in bpy.data.images:
        if "NOKIA_nokia" in im.name and not os.path.exists(bpy.path.abspath(im.filepath)):
            im.filepath = os.path.join(NOKIA_DIR, "textures", os.path.basename(im.filepath)); im.reload()
    body = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
    body.name = name + "_body"
    for f in body.data.polygons: f.use_smooth = True
    root = B.empty(name + "_root", loc); root.rotation_euler = (0, 0, rotz)
    pose = B.empty(name + "_pose"); pose.parent = root
    s_ = NOKIA_SCALE
    if lying:   # face up, top of the phone pointing +Y, centred on the root
        pose.rotation_euler = (math.radians(90), 0, math.pi)
        pose.location = (0, 0, 0.0141 * s_)
    else:       # standing, screen facing -Y
        pose.rotation_euler = (0, 0, math.pi)
        pose.location = (0, 0, 0.067 * s_)
    body.parent = pose; body.scale = (s_, s_, s_); body.location = (0.0005 * s_, 0, -0.067 * s_)
    bpy.context.view_layer.update()

    def surf(x, z):
        hit, p_, n_, i_ = body.ray_cast(Vector((x, 0.05, z)), Vector((0, -1, 0)))
        return p_.y if hit else 0.0135
    face_rot = (math.radians(-90), math.pi, 0)
    sx, sz, sw, sh = SCREEN
    path = _lcd_path(lcd_seq[0] if lcd_seq else lcd)
    lm = B.img_mat(name + "_lcdm", path if os.path.isabs(path) else os.path.join(TEX, path), rough=0.18, emission=0.7, sequence=lcd_seq[1] if lcd_seq else None)
    scr = B.plane(name + "_lcd", sw, sh, (sx, surf(sx, sz) + 0.00025, sz), lm, rot=face_rot); scr.parent = body
    glows = {}
    for key, (kx, kz) in NOKIA_KEYS.items():
        gm = glow_mat(f"{name}_g{key}")
        g = B.cyl(f"{name}_glow{key}", 0.0052 if key not in ("nav",) else 0.007, 0.0002, (kx, surf(kx, kz) + 0.0004, kz), gm, verts=24, rot=(math.radians(90), 0, 0))
        g.scale = (1.0, 0.62, 1.0) if key != "nav" else (1, 0.8, 1)
        g.parent = body
        glows[key] = g
    return {"root": root, "body": body, "lcd": scr, "keys": glows, "nav": glows["nav"], "call": glows["call"]}


def glow_mat(name):
    """Key backlight: fully transparent when off; mix factor is keyframed by key_flash()."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent")
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.6, 1.0, 0.8, 1); em.inputs["Strength"].default_value = 6.0
    mx = N.new("ShaderNodeMixShader"); mx.name = "flash"; mx.inputs["Fac"].default_value = 0.0
    L.new(tr.outputs["BSDF"], mx.inputs[1]); L.new(em.outputs["Emission"], mx.inputs[2])
    L.new(mx.outputs["Shader"], N["Material Output"].inputs["Surface"])
    return m


def key_flash(glow, frame, peak=0.85, hold=2):
    fac = glow.data.materials[0].node_tree.nodes["flash"].inputs["Fac"]
    for f, v in ((frame - 1, 0.0), (frame, peak), (frame + hold, peak * 0.55), (frame + hold + 3, 0.0)):
        fac.default_value = v; fac.keyframe_insert("default_value", frame=max(1, f))


def _make_phone_compat(name, loc=(0, 0, 0), rotz=0.0, lcd="lcd/idle.png", lcd_seq=None):
    return nokia(name, loc, rotz, lcd=lcd, lcd_seq=lcd_seq)


B.make_phone = _make_phone_compat   # every phone in every set is now the Nokia 6230


# ===================================================================== iPHONE 12 (user-supplied model, the "now" phone)
IPHONE_DIR = os.path.join(PROJ, "assets", "iphone-12")


def screen_glass():
    """Very clear cover glass: only a faint fresnel sheen so the display reads."""
    m = bpy.data.materials.get("screenglass")
    if m:
        return m
    m = bpy.data.materials.new("screenglass"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent")
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.05
    mx = N.new("ShaderNodeMixShader")
    L.new(lw.outputs["Fresnel"], mx.inputs["Fac"]); L.new(tr.outputs["BSDF"], mx.inputs[1]); L.new(gl.outputs["BSDF"], mx.inputs[2])
    L.new(mx.outputs["Shader"], N["Material Output"].inputs["Surface"])
    return m


def iphone(name, loc=(0, 0, 0), rotz=0.0, screen_path=None, seq=None):
    """Face-up modern smartphone; the UPI screen goes on its real display surface."""
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=os.path.join(IPHONE_DIR, "Iphone12-SubDReady.obj"))
    parts = [o for o in bpy.data.objects if o not in before]
    for im in bpy.data.images:  # MTL uses Windows paths
        base = os.path.basename(im.filepath.replace("\\", "/"))
        cand = os.path.join(IPHONE_DIR, "Texture", base)
        if os.path.exists(cand) and not os.path.exists(bpy.path.abspath(im.filepath)):
            im.filepath = cand; im.reload()
    root = B.empty(name + "_root", loc); root.rotation_euler = (0, 0, rotz)
    pose = B.empty(name + "_pose"); pose.parent = root
    pose.rotation_euler = (math.radians(-90), 0, 0)          # screen up, top toward +Y
    pose.location = (0, 0, 0.0037)
    sc_ = 0.146 / 0.159                                       # match real iPhone 12 height
    clear = clear_glass() if "clear_glass" in globals() else None
    screen = None
    for o in parts:
        o.parent = pose
        o.location = (0, 0, -0.0827) if False else o.location
        o.scale = (sc_, sc_, sc_)
        o.location = Vector((0, 0, -0.0827 * sc_))
        if len(o.data.polygons) > 60 and not o.name.startswith(("InsideDisplay", "Flash")):
            sub = o.modifiers.new("subd", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("Glass"):
                o.data.materials[i] = screen_glass()
        if o.name.startswith("OutsideDisplay"):
            o.hide_render = True           # the black "screen off" plate would cover the display
        if o.name.startswith("InsideDisplay"):
            screen = o
    if screen is not None and screen_path:
        bpy.context.view_layer.update()
        me = screen.data
        if not me.uv_layers:
            me.uv_layers.new(name="UV")
        uv = me.uv_layers.active.data
        # map UVs over the display's two widest local axes (importer may store it rotated)
        span = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
        ax = sorted(range(3), key=lambda i: -span[i])[:2]
        u_ax, v_ax = (ax[1], ax[0]) if span[ax[0]] > span[ax[1]] else (ax[0], ax[1])   # u = width, v = height
        lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
        # decide orientation from world space so the screen reads upright when the phone stands
        wz = [(screen.matrix_world @ v.co).z for v in me.vertices]
        top_is_max = True
        vs = [v.co[v_ax] for v in me.vertices]
        if wz[vs.index(max(vs))] < wz[vs.index(min(vs))]:
            top_is_max = False
        wx = [(screen.matrix_world @ v.co).x for v in me.vertices]
        us = [v.co[u_ax] for v in me.vertices]
        right_is_max = wx[us.index(max(us))] < wx[us.index(min(us))]   # front faces -Y, so viewer's right is world -X
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                u = (co[u_ax] - lo[u_ax]) / span[u_ax]; v = (co[v_ax] - lo[v_ax]) / span[v_ax]
                uu, vv = (u if right_is_max else 1 - u), (v if top_is_max else 1 - v)
                uv[li].uv = (1 - uu, 1 - vv)   # verified on render: lying face-up needs a 180° turn
        me.materials.clear()
        me.materials.append(B.img_mat(name + "_scr", screen_path, rough=0.1, emission=1.0, sequence=seq))
    return root


# ===================================================================== ANTIQUE DESK (user-supplied USDZ)
DESK_USD = os.path.join(PROJ, "assets", "antique-desk", "desk.usdz")
DESK_OFFSET = Vector((0.05, 0.2, -0.78))   # puts the desk's free front-centre under our hero zone, desktop at z=0
V1_DESK_PARTS = ("desk", "wall", "cup") + tuple(f"book{i}" for i in range(4)) + tuple(f"pen{i}" for i in range(4))


def antique_desk():
    before = set(bpy.data.objects)
    bpy.ops.wm.usd_import(filepath=DESK_USD)
    new = [o for o in bpy.data.objects if o not in before]
    holder = B.empty("antique_desk", tuple(DESK_OFFSET))
    for o in new:
        if o.parent is None:
            mw = o.matrix_world.copy(); o.parent = holder; o.matrix_world = holder.matrix_world @ mw
    bpy.context.view_layer.update()
    byname = {o.name: o for o in new}
    for o in new:  # the chair would block the low desk-level cameras
        if o.name.startswith("Chair"):
            o.hide_render = True
    def move(prefix, desk_xy, rotz=None):
        o = next((x for x in new if x.name == prefix), None)
        if o is None:
            return
        t = o.matrix_world.translation.copy()
        o.matrix_world.translation = Vector((desk_xy[0] + DESK_OFFSET.x, desk_xy[1] + DESK_OFFSET.y, t.z))
        bpy.context.view_layer.update()
    # clear the front-centre for the card, coin and phones
    move("Open_book", (-0.47, -0.2))
    move("Magnifier", (-0.3, -0.3))
    # warm practical light from the twin banker's lamp
    for x in (0.33, 0.62):
        ld = bpy.data.lights.new(f"lampbulb{x}", "POINT"); ld.energy = 9; ld.color = (1.0, 0.72, 0.42); ld.shadow_soft_size = 0.03
        lo = B.link(bpy.data.objects.new(f"lampbulb{x}", ld)); lo.location = (x + DESK_OFFSET.x, -0.09 + DESK_OFFSET.y, 1.1 + DESK_OFFSET.z)
    return holder


_desk_set_orig = B.make_desk_set


def _desk_set_antique(*a, **kw):
    res = _desk_set_orig(*a, **kw)
    for n in V1_DESK_PARTS:
        o = bpy.data.objects.get(n)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    antique_desk()
    return res


B.make_desk_set = _desk_set_antique


# ===================================================================== SERVER RACKS (user-supplied models)
RACK_GLB = os.path.join(PROJ, "assets", "server-rack", "rack.glb")          # converted from the user's Collada file
RACK_TEX = os.path.join(PROJ, "assets", "server-rack", "textures")
HERO_RACK_FBX = os.path.join(PROJ, "assets", "server-racking-system", "server-racking-system.fbx")
_rack_mesh = {}


def _rack_material():
    m = bpy.data.materials.get("rack_pbr")
    if m:
        return m
    m = bpy.data.materials.new("rack_pbr"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    def tex(f, nc=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(RACK_TEX, f), check_existing=True)
        if nc: t.image.colorspace_settings.name = "Non-Color"
        return t
    nt.links.new(tex("ServerMaterial_albedo.jpg").outputs[0], p.inputs["Base Color"])
    nt.links.new(tex("ServerMaterial_roughness.jpg", True).outputs[0], p.inputs["Roughness"])
    nt.links.new(tex("ServerMaterial_metallic.jpg", True).outputs[0], p.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("ServerMaterial_normal.png", True).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    nt.links.new(tex("ServerMaterial_emissive.jpg").outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 4.0
    return m


def rack_tex(name, loc, rotz):
    """Textured server rack (front = local +Y), instanced so a whole aisle stays cheap."""
    if "mesh" not in _rack_mesh:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=RACK_GLB)
        src = [o for o in bpy.data.objects if o not in before and o.type == "MESH"][0]
        src.data.materials.clear(); src.data.materials.append(_rack_material())
        _rack_mesh["mesh"] = src.data
        for o in [o for o in bpy.data.objects if o not in before]:
            bpy.data.objects.remove(o, do_unlink=True)
    o = B.link(bpy.data.objects.new(name, _rack_mesh["mesh"]))
    o.location = (loc[0], loc[1], loc[2] + 1.0); o.rotation_euler = (0, 0, rotz)
    return o


HERO_MATS = {
    "Black Metal Plate": dict(color=(0.025, 0.026, 0.03), rough=0.38, metal=0.7),
    "Blue Plastic": dict(color=(0.05, 0.14, 0.45), rough=0.4),
    "Chrome": dict(color=(0.82, 0.83, 0.85), rough=0.12, metal=1.0),
    "Metal": dict(color=(0.55, 0.56, 0.58), rough=0.32, metal=1.0),
    "Ribbon Cable": dict(color=(0.72, 0.7, 0.62), rough=0.6),
    "Screws": dict(color=(0.5, 0.5, 0.52), rough=0.3, metal=0.9),
    "blue light": dict(color=(0.2, 0.5, 1.0), rough=0.3, emit=(0.2, 0.55, 1.0), emit_strength=8.0),
    "21 - Default": dict(color=(0.08, 0.08, 0.09), rough=0.5),
}


def hero_rack(name, loc, rotz, scale=1.0):
    """Highly detailed rack (front = local -Y); texture maps were missing, so materials are rebuilt by name."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=HERO_RACK_FBX)
    new = [o for o in bpy.data.objects if o not in before]
    root = B.empty(name, loc); root.rotation_euler = (0, 0, rotz); root.scale = (scale,) * 3
    cache = {}
    for o in new:
        if o.parent is None:
            mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = root.matrix_world @ mw
        if o.type == "MESH":
            for i, m in enumerate(o.data.materials):
                key = m.name.split(".")[0] if m else "21 - Default"
                spec = HERO_MATS.get(key, HERO_MATS["21 - Default"])
                if key not in cache:
                    cache[key] = B.mat("hero_" + key, spec["color"], spec.get("rough", 0.5), metal=spec.get("metal", 0.0), emit=spec.get("emit"), emit_strength=spec.get("emit_strength", 0.0))
                o.data.materials[i] = cache[key]
    return root


# ===================================================================== RADIO TOWER (user-supplied model)
TOWER_FBX = os.path.join(PROJ, "assets", "radio-tower", "source", "RadioTower.fbx")
TOWER_TEX = os.path.join(PROJ, "assets", "radio-tower", "textures")


def _tower_mat(name):
    key = name.split(".")[0]
    m = bpy.data.materials.get("tower_" + key)
    if m:
        return m
    m = bpy.data.materials.new("tower_" + key); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    def find(*sfx):
        for x in sfx:
            f = os.path.join(TOWER_TEX, f"{key}_{x}.png")
            if os.path.exists(f):
                return f
    def tex(path, nc=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
        if nc: t.image.colorspace_settings.name = "Non-Color"
        return t
    if (f := find("Base_Color")): nt.links.new(tex(f).outputs[0], p.inputs["Base Color"])
    if (f := find("Roughness")): nt.links.new(tex(f, True).outputs[0], p.inputs["Roughness"])
    if (f := find("Metallic")): nt.links.new(tex(f, True).outputs[0], p.inputs["Metallic"])
    if (f := find("Normal_OpenGL", "Normal")):
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex(f, True).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    return m


def radio_tower(name, loc, height=1.25, rotz=0.0):
    """Telecom lattice tower with sector antennas; scaled so its top is `height` metres."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=TOWER_FBX)
    new = [o for o in bpy.data.objects if o not in before]
    root = B.empty(name, loc); root.rotation_euler = (0, 0, rotz)
    k = height / 12.9
    root.scale = (k, k, k)
    for o in new:
        if o.parent is None:
            mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = root.matrix_world @ mw
        if o.type == "MESH":
            if o.name.startswith("Floor"):
                o.hide_render = True
                continue
            for i, m in enumerate(o.data.materials):
                if m:
                    o.data.materials[i] = _tower_mat(m.name)
    return root


# ===================================================================== OFFERING HAND (user-supplied, static pose)
HAND_OBJ = os.path.join(PROJ, "assets", "hand", "Hand_gesture_3.obj")
PALM_CM = Vector((30.4, -26.0, 138.6))     # palm centre in the imported mesh (cm, after import rotation)


def skin_mat():
    m = bpy.data.materials.get("skin")
    if m:
        return m
    m = bpy.data.materials.new("skin"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.3, 0.165, 0.1, 1)
    p.inputs["Roughness"].default_value = 0.48
    p.inputs["Subsurface Weight"].default_value = 0.18
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25)
    p.inputs["Subsurface Scale"].default_value = 0.008
    pores = N.new("ShaderNodeTexNoise"); pores.inputs["Scale"].default_value = 900; pores.inputs["Detail"].default_value = 6
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.05
    L.new(pores.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def offering_hand(name, palm_loc, rotz=0.0):
    """Forearm + open palm (palm up, reaching toward -Y). Returns the root empty at the palm."""
    before = set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=HAND_OBJ)
    o = [x for x in bpy.data.objects if x not in before and x.type == "MESH"][0]
    o.name = name + "_arm"
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for f in o.data.polygons: f.use_smooth = True
    o.data.materials.clear(); o.data.materials.append(skin_mat())
    root = B.empty(name, palm_loc); root.rotation_euler = (0, 0, rotz)
    o.parent = root; o.scale = (0.01, 0.01, 0.01); o.location = -PALM_CM * 0.01
    return root


# hand-local reference points (palm-centred root, metres): fingertip and the grip between thumb and fingers
HAND_TIP = (Vector((30.5, -34.3, 137.7)) - PALM_CM) * 0.01
HAND_GRIP = Vector((0.03, -0.018, 0.028))       # where the card sits in the shop shot (palm side, under the thumb)


def hold_on(hand, obj, grip_local=Vector((0, 0, 0)), away=Vector((0.6, 0.5, 0.6))):
    """Parent the hand to `obj` (coin/card: local +Z = face normal) so the object sits in the grip.
    Picks the face side whose forearm points most along `away` (keeps the arm out of the lens)."""
    om = obj.matrix_world
    n_w = (om.to_3x3() @ Vector((0, 0, 1))).normalized()
    up_w = Vector((0, 0, 1)) - n_w * n_w.z; up_w.normalize()
    best = None
    for sgn in (1, -1):
        X = n_w * sgn                     # palm normal faces the object's face
        Z = up_w                          # thumb up
        Y = Z.cross(X)                    # forearm (hand local +Y)
        R = Matrix((X, Y, Z)).transposed()
        score = Y.dot(away.normalized())
        if best is None or score > best[0]:
            best = (score, R)
    R = best[1]
    target = om.translation + up_w * 0.006 + om.to_3x3() @ grip_local   # grip the upper half of the face
    loc = target - R @ HAND_GRIP
    hand.matrix_world = Matrix.Translation(loc) @ R.to_4x4()
    mw = hand.matrix_world.copy(); hand.parent = obj; hand.matrix_world = mw


def tap_keys(hand, events, arm_dir, last_frame):
    """Palm-down hand whose fingertip lands on each key glow at its press frame."""
    A = arm_dir.normalized()                               # hand local +Y (toward the shoulder)
    down = Vector((0, 0, -1))
    X = down - A * A.dot(down); X.normalize()              # palm faces the desk
    Z = X.cross(A)
    R = Matrix((X, A, Z)).transposed()
    E = R.to_euler()
    def put(f, p):
        hand.location = p - R @ HAND_TIP; hand.rotation_euler = E
        hand.keyframe_insert("location", frame=f); hand.keyframe_insert("rotation_euler", frame=f)
    put(1, events[0][1].matrix_world.translation + Vector((0.02, -0.02, 0.03)))
    for pf, glow in events:
        kp = glow.matrix_world.translation
        put(pf - 3, kp + Vector((0, 0, 0.008)))
        put(pf, kp + Vector((0, 0, 0.0015)))
        put(pf + 2, kp + Vector((0, 0, 0.007)))
    put(min(last_frame, events[-1][0] + 14), events[-1][1].matrix_world.translation + Vector((0.03, -0.02, 0.035)))


# ===================================================================== S01 HOOK
S01A_N, S01A_SCR0 = 180, 15  # 7.5 s at 24 fps; scratching starts at frame 15
N24 = 128


def shot_s01a():
    """Extreme macro: a ₹1 coin glides in and scratches the coating; digits appear."""
    sc = reset(24, 16)
    n = S01A_N
    first_c = seq_dir("s01a_col", n, lambda f: os.path.join(TEX, "scratch24", f"{min(N24, max(1, f - S01A_SCR0 + 1)):04d}.png"))
    first_m = seq_dir("s01a_msk", n, lambda f: os.path.join(TEX, "mask24", f"{min(N24, max(1, f - S01A_SCR0 + 1)):04d}.png"))
    card, coin_v1, ph = B.make_desk_set(card_tex="card_sealed.png", coin_on_desk=False)
    for o in [card] + [c for c in coin_v1.children_recursive] + [coin_v1]:
        bpy.data.objects.remove(o, do_unlink=True)
    card = make_card("card", first_c, first_m, n)
    bpy.context.view_layer.update()
    coin = make_coin("coin")
    focus = B.empty("focus")
    tilt = (math.radians(6), math.radians(66), math.radians(-30))
    contact = lambda f: card_px_to_world(card, *scratch_path(ease(min(1, max(0, (f - S01A_SCR0) / (N24 - 1))))))
    lift = 0.0125 * math.sin(math.radians(66)) + 0.0004
    for f in range(1, n + 1):
        if f < S01A_SCR0:  # glide in from the right, settling onto the coating
            k = ease(f / S01A_SCR0)
            c0 = contact(S01A_SCR0)
            pos = c0 + Vector((0.05 * (1 - k), 0.01 * (1 - k), lift + 0.012 * (1 - k)))
        elif f <= S01A_SCR0 + N24 - 1:
            c = contact(f)
            pos = c + Vector((0.0016, 0.0012, lift))
        else:  # lift away up-left
            k = ease((f - (S01A_SCR0 + N24 - 1)) / (n - (S01A_SCR0 + N24 - 1)))
            c = contact(S01A_SCR0 + N24 - 1)
            pos = c + Vector((0.0016 + 0.03 * k, 0.0012 + 0.03 * k, lift + 0.03 * k))
        coin.location = pos
        coin.rotation_euler = (tilt[0] + math.radians(3) * math.sin(f * 0.9), tilt[1], tilt[2] + math.radians(5) * math.sin(f * 0.37))
        coin.keyframe_insert("location", frame=f); coin.keyframe_insert("rotation_euler", frame=f)
        focus.location = contact(max(f, S01A_SCR0)) if f <= S01A_SCR0 + N24 + 6 else card_px_to_world(card, 760, 300)
        focus.keyframe_insert("location", frame=f)
    B.set_interp(coin, "LINEAR"); B.set_interp(focus, "LINEAR")
    # the user's hand holds the coin between thumb and fingers (same grip as the card in the shop)
    sc.frame_set(S01A_SCR0 + 40); bpy.context.view_layer.update()
    hand = offering_hand("hookhand", (0, 0, 0))
    hold_on(hand, coin, grip_local=Vector((0.0, 0.004, 0.0)), away=Vector((0.6, 0.5, 0.62)))
    # latex crumbs: curled flakes that tumble and settle on the card
    rnd = random.Random(11)
    flake_m = B.mat("latex", (0.66, 0.67, 0.7), 0.42, metal=0.75)
    for i in range(260):
        u = i / 260
        f0 = S01A_SCR0 + int(ease(u) * (N24 - 1)) + rnd.randint(0, 2)
        px, py = scratch_path(u)
        w = card_px_to_world(card, px + rnd.uniform(-30, 30), py + rnd.uniform(-24, 24))
        me = bpy.data.meshes.new(f"fl{i}")
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co.z *= 0.35; v.co.x *= rnd.uniform(0.6, 1.4)
            v.co.z += 0.25 * v.co.x * v.co.x  # curl
        bm.to_mesh(me); bm.free()
        o = B.link(bpy.data.objects.new(f"fl{i}", me)); o.data.materials.append(flake_m)
        s = rnd.uniform(0.00025, 0.0007)
        vx, vy, vz = rnd.uniform(-0.03, 0.04), rnd.uniform(-0.035, 0.01), rnd.uniform(0.01, 0.045)
        spin = Vector((rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(-8, 8)))
        rest_z = 0.00052 + 0.00045 + s * 0.3
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=max(1, f0 - 1))
        landed = False
        for k in range(0, 40, 2):
            t = k / 24
            z = w.z + 0.0003 + vz * t - 0.5 * 9.8 * t * t
            x, y = w.x + vx * t, w.y + vy * t
            if z <= rest_z:
                z = rest_z; landed = True
            o.location = (x, y, z)
            o.rotation_euler = (spin * min(t, 0.25)).to_tuple()
            o.scale = (s, s, s)
            for prop in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(prop, frame=f0 + k)
            if landed:
                break
    # camera: low macro across the panel, slow push, focus rides the contact point
    pc = card_px_to_world(card, 1180, 300)
    cam, tgt = B.camera("cam", (pc.x - 0.006, pc.y - 0.06, 0.075), tuple(pc), lens=55, fstop=2.4)
    cam.data.dof.focus_object = focus
    B.key(cam, 1, location=Vector((pc.x + 0.014, pc.y - 0.066, 0.082)))
    B.key(cam, 150, location=Vector((pc.x - 0.002, pc.y - 0.054, 0.068)))
    B.key(cam, n, location=Vector((pc.x - 0.016, pc.y - 0.042, 0.055)))
    B.key(tgt, 1, location=Vector((pc.x + 0.004, pc.y, 0)))
    B.key(tgt, 150, location=Vector((pc.x - 0.004, pc.y, 0)))
    B.key(tgt, n, location=card_px_to_world(card, 760, 300))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s01a", range(1, n + 1))


def digit_points(card, digit_index=0, step=3):
    """Sample the printed glyph pixels of one PIN digit from the scratched texture."""
    from PIL import Image
    im = Image.open(os.path.join(TEX, "card_scratched.png")).convert("L")
    x0, y0, x1, y1 = 680, 200, 1720, 400  # panel area at 2x
    dark = [(x, y) for y in range(y0, y1, step) for x in range(x0, x1, step) if im.getpixel((x, y)) < 90]
    xs = sorted(set(x for x, _ in dark))
    # split into glyph columns by gaps
    groups, cur = [], [xs[0]]
    for x in xs[1:]:
        if x - cur[-1] > step * 3:
            groups.append(cur); cur = [x]
        else:
            cur.append(x)
    groups.append(cur)
    g = groups[digit_index]
    lo, hi = g[0], g[-1]
    pts = [(x, y) for x, y in dark if lo <= x <= hi]
    return [card_px_to_world(card, x, y) for x, y in pts], (lo, hi)


def shot_s01b():
    """Push into the first digit; it lifts off the card as points of light (into the system world)."""
    sc = reset(24, 11)
    n = 108
    card, coin_v1, ph = B.make_desk_set(card_tex="card_sealed.png", coin_on_desk=False)
    for o in [card] + [c for c in coin_v1.children_recursive] + [coin_v1]:
        bpy.data.objects.remove(o, do_unlink=True)
    card = make_card("card", os.path.join(TEX, "card_scratched.png"), os.path.join(TEX, "mask_scratched.png"))
    bpy.context.view_layer.update()
    coin = make_coin("coin", (0.032, 0.012, 0.0009))
    pts, (lo, hi) = digit_points(card, 0, step=2)
    rnd = random.Random(3)
    rnd.shuffle(pts)
    pts = pts[:700]
    glow = B.mat("glow", (1, 0.75, 0.3), 0.4, emit=(1.0, 0.68, 0.22), emit_strength=0)
    es = glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 0), (40, 0), (52, 4.0), (80, 6.0), (108, 8.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=f)
    # one mesh of tiny cubes per particle (instanced as separate objects for keyframing)
    proto = bpy.data.meshes.new("pt")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(proto); bm.free()
    proto.materials.append(glow)
    centre = sum(pts, Vector()) / len(pts)
    # paper patch that hides the printed digit once its light has lifted off
    xs = [card.matrix_world.inverted() @ q for q in pts]
    w = max(v.x for v in xs) - min(v.x for v in xs) + 0.0006
    h = max(v.y for v in xs) - min(v.y for v in xs) + 0.0006
    cx = (max(v.x for v in xs) + min(v.x for v in xs)) / 2
    cy = (max(v.y for v in xs) + min(v.y for v in xs)) / 2
    patch = B.plane("patch", w, h, (0, 0, 0), B.mat("paper", (0.93, 0.91, 0.86), 0.62))
    patch.parent = card
    patch.location = (cx, cy, 0.0005)
    patch.scale = (0, 0, 0); patch.keyframe_insert("scale", frame=55)
    patch.scale = (1, 1, 1); patch.keyframe_insert("scale", frame=56)
    for i, p in enumerate(pts):
        o = B.link(bpy.data.objects.new(f"pt{i}", proto))
        s0 = 0.00022
        o.location = p + Vector((0, 0, 0.0002)); o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=38); o.keyframe_insert("location", frame=52)
        o.scale = (s0, s0, s0); o.keyframe_insert("scale", frame=50)
        # lift-off: rise, swirl and stream up toward the camera's upper edge
        d = (p - centre)
        a = rnd.uniform(0, math.tau)
        mid = p + Vector((d.x * 1.6 + 0.0015 * math.cos(a), d.y * 1.6 + 0.004 + 0.0015 * math.sin(a), 0.003 + rnd.uniform(0, 0.003)))
        end = centre + Vector((rnd.uniform(-0.008, 0.008), rnd.uniform(0.014, 0.034), rnd.uniform(0.006, 0.02)))
        fstart = 58 + int(rnd.uniform(0, 14))
        o.location = p + Vector((0, 0, 0.0002)); o.keyframe_insert("location", frame=fstart)
        o.location = mid; o.keyframe_insert("location", frame=fstart + 18)
        o.location = end; o.keyframe_insert("location", frame=n)
        o.scale = (s0 * 1.6,) * 3; o.keyframe_insert("scale", frame=fstart + 18)
        o.scale = (s0 * 0.6,) * 3; o.keyframe_insert("scale", frame=n)
    # dim the warm world as the digital one takes over
    sun_o = bpy.data.objects["sun"]
    for f, e in ((1, 4.6), (56, 4.6), (96, 0.05)):
        sun_o.data.energy = e; sun_o.data.keyframe_insert("energy", frame=f)
    fill_o = bpy.data.objects["fill"]
    for f, e in ((1, fill_o.data.energy), (56, fill_o.data.energy), (96, 0.0)):
        fill_o.data.energy = e; fill_o.data.keyframe_insert("energy", frame=f)
    bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]
    for f, e in ((1, 0.5), (56, 0.5), (96, 0.02)):
        bg.default_value = e; bg.keyframe_insert("default_value", frame=f)
    cool = B.area_light("cool", (centre.x - 0.05, centre.y + 0.05, 0.08), tuple(centre), 0.1, 0, (0.5, 0.75, 1.0))
    for f, e in ((1, 0), (56, 0), (100, 0.25)):
        cool.data.energy = e; cool.data.keyframe_insert("energy", frame=f)
    cam, tgt = B.camera("cam", (centre.x, centre.y - 0.05, 0.045), tuple(centre), lens=60, fstop=4.0)
    cam.data.dof.focus_object = tgt
    B.key(cam, 1, location=centre + Vector((0.012, -0.05, 0.045)))
    B.key(cam, 56, location=centre + Vector((0.002, -0.026, 0.026)))
    B.key(cam, n, location=centre + Vector((-0.004, -0.04, 0.042)))
    B.key(tgt, 1, location=centre.copy())
    B.key(tgt, 60, location=centre.copy())
    B.key(tgt, 80, location=centre + Vector((0, 0.003, 0.004)))
    B.key(tgt, n, location=centre + Vector((0, 0.012, 0.01)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s01b", range(1, n + 1))


SHOTS = {"s01a": shot_s01a, "s01b": shot_s01b}


# ===================================================================== shared looks
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


def font(path):
    try:
        return bpy.data.fonts.load(path, check_existing=True)
    except Exception:
        return None


def text3d(name, body, size, loc, m, rot=(0, 0, 0), extrude=0.0, fontpath=MONO, align="CENTER", bevel=0.0):
    o = B.text(name, body, size, loc, m, rot=rot, extrude=extrude, align=align)
    f = font(fontpath)
    if f:
        o.data.font = f
    o.data.bevel_depth = bevel
    return o


def arch_world(strength=0.9, col=(0.62, 0.66, 0.72)):
    """Architectural-model look: soft sky, matte light concrete floor."""
    B.world(col, strength)
    m = bpy.data.materials.new("concrete"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 6; n1.inputs["Detail"].default_value = 8
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.46, 0.47, 0.49, 1); ramp.color_ramp.elements[1].color = (0.6, 0.6, 0.61, 1)
    L.new(n1.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    floor = B.plane("floor", 60, 60, (0, 0, 0), m)
    return floor


def amber_glow(name="amber", strength=6.0):
    return B.mat(name, (1.0, 0.7, 0.3), 0.4, emit=(1.0, 0.62, 0.18), emit_strength=strength)


# ===================================================================== S02 BIRTH OF THE PIN
def server_hall(rnd, hero_at=None):
    cab = B.mat("cab", (0.11, 0.115, 0.125), 0.38, metal=0.5)
    face = bpy.data.materials.new("perf"); face.use_nodes = True
    nt = face.node_tree; N = nt.nodes; L = nt.links; p = N["Principled BSDF"]
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 60; br.inputs["Mortar Size"].default_value = 0.3
    br.inputs["Color1"].default_value = (0.01, 0.01, 0.012, 1); br.inputs["Color2"].default_value = (0.015, 0.015, 0.018, 1); br.inputs["Mortar"].default_value = (0.2, 0.205, 0.215, 1)
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], br.inputs["Vector"]); L.new(br.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.5
    leds = [B.mat("led_a", (1, 0.6, 0.2), emit=(1.0, 0.55, 0.15), emit_strength=12), B.mat("led_g", (0.3, 1, 0.5), emit=(0.2, 1.0, 0.45), emit_strength=8),
            B.mat("led_b", (0.4, 0.8, 1), emit=(0.35, 0.75, 1.0), emit_strength=8)]
    racks = []
    for side in (-1, 1):
        for i in range(12):
            y = i * 0.66 - 0.3
            if hero_at is not None and abs(y - hero_at) < 0.34:
                racks.append(hero_rack(f"hero{side}", (side * 0.95, y, 0), math.radians(90 if side < 0 else -90)))
                continue
            racks.append(rack_tex(f"rk{side}{i}", (side * 0.95, y, 0), math.radians(-90 if side < 0 else 90)))
    ceil = B.mat("ceil", (1, 1, 1), emit=(1.0, 0.98, 0.95), emit_strength=3.5)
    for i in range(10):
        B.box(f"strip{i}", (0.08, 0.6, 0.02), (0, i * 0.72, 2.9), ceil)
    B.box("ceiling", (4, 9, 0.05), (0, 3.2, 3.0), B.mat("ceilm", (0.8, 0.8, 0.82), 0.8))
    B.area_light("hallkey", (0, 3, 2.8), (0, 3, 0), 3, 160, (1, 0.97, 0.92))
    return racks


def stream(name, path_pts, n, f0, f1, rnd, size=0.012, spread=0.08, strength=10):
    """Amber data points flowing along a polyline between frames f0..f1."""
    m = amber_glow(name + "_m", strength)
    proto = bpy.data.meshes.new(name + "_pt")
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(proto); bm.free()
    proto.materials.append(m)
    seg = [(path_pts[i + 1] - path_pts[i]).length for i in range(len(path_pts) - 1)]
    tot = sum(seg)

    def at(u):
        d = max(0.0, min(1.0, u)) * tot
        for i, L in enumerate(seg):
            if d <= L or i == len(seg) - 1:
                return path_pts[i].lerp(path_pts[i + 1], min(1, d / L))
            d -= L
    objs = []
    for i in range(n):
        o = B.link(bpy.data.objects.new(f"{name}{i}", proto))
        off = Vector((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), rnd.uniform(-spread, spread)))
        lag = rnd.uniform(0, 0.35)
        s = size * rnd.uniform(0.5, 1.2)
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / (f1 - f0) * 1.35 - lag
            o.location = at(u) + off * (1 - max(0, min(1, u)) * 0.7)
            o.scale = (s, s, s) if 0 <= u <= 1.0 else (0, 0, 0)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        objs.append(o)
    return objs


def shot_s02a():
    """Fast dolly down the aisle of a bright, architectural server hall, chasing the data stream."""
    sc = reset(15, 9)
    rnd = random.Random(21)
    arch_world(0.6)
    server_hall(rnd)
    n = 53
    path = [Vector((0, -1.6, 1.1)), Vector((0, 1.5, 1.25)), Vector((0.15, 4.4, 1.3))]
    stream("st", path, 160, 1, n, rnd, size=0.01, spread=0.12)
    cam, tgt = B.camera("cam", (0, -2.0, 1.25), (0, 3, 1.2), lens=24, fstop=2.8)
    foc = B.empty("foc", (0, 1, 1.2)); cam.data.dof.focus_object = foc
    B.key(cam, 1, location=Vector((0.05, -2.2, 1.2)))
    B.key(cam, n, location=Vector((0.0, 2.6, 1.3)))
    B.key(tgt, 1, location=Vector((0, 3, 1.15)))
    B.key(tgt, n, location=Vector((0.35, 6.5, 1.25)))
    B.key(foc, 1, location=Vector((0, 0.5, 1.2)))
    B.key(foc, n, location=Vector((0.2, 4.4, 1.3)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s02a", range(1, n + 1))


def shot_s02b():
    """Orbit around the selected PIN as it assembles in front of a rack."""
    sc = reset(15, 9)
    rnd = random.Random(22)
    arch_world(0.6)
    server_hall(rnd, hero_at=3.66)
    n = 60
    centre = Vector((0.0, 3.6, 1.35))
    m = B.mat("pinm", (1.0, 0.5, 0.08), 0.25, emit=(1.0, 0.45, 0.06), emit_strength=1.4)
    groups = ["8413", "2097", "5562", "3108"]
    digits = []
    for gi, g in enumerate(groups):
        for di, ch in enumerate(g):
            x = ((gi % 2) - 0.5) * 0.4 + (di - 1.5) * 0.085
            z = 0.1 if gi < 2 else -0.1
            o = text3d(f"d{gi}{di}", ch, 0.15, (centre.x + x, centre.y, centre.z + z), m, rot=(math.radians(90), 0, 0), extrude=0.008, bevel=0.002)
            digits.append(o)
    # each digit flies in from the data stream and locks into place
    for i, o in enumerate(digits):
        home = o.location.copy()
        start = home + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-1.2, -0.4), rnd.uniform(-0.5, 0.5)))
        fi = 4 + i * 1.4
        o.scale = (0, 0, 0); o.location = start
        o.keyframe_insert("scale", frame=int(fi)); o.keyframe_insert("location", frame=int(fi))
        o.scale = (1, 1, 1); o.location = home
        o.keyframe_insert("scale", frame=int(fi) + 8); o.keyframe_insert("location", frame=int(fi) + 8)
    # a thin amber frame + floor reflection plinth under the PIN
    cam, tgt = B.camera("cam", (centre.x - 0.4, centre.y - 1.6, 1.5), tuple(centre), lens=32, fstop=2.8)
    cam.data.dof.focus_object = tgt
    for f in range(1, n + 1, 3):
        a = math.radians(-18 + 34 * ease((f - 1) / (n - 1)))
        r = 1.65 - 0.4 * ease((f - 1) / (n - 1))
        cam.location = (centre.x + r * math.sin(a), centre.y - r * math.cos(a), 1.5 - 0.1 * (f / n))
        cam.keyframe_insert("location", frame=f)
    sc.frame_start, sc.frame_end = 1, n
    sc.frame_set(n); bpy.context.view_layer.update()
    B.render("s02b", range(1, n + 1), meta={"points": B.project({"pin": tuple(centre + Vector((0, 0, 0.12))), "plinth": (centre.x, centre.y, 1.02)})})


SHOTS.update({"s02a": shot_s02a, "s02b": shot_s02b})



# ===================================================================== S03 PRINTED & HIDDEN
SHEET_W, SHEET_H = 0.62, 0.46
ST1_X, ST2_X = 0.0, 0.95     # PIN printer, coating roller (world X)
BELT_Z = 0.92


def sheet_mat():
    """Press sheet whose state depends on where it is on the line (world X):
    design only -> PIN printed (after station 1) -> silver coated (after station 2)."""
    m = bpy.data.materials.new("sheet"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N["Principled BSDF"]
    def tex(k):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f"sheet_{k}.png")); t.interpolation = "Cubic"; return t
    td, tp, tcoat = tex("design"), tex("pin"), tex("coat")
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    g1 = N.new("ShaderNodeMath"); g1.operation = "GREATER_THAN"; g1.inputs[1].default_value = ST1_X + 0.02
    g2 = N.new("ShaderNodeMath"); g2.operation = "GREATER_THAN"; g2.inputs[1].default_value = ST2_X
    L.new(sep.outputs["X"], g1.inputs[0]); L.new(sep.outputs["X"], g2.inputs[0])
    m1 = N.new("ShaderNodeMix"); m1.data_type = "RGBA"; L.new(g1.outputs["Value"], m1.inputs["Factor"]); L.new(td.outputs["Color"], m1.inputs["A"]); L.new(tp.outputs["Color"], m1.inputs["B"])
    m2 = N.new("ShaderNodeMix"); m2.data_type = "RGBA"; L.new(g2.outputs["Value"], m2.inputs["Factor"]); L.new(m1.outputs["Result"], m2.inputs["A"]); L.new(tcoat.outputs["Color"], m2.inputs["B"])
    L.new(m2.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    fib = N.new("ShaderNodeTexNoise"); fib.inputs["Scale"].default_value = 500; fib.inputs["Detail"].default_value = 8
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    L.new(fib.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def press_line(n_frames, fps, speed=0.22):
    """Conveyor with PIN printer + coating roller; sheets travel +X."""
    floor = arch_world(0.0)
    B.world((0.3, 0.32, 0.36), 0.12)
    steel = B.mat("steel2", (0.55, 0.56, 0.58), 0.32, metal=1.0)
    paint = B.mat("paint", (0.18, 0.32, 0.3), 0.45)          # press-green enamel
    rubber = B.mat("belt", (0.03, 0.03, 0.035), 0.75)
    B.box("belt", (3.6, 0.62, 0.04), (0.4, 0, BELT_Z - 0.02), rubber, bevel=0.01)
    for x in (-1.3, 0.4, 2.1):
        for y in (-0.28, 0.28):
            B.box(f"leg{x}{y}", (0.05, 0.05, BELT_Z - 0.04), (x, y, (BELT_Z - 0.04) / 2), paint)
    B.box("rail_l", (3.6, 0.03, 0.06), (0.4, -0.33, BELT_Z), paint, bevel=0.005)
    B.box("rail_r", (3.6, 0.03, 0.06), (0.4, 0.33, BELT_Z), paint, bevel=0.005)
    # station 1: inkjet PIN printer (gantry + line head)
    for y in (-0.42, 0.42):
        B.box(f"g1p{y}", (0.08, 0.08, 0.5), (ST1_X, y, BELT_Z + 0.2), paint, bevel=0.01)
    B.box("g1beam", (0.16, 0.92, 0.12), (ST1_X, 0, BELT_Z + 0.44), paint, bevel=0.012)
    B.box("head", (0.07, 0.66, 0.05), (ST1_X, 0, BELT_Z + 0.06), steel, bevel=0.006)
    B.box("headled", (0.01, 0.6, 0.006), (ST1_X - 0.036, 0, BELT_Z + 0.075), B.mat("hled", (0.3, 0.7, 1), emit=(0.3, 0.7, 1.0), emit_strength=6))
    text3d("lbl1", "VARIABLE PIN PRINTER", 0.035, (ST1_X - 0.081, 0, BELT_Z + 0.44), B.mat("lbl", (0.92, 0.9, 0.85), 0.6), rot=(math.radians(90), 0, math.radians(-90)), fontpath=SANS)
    # station 2: coating roller over a silver trough
    roller = B.cyl("roller", 0.06, 0.7, (ST2_X, 0, BELT_Z + 0.065), steel, verts=64, rot=(math.radians(90), 0, 0))
    B.cyl("roller2", 0.045, 0.7, (ST2_X + 0.11, 0, BELT_Z + 0.16), B.mat("silverink", (0.75, 0.76, 0.78), 0.3, metal=1.0), verts=64, rot=(math.radians(90), 0, 0))
    for y in (-0.42, 0.42):
        B.box(f"g2p{y}", (0.3, 0.06, 0.4), (ST2_X + 0.05, y, BELT_Z + 0.12), paint, bevel=0.01)
    B.box("hood2", (0.36, 0.9, 0.08), (ST2_X + 0.05, 0, BELT_Z + 0.33), paint, bevel=0.01)
    text3d("lbl2", "SCRATCH COATING", 0.035, (ST2_X + 0.05, -0.452, BELT_Z + 0.33), B.mat("lbl2", (0.92, 0.9, 0.85), 0.6), rot=(math.radians(90), 0, 0), fontpath=SANS)
    bpy.context.scene.view_settings.exposure = -0.9
    turns = n_frames / fps * speed / (2 * math.pi * 0.06)
    roller.keyframe_insert("rotation_euler", frame=1)
    roller.rotation_euler.y += turns * 2 * math.pi
    roller.keyframe_insert("rotation_euler", frame=n_frames)
    B.set_interp(roller, "LINEAR")
    # sheets
    sm = sheet_mat()
    sheets = []
    for i in range(6):
        x0 = -1.6 + i * 0.78
        sh = B.plane(f"sheet{i}", SHEET_W, SHEET_H, (x0, 0, BELT_Z + 0.002), sm, thick=0.0006)
        sh.keyframe_insert("location", frame=1)
        sh.location.x = x0 + speed * n_frames / fps
        sh.keyframe_insert("location", frame=n_frames)
        B.set_interp(sh, "LINEAR")
        sheets.append(sh)
    # factory: back wall with high windows, warm key + cool fill
    B.box("bwall", (8, 0.1, 4), (0.4, 1.8, 2), B.mat("bw", (0.2, 0.2, 0.19), 0.9))
    for i, x in enumerate((-1.5, 0.0, 1.5, 3.0)):
        B.box(f"win{i}", (1.0, 0.02, 0.8), (x, 1.74, 2.6), B.mat(f"winm{i}", (1, 1, 1), emit=(1.0, 0.92, 0.8), emit_strength=8))
    B.area_light("press_key", (0.4, -1.4, 2.6), (0.4, 0, BELT_Z), 1.6, 110, (1.0, 0.9, 0.78))
    B.area_light("press_rim", (1.8, 1.2, 1.8), (0.4, 0, BELT_Z), 1.0, 90, (0.7, 0.82, 1.0))
    return sheets, roller


def shot_s03a():
    """Industrial tracking shot along the press line."""
    sc = reset(15, 9)
    n = 45
    press_line(n, 15)
    cam, tgt = B.camera("cam", (-0.7, -1.0, 1.35), (-0.3, 0, BELT_Z), lens=26, fstop=4)
    B.key(cam, 1, location=Vector((-0.85, -0.95, 1.38)))
    B.key(cam, n, location=Vector((1.15, -0.9, 1.26)))
    B.key(tgt, 1, location=Vector((-0.5, 0.05, BELT_Z)))
    B.key(tgt, n, location=Vector((1.3, 0.05, BELT_Z)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s03a", range(1, n + 1))


def shot_s03b():
    """Close-up: unique PINs appear as each sheet passes under the printer head."""
    sc = reset(24, 11)
    n = 60
    press_line(n, 24, speed=0.18)
    cam, tgt = B.camera("cam", (ST1_X + 0.42, -0.36, BELT_Z + 0.2), (ST1_X + 0.08, 0.0, BELT_Z), lens=38, fstop=3.2)
    B.key(cam, 1, location=Vector((ST1_X + 0.44, -0.4, BELT_Z + 0.22)))
    B.key(cam, n, location=Vector((ST1_X + 0.34, -0.33, BELT_Z + 0.17)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s03b", range(1, n + 1))


def shot_s03c():
    """Macro: the silver scratch coating rolls over the PINs."""
    sc = reset(24, 11)
    n = 48
    press_line(n, 24, speed=0.16)
    cam, tgt = B.camera("cam", (ST2_X + 0.3, -0.3, BELT_Z + 0.12), (ST2_X + 0.05, 0.02, BELT_Z + 0.02), lens=45, fstop=2.8)
    B.key(cam, 1, location=Vector((ST2_X + 0.32, -0.32, BELT_Z + 0.13)))
    B.key(cam, n, location=Vector((ST2_X + 0.25, -0.26, BELT_Z + 0.1)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s03c", range(1, n + 1))


def shot_s03d():
    """Overhead: the guillotine chops the sheet; finished cards drop onto a stack."""
    sc = reset(15, 9)
    n = 30
    arch_world(0.0)
    B.world((0.3, 0.32, 0.36), 0.12)
    table = B.box("table", (1.2, 0.9, 0.05), (0, 0, 0.88), B.mat("tbl", (0.2, 0.22, 0.24), 0.5, metal=0.4), bevel=0.01)
    blade = B.box("blade", (0.05, 0.85, 0.12), (-0.05, 0, 1.12), B.mat("blade", (0.7, 0.71, 0.73), 0.25, metal=1.0), bevel=0.004)
    B.key(blade, 1, location=Vector((-0.05, 0, 1.12)))
    B.key(blade, 4, location=Vector((-0.05, 0, 0.92)))
    B.key(blade, 7, location=Vector((-0.05, 0, 1.12)))
    sheet = B.plane("cutsheet", SHEET_W, SHEET_H, (-0.38, 0, 0.906), img := B.img_mat("coatm", os.path.join(TEX, "sheet_coat.png"), rough=0.5), thick=0.0006)
    rnd = random.Random(5)
    for i in range(20):
        c = B.plane(f"cc{i}", 0.09 * 2.2, 0.04 * 2.2, (0.0, 0, 0), B.img_mat(f"cm{i}", os.path.join(TEX, "card_sealed.png"), rough=0.5), thick=0.0012)
        z_rest = 0.906 + i * 0.0026
        rot = math.radians(rnd.uniform(-4, 4))
        f0 = 6 + i * 1.1
        c.location = (0.3 + rnd.uniform(-0.01, 0.01), rnd.uniform(-0.01, 0.01), z_rest + 0.25); c.rotation_euler = (0, 0, rot + 0.4)
        c.scale = (0, 0, 0); c.keyframe_insert("scale", frame=int(f0) - 1)
        c.scale = (1, 1, 1); c.keyframe_insert("scale", frame=int(f0))
        c.keyframe_insert("location", frame=int(f0)); c.keyframe_insert("rotation_euler", frame=int(f0))
        c.location = (0.3 + rnd.uniform(-0.006, 0.006), rnd.uniform(-0.006, 0.006), z_rest); c.rotation_euler = (0, 0, rot)
        c.keyframe_insert("location", frame=int(f0) + 4); c.keyframe_insert("rotation_euler", frame=int(f0) + 4)
    B.area_light("top", (0.3, -0.6, 2.0), (0.2, 0, 0.9), 0.8, 90, (1.0, 0.92, 0.8))
    cam, tgt = B.camera("cam", (0.05, -0.3, 1.6), (0.15, 0.0, 0.9), lens=42, fstop=4)
    B.key(cam, 1, location=Vector((-0.02, -0.34, 1.62)))
    B.key(cam, n, location=Vector((0.2, -0.24, 1.4)))
    B.key(tgt, 1, location=Vector((0.02, 0, 0.9)))
    B.key(tgt, n, location=Vector((0.3, 0, 0.92)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s03d", range(1, n + 1))


def shot_s03e():
    """Exploded view on a light seamless studio: paper, PIN ink, varnish, silver -> separate, then reassemble."""
    sc = reset(15, 9)
    n = 45
    B.world((0.55, 0.57, 0.62), 0.35)
    cyc = B.mat("cyc", (0.42, 0.41, 0.4), 0.75)
    B.plane("seam", 20, 20, (0, 0, 0), cyc)
    B.box("seamwall", (20, 0.1, 10), (0, 6, 5), cyc)
    root = B.empty("stack", (0, 0, 0.55))
    S = 9.0
    base = B.plane("L0", 0.09 * S, 0.04 * S, (0, 0, 0), B.img_mat("l0m", os.path.join(TEX, "card_blank.png"), rough=0.55), thick=0.004); base.parent = root
    pin = B.plane("L1", 0.09 * S, 0.04 * S, (0, 0, 0.004), B.img_mat("l1m", os.path.join(TEX, "card_pinonly.png"), alpha=True)); pin.parent = root
    pin.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    pcx = ((330 + 870) / 2 / 900 - 0.5) * 0.09 * S
    pcy = (0.5 - (92 + 208) / 2 / 400) * 0.04 * S
    pw, ph_ = (540 / 900) * 0.09 * S, (116 / 400) * 0.04 * S
    glass = B.box("L2", (pw, ph_, 0.004), (pcx, pcy, 0.008), B.mat("varn", (0.85, 0.93, 1.0), 0.06, transmission=1.0), bevel=0.003); glass.parent = root
    silv = B.box("L3", (pw, ph_, 0.006), (pcx, pcy, 0.012), B.mat("silv", (0.72, 0.74, 0.77), 0.38, metal=1.0), bevel=0.003); silv.parent = root
    layers = [base, pin, glass, silv]
    for i, o in enumerate(layers):
        z0 = o.location.z
        for f, dz in ((1, 0), (8, 0), (22, i * 0.17), (32, i * 0.17), (44, 0)):
            o.location.z = z0 + dz; o.keyframe_insert("location", frame=f)
    B.key(root, 1, rotation_euler=Euler((0, 0, math.radians(-14))))
    B.key(root, n, rotation_euler=Euler((0, 0, math.radians(10))))
    B.area_light("sk", (1.5, -2, 3), (0, 0, 0.6), 2.0, 260, (1.0, 0.94, 0.86))
    B.area_light("sr", (-2, 1.5, 1.5), (0, 0, 0.6), 1.5, 120, (0.8, 0.88, 1.0))
    cam, tgt = B.camera("cam", (0.3, -1.7, 1.95), (0.0, 0.0, 0.8), lens=40, fstop=5.6)
    sc.frame_start, sc.frame_end = 1, n
    sc.frame_set(28); bpy.context.view_layer.update()
    pts = {f"L{i}": tuple(o.matrix_world @ Vector((pcx - pw / 2 - 0.02, pcy, 0.0)) if i else o.matrix_world @ Vector((-0.09 * S * 0.5 + 0.05, -0.04 * S * 0.5 + 0.03, 0))) for i, o in enumerate(layers)}
    from bpy_extras.object_utils import world_to_camera_view
    proj = {k: [round(c.x * PX_W, 1), round((1 - c.y) * PX_H, 1)] for k, v in pts.items() for c in [world_to_camera_view(sc, sc.camera, Vector(v))]}
    B.render("s03e", range(1, n + 1), meta={"points": proj})


SHOTS.update({"s03a": shot_s03a, "s03b": shot_s03b, "s03c": shot_s03c, "s03d": shot_s03d, "s03e": shot_s03e})



# ===================================================================== S04 DISTRIBUTION
def gable_shed(name, loc, size, wall_m, roof_m):
    r = B.empty(name, loc)
    w = B.box(name + "_w", size, (0, 0, size[2] / 2), wall_m, bevel=0.01); w.parent = r
    for sgn in (-1, 1):
        rf = B.box(f"{name}_r{sgn}", (size[0] + 0.08, size[1] / 2 / math.cos(math.radians(18)) + 0.04, 0.03),
                   (0, sgn * size[1] / 4, size[2] + size[1] / 4 * math.tan(math.radians(18))), roof_m, rot=(math.radians(18) * -sgn, 0, 0)); rf.parent = r
    return r


def indian_building(name, loc, w=0.9, d=0.7, h=1.0, col=(0.85, 0.72, 0.55), sign=True):
    r = B.empty(name, loc)
    b = B.box(name + "_b", (w, d, h), (0, 0, h / 2), B.mat(name + "_wall", col, 0.85), bevel=0.01); b.parent = r
    sl = B.box(name + "_slab", (w + 0.12, d + 0.1, 0.04), (0, -0.02, h * 0.5), B.mat(name + "_sl", (0.7, 0.7, 0.68), 0.8)); sl.parent = r
    sh = B.box(name + "_sh", (w * 0.8, 0.02, h * 0.42), (0, -d / 2 - 0.005, h * 0.22), B.mat(name + "_shm", (0.45, 0.47, 0.5), 0.5, metal=0.6)); sh.parent = r
    for x in (-w * 0.25, w * 0.25):
        wi = B.box(f"{name}_win{x}", (0.14, 0.02, 0.16), (x, -d / 2 - 0.005, h * 0.72), B.mat(name + "_wi", (0.2, 0.3, 0.35), 0.2)); wi.parent = r
    rail = B.box(name + "_rail", (w, 0.02, 0.08), (0, -d / 2 + 0.01, h + 0.04), B.mat(name + "_rl", (0.9, 0.9, 0.88), 0.7)); rail.parent = r
    if sign:
        sg = B.plane(name + "_sign", w * 0.95, w * 0.95 * 420 / 1800, (0, -d / 2 - 0.02, h * 0.5 + 0.12), B.img_mat(name + "_sgm", os.path.join(TEX, "board_shop.png"), rough=0.5, emission=0.2), rot=(math.radians(90), 0, 0)); sg.parent = r
    return r


def tree(name, loc, rnd):
    r = B.empty(name, loc)
    t = B.cyl(name + "_t", 0.03, 0.3, (0, 0, 0.15), B.mat("trunk", (0.3, 0.2, 0.12), 0.8), verts=8); t.parent = r
    me = bpy.data.meshes.new(name + "_c"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.18); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    c = B.link(bpy.data.objects.new(name + "_c", me)); c.location = (0, 0, 0.42); c.scale = (1, 1, rnd.uniform(0.9, 1.3)); c.parent = r
    c.data.materials.append(B.mat("leaf", (0.18, 0.38, 0.16), 0.8))
    return r


def hero_card(name="hero", scale=5.0):
    c = make_card(name, os.path.join(TEX, "card_sealed.png"), os.path.join(TEX, "mask_sealed.png"), loc=(0, 0, 0), rotz=0, scale=scale)
    return c


def shot_s04a():
    """Isometric miniature India: one card travels operator -> distributor -> corner shop -> customer."""
    sc = reset(15, 9)
    n = 105
    B.world((0.75, 0.78, 0.85), 0.9)
    ground = B.mat("ground", (0.62, 0.5, 0.36), 0.9)
    B.box("tile", (7, 11, 0.3), (0, 0, -0.15), ground, bevel=0.06)
    road = B.mat("road", (0.12, 0.12, 0.13), 0.8)
    dash = B.mat("dash", (0.95, 0.95, 0.9), 0.6)
    P = {"op": Vector((-1.6, 3.6, 0)), "dist": Vector((1.6, 1.0, 0)), "shop": Vector((-1.2, -1.6, 0)), "cust": Vector((1.4, -3.8, 0))}
    route = [P["op"] + Vector((0, -0.9, 0)), Vector((-1.6, 1.0, 0)), P["dist"] + Vector((-0.9, 0, 0)), Vector((0.0, 1.0, 0)), Vector((0.0, -1.6, 0)),
             P["shop"] + Vector((0.6, 0, 0)), Vector((0.0, -1.6, 0)), Vector((0.0, -3.8, 0)), P["cust"] + Vector((-0.6, 0, 0))]
    for ri, (a, b) in enumerate(((Vector((-1.6, 3.0, 0)), Vector((-1.6, 1.0, 0))), (Vector((-1.6, 1.0, 0)), Vector((1.0, 1.0, 0))), (Vector((0, 1.0, 0)), Vector((0, -3.8, 0))),
                 (Vector((0, -1.6, 0)), Vector((-0.6, -1.6, 0))), (Vector((0, -3.8, 0)), Vector((0.8, -3.8, 0))))):
        mid = (a + b) / 2; L = (b - a).length; horiz = abs(b.x - a.x) > abs(b.y - a.y)
        B.box("road", (L + 0.5, 0.5, 0.02) if horiz else (0.5, L + 0.5, 0.02), (mid.x, mid.y, 0.01 + ri * 0.002), road)
        for k in range(int(L / 0.35)):
            q = a.lerp(b, (k + 0.5) / max(1, int(L / 0.35)))
            B.box("dash", (0.14, 0.03, 0.005) if horiz else (0.03, 0.14, 0.005), (q.x, q.y, 0.034), dash)
    # operator HQ: glass tower + antenna
    glass = B.mat("glass_t", (0.35, 0.5, 0.6), 0.15, metal=0.3)
    B.box("hq", (0.9, 0.9, 2.4), (P["op"].x, P["op"].y, 1.2), glass, bevel=0.02)
    for k in range(9):
        B.box(f"hqb{k}", (0.92, 0.92, 0.03), (P["op"].x, P["op"].y, 0.25 + k * 0.25), B.mat("hqband", (0.85, 0.86, 0.88), 0.5))
    B.cyl("ant", 0.015, 0.9, (P["op"].x, P["op"].y, 2.85), B.mat("antm", (0.8, 0.8, 0.8), 0.3, metal=1), verts=8)
    B.cyl("antl", 0.04, 0.04, (P["op"].x, P["op"].y, 3.32), B.mat("antlm", (1, 0.1, 0.1), emit=(1, 0.1, 0.05), emit_strength=20))
    # distributor warehouse + trucks
    gable_shed("wh", P["dist"], (1.4, 1.0, 0.6), B.mat("whw", (0.78, 0.76, 0.72), 0.8), B.mat("whr", (0.55, 0.2, 0.15), 0.6))
    for i in range(2):
        tx = P["dist"].x - 0.3 + i * 0.6
        B.box(f"trb{i}", (0.3, 0.5, 0.3), (tx, P["dist"].y - 0.85, 0.22), B.mat("trk", (0.95, 0.95, 0.95), 0.5), bevel=0.02)
        B.box(f"trc{i}", (0.3, 0.18, 0.22), (tx, P["dist"].y - 1.18, 0.17), B.mat("cab", (0.85, 0.5, 0.1), 0.5), bevel=0.03)
    # corner shop: Indian two-storey with yellow board
    indian_building("shop", P["shop"], 1.1, 0.8, 1.1, (0.93, 0.85, 0.7))
    indian_building("nb1", P["shop"] + Vector((-1.25, 0, 0)), 0.9, 0.8, 1.3, (0.7, 0.82, 0.78), sign=False)
    # customer's home
    indian_building("home", P["cust"], 0.9, 0.8, 0.9, (0.95, 0.75, 0.65), sign=False)
    radio_tower("maptower", (-2.5, -3.3, 0), height=1.9, rotz=math.radians(20))
    rnd = random.Random(8)
    for i in range(22):
        x, y = rnd.uniform(-3.2, 3.2), rnd.uniform(-5.2, 5.2)
        if min(abs(x), abs(x + 1.6), abs(x - 1.6)) < 0.45 or any((Vector((x, y, 0)) - v).length < 1.0 for v in P.values()):
            continue
        tree(f"tree{i}", (x, y, 0), rnd)
    B.sun if False else None
    so = B.sun(Euler((math.radians(50), 0, math.radians(-35))), 4.0, (1.0, 0.9, 0.76), angle=0.05)
    # the hero card rides the route
    cu = bpy.data.curves.new("route", "CURVE"); cu.dimensions = "3D"
    spl = cu.splines.new("POLY"); spl.points.add(len(route) - 1)
    for p_, q in zip(spl.points, route):
        p_.co = (q.x, q.y, 0.45, 1)
    ro = B.link(bpy.data.objects.new("route", cu))
    card = hero_card("hero", 6.5)
    card.location = (0, 0, 0)
    fp = card.constraints.new("FOLLOW_PATH"); fp.target = ro; fp.use_fixed_location = True
    stops = [(1, 0.0), (10, 0.0), (32, 0.27), (42, 0.27), (64, 0.56), (74, 0.56), (98, 1.0), (105, 1.0)]
    for f, v in stops:
        fp.offset_factor = v; fp.keyframe_insert("offset_factor", frame=f)
    for f in range(1, n + 1, 4):
        card.rotation_euler = (math.radians(58 + 8 * math.sin(f * 0.15)), math.radians(6 * math.cos(f * 0.11)), math.radians(38 + 10 * math.sin(f * 0.05)))
        card.keyframe_insert("rotation_euler", frame=f)
    shadow = B.cyl("cardshadow", 0.32, 0.004, (0, 0, 0.0), B.mat("cs", (0.25, 0.2, 0.15), 0.9), verts=32)
    sfp = shadow.constraints.new("FOLLOW_PATH"); sfp.target = ro; sfp.use_fixed_location = True
    for f, v in stops:
        sfp.offset_factor = v; sfp.keyframe_insert("offset_factor", frame=f)
    shadow.location = (0, 0, -0.43); shadow.scale = (1, 0.6, 1)
    # isometric orthographic camera that follows the card and dives in
    cd = bpy.data.cameras.new("iso"); cd.type = "ORTHO"; cd.clip_start = 0.01; cd.clip_end = 100
    cam = B.link(bpy.data.objects.new("iso", cd)); sc.camera = cam
    cam.rotation_euler = Euler((math.radians(55), 0, math.radians(38)))
    fwd = Vector((0, 0, -1)); fwd.rotate(cam.rotation_euler)
    scales = {1: 9.5, 12: 8.0, 32: 5.2, 44: 5.2, 64: 5.0, 76: 4.0, 98: 3.6, 105: 3.4}
    for f in range(1, n + 1, 2):
        sc.frame_set(f)
        pos = card.matrix_world.translation.copy()
        look = pos * 0.75 + Vector((0, 0, 0)) * 0.25
        cam.location = look - fwd * 12
        cam.keyframe_insert("location", frame=f)
    for f, v in scales.items():
        cd.ortho_scale = v; cd.keyframe_insert("ortho_scale", frame=f)
    sc.frame_start, sc.frame_end = 1, n
    labels = {k: tuple(v + Vector((0, 0, 0.2))) for k, v in P.items()}
    # project per key-frame so labels can follow the moving camera
    from bpy_extras.object_utils import world_to_camera_view
    track = {}
    for f in range(1, n + 1, 3):
        sc.frame_set(f); bpy.context.view_layer.update()
        track[f] = {k: [round(c.x * PX_W, 1), round((1 - c.y) * PX_H, 1)] for k, v in labels.items() for c in [world_to_camera_view(sc, cam, Vector(v))]}
    B.render("s04a", range(1, n + 1), meta={"track": track})


def shot_s04b():
    """Street-level dolly into an Indian neighbourhood recharge shop; the card slides across the glass counter."""
    sc = reset(15, 9)
    n = 60
    B.world((0.55, 0.6, 0.7), 0.22)
    B.plane("street", 30, 30, (0, 0, 0), B.mat("asph", (0.18, 0.17, 0.16), 0.85))
    B.box("step", (3.2, 0.5, 0.18), (0, -0.25, 0.09), B.mat("stone", (0.55, 0.52, 0.48), 0.8))
    wall = B.mat("shopwall", (0.88, 0.82, 0.68), 0.85)
    B.box("left", (0.3, 3.0, 3.2), (-1.55, 1.5, 1.6), wall)
    B.box("right", (0.3, 3.0, 3.2), (1.55, 1.5, 1.6), wall)
    B.box("back", (3.4, 0.2, 3.2), (0, 3.0, 1.6), B.mat("back", (0.75, 0.86, 0.82), 0.85))
    B.box("ceilshop", (3.4, 3.0, 0.1), (0, 1.5, 3.2), B.mat("ceils", (0.9, 0.9, 0.88), 0.9))
    B.box("upper", (3.6, 0.35, 1.3), (0, -0.05, 3.85), wall)
    B.plane("sign", 3.2, 3.2 * 420 / 1800, (0, -0.24, 2.95), B.img_mat("sgn", os.path.join(TEX, "board_shop.png"), rough=0.5, emission=0.15), rot=(math.radians(90), 0, 0))
    # rolled-up shutter
    B.cyl("shutter", 0.16, 3.0, (0, 0.05, 2.62), B.mat("shut", (0.55, 0.57, 0.6), 0.45, metal=0.7), verts=24, rot=(0, math.radians(90), 0))
    # tube lights (cool) + bulb (warm)
    tube = B.mat("tube", (1, 1, 1), emit=(0.85, 1.0, 0.95), emit_strength=14)
    for x in (-0.8, 0.8):
        B.cyl(f"tube{x}", 0.02, 1.0, (x, 1.6, 3.1), tube, verts=12, rot=(0, math.radians(90), 0))
    B.area_light("shopfill", (0, 1.4, 3.0), (0, 1.4, 0.9), 2.2, 160, (0.88, 1.0, 0.95))
    # back shelves with phone boxes
    rnd = random.Random(9)
    shelf = B.mat("shelf", (0.55, 0.42, 0.3), 0.7)
    cols = [(0.9, 0.2, 0.15), (0.15, 0.35, 0.75), (0.95, 0.75, 0.2), (0.2, 0.6, 0.35), (0.9, 0.9, 0.9)]
    for k in range(4):
        z = 1.2 + k * 0.42
        B.box(f"sh{k}", (2.6, 0.35, 0.03), (0, 2.75, z), shelf)
        x = -1.2
        while x < 1.2:
            w = rnd.uniform(0.12, 0.22)
            B.box(f"bx{k}{x:.2f}", (w * 0.9, 0.25, rnd.uniform(0.18, 0.32)), (x + w / 2, 2.75, z + 0.13), B.mat(f"bxm{k}{x:.2f}", rnd.choice(cols), 0.6))
            x += w
    # posters
    B.plane("poster", 0.6, 0.84, (-1.39, 1.6, 1.9), B.img_mat("pst", os.path.join(TEX, "board_poster.png"), rough=0.6), rot=(math.radians(90), 0, math.radians(-90)))
    B.plane("rate", 0.7, 0.9, (1.39, 1.3, 1.9), B.img_mat("rt", os.path.join(TEX, "board_rate.png"), rough=0.6), rot=(math.radians(90), 0, math.radians(90)))
    # glass counter with phones inside
    frame = B.mat("cframe", (0.6, 0.6, 0.62), 0.35, metal=0.9)
    B.box("cbase", (2.4, 0.6, 0.5), (0, 1.0, 0.25), B.mat("cb", (0.4, 0.28, 0.2), 0.7))
    B.box("cglass", (2.4, 0.6, 0.5), (0, 1.0, 0.76), B.mat("cg", (0.9, 0.97, 1.0), 0.04, transmission=1.0), bevel=0.005)
    B.box("ctop", (2.44, 0.64, 0.02), (0, 1.0, 1.02), B.mat("ct", (0.85, 0.95, 1.0), 0.03, transmission=1.0))
    for i in range(5):
        ph = B.make_phone(f"cph{i}", (-0.9 + i * 0.45, 1.0, 0.52), math.radians(rnd.uniform(-10, 10)))
        ph["root"].scale = (2.2, 2.2, 2.2)
    # hanging voucher strips by the entrance
    for sx in (-1.25, 1.25):
        for k in range(6):
            c = make_card(f"strip{sx}{k}", os.path.join(TEX, "card_sealed.png"), os.path.join(TEX, "mask_sealed.png"), loc=(sx, 0.25, 2.3 - k * 0.2), rotz=0, scale=2.0)
            c.rotation_euler = (math.radians(90), 0, math.radians(rnd.uniform(-8, 8)))
        B.cyl(f"string{sx}", 0.004, 1.4, (sx, 0.26, 1.85), B.mat("str", (0.8, 0.75, 0.6), 0.8), verts=6)
    # the shopkeeper's arm comes in from the right and holds the card out to the customer (camera)
    hand = offering_hand("shopkeeper", (0.45, 1.25, 1.2), rotz=math.radians(-90))   # palm faces camera, fingers point left
    hero = make_card("hero", os.path.join(TEX, "card_sealed.png"), os.path.join(TEX, "mask_sealed.png"), loc=(0, 0, 0), rotz=0.0, scale=1.0)
    off = Vector((-0.018, -0.03, 0.028))
    path = [(1, Vector((0.55, 1.35, 1.2))), (24, Vector((0.45, 1.25, 1.2))), (50, Vector((0.05, 0.98, 1.18))), (60, Vector((0.03, 0.95, 1.18)))]
    for f, v in path:
        B.key(hand, f, location=v)
        B.key(hero, f, location=v + off, rotation_euler=Euler((math.radians(84), 0, math.radians(-4))))
    # evening street light outside
    B.sun(Euler((math.radians(65), 0, math.radians(30))), 2.2, (1.0, 0.78, 0.55), angle=0.08)
    cam, tgt = B.camera("cam", (0.3, -3.2, 1.7), (0, 1.5, 1.5), lens=28, fstop=4)
    B.key(cam, 1, location=Vector((0.4, -3.6, 1.75)))
    B.key(cam, 36, location=Vector((0.15, -1.2, 1.6)))
    B.key(cam, n, location=Vector((0.02, 0.42, 1.34)))
    B.key(tgt, 1, location=Vector((0, 1.5, 1.6)))
    B.key(tgt, 36, location=Vector((0, 1.3, 1.25)))
    B.key(tgt, n, location=Vector((0.0, 0.95, 1.15)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s04b", range(1, n + 1))


# ===================================================================== S05 RECHARGE (split screen)
DIAL = "*1XX*8413209755623108#"
KEYMAP = {"*": "*", "#": "#", "X": "0"}


def half_res(sc):
    if WIDE:   # left/right panes of a 16:9 frame
        sc.render.resolution_x = 240 if PREVIEW else (480 if FAST else 960)
        sc.render.resolution_y = 270 if PREVIEW else (540 if FAST else 1080)
        return
    sc.render.resolution_x = 270 if PREVIEW else (540 if FAST else 720)
    sc.render.resolution_y = 240 if PREVIEW else (480 if FAST else 640)


def shot_s05a():
    """Top half: thumb-less key presses dial *1XX*PIN#, then call; LCD follows every press."""
    sc = reset(24, 11)
    half_res(sc)
    n = 144
    press = [(10 + i * 5, ch) for i, ch in enumerate(DIAL)]
    call_f = press[-1][0] + 8

    def state(f):
        if f >= call_f + 2:
            return os.path.join(TEX, LCD_DIR, f"wait_{((f - call_f) // 3) % 4}.png")
        typed = sum(1 for pf, _ in press if pf <= f)
        return os.path.join(TEX, LCD_DIR, f"dial_{typed:02d}.png")
    first = seq_dir("s05a_lcd", n, state)
    card, coin_v1, ph = B.make_desk_set(card_tex="card_scratched.png", phone_lcd=first, phone_seq=(first, n))
    for o in [card] + list(coin_v1.children_recursive) + [coin_v1]:
        bpy.data.objects.remove(o, do_unlink=True)
    make_card("card", os.path.join(TEX, "card_scratched.png"), os.path.join(TEX, "mask_scratched.png"), loc=(0.08, -0.02, 0.00052), rotz=math.radians(-20))
    for pf, ch in press:
        key_flash(ph["keys"][KEYMAP.get(ch, ch)], pf)
    key_flash(ph["call"], call_f, hold=5)
    bpy.context.view_layer.update()
    # the user's hand, palm down, taps each key with a fingertip; it comes in from the right
    froot = offering_hand("dialhand", (0, 0, 0))
    events = [(pf, ph["keys"][KEYMAP.get(ch, ch)]) for pf, ch in press] + [(call_f, ph["call"])]
    tap_keys(froot, events, arm_dir=Vector((0.78, -0.3, 0.55)), last_frame=n)
    pc = (ph["lcd"].matrix_world.translation + ph["keys"]["5"].matrix_world.translation) / 2
    cam, tgt = B.camera("cam", (pc.x, pc.y - 0.05, 0.16), tuple(pc), lens=45, fstop=5.6)
    B.key(cam, 1, location=Vector((pc.x - 0.02, pc.y - 0.075, 0.15)))
    B.key(cam, n, location=Vector((pc.x - 0.01, pc.y - 0.06, 0.125)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s05a", range(1, n + 1), meta={"press": press, "call": call_f})


def shot_s05b():
    """Bottom half: an architectural model of the recharge path; request out, PIN looked up, success back."""
    sc = reset(15, 9)
    half_res(sc)
    n = 120
    B.world((0.6, 0.63, 0.68), 0.6)
    B.box("plinth", (5.0, 2.6, 0.12), (0, 0.4, -0.06), B.mat("pl", (0.86, 0.86, 0.84), 0.6), bevel=0.03)
    B.plane("under", 40, 40, (0, 0, -0.12), B.mat("und", (0.33, 0.34, 0.37), 0.8))
    model = B.mat("model", (0.9, 0.9, 0.88), 0.55)
    P = {"phone": Vector((-2.0, 0.0, 0)), "tower": Vector((-0.9, 0.6, 0)), "gw": Vector((0.25, 0.0, 0)), "srv": Vector((1.25, 0.6, 0)), "db": Vector((2.1, 0.0, 0))}
    ph = B.make_phone("mph", (0, 0, 0), 0.0, lcd="lcd/dial_22.png"); ph["root"].scale = (6, 6, 6)
    ph["root"].location = P["phone"] + Vector((0, 0, 0.36)); ph["root"].rotation_euler = (math.radians(70), 0, math.radians(15))
    radio_tower("tower", tuple(P["tower"]), height=1.3)
    B.box("gw", (0.5, 0.4, 0.45), (P["gw"].x, P["gw"].y, 0.225), model, bevel=0.02)
    B.box("gwled", (0.42, 0.01, 0.03), (P["gw"].x, P["gw"].y - 0.205, 0.36), amber_glow("gwl", 5))
    hero_rack("srv", (P["srv"].x, P["srv"].y, 0.0), 0.0, scale=0.52)
    dbm = []
    for k in range(5):
        m = B.mat(f"dbm{k}", (0.88, 0.88, 0.86), 0.4, emit=(1.0, 0.6, 0.15), emit_strength=0.0)
        B.cyl(f"db{k}", 0.26, 0.11, (P["db"].x, P["db"].y, 0.08 + k * 0.125), m, verts=48, bevel=0.01)
        dbm.append(m)
    # the matching record lights up while the PIN is checked
    for k, m in enumerate(dbm):
        es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        f0 = 58 + k * 3
        es.default_value = 0; es.keyframe_insert("default_value", frame=f0)
        es.default_value = 3 if k == 2 else 1.2; es.keyframe_insert("default_value", frame=f0 + 2)
        es.default_value = 2.5 if k == 2 else 0; es.keyframe_insert("default_value", frame=f0 + 8)
    # request path (amber) + reply path (green)
    tops = [P["phone"] + Vector((0, 0, 0.75)), P["tower"] + Vector((0, 0, 1.25)), P["gw"] + Vector((0, 0, 0.5)), P["srv"] + Vector((0, 0, 1.0)), P["db"] + Vector((0, 0, 0.7))]
    cu = bpy.data.curves.new("req", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(tops) - 1)
    for bp_, q in zip(sp.bezier_points, tops):
        bp_.co = q; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
    cu.bevel_depth = 0.012
    req = B.link(bpy.data.objects.new("req", cu)); req.data.materials.append(B.mat("reqm", (1, 0.6, 0.2), 0.4, emit=(1.0, 0.55, 0.12), emit_strength=1.2))
    def packet(name, col, f0, f1, reverse=False, size=0.07):
        me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=size); bm.to_mesh(me); bm.free()
        o = B.link(bpy.data.objects.new(name, me)); o.data.materials.append(B.mat(name + "m", col, 0.3, emit=col, emit_strength=12))
        fp = o.constraints.new("FOLLOW_PATH"); fp.target = req; fp.use_fixed_location = True
        a, b = (1.0, 0.0) if reverse else (0.0, 1.0)
        fp.offset_factor = a; fp.keyframe_insert("offset_factor", frame=f0)
        fp.offset_factor = b; fp.keyframe_insert("offset_factor", frame=f1)
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f0 - 1)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f0); o.keyframe_insert("scale", frame=f1)
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=f1 + 2)
    packet("reqpk", (1.0, 0.6, 0.15), 12, 56)
    packet("okpk", (0.25, 1.0, 0.45), 84, 116, reverse=True)
    B.area_light("mk", (1.5, -3, 3.5), (0, 0.3, 0.4), 3, 500, (1.0, 0.96, 0.9))
    B.area_light("mr", (-3, 2.5, 2), (0, 0.3, 0.4), 2, 200, (0.8, 0.88, 1.0))
    cam, tgt = B.camera("cam", (0.2, -3.9, 2.3), (0.05, 0.3, 0.5), lens=30, fstop=8)
    B.key(cam, 1, location=Vector((0.35, -4.1, 2.4)))
    B.key(cam, n, location=Vector((0.05, -3.6, 2.15)))
    sc.frame_start, sc.frame_end = 1, n
    lab = {k: tuple(v + Vector((0, 0, h))) for (k, v), h in zip(P.items(), (1.05, 1.35, 0.55, 1.05, 0.75))}
    sc.frame_set(n); bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    proj = {k: [round(c.x, 4), round(1 - c.y, 4)] for k, v in lab.items() for c in [world_to_camera_view(sc, sc.camera, Vector(v))]}
    B.render("s05b", range(1, n + 1), meta={"points_norm": proj})


SHOTS.update({"s04a": shot_s04a, "s04b": shot_s04b, "s05a": shot_s05a, "s05b": shot_s05b})



# ===================================================================== S06 TALKTIME & DATA
def open_jar(name, loc, r=0.28, h=0.55, glass=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r, radius2=r, depth=h)
    top = [f for f in bm.faces if f.normal.z > 0.9]
    bmesh.ops.delete(bm, geom=top, context="FACES")
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = abs(f.normal.z) < 0.5
    o = B.link(bpy.data.objects.new(name, me)); o.location = (loc[0], loc[1], loc[2] + h / 2)
    if glass.name != "clearglass":
        sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = 0.012
    o.data.materials.append(glass)
    return o


def clear_glass():
    m = bpy.data.materials.get("clearglass")
    if m:
        return m
    m = bpy.data.materials.new("clearglass"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent")
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.04
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.12
    mx = N.new("ShaderNodeMixShader")
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = 0.0
    L.new(lw.outputs["Fresnel"], add.inputs[0]); L.new(add.outputs["Value"], mx.inputs["Fac"])
    L.new(tr.outputs["BSDF"], mx.inputs[1]); L.new(gl.outputs["BSDF"], mx.inputs[2])
    L.new(mx.outputs["Shader"], N["Material Output"].inputs["Surface"])
    return m


def rigid(o, kind="ACTIVE", shape="CONVEX_HULL", mass=0.05, friction=0.6, bounce=0.1):
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type=kind)
    rb = o.rigid_body; rb.collision_shape = shape; rb.mass = mass; rb.friction = friction; rb.restitution = bounce
    if shape == "MESH":
        rb.mesh_source = "FINAL"
    o.select_set(False)
    return rb


def shot_s06a():
    """Two glass vessels fill: golden coins = talktime, blue data cubes = data; both pipe into the phone."""
    sc = reset(15, 9)
    sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; sc.cycles.glossy_bounces = 4
    n = 75
    B.world((0.75, 0.77, 0.82), 0.9)
    B.box("plinth", (2.6, 1.6, 0.1), (0, 0.2, -0.05), B.mat("pl6", (0.84, 0.83, 0.8), 0.55), bevel=0.03)
    B.plane("under6", 40, 40, (0, 0, -0.1), B.mat("u6", (0.3, 0.31, 0.34), 0.8))
    if bpy.context.scene.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    rw = sc.rigidbody_world; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = n
    rw.substeps_per_frame = 20; rw.solver_iterations = 20
    glass = B.mat("jar6", (0.92, 0.96, 1.0), 0.04, transmission=1.0)
    base = B.plane("floor6", 3, 2, (0, 0.2, 0.0), B.mat("f6", (0.84, 0.83, 0.8), 0.55)); rigid(base, "PASSIVE", "BOX"); base.hide_render = True
    B.box("backdrop6", (8, 0.1, 4), (0, 2.2, 2), B.mat("bd6", (0.78, 0.79, 0.82), 0.8))
    rnd = random.Random(6)
    gold = B.mat("gold", (1.0, 0.72, 0.28), 0.28, metal=1.0)
    data = B.mat("datacube", (0.2, 0.55, 1.0), 0.15, emit=(0.15, 0.5, 1.0), emit_strength=1.5)
    for side, x in ((0, -0.55), (1, 0.55)):
        j = open_jar(f"jar{side}", (x, 0.35, 0.0), glass=clear_glass())
        for k in range(24):  # invisible collider ring (robust containment)
            ang = k / 24 * math.tau
            wall = B.box(f"col{side}{k}", (0.09, 0.03, 0.9), (x + math.cos(ang) * 0.29, 0.35 + math.sin(ang) * 0.29, 0.45), None, rot=(0, 0, ang + math.pi / 2))
            rigid(wall, "PASSIVE", "BOX"); wall.hide_render = True
        B.cyl(f"jb{side}", 0.31, 0.05, (x, 0.35, 0.025), B.mat(f"jbm{side}", (0.15, 0.15, 0.17), 0.3, metal=0.7), verts=48, bevel=0.006)
        for i in range(70 if side == 0 else 60):
            z = 0.7 + i * (0.05 if side == 0 else 0.085)
            if side == 0:
                o = B.cyl(f"coin{i}", 0.06, 0.014, (x + rnd.uniform(-0.09, 0.09), 0.35 + rnd.uniform(-0.09, 0.09), z), gold, verts=24, bevel=0.002,
                          rot=(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0))
                text = None
            else:
                o = B.box(f"cube{i}", (0.065, 0.065, 0.065), (x + rnd.uniform(-0.09, 0.09), 0.35 + rnd.uniform(-0.09, 0.09), z), data, bevel=0.008,
                          rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3)))
            rigid(o, "ACTIVE", "CYLINDER" if side == 0 else "BOX", mass=0.04, bounce=0.02, friction=0.8)
    # pipes from each vessel into the phone, with glowing flow
    ph = B.make_phone("p6", (0, 0, 0), 0.0, lcd="lcd/balance.png"); ph["root"].scale = (4.2, 4.2, 4.2)
    ph["root"].location = (0, -0.3, 0.2); ph["root"].rotation_euler = (math.radians(68), 0, 0)
    B.box("stand6", (0.16, 0.1, 0.1), (0, -0.22, 0.05), B.mat("st6", (0.2, 0.2, 0.22), 0.4), bevel=0.01)
    for side, x, col in ((0, -0.55, (1.0, 0.65, 0.15)), (1, 0.55, (0.15, 0.55, 1.0))):
        cu = bpy.data.curves.new(f"pipe{side}", "CURVE"); cu.dimensions = "3D"
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        pts = [Vector((x, 0.1, 0.05)), Vector((x * 0.45, -0.12, 0.04)), Vector((x * 0.1, -0.24, 0.1))]
        for bp_, q in zip(sp.bezier_points, pts):
            bp_.co = q; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
        cu.bevel_depth = 0.018
        po = B.link(bpy.data.objects.new(f"pipe{side}", cu)); po.data.materials.append(B.mat(f"pipem{side}", (0.9, 0.95, 1.0), 0.05, transmission=1.0))
        pm = B.mat(f"flow{side}", col, 0.3, emit=col, emit_strength=10)
        for k in range(6):
            me = bpy.data.meshes.new(f"fl{side}{k}"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.012); bm.to_mesh(me); bm.free()
            fo = B.link(bpy.data.objects.new(f"fl{side}{k}", me)); fo.data.materials.append(pm)
            fp = fo.constraints.new("FOLLOW_PATH"); fp.target = po; fp.use_fixed_location = True
            for f in range(30, n + 1, 3):
                fp.offset_factor = ((f - 30) / 20 + k / 6) % 1.0; fp.keyframe_insert("offset_factor", frame=f)
            fo.scale = (0, 0, 0); fo.keyframe_insert("scale", frame=29); fo.scale = (1, 1, 1); fo.keyframe_insert("scale", frame=30)
    B.area_light("k6", (1.2, -2.4, 2.6), (0, 0.2, 0.3), 2.5, 380, (1.0, 0.95, 0.88))
    B.area_light("r6", (-2, 2, 1.6), (0, 0.3, 0.3), 1.5, 160, (0.75, 0.85, 1.0))
    cam, tgt = B.camera("cam", (0, -2.6, 1.25), (0, 0.15, 0.32), lens=31, fstop=5.6)
    B.key(cam, 1, location=Vector((0.15, -2.9, 1.3)))
    B.key(cam, n, location=Vector((0.0, -2.45, 1.05)))
    sc.frame_start, sc.frame_end = 1, n
    for f in range(1, n + 1):  # step the simulation so any frame can be rendered
        sc.frame_set(f)
    from bpy_extras.object_utils import world_to_camera_view
    proj = {k: [round(c.x * PX_W, 1), round((1 - c.y) * PX_H, 1)] for k, v in {"jar0": (-0.55, 0.35, 0.62), "jar1": (0.55, 0.35, 0.62), "phone": (0, -0.35, 0.62)}.items()
            for c in [world_to_camera_view(sc, sc.camera, Vector(v))]}
    B.render("s06a", range(1, n + 1), meta={"points": proj})


def shot_s06b():
    """Dramatic push into the LCD: please wait ... RECHARGE SUCCESSFUL (screen flares)."""
    sc = reset(24, 11)
    n = 72
    succ = 26
    first = seq_dir("s06b_lcd", n, lambda f: os.path.join(TEX, LCD_DIR, "success.png" if f >= succ else f"wait_{(f // 3) % 4}.png"))
    card, coin_v1, ph = B.make_desk_set(card_tex="card_scratched.png")
    lcd = bpy.data.objects["phone_lcd"]
    m = B.img_mat("lcd6", first, rough=0.3, emission=0.55, sequence=n)
    lcd.data.materials[0] = m
    es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 0.55), (succ - 1, 0.55), (succ + 2, 3.0), (succ + 14, 1.1), (n, 1.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=f)
    bpy.context.view_layer.update()
    sc_c = ph["lcd"].matrix_world.translation.copy()
    cam, tgt = B.camera("cam", (sc_c.x, sc_c.y - 0.1, 0.12), tuple(sc_c), lens=50, fstop=2.8)
    B.key(cam, 1, location=sc_c + Vector((-0.02, -0.11, 0.11)))
    B.key(cam, succ, location=sc_c + Vector((-0.01, -0.07, 0.075)))
    B.key(cam, n, location=sc_c + Vector((0.0, -0.045, 0.05)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s06b", range(1, n + 1), meta={"success_frame": succ})


# ===================================================================== S07 ENDING
def smartphone(name, loc, rotz, screen_path, seq=None):
    root = B.empty(name, loc); root.rotation_euler = (0, 0, rotz)
    b = B.box(name + "_b", (0.075, 0.158, 0.008), (0, 0, 0.004), B.mat(name + "_bm", (0.04, 0.045, 0.05), 0.25, metal=0.6), bevel=0.006, segs=6); b.parent = root
    s = B.plane(name + "_s", 0.069, 0.146, (0, 0, 0.00805), B.img_mat(name + "_sm", screen_path, rough=0.15, emission=0.9, sequence=seq)); s.parent = root
    return root


def shot_s07a():
    """Back on the sunlit desk: the old ritual meets a modern UPI recharge; warm vs cool light; final hero frame."""
    sc = reset(15, 9)
    n = 90
    first = seq_dir("s07a_upi", n, lambda f: os.path.join(TEX, "upi_done.png" if f >= 62 else "upi_pay.png"))
    card, coin_v1, ph = B.make_desk_set(card_tex="card_scratched.png", phone_lcd="lcd/success.png")
    for o in list(coin_v1.children_recursive) + [coin_v1]:
        bpy.data.objects.remove(o, do_unlink=True)
    make_coin("coin2", (0.075, -0.1, 0.00085))
    card.location = (0.02, -0.1, 0.00052)
    ph["root"].location = (0.0, 0.035, 0.0); ph["root"].rotation_euler = (0, 0, math.radians(6))
    sp = iphone("smart", (0.3, 0.04, 0.0), math.radians(-6), first, seq=n)
    B.key(sp, 1, location=Vector((0.3, 0.05, 0.0)))
    B.key(sp, 14, location=Vector((0.3, 0.05, 0.0)))
    B.key(sp, 42, location=Vector((0.088, 0.04, 0.0)), rotation_euler=Euler((0, 0, math.radians(-4))))
    B.area_light("daylight", (0.6, 0.25, 0.14), (0.09, 0.03, 0.0), 0.3, 14, (0.78, 0.88, 1.0))
    cam, tgt = B.camera("cam", (0.04, -0.3, 0.3), (0.045, 0.0, 0.0), lens=40, fstop=5.6)
    foc = B.empty("foc7", (0.045, 0.0, 0)); cam.data.dof.focus_object = foc
    B.key(cam, 1, location=Vector((-0.06, -0.36, 0.22)))
    B.key(cam, n, location=Vector((0.045, -0.16, 0.42)))
    B.key(tgt, 1, location=Vector((0.02, -0.02, 0.0)))
    B.key(tgt, n, location=Vector((0.045, -0.01, 0.0)))
    sc.frame_start, sc.frame_end = 1, n
    B.render("s07a", range(1, n + 1))


SHOTS.update({"s06a": shot_s06a, "s06b": shot_s06b, "s07a": shot_s07a})


if __name__ == "__main__":
    name = args[0]
    if name == "list":
        print("\n".join(SHOTS))
    else:
        for s in (SHOTS if name == "all" else name.split(",")):
            CUR[0] = s
            SHOTS[s]()
