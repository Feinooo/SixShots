"""
SIX SHOTS — Sheriff « RGX HYPERCORE PRIME » : Rig mécanique, 5 animations 60 FPS (Idle, Equip, Fire,
Reload, Inspect), planche d'animations 2x2 et rendus des 4 variantes Chromas (ROUGE, BLEU, OR, VIOLET).

Lancer (headless) :
  blender --background --factory-startup --python build_rgx_anims_chromas.py -- <dossier_rgx>
Charge <dossier_rgx>/Sheriff_RGX.blend (généré par build_sheriff_rgx.py) et produit :
  - Sheriff_RGX_Rigged.blend (armature Sheriff_RGX_Rig + 5 actions 60 i/s)
  - Sheriff_RGX_Anim.fbx + animations/Idle.fbx, Equip.fbx, Fire.fbx, Reload.fbx, Inspect.fbx
  - rendus/rgx_planche_anims.png (planche 2x2 : Equip / Fire / Reload / Inspect)
  - rendus/rgx_chroma_ROUGE.png, rgx_chroma_BLEU.png, rgx_chroma_OR.png, rgx_chroma_VIOLET.png
"""

import bpy
import math
import os
import sys
import time
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = args[0] if args else r"C:\Users\User\Documents\SixShots\blender\rgx"
REN_DIR = os.path.join(SORTIE, "rendus")
ANIM_DIR = os.path.join(SORTIE, "animations")
BLEND_SRC = os.path.join(SORTIE, "Sheriff_RGX.blend")
for d in (SORTIE, REN_DIR, ANIM_DIR):
    os.makedirs(d, exist_ok=True)

FPS = 60
SAMPLES = int(os.environ.get("SAMPLES", "72"))

CHROMAS = {
    "ROUGE":  (1.000, 0.012, 0.038),   # #FF2442 — Crimson
    "BLEU":   (0.012, 0.280, 1.000),   # #1E90FF — Cobalt
    "OR":     (1.000, 0.560, 0.010),   # #FFD026 — Solar Gold
    "VIOLET": (0.480, 0.030, 1.000),   # #B833FF — Plasma Violet
}

bpy.ops.wm.open_mainfile(filepath=BLEND_SRC)
scene = bpy.context.scene
scene.render.fps = FPS

# =================================================================== COTES PIVOTS (identiques à build_sheriff_rgx.py)
PRISE = Vector((0.0, 0.028, -0.014))
YC, ZC = -0.0185, 0.0465
CENTRE = Vector((0.0, YC, ZC))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_CRANE = Vector((0.0, -0.050, 0.018))
PIVOT_AILE_G = Vector((0.0178, YC, 0.0775))
PIVOT_AILE_D = Vector((-0.0178, YC, 0.0775))
PIVOT_SHROUD_H = Vector((0.0, -0.065, 0.076))
PIVOT_SHROUD_B = Vector((0.0, -0.065, 0.032))

# =================================================================== 1) ARMATURE MÉCANIQUE RIGIDE
arm_data = bpy.data.armatures.new("Sheriff_RGX_Rig")
ARM = bpy.data.objects.new("Sheriff_RGX_Rig", arm_data)
scene.collection.objects.link(ARM)
arm_data.display_type = "STICK"
ARM.show_in_front = True

bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = ARM
ARM.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")

OS_DEF = {
    "Root":             (PRISE, PRISE + Vector((0, -0.04, 0)), None),
    "Handle_Bone":      (PRISE, PRISE + Vector((0, -0.03, 0)), "Root"),
    "Barillet_Bone":    (CENTRE, CENTRE + Vector((0, -0.025, 0)), "Handle_Bone"),
    "Aile_Gauche_Bone": (PIVOT_AILE_G, PIVOT_AILE_G + Vector((0, -0.02, 0)), "Handle_Bone"),
    "Aile_Droite_Bone": (PIVOT_AILE_D, PIVOT_AILE_D + Vector((0, -0.02, 0)), "Handle_Bone"),
    "Shroud_Haut_Bone": (PIVOT_SHROUD_H, PIVOT_SHROUD_H + Vector((0, -0.03, 0)), "Handle_Bone"),
    "Shroud_Bas_Bone":  (PIVOT_SHROUD_B, PIVOT_SHROUD_B + Vector((0, -0.03, 0)), "Handle_Bone"),
    "Hammer_Bone":      (AXE_CHIEN, AXE_CHIEN + Vector((0.015, 0, 0)), "Handle_Bone"),
    "Trigger_Bone":     (AXE_DETENTE, AXE_DETENTE + Vector((0.012, 0, 0)), "Handle_Bone"),
    "Crane_Bone":       (AXE_CRANE, AXE_CRANE + Vector((0, -0.02, 0)), "Handle_Bone"),
}

