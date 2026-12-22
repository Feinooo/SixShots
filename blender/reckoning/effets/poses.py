# -*- coding: utf-8 -*-
"""Formules de FinisherReckoning.lua recopiées (sans les modifier) en Python : où est chaque pièce à l'instant t.
Tout est calculé dans le cadre Roblox du code puis ramené dans Blender. Unité de la scène montée = STUD.
Scène : la victime au centre (0, 0, 0), le tueur en -Y Blender (il regarde vers +Y), sol à z = 0.
Relit Reckoning_Effets.fbx + fiche.json, rien d'autre."""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix

D = r"C:\Users\User\Documents\SixShots\blender\reckoning\effets"
FBX, FICHE = os.path.join(D, "Reckoning_Effets.fbx"), os.path.join(D, "fiche.json")
PI = math.pi
# Blender -> Roblox (cadre de OutilsPremium.gabarits) : (x, y, z) -> (-x, z, y)
BR = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
RB = BR.inverted()


def importer():
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=FBX)
    bpy.context.view_layer.update()
    out = {}
    for o in [o for o in bpy.data.objects if o not in avant]:
        if o.type == "MESH":
            o.data.transform(o.matrix_world)
            o.parent = None
            o.matrix_world = Matrix.Identity(4)
            out[o.name] = o
    return out


# ------------------------------------------------ petites fonctions de OutilsPremium
def seg(x, a, b):
    return 0.0 if x <= a else 1.0 if x >= b else (x - a) / (b - a)


def out3(x): return 1 - (1 - x) ** 3
def in2(x): return x * x
def doux(x): return x * x * (3 - 2 * x)
def outBack(x, s=1.7): return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def cloche(x, a, b): return math.sin(PI * seg(x, a, b))
def clamp(x, a, b): return max(a, min(b, x))


def pic(x, m, d):
    if x <= 0:
        return 0.0
    if x < m:
        return out3(x / m)
    return 1 - doux(clamp((x - m) / d, 0, 1))


def T(v): return Matrix.Translation(Vector(v))


def Angles(x, y, z):
    return Matrix.Rotation(x, 4, "X") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(z, 4, "Z")


def autour(p, r): return T(p) @ r @ T(-Vector(p))


def lookAt(p, q):
    z = (Vector(p) - Vector(q)).normalized()                       # -Z vers la cible
    x = Vector((0, 1, 0)).cross(z).normalized()
    y = z.cross(x)
    return Matrix(((x.x, y.x, z.x, p[0]), (x.y, y.y, z.y, p[1]), (x.z, y.z, z.z, p[2]), (0, 0, 0, 1)))


def debout(p, d): return lookAt(p, Vector(p) + Vector(d))
def rob(p): return BR @ Vector(p)


HAUT = Vector((0, 1, 0))
AWAY = Vector((0, 0, 1))                                           # tueur -> victime = +Y Blender
COTE = AWAY.cross(HAUT).normalized()
NORMAL = dict(FIN=3.0, MONTE=(.15, .60), CHUTE=1.25, OEIL=(1.30, 1.55), MAILLET=1.55, SENTENCE=1.75, EFFACE=2.45)
SPECIAL = dict(FIN=4.2, JUGE=(.30, 1.10), SCEAUX=(.60, .80, 1.0, 1.18, 1.34, 1.48), LEVE=(1.60, 2.05), FRAPPE=2.16, SENTENCE=2.25, CLOS=(3.5, 3.8), EFFACE=3.45)
PESEE = ((.55, 0), (.78, -9), (1.02, 8), (1.12, -3), (1.25, 23), (1.36, 19), (1.48, 22.5), (1.62, 22), (1.75, 22), (2.05, -7), (2.35, 3), (2.65, 0))
# signes corrigés ; ceux du code sont (-52, 52)
PAUPIERE = (52, -52)


def courbe(cles, t):
    if t <= cles[0][0]:
        return cles[0][1]
    for a, b in zip(cles, cles[1:]):
        if t <= b[0]:
            return a[1] + (b[1] - a[1]) * doux(seg(t, a[0], b[0]))
    return cles[-1][1]


