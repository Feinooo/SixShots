"""
SIX SHOTS — sons de l'OUVERTURE DES CAISSES, LOBBY v3 (2026-12-12, agent OUVERTURE).

Faits maison (numpy), aucun enregistrement, rien copié d'un autre jeu. Mêmes outils et même gamme (ré majeur) que
les 26 sons du lobby : on importe audio/lobby_sons.py (sans le modifier) sous un autre nom.
Sortie : audio/lobby_v3/ouverture/<nom>.wav (+ .png de la forme d'onde) et SONS.md (mesures dans les fichiers).

  LB_Caisse_Choc     une secousse de la caisse (le jeu en enchaîne 3 à 8, de plus en plus fortes et serrées)
  LB_Caisse_Tension  la tension qui monte sous les secousses (2,8 s ; le jeu la coupe au CLAC de l'ouverture :
                     plus la caisse est rare, plus elle dure et plus elle monte haut)
  LB_Fente_Note      le « ting » de la lumière qui fuit par la fente (un la) ; le jeu le rejoue plus aigu à chaque
                     secousse (PlaybackSpeed : la, si, do#, ré, mi, fa#, la de la gamme de ré majeur)
  LB_Caisse_Pop      une caisse qui saute vite (ouverture des 5 caisses d'un coup)
  LB_Texte_Pop       petit « pop » doux d'un texte ou d'une carte qui tombe

Lancer :  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I audio/lobby_v3/ouverture_sons.py
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lobby_sons_outils", os.path.join(ICI, "..", "lobby_sons.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)

hq, bs, ws = ls.hq, ls.bs, ls.ws
SR, N, Mix = ls.SR, ls.N, ls.Mix
piste, poser, bande, bruit, norm = ls.piste, ls.poser, ls.bande, ls.bruit, ls.norm
graine, f_ = ls.graine, ls.f_

SORTIE = os.path.join(ICI, "ouverture")
os.makedirs(SORTIE, exist_ok=True)


# ---------------- SECOUSSE (0,42 s) : coup principal à 0,000 (la caisse retombe), loquet qui cliquette, la lumière
# qui s'échappe (petit éclat clair + 4 paillettes). Le jeu la joue de plus en plus fort et un peu plus aigu.
CHOC = {"coup": 0.000, "d": 0.42}


def caisse_choc():
    d = CHOC["d"]
    out = Mix(d)
    out(ls.secousse(8001, 0.85), CHOC["coup"], 1.0)
    out(ls.eclat_lumiere(8002, 0.30, 0.30), 0.004, 0.10)
    out(ls.paillettes(8003, 0.30, 4, 0.06, 0.0, accorde=0.9), 0.010, 0.07)
    return out


# ---------------- TENSION (2,80 s) : souffle qui monte en grossissant, grondement grave qui enfle, roulement de
# glockenspiel qui se resserre, nappe douce qui s'ouvre. Pas d'attaque : elle naît du silence. Coupée par le jeu.
TENSION = {"d": 2.80}


def caisse_tension():
    d = TENSION["d"]
    out = Mix(d)
    n = N(d)
    u = np.linspace(0, 1, n)
    graine(8101)
    out(norm(ws.montee(d, 280, 4800, 1.0)), 0, 0.30)                                        # souffle qui monte
    graine(8102)
    out(norm(bande(bruit(d), 60, 260, 0.3) * u ** 2.2), 0, 0.22)                           # le sol gronde
    tr, _ = ls.trille(8110, ("A6", "D7"), 0.10, d - 0.10, 34, 0.90, d, 0.09, 0.08, 0.55, 0.12)
    out(tr, 0, 0.30)                                                                        # roulement qui serre
    nap = ls.nappe(("D5", "A5", "D6"), d, att=1.9, tenue=0.8, rel=0.1, g=8120, coupure=2600)
    out(nap * np.linspace(0.3, 1.0, len(nap)), 0, 0.16)                                    # la magie s'éveille
    out(ls.paillettes(8130, d, 22, 0.0, 0.6, accorde=0.8, uniforme=True, decroit=-0.8), 0, 0.10)
    out.x = ls.coupe(out.x, d - 0.005, 0.04)
    return out


# ---------------- TING DE LA FENTE (0,90 s) : un la (A5) en cloche + lame, attaque à 0,000. Filtré sous 4,5 kHz :
# rejoué jusqu'à 2 fois plus vite (une octave), il ne dépasse pas ~9 kHz.
FENTE = {"note": 0.000, "d": 0.90}


def fente_note():
    d = FENTE["d"]
    out = Mix(d)
    out(ls.note_cloche("A5", d, 0.30, 8201, 1.1, 0.10, 0.30, 0.40), FENTE["note"], 0.9)
    out(ls.note_cloche("A6", d, 0.14, 8202, 0.9, 0.0, 0.20, 0.0), 0.002, 0.16)            # harmonique claire
    out.x = bande(out.x, 0, 4500, 0.2)
    return out


# ---------------- POP D'UNE CAISSE DU LOT (0,60 s) : CLAC du loquet à 0,000, bouchon qui saute, petit éclat de
# lumière, trois notes qui montent (ré, fa#, la) ; plus court et plus léger que LB_Caisse_Ouverture.
POP = {"clac": 0.000, "notes": (0.020, 0.110), "d": 0.60}


def caisse_pop():
    d = POP["d"]
    out = Mix(d)
    out(ls.clac_loquet(8301), POP["clac"], 0.75)
    out(ls.pop(8302, 300.0, 1100.0, 0.14), 0.004, 0.55)
    out(ls.coup_caisse(8303, 0.5), 0.010, 0.30)
    out(ls.eclat_lumiere(8304, 0.40, 0.50), 0.020, 0.22)
    t0, t1 = POP["notes"]
    gl, _ = ls.montee_notes(8310, ("D6", "F#6", "A6"), t0, t1, 0.9, d, 0.14, 0.40, 0.70, 0.3)
    out(gl, 0, 0.32)
    out(ls.paillettes(8320, d - 0.05, 6, 0.10, 0.03, accorde=0.9), 0.03, 0.08)
    return out


# ---------------- POP D'UN TEXTE (0,20 s) : bulle douce qui grimpe + une petite lame (ré aigu), attaque à 0,000.
TEXTE = {"pop": 0.000, "d": 0.20}


def texte_pop():
    d = TEXTE["d"]
    out = Mix(d)
    out(ls.pop(8401, 420.0, 1350.0, 0.15), TEXTE["pop"], 1.0)
    out(hq.glock(f_("D7"), 0.18, 0.06, g=8402, maillet=0.25), 0.004, 0.22)
    return out


NIVEAUX = {
    # même échelle que les sons du lobby (M400, tous joués au même Volume 0,6 au départ)
    "LB_Caisse_Choc": dict(cible=-15.0, piece=ls.PIECE_SALLE, queue=0.08, satur=1.2, drive_max=5.0, hp=100.0),
    "LB_Caisse_Tension": dict(cible=-17.0, piece=ls.PIECE_SALLE, queue=0.05, drive_max=3.0, hp=60.0),
    "LB_Fente_Note": dict(cible=-17.0, piece=ls.PIECE_SALLE, queue=0.15),
    "LB_Caisse_Pop": dict(cible=-13.5, piece=ls.PIECE_SALLE, queue=0.12, satur=1.2),
    "LB_Texte_Pop": dict(cible=-21.0, piece=ls.PIECE_UI, queue=0.04),
}
SONS = {
    "LB_Caisse_Choc": caisse_choc,
    "LB_Caisse_Tension": caisse_tension,
    "LB_Fente_Note": fente_note,
    "LB_Caisse_Pop": caisse_pop,
    "LB_Texte_Pop": texte_pop,
}
DESCRIPTIONS = {
    "LB_Caisse_Choc": "Une secousse : coup de bois à 0,000, rebond et loquet dans les 80 ms, petit éclat de lumière. "
                      "À jouer sur chaque secousse (Volume 0,6 x 0,55 -> 1,0 ; PlaybackSpeed 0,96 -> 1,10).",
    "LB_Caisse_Tension": "Tension : souffle + grondement + roulement qui se resserre, tout monte du silence jusqu'à "
                         "2,8 s. Lancée à la 1re secousse, coupée (fondu 60 ms) au CLAC de l'ouverture.",
    "LB_Fente_Note": "Ting de la lumière qui fuit (la, A5) à 0,000. PlaybackSpeed 1 ; 1,122 ; 1,260 ; 1,335 ; "
                     "1,498 ; 1,682 ; 2,0 = la, si, do#, ré, mi, fa#, la (ré majeur).",
    "LB_Caisse_Pop": "Une caisse du lot qui saute : CLAC à 0,000, notes ré-fa#-la de 0,020 à 0,110.",
    "LB_Texte_Pop": "Pop doux d'un texte / d'une carte qui tombe, attaque à 0,000.",
}


def evenements():
    A = ls.A
    return {
        "LB_Caisse_Choc": [A("coup de la caisse", CHOC["coup"], (150, 3000))],
        "LB_Caisse_Tension": [("Z", "montée", 0.0, TENSION["d"], (150, 6000))],
        "LB_Fente_Note": [A("ting", FENTE["note"], (600, 5000))],
        "LB_Caisse_Pop": [A("CLAC", POP["clac"], (1500, 8000)), A("1re note (ré)", POP["notes"][0], (1000, 1400),
                                                                 premiere=False)],
        "LB_Texte_Pop": [A("pop", TEXTE["pop"], (300, 3000))],
    }


ls.evenements = evenements                # ls.mesurer lit les instants prévus ici


def fabriquer(nom):
    m = SONS[nom]()
    return ls.finaliser(m.x if isinstance(m, Mix) else m, nom, **NIVEAUX[nom])


def ecrire_sons_md():
    L = ["# Sons de l'OUVERTURE DES CAISSES (LOBBY v3) — synthèse : audio/lobby_v3/ouverture_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy, outils de audio/lobby_sons.py), aucun enregistrement.",
         "Instants MESURÉS dans les .wav (même méthode que audio/lobby/SONS.md). M400 = sonie momentanée maximale.",
         "Tous se jouent par S.son (Volume 0,6 x volume des effets) comme les autres LB_ ; le jeu fait varier",
         "Volume et PlaybackSpeed de Choc et de Fente_Note pour la montée.", ""]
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
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (prévu %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