for nom, (h, t, p) in OS_DEF.items():
    eb = arm_data.edit_bones.new(nom)
    eb.head, eb.tail, eb.roll = h, t, 0.0
    eb.use_deform = (nom != "Root")
    if p:
        eb.parent = arm_data.edit_bones[p]

bpy.ops.object.mode_set(mode="OBJECT")

OS_DE = {
    "Handle_Frame": "Handle_Bone",
    "Interne_Mecanique": "Handle_Bone",
    "Verre_Coque": "Handle_Bone",
    "Neon_Lueurs": "Handle_Bone",
    "Barillet_Cylinder": "Barillet_Bone",
    "Barillet_Cartouches": "Barillet_Bone",
    "Barillet_Neon_Core": "Barillet_Bone",
    "Aile_Gauche": "Aile_Gauche_Bone",
    "Aile_Gauche_Verre": "Aile_Gauche_Bone",
    "Aile_Gauche_Neon": "Aile_Gauche_Bone",
    "Aile_Droite": "Aile_Droite_Bone",
    "Aile_Droite_Verre": "Aile_Droite_Bone",
    "Aile_Droite_Neon": "Aile_Droite_Bone",
    "Shroud_Haut": "Shroud_Haut_Bone",
    "Shroud_Haut_Verre": "Shroud_Haut_Bone",
    "Shroud_Haut_Neon": "Shroud_Haut_Bone",
    "Shroud_Bas": "Shroud_Bas_Bone",
    "Shroud_Bas_Verre": "Shroud_Bas_Bone",
    "Shroud_Bas_Neon": "Shroud_Bas_Bone",
    "Chien_Hammer": "Hammer_Bone",
    "Chien_Neon": "Hammer_Bone",
    "Trigger": "Trigger_Bone",
    "Crane": "Crane_Bone",
}

MESHES_RIG = []
for o in list(bpy.data.objects):
    if o.type == "MESH":
        os_nom = OS_DE.get(o.name, "Handle_Bone")
        # Bake world offset into mesh data so Armature deform has clean zero local transform
        mw = o.matrix_world.copy()
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
        vg = o.vertex_groups.new(name=os_nom)
        vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
        m = o.modifiers.new("Armature", "ARMATURE")
        m.object = ARM
        o.parent = ARM
        MESHES_RIG.append(o)
    elif o.name == "MuzzlePoint":
        mw = o.matrix_world.copy()
        o.parent = ARM
        o.parent_type = "BONE"
        o.parent_bone = "Handle_Bone"
        bpy.context.view_layer.update()
        o.matrix_world = mw

# =================================================================== 2) 5 ANIMATIONS SIGNATURE RGX (60 FPS)
def seg(f, a, b):
    return 0.0 if f <= a else 1.0 if f >= b else (f - a) / (b - a)
def e_out3(t): return 1.0 - (1.0 - t) ** 3
def e_in2(t): return t * t
def e_io3(t): return 4 * t ** 3 if t < 0.5 else 1.0 - (-2 * t + 2) ** 3 / 2.0
def e_outback(t, s=1.7): return 1.0 + (s + 1.0) * (t - 1.0) ** 3 + s * (t - 1.0) ** 2
def e_outexpo(t): return 1.0 if t >= 1.0 else 1.0 - 2.0 ** (-10.0 * t)
def mix(a, b, t): return a + (b - a) * t
def T(v): return Matrix.Translation(v)
def autour(p, M): return T(p) @ M @ T(-p)
def rot(deg, ax): return Matrix.Rotation(math.radians(deg), 4, ax)

def m_arme(dx=0, dy=0, dz=0, lever=0, lacet=0, roulis=0):
    return T((dx, dy, dz)) @ autour(PRISE, rot(lacet, "Z") @ rot(-lever, "X") @ rot(roulis, "Y"))

def m_aile(gauche, deg):
    p = PIVOT_AILE_G if gauche else PIVOT_AILE_D
    return autour(p, rot(-deg if gauche else deg, "Y"))

def m_shroud_h(dz=0, dy=0, pitch=0):
    return T((0, dy, dz)) @ autour(PIVOT_SHROUD_H, rot(-pitch, "X"))

