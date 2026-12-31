# -*- coding: utf-8 -*-
"""
SIX SHOTS : tous les sons du QUICKDRAW, le couteau automatique RARE. Le meilleur « clic-clac » du jeu.
100 % synthèse numpy, faits maison. Aucun enregistrement, aucun son repris d'un clip, d'un film, d'un jeu ou d'un artiste.

  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/couteaux/quickdraw/quickdraw_sons.py [noms...] [--couches]

Écrit ici : <nom>.wav (mono, 44,1 kHz, 16 bits), <nom>.png (enveloppe + spectrogramme), et SONS.md (toutes les mesures).
Outils : ../monarch/outils_sons.py. Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §3.4 et §3.5.

POUR DÉPLACER UN CONTACT : changer INSTANTS (secondes depuis le début du fichier) et relancer. Rien d'autre.

Le mécanisme, pièce par pièce :
  poussoir : acier contre titane, sous le pouce : clic mat ;
  ressort  : il se détend (la hauteur MONTE) ou se comprime (elle DESCEND), pendant que la lame file dans son canal ;
  verrou   : le talon tape la butée, le verrou tombe derrière 4 ms plus tard ; la barre de titane sonne plein (1,9 et 4,2 kHz),
             une masse à 180 Hz dessous, et le ressort vibre encore un tout petit peu : c'est là qu'est le charme ;
  butée    : la lame rentre et tape le fond du manche : 1,1 kHz devant, plus sourd. « Clic » clair, « clac » sombre.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("outils_sons", os.path.join(os.path.dirname(ICI), "monarch", "outils_sons.py"))
o = importlib.util.module_from_spec(_s)
_s.loader.exec_module(o)

# ============================================================ LES INSTANTS (secondes depuis le début du fichier)
SORT = dict(poussoir=0.000, ressort=0.025, VERROU=0.055)
RENTRE = dict(poussoir=0.000, ressort=0.030, BUTEE=0.060)
INSTANTS = {"QD_Sort_1": SORT, "QD_Sort_2": SORT, "QD_Sort_3": SORT, "QD_Rentre_1": RENTRE, "QD_Rentre_2": RENTRE, "QD_Rentre_3": RENTRE,
            "QD_Swish_1": dict(sommet=0.04), "QD_Swish_2": dict(sommet=0.04), "QD_Roule": dict(sommet=0.12)}
DUREES = {"QD_Sort_1": 0.22, "QD_Sort_2": 0.22, "QD_Sort_3": 0.22, "QD_Rentre_1": 0.20, "QD_Rentre_2": 0.20, "QD_Rentre_3": 0.20,
          "QD_Swish_1": 0.35, "QD_Swish_2": 0.35, "QD_Roule": 0.30}
HAUTEUR = {1: 1.00, 2: 0.97, 3: 1.03}               # les trois variantes

# ============================================================ LE MÉTAL DU QUICKDRAW : (fréquence Hz, constante de temps s, poids)
POUSSOIR = [(690, .0035, .45), (1240, .0045, 1.0), (1830, .0040, .70), (2650, .0030, .45), (3900, .0020, .22)] + o.nuee_modes(81, 6, 900, 4200, .0025, .25)
VERROU = [(610, .010, .34), (1010, .010, .46), (1420, .010, .50), (1900, .0145, 1.00), (2260, .009, .42), (2830, .008, .36), (3420, .007, .32),
          (4200, .0110, .72), (5350, .006, .28), (6700, .004, .16)] + o.nuee_modes(82, 14, 1200, 7600, .0048, .24)
BUTEE = [(430, .010, .48), (700, .012, .72), (1100, .0135, 1.00), (1390, .008, .42), (1760, .007, .42), (2450, .005, .24), (3500, .003, .10)] \
    + o.nuee_modes(83, 9, 600, 3200, .0050, .22)
AIGUILLE = [(2930, .016, .7), (4710, .020, 1.0), (6630, .011, .5)]        # la lame fine, à peine


# La rugosité du contact est un tirage au sort : chaque pièce garde SA graine (choisie parmi 80 en comparant le spectre mesuré
# au timbre voulu). D'une variante à l'autre ne bougent que la hauteur, le poids des modes (1 dB), l'écart butée-verrou et le rebond.
G_POUSSE, G_VERROU, G_BUTEE = 27, 6, 31


def poussoir(g, h=1.0, piece=None):
    """Le pouce : clic mat, court, sans résonance."""
    r = o.alea(piece or G_POUSSE)
    p = o.Piste(0.06)
    p.poser(o.frappe(o.varier(POUSSOIR, o.alea(g)), 0.05, r, .00022, 0.35, hauteur=h), 0, 1.0, "modes")
    p.poser(o.tic_bruit(r, 900, 4500, .0005), 0, 0.35, "pointe")
    p.poser(o.masse(340 * h, 240 * h, .006, 0.05), 0, 0.15, "masse")
    return o.tasser(p.x, 5)


def ressort(g, d, f0, f1, monte=True):
    """Le ressort et la lame dans son canal. Les spires sonnent en partiels serrés qui glissent ensemble ; la lame frotte."""
    r = o.alea(g)
    n = o.N(d)
    u = np.arange(n) / n
    f = f0 * (f1 / f0) ** (u ** (1.25 if monte else 0.8))
    ph = 2 * np.pi * np.cumsum(f) / o.SR
    y = np.zeros(n)
    for k, a in ((1.0, 1.0), (1.47, 0.62), (2.09, 0.50), (2.83, 0.34), (3.71, 0.20)):
        y += a * np.sin(k * ph + r.uniform(0, 6.28) + 0.9 * np.sin(2 * np.pi * 210 * u * d * k + r.uniform(0, 6.28)))
    env = (0.25 + 0.75 * u ** 1.3) if monte else (1.0 - 0.55 * u)
    env = env * np.clip(u / 0.10, 0, 1) * np.clip((1 - u) / 0.04, 0, 1)
    c0, c1 = (1500, 4200) if monte else (3800, 1500)
    b = o.bruit_mobile(r, d, lambda t: c0 * (c1 / c0) ** min(max(t / d, 0), 1), 0.8, fen=512, pas=64)
    return o.norm(o.norm(y * env) * 0.85 + o.norm(b * env) * 0.50)


def vibre(g, h=1.0, f=640):
    """Le ressort libéré frémit encore : « dzin » minuscule, très court."""
    r = o.alea(g)
    t = o.T(0.12)
    y = np.zeros_like(t)
    for k, a in ((1.0, 1.0), (1.51, 0.7), (2.17, 0.5), (3.02, 0.3)):
        y += a * np.sin(2 * np.pi * f * h * k * t + 1.6 * np.sin(2 * np.pi * 43 * h * t) + r.uniform(0, 6.28))
    return o.norm(y * (1 - np.exp(-t / .002)) * np.exp(-t / .020))


def verrou(g, h=1.0, d=0.165, piece=None):
    """La butée, puis le verrou qui tombe derrière : « k-lac », et tout ce qui sonne après."""
    r, v = o.alea(piece or G_VERROU), o.alea(g)
    M = o.varier(VERROU, v)
    e = 0.0042 + v.uniform(-0.0004, 0.0004)
    c = o.Piste(d)
    for t, a, hh, ct in ((0.0, 1.0, 1.0, .00012), (e, 0.66, 1.055, .00010)):
        c.poser(o.frappe(M, 0.15, r, ct, 0.5, hauteur=h * hh), t, a, "verrou")
        c.poser(o.tic_bruit(r, 1300, 7000, .00032), t, 0.40 * a, "pointe")
    c.poser(o.tic_bruit(r, 380, 1700, .0028, 0.03), 0, 0.28, "épaisseur")
    c.poser(o.masse(238 * h, 180 * h, .0130), 0, 0.25, "masse")
    c.poser(o.frappe(AIGUILLE, 0.13, r, .00010, 0.3, hauteur=h), e, 0.085, "aiguille")
    c.poser(vibre(g + 3, h), 0.006, 0.075, "ressort qui frémit")
    c.poser(o.frappe(M[2:], 0.08, r, .00018, 0.3, hauteur=h * 1.04, duree=0.7), 0.0168 + v.uniform(-0.001, 0.001), 0.13, "rebond")
    return o.tasser(c.x, 6), c


def butee(g, h=1.0, d=0.14, piece=None):
    """La lame rentrée tape le fond du manche, un petit deuxième contact, puis plus rien."""
    r, v = o.alea(piece or G_BUTEE), o.alea(g)
    M = o.varier(BUTEE, v)
    e = 0.0055 + v.uniform(-0.0005, 0.0005)
    c = o.Piste(d)
    for t, a, hh, ct in ((0.0, 1.0, 1.0, .00034), (e, 0.42, 1.06, .00030)):
        c.poser(o.frappe(M, 0.13, r, ct, 0.28, hauteur=h * hh), t, a, "butée")
        c.poser(o.tic_bruit(r, 700, 3400, .0007), t, 0.30 * a, "pointe")
    c.poser(o.masse(222 * h, 152 * h, .0125), 0, 0.30, "masse")
    c.poser(o.paume(r, 0.07, .008, 220, 1000), 0.0003, 0.24, "fond du manche")
    c.poser(vibre(g + 3, h * 0.82), 0.005, 0.050, "ressort qui frémit")
    c.poser(o.frappe(M, 0.07, r, .0005, 0.2, hauteur=h * 1.03, duree=0.7), 0.0175 + v.uniform(-0.001, 0.001), 0.10, "rebond")
    return o.tasser(c.x, 6), c


def qd_sort(v):
    h, g = HAUTEUR[v], 1000 + 50 * v
    I = INSTANTS["QD_Sort_%d" % v]
    p = o.Piste(DUREES["QD_Sort_%d" % v])
    p.poser(poussoir(g + 1, h), I["poussoir"], 0.40, "poussoir")
    V = I["VERROU"]
    p.poser(ressort(g + 2, V - I["ressort"], 620 * h, 2050 * h), I["ressort"], 0.23, "ressort")
    y, p.detail = verrou(g, h, DUREES["QD_Sort_%d" % v] - V)
    p.poser(y, V, 1.0, "VERROU")
    return p


def qd_rentre(v):
    h, g = HAUTEUR[v], 2000 + 50 * v
    I = INSTANTS["QD_Rentre_%d" % v]
    p = o.Piste(DUREES["QD_Rentre_%d" % v])
    p.poser(poussoir(g + 1, h * 0.93), I["poussoir"], 0.38, "poussoir")
    B = I["BUTEE"]
    p.poser(ressort(g + 2, B - I["ressort"], 1750 * h, 600 * h, False), I["ressort"], 0.21, "ressort")
    y, p.detail = butee(g, h, DUREES["QD_Rentre_%d" % v] - B)
    p.poser(y, B, 0.92, "BUTÉE")
    return p


def swish(v):
    """Une aiguille fend l'air : plus fin que le Classic (moins de grave, un filet plus haut), mais pas plus fort."""
    nom = "QD_Swish_%d" % v
    d, s = DUREES[nom], INSTANTS[nom]["sommet"]
    r = o.alea(3000 + 10 * v)
    n = o.N(d)
    fc = (880, 820)[v - 1]
    p = o.Piste(d)
    forme = o.cloche(n, s, s * 0.98, (0.026, 0.030)[v - 1])
    corps = o.bruit_mobile(r, d, lambda t: fc * (0.62 + 0.38 * min(max(t / s, 0), 1)) * max(0.60, np.exp(-max(t - s, 0) / 0.16)), 0.42, 0.22)
    p.poser(o.regler_forme(corps, forme), 0, 1.0, "corps")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 1700, 3600, 0.4), forme), 0, 0.045, "présence")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 5000, 11500, 0.4), o.cloche(n, s * 0.95, s * 0.9, 0.030)), 0, 0.66, "filet")
    fin = o.regler_forme(o.bande(r.standard_normal(n), 700, 2200, 0.4), o.cloche(n, s + 0.05, 0.05, 0.060))
    p.poser(fin, 0, 0.055, "traînée")
    return p


