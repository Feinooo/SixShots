"""
SIX SHOTS — sons de l'OUVERTURE DES CAISSES, LOBBY v4 (2026-12-12, agent OUVERTURE).

Faits maison (numpy), aucun enregistrement, rien copié d'un autre jeu, d'un clip ou d'un artiste. Mêmes outils et même
gamme (ré majeur : ré fa# la, la « signature » du lobby) que les 26 sons du lobby et les 5 de la v3 : on importe
audio/lobby_sons.py (sans le modifier) sous un autre nom.
Sortie : ce dossier (audio/lobby_v4/ouverture/<nom>.wav + .png de la forme d'onde) et SONS.md (mesures DANS les fichiers).

  LB_Caisse_Declic  « la serrure cède » : cli-clac sec à 0,000 / 0,045, puis une inspiration qui monte jusqu'à 0,30 et
                    s'arrête net : le jeu le lance 0,30 s AVANT le CLAC du couvercle (RARE et plus) ; le CLAC de
                    LB_Caisse_Ouverture prend le relais pile à la fin de l'inspiration
  LB_Lot_Pieces     un lot de PIÈCES sort de la caisse : « tching » doré à 0,000 puis une cascade de pièces sur un tas
  LB_Lot_XP         un lot d'XP : petit arpège qui grimpe (ré fa# la ré) et accord scintillant à 0,200 (énergie, éclat)
  LB_Lot_Caisse     une CAISSE gagnée : elle file vers le stock (souffle), se pose (« toc » de bois à 0,120, loquet),
                    puis « ta-da » (la 0,200 -> ré 0,300)
  LB_Recap_Carte    une carte du récapitulatif d'OPEN ALL qui se retourne : petit « swish » + claquement doux à 0,080

Lancer :  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/lobby_v4/ouverture/ouverture_v4_sons.py
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lobby_sons_outils", os.path.join(ICI, "..", "..", "lobby_sons.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)

hq, bs, ws = ls.hq, ls.bs, ls.ws
SR, N, Mix = ls.SR, ls.N, ls.Mix
piste, poser, bande, bruit, norm = ls.piste, ls.poser, ls.bande, ls.bruit, ls.norm
graine, f_ = ls.graine, ls.f_

SORTIE = ICI


# ---------------- DÉCLIC (0,42 s) : la serrure cède. « cli » (petit loquet, aigu) à 0,000, « clac » (plus plein) à
# 0,045, un « ting » très doux (la aigu) ; puis une INSPIRATION (souffle qui grossit, bande qui monte, petit « vwoum »
# grave dessous) de 0,05 à 0,30, coupée net : c'est le silence plein d'attente juste avant le CLAC du couvercle.
DECLIC = {"cli": 0.000, "clac": 0.045, "inspiration": (0.05, 0.30), "d": 0.42}


def caisse_declic():
    D = DECLIC
    d = D["d"]
    out = Mix(d)
    graine(9101)
    cli = piste(0.12)
    poser(cli, ls.etincelle(1600, 8500, 0.0004), 0, 0.8)
    poser(cli, ls.resonance(ls.LOQUET, 0.07, 0.55, hauteur=1.18), 0.0002, 0.7)
    poser(cli, ls.mat(400, 2600, 0.003), 0, 0.35)
    out(norm(cli), D["cli"], 0.55)
    out(ls.clac_loquet(9102), D["clac"], 0.80)                                             # le pêne saute
    out(ls.coup_caisse(9103, 0.35, 0.25), D["clac"] + 0.002, 0.22)                         # la caisse frémit
    out(hq.glock(f_("A6"), 0.35, 0.10, g=9104, maillet=0.25), D["clac"] + 0.004, 0.10)     # petite lueur
    a, b = D["inspiration"]
    asp = ls.aspiration(9110, b - a, 420.0, 3800.0)                                       # on retient son souffle
    out(asp, a, 0.52)
    nb = N(b - a)
    graine(9111)
    frot = bande(bruit(b - a), 2600, 7000, 0.3) * np.linspace(0.0, 1.0, nb) ** 2.4          # l'air qui siffle un peu
    out(norm(frot), a, 0.05)
    out.x = ls.coupe(out.x, b + 0.02, 0.025)
    return out


# ---------------- LOT DE PIÈCES (1,00 s) : « tching » doré (la + ré + fa# aigus) à 0,000, cascade de 16 pièces qui
# tombent sur un tas (0,04 -> 0,70, de plus en plus serrées puis qui s'espacent), le tas qui bouge, paillettes.
PIECES = {"tching": 0.000, "pieces": (0.040, 0.700), "n": 16, "d": 1.00}


def lot_pieces():
    P = PIECES
    d = P["d"]
    out = Mix(d)
    tc = P["tching"]
    out(ls.note_cloche("A6", d - tc, 0.26, 9201, 1.1, 0.0, 0.35, 0.5), tc, 0.55)
    out(ls.note_cloche("D7", d - tc, 0.30, 9202, 1.1, 0.0, 0.30, 0.5), tc + 0.003, 0.55)
    out(ls.note_cloche("F#7", d - tc, 0.22, 9203, 1.0, 0.0, 0.20, 0.3), tc + 0.006, 0.26)
    out(ls.eclat_lumiere(9204, 0.30, 0.35), tc, 0.16)
    a, b = P["pieces"]
    n = P["n"]
    graine(9210)
    chutes = []
    for k in range(n):
        u = k / (n - 1)
        t = a + (b - a) * (0.55 * u + 0.45 * u ** 2.2)
        if k:
            t += float(ls.R().uniform(-0.007, 0.007))
        chutes.append((t, (0.70 + 0.30 * float(ls.R().random())) * (1 - 0.5 * u)))
    out(ls.pieces(9220, chutes, d=d), 0, 0.80)
    nb = N(b - a + 0.1)
    graine(9215)
    out(norm(bande(bruit(b - a + 0.1), 2200, 6500, 0.3) * np.hanning(nb)), a, 0.035)                 # le tas frémit
    out(ls.paillettes(9230, d - 0.05, 8, 0.16, 0.02, accorde=0.9), 0.02, 0.09)
    return out


# ---------------- LOT D'XP (1,00 s) : souffle qui monte (0,00 -> 0,20), arpège ré fa# la ré (0,00 -> 0,15), ACCORD
# scintillant à 0,200 (cloches ré fa# la + trémolo de lames très aigu qui chatoie), petite « énergie » électrique.
XP = {"arpege": (0.000, 0.150), "accord": 0.200, "d": 1.00}


def lot_xp():
    X = XP
    d = X["d"]
    out = Mix(d)
    ta = X["accord"]
    out(ls.coupe(ls.riser(9301, ta, 600.0, 5200.0), ta, 0.015), 0, 0.22)                  # ça monte
    a, b = X["arpege"]
    gl, _ = ls.montee_notes(9310, ("D6", "F#6", "A6", "D7"), a, b, 0.9, d, 0.10, 0.45, 0.85, 0.25)
    out(gl, 0, 0.50)
    ls.accord_cloches(out, ta, ("D7", "F#7", "A7"), d, 0.40, 9320, 0.42, 1.15, 0.0, 0.003)
    tr, _ = ls.trille(9330, ("A7", "D8"), ta + 0.02, d - 0.25, 12, 1.08, d, 0.06, 0.55, 0.10, 0.10)
    out(tr, 0, 0.16)                                                                       # ça chatoie
    out(ls.eclat_lumiere(9340, 0.45, 0.5), ta, 0.20)
    out(ls.paillettes(9350, d - ta, 12, 0.0, 0.02, accorde=0.9, uniforme=True, decroit=0.9), ta, 0.12)
    return out


# ---------------- LOT CAISSE (0,90 s) : la caisse file vers le stock (souffle qui descend, 0,00 -> 0,11), se pose
# (« toc » de bois à 0,120, ferrures, loquet qui cliquette), puis « ta-da » en cloches (la 0,200 -> ré 0,300).
CAISSE = {"souffle": (0.00, 0.11), "toc": 0.120, "ta": 0.200, "da": 0.300, "d": 0.90}


def lot_caisse():
    K = CAISSE
    d = K["d"]
    out = Mix(d)
    a, b = K["souffle"]
    out(ls.souffle_bref(9401, b - a + 0.04, 2400, 3000, 700, 0.35, 0.15), a, 0.30)
    out(ls.coup_caisse(9402, 0.9), K["toc"], 0.80)
    graine(9403)
    out(norm(ls.resonance(ls.LOQUET, 0.08, 0.5, hauteur=1.04)), K["toc"] + 0.022, 0.22)
    out(ls.note_cloche("A5", d - K["ta"], 0.30, 9410, 1.0, 0.15, 0.25, 0.35), K["ta"], 0.50)
    out(ls.note_cloche("D6", d - K["da"], 0.42, 9411, 1.05, 0.10, 0.25, 0.40), K["da"], 0.62)
    out(hq.glock(f_("F#7"), min(0.6, d - K["da"]), 0.12, g=9412, maillet=0.2), K["da"] + 0.004, 0.14)
    out(ls.paillettes(9420, d - K["da"], 8, 0.12, 0.02, accorde=0.9), K["da"], 0.10)
    return out


# ---------------- CARTE DU RÉCAPITULATIF (0,24 s) : « swish » court (bande qui monte puis retombe, sommet ~0,06),
# claquement doux de la carte posée à 0,080 (pop + petite lame ré aigu). Le jeu le rejoue un peu plus aigu à chaque
# carte (PlaybackSpeed 0,95 -> 1,15).
CARTE = {"swish": (0.000, 0.10), "pose": 0.080, "d": 0.24}


def recap_carte():
    K = CARTE
    d = K["d"]
    out = Mix(d)
    a, b = K["swish"]
    out(ls.souffle_bref(9501, b - a + 0.03, 900, 3800, 1500, 0.55, 0.05), a, 0.55)
    out(ls.pop(9502, 360.0, 1150.0, 0.12), K["pose"], 0.60)
    out(hq.glock(f_("D7"), 0.15, 0.05, g=9503, maillet=0.3), K["pose"] + 0.003, 0.16)
    return out


NIVEAUX = {
    # même échelle que les sons du lobby (M400, tous joués au même Volume 0,6 au départ ; le jeu dose ensuite)
    "LB_Caisse_Declic": dict(cible=-16.0, piece=ls.PIECE_SALLE, queue=0.03, satur=1.1, drive_max=4.0, hp=90.0),
    "LB_Lot_Pieces": dict(cible=-12.5, piece=ls.PIECE_SALLE, queue=0.12),
    "LB_Lot_XP": dict(cible=-12.5, piece=ls.PIECE_GRANDE, queue=0.20),
    "LB_Lot_Caisse": dict(cible=-12.5, piece=ls.PIECE_SALLE, queue=0.18, satur=1.1),
    "LB_Recap_Carte": dict(cible=-20.0, piece=ls.PIECE_UI, queue=0.04),
}
SONS = {
    "LB_Caisse_Declic": caisse_declic,
    "LB_Lot_Pieces": lot_pieces,
    "LB_Lot_XP": lot_xp,
    "LB_Lot_Caisse": lot_caisse,
    "LB_Recap_Carte": recap_carte,
}
DESCRIPTIONS = {
    "LB_Caisse_Declic": "La serrure cède : cli à 0,000, CLAC à 0,045, inspiration qui monte (max ~0,27) et s'arrête net à ~0,30. "
                        "À lancer 0,30 s AVANT le CLAC de LB_Caisse_Ouverture (RARE et plus).",
    "LB_Lot_Pieces": "Lot de pièces : tching doré à 0,000, cascade de 16 pièces 0,04 -> 0,70. Joué quand les pièces "
                     "s'envolent vers le compteur.",
    "LB_Lot_XP": "Lot d'XP : arpège ré fa# la ré 0,00 -> 0,15, ACCORD scintillant à 0,200 (attaque mesurée ~0,215).",
    "LB_Lot_Caisse": "Caisse gagnée : souffle 0,00 -> 0,11, toc de bois à 0,120, ta (la) 0,200, da (ré) 0,300.",
    "LB_Recap_Carte": "Carte du récapitulatif : swish 0,00 -> 0,10, claquement doux à 0,080. PlaybackSpeed 0,95 -> 1,15.",
}


def evenements():
    A = ls.A
    return {
        "LB_Caisse_Declic": [A("cli", DECLIC["cli"], (1500, 8000)), A("CLAC", DECLIC["clac"], (1500, 8000), premiere=False),
                             ("Z", "inspiration", 0.12, DECLIC["inspiration"][1], (500, 3000))],
        "LB_Lot_Pieces": [A("tching", PIECES["tching"], (1200, 6000)),
                          ("Z", "cascade de pièces", PIECES["pieces"][0], PIECES["pieces"][1], (1500, 5000))],
        "LB_Lot_XP": [A("1re note de l'arpège (ré)", XP["arpege"][0], (1000, 1400)),
                      A("ACCORD", XP["accord"], (2200, 4000), premiere=False)],
        "LB_Lot_Caisse": [A("toc de bois", CAISSE["toc"], (150, 2500), premiere=False),
                          A("ta (la)", CAISSE["ta"], (800, 1000), premiere=False),
                          A("da (ré)", CAISSE["da"], (1100, 1300), premiere=False)],
        "LB_Recap_Carte": [("M", "swish", 0.06, (800, 5000), 0.05), A("pose", CARTE["pose"], (300, 3000), premiere=False)],
    }


ls.evenements = evenements                # ls.mesurer lit les instants prévus ici


def fabriquer(nom):
    m = SONS[nom]()
    return ls.finaliser(m.x if isinstance(m, Mix) else m, nom, **NIVEAUX[nom])


def ecrire_sons_md():
    L = ["# Sons de l'OUVERTURE DES CAISSES (LOBBY v4) — synthèse : audio/lobby_v4/ouverture/ouverture_v4_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy, outils de audio/lobby_sons.py), aucun enregistrement.",
         "Instants MESURÉS dans les .wav (même méthode que audio/lobby/SONS.md). M400 = sonie momentanée maximale.",
         "Tous se jouent par S.son (Volume 0,6 x volume des effets) comme les autres LB_ ; le jeu dose ensuite le",
         "volume selon la rareté (Ouverture.lua, table DOSAGE).", ""]
    ecarts = []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = bs.lire_wav(chemin)
        c, r, r150, mm, so, ri, centre, hf8, hf10, bas = ls.ligne_mesures(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS ; **M400 %.1f** (cible %.1f) ; sonie %.1f ; "
                 "richesse %d ; centre %d Hz ; > 8 kHz %.2f %% ; < 150 Hz %.1f %%"
                 % (len(x) / SR, c, r, mm, NIVEAUX[nom]["cible"], so, ri, centre, hf8, bas))
        L.append("- " + DESCRIPTIONS[nom])
        lignes, ec = ls.mesurer(nom, x)
        L += lignes
        ecarts += ec
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150, mm, so, ri, centre, hf8, hf10, bas = ls.ligne_mesures(x)
        print("%-18s %.2f s crête %5.1f M400 %5.1f (cible %5.1f) centre %4d >8k %.2f%% <150 %.1f%% bords %.4f/%.4f "
              "limiteur %.1f dB" % (nom, len(x) / SR, c, mm, NIVEAUX[nom]["cible"], centre, hf8, bas, abs(x[0]),
                                    abs(x[-1]), ls.DRIVE.get(nom, 0.0)))
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.015:
            print("  ÉCART %s / %s : prévu %.3f, mesuré %.3f" % (nom, lib, t, tm))