class Fiche:
    def __init__(self):
        self.f = json.load(open(FICHE, encoding="utf-8"))
        self.o, self.r = self.f["objets"], {k[9:]: rob(v) for k, v in self.f["reperes"].items()}

    def centre(self, nom):
        b = self.o[nom]
        return rob([(b["min"][i] + b["max"][i]) / 2 for i in range(3)])

    def taille(self, nom):
        b = self.o[nom]
        d = [b["max"][i] - b["min"][i] for i in range(3)]
        return Vector((d[0], d[2], d[1]))


def vers_blender(cf, k): return RB @ cf @ Matrix.Scale(k, 4) @ BR


def pesee(F, t, haut=6.0, paupiere=PAUPIERE, plafond=40.0, place=14.0, ciel_maillet=True):
    """{(nom, n): matrice Blender}, infos. haut = taille du personnage (pieds au sol, centre à mi-hauteur)."""
    C = NORMAL
    centre = Vector((0, haut / 2, 0))
    pivot, cG, cD = F.r["Fleau"], F.r["Crochet_G"], F.r["Crochet_D"]
    bras = abs(cD.x - cG.x) / 2
    chute = -(F.centre("Balance_Plateau").y - F.taille("Balance_Plateau").y / 2)
    cote = COTE
    K = clamp(min(13, place / (2 * bras + .20), (plafond - .5) / .72), 6, 14)
    rmax = math.radians(23)
    enfonce = max((cG.y - chute) * K - bras * K * math.sin(rmax) - .08, 0)
    base = Vector((centre.x, 0, centre.z)) + cote * bras * K * math.cos(rmax)
    cadreB = debout((0, 0, 0), -AWAY)
    loc = cadreB.to_3x3().inverted() @ (-cote)
    surD = (loc.x > 0) == (cD.x > cG.x)
    versBas = -1 if loc.x > 0 else 1
    chuteK = chute * K
    dM = AWAY
    kM = clamp(min(8.5, 14), 4, 8.5)
    leveM = min(math.radians(78), math.asin(clamp((plafond - 3) / kM, .2, 1)))
    fin = seg(t, C["EFFACE"], C["FIN"])
    monte = outBack(seg(t, *C["MONTE"]), .9)
    inc = math.radians(courbe(PESEE, t)) * versBas
    cf = T(base + HAUT * (-enfonce - K * .95 * (1 - monte) - 1.2 * in2(fin))) @ cadreB
    out = {("Balance_Pied", 0): vers_blender(cf, K)}
    cfF = cf @ autour(pivot * K, Angles(0, 0, inc))
    out[("Balance_Fleau", 0)] = vers_blender(cfF, K)
    ouvre = outBack(seg(t, *C["OEIL"]), 1.3) * (1 - doux(seg(t, C["EFFACE"] - .2, C["EFFACE"] + .1)))
    axe = F.centre("Lueur_Balance_Oeil") * K
    for nom, a in (("Balance_Paupiere_H", paupiere[0]), ("Balance_Paupiere_B", paupiere[1])):
        out[(nom, 0)] = vers_blender(cfF @ autour(axe, Angles(math.radians(a) * ouvre, 0, 0)), K)
    if ouvre >= .03:
        out[("Lueur_Balance_Oeil", 0)] = vers_blender(cfF, K)
    choc = pic(t - C["CHUTE"], .03, .4)
    victime = None
    for i, c in enumerate((cG, cD), 1):
        crochet = cfF @ (c * K)
        ball = .07 * math.sin(t * 7 + i * 2) * (1 - seg(t, 1.3, 1.6)) + (.12 if i == 1 else -.12) * choc * math.sin(t * 20)
        cfP = T(crochet) @ cadreB @ Angles(0, 0, ball)
        out[("Balance_Plateau", i)] = vers_blender(cfP, K)
        if (i == 2) == surD:
            victime = cfP @ Vector((0, -chuteK, 0))
            nv = i
    pieds = Vector((0, 0, 0))
    pose = pieds.lerp(victime + HAUT * .12, doux(seg(t, C["MONTE"][0] + .12, C["MONTE"][1])))
    if t < C["SENTENCE"]:
        c = T(centre)
        out[("VICTIME", 0)] = RB @ (c @ T(pose - pieds) @ Angles(0, 0, .05 * math.sin(t * 6)) @ c.inverted()) @ BR
    info = dict(K=K, enfonce=enfonce, inc=math.degrees(inc), ouvre=ouvre, victime=RB @ pose, plateau=nv, kM=kM, base=RB @ base)
    if ciel_maillet and C["MAILLET"] - .12 < t < C["SENTENCE"] + .55:
        u = in2(seg(t, C["MAILLET"], C["SENTENCE"]))
        a = leveM * (1 - u) + .16 * cloche(t, C["SENTENCE"], C["SENTENCE"] + .22)
        hT = F.taille("Maillet_Tete").y * kM * .5
        cfM = debout(HAUT * (hT + .1) + dM * kM, -dM) @ Angles(a, 0, 0) @ T((0, 0, -kM))
        for n in ("Maillet_Tete", "Maillet_Manche", "Lueur_Maillet"):
            out[(n, 0)] = vers_blender(cfM, kM)
        info["maillet"] = RB @ cfM.translation
    return out, info


