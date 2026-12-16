# -*- coding: utf-8 -*-
"""
SIX SHOTS — sons de l'OUVERTURE DES CAISSES, LOBBY v5 (2026-12-13, agent OUVERTURE).

Faits maison (numpy), aucun enregistrement, rien copié d'un autre jeu, d'un clip ou d'un artiste. Mêmes outils, même
gamme (ré majeur : ré fa# la, la « signature » du lobby) et même échelle de sonie (M400) que les sons du lobby :
on importe audio/lobby_sons.py par son chemin, sans le modifier.
Sortie : ce dossier (<nom>.wav, 44,1 kHz 16 bits mono, crête <= -1 dBFS) + SONS.md (mesures DANS les fichiers).

Ils COMPLÈTENT les sons déjà en ligne (Caisse_Secousse, Caisse_Declic, Revele_*, Doublon, Lot_*, Recap_Carte) :

  OV5_Arrivee        le projecteur s'allume (« clonk » à 0,000), la caisse tombe (souffle) et se pose (TOC à 0,400),
                     l'anneau LED du socle s'éveille (petit arpège ré fa# la à 0,420)
  OV5_Charge         la serrure a cédé, la VRAIE couleur est là : la tension monte (roulement de lames qui se serre,
                     souffle qui monte, chœur « ou », grondement doux) ; le jeu le coupe pile quand le couvercle saute
  OV5_Eclat_1/2/3    le couvercle explose (CLAC à 0,000) : 1 léger (COMMON, RARE), 2 moyen (VERY RARE, EPIC),
                     3 grand (LEGENDARY, MYTHIC, LIMITED) ; sous la révélation (Revele_*) déjà en ligne
  OV5_Envol          l'arme jaillit de la caisse en tournant (souffle qui monte + glissando de lames)
  OV5_Scintille      pluie d'étincelles et de confettis (VERY RARE et plus), doux
  OV5_Victoire       volée de cloches de victoire quand le nom s'affiche (LEGENDARY et plus)
  OV5_Jingle_Limited petite fête d'hiver après la grosse cloche du LIMITED (grelots + boîte à musique, mélodie maison)
  OV5_Pop            OPEN ALL : une caisse de la rangée s'ouvre (rejoué de plus en plus aigu)
  OV5_Recap          OPEN ALL : le récapitulatif se pose (souffle + accord)

Lancer :  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I docs/lobby_v5/ouverture/sons/ouverture_v5_sons.py
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", "..", ".."))
_spec = importlib.util.spec_from_file_location("lobby_sons_outils", os.path.join(RACINE, "audio", "lobby_sons.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)

hq, bs, ws = ls.hq, ls.bs, ls.ws
SR, N, Mix = ls.SR, ls.N, ls.Mix
piste, poser, bande, bruit, norm, env = ls.piste, ls.poser, ls.bande, ls.bruit, ls.norm, ls.env
graine, f_ = ls.graine, ls.f_
SORTIE = ICI


# ---------------- ARRIVÉE (1,10 s) : le projecteur s'allume (« clonk » feutré à 0,000 + petit bourdonnement chaud),
# la caisse tombe dans la lumière (souffle qui descend 0,15 -> 0,40), TOC de bois sur le socle à 0,400 (+ masse douce),
# l'anneau LED s'allume : arpège ré fa# la très rapide à 0,420 et nappe chaude qui s'éteint.
ARRIVEE = {"clonk": 0.000, "chute": (0.15, 0.40), "toc": 0.400, "led": 0.420, "d": 1.10}


def arrivee():
    A = ARRIVEE
    d = A["d"]
    out = Mix(d)
    graine(10101)
    cl = piste(0.25)
    poser(cl, ls.mat(180, 1400, 0.010, 0.08, 0.0008), 0, 1.0)                         # gros interrupteur feutré
    poser(cl, ls.corps(150, 95, 0.035, 0.2), 0, 0.6)
    poser(cl, ls.etincelle(1200, 5000, 0.0005), 0, 0.18)
    out(norm(cl), A["clonk"], 0.42)
    hum = ls.nappe(("D4", "A4"), d - 0.02, 0.05, 0.10, 0.25, 10102, 900)                 # la lampe chauffe
    out(hum, 0.01, 0.07)
    a, b = A["chute"]
    out(ls.souffle_bref(10103, b - a + 0.05, 1800, 2400, 600, 0.75, 0.25), a, 0.20)       # la caisse tombe
    t = A["toc"]
    out(ls.coup_caisse(10104, 1.0), t, 0.85)                                             # TOC
    out(ls.boum(10105, 0.5, 120, 62, 0.10), t, 0.30)
    out(ls.coup_caisse(10106, 0.3), t + 0.075, 0.18)                                     # petit rebond
    tl = A["led"]
    gl, _ = ls.montee_notes(10110, ("D6", "F#6", "A6", "D7"), tl, tl + 0.12, 0.9, d, 0.14, 0.35, 0.6, 0.3)
    out(gl, 0, 0.26)
    out(ls.nappe(("D5", "F#5", "A5"), d - tl, 0.08, 0.15, 0.30, 10111, 2200), tl, 0.10)
    out(ls.paillettes(10112, d - tl, 6, 0.15, 0.02, accorde=0.95), tl, 0.07)
    return out


# ---------------- CHARGE (2,00 s) : la tension après le déclic, de plus en plus forte jusqu'au bout (le jeu le coupe
# quand le couvercle saute, entre 0,2 et 1,6 s selon la rareté déjà montrée) : souffle qui monte, roulement de lames
# la / ré qui se serre, chœur « ou » qui grandit, petit grondement grave, scintillements de plus en plus serrés.
CHARGE = {"d": 2.00}


def charge():
    d = CHARGE["d"]
    out = Mix(d)
    nb = N(d)
    u = np.linspace(0.0, 1.0, nb)
    out(ls.riser(10201, d, 380, 5200), 0, 0.30)
    tr, _ = ls.trille(10202, ("A6", "D7", "F#7", "D7"), 0.02, d - 0.04, 30, 0.95, d, 0.09, 0.25, 0.85, 0.12)
    out(tr, 0, 0.34)
    ch = ls.choeur(("D5", "A5", "D6"), d, 0.9, 1.2, 0.3, 10203, "u")
    out(ch * (0.25 + 0.75 * u ** 1.5), 0, 0.22)
    graine(10204)
    gronde = bande(bruit(d), 75, 280, 0.3) * (0.1 + 0.9 * u ** 2.2)
    out(norm(gronde), 0, 0.14)
    out(ls.paillettes(10205, d, 24, 0.0, 0.10, accorde=0.9, uniforme=True, decroit=-0.8), 0, 0.10)
    sw = ws.balayage_sin(f_("D5"), f_("D6"), d) * (0.05 + 0.95 * u ** 2.0)               # une note qui monte d'une octave
    out(norm(bande(sw, 300, 3000, 0.3)), 0, 0.06)
    return out


# ---------------- ÉCLATS : le couvercle saute. CLAC à 0,000 (loquet + bois), bouffée de lumière, puis plus ou moins
# de poids, de souffle et d'étincelles. Ils passent SOUS la révélation (Revele_*) qui part au même instant.
ECLAT = {"clac": 0.000, "d1": 0.90, "d2": 1.30, "d3": 2.00}


def eclat_1():
    d = ECLAT["d1"]
    out = Mix(d)
    out(ls.clac_loquet(10301), 0, 0.50)
    out(ls.coup_caisse(10302, 0.6), 0.004, 0.36)
    out(ls.pop(10303, 420, 1300, 0.12), 0.006, 0.40)
    out(ls.eclat_lumiere(10304, 0.45, 0.35), 0.01, 0.42)
    out(ls.paillettes(10305, d - 0.03, 7, 0.12, 0.02, accorde=0.9), 0.03, 0.12)
    return out


def eclat_2():
    d = ECLAT["d2"]
    out = Mix(d)
    out(ls.clac_loquet(10311), 0, 0.80)
    out(ls.coup_caisse(10312, 0.9), 0.004, 0.50)
    out(ls.eclat_lumiere(10313, 0.70, 0.75), 0.008, 0.42)
    out(ls.boum(10314, 0.8, 115, 58, 0.18), 0.002, 0.32)
    out(ls.souffle_bref(10315, 0.6, 700, 3200, 1500, 0.22, 0.2), 0.01, 0.26)            # l'air qui jaillit
    out(ls.paillettes(10316, d - 0.04, 16, 0.18, 0.03, accorde=0.9), 0.04, 0.18)
    return out


def eclat_3():
    d = ECLAT["d3"]
    out = Mix(d)
    out(ls.clac_loquet(10321), 0, 0.50)
    out(ls.coup_caisse(10322, 1.0), 0.004, 0.36)
    out(ls.eclat_lumiere(10323, 0.90, 1.0), 0.006, 0.50)
    out(ls.boum(10324, 1.4, 100, 46, 0.30), 0.002, 0.55)                                 # le grand « whoum »
    out(ls.basse_chaude("D3", d - 0.01, 0.9, 10325, 800), 0.01, 0.20)
    out(ls.souffle_bref(10326, 0.9, 600, 3600, 1200, 0.18, 0.3), 0.01, 0.30)
    out(hq.glace_brisee(10327, 1.3, 40, 0.18, 2200, 6800), 0.02, 0.10)                  # éclats de cristal
    out(ls.choeur(("D4", "A4", "D5", "F#5"), d - 0.02, 0.02, 0.15, 0.55, 10328, "a"), 0.01, 0.12)
    out(ls.paillettes(10329, d - 0.05, 34, 0.0, 0.05, accorde=0.9, uniforme=True, decroit=0.85), 0.05, 0.22)
    return out


# ---------------- ENVOL (0,70 s) : l'arme jaillit et tourne : souffle qui monte (sommet à ~0,35) + glissando
# de lames ré fa# la ré fa# (0,04 -> 0,32) ; petite bouffée claire au sommet.
ENVOL = {"montee": (0.04, 0.32), "sommet": 0.35, "d": 0.70}


def envol():
    E = ENVOL
    d = E["d"]
    out = Mix(d)
    out(ls.souffle_bref(10401, d - 0.05, 500, 2800, 1700, 0.50, 0.15), 0, 0.50)
    a, b = E["montee"]
    gl, _ = ls.montee_notes(10402, ("D6", "F#6", "A6", "D7", "F#7"), a, b, 0.88, d, 0.12, 0.25, 0.6, 0.25)
    out(gl, 0, 0.34)
    out(ls.eclat_lumiere(10403, 0.3, 0.25), E["sommet"], 0.10)
    return out


# ---------------- SCINTILLE (2,60 s) : pluie d'étincelles douce (paillettes réparties qui s'espacent), quelques lames
# très aiguës, un voile de souffle clair. Fond « magique », jamais fort.
SCINTILLE = {"d": 2.60}


def scintille():
    d = SCINTILLE["d"]
    out = Mix(d)
    out(ls.paillettes(10501, d - 0.1, 46, 0.0, 0.0, accorde=0.95, uniforme=True, decroit=0.9), 0, 0.60)
    tr, _ = ls.trille(10502, ("D8", "A7", "F#7", "A7", "D8"), 0.05, 1.9, 11, 1.10, d, 0.10, 0.6, 0.15, 0.1)
    out(tr, 0, 0.20)
    graine(10503)
    voile = bande(bruit(d), 3500, 7500, 0.3) * env(N(d), 0.08, 0.7)
    out(norm(voile), 0, 0.03)
    return out


# ---------------- VICTOIRE (2,40 s) : quand le nom s'affiche (LEGENDARY et plus) : « ding-ding-ding-DING » de cloches
# (ré la ré fa#, maison) à 0,000 / 0,110 / 0,220 / 0,330, accord du chœur « a » qui s'ouvre et basse chaude sur le
# DING, cloches qui sonnent à la volée ensuite, étincelles.
VICTOIRE = {"notes": (("D6", 0.000), ("A6", 0.110), ("D7", 0.220), ("F#7", 0.330)), "ding": 0.330, "d": 2.40}


def victoire():
    V = VICTOIRE
    d = V["d"]
    out = Mix(d)
    for i, (nm, t) in enumerate(V["notes"]):
        out(ls.note_cloche(nm, d - t, 0.30 if i < 3 else 0.7, 10601 + i, 1.0, 0.0, 0.3, 0.4), t,
            0.34 if i < 3 else 0.46)
    td = V["ding"]
    ls.accord_cloches(out, td, ("D6", "F#6", "A6", "D7"), d, 0.75, 10610, 0.30, 1.1, 0.0, 0.005)
    out(ls.choeur(("D4", "F#4", "A4", "D5"), d - td, 0.08, 0.7, 0.6, 10620, "a"), td, 0.22)
    out(ls.basse_chaude("D3", d - td, 1.0, 10621, 800), td, 0.20)
    out(ls.eclat_lumiere(10622, 0.6, 0.6), td, 0.16)
    graine(10630)
    vol = ("A6", "F#6", "D7", "A6", "F#7", "D7", "A7")                                   # la volée
    for i, nm in enumerate(vol):
        t = 0.62 + 0.15 * i + float(ls.R().uniform(-0.01, 0.01))
        out(ls.note_cloche(nm, d - t, 0.35, 10631 + i, 1.0, 0.0, 0.3, 0.3), t, 0.20 * (1 - 0.06 * i))
    out(ls.paillettes(10640, d - td, 26, 0.0, 0.03, accorde=0.9, uniforme=True, decroit=0.85), td, 0.16)
    return out


# ---------------- JINGLE LIMITED (4,00 s) : la petite fête d'hiver qui suit la grosse cloche du LIMITED (le jeu le
# lance ~0,9 s après elle) : grelots de traîneau en rythme, mélodie de boîte à musique MAISON (ré majeur, pas un chant
# connu), basse en bois douce, chœur « ou » discret, étincelles ; tout s'éteint doucement.
JINGLE = {
    "melodie": (("F#6", 0.00), ("A6", 0.20), ("D7", 0.40), ("C#7", 0.60), ("B6", 0.80), ("A6", 1.00),
                ("B6", 1.30), ("D7", 1.50), ("E7", 1.70), ("F#7", 1.90), ("E7", 2.20), ("D7", 2.40)),
    "pas": 0.20, "d": 4.00,
}


def jingle_limited():
    J = JINGLE
    d = J["d"]
    out = Mix(d)
    for i, (nm, t) in enumerate(J["melodie"]):
        dur = d - t
        long_ = (nm == "D7" and t > 2.0)
        out(hq.boite(f_(nm), min(dur, 1.6 if long_ else 0.9), 0.9 if long_ else 0.42, g=10701 + i), t,
            0.42 if long_ else 0.34)
        out(hq.glock(f_(nm), min(dur, 0.6), 0.18, g=10730 + i, maillet=0.15), t + 0.002, 0.10)
    sec = []
    t = 0.0
    while t < 2.6:                                                                          # grelots : 1 temps sur 2 fort
        sec.append((t, 0.85 if round(t / J["pas"]) % 2 == 0 else 0.45))
        t += J["pas"]
    sec += [(2.6, 0.5), (2.9, 0.3), (3.25, 0.15)]
    out(hq.grelots(d, sec, n=9, g=10760), 0, 0.22)
    for i, (nm, t) in enumerate((("D4", 0.0), ("A3", 0.4), ("B3", 0.8), ("F#3", 1.2), ("G3", 1.6), ("A3", 2.0),
                                 ("D4", 2.4))):
        out(ls.marimba(nm, min(1.0, d - t), 0.45, 10770 + i), t, 0.30)
    out(ls.choeur(("D5", "F#5", "A5"), d - 0.1, 0.5, 1.8, 1.0, 10790, "u"), 0.05, 0.10)
    ls.accord_cloches(out, 2.40, ("D6", "F#6", "A6"), d, 0.9, 10795, 0.16, 1.0, 0.0, 0.006)
    out(ls.paillettes(10799, d - 0.1, 30, 0.0, 0.0, accorde=0.95, uniforme=True, decroit=0.9), 0, 0.12)
    return out


# ---------------- POP (0,50 s) : OPEN ALL, une caisse de la rangée s'ouvre : petit clac + « pop » + note claire (ré).
# Le jeu le rejoue de plus en plus aigu (PlaybackSpeed 1,00 -> 1,26 : ré -> fa#).
POP = {"clac": 0.000, "d": 0.50}


def pop_lot():
    d = POP["d"]
    out = Mix(d)
    out(ls.clac_loquet(10801), 0, 0.45)
    out(ls.pop(10802, 400, 1250, 0.12), 0.004, 0.55)
    out(ls.note_cloche("D6", d - 0.01, 0.22, 10803, 1.0, 0.0, 0.25, 0.4), 0.01, 0.45)
    out(ls.eclat_lumiere(10804, 0.3, 0.3), 0.01, 0.18)
    return out


# ---------------- RECAP (1,00 s) : le récapitulatif d'OPEN ALL se pose : souffle qui monte (0,00 -> 0,18), accord de
# cloches ré fa# la ré à 0,200 + petit poids, étincelles.
RECAP = {"souffle": (0.00, 0.18), "accord": 0.200, "d": 1.00}


def recap():
    K = RECAP
    d = K["d"]
    out = Mix(d)
    ta = K["accord"]
    out(ls.coupe(ls.riser(10901, ta, 700, 4600), ta, 0.015), 0, 0.26)
    ls.accord_cloches(out, ta, ("D6", "F#6", "A6", "D7"), d, 0.45, 10910, 0.42, 1.1, 0.0, 0.004)
    out(ls.corps(170, 85, 0.05, 0.3), ta, 0.25)
    out(ls.eclat_lumiere(10920, 0.45, 0.5), ta, 0.18)
    out(ls.paillettes(10930, d - ta, 14, 0.0, 0.03, accorde=0.9, uniforme=True, decroit=0.8), ta, 0.14)
    return out


# ============================================================ NIVEAUX (M400, même échelle que audio/lobby/SONS.md)
SALLE, GRANDE, UI = ls.PIECE_SALLE, ls.PIECE_GRANDE, ls.PIECE_UI
NIVEAUX = {
    "OV5_Arrivee": dict(cible=-15.0, piece=SALLE, queue=0.15),
    "OV5_Charge": dict(cible=-13.0, piece=SALLE, queue=0.05),
    "OV5_Eclat_1": dict(cible=-15.5, piece=SALLE, queue=0.15, satur=1.1),
    "OV5_Eclat_2": dict(cible=-13.0, piece=SALLE, queue=0.20, satur=1.2),
    "OV5_Eclat_3": dict(cible=-11.0, piece=GRANDE, queue=0.30, satur=1.2, hp=80.0),
    "OV5_Envol": dict(cible=-17.0, piece=SALLE, queue=0.10),
    "OV5_Scintille": dict(cible=-20.0, piece=GRANDE, queue=0.30),
    "OV5_Victoire": dict(cible=-11.5, piece=GRANDE, queue=0.35),
    "OV5_Jingle_Limited": dict(cible=-13.0, piece=GRANDE, queue=0.40),
    "OV5_Pop": dict(cible=-16.0, piece=SALLE, queue=0.10),
    "OV5_Recap": dict(cible=-13.0, piece=SALLE, queue=0.20),
}
SONS = {
    "OV5_Arrivee": arrivee, "OV5_Charge": charge, "OV5_Eclat_1": eclat_1, "OV5_Eclat_2": eclat_2,
    "OV5_Eclat_3": eclat_3, "OV5_Envol": envol, "OV5_Scintille": scintille, "OV5_Victoire": victoire,
    "OV5_Jingle_Limited": jingle_limited, "OV5_Pop": pop_lot, "OV5_Recap": recap,
}
ROLES = {
    "OV5_Arrivee": "Le projecteur s'allume (clonk 0,000), la caisse tombe et se pose (TOC 0,400), l'anneau LED "
                   "s'éveille (0,420). Le jeu le lance 0,40 s avant que la caisse touche le socle.",
    "OV5_Charge": "Tension APRÈS le déclic (la vraie couleur est déjà montrée) : monte sans arrêt ; le jeu le coupe "
                  "(fondu 60 ms) quand le couvercle saute. Volume dosé par rareté.",
    "OV5_Eclat_1": "Couvercle qui saute, léger (COMMON, RARE) : CLAC 0,000. Sous Revele_*.",
    "OV5_Eclat_2": "Couvercle qui saute, moyen (VERY RARE, EPIC) : CLAC 0,000 + whoum doux. Sous Revele_*.",
    "OV5_Eclat_3": "Couvercle qui explose (LEGENDARY, MYTHIC, LIMITED) : CLAC 0,000 + grand whoum + cristal.",
    "OV5_Envol": "L'arme jaillit en tournant : souffle + glissando, sommet ~0,35 (quand elle arrive en haut).",
    "OV5_Scintille": "Pluie d'étincelles / confettis, très doux (VERY RARE et plus).",
    "OV5_Victoire": "Ding-ding-ding-DING (DING à 0,330) quand le nom s'affiche, LEGENDARY et plus.",
    "OV5_Jingle_Limited": "Petite fête d'hiver (grelots + boîte à musique, mélodie maison) après la grosse cloche "
                          "du LIMITED (le numéro #n / 100 est posé).",
    "OV5_Pop": "OPEN ALL : une caisse s'ouvre ; rejoué de plus en plus aigu (PlaybackSpeed 1,00 -> 1,26).",
    "OV5_Recap": "OPEN ALL : le récapitulatif se pose (accord à 0,200).",
}
# instants à vérifier dans le fichier (libellé, instant prévu, bande)
REPERES = {
    "OV5_Arrivee": (("clonk du projecteur", ARRIVEE["clonk"], (150, 2000)), ("TOC sur le socle", ARRIVEE["toc"],
                                                                             (150, 2500))),
    "OV5_Eclat_1": (("CLAC", 0.0, None),), "OV5_Eclat_2": (("CLAC", 0.0, None),), "OV5_Eclat_3": (("CLAC", 0.0, None),),
    "OV5_Victoire": (("DING", VICTOIRE["ding"], (1500, 4000)),),
    "OV5_Pop": (("clac", 0.0, None),),
    "OV5_Recap": (("accord", RECAP["accord"], (1000, 4000)),),
}


def fabriquer(nom):
    m = SONS[nom]()
    x = m.x if isinstance(m, Mix) else m
    return ls.finaliser(x, nom, **NIVEAUX[nom])


def attaques(nom, x):
    lignes = []
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    for lib, t, b in REPERES.get(nom, ()):
        e = hq.env_bande(xp, b)
        tm, cr = bs.attaque(xp, e, t + P / SR, 0.012, 0.020, True)
        tm = max(tm - P / SR, 0.0)
        lignes.append("  - %s : **%.3f** (prévu %.3f, écart %+.0f ms)" % (lib, tm, t, (tm - t) * 1000))
    return lignes


def ecrire_sons_md():
    L = ["# Sons de l'OUVERTURE v5 — synthèse : docs/lobby_v5/ouverture/sons/ouverture_v5_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy + outils de audio/lobby_sons.py), aucun enregistrement.",
         "M400 = sonie momentanée maximale (même mesure que audio/lobby/SONS.md : Revele_Standard -15 ... Revele_Limited",
         "-7,4). Tous se jouent au volume de base 0,6 x volume des effets (comme les LB_), puis Ouverture dose selon la",
         "rareté. Clés à remplir après envoi : table IDS en tête de src/StarterPlayerScripts/ClientLobby/OuvertureSons.lua",
         "(clé = nom du fichier sans .wav). Tant qu'une clé est vide, un son déjà en ligne est joué à la place.", "",
         "| fichier | durée | M400 | crête | rôle |", "|---|---|---|---|---|"]
    details = []
    for nom in SONS:
        p = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(p):
            continue
        x = bs.lire_wav(p)
        c, r, r150 = ws.stats(x)
        L.append("| %s.wav | %.2f s | %.1f | %.1f dBFS | %s |" % (nom, len(x) / SR, ls.m400(x), c, ROLES[nom]))
        att = attaques(nom, x)
        if att:
            details.append("- %s" % nom)
            details += att
    L += ["", "## Instants mesurés dans les fichiers"] + details
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        c, r, r150 = ws.stats(x)
        print("%-20s %.2f s crête %5.1f RMS %5.1f M400 %5.1f (cible %5.1f) limiteur %.1f dB"
              % (nom, len(x) / SR, c, r, ls.m400(x), NIVEAUX[nom]["cible"], ls.DRIVE.get(nom, 0.0)))
    ecrire_sons_md()
    print("SONS.md écrit.")
