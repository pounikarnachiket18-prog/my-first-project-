"""Build the whole animated scene (train, world, people, shots) and save a .blend.

Run:  <python-with-bpy> build.py [out.blend]
Timeline: 30 fps, frames 0..481 (16.07 s), synced to the reference narration.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
from mathutils import Euler, Matrix, Vector  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)

import lib  # noqa: E402
import people  # noqa: E402
import props  # noqa: E402
import train  # noqa: E402
import world  # noqa: E402
from lib import ease, ease_in, ease_out, lerp, smoothnoise, sphere  # noqa: E402
from spec import DOOR, RAIL_TOP  # noqa: E402

OUT = sys.argv[-1] if sys.argv[-1].endswith(".blend") else os.path.join(HERE, "..", "build",
                                                                          "train_comedy.blend")
F_END = 481
FI = 224                       # impact frame ("bhid gayi")
VF = 13.0 / 30.0               # train speed, metres per frame
LOCO_C_IMPACT = -10.46         # loco centre x at impact
D_PUSH = 4.5
OFFS = [-21.5, -44.5, -67.5, -90.5]   # coach centres relative to loco centre
KINDS = ["gen", "ac", "ac", "gen"]
NAMES = ["GEN1", "AC1", "AC2", "GEN2"]

sc = bpy.context.scene
sc.frame_start, sc.frame_end = 0, F_END
sc.render.fps = 30

# ------------------------------------------------------------------ build world
C_WORLD = lib.coll("World")
lib.set_coll(C_WORLD)
world.sky_and_sun()
world.track()
world.ohe()
protos = world.tree_protos()
lib.set_coll(C_WORLD)
OFFICE_POS = (-330.0, 260.0, 0.0)
world.FLAT_SPOTS[:] = [(OFFICE_POS[0], OFFICE_POS[1], 30), (210, -160, 80)]
world.ground()
VEG = world.veg_protos()
lib.set_coll(lib.coll("Vegetation"))
# action side (+y): trampled earth where the passengers spill out, a bare spot where the
# ticket lands, lush verge grass everywhere else
_vp = world.veg_patch
_vp("V_short_a", -46, -24.2, 4.7, 14, VEG["short"], 5, 0.7, 1.3, seed=11)
_vp("V_short_b", -19.2, -1, 4.7, 14, VEG["short"], 5, 0.7, 1.3, seed=12)
_vp("V_short_c", -24.2, -19.2, 8.2, 14, VEG["short"], 5, 0.7, 1.3, seed=13)
_vp("V_grass_a", -230, -46, 5.3, 14, VEG["grass"], 11, 0.7, 1.35, patch=0.36, seed=21)
_vp("V_grass_b", -1, 120, 4.8, 14, VEG["grass"], 11, 0.7, 1.35, patch=0.36, seed=22)
_vp("V_grass_c", -230, 120, 14, 42, VEG["grass"], 9, 0.7, 1.4, patch=0.4, seed=23)
_vp("V_dry_a", -230, 120, 42, 52, VEG["dry"], 7, 0.8, 1.5, patch=0.3, seed=24)
# far side (-y): verge strip, then a mustard field in full bloom
_vp("V_grass_d", -230, 120, -13.5, -10.1, VEG["grass"], 10, 0.7, 1.3, patch=0.35, seed=25)
_vp("V_must_a", -230, 120, -62, -13.5, VEG["mustard"], 6, 0.75, 1.25, patch=0.18,
    patch_scale=0.05, seed=26)
lib.set_coll(C_WORLD)
world.scatter_trees(protos, exclude=[(OFFICE_POS[0], OFFICE_POS[1], 20), (210, -160, 70)])
world.village(210, -160)
world.hills()
world.signals()

# ------------------------------------------------------------------ train
C_TRAIN = lib.coll("Train")
lib.set_coll(C_TRAIN)
M = train.M()
LOCO = train.locomotive("LOCO", M)
COACHES = [train.coach(n, k, M) for n, k in zip(NAMES, KINDS)]
WAGON = train.freight_wagon("WAGON", M)


def loco_center(f):
    if f <= FI:
        return LOCO_C_IMPACT - VF * (FI - f)
    s = f - FI
    tau = D_PUSH / VF
    return LOCO_C_IMPACT + D_PUSH * (1 - math.exp(-s / tau))


def coach_center(i, f):
    base = LOCO_C_IMPACT + OFFS[i]
    if f <= FI:
        return base - VF * (FI - f)
    s = f - FI
    D = D_PUSH + 0.3 * (i + 1)
    tau = D / VF
    return base + D * (1 - math.exp(-s / tau))


def rot_about(pivot, euler):
    """Matrix rotating about a world pivot."""
    return (Matrix.Translation(pivot) @ euler.to_matrix().to_4x4() @
            Matrix.Translation(-Vector(pivot)))


def key_vehicle(v, f, cx, extra=None, wheel_angle=None):
    root = v["root"]
    base = Matrix.Translation((cx, 0, RAIL_TOP))
    mw = base
    if extra is not None:
        mw = extra @ base
    loc, q, sc_ = mw.decompose()
    root.location = loc
    root.rotation_euler = q.to_euler("XYZ")
    root.keyframe_insert("location", frame=f)
    root.keyframe_insert("rotation_euler", frame=f)
    if wheel_angle is not None:
        for ws in v["ws"]:
            ws.rotation_euler = (0, wheel_angle, 0)
            ws.keyframe_insert("rotation_euler", frame=f)


def loco_extra(f):
    if f <= FI:
        return None
    s = f - FI
    c = loco_center(f)
    pivot = Vector((c - 10.0, 0, RAIL_TOP))
    yaw = math.radians(18) * ease_out(s / 16)
    pitch_up = (math.radians(5) * math.sin(math.pi * min(1, s / 9)) * (1 if s < 9 else 0)
                - math.radians(1.2) * ease((s - 7) / 8))
    roll = -math.radians(10) * ease_out((s - 3) / 16) + math.radians(1.5) * math.sin(
        max(0, s - 10) * 0.5) * math.exp(-max(0, s - 10) / 10)
    drop = -0.45 * ease((s - 6) / 7)
    # front lifts: rotate about the rear pivot, nose up = negative Y rotation
    r = rot_about(pivot, Euler((roll, -pitch_up, yaw), "XYZ"))
    return Matrix.Translation((0, 0.6 * ease_out(s / 16), drop)) @ r


def coach_extra(i, f):
    if f <= FI:
        return None
    s = f - FI - 2 * i
    if s <= 0:
        return None
    c = coach_center(i, f)
    amp = [1.0, 0.6, 0.4, 0.3][i]
    pitch = math.radians(1.6) * amp * math.sin(s * 0.55) * math.exp(-s / 12)
    roll = 0.0
    yaw = 0.0
    if i == 0:
        roll = -math.radians(3.5) * ease_out(s / 10) + math.radians(1.5) * math.sin(s * 0.7) * \
            math.exp(-s / 8)
        yaw = math.radians(2.2) * ease_out(s / 12)
    elif i == 1:
        yaw = -math.radians(1.6) * ease_out(s / 14)
        roll = math.radians(1.2) * ease_out(s / 12)
    elif i == 2:
        yaw = math.radians(0.8) * ease_out(s / 16)
    pivot = Vector((c, 0, RAIL_TOP))
    return rot_about(pivot, Euler((roll, pitch, yaw), "XYZ"))


for f in range(-2, F_END + 3):
    lc = loco_center(f)
    wang = (min(lc, loco_center(FI + 6)) / LOCO["wr"])
    key_vehicle(LOCO, f, lc, loco_extra(f), wheel_angle=wang)
    for i, v in enumerate(COACHES):
        cc = coach_center(i, f)
        stop_at = coach_center(i, FI + 30)
        key_vehicle(v, f, cc, coach_extra(i, f), wheel_angle=min(cc, stop_at) / v["wr"])
    # wagon: pushed forward and tipped away from the camera
    s = max(0, f - FI)
    wx = 7.75 + 1.25 * max(0.0, loco_center(f) - LOCO_C_IMPACT)
    ex = None
    if s > 0:
        tip = math.radians(86) * ease_in(min(1.0, s / 15))
        if s > 15:      # lands on its side, rocks once
            tip -= math.radians(5) * math.sin((s - 15) * 0.6) * math.exp(-(s - 15) / 6)
        ex = (Matrix.Translation((0, -0.9 * ease(s / 15), -0.28 * ease((s - 8) / 7))) @
              rot_about(Vector((wx, -1.45, RAIL_TOP)), Euler((tip, 0, -math.radians(7) *
                        ease_out(s / 14)), "XYZ")))
    key_vehicle(WAGON, f, wx, ex)
# pantograph drops after impact
pan = LOCO["panto"]
lib.key_rot(pan, FI, (0, 0, 0))
lib.key_rot(pan, FI + 8, (0, 0.5, 0))


# helper: world-space point on a vehicle at frame f
def vpoint(v, f, local):
    sc.frame_set(f)
    return v["root"].matrix_world @ Vector(local)


# ------------------------------------------------------------------ doors
GEN1 = COACHES[0]


def door(v, idx, side):
    for d in v["doors"]:
        if d["side"] == side and (d["x"] > 0) == (idx == "A"):
            return d


def key_door(d, f, ang):
    a = -d["end"] * d["side"] * math.radians(ang)
    d["hinge"].rotation_euler = (0, 0, a)
    d["hinge"].keyframe_insert("rotation_euler", frame=f)


dA, dB = door(GEN1, "A", 1), door(GEN1, "B", 1)
for d in (dA, dB):
    key_door(d, 0, 0)
# door A stays open (folded back) for the door-hanger, closes off-screen
key_door(dA, 0, 160); key_door(dA, 112, 160); key_door(dA, 118, 0)
for d, f0 in ((dA, 262), (dB, 265)):
    key_door(d, f0, 0)
    key_door(d, f0 + 3, 115)
    key_door(d, f0 + 6, 92)
    key_door(d, f0 + 9, 104)
    key_door(d, f0 + 13, 100)

# ------------------------------------------------------------------ people
C_PEOPLE = lib.coll("People")
lib.set_coll(C_PEOPLE)
GROUND = lambda x, y: world.ballast_height(y)  # noqa: E731

FLOOR_LOCAL_Z = 1.09     # coach floor top, vehicle-local


def door_floor(d, f, out=0.0):
    """World point on the door threshold (local x of door, at the body side)."""
    return vpoint(GEN1, f, (d["x"], d["side"] * (1.55 + out), FLOOR_LOCAL_Z))


GEN1_YAW_END = None


def coach_yaw(f):
    sc.frame_set(f)
    return GEN1["root"].matrix_world.to_euler()[2]


def walk_state(f, f0, f1, p0, p1, run=False, amp=1.0, arm=1.0, cadence=None, yaw=None, j_over=None,
               face=None, hips_bounce=True):
    t = (f - f0) / max(1, (f1 - f0))
    t = min(1, max(0, t))
    p = Vector(p0).lerp(Vector(p1), t)
    dist = (Vector(p1) - Vector(p0)).length
    if cadence is None:
        cadence = (2 * math.pi) / (0.9 if not run else 0.62)
    phase = (dist * t) * cadence
    j, b = people.walk_cycle(phase, amp=amp, arm=arm, run=run)
    if j_over:
        j.update(j_over)
    d = Vector(p1) - Vector(p0)
    yy = math.atan2(-d.x, d.y) if yaw is None else yaw
    z = GROUND(p.x, p.y)
    return dict(loc=(p.x, p.y, z), yaw=yy, j=j, hips_z=b if hips_bounce else 0.0, face=face or {})


def jump_state(f, f0, f1, p0, p1, yaw, face=None, flail=True):
    t = min(1, max(0, (f - f0) / (f1 - f0)))
    p = Vector(p0).lerp(Vector(p1), t)
    h = 0.45 * math.sin(math.pi * t)
    z = lerp(p0[2], GROUND(p1[0], p1[1]), t) + h
    ph = f * 1.3
    j = {"hipL": (0.6 * math.sin(math.pi * t), 0, 0), "hipR": (0.3, 0, 0),
         "knL": (-0.9 * math.sin(math.pi * t), 0, 0), "knR": (-0.6, 0, 0),
         "shL": (-2.4 + 0.5 * math.sin(ph), 0.5, 0) if flail else (0.4, 0.3, 0),
         "shR": (-2.4 + 0.5 * math.cos(ph), -0.5, 0) if flail else (0.4, -0.3, 0),
         "elL": (0.4, 0, 0), "elR": (0.4, 0, 0), "spine": (0.15, 0, 0)}
    land = max(0, (f - f1 + 3) / 6) if f > f1 - 3 else 0
    return dict(loc=(p.x, p.y, z), yaw=yaw, j=j, hips_z=-0.12 * math.sin(math.pi * min(1, land)),
                face=face or {})


ALL_FRAMES = range(0, F_END + 1)
PEOPLE = {}


def person(key, **cfg):
    p = people.Person(key, **cfg)
    PEOPLE[key] = p
    return p


def hide_until(p, f_show, f_hide=None):
    rng = [(f_show, (f_hide or F_END + 10))]
    for o in [p.root] + [c for c in p.root.children_recursive]:
        lib.visible_only(o, rng, total=(-5, F_END + 10))


# --- P1: panic runner (white kurta, topi, moustache)
P1 = person("P1", skin=0, top=(0.93, 0.9, 0.82), bottom=(0.9, 0.88, 0.82), kurta=True,
            headwear="topi", moustache=True)
# --- P2: stumbler (blue shirt)
P2 = person("P2", skin=1, top=(0.18, 0.38, 0.7), bottom=(0.12, 0.12, 0.16), hair="short")
# --- P3: giant suitcase (yellow kurta, beard)
P3 = person("P3", skin=2, top=(0.85, 0.6, 0.1), bottom=(0.85, 0.82, 0.75), kurta=True,
            hair="short", beard=True, height=1.62)
# --- P4: desperate searcher (turban)
P4 = person("P4", skin=3, top=(0.95, 0.95, 0.95), bottom=(0.25, 0.25, 0.3), headwear="turban",
            beard=True, girth=1.12)
# --- P5: wrong suitcase (cap, striped shirt colour)
P5 = person("P5", skin=4, top=(0.55, 0.12, 0.12), bottom=(0.2, 0.22, 0.3), headwear="cap",
            height=1.74)
# --- P6: lady in saree
P6 = person("P6", skin=2, top=(0.35, 0.12, 0.45), bottom=(0.3, 0.1, 0.4), saree=(0.95, 0.45, 0.1),
            hair="long", height=1.58)
# --- P8: door-hanger in S02
P8 = person("P8", skin=1, top=(0.2, 0.55, 0.35), bottom=(0.15, 0.15, 0.18), hair="short",
            moustache=True)
# --- window passengers
WIN_CFG = [dict(skin=0, top=(0.8, 0.3, 0.2), hair="short", moustache=True),
           dict(skin=2, top=(0.9, 0.8, 0.3), hair="long", saree=None),
           dict(skin=3, top=(0.3, 0.5, 0.8), headwear="topi"),
           dict(skin=1, top=(0.6, 0.6, 0.6), hair="short", glasses=True),
           dict(skin=4, top=(0.2, 0.6, 0.5), headwear="turban", beard=True),
           dict(skin=0, top=(0.95, 0.6, 0.7), hair="long")]
WIN_X = [-4.2, -2.8, -1.4, 0.0, 1.4, 2.8]     # local x near window centres (GEN_WIN items)
WPEOPLE = [person("W%d" % i, height=1.6, bottom=(0.2, 0.2, 0.2), **c) for i, c in enumerate(WIN_CFG)]
# --- official
BABU = person("BABU", skin=4, top=(0.92, 0.9, 0.84), bottom=(0.25, 0.22, 0.2), vest=(0.11, 0.012, 0.022),
              hair="bald", moustache=True, glasses=True, girth=1.3, height=1.68)

# baggage
lib.set_coll(lib.coll("Luggage"))
BAGS = {}
for key, kind, col in (("blue", "suitcase", (0.05, 0.2, 0.55)), ("roll", "bedroll", (0.45, 0.1, 0.1)),
                       ("trunk", "trunk", (0.1, 0.35, 0.25)), ("redbp", "backpack", (0.7, 0.12, 0.08)),
                       ("duffel", "duffel", (0.15, 0.15, 0.17)), ("sack", "sack", None),
                       ("maroon", "suitcase", (0.42, 0.05, 0.12)), ("ybp", "backpack", (0.95, 0.7, 0.1)),
                       ("pink", "pinkcase", None)):
    BAGS[key] = props.bag(kind, "BAG_" + key, col or (0.5, 0.5, 0.5))
GIANT = props.bag("suitcase", "BAG_giant", (0.1, 0.45, 0.55), scale=1.75)

# ---------------------------------------------------------------- window passengers
lib.set_coll(C_PEOPLE)


def win_state(i):
    lx = WIN_X[i] + random.Random(i).uniform(-0.15, 0.15)
    standing = i in (1, 4)

    def fn(f):
        # follow the coach: build world transform from local placement
        sc.frame_set(f)
        mw = GEN1["root"].matrix_world
        base_z = (0.0 if standing else -0.30)
        loc = mw @ Vector((lx, 1.08, FLOOR_LOCAL_Z + base_z))
        yaw = mw.to_euler()[2]
        roll = mw.to_euler()[0]
        rnd = random.Random(i * 7)
        look = (0.6 * math.sin(f * 0.03 + i), 0.0)
        face = {"mouth": {"smile": 0.6} if i % 2 == 0 else {"neutral": 1}, "look": look,
                "lids": 0.15, "brows": (0.0, 0.0)}
        jj = {"shL": (0.4, 0.1, 0), "shR": (0.4, -0.1, 0), "elL": (1.0, 0, 0), "elR": (1.0, 0, 0),
              "neck": (0, 0, 0.4 * math.sin(f * 0.02 + i * 2))}
        if not standing:
            jj.update({"hipL": (1.5, 0, 0), "hipR": (1.5, 0, 0), "knL": (-1.5, 0, 0),
                       "knR": (-1.5, 0, 0)})
        if standing:
            jj["shR"] = (-2.6, -0.2, 0)   # holding the overhead rail
        # S04: one passenger turns to camera puzzled
        if i == 3 and 104 <= f <= 130:
            t = ease((f - 106) / 6)
            jj["neck"] = (0.05, 0, 0.55 * t)
            face = {"mouth": {"huh": 1.0}, "brows": (0.9 * t, 0.5 * t), "look": (0.2 * t, 0.05),
                    "lids": 0.0}
            if 113 <= f <= 116:
                face["lids"] = 0.9
            jj["shR"] = (lerp(0.4, -1.9, t), lerp(-0.1, -0.6, t), 0)
            jj["elR"] = (lerp(1.0, 2.2, t), 0, 0)
        if i == 1 and 104 <= f <= 130:
            face = {"mouth": {"frown": 1.0}, "brows": (0.3, -0.4), "look": (0.6, 0)}
        if f >= FI:
            t = ease((f - FI) / 5)
            shake = 0.15 * math.sin(f * 1.7 + i) * math.exp(-(f - FI) / 25)
            face = {"mouth": {"O" if i % 2 else "yell": 1.0}, "brows": (1.0 * t, 0.7 * t),
                    "look": (0.5 * math.sin(f * 0.4 + i), 0.1), "lids": 0.0}
            jj["neck"] = (0.1 + shake, 0, shake)
            jj["shL"] = (-2.0 * t, 0.4, 0)
            jj["shR"] = (-2.0 * t, -0.4, 0)
            jj["elL"] = (0.6, 0, 0)
            jj["elR"] = (0.6, 0, 0)
        return dict(loc=tuple(loc), yaw=yaw, roll=0.0, pitch=roll, j=jj, face=face)
    return fn


# window passengers face outward (+y): character +Y local = world +y when yaw=coach yaw
for i, wp in enumerate(WPEOPLE):
    wp.bake(ALL_FRAMES, win_state(i))

# ---------------------------------------------------------------- P8 door hanger (S02)


def p8_state(f):
    sc.frame_set(f)
    mw = GEN1["root"].matrix_world
    loc = mw @ Vector((dA["x"] - 0.05, 1.42, FLOOR_LOCAL_Z))
    yaw = mw.to_euler()[2] - 0.35
    wave = math.sin(f * 0.45)
    j = {"shL": (-2.3, 0.6, 0), "elL": (0.5, 0, 0),           # holding the grab rail
         "shR": (-1.2 + 0.35 * wave, -1.2, 0), "elR": (0.9 + 0.4 * wave, 0, 0),
         "spine": (0, -0.25, 0.1), "neck": (0.1, -0.2, 0.3),
         "hipL": (0.15, 0.15, 0), "hipR": (-0.1, -0.25, 0), "knR": (-0.25, 0, 0)}
    face = {"mouth": {"grin": 1.0}, "brows": (0.4, 0.0), "lids": 0.15, "look": (0.3, 0.05)}
    return dict(loc=tuple(loc), yaw=yaw, roll=0.0, j=j, face=face)


P8.bake(range(0, 112), p8_state)
hide_until(P8, -5, 108)

# ---------------------------------------------------------------- exit choreography
FS = 262            # settle frame used for door positions
A0 = door_floor(dA, FS)
B0 = door_floor(dB, FS)
YAW_OUT = coach_yaw(FS)   # facing +y out of the coach
print("door A", A0, "door B", B0)


def out_pt(base, dx, y, z=None):
    return Vector((base.x + dx, y, GROUND(base.x + dx, y) if z is None else z))


# P1 runs out of door A
P1_FACE = {"mouth": {"yell": 1.0}, "brows": (1.0, 0.8), "lids": 0.0, "look": (0, 0)}


def p1_state(f):
    if f < 266:
        return dict(loc=tuple(A0 + Vector((0, -0.6, 0))), yaw=YAW_OUT, face=P1_FACE)
    if f < 276:
        return jump_state(f, 266, 276, A0, out_pt(A0, 0.5, 3.1), YAW_OUT, face=P1_FACE)
    flail = {"shL": (-2.6 + 0.6 * math.sin(f * 0.9), 0.7, 0), "shR": (-2.6 + 0.6 * math.cos(f * 0.9),
             -0.7, 0), "elL": (0.6, 0, 0), "elR": (0.6, 0, 0)}
    fc = dict(P1_FACE)
    fc["look"] = (0.4 * math.sin(f * 0.3), 0)
    return walk_state(f, 276, 306, out_pt(A0, 0.5, 3.1), out_pt(A0, 12.0, 9.0), run=True,
                      j_over=flail, face=fc)


P1.bake(range(260, 320), p1_state)
hide_until(P1, 266, 320)

# P2 steps out of door A, foot catches, stumbles and lands face down; lifts head dazed later
P2_REST = out_pt(A0, 1.6, 4.7)
P2_LIE = -(math.pi / 2 - 0.1)
SACK_HIT = 327


def p2_state(f):
    face = {"mouth": {"O": 1.0}, "brows": (1.0, 0.6), "lids": 0.0}
    step = out_pt(A0, 0.15, 2.05, A0.z - 0.52)
    mid = out_pt(A0, 1.1, 3.8)
    if f < 277:
        return dict(loc=tuple(A0), yaw=YAW_OUT, face=face)
    if f < 282:
        t = (f - 277) / 5
        p = A0.lerp(step, ease(t))
        return dict(loc=tuple(p), yaw=YAW_OUT, j={"hipR": (0.7 * t, 0, 0), "knR": (-0.4, 0, 0),
                    "shL": (-0.5, 0.3, 0), "shR": (-0.5, -0.3, 0)}, face=face)
    flail = {"shL": (-2.2 + 0.9 * math.sin(f * 1.1), 0.8, 0),
             "shR": (-2.2 + 0.9 * math.cos(f * 1.1), -0.8, 0), "elL": (0.5, 0, 0), "elR": (0.5, 0, 0)}
    if f < 294:
        t = (f - 282) / 12
        st = walk_state(f, 282, 294, step, mid, run=True, j_over=flail, face=face)
        z0 = lerp(step.z, GROUND(mid.x, mid.y), ease(min(1, t * 2.5)))
        st["loc"] = (st["loc"][0], st["loc"][1], z0)
        st["pitch"] = -lerp(0.2, 0.55, t)
        st["yaw"] = YAW_OUT - 0.25
        return st
    if f < 301:
        t = (f - 294) / 7
        p = mid.lerp(P2_REST, ease(t))
        p.z = GROUND(p.x, p.y) + 0.15 * ease(t) + 0.25 * math.sin(math.pi * t)
        pitch = lerp(0.55, -P2_LIE, ease_in(t))
        j = {"shL": (-2.9, 0.6, 0), "shR": (-2.9, -0.6, 0), "hipL": (-0.3 * t, 0, 0),
             "knL": (-0.5 * t, 0, 0), "neck": (-0.6 * t, 0, 0)}
        return dict(loc=tuple(p), yaw=YAW_OUT - 0.25 * (1 - t), pitch=-pitch, j=j, face=face)
    p = P2_REST.copy()
    p.z = GROUND(p.x, p.y) + 0.15
    j = {"shL": (-2.9, 0.7, 0), "shR": (-2.9, -0.7, 0), "hipL": (-0.3, 0, 0), "knL": (-0.5, 0, 0),
         "knR": (-0.9, 0, 0), "neck": (-0.65, 0, 0)}
    face = {"mouth": {"frown": 1.0}, "brows": (-0.2, 0.6), "lids": 0.6}
    bump = math.exp(-((f - SACK_HIT) / 2.0) ** 2)
    j["spine"] = (-0.12 * bump, 0, 0)
    if f >= 334:
        t = ease((f - 334) / 10)
        j["neck"] = (lerp(-0.65, 0.55, t), 0, 0.3 * math.sin(f * 0.35) * t)   # lifts head, dazed
        j["shL"] = (lerp(-2.9, -1.3, t), 0.9, 0)
        j["elL"] = (lerp(0.0, 1.5, t), 0, 0)
        face = {"mouth": {"huh": 1.0}, "brows": (0.3, 0.8), "lids": 0.35,
                "look": (0.5 * math.sin(f * 0.25), 0.1)}
    return dict(loc=tuple(p), yaw=YAW_OUT, pitch=P2_LIE, j=j, face=face)


P2.bake(range(272, F_END + 1), p2_state)
hide_until(P2, 277)

# P3 carries a giant suitcase on his back out of door A, waddles across
GIANT_root, GIANT_half = GIANT
GIANT_root.parent = P3.J["spine"]
GIANT_root.location = (0, -0.38, 0.5)
GIANT_root.rotation_euler = (0.08, 0, 0)
P3_FACE = {"mouth": {"frown": 0.6, "O": 0.4}, "brows": (0.3, -0.6), "lids": 0.2}
P3_ARMS = {"spine": (0.28, 0, 0), "neck": (-0.25, 0, 0)}
P3_ARMS.update(people.arm_ik(P3, "L", (-0.3 * P3.s, -0.12, 0.95 * P3.s), pole=(1, 0.3, 0.2)))
P3_ARMS.update(people.arm_ik(P3, "R", (0.3 * P3.s, -0.12, 0.95 * P3.s), pole=(1, 0.3, 0.2)))


def p3_state(f):
    if f < 290:
        return dict(loc=tuple(A0 + Vector((0, -0.5, 0))), yaw=YAW_OUT, j=P3_ARMS, face=P3_FACE)
    if f < 302:
        t = (f - 290) / 12
        p = A0.lerp(out_pt(A0, -0.3, 2.9), ease(t))
        p.z = lerp(A0.z, GROUND(p.x, p.y), ease_in(t))
        sway = 0.25 * math.sin(f * 0.6)
        j = dict(P3_ARMS)
        j.update({"hipL": (0.5 * t, 0, 0), "knL": (-0.5 * t, 0, 0)})
        return dict(loc=tuple(p), yaw=YAW_OUT, roll=sway, j=j, face=P3_FACE)
    st = walk_state(f, 302, 372, out_pt(A0, -0.3, 2.9), out_pt(A0, 6.5, 8.2), amp=0.6, arm=0.0,
                    cadence=(2 * math.pi) / 0.5, j_over=P3_ARMS, face=P3_FACE)
    st["roll"] = 0.12 * math.sin(f * 0.5)     # waddle
    st["face"] = dict(P3_FACE)
    st["face"]["look"] = (0.3 * math.sin(f * 0.1), 0.1)
    return st


P3.bake(range(286, F_END + 1), p3_state)

hide_until(P3, 290)

# P4 (turban) hunts for his luggage among the bags
P4_SPOT = out_pt(A0, -3.5, 5.0)


def p4_state(f):
    worried = {"mouth": {"yell": 0.6, "O": 0.4}, "brows": (1.0, 0.9), "lids": 0.0}
    if f < 316:
        return dict(loc=tuple(A0), yaw=YAW_OUT, face=worried)
    if f < 323:
        return jump_state(f, 316, 323, A0, out_pt(A0, -0.4, 2.9), YAW_OUT, face=worried, flail=False)
    if f < 333:
        return walk_state(f, 323, 333, out_pt(A0, -0.4, 2.9), P4_SPOT, run=True, face=worried)
    # stand: hands on head, look left/right desperately, then crouch-check
    t = f - 333
    look = math.sin(t * 0.32)
    j = {"neck": (0.1, 0, 0.9 * look), "spine": (0.05, 0, 0.35 * look)}
    j.update(people.arm_ik(P4, "L", (-0.1 * P4.s, 0.02, 0.86 * P4.s), pole=(1, 0.2, 0.3)))
    j.update(people.arm_ik(P4, "R", (0.1 * P4.s, 0.02, 0.86 * P4.s), pole=(1, 0.2, 0.3)))
    fc = {"mouth": {"yell": 1.0} if (t // 12) % 2 == 0 else {"O": 1.0}, "brows": (1.0, 0.9),
          "look": (0.6 * look, 0)}
    yaw = YAW_OUT + 0.5 * math.sin(t * 0.11)
    if f >= 372:
        # bends to check a bag
        tt = ease((f - 372) / 10)
        j.update({"spine": (0.9 * tt, 0, 0), "shL": (-0.6, 0.2, 0), "shR": (-0.6, -0.2, 0),
                  "elL": (0.3, 0, 0), "elR": (0.3, 0, 0), "neck": (-0.3, 0, 0.3 * look)})
    return dict(loc=tuple(P4_SPOT), yaw=yaw, j=j, face=fc, hips_z=-0.05)


P4.bake(range(312, F_END + 1), p4_state)
hide_until(P4, 316)

# P5 walks out with the (wrong) pink suitcase and stares at it
PINK_root, PINK_half = BAGS["pink"]
P5_STOP = out_pt(A0, -2.2, 6.4)
P5_YAW_CAM = None


def p5_state(f):
    neutral = {"mouth": {"neutral": 1.0}, "brows": (0.1, 0.0), "lids": 0.15}
    hold = people.arm_ik(P5, "R", (0.24 * P5.s, 0.02, 0.15 * P5.s), pole=(1, -0.4, -0.6))
    if f < 306:
        return dict(loc=tuple(A0), yaw=YAW_OUT, j=hold, face=neutral)
    if f < 314:
        return jump_state(f, 306, 314, A0, out_pt(A0, -0.6, 2.8), YAW_OUT, face=neutral, flail=False)
    if f < 334:
        st = walk_state(f, 314, 334, out_pt(A0, -0.6, 2.8), P5_STOP, j_over=hold, face=neutral)
        return st
    t = f - 334
    yaw0 = YAW_OUT + 0.35
    S = P5.s
    rest_hand = Vector((0.24 * S, 0.02, 0.15 * S))
    look_hand = Vector((0.06 * S, 0.42, 0.42 * S))
    side_hand = Vector((0.36 * S, 0.22, 0.2 * S))
    lift = ease(t / 10) * (1 - ease((f - 356) / 8))
    hand = rest_hand.lerp(look_hand, lift)
    if f >= 356:
        hand = look_hand.lerp(side_hand, ease((f - 356) / 8))
    j = people.arm_ik(P5, "R", tuple(hand), pole=(1, -0.4, -0.6))
    j["neck"] = (-0.35 * lift - (0.2 if 356 <= f < 368 else 0), 0, -0.25 * lift)
    j["spine"] = (0, 0, -0.1 * lift)
    fc = {"mouth": {"neutral": 1.0}, "brows": (0.4 * lift, 0.3), "lids": 0.1, "look": (-0.2, -0.35)}
    if f >= 350:
        u = ease((f - 350) / 8)
        fc = {"mouth": {"huh": 1.0}, "brows": (1.0, 0.8 * u), "lids": 0.0, "look": (0.3, -0.35)}
    if f >= 366:
        # turns head to camera, left hand scratches head; blinks
        u = ease((f - 366) / 8)
        j["neck"] = (lerp(-0.2, 0.05, u), 0, lerp(0.0, 0.45, u))
        scratch = Vector((-0.16 * S, -0.06 + 0.02 * math.sin(f * 1.4), 0.84 * S))
        lh = Vector((-0.24 * S, 0.02, 0.15 * S)).lerp(scratch, u)
        j.update(people.arm_ik(P5, "L", tuple(lh), pole=(1, -0.3, 0.2)))
        fc = {"mouth": {"huh": 0.6, "frown": 0.4}, "brows": (1.0, 0.9), "lids": 0.0,
              "look": (lerp(0.3, 0.25, u), lerp(-0.35, 0.05, u))}
        if 384 <= f <= 387 or 398 <= f <= 400:
            fc["lids"] = 0.95
    if f >= 404:
        u = ease((f - 404) / 6)
        lh = Vector((-0.16 * S, -0.06, 0.84 * S)).lerp(Vector((-0.42 * S, 0.25, 0.3 * S)), u)
        j.update(people.arm_ik(P5, "L", tuple(lh), pole=(1, -0.3, -0.5)))
        j["spine"] = (0, 0, -0.1)
    return dict(loc=tuple(P5_STOP), yaw=yaw0, j=j, face=fc)


P5.bake(range(302, F_END + 1), p5_state)
PINK_root.parent = P5.J["handR"]
PINK_root.location = (0, 0.02, -0.29)
PINK_root.rotation_euler = (0, 0, math.pi / 2)
hide_until(P5, 306)

# P6 lady: exits door B, scolds with hands on hips
P6_SPOT = out_pt(B0, -1.2, 4.2)


def p6_state(f):
    fc = {"mouth": {"yell": 1.0} if (f // 6) % 2 else {"frown": 1.0}, "brows": (-0.2, -0.9),
          "lids": 0.15, "look": (0.3, 0)}
    if f < 314:
        return dict(loc=tuple(B0), yaw=YAW_OUT, face=fc)
    if f < 324:
        st = walk_state(f, 314, 324, out_pt(B0, 0, 2.6, B0.z), out_pt(B0, -0.4, 3.2), amp=0.35,
                        face=fc)
        st["loc"] = (st["loc"][0], st["loc"][1], lerp(B0.z, GROUND(B0.x, 3.2), (f - 314) / 10))
        return st
    if f < 338:
        return walk_state(f, 324, 338, out_pt(B0, -0.4, 3.2), P6_SPOT, amp=0.35, face=fc)
    j = {"shL": (0.0, 0.7, 0), "elL": (1.9, 0, 0.0), "shR": (-1.4, -0.5, 0.3), "elR": (0.3, 0, 0),
         "neck": (0.0, 0, 0.3 + 0.1 * math.sin(f * 0.5))}
    return dict(loc=tuple(P6_SPOT), yaw=YAW_OUT + 0.9, j=j, face=fc)


P6.bake(range(312, F_END + 1), p6_state)
hide_until(P6, 314)

# ---------------------------------------------------------------- the crowd
# General coaches are packed: faces at every window, people standing in the aisle,
# riders hanging out of the open doors. AC coaches stay calm (that is the joke).
from spec import GEN_WIN  # noqa: E402
lib.set_coll(lib.coll("Crowd"))
GEN2 = COACHES[3]
_cs = [1000]


def cf(v, pose, loc, rot=(0, 0, 0), expr="neutral"):
    _cs[0] += 1
    return people.crowd_figure("CR%d" % _cs[0], _cs[0] * 7 + 3, pose, parent=v["root"], loc=loc,
                               rot=rot, expression=expr)


W_WINDOWS = set(round(x, 1) for x in WIN_X)
crnd = random.Random(99)
for ci, v in ((0, GEN1), (3, GEN2)):
    for (wx, w) in GEN_WIN["items"]:
        for side in (1, -1):
            yaw = 0.0 if side > 0 else math.pi
            mine = ci == 0 and side == 1 and round(wx, 1) in W_WINDOWS
            if not mine:
                n = 2 if side > 0 else 1
                for k in range(n):
                    dx = (k - (n - 1) / 2) * 0.44 + crnd.uniform(-0.04, 0.04)
                    cf(v, "seat", (wx + dx, side * 1.22, 2.25 + crnd.uniform(-0.04, 0.04)),
                       (0, 0, yaw + crnd.uniform(-0.35, 0.35)))
                    if side > 0 and crnd.random() < 0.55:      # hands gripping the bars
                        hx = wx + dx + crnd.choice((-0.12, 0.12))
                        sphere("CRH%d" % _cs[0], 0.042, (hx, 1.5, 2.12 + crnd.uniform(-0.05, 0.1)),
                               people.skin_mat(crnd.randint(0, 4)), scale=(0.9, 0.7, 1.15),
                               parent=v["root"], segs=10, rings=6)
            if side > 0 or crnd.random() < 0.5:
                cf(v, "stand", (wx + crnd.uniform(-0.3, 0.3), side * 0.5,
                                2.52 + crnd.uniform(-0.05, 0.05)), (0, 0, yaw + crnd.uniform(-0.5, 0.5)))


def door_riders(v, d, n_in=2, vis=None):
    side, x = d["side"], d["x"]
    lean = -0.32 if side > 0 else 0.32
    R = Euler((0, lean, -math.pi / 2), "XYZ").to_matrix()
    feet = Vector((x + 0.1, side * 1.5, FLOOR_LOCAL_Z))
    objs = [cf(v, "hang", tuple(feet + R @ Vector((0, 0, 1.58))), (0, lean, -math.pi / 2),
               expr="neutral")]
    for k in range(n_in):
        objs.append(cf(v, "stand", (x + (k - 0.5) * 0.36, side * (1.15 - 0.2 * k), 2.64),
                       (0, 0, (0 if side > 0 else math.pi) + crnd.uniform(-0.4, 0.4))))
    if vis:
        for o in objs:
            lib.visible_only(o, [vis], total=(-5, F_END + 10))
    return objs


for v, sides in ((GEN2, (1, -1)), (GEN1, (-1,))):
    for side in sides:
        for idx in ("A", "B"):
            d = door(v, idx, side)
            key_door(d, 0, 160)
            door_riders(v, d)
# behind P8 in GEN1's door A while it is open (S02)
for k in range(2):
    o = cf(GEN1, "stand", (dA["x"] - 0.15 + k * 0.32, 1.05 - 0.25 * k, 2.64),
           (0, 0, crnd.uniform(-0.4, 0.4)))
    lib.visible_only(o, [(-5, 112)], total=(-5, F_END + 10))

# ---------------------------------------------------------------- more passengers pour out
lib.set_coll(C_PEOPLE)
PANIC = {"mouth": {"yell": 1.0}, "brows": (1.0, 0.8), "lids": 0.0, "look": (0, 0)}
EXTRA_CFG = [dict(skin=2, top=(0.2, 0.5, 0.75), hair="short", moustache=True),
             dict(skin=0, top=(0.9, 0.9, 0.85), kurta=True, headwear="topi"),
             dict(skin=3, top=(0.75, 0.2, 0.2), hair="short"),
             dict(skin=1, top=(0.3, 0.12, 0.4), saree=(0.1, 0.55, 0.5), hair="long", height=1.58),
             dict(skin=4, top=(0.95, 0.75, 0.2), headwear="turban", beard=True),
             dict(skin=2, top=(0.25, 0.25, 0.28), hair="short", glasses=True)]
EXTRA_T = [320, 325, 330, 336, 342, 348]


def extra_state(i):
    f0 = EXTRA_T[i]
    land = out_pt(A0, (-0.5, 0.1)[i % 2] + crnd.uniform(-0.1, 0.1), 3.1)
    end = out_pt(A0, -0.6 - 0.5 * i, 34.0)
    sp = (0.15, 0.17, 0.14, 0.13, 0.16, 0.15)[i]
    f1 = f0 + 8
    f2 = f1 + int((end - land).length / sp)
    flail = {"shL": (-2.4, 0.6, 0), "shR": (-2.4, -0.6, 0), "elL": (0.5, 0, 0), "elR": (0.5, 0, 0)}

    def fn(f):
        if f < f0:
            return dict(loc=tuple(A0 + Vector((0, -0.6, 0))), yaw=YAW_OUT, face=PANIC)
        if f < f1:
            return jump_state(f, f0, f1, A0, land, YAW_OUT, face=PANIC)
        return walk_state(f, f1, f2, land, end, run=True, face=PANIC,
                          j_over=flail if i in (1, 4) else None)
    return fn


for i, c in enumerate(EXTRA_CFG):
    e = person("E%d" % i, bottom=(0.2, 0.2, 0.24), **c)
    e.bake(range(EXTRA_T[i] - 1, F_END + 1), extra_state(i))
    hide_until(e, EXTRA_T[i])

# ---------------------------------------------------------------- luggage tosses
OUT_V = Vector((math.sin(-YAW_OUT), math.cos(YAW_OUT), 0))   # +y-ish outward direction


def throw(key, f0, base, vel, qt, yaw_total=0.6, start_rot=(0, 0, 0), ground=None, mu=0.55,
          bounce=0.22):
    root, half = BAGS[key]
    return props.toss(root, half, f0, (base.x, base.y + 0.1, base.z + 0.45), vel, ground or GROUND,
                      quarter_turns=qt, yaw_total=yaw_total, start_rot=start_rot,
                      visible_from=f0, end_frame=F_END, mu=mu, bounce=bounce)


throw("blue", 270, A0, (0.4, 3.6, 1.6), 2)
throw("roll", 273, A0, (-0.6, 4.4, 1.2), 2, yaw_total=1.2, start_rot=(0, 0, 0.2))
throw("trunk", 286, A0, (1.8, 2.2, 0.8), 0, yaw_total=0.3)
throw("duffel", 277, B0, (0.9, 3.2, 1.4), 2, yaw_total=0.8)
throw("maroon", 283, B0, (2.4, 3.8, 1.8), 4)
throw("redbp", 289, B0, (1.6, 4.2, 2.0), 3)
throw("ybp", 300, B0, (1.8, 4.6, 2.2), 2)


# the sack lands on the fallen P2's back (bonk) and stays there
def ground_with_p2(x, y):
    g = GROUND(x, y)
    if abs(x - P2_REST.x) < 0.4 and P2_REST.y + 0.45 < y < P2_REST.y + 1.4:
        return g + 0.33
    return g


_tf = (SACK_HIT - 303) / 30.0
_zland = GROUND(P2_REST.x, P2_REST.y + 0.9) + 0.33 + BAGS["sack"][1][2]
_vz = (_zland - (A0.z + 0.45) + 0.5 * 9.81 * _tf * _tf) / _tf
throw("sack", 303, A0, ((P2_REST.x - A0.x) / _tf, (P2_REST.y + 0.9 - A0.y - 0.1) / _tf, _vz), 0,
      yaw_total=0.2, ground=ground_with_p2, mu=3.0, bounce=0.04)

# ---------------------------------------------------------------- ticket flutter (S11)
lib.set_coll(lib.coll("FX"))
TICKET = props.ticket()
T_START = Vector((A0.x - 4.8, 5.4, 2.7))
T_END_POS = Vector((A0.x - 4.6, 6.0, GROUND(0, 6.0) + 0.004))
for f in range(292, F_END + 1):
    t = min(1.0, (f - 292) / 30)
    p = T_START.lerp(T_END_POS, t)
    p.z = lerp(T_START.z, T_END_POS.z, t ** 1.15)
    sway = math.sin(f * 0.42) * 0.18 * (1 - t)
    p.x += sway
    TICKET.location = p
    flat = ease((t - 0.75) / 0.25)
    TICKET.rotation_euler = ((1.0 + 0.35 * math.sin(f * 0.42 + 1.0)) * (1 - flat),
                             0.3 * math.cos(f * 0.31) * (1 - flat), math.pi + 0.15 * math.sin(f * 0.2) *
                             (1 - flat))
    TICKET.keyframe_insert("location", frame=f)
    TICKET.keyframe_insert("rotation_euler", frame=f)
lib.visible_only(TICKET, [(292, F_END + 5)], total=(-5, F_END + 10))

# ---------------------------------------------------------------- arrows & question marks (S03)
ARROWS = []
for k, (vi, f_on) in enumerate(((0, 58), (3, 86))):
    ar = props.arrow("ARROW%d" % k)
    ARROWS.append(ar)
    for f in range(f_on - 2, 112):
        cx = coach_center(vi, f)
        t = ease((f - f_on) / 5)
        bob = 0.8 * math.sin((f - f_on) * 0.35)
        ar.location = (cx, 0, RAIL_TOP + 7.0 + (1 - t) * 6 + bob)
        s = 2.4 * (ease_out((f - f_on) / 6) if f >= f_on else 0.001)
        s *= (1 + 0.25 * math.exp(-((f - f_on - 6) / 2.5) ** 2))
        ar.scale = (max(s, 0.001),) * 3
        ar.rotation_euler = (0, 0, 0.0)
        ar.keyframe_insert("location", frame=f)
        ar.keyframe_insert("scale", frame=f)
    lib.visible_only(ar, [(f_on, 108)], total=(-5, F_END + 10))
    for c in ar.children:
        lib.visible_only(c, [(f_on, 108)], total=(-5, F_END + 10))
QM = props.qmark("QMARK")
for f in range(106, 128):
    sc.frame_set(f)
    head = WPEOPLE[3].J["head"].matrix_world.translation
    t = ease_out((f - 108) / 5)
    QM.location = head + Vector((0.25, 0.25, 0.32 + 0.05 * math.sin(f * 0.6)))
    QM.scale = (0.32 * t + 0.001,) * 3
    QM.keyframe_insert("location", frame=f)
    QM.keyframe_insert("scale", frame=f)
lib.visible_only(QM, [(108, 126)], total=(-5, F_END + 10))

# ---------------------------------------------------------------- dust, sparks, debris, birds
lib.set_coll(lib.coll("FX"))
CAMFOLLOW = lib.empty("CAMFOLLOW")       # keyed to the active camera; dust cards face it
NOSE_IMPACT = Vector((LOCO_C_IMPACT + 10.3, 0.4, 1.2))
rnd = random.Random(42)
DC = props.dust_card
# main plume at the impact, billowing up and toward the field side
for k in range(26):
    f0 = FI + rnd.randint(0, 12)
    pos = (NOSE_IMPACT.x + rnd.uniform(-5, 5), rnd.uniform(-3.0, 3.5), rnd.uniform(0.6, 2.2))
    vel = (rnd.uniform(-1, 5), rnd.uniform(-2, 6), rnd.uniform(0.8, 3.0))
    DC("DUST%d" % k, f0, pos, rnd.uniform(0.8, 1.6), rnd.uniform(4.0, 8.0), vel,
       life=rnd.randint(90, 150), dens=rnd.uniform(0.6, 0.95), seed=k, target=CAMFOLLOW)
# ploughed-up dust along the slewing loco and its bogies
for k in range(16):
    f0 = FI + 3 + k
    x = LOCO_C_IMPACT - 9 + k * 1.4
    DC("DUSTB%d" % k, f0, (x, rnd.uniform(0.5, 3.5), 0.7), 0.6, rnd.uniform(2.2, 4.0),
       (rnd.uniform(-0.5, 0.8), rnd.uniform(1, 4), 0.9), life=rnd.randint(80, 120), dens=0.7,
       seed=50 + k, target=CAMFOLLOW)
# the wagon slamming down on its side across the other line
for k in range(12):
    f0 = FI + 14 + rnd.randint(0, 5)
    x = 9 + rnd.uniform(-7, 9)
    DC("DUSTW%d" % k, f0, (x, -5.0 + rnd.uniform(-2, 1), 0.8), 0.8, rnd.uniform(3.0, 5.5),
       (rnd.uniform(-1, 2), rnd.uniform(-4, -0.5), 1.2), life=rnd.randint(110, 180), dens=0.8,
       seed=120 + k, target=CAMFOLLOW)
# under GEN1's jolt
for k in range(6):
    x = coach_center(0, FI + 20) + rnd.uniform(-9, 9)
    DC("DUSTC%d" % k, FI + 8 + k * 3, (x, 2.4, 0.6), 0.5, rnd.uniform(1.6, 2.6),
       (0, 2.0, 0.4), life=80, dens=0.35, seed=80 + k, target=CAMFOLLOW)
# small kicked-up dust where people and bags land
for k, (x, y, f0) in enumerate(((A0.x + 0.5, 3.1, 276), (P2_REST.x, P2_REST.y, 290),
                                 (A0.x - 0.3, 2.9, 300), (P2_REST.x, P2_REST.y, 327))):
    DC("DUSTL%d" % k, f0, (x, y, 0.35), 0.15, 0.8, (0, 0.4, 0.2), life=45, dens=0.55,
       seed=100 + k, target=CAMFOLLOW, rise=0.1)
props.debris("STONE", FI + 1, (NOSE_IMPACT.x - 1.5, 0.8, 0.7), n=70, seed=3, ground_fn=GROUND,
             spread=6.0)


_LM = {}


def loco_pt(f, local):
    if f not in _LM:
        sc.frame_set(f)
        _LM[f] = LOCO["root"].matrix_world.copy()
    return _LM[f] @ Vector(local)


def wheel_emitter(f):
    side = 0.84 if rnd.random() < 0.65 else -0.84
    lx = rnd.uniform(4.3, 8.1) if rnd.random() < 0.7 else rnd.uniform(-8.1, -4.3)
    p = loco_pt(f, (lx, side, 0.05))
    return p, Vector((-1.0, math.copysign(0.6, side), 0.3))


def panto_emitter(f):
    return loco_pt(f, (5.15, rnd.uniform(-0.6, 0.6), 2.38)), Vector((0, 0, -0.3))


def nose_emitter(f):
    return loco_pt(f, (10.0, rnd.uniform(-1.2, 1.2), 0.6)), Vector((0.6, 0.3, 0.6))


props.sparks("SPK_W", wheel_emitter, FI - 1, FI + 34, rate=9, seed=1, ground=0.45)
props.sparks("SPK_P", panto_emitter, FI, FI + 7, rate=14, seed=2, ground=0.45,
             speed=(2.0, 6.0))
props.sparks("SPK_N", nose_emitter, FI, FI + 5, rate=16, seed=3, ground=0.45, speed=(4, 11))
# crows on the low-tension line take off at the bang
for k in range(14):
    x = -24 + k * 3.1 + rnd.uniform(-0.8, 0.8)
    u = (x + 25) / 45.0
    perch = (x, 34 + rnd.choice((-0.7, 0.0, 0.7)), 8.25 - 0.8 * math.sin(math.pi * u) + 0.1)
    hd = Vector((rnd.uniform(-0.6, 0.6), 1.0, 0)).normalized()
    props.bird("CROW%d" % k, perch, FI + 3 + rnd.randint(0, 8), (hd.x, hd.y), seed=k)

# ---------------------------------------------------------------- office + official
lib.set_coll(lib.coll("Office"))
OFF = props.office(OFFICE_POS)
ofx, ofy, ofz = OFFICE_POS
fan = OFF["fan"]
for f in range(0, F_END + 1, 4):
    fan.rotation_euler = (0, 0, f * 0.55)
    fan.keyframe_insert("rotation_euler", frame=f)
lib.set_interp(fan, "LINEAR")
# second chai glass that lives in Babu's hand (S14)
glass_m = bpy.data.materials["chaiglass"]
chai_m = bpy.data.materials["chai"]
HG = lib.empty("BABU_glass")
lib.cyl("BABU_glassm", 0.035, 0.09, (0, 0, 0), glass_m, r2=0.04, parent=HG, verts=20)
lib.cyl("BABU_chaim", 0.032, 0.065, (0, 0, -0.01), chai_m, r2=0.036, parent=HG, verts=20)
HG.parent = BABU.J["handR"]
HG.location = (-0.03, 0.05, -0.02)
for o in [HG] + list(HG.children):
    lib.visible_only(o, [(405, F_END + 5)], total=(-5, F_END + 10))
for o in (OFF["glass"], OFF["chai"]):
    lib.visible_only(o, [(-5, 405)], total=(-5, F_END + 10))

BABU_POS = (ofx, ofy + 1.18, ofz)
SEAT = {"hipL": (1.55, 0.12, 0), "hipR": (1.55, -0.12, 0), "knL": (-1.55, 0, 0),
        "knR": (-1.55, 0, 0)}


def babu_state(f):
    S = BABU.s
    j = dict(SEAT)
    j["spine"] = (0.08, 0, 0)
    j.update(people.arm_ik(BABU, "L", (-0.2, 0.4, 0.21), pole=(1, 0, -0.4)))
    j.update(people.arm_ik(BABU, "R", (0.2, 0.4, 0.21), pole=(1, 0, -0.4)))
    fc = {"mouth": {"smile": 0.5}, "brows": (0.0, -0.1), "lids": 0.35, "look": (0, 0)}
    if 150 <= f < 300:
        # S06: leans back, then taps his temple with a smug smile
        t = ease((f - 164) / 10)
        j["spine"] = (lerp(0.08, -0.04, t), 0, 0.06 * t)
        tap = 0.02 * max(0.0, math.sin((f - 176) * 0.9)) if f >= 176 else 0
        desk = Vector((0.2, 0.4, 0.21))
        temple = Vector((0.17 * S, 0.05, 0.71 * S + tap))
        j.update(people.arm_ik(BABU, "R", tuple(desk.lerp(temple, t)), pole=(1, -0.3, -0.5)))
        j["neck"] = (0.05, 0, 0.12 * math.sin(f * 0.12))
        brow = 0.6 * max(0, math.sin((f - 180) * 0.5)) if f >= 180 else 0
        fc = {"mouth": {"smile": 1.0}, "brows": (brow, -0.2), "lids": 0.45, "look": (0.0, 0.02)}
        if f >= 190:
            fc["mouth"] = {"grin": 0.7, "smile": 0.3}
    if f >= 400:
        # S14: sips chai, lowers it, grins and winks
        t = ease((f - 410) / 10) if f < 432 else 1 - ease((f - 432) / 10)
        desk = Vector((0.18, 0.38, 0.24))
        mouth = Vector((0.03, 0.17, 0.56 * S / 0.988))
        j.update(people.arm_ik(BABU, "R", tuple(desk.lerp(mouth, t)), pole=(1, 0, -0.6)))
        j["neck"] = (-0.12 * t, 0, 0)
        fc = {"mouth": {"O": 0.4 * t, "smile": 0.5 * (1 - t)}, "brows": (0.2, -0.1),
              "lids": 0.35 + 0.55 * t, "look": (0, 0.1)}
        if f >= 444:
            u = ease((f - 444) / 6)
            fc = {"mouth": {"grin": u, "smile": 1 - u}, "brows": (0.5 * u, -0.3), "lids": 0.35,
                  "look": (0.0, 0.03)}
            j["neck"] = (0.06 * u, 0, 0.1 * u)
            j["spine"] = (-0.05 * u, 0, 0.06 * u)
    return dict(loc=BABU_POS, yaw=math.pi, j=j, hips_z=0.6 - 0.93 * BABU.s, face=fc)


BABU.bake(ALL_FRAMES, babu_state)
# wink: close only his left eye lid (character's left = lids[1])
for f in (455, 456, 470, 471):
    pass
lidL = BABU.lids[1]
for f, v in ((455, 0.35), (458, 1.0), (468, 1.0), (471, 0.35)):
    lidL.rotation_euler = (math.radians(75 - 170 * v), 0, 0)
    lidL.keyframe_insert("rotation_euler", frame=f)

# ---------------------------------------------------------------- cameras
lib.set_coll(lib.coll("Cameras"))
SHOTS = []
SHOT_FNS = []


def shake(f, f0, amp, decay=12.0, seed=1):
    if f < f0:
        return Vector((0, 0, 0)), 0.0
    a = amp * math.exp(-(f - f0) / decay)
    return (Vector((smoothnoise(seed, f * 0.9), smoothnoise(seed + 1, f * 0.9),
                    smoothnoise(seed + 2, f * 0.9))) * a, smoothnoise(seed + 3, f * 0.9) * a * 0.05)


def handheld(f, amp=0.02, seed=9):
    return Vector((smoothnoise(seed, f * 0.12), smoothnoise(seed + 1, f * 0.1),
                   smoothnoise(seed + 2, f * 0.11))) * amp


def shot(name, a, b, fn, lens=30, fstop=None, focus=None):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 24.0
    cam.clip_start = 0.05
    cam.clip_end = 6000
    co = bpy.data.objects.new(name, cam)
    lib.link(co)
    if fstop:
        cam.dof.use_dof = True
        cam.dof.aperture_fstop = fstop
    for f in range(a - 1, b + 1):
        st = fn(f)
        loc, tgt = Vector(st[0]), Vector(st[1])
        roll = st[2] if len(st) > 2 else 0.0
        co.location = loc
        co.rotation_euler = lib.look_at_rot(loc, tgt, roll)
        co.keyframe_insert("location", frame=f)
        co.keyframe_insert("rotation_euler", frame=f)
        if fstop:
            cam.dof.focus_distance = (tgt - loc).length if focus is None else focus(f, loc)
            cam.dof.keyframe_insert("focus_distance", frame=f)
        if len(st) > 3:
            cam.lens = st[3]
            cam.keyframe_insert("lens", frame=f)
    m = sc.timeline_markers.new(name, frame=a)
    m.camera = co
    SHOTS.append((name, a, b))
    SHOT_FNS.append((name, a, b, fn))
    return co


lc = loco_center
g1 = lambda f: coach_center(0, f)  # noqa: E731


def s01(f):
    c = lc(f)
    loc = Vector((-79.0 + 0.12 * f, 4.6, 0.75)) + handheld(f, 0.03)
    tgt = Vector((c + 8.5, 0.3, 2.6))
    return loc, tgt, 0.03


def s02(f):
    c = g1(f)
    loc = Vector((c + 15.5 - 0.06 * (f - 30), 6.8, 2.1)) + handheld(f, 0.025)
    tgt = Vector((c + 6.5, 0.0, 2.3))
    return loc, tgt


def s03(f):
    c = lc(f)
    rear = coach_center(3, f) - 11
    loc = Vector((rear - 22 + 0.3 * (f - 60), 22, 30 + 0.05 * (f - 60)))
    tgt = Vector((c - 58, 0, 0))
    return loc, tgt, 0.0, 24


def s04(f):
    c = g1(f)
    loc = Vector((c + 0.3, 4.6, 3.05)) + handheld(f, 0.01)
    tgt = Vector((c + 0.05, 0.9, 2.95))
    return loc, tgt


def s05(f):
    c = lc(f)
    t = ease((f - 126) / 30)
    loc = Vector((c + lerp(24, 15, t), lerp(7, 15, t), lerp(1.0, 10, t)))
    tgt = Vector((c + 7, 0, lerp(2.6, 2.0, t)))
    return loc, tgt, lerp(0.06, -0.03, t)


def office_cam(f, a, push, start_d, end_d, h=1.35, side=0.25):
    t = ease((f - a) / push)
    d = lerp(start_d, end_d, t)
    loc = Vector((ofx + side * (1 - t), ofy + 1.2 - d, ofz + h)) + handheld(f, 0.006, seed=21)
    tgt = Vector((ofx, ofy + 1.2, ofz + 1.42))
    return loc, tgt


def s06(f):
    return office_cam(f, 156, 48, 3.4, 2.6, h=1.3)


def s07(f):
    loc = Vector((13.0, 8.0, 1.0)) + handheld(f, 0.02)
    tgt = Vector((-14 + 0.3 * (f - 204), 0.3, 2.6))
    return loc, tgt, 0.0


def s08(f):
    # drone: high and behind the train, diving toward the impact as it happens
    t = ease((f - 220) / 26)
    sh, r = shake(f, FI, 0.25, decay=9, seed=4)
    loc = Vector((lerp(-46, -20, t), lerp(34, 24, t), lerp(42, 17, t))) + sh + handheld(f, 0.05, 61)
    tgt = Vector((lerp(-2, 6, t), lerp(-1, 1, t), 0.5))
    return loc, tgt, r * 0.5 + lerp(0.08, 0.0, t)


def s09(f):
    # drone orbit: swings round the front of the wreck, revealing loco, wagon and coaches
    t = ease((f - 246) / 18)
    ang = math.radians(lerp(30, 64, t))
    cen = Vector((2.0, 1.0, 0.0))
    rad = lerp(30, 24, t)
    loc = cen + Vector((rad * math.cos(ang), rad * math.sin(ang), lerp(15, 9, t)))
    loc += handheld(f, 0.04, 71)
    tgt = Vector((lerp(0, -6, t), lerp(0, 1.5, t), 1.2))
    return loc, tgt, lerp(-0.06, 0.0, t)


def s10(f):
    t = (f - 264) / 36
    loc = Vector((A0.x + 6.0 - 0.6 * t, 10.0 - 0.8 * t, 2.0)) + handheld(f, 0.04, seed=31)
    tgt = Vector((A0.x + 0.6, 3.2, 1.35))
    return loc, tgt


def s11(f):
    tp = TICKET_POS[f]
    loc = Vector((tp.x - 0.15, tp.y + 0.55, max(0.32, tp.z + 0.1))) + handheld(f, 0.004, 33)
    return loc, tp


TICKET_POS = {}
for f in range(290, 330):
    sc.frame_set(f)
    TICKET_POS[f] = TICKET.matrix_world.translation.copy()


def s12(f):
    t = (f - 324) / 36
    loc = Vector((A0.x + lerp(2.4, 3.6, t), 12.8, 1.5)) + handheld(f, 0.03, 41)
    tgt = Vector((A0.x + lerp(1.2, 2.0, t), 4.6, 0.95))
    return loc, tgt


P5_HEAD = {}
for f in range(358, 412):
    sc.frame_set(f)
    P5_HEAD[f] = P5.J["head"].matrix_world.translation.copy()


def s13(f):
    h = P5_HEAD[min(max(f, 358), 411)]
    t = ease((f - 360) / 50)
    loc = Vector((h.x + 0.5, h.y + lerp(2.6, 2.0, t), h.z - 0.12)) + handheld(f, 0.006, 51)
    tgt = Vector((h.x - 0.05, h.y, h.z - 0.2))
    return loc, tgt


def s14(f):
    return office_cam(f, 410, 60, 2.2, 1.45, h=1.42, side=-0.18)


shot("S01_hero", 0, 30, s01, lens=24)
shot("S02_general", 30, 60, s02, lens=30)
shot("S03_aerial", 60, 108, s03, lens=26)
shot("S04_window", 108, 126, s04, lens=32, fstop=2.8)
shot("S05_swoop", 126, 156, s05, lens=22)
shot("S06_office", 156, 204, s06, lens=32, fstop=2.8)
shot("S07_approach", 204, 220, s07, lens=30)
shot("S08_drone_dive", 220, 246, s08, lens=26)
shot("S09_drone_orbit", 246, 264, s09, lens=22)
shot("S10_chaos", 264, 300, s10, lens=22)
shot("S11_ticket", 300, 324, s11, lens=50, fstop=1.8)
shot("S12_sasta", 324, 360, s12, lens=28, fstop=5.6)
shot("S13_wrongcase", 360, 410, s13, lens=55, fstop=2.2)
shot("S14_babu", 410, 482, s14, lens=42, fstop=2.8)

for f in range(-2, F_END + 3):
    cur = SHOT_FNS[0][3]
    for (nm, a_, b_, fn_) in SHOT_FNS:
        if a_ <= f:
            cur = fn_
    CAMFOLLOW.location = Vector(cur(max(-1, min(f, F_END)))[0])
    CAMFOLLOW.keyframe_insert("location", frame=f)
lib.set_interp(CAMFOLLOW, "CONSTANT")

# ---------------------------------------------------------------- render settings
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 12
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 64
sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 4.0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.4
sc.render.resolution_x = 720
sc.render.resolution_y = 1280
sc.render.resolution_percentage = 100
sc.render.use_persistent_data = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.25
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT))
print("SAVED", OUT, "shots:", SHOTS)
