"""Stylised 3D characters with a simple joint rig and an expressive face.

Character local frame: faces +Y, up +Z, right hand on +X. Root origin at the feet.
Animation is baked per frame from a state function returning a dict.
"""
import math

import bmesh
import bpy
from mathutils import Vector

import lib
from lib import capsule, empty, mat, sphere

SKINS = [(0.62, 0.40, 0.28), (0.48, 0.30, 0.20), (0.70, 0.50, 0.36), (0.40, 0.25, 0.17),
         (0.56, 0.36, 0.24)]


def skin_mat(i):
    c = SKINS[i % len(SKINS)]
    m = mat("skin%d" % i, c, rough=0.42, sss=0.25)
    return m


def cloth(name, color, rough=0.75):
    return mat("cloth_" + name, color, rough=rough, sheen=0.3, bump=(140, 0.12))


DARK = None


def _dark():
    return mat("hair_dark", (0.015, 0.012, 0.01), rough=0.45, bump=(300, 0.2))


# ------------------------------------------------------------------ mouth
MOUTH_SHAPES = {
    "neutral": (0.032, 0.25, 0.0015, 0.004),
    "smile": (0.046, 1.15, 0.0015, 0.009),
    "grin": (0.052, 1.0, 0.004, 0.036),
    "O": (0.021, 0.0, 0.020, 0.028),
    "yell": (0.040, -0.25, 0.012, 0.042),
    "frown": (0.032, -1.0, 0.0015, 0.005),
    "huh": (0.026, -0.4, 0.004, 0.012),
}
NPTS = 14


def _outline(w, smile, at, ab):
    top, bot = [], []
    for i in range(NPTS):
        u = -1 + 2 * i / (NPTS - 1)
        c = smile * 0.011 * (u * u - 0.35)
        e = math.sqrt(max(0.0, 1 - u * u))
        top.append((u * w, c * 0.6 + at * e + 0.001))
        bot.append((u * w, c - ab * e - 0.001))
    return top, bot


def _proj(r, x, z, lift=0.0025):
    """r = (ax, ay, az) ellipsoid radii; returns the point on its front surface."""
    ax, ay, az = r
    k = max(1e-6, 1 - (x / ax) ** 2 - (z / az) ** 2)
    return (x, ay * math.sqrt(k) + lift, z)


def mouth_obj(name, parent, r, zc, mmat, tmat):
    """Mouth (and teeth) meshes with shape keys for each expression."""
    def build(shape_fn, nm, m_):
        bm = bmesh.new()
        me = bpy.data.meshes.new(nm)
        top, bot = shape_fn(MOUTH_SHAPES["neutral"])
        pts = top + list(reversed(bot))
        verts = [_proj(r, x, zc + z) for (x, z) in pts]
        cx = sum(p[0] for p in pts) / len(pts)
        cz = sum(p[1] for p in pts) / len(pts)
        verts.append(_proj(r, cx, zc + cz, lift=0.0012))
        n = len(pts)
        faces = [(i, (i + 1) % n, n) for i in range(n)]
        me.from_pydata(verts, [], faces)
        o = lib._finish(nm, me, m_, parent=parent, smooth=True)
        o.shape_key_add(name="Basis")
        for key, prm in MOUTH_SHAPES.items():
            if key == "neutral":
                continue
            sk = o.shape_key_add(name=key)
            t2, b2 = shape_fn(prm)
            p2 = t2 + list(reversed(b2))
            cx2 = sum(p[0] for p in p2) / len(p2)
            cz2 = sum(p[1] for p in p2) / len(p2)
            for i, (x, z) in enumerate(p2):
                sk.data[i].co = _proj(r, x, zc + z)
            sk.data[n].co = _proj(r, cx2, zc + cz2, lift=0.0012)
        return o

    def mouth_shape(prm):
        return _outline(*prm)

    def teeth_shape(prm):
        top, bot = _outline(*prm)
        w, smile, at, ab = prm
        open_ = ab > 0.02
        t2, b2 = [], []
        for (x, zt), (_, zb) in zip(top, bot):
            if open_:
                t2.append((x * 0.9, zt - 0.0015))
                b2.append((x * 0.9, max(zb, zt - 0.011)))
            else:
                t2.append((x * 0.5, zt - 0.003))
                b2.append((x * 0.5, zt - 0.0031))
        return t2, b2

    mo = build(mouth_shape, name + "_mouth", mmat)
    te = build(teeth_shape, name + "_teeth", tmat)
    # teeth sit just in front of the mouth hole
    for v in te.data.vertices:
        v.co.y += 0.0008
    for kb in te.data.shape_keys.key_blocks:
        for d in kb.data:
            d.co *= 1.0015
    return mo, te


