# -*- coding: utf-8 -*-
"""
SIX SHOTS — sons du COUTEAU (kill commun à tous les couteaux + finisher) et des BARILS (impact + explosion).
Fabriqués de zéro (synthèse numpy), comme audio/watergun_sons.py dont on réutilise les outils.

Lancer avec le Python de Blender :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/couteau_baril_sons.py [noms...]
Sortie : audio/couteau_baril/<nom>.wav (+ .png : enveloppe et spectrogramme pour vérifier).

Demandes du user (2026-12-09) :
  - baril : « une explosion plus ronde, un impact profond mais doux, une attaque claire, une belle sensation de souffle,
    une résonance courte et maîtrisée, une décroissance naturelle, rien d'agressif, pas de métal »
  - couteau : « un son distinctif, un impact court et satisfaisant, une identité reconnaissable », le même pour tous
    les couteaux, et un finisher (ragdoll figé puis coupe horizontale) avec la même identité.
Moments du finisher (s) = ceux de ReplicatedStorage.FinisherCouteau (changer les deux ensemble) :
  FIGE 0.30 (la lame part), COUPE 0.50, SEPARE 0.56, DISSOUT 0.90 -> 1.60.
"""
import importlib.util, os, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("watergun_sons", os.path.join(ICI, "watergun_sons.py"))
ws = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ws)
ws.rng = np.random.default_rng(20261210)
rng = ws.rng

SR = ws.SR
T, piste, poser, bruit, bande, env = ws.T, ws.piste, ws.poser, ws.bruit, ws.bande, ws.env
coup_sourd, cloche, modes, montee, reverb, mastering = ws.coup_sourd, ws.cloche, ws.modes, ws.montee, ws.reverb, ws.mastering
balayage_sin, souffle = ws.balayage_sin, ws.souffle

SORTIE = os.path.join(ICI, "couteau_baril")
os.makedirs(SORTIE, exist_ok=True)

# la « note » du couteau (identité commune au kill et au finisher) : mi aigu + sa quinte
NOTE = 1318.5


def lame(t0, out, force=1.0, longueur=1.0):
    """« Shiing » de lame : 3 cloches FM fines (mi, mi aigu, si), anneau propre et court."""
    poser(out, cloche(NOTE * 2, 0.9 * longueur, 0.16 * longueur, 1.4, 1.414), t0 + 0.004, 0.32 * force)
    poser(out, cloche(NOTE * 3, 0.7 * longueur, 0.10 * longueur, 1.0, 1.414), t0 + 0.006, 0.17 * force)
    poser(out, cloche(NOTE, 1.0 * longueur, 0.22 * longueur, 0.8, 2.0), t0 + 0.004, 0.24 * force)


# ---------------------------------------------------------------- COUTEAU : KILL (0,9 s)
# « tsh-KTING-tk » : la lame fend l'air, impact sourd + claquement, anneau de lame, petit éclat de signature
def kill_couteau():
    d = 0.9
    out = piste(d)
    b = bande(bruit(0.055), 2500, 10000, 0.3)
    poser(out, b * (np.arange(len(b)) / len(b)) ** 2, 0, 0.32)       # la lame fend l'air
    t0 = 0.05
    poser(out, coup_sourd(110, 45, 0.3, 0.075), t0, 1.0)                      # impact grave
    poser(out, bande(bruit(0.02), 600, 7000, 0.3) * env(0.02, 0.0004, 0.003), t0, 0.75)  # claquement
    lame(t0, out)
    poser(out, bande(bruit(0.015), 1500, 9000) * env(0.015, 0.0003, 0.002), t0 + 0.075, 0.33)  # « tk » de signature
    poser(out, bande(bruit(0.6), 3000, 12000) * env(0.6, 0.005, 0.12), t0, 0.05)  # air
    out = reverb(out, 0.6, 0.12, 0.15, 400, 9000)
    return mastering(out, -1.0, 1.5, 0.05)