JUGE = ("Juge_Robe", "Juge_Capuchon", "Juge_Etole", "Juge_Bras_G", "Juge_Epaule_D", "Juge_Bras_D", "Juge_Paupiere_H", "Juge_Paupiere_B", "Lueur_Juge_Oeil")


def jugement(F, t, H=22.0, haut=6.0, paupiere=PAUPIERE, plafond=40.0, sceaux=True):
    C = SPECIAL
    centre = Vector((0, haut / 2, 0))
    dJ = AWAY
    recul = .27 * H
    ep0, main0 = F.r["Epaule_D"] * H, F.r["Main_D"] * H
    cible = Vector((0, haut * .25, -recul)) - ep0
    plat = math.hypot(cible.x, cible.z)
    aFrappe = math.atan2(cible.y, plat)
    lacet = math.atan2(-cible.x, -cible.z)
    kM = max((cible.length - (main0 - ep0).length) / .80, .30 * H)
    out = {}
    fin = seg(t, C["EFFACE"], C["FIN"])
    monte = doux(seg(t, *C["JUGE"]))
    leve = doux(seg(t, *C["LEVE"]))
    frappe = in2(seg(t, C["FRAPPE"], C["SENTENCE"]))
    penche = -.05 * leve * (1 - frappe) + .09 * frappe * (1 - .6 * seg(t, 2.5, 3.2))
    cf = debout(dJ * recul + HAUT * (-H * 1.02 * (1 - monte) - .12 * H * in2(fin)), -dJ) @ Angles(-penche, 0, 0)
    ouvre = outBack(seg(t, .95, 1.25), 1.2) * (1 - doux(seg(t, *C["CLOS"])))
    axeO = F.centre("Lueur_Juge_Oeil") * H
    repos, hh = math.radians(-32), math.radians(76)
    a = repos + (hh - repos) * leve
    a = a + (aFrappe - a) * frappe + .20 * cloche(t, C["SENTENCE"], C["SENTENCE"] + .30)
    coude = F.r["Coude_D"] * H
    cfEp = cf @ autour(ep0, Angles(0, lacet * max(leve, frappe), 0) @ Angles(a, 0, 0))
    cfBr = cfEp @ autour(coude, Angles(.55 * leve * (1 - frappe) + .12, 0, 0))
    for nom in JUGE:
        c = cf
        if nom == "Juge_Epaule_D":
            c = cfEp
        elif nom == "Juge_Bras_D":
            c = cfBr
        elif nom == "Juge_Paupiere_H":
            c = cf @ autour(axeO, Angles(math.radians(paupiere[0]) * ouvre, 0, 0))
        elif nom == "Juge_Paupiere_B":
            c = cf @ autour(axeO, Angles(math.radians(paupiere[1]) * ouvre, 0, 0))
        if nom == "Lueur_Juge_Oeil" and ouvre < .03:
            continue
        out[(nom, 0)] = vers_blender(c, H)
    cfM = cfBr @ T(main0) @ T((0, 0, -.80 * kM))
    for n in ("Maillet_Tete", "Maillet_Manche", "Lueur_Maillet"):
        out[(n, 0)] = vers_blender(cfM, kM)
    levee = 1.5 * doux(seg(t, .15, 1.1))
    cib = centre + HAUT * levee
    # soleil noir
    place = min(plafond, H * 1.35)
    p = HAUT * (place - .25) + dJ * min(.10 * H, 11 * .3)
    cfA = lookAt(p, -dJ * .35 * H) @ Angles(math.radians(90), 0, 0)
    r = max(.24 * H * outBack(seg(t, 0, .45), 1.1) * (1 - in2(fin)) * (1 + .10 * pic(t - C["SENTENCE"], .05, .6)), .05)
    if t < C["SENTENCE"] + .1:
        out[("Astre", 0)] = vers_blender(cfA, r)
    out[("Lueur_Couronne", 0)] = vers_blender(cfA @ Angles(0, t * .35, 0), r * (1 + .03 * math.sin(t * 11)))
    if t < C["SENTENCE"]:
        c = T(centre)
        out[("VICTIME", 0)] = RB @ (c @ T(HAUT * levee) @ Angles(.10 * seg(t, .3, 1.2), 0, 0) @ c.inverted()) @ BR
    if sceaux:
        for i in range(1, 7):
            an = (i - 1) / 6 * PI * 2 + .5
            d = COTE * math.cos(an) + AWAY * math.sin(an)
            casse = C["SCEAUX"][i - 1]
            vient = outBack(seg(t, .12 + .05 * i, .38 + .05 * i), 1.5)
            q = cib + d * (3.7 * (1.25 - .25 * vient)) + HAUT * (.35 * math.sin(an * 2) + .12 * math.sin(t * 3 + i))
            c = lookAt(q, q + d)
            if t < casse:
                out[("Sceau", i)] = vers_blender(c, max(1.5 * vient, .02))
            else:
                u = t - casse
                if u < .7:
                    for j in range(1, 5):
                        di = c.to_3x3() @ F.centre("Sceau_Eclat_%d" % j)
                        di = di.normalized() if di.length > 1e-3 else HAUT
                        out[("Sceau_Eclat_%d" % j, i)] = vers_blender(T(di * 3.2 * u + d * 1.6 * u - HAUT * 9 * u * u) @ c @ Angles(u * (j - 2.5) * 3, u * 4, u * (5 if j % 2 == 0 else -5)), 1.5)
    info = dict(H=H, kM=kM, aFrappe=math.degrees(aFrappe), lacet=math.degrees(lacet), maillet=RB @ cfM.translation, cible=RB @ cib, bras_deg=math.degrees(a), ouvre=ouvre,
                main=RB @ (cfBr @ main0), oeil=RB @ (cf @ axeO), astre=RB @ p, r_astre=r)
    return out, info


def mannequin(haut=6.0):
    """Personnage Roblox en boîtes : [(centre, demi-dimensions)], pieds à z = 0, large de 3 (bras compris) pour 6 de haut."""
    s = haut / 6.0
    b = [((-.5, 0, 1.1), (.45, .5, 1.1)), ((.5, 0, 1.1), (.45, .5, 1.1)), ((0, 0, 3.35), (1.0, .5, 1.2)), ((-1.25, 0, 3.35), (.25, .45, 1.2)), ((1.25, 0, 3.35), (.25, .45, 1.2)), ((0, 0, 5.3), (.62, .62, .70))]
    return [(Vector(c) * s, Vector(d) * s) for c, d in b]