# ------------------------------------------------------------------ person
REST = {
    "shL": (0.0, 0.12, 0.0), "shR": (0.0, -0.12, 0.0), "elL": (0.25, 0, 0), "elR": (0.25, 0, 0),
    "hipL": (0, 0, 0), "hipR": (0, 0, 0), "knL": (0, 0, 0), "knR": (0, 0, 0),
    "spine": (0, 0, 0), "neck": (0, 0, 0), "hips": (0, 0, 0),
}


class Person:
    def __init__(self, name, skin=0, height=1.7, girth=1.0, top=(0.8, 0.8, 0.8),
                 bottom=(0.2, 0.2, 0.25), kurta=False, saree=None, hair="short", headwear=None,
                 moustache=False, glasses=False, beard=False, shoes=(0.12, 0.07, 0.04),
                 vest=None, coll_=None):
        s = height / 1.7
        g = girth
        self.s, self.name = s, name
        self.coll = coll_
        sk = skin_mat(skin)
        topm = cloth(name + "_top", top)
        botm = cloth(name + "_bot", bottom)
        shoe = mat("shoe_%s" % name, shoes, rough=0.5, coat=0.2)
        self.root = empty(name, (0, 0, 0))
        J = {}
        self.J = J
        J["hips"] = empty(name + "_hips", (0, 0, 0.93 * s), self.root)
        pelvis = sphere(name + "_pelvis", 0.15 * s, (0, 0, -0.02 * s), botm,
                        scale=(1.15 * g, 0.85 * g, 0.75), parent=J["hips"], segs=20, rings=12)
        J["spine"] = empty(name + "_spine", (0, 0, 0.02 * s), J["hips"])
        tor = capsule(name + "_torso", 0.14 * s * g, 0.33 * s, (0, 0, 0.46 * s), topm,
                      parent=J["spine"], r_bottom=0.15 * s * g)
        tor.scale = (1.08, 0.78 * (1.0 + 0.25 * (g - 1)), 1)
        if g > 1.1:
            # belly
            sphere(name + "_belly", 0.17 * s * g, (0, 0.06 * g, 0.12 * s), vest and cloth(
                name + "_vest", vest) or topm, scale=(1.0, 0.95, 1.0), parent=J["spine"])
        if vest:
            vm = cloth(name + "_vest", vest)
            v = capsule(name + "_vestm", 0.158 * s * g, 0.3 * s, (0, 0, 0.45 * s), vm,
                        parent=J["spine"], r_bottom=0.163 * s * g)
            v.scale = (1.08, 0.8 * (1.0 + 0.25 * (g - 1)), 1)
        if kurta:
            # flared kurta hem around the hips/thighs
            k = lib.cyl(name + "_kurta", 0.20 * s * g, 0.42 * s, (0, 0, -0.16 * s), topm,
                        parent=J["spine"], r2=0.16 * s * g, verts=24)
            k.scale = (1.15, 0.85, 1)
        if saree:
            sm = cloth(name + "_saree", saree)
            k = lib.cyl(name + "_saree", 0.30 * s, 0.9 * s, (0, 0, -0.5 * s), sm, parent=J["spine"],
                        r2=0.17 * s, verts=28)
            k.scale = (1.0, 0.85, 1)
            # pallu across the chest
            p = lib.box(name + "_pallu", (0.08 * s, 0.33 * s, 0.6 * s), (0.02, 0, 0.3 * s), sm,
                        bevel=0.02, parent=J["spine"], rot=(0, 0.6, 0))
            p.rotation_euler = (0.0, -0.55, 0.0)
            p.location = (0.0, 0.12 * s, 0.28 * s)
        # neck & head
        J["neck"] = empty(name + "_neck", (0, 0, 0.52 * s), J["spine"])
        lib.cyl(name + "_neckm", 0.055 * s, 0.12 * s, (0, 0, 0.03 * s), sk, parent=J["neck"],
                verts=16)
        r = 0.145 * s
        self.r = r
        hc = (0, 0.0, 0.175 * s)
        J["head"] = empty(name + "_head", hc, J["neck"])
        H = J["head"]
        sphere(name + "_skull", r, (0, 0, 0), sk, scale=(0.96, 0.98, 1.06), parent=H)
        # jaw/cheeks
        sphere(name + "_jaw", r * 0.8, (0, 0.03 * s, -0.05 * s), sk, scale=(1.05, 0.95, 0.85),
               parent=H)
        sphere(name + "_nose", r * 0.17, (0, r * 0.98, -0.005 * s), sk, scale=(0.8, 1.0, 1.15),
               parent=H)
        for sx in (1, -1):
            sphere(name + "_ear%d" % sx, r * 0.2, (sx * r * 0.95, 0, 0), sk, scale=(0.5, 1, 1.3),
                   parent=H)
        white = mat("eyewhite", (0.92, 0.9, 0.86), rough=0.15, coat=1.0)
        pup = mat("pupil", (0.03, 0.015, 0.01), rough=0.05, coat=1.0)
        self.eyes, self.lids, self.brows = [], [], []
        for sx in (1, -1):
            ep = empty(name + "_eye%d" % sx, (sx * r * 0.37, r * 0.78, r * 0.17), H)
            sphere(name + "_ew%d" % sx, r * 0.225, (0, 0, 0), white, scale=(1, 0.8, 1.15), parent=ep,
                   segs=20, rings=12)
            piv = empty(name + "_look%d" % sx, (0, 0, 0), ep)
            sphere(name + "_pu%d" % sx, r * 0.105, (0, r * 0.145, 0), pup, scale=(1, 0.5, 1.15),
                   parent=piv, segs=16, rings=8)
            lid = empty(name + "_lid%d" % sx, (0, 0, 0), ep)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r * 0.245)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
            bmesh.ops.scale(bm, vec=(1.02, 0.85, 1.18), verts=bm.verts)
            me = bpy.data.meshes.new(name + "_lidm%d" % sx)
            bm.to_mesh(me); bm.free()
            lo = lib._finish(name + "_lidm%d" % sx, me, sk, parent=lid, smooth=True)
            br = empty(name + "_brow%d" % sx, (sx * r * 0.37, r * 0.80, r * 0.50), H)
            bo = capsule(name + "_browm%d" % sx, r * 0.07, r * 0.36, (0, 0, 0), _dark(), parent=br)
            bo.rotation_euler = (0, math.pi / 2 * sx, 0)
            bo.location = (sx * r * 0.18, 0, 0)
            self.eyes.append(piv)
            self.lids.append(lid)
            self.brows.append(br)
        mm = mat("mouthin", (0.11, 0.015, 0.02), rough=0.4)
        tm = mat("teeth", (0.9, 0.88, 0.8), rough=0.25, coat=0.6)
        jr = (r * 0.8 * 1.05, r * 0.8 * 0.95, r * 0.8 * 0.85)
        self.mouth, self.teeth = mouth_obj(name, H, jr, -0.004 * s, mm, tm)
        # mouth lives on the jaw ellipsoid
        for o in (self.mouth, self.teeth):
            o.location = (0, 0.03 * s, -0.05 * s)
        if moustache:
            for sx in (1, -1):
                mc = capsule(name + "_mst%d" % sx, r * 0.075, r * 0.32, (sx * r * 0.04,
                             r * 0.97, -r * 0.26), _dark(), parent=H)
                mc.rotation_euler = (0, sx * 1.95, 0)
        if beard:
            sphere(name + "_beard", r * 0.75, (0, r * 0.45, -r * 0.6), _dark(),
                   scale=(1.05, 0.7, 0.75), parent=H)
        if glasses:
            gm = mat("glassframe", (0.05, 0.04, 0.03), rough=0.3, coat=0.5)
            for sx in (1, -1):
                t = lib.cyl(name + "_lens%d" % sx, r * 0.24, r * 0.03, (sx * r * 0.36, r * 1.0,
                            r * 0.17), mat("lens", (0.9, 0.9, 0.95), rough=0.0, transmission=1.0,
                            alpha=1.0), axis="Y", parent=H, verts=20)
                rim = bpy.data.meshes.new("rim")
                bm = bmesh.new()
                bmesh.ops.create_circle(bm, segments=20, radius=r * 0.25)
                bm.to_mesh(rim); bm.free()
                ro = bpy.data.objects.new(name + "_rim%d" % sx, rim)
                lib.link(ro)
                ro.parent = H
                ro.location = (sx * r * 0.36, r * 1.02, r * 0.17)
                ro.rotation_euler = (math.pi / 2, 0, 0)
                sk_ = ro.modifiers.new("sk", "SKIN")
                for v in ro.data.skin_vertices[0].data:
                    v.radius = (r * 0.025, r * 0.025)
                ro.data.materials.append(gm)
            lib.box(name + "_bridge", (r * 0.22, r * 0.03, r * 0.03), (0, r * 1.02, r * 0.2), gm,
                    parent=H)
        hairm = _dark()
        if hair == "short":
            hh = sphere(name + "_hair", r * 1.04, (0, -r * 0.06, r * 0.1), hairm,
                        scale=(1.0, 1.0, 1.0), parent=H)
            self._cap_hair(hh, r, z_cut=r * 0.12)
        elif hair == "bald":
            # fringe ring around the back
            for k in range(9):
                a = math.pi * (0.15 + 0.7 * k / 8) + math.pi
                sphere(name + "_fr%d" % k, r * 0.22, (r * 0.92 * math.cos(a), r * 0.92 * math.sin(a),
                       -r * 0.05), hairm, scale=(1, 1, 0.8), parent=H, segs=10, rings=6)
        elif hair == "long":
            hh = sphere(name + "_hair", r * 1.06, (0, -r * 0.1, r * 0.05), hairm, parent=H)
            self._cap_hair(hh, r, z_cut=-r * 0.2)
            sphere(name + "_bun", r * 0.4, (0, -r * 1.0, -r * 0.2), hairm, parent=H)
        if headwear == "turban":
            tmm = cloth(name + "_turban", (0.85, 0.35, 0.05))
            sphere(name + "_turb", r * 1.1, (0, -r * 0.05, r * 0.66), tmm, scale=(1.0, 1.05, 0.52),
                   parent=H)
            sphere(name + "_turb2", r * 0.5, (0, r * 0.42, r * 0.85), tmm, scale=(1.3, 0.8, 0.6),
                   parent=H)
        elif headwear == "topi":
            lib.box(name + "_topi", (r * 1.5, r * 1.75, r * 0.55), (0, 0, r * 0.92),
                    cloth(name + "_topi", (0.93, 0.93, 0.9)), bevel=r * 0.2, parent=H)
        elif headwear == "cap":
            cm = cloth(name + "_cap", (0.1, 0.2, 0.55))
            cap = sphere(name + "_cap", r * 1.13, (0, -r * 0.03, r * 0.4), cm, scale=(1, 1.03, 0.7),
                         parent=H)
            me = cap.data
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.06 * r], context="VERTS")
            bm.to_mesh(me); bm.free()
            for pg in me.polygons:
                pg.use_smooth = True
            cap.modifiers.new("sol", "SOLIDIFY").thickness = r * 0.05
            lib.box(name + "_visor", (r * 1.1, r * 0.75, r * 0.05), (0, r * 1.22, r * 0.4), cm,
                    bevel=r * 0.04, parent=H, rot=(0.12, 0, 0))
        # arms
        for side, sx in (("L", -1), ("R", 1)):
            sh = empty(name + "_sh" + side, (sx * 0.19 * s * g, 0, 0.44 * s), J["spine"])
            J["sh" + side] = sh
            sphere(name + "_shm" + side, 0.058 * s, (0, 0, 0), topm, parent=sh)
            capsule(name + "_ua" + side, 0.056 * s, 0.26 * s, (0, 0, 0), topm, parent=sh,
                    r_bottom=0.05 * s)
            el = empty(name + "_el" + side, (0, 0, -0.27 * s), sh)
            J["el" + side] = el
            capsule(name + "_fa" + side, 0.047 * s, 0.23 * s, (0, 0, 0), sk if saree else topm,
                    parent=el, r_bottom=0.04 * s)
            hand = empty(name + "_hand" + side, (0, 0, -0.29 * s), el)
            J["hand" + side] = hand
            sphere(name + "_handm" + side, 0.052 * s, (0, 0.0, 0), sk, scale=(0.75, 1.0, 1.25),
                   parent=hand)
            sphere(name + "_thumb" + side, 0.022 * s, (-sx * 0.03 * s, 0.02 * s, 0.01 * s), sk,
                   scale=(1, 1, 1.6), parent=hand)
        # legs
        for side, sx in (("L", -1), ("R", 1)):
            hp = empty(name + "_hip" + side, (sx * 0.095 * s * g, 0, -0.02 * s), J["hips"])
            J["hip" + side] = hp
            capsule(name + "_th" + side, 0.078 * s * g, 0.4 * s, (0, 0, 0), botm, parent=hp,
                    r_bottom=0.062 * s)
            kn = empty(name + "_kn" + side, (0, 0, -0.43 * s), hp)
            J["kn" + side] = kn
            capsule(name + "_sh_" + side, 0.06 * s, 0.38 * s, (0, 0, 0), botm, parent=kn,
                    r_bottom=0.048 * s)
            sphere(name + "_shoe" + side, 0.06 * s, (0, 0.05 * s, -0.435 * s), shoe,
                   scale=(0.95, 1.9, 0.8), parent=kn)
        self.state_keys = []

    def _cap_hair(self, o, r, z_cut):
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        # keep the back and top; cut away the face region
        kill = [v for v in bm.verts if v.co.z < z_cut - 0.25 * r and v.co.y > -0.3 * r]
        kill += [v for v in bm.verts if v.co.y > 0.55 * r and v.co.z < 0.62 * r]
        bmesh.ops.delete(bm, geom=list(set(kill)), context="VERTS")
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        sol = o.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = r * 0.05

    # -------------------------------------------------------------- animation
    def bake(self, frames, fn):
        """Key every frame in `frames` from fn(f) -> state dict."""
        joints = ["hips", "spine", "neck", "head", "shL", "shR", "elL", "elR", "hipL", "hipR",
                  "knL", "knR", "handL", "handR"]
        for f in frames:
            st = fn(f)
            if st is None:
                continue
            self.root.location = st.get("loc", (0, 0, 0))
            self.root.rotation_euler = (st.get("pitch", 0.0), st.get("roll", 0.0), st.get("yaw", 0))
            self.root.keyframe_insert("location", frame=f)
            self.root.keyframe_insert("rotation_euler", frame=f)
            js = st.get("j", {})
            for jn in joints:
                v = js.get(jn, REST.get(jn, (0, 0, 0)))
                o = self.J[jn]
                o.rotation_euler = v
                o.keyframe_insert("rotation_euler", frame=f)
            if "hips_z" in st:
                self.J["hips"].location.z = 0.93 * self.s + st["hips_z"]
            else:
                self.J["hips"].location.z = 0.93 * self.s
            self.J["hips"].keyframe_insert("location", frame=f)
            fc = st.get("face", {})
            self._face(f, fc)

    def _face(self, f, fc):
        br_raise, br_tilt = fc.get("brows", (0.0, 0.0))
        for i, (br, sx) in enumerate(zip(self.brows, (1, -1))):
            br.location.z = self.r * 0.5 + br_raise * self.r * 0.25
            # positive tilt: inner ends up (worried); negative: angry
            br.rotation_euler = (0, sx * br_tilt * 0.5, 0)
            br.keyframe_insert("location", frame=f)
            br.keyframe_insert("rotation_euler", frame=f)
        lx, lz = fc.get("look", (0.0, 0.0))
        for e in self.eyes:
            e.rotation_euler = (lz, 0, -lx)
            e.keyframe_insert("rotation_euler", frame=f)
        lid = fc.get("lids", 0.0)  # 0 open, 1 closed, 0.5 half
        for l in self.lids:
            l.rotation_euler = (math.radians(75 - 170 * lid), 0, 0)
            l.keyframe_insert("rotation_euler", frame=f)
        mouth = fc.get("mouth", {})
        for o in (self.mouth, self.teeth):
            for kb in o.data.shape_keys.key_blocks[1:]:
                kb.value = mouth.get(kb.name, 0.0)
                kb.keyframe_insert("value", frame=f)