# ---------------------------------------------------------------- COUTEAU : FINISHER (2,2 s)
def finisher_couteau():
    d = 2.2
    out = piste(d)
    # 0.00 : le corps part en ragdoll puis se FIGE : un grave qui plonge (le temps ralentit) + un souffle qui monte
    tt = T(0.55)
    plonge = balayage_sin(190, 52, 0.55) * np.exp(-tt / 0.24) * (1 - np.exp(-tt / 0.01))
    poser(out, plonge, 0.0, 0.32)
    poser(out, montee(0.48, 1500, 7000, 1.0), 0.02, 0.10)
    # 0.30 -> 0.50 : la lame part à l'horizontale (souffle qui accélère)
    b = bande(bruit(0.2), 500, 6000, 0.3)
    poser(out, b * (np.arange(len(b)) / len(b)) ** 2.5, 0.30, 0.5)
    C = 0.50
    # 0.50 : LA COUPE : « shhk » + coup grave + l'anneau de lame (la même note que le kill, plus longue)
    poser(out, bande(bruit(0.03), 1200, 11000) * env(0.03, 0.0004, 0.006), C, 0.9)
    poser(out, coup_sourd(95, 38, 0.45, 0.12), C, 1.0)
    lame(C, out, 1.1, 2.0)
    # 0.58 : séparation : la moitié du haut glisse (souffle doux) puis un choc sourd
    poser(out, souffle(0.35, 300, 2500, 0.05, 0.12, 1.0), 0.58, 0.22)
    poser(out, coup_sourd(140, 60, 0.2, 0.05), 0.64, 0.3)
    # 0.90 -> 1.60 : dissolution en éclats de lumière : petites notes aiguës (gamme du couteau) + air
    gamme = [NOTE * 2, NOTE * 2 * 1.189, NOTE * 2 * 1.335, NOTE * 3, NOTE * 4]
    for _ in range(26):
        t0 = 0.9 + rng.random() * 0.65
        f0 = gamme[int(rng.integers(0, len(gamme)))]
        tb = T(0.12)
        blip = np.sin(2 * np.pi * f0 * tb) * np.exp(-tb / 0.03) * (1 - np.exp(-tb / 0.002))
        poser(out, blip, t0, 0.055 * (1 - (t0 - 0.9) / 0.8))
    poser(out, bande(bruit(0.9), 2500, 10000) * env(0.9, 0.2, 0.25), 0.85, 0.07)
    out = reverb(out, 1.0, 0.22, 0.22, 300, 9000)
    return mastering(out, -1.0, 1.4, 0.1)


# ---------------------------------------------------------------- BARIL : IMPACT DE BALLE (0,35 s)
# « tonk » creux et court (fût touché), sans tintement métallique
def impact_baril():
    d = 0.35
    out = piste(d)
    poser(out, modes([190, 305, 520, 860], [0.06, 0.045, 0.03, 0.016], 1.0, d), 0, 0.55)
    poser(out, bande(bruit(0.03), 400, 5000, 0.3) * env(0.03, 0.0005, 0.004), 0, 0.7)
    poser(out, coup_sourd(160, 80, 0.15, 0.04), 0, 0.6)
    out = bande(out, 60, 6000)
    return mastering(out, -1.0, 1.5, 0.03)


# ---------------------------------------------------------------- BARIL : EXPLOSION (1,9 s)
# ronde, profonde mais douce : « thoum » franc (sans clic sec) + grondement grave + souffle médium + queue d'air,
# quelques débris sourds ; tout ce qui dépasse ~4,8 kHz est retiré (c'est là qu'une explosion devient agressive)
def explosion_baril():
    d = 1.9
    out = piste(d)
    poser(out, bande(bruit(0.06), 80, 2600, 0.3) * env(0.06, 0.0015, 0.014), 0, 0.9)   # attaque
    # (le « thoum » et le grondement finissent sur la MÊME note grave : deux graves voisins battaient à 12 Hz ;
    # et pas trop bas : sous 60 Hz, un casque ou des haut-parleurs d'ordinateur ne rendent presque rien)
    poser(out, coup_sourd(150, 58, 0.3, 0.07), 0, 1.0)                                    # le « thoum »
    poser(out, ws.boum_grave(1.5, 85, 52, 1.0, 0.35), 0.004, 0.8)                        # grondement
    poser(out, bande(bruit(1.0), 70, 450, 0.35) * env(1.0, 0.006, 0.26), 0.002, 0.9)     # corps (le « rond »)
    poser(out, bande(bruit(1.2), 180, 2600, 0.35) * env(1.2, 0.012, 0.22), 0.002, 0.8)   # souffle
    poser(out, bande(bruit(1.8), 60, 900, 0.4) * env(1.8, 0.04, 0.55), 0.01, 0.45)       # queue d'air
    for _ in range(14):                                                                   # débris sourds
        t0 = 0.12 + rng.random() ** 1.6 * 0.9
        c = bande(bruit(0.05), 200, 1800, 0.3) * env(0.05, 0.001, 0.008 + rng.random() * 0.01)
        poser(out, c, t0, 0.12 * (1 - t0 / 1.2))
    out = bande(out, 35, 4800, 0.25)
    out = reverb(out, 1.2, 0.28, 0.22, 120, 3500, 0.018)
    return mastering(out, -1.0, 1.8, 0.08)


SONS = {
    "kill_couteau": kill_couteau,
    "finisher_couteau": finisher_couteau,
    "impact_baril": impact_baril,
    "explosion_baril": explosion_baril,
}

if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = SONS[nom]()
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        print("%-18s %.2f s  crête %.1f dBFS  RMS %.1f dBFS  RMS(150 ms) %.1f dBFS" % (nom, len(x) / SR, c, r, r150))