def m_shroud_b(dz=0, dy=0, pitch=0):
    return T((0, dy, dz)) @ autour(PIVOT_SHROUD_B, rot(pitch, "X"))

def m_barillet(dx=0, dz=0, tour=0, ech=1.0):
    return T((dx, 0, dz)) @ autour(CENTRE, rot(tour, "Y") @ Matrix.Diagonal((ech, ech, ech, 1.0)))

def m_chien(deg):
    return autour(AXE_CHIEN, rot(-deg, "X"))

def m_detente(deg):
    return autour(AXE_DETENTE, rot(deg, "X"))

def pose_neutre():
    return {k: Matrix() for k in OS_DEF if k != "Handle_Bone"}

def a_idle(f):
    p = pose_neutre()
    s = math.sin(2.0 * math.pi * f / 120.0)
    p["Barillet_Bone"] = m_barillet(tour=120.0 * f / 120.0)
    p["Shroud_Haut_Bone"] = m_shroud_h(dz=0.0005 * (0.5 + 0.5 * s))
    p["Aile_Gauche_Bone"] = m_aile(True, 1.2 * (0.5 + 0.5 * s))
    p["Aile_Droite_Bone"] = m_aile(False, 1.2 * (0.5 + 0.5 * s))
    return p

def a_equip(f):
    p = pose_neutre()
    t = e_outback(seg(f, 0, 18), 1.3)
    p["Root"] = m_arme(dy=mix(0.032, 0, t), dz=mix(-0.115, 0, t), lever=mix(-42, 0, t), roulis=mix(-30, 0, t))
    w = 28.0 * e_out3(seg(f, 4, 12)) * (1.0 - e_in2(seg(f, 14, 19)))
    w += 2.5 * math.sin(math.pi * seg(f, 19, 23))
    p["Aile_Gauche_Bone"], p["Aile_Droite_Bone"] = m_aile(True, w), m_aile(False, w)
    sh = e_out3(seg(f, 5, 13)) * (1.0 - e_in2(seg(f, 14, 19)))
    p["Shroud_Haut_Bone"] = m_shroud_h(dz=0.0042 * sh, pitch=2.5 * sh)
    p["Shroud_Bas_Bone"] = m_shroud_b(dz=-0.0028 * sh, pitch=2.0 * sh)
    p["Barillet_Bone"] = m_barillet(tour=120.0 * e_out3(seg(f, 6, 20)))
    p["Hammer_Bone"] = m_chien(24.0 * seg(f, 13, 18) * (1.0 - e_out3(seg(f, 19, 24))))
    return p

def a_fire(f):
    p = pose_neutre()
    k = e_outexpo(seg(f, 0, 2)) * (1.0 - e_out3(seg(f, 2, 15)))
    p["Root"] = m_arme(dy=0.025 * k, dz=0.007 * k, lever=18.0 * k, roulis=-3.5 * k)
    p["Hammer_Bone"] = m_chien(30.0 * seg(f, 0, 0.7) * (1.0 - seg(f, 0.7, 2.0)))
    p["Trigger_Bone"] = m_detente(22.0 * seg(f, 0, 1.2) * (1.0 - e_out3(seg(f, 3, 10))))
    # Ventilation cinétique des lames railgun & vibration des ailes gullwing au tir !
    p["Shroud_Haut_Bone"] = m_shroud_h(dz=0.0048 * k, dy=0.0030 * k, pitch=3.0 * k)
    p["Shroud_Bas_Bone"] = m_shroud_b(dz=-0.0028 * k, pitch=2.0 * k)
    vib = [0, 5, 16, 8, 11, 4, 6, 2, 3, 0.5, 1.0, 0, 0, 0, 0, 0, 0]
    i0 = min(int(f), 15)
    w = vib[i0] + (vib[i0 + 1] - vib[i0]) * (f - int(f))
    p["Aile_Gauche_Bone"], p["Aile_Droite_Bone"] = m_aile(True, w), m_aile(False, w)
    p["Barillet_Bone"] = m_barillet(tour=60.0 * e_out3(seg(f, 1, 9)))
    return p