# ------------------------------------------------------------------ motion helpers
def walk_cycle(phase, amp=1.0, arm=1.0, run=False):
    """Joint rotations for a walk/run at the given phase (radians)."""
    a = 0.45 * amp if not run else 0.75 * amp
    sL = math.sin(phase)
    sR = math.sin(phase + math.pi)
    j = {
        "hipL": (a * sL, 0, 0), "hipR": (a * sR, 0, 0),
        "knL": (-max(0, -math.sin(phase - 0.9)) * (0.9 if not run else 1.5), 0, 0),
        "knR": (-max(0, -math.sin(phase - 0.9 + math.pi)) * (0.9 if not run else 1.5), 0, 0),
        "shL": (-0.5 * arm * sL * (1.4 if run else 1), 0.12, 0),
        "shR": (-0.5 * arm * sR * (1.4 if run else 1), -0.12, 0),
        "elL": (0.3 + (0.9 if run else 0.2), 0, 0), "elR": (0.3 + (0.9 if run else 0.2), 0, 0),
        "spine": (0.12 if run else 0.03, 0, 0.05 * sL),
    }
    bounce = (0.035 if not run else 0.07) * abs(math.cos(phase))
    return j, bounce


# ------------------------------------------------------------------ arm IK
def arm_ik(p, side, target, pole=(1.0, -0.2, -0.6)):
    """Two-bone IK for an arm. `target` is the hand position in the SPINE frame
    (character local, origin at the spine pivot). Returns {shX: euler, elX: euler}."""
    from mathutils import Matrix
    s = p.s
    sh = Vector(p.J["sh" + side].location)
    L1, L2 = 0.27 * s, 0.29 * s
    T = Vector(target) - sh
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, T.length))
    T = T.normalized() * d
    pole = Vector(pole)
    if side == "L":
        pole.x = -pole.x
    # elbow position in the plane of T and pole
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    tn = T.normalized()
    pp = (pole - tn * pole.dot(tn))
    if pp.length < 1e-6:
        pp = Vector((0, 0, -1)) - tn * (-tn.z)
    pp.normalize()
    E = tn * a + pp * h
    u = E.normalized()
    w = (T - E).normalized()
    hinge = u.cross(w)
    if hinge.length < 1e-6:
        hinge = Vector((1, 0, 0))
    hinge.normalize()
    zc = -u
    yc = zc.cross(hinge)
    R = Matrix((hinge, yc, zc)).transposed()
    th = math.acos(max(-1.0, min(1.0, u.dot(w))))
    e = R.to_euler("XYZ")
    return {"sh" + side: (e.x, e.y, e.z), "el" + side: (th, 0.0, 0.0)}


