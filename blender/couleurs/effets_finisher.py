# -*- coding: utf-8 -*-
"""Objets des finishers DAWNLOTUS et RECKONING repeints pour leurs couleurs à 10 Robux (4 chacun).
   blender -b --factory-startup -P blender/couleurs/effets_finisher.py
Les couleurs de ces objets sont peintes dans leurs sommets (pétale rose, or, marbre...) : le jeu ne peut pas les teinter. Une
version par couleur, mêmes formes et mêmes noms, chargée par le jeu seulement quand elle sert (ReplicatedStorage.EffetsCouleurs.<id>).
Chaque sommet garde son ombrage ; seule sa MATIÈRE change de teinte (OKLab). Lecture seule sur blender/dawnlotus et blender/reckoning.
Sorties : blender/couleurs/<Base>/<id>_Effets.fbx"""
import bpy, os, math
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.join(ICI, "..", "..")

# matière -> teinte, par couleur (les mêmes que sur l'arme : planche.png de chaque skin)
RECKONING = {
    "Reckoning_Grace":    dict(or_=(204, 212, 228), noir=(120, 142, 190), blanc=(240, 242, 248), cire=(40, 112, 235), feuille=(196, 216, 255)),
    "Reckoning_Liberty":  dict(or_=(214, 124, 80), noir=(36, 78, 96), blanc=(108, 188, 160), cire=(240, 132, 32), feuille=(236, 148, 98)),
    "Reckoning_Wrath":    dict(or_=(112, 104, 112), noir=(66, 40, 44), blanc=(176, 38, 36), cire=(244, 92, 20), feuille=(255, 122, 44)),
    "Reckoning_Imperial": dict(or_=(246, 192, 82), noir=(108, 44, 110), blanc=(240, 226, 198), cire=(146, 60, 226), feuille=(255, 208, 110)),
}
DAWNLOTUS = {
    "Dawnlotus_Moonrise": dict(pointe=(172, 166, 250), pale=(248, 249, 255), or_=(204, 214, 240), coeur=(150, 184, 255), feuille=(78, 112, 196), eau=(30, 48, 118), koi=(86, 118, 244)),
    "Dawnlotus_Marigold": dict(pointe=(240, 134, 14), pale=(255, 234, 160), or_=(250, 200, 80), coeur=(255, 176, 30), feuille=(112, 160, 84), eau=(24, 84, 108), koi=(214, 52, 28)),
    "Dawnlotus_Nile":     dict(pointe=(62, 84, 232), pale=(206, 218, 255), or_=(240, 196, 92), coeur=(30, 204, 214), feuille=(34, 168, 178), eau=(16, 122, 146), koi=(24, 178, 196)),
    "Dawnlotus_Hibiscus": dict(pointe=(232, 46, 48), pale=(255, 204, 186), or_=(248, 208, 110), coeur=(255, 196, 40), feuille=(70, 178, 104), eau=(14, 116, 126), koi=(240, 64, 52)),
}


def lin(x): return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
def gam(x): return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
def lab(c):
    r, g, b = (lin(v / 255) for v in c)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)
def rvb(L, a, b):
    for k in [1 - 0.05 * i for i in range(20)]:
        l, m, s = (L + 0.3963377774 * a * k + 0.2158037573 * b * k) ** 3, (L - 0.1055613458 * a * k - 0.0638541728 * b * k) ** 3, (L - 0.0894841775 * a * k - 1.2914855480 * b * k) ** 3
        v = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if min(v) > -0.002 and max(v) < 1.002: break
    return tuple(gam(min(1, max(0, x))) for x in v)
def peindre(but, k, bas=0.35, haut=1.35):
    """la teinte `but`, plus sombre ou plus claire (k = clarté du sommet / clarté du repère)"""
    L, a, b = lab(but); k = min(haut, max(bas, k))
    s = 1.0 if k <= 1 else max(0.55, 1 - 0.8 * (k - 1))  # (un reflet perd un peu de couleur, il ne devient pas fluo)
    return rvb(min(0.985, L * k), a * min(k, 1) * s, b * min(k, 1) * s)
def melange(c1, c2, t): return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


def reckoning(nom, c, t):
    L, a, b = lab(c); C = math.hypot(a, b); h = math.degrees(math.atan2(b, a))
    if nom.startswith(("Lueur_", "Astre")): return None                     # (teintés par le jeu ; le soleil noir reste noir)
    if L < 0.20 and "Capuchon" in nom: return None                          # le vide sous le capuchon
    if nom == "Feuille_Or": return peindre(t["feuille"], L / 0.79)
    if C > 0.045:
        if h < 45 or h > 330: return peindre(t["cire"], L / 0.50, 0.35, 1.3)   # cire, doublure rouge
        return peindre(t["or_"], L / 0.76)                                    # or
    if L < 0.50: return peindre(t["noir"], L / 0.34, 0.45, 1.5)               # marbre noir
    return peindre(t["blanc"], L / 0.88, 0.45, 1.06)                         # marbre blanc


def dawnlotus(nom, c, t):
    L, a, b = lab(c); C = math.hypot(a, b); h = math.degrees(math.atan2(b, a)) % 360
    if nom == "Onde": return peindre(t["pale"], L / 0.88)
    if nom == "Eau": return peindre(t["eau"], L / 0.42, 0.5, 1.8) if 150 < h < 260 else peindre(t["pale"], L / 0.84)
    if nom == "Coeur_Lotus": return peindre(t["coeur"], L / 0.80)
    if C < 0.022: return None                                               # blanc des carpes, verre
    if 100 < h < 200: return peindre(t["feuille"], L / 0.62, 0.5, 1.35)       # nénuphar, base verte des pétales
    if 200 <= h < 290: return None                                          # reflets bleus du verre
    if nom.startswith("Koi_") and 25 < h < 60 and C > 0.09: return peindre(t["koi"], L / 0.66)
    if 55 < h <= 100: return peindre(t["or_"], L / 0.85) if C > 0.05 else peindre(t["pale"], L / 0.88)
    k = min(1, max(0, (L - 0.60) / (0.88 - 0.60)))                          # rose : de la pointe vive à la base pâle
    return peindre(melange(t["pointe"], t["pale"], k), 1 if L >= 0.60 else L / 0.60)


def faire(base, source, table, regle):
    src = os.path.join(RACINE, "blender", base.lower(), "effets", source)
    for id_, t in table.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=src)
        n = 0
        for o in list(bpy.data.objects):
            if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True); continue
            o.select_set(True); bpy.context.view_layer.objects.active = o
            if o.name.startswith("Marqueur_") or not o.data.color_attributes: continue
            vus = {}
            for x in o.data.color_attributes[0].data:
                c = tuple(x.color_srgb)[:3]; cle = tuple(round(v * 255) for v in c)
                if cle not in vus: vus[cle] = regle(o.name, cle, t)
                if vus[cle]: x.color_srgb = (*vus[cle], 1); n += 1
        out = os.path.join(ICI, base, id_ + "_Effets.fbx")
        bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
        print("EFFETS", id_, "sommets repeints", n, "Ko", os.path.getsize(out) // 1024)


faire("Dawnlotus", "Dawnlotus_Effets.fbx", DAWNLOTUS, dawnlotus)
faire("Reckoning", "Reckoning_Effets.fbx", RECKONING, reckoning)
