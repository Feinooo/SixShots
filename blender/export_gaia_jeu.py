"""
Version « jeu » du Sheriff Gaia : mêmes meshes que sheriff_gaia.blend, sans armature, renommés pour le serveur
(Barillet* tourne autour de Marqueur_Centre, *Chien* bascule autour de Marqueur_AxeChien, Neon* = matériau Neon).
blender -b <dossier>/sheriff_gaia.blend -P export_gaia_jeu.py -- <fichier.fbx>
"""
import bpy, sys
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FBX = args[0] if args else r"C:\Users\User\Documents\SixShots\blender\gaia\Sheriff_Gaia_Jeu.fbx"
NOMS = {"Hammer": "Chien_Hammer", "Neon_HammerTip": "Chien_Neon_HammerTip",
        "Neon_CrystalCore": "Barillet_Neon_CrystalCore", "Neon_CrystalShards": "Barillet_Neon_CrystalShards"}
arm = bpy.data.objects["Sheriff_Gaia_Rig"]
if arm.animation_data:
    arm.animation_data.action = None
    for t in arm.animation_data.nla_tracks:
        t.mute = True
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
garder = []
for o in list(bpy.data.objects):
    if o.type != "MESH":
        continue
    mw = o.matrix_world.copy()
    for m in list(o.modifiers):
        if m.type == "ARMATURE":
            o.modifiers.remove(m)
    o.parent = None
    o.matrix_world = mw
    o.vertex_groups.clear()
    o.name = NOMS.get(o.name, o.name)
    garder.append(o)
bpy.ops.object.select_all(action="DESELECT")
for o in garder:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
                         mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                         apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
print("EXPORT JEU :", FBX, sorted(o.name for o in garder))