def a_reload(f):
    p = pose_neutre()
    t = e_io3(seg(f, 0, 12)) * (1.0 - e_outback(seg(f, 66, 79), 1.2))
    p["Root"] = m_arme(dz=0.012 * t, lever=14.0 * t, lacet=14.0 * t, roulis=32.0 * t)
    w = 72.0 * e_outback(seg(f, 6, 17), 1.3) * (1.0 - e_in2(seg(f, 56, 61)))
    w += 4.0 * math.sin(math.pi * seg(f, 61, 66))
    p["Aile_Gauche_Bone"], p["Aile_Droite_Bone"] = m_aile(True, w), m_aile(False, w)
    sh = e_out3(seg(f, 6, 16)) * (1.0 - e_in2(seg(f, 57, 62)))
    p["Shroud_Haut_Bone"] = m_shroud_h(dz=0.0052 * sh, pitch=3.2 * sh)
    p["Shroud_Bas_Bone"] = m_shroud_b(dz=-0.0038 * sh, pitch=2.4 * sh)
    # Éjection latérale du cœur turbine puis verrouillage magnétique haute vitesse
    if f < 30:
        so = e_in2(seg(f, 16, 29))
        p["Barillet_Bone"] = m_barillet(dx=0.056 * so, tour=240.0 * so, ech=1.0 - e_in2(seg(f, 24, 30)) * 0.995)
    elif f < 36:
        p["Barillet_Bone"] = m_barillet(dx=0.048, dz=-0.036, ech=0.005)
    else:
        monte = e_out3(seg(f, 36, 46))
        rentre = e_io3(seg(f, 44, 53))
        saut = math.sin(math.pi * seg(f, 53, 58))
        p["Barillet_Bone"] = m_barillet(
            dx=0.048 * (1.0 - rentre) - 0.0015 * saut,
            dz=mix(-0.036, 0.0, monte) + 0.0020 * saut,
            tour=mix(-360.0, 0.0, e_out3(seg(f, 36, 58))),
            ech=max(0.005, e_out3(seg(f, 36, 42))) * (1.0 + 0.05 * saut),
        )
    return p

def a_inspect(f):
    p = pose_neutre()
    t = e_io3(seg(f, 0, 24)) * (1.0 - e_io3(seg(f, 112, 139)))
    flotte = 0.0025 * math.sin(2.0 * math.pi * seg(f, 24, 112)) * t
    p["Root"] = m_arme(dx=-0.010 * t, dz=0.015 * t + flotte, lever=10.0 * t, lacet=34.0 * t, roulis=26.0 * t)
    # Déploiement complet mode Overclock : ailes 48°, lames +6 mm / -4.5 mm, turbine 1080° (3 tours rapides !)
    ov = e_outback(seg(f, 18, 32), 1.4) * (1.0 - e_in2(seg(f, 102, 109)))
    ov_snap = math.sin(math.pi * seg(f, 109, 114))
    p["Aile_Gauche_Bone"] = m_aile(True, 48.0 * ov + 3.0 * ov_snap)
    p["Aile_Droite_Bone"] = m_aile(False, 48.0 * ov + 3.0 * ov_snap)
    p["Shroud_Haut_Bone"] = m_shroud_h(dz=0.0060 * ov, pitch=3.5 * ov)
    p["Shroud_Bas_Bone"] = m_shroud_b(dz=-0.0045 * ov, pitch=2.8 * ov)
    p["Barillet_Bone"] = m_barillet(tour=1080.0 * e_io3(seg(f, 22, 108)))
    p["Hammer_Bone"] = m_chien(28.0 * e_out3(seg(f, 34, 46)) * (1.0 - e_in2(seg(f, 104, 110))))
    return p

ANIMS = [
    ("Idle",    120, a_idle,    True),
    ("Equip",    26, a_equip,   False),
    ("Fire",     16, a_fire,    False),
    ("Reload",   80, a_reload,  False),
    ("Inspect", 140, a_inspect, False),
]

def poser(pose):
    pbs = ARM.pose.bones
    arm_pose = {}
    ordre = ["Root", "Handle_Bone", "Barillet_Bone", "Aile_Gauche_Bone", "Aile_Droite_Bone",
             "Shroud_Haut_Bone", "Shroud_Bas_Bone", "Hammer_Bone", "Trigger_Bone", "Crane_Bone"]
    for nom in ordre:
        b = arm_data.bones[nom]
        D_root = pose["Root"]
        M = (D_root @ b.matrix_local) if nom in ("Root", "Handle_Bone") else (D_root @ pose[nom] @ b.matrix_local)
        arm_pose[nom] = M
        if b.parent is None:
            basis = b.matrix_local.inverted() @ M
        else:
            rel = b.parent.matrix_local.inverted() @ b.matrix_local
            basis = rel.inverted() @ arm_pose[b.parent.name].inverted() @ M
        loc, q, sc = basis.decompose()
        pb = pbs[nom]
        pb.rotation_mode = "QUATERNION"
        prev = pb.get("_q")
        if prev is not None and Quaternion(prev).dot(q) < 0:
            q.negate()
        pb["_q"] = list(q)
        pb.location, pb.rotation_quaternion, pb.scale = loc, q, sc