def roule():
    """Le manche roule dans la main : métal poli contre peau, et le relief des volutes qui passe sous les doigts."""
    d, s = DUREES["QD_Roule"], INSTANTS["QD_Roule"]["sommet"]
    r = o.alea(4001)
    n = o.N(d)
    p = o.Piste(d)
    forme = o.cloche(n, s, s * 0.98, 0.058)
    p.poser(o.regler_forme(o.bruit_mobile(r, d, lambda t: 900 + 700 * np.exp(-((t - s) / 0.07) ** 2), 1.0), forme), 0, 1.0, "frottement")
    p.poser(o.regler_forme(o.bande(r.standard_normal(n), 2600, 5200, 0.4), forme), 0, 0.12, "métal")
    for i in range(11):
        t = 0.03 + 0.019 * i + r.uniform(-0.004, 0.004)
        a = float(np.interp(t, np.arange(n) / o.SR, forme))
        p.poser(o.frappe(POUSSOIR, 0.03, r, .0005, 0.2, hauteur=r.uniform(0.85, 1.15), duree=0.8), t, 0.30 * a * r.uniform(0.5, 1), "volutes")
    return p


SONS = {}
for _v in (1, 2, 3):
    SONS["QD_Sort_%d" % _v] = lambda v=_v: qd_sort(v)