# ------------------------------------------------------------------ crowd (lightweight extras)
CROWD_SHIRTS = [(0.85, 0.85, 0.82), (0.75, 0.2, 0.15), (0.15, 0.3, 0.6), (0.9, 0.7, 0.15),
                (0.2, 0.45, 0.3), (0.55, 0.15, 0.4), (0.95, 0.5, 0.1), (0.35, 0.35, 0.38),
                (0.6, 0.75, 0.85), (0.9, 0.4, 0.5), (0.45, 0.3, 0.15), (0.1, 0.1, 0.12)]
CROWD_PANTS = [(0.12, 0.12, 0.15), (0.3, 0.27, 0.22), (0.85, 0.83, 0.78), (0.18, 0.2, 0.3)]


def _crowd_mats():
    return dict(
        hair=_dark(),
        white=mat("eye_white_c", (0.92, 0.9, 0.86), rough=0.3),
        pupil=mat("pupil_c", (0.01, 0.01, 0.01), rough=0.2),
        mouth=mat("mouth_c", (0.12, 0.02, 0.02), rough=0.5),
        topi=mat("cloth_topi_c", (0.93, 0.93, 0.9), rough=0.8),
        turban=mat("cloth_turban_c", (0.85, 0.35, 0.05), rough=0.8),
        turban2=mat("cloth_turban_c2", (0.75, 0.1, 0.15), rough=0.8),
    )