prefs = bpy.context.preferences.edit
ancien_interp = prefs.keyframe_new_interpolation_type
prefs.keyframe_new_interpolation_type = "LINEAR"
ARM.animation_data_create()
ACTIONS = {}
try:
    for nom, n, fn, boucle in ANIMS:
        for pb in ARM.pose.bones:
            if "_q" in pb:
                del pb["_q"]
        act = bpy.data.actions.new("RGX_" + nom)
        act.use_fake_user = True
        ARM.animation_data.action = act
        dernier = n if boucle else n - 1
        for f in range(0, dernier + 1):
            poser(fn(float(f)))
            for pb in ARM.pose.bones:
                for chemin in ("location", "rotation_quaternion", "scale"):
                    pb.keyframe_insert(data_path=chemin, frame=f, group=pb.name)
        act.frame_range = (0, dernier)
        ACTIONS[nom] = act
        tr = ARM.animation_data.nla_tracks.new()
        tr.name = nom
        try:
            tr.strips.new(nom, 0, act)
        except Exception:
            pass
        tr.mute = True
        ARM.animation_data.action = None
        print("  animation RGX_%-8s %4d images" % (nom, dernier + 1))
finally:
    prefs.keyframe_new_interpolation_type = ancien_interp
for pb in ARM.pose.bones:
    if "_q" in pb:
        del pb["_q"]

def activer(nom):
    ad = ARM.animation_data
    ad.action = ACTIONS[nom]
    try:
        if ad.action_slot is None and ACTIONS[nom].slots:
            ad.action_slot = ACTIONS[nom].slots[0]
    except AttributeError:
        pass
    a, b = ACTIONS[nom].frame_range
    scene.frame_start, scene.frame_end = int(a), int(b)

# =================================================================== 3) EXPORT FBX ANIMÉS
commun = dict(apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
              add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", path_mode="STRIP")
bpy.ops.object.select_all(action="DESELECT")
for o in [ARM] + MESHES_RIG + [o for o in bpy.data.objects if o.name == "MuzzlePoint"]:
    o.select_set(True)
ARM.animation_data.action = None
for pb in ARM.pose.bones:
    pb.matrix_basis = Matrix()
fbx_rig = os.path.join(SORTIE, "Sheriff_RGX_Anim.fbx")
bpy.ops.export_scene.fbx(filepath=fbx_rig, use_selection=True, object_types={"ARMATURE", "MESH", "EMPTY"},
                         use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True, bake_anim=False, **commun)
for nom in ACTIONS:
    activer(nom)
    bpy.ops.object.select_all(action="DESELECT")
    ARM.select_set(True)
    f_out = os.path.join(ANIM_DIR, nom + ".fbx")
    bpy.ops.export_scene.fbx(filepath=f_out, use_selection=True, object_types={"ARMATURE"}, bake_anim=True,
                             bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                             bake_anim_force_startend_keying=True, bake_anim_step=1.0,
                             bake_anim_simplify_factor=0.0, **commun)
print("  FBX animés exportés dans :", ANIM_DIR)

# =================================================================== 4) STUDIO CYCLES OPTIX : PLANCHE ANIMS 2x2 + 4 CHROMAS
scene.render.engine = "CYCLES"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
scene.cycles.max_bounces = 8
scene.cycles.transmission_bounces = 8
scene.cycles.transparent_max_bounces = 8
try:
    cp = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            cp.compute_device_type = backend
            cp.get_devices()
            if any(d.type != "CPU" for d in cp.devices):
                for d in cp.devices:
                    d.use = (d.type != "CPU")
                scene.cycles.device = "GPU"
                break
        except Exception:
            continue
except Exception:
    pass

try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

w = bpy.data.worlds.new("Studio_Anims")
scene.world = w
if not w.node_tree:
    try:
        w.use_nodes = True
    except Exception:
        pass
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.020, 0.024, 0.034, 1.0)
bg.inputs[1].default_value = 0.80