for _v in (1, 2, 3):
    SONS["QD_Rentre_%d" % _v] = lambda v=_v: qd_rentre(v)
SONS.update({"QD_Swish_1": lambda: swish(1), "QD_Swish_2": lambda: swish(2), "QD_Roule": roule})

# ============================================================ NIVEAUX : jeu = sonie voulue en jeu (plus forte fenêtre de fen s, réglage des effets à 1)
JEU = {"QD_Sort_1": (-17.0, .1), "QD_Sort_2": (-17.0, .1), "QD_Sort_3": (-17.0, .1), "QD_Rentre_1": (-18.5, .1), "QD_Rentre_2": (-18.5, .1),
       "QD_Rentre_3": (-18.5, .1), "QD_Swish_1": (-19.6, .1), "QD_Swish_2": (-19.6, .1), "QD_Roule": (-31.0, .1)}
# dans une même famille, le même volume pour les trois variantes : c'est le fichier qui est réglé
FICHIER = {"QD_Sort": -14.6, "QD_Rentre": -15.0}


def fabriquer(nom):
    p = SONS[nom]()
    x = o.salle(p.x, o.alea(5000 + sum(map(ord, nom))), envoi=0.05)
    fam = nom[:-2]
    if fam in FICHIER:
        return o.finir(x, FICHIER[fam], .1, crete=-0.8, queue=0.03, pointes=2.0), p
    return o.finir(x, crete=-3.0, hi=12500 if "Swish" in nom else 9500, queue=0.05), p