def crowd_figure(name, seed, pose="seat", parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
                 expression="neutral"):
    """One-mesh extra. Origin at the head centre; faces +Y.
    pose: 'seat' (torso + arms), 'stand' (+ one arm up to a rail), 'hang' (full body,
    right arm up gripping, used on door steps)."""
    from mathutils import Matrix
    import random as _r
    rnd = _r.Random(seed)
    cm = _crowd_mats()
    skin = skin_mat(rnd.randint(0, 4))
    shirt = cloth("crowd_s%d" % (seed % len(CROWD_SHIRTS)), CROWD_SHIRTS[seed % len(CROWD_SHIRTS)])
    pants = cloth("crowd_p%d" % (seed % len(CROWD_PANTS)), CROWD_PANTS[seed % len(CROWD_PANTS)])
    mats = [skin, cm["hair"], cm["white"], cm["pupil"], cm["mouth"], shirt, pants, cm["topi"],
            cm["turban"], cm["turban2"]]
    SK, HR, WH, PU, MO, SH, PA, TP, TU, TU2 = range(10)
    bm = bmesh.new()

    def tag(res, mi):
        vs = res["verts"]
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = mi

    def sph(c, r, mi, sc=(1, 1, 1), seg=12, ring=8):
        m4 = Matrix.Translation(c) @ Matrix.Diagonal(Vector(sc).to_4d())
        res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r, matrix=m4)
        tag(res, mi)
        return res

    def rod(a, b, r, mi, r2=None, seg=8):
        a, b = Vector(a), Vector(b)
        d = b - a
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        m4 = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                                    radius2=r if r2 is None else r2, depth=d.length, matrix=m4)
        tag(res, mi)

    hr = 0.13 * rnd.uniform(0.95, 1.05)
    sph((0, 0, 0), hr, SK, (0.95, 0.95, 1.08), seg=16, ring=10)
    # hair / headwear
    hw = rnd.random()
    if hw < 0.12:
        sph((0, -0.01, 0.1), hr * 0.92, TP, (1.0, 1.05, 0.45))
    elif hw < 0.22:
        sph((0, -0.01, 0.09), hr * 1.12, TU if rnd.random() < 0.6 else TU2, (1.0, 1.05, 0.62))
    else:
        res = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=hr * 1.05,
                                        matrix=Matrix.Translation((0, -0.012, 0.018)))
        kill = [v for v in res["verts"] if v.co.z < 0.0 + 0.018 or
                (v.co.y > 0.06 and v.co.z < 0.09)]
        tag(res, HR)
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        if hw > 0.85:     # long hair with a bun
            sph((0, -0.13, -0.02), 0.06, HR)
    # face
    ex = {"neutral": (0.0, 0.0), "shock": (0.02, 0.0), "grin": (0.0, 0.0)}[expression]
    lx, ly = rnd.uniform(-0.012, 0.012), rnd.uniform(-0.006, 0.006)
    for sx in (-1, 1):
        sph((sx * 0.046, 0.108, 0.025 + ex[0]), 0.03 + ex[0] * 0.4, WH, seg=10, ring=6)
        sph((sx * 0.046 + lx, 0.133, 0.025 + ex[0] + ly), 0.016, PU, seg=8, ring=5)
        rod((sx * 0.025, 0.12, 0.075 + ex[0] * 2), (sx * 0.07, 0.115, 0.07 + ex[0] * 2), 0.009, HR,
            seg=5)
    sph((0, 0.128, -0.02), 0.024, SK, seg=8, ring=6)
    if rnd.random() < 0.35:
        rod((-0.035, 0.122, -0.045), (0.035, 0.122, -0.045), 0.011, HR, seg=5)   # moustache
    if expression == "shock":
        sph((0, 0.118, -0.075), 0.028, MO, (1.0, 0.5, 1.3), seg=8, ring=6)
    else:
        rod((-0.03, 0.118, -0.072), (0.03, 0.118, -0.068), 0.008, MO, seg=5)
    # ears
    for sx in (-1, 1):
        sph((sx * 0.125, 0.0, 0.0), 0.028, SK, (0.6, 1, 1.2), seg=8, ring=5)
    # neck, torso, arms
    rod((0, 0, -0.1), (0, 0, -0.2), 0.05, SK)
    bw = rnd.uniform(0.17, 0.22)
    sph((0, 0, -0.43), 1.0, SH, (bw, 0.13, 0.27), seg=14, ring=8)
    shL, shR = Vector((-bw * 0.95, 0, -0.27)), Vector((bw * 0.95, 0, -0.27))
    if pose == "seat":
        rod(shL, shL + Vector((-0.02, 0.12, -0.36)), 0.045, SH)
        rod(shR, shR + Vector((0.02, 0.12, -0.36)), 0.045, SH)
        if rnd.random() < 0.4:      # elbow on the sill
            rod(shR, shR + Vector((0.05, 0.3, -0.1)), 0.045, SH)
            sph(shR + Vector((0.05, 0.3, -0.1)), 0.045, SK)
    else:
        up = shR + Vector((0.08, rnd.uniform(-0.05, 0.1), 0.52))
        rod(shR, up, 0.045, SH)
        sph(up + Vector((0, 0, 0.03)), 0.045, SK)
        rod(shL, shL + Vector((-0.04, 0.05, -0.5)), 0.045, SH)
        sph(shL + Vector((-0.04, 0.05, -0.53)), 0.042, SK)
    if pose in ("hang", "stand"):
        for sx in (-1, 1):
            hp = Vector((sx * 0.09, 0, -0.66))
            kn = hp + Vector((0, 0.03, -0.45))
            ft = kn + Vector((0, -0.02, -0.45))
            rod(hp, kn, 0.065, PA)
            rod(kn, ft, 0.058, PA)
            sph(ft + Vector((0, 0.06, -0.02)), 0.05, PA if rnd.random() < 0.5 else HR,
                (1, 1.8, 0.6))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m_ in mats:
        me.materials.append(m_)
    for p in me.polygons:
        p.use_smooth = True
    o = lib._finish(name, me, None, loc=loc, rot=rot, parent=parent)
    return o