studio_objs = []
for nom, pos, e, t, c in (
    ("Key",  (0.46, -0.08, 0.38), 15.5, 0.42, (0.98, 0.99, 1.00)),
    ("Rim",  (-0.44, -0.38, 0.24), 14.0, 0.46, (0.74, 0.88, 1.00)),
    ("Top",  (0.00, -0.10, 0.56), 11.0, 0.95, (0.95, 0.98, 1.00)),
    ("Fill", (-0.50, 0.08, 0.16),  8.0, 0.55, (0.85, 0.92, 1.00)),
):
    d = bpy.data.lights.new(nom, "AREA")
    d.energy, d.size, d.color = e, t, c
    o = bpy.data.objects.new(nom, d)
    scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector((0.0, -0.09, 0.03)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    studio_objs.append(o)

try:
    tree = bpy.data.node_groups.new("RGX_Bloom2", "CompositorNodeTree")
    scene.compositing_node_group = tree
    rl = tree.nodes.new("CompositorNodeRLayers")
    gl = tree.nodes.new("CompositorNodeGlare")
    for inp in gl.inputs:
        if inp.name == "Type": inp.default_value = "Bloom"
        elif inp.name in ("Strength", "Intensity"): inp.default_value = 0.36
        elif inp.name == "Threshold": inp.default_value = 1.8
    out = tree.nodes.new("NodeGroupOutput")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
    tree.links.new(gl.outputs["Image"], out.inputs[0])
except Exception:
    pass

def make_cam(nom, pos, cible, lens=54):
    c = bpy.data.cameras.new(nom)
    c.clip_start = 0.002
    c.lens = lens
    o = bpy.data.objects.new(nom, c)
    scene.collection.objects.link(o)
    o.matrix_world = Matrix.Translation(pos) @ (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    studio_objs.append(o)
    return o

# ---- A) Planche 2x2 des 4 moments clés d'animations (caméra accrochée à Handle_Bone !)
ARM.animation_data.action = None
for pb in ARM.pose.bones:
    pb.matrix_basis = Matrix()
bpy.context.view_layer.update()
cam_anim = make_cam("Cam_Anim", (0.28, -0.43, 0.14), (0.0, -0.088, 0.025), lens=54)
mw0 = cam_anim.matrix_world.copy()
cam_anim.parent = ARM
cam_anim.parent_type = "BONE"
cam_anim.parent_bone = "Handle_Bone"
bpy.context.view_layer.update()
cam_anim.matrix_world = mw0

W, H = 640, 360
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.camera = cam_anim
tuiles = []
for nom, f in (("Equip", 11), ("Fire", 2), ("Reload", 24), ("Inspect", 65)):
    activer(nom)
    scene.frame_set(f)
    fp = os.path.join(REN_DIR, f"_tmp_{nom}.png")
    scene.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    tuiles.append(fp)

planche = np.zeros((H * 2, W * 2, 4), dtype=np.float32)
for i, fp in enumerate(tuiles):
    im = bpy.data.images.load(fp)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    lig, col = divmod(i, 2)
    y0 = (1 - lig) * H
    planche[y0:y0 + H, col * W:(col + 1) * W] = px
    bpy.data.images.remove(im)
    os.remove(fp)
img_out = bpy.data.images.new("planche_rgx", W * 2, H * 2, alpha=True)
img_out.pixels = planche.ravel()
p_path = os.path.join(REN_DIR, "rgx_planche_anims.png")
img_out.filepath_raw = p_path
img_out.file_format = "PNG"
img_out.save()
print("  planche animations :", p_path)

# ---- B) Rendus Hero des 4 variantes Chromas (ROUGE, BLEU, OR, VIOLET) en pose 3/4 avant déployée !
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
activer("Inspect")
scene.frame_set(55)
scene.camera = cam_anim

def set_chroma(rgb):
    for m in bpy.data.materials:
        if "Neon" in m.name and m.node_tree:
            for nd in m.node_tree.nodes:
                if nd.type == "EMISSION":
                    nd.inputs["Color"].default_value = (*rgb, 1.0)
            m.diffuse_color = (*rgb, 1.0)

for nom_c, rgb in CHROMAS.items():
    set_chroma(rgb)
    fp = os.path.join(REN_DIR, f"rgx_chroma_{nom_c}.png")
    scene.render.filepath = fp
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("  chroma %-8s -> %s (%.1f s)" % (nom_c, fp, time.time() - t0))

# Remise au vert cyber signature + Idle actif pour sauvegarde du .blend riggé
set_chroma((0.008, 1.000, 0.135))
for o in studio_objs:
    bpy.data.objects.remove(o, do_unlink=True)
activer("Idle")
scene.frame_set(0)
blend_rig = os.path.join(SORTIE, "Sheriff_RGX_Rigged.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_rig)
print("  Sauvegardé :", blend_rig)