def volume(nom, x):
    cible, fen = JEU[nom]
    return float(np.round(o.lin(cible - (FICHIER.get(nom[:-2]) or o.sonie_max(x, fen))), 2))


def ecrire_md():
    noms = list(SONS)
    T, D, pa, ps, hasard = o.tableau(noms, ICI, INSTANTS, volume, JEU)
    L = ["# Sons du QUICKDRAW", ""] + o.ENTETE + ["", "## Niveaux", ""] + T \
        + ["", "Quand les lancer : `QD_Sort` 0,055 s avant que la lame se verrouille à l'écran ; `QD_Rentre` 0,060 s avant la butée. Sortie : `QD_Sort` à"
           " 0,105 s. Coup 1 : `QD_Swish_1` à 0,187 s, `QD_Sort` à 0,585 s. Coup 2 : `QD_Swish_2` à 0,189 s. `QD_Roule` 0,12 s avant le milieu du roulé.",
           "Dans les attentes, multiplier le volume par 0,35 ; dans l'inspection, par 0,85 (on l'entend en boucle).", "",
           "## Référence : le Classic", ""] + o.tableau_classic() \
        + ["", "## Équité des coups dans l'air", ""] + o.tableau_swishs(("QD_Swish_1", "QD_Swish_2"), ICI, volume) \
        + ["", "## Instants", "", "Pire écart : attaque %.0f ms (%s), sommet de souffle %.0f ms (%s). Un instant tiré au hasard tomberait juste (à 5 ms) %.0f fois sur 100." % (*pa, *ps, hasard), ""] + D + [""]
    open(os.path.join(ICI, "SONS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("SONS.md : pire attaque %.0f ms (%s), pire sommet %.0f ms (%s)" % (*pa, *ps))


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x, p = fabriquer(nom)
        o.ecrire(os.path.join(ICI, nom + ".wav"), x)
        x = o.lire(os.path.join(ICI, nom + ".wav"))
        o.image(x, os.path.join(ICI, nom + ".png"), list(INSTANTS[nom].values()))
        si = o.sifflement(x)
        print("%-12s %.2f s crete %5.1f rms %6.1f smax100 %6.1f smax400 %6.1f | <200 %3.0f 200-1k %3.0f 1-2.5k %3.0f 2.5-5k %3.0f 5-8k %3.0f >8k %5.2f %% centre %4.0f | siffl %2.0f dB %4.0f Hz %.3f s | volume %.2f"
              % (nom, len(x) / o.SR, o.db(abs(x).max()), o.db(np.sqrt(np.mean(x ** 2))), o.sonie_max(x), o.sonie_max(x, .4), o.part(x, 0, 200),
                 o.part(x, 200, 1000), o.part(x, 1000, 2500), o.part(x, 2500, 5000), o.part(x, 5000, 8000), o.part(x, 8000, 22050), o.centre(x), *si, volume(nom, x)))
        print("      attaques à l'aveugle : " + "  ".join("%.3f(%.0f)" % a for a in o.attaques(x, 300, 9000)))
        if "--couches" in sys.argv:
            print(p.bilan())
            if hasattr(p, "detail"):
                print("      -- le verrou / la butée"), print(p.detail.bilan())
    if all(os.path.exists(os.path.join(ICI, n + ".wav")) for n in SONS):
        ecrire_md()
