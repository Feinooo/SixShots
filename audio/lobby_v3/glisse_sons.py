# -*- coding: utf-8 -*-
"""
SIX SHOTS (« SixShot Revolvers ») — LOBBY v3 : les 3 sons de la GLISSADE « PINGOUIN » du lobby
(src/StarterPlayerScripts/ClientLobby/Glisse.lua). Faits ici, de zéro : synthèse numpy maison, aucun enregistrement,
aucun son repris d'un jeu, d'un clip ou d'un artiste.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/lobby_v3/glisse_sons.py

Outils : audio/lobby_sons.py (ls) importé tel quel par son chemin (jamais modifié) : pop, bonk, glockenspiel, cloches,
paillettes accordées en RÉ MAJEUR (la gamme du lobby), pièce, limiteur, mastering, mesure de sonie M400.

Sortie (audio/lobby_v3/glisse/) : LG_<nom>.wav (44,1 kHz, 16 bits, mono, crête <= -1 dBFS) + LG_<nom>.png (enveloppe +
spectrogramme) + SONS.md (durée, crête, RMS, sonie, instants mesurés).

  - LG_Glisse_Depart (1,0 s) : « houuip ! » (sifflet à coulisse qui monte pendant le plongeon) -> « flop » doux du
    ventre qui touche le sol à 0,20 s (= GLISSE.PLONGEON du code) -> « chhhh » de la glisse qui ralentit + sifflet qui
    redescend (« wiiiouu ») + quelques paillettes (les étincelles du jeu).
  - LG_Glisse_Boing (0,55 s) : il se relève d'un bond : ressort « boïoïoïng » + 2 notes de glockenspiel (la la ré).
  - LG_Glisse_Bonk (0,8 s) : il se cogne à un mur : « bonk » de bois feutré + petites étoiles qui tournent (4 notes).
Public jeune, sons rejoués souvent : rien d'agressif, rien au-dessus de ~9 kHz, grave coupé sous 70 Hz.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("lobby_sons", os.path.join(ICI, "..", "lobby_sons.py"))
ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ls)
ws, bs, hq = ls.ws, ls.bs, ls.hq

SR = ls.SR
T, piste, poser, bande, env, bruit = ls.T, ls.piste, ls.poser, ls.bande, ls.env, ls.bruit
norm, filtre_mobile, N = ls.norm, ls.filtre_mobile, ls.N
graine, R, f_ = ls.graine, ls.R, ls.f_

SORTIE = os.path.join(ICI, "glisse")
os.makedirs(SORTIE, exist_ok=True)

PLONGEON = 0.20   # instant du « flop » (le ventre touche le sol) : GLISSE.PLONGEON dans Glisse.lua


# ============================================================ TIMBRES
def sifflet(g, d, f_t, a_t, vib=0.0, vib_f=6.5, souffle_=0.10):
    """Sifflet à coulisse (flûte à piston) : un son presque pur dont la hauteur suit f_t(t) (Hz), un peu d'octave,
    un souffle étroit autour de la note (il « respire »), vibrato vib (part de la fréquence, peut suivre le temps).
    a_t(t) = enveloppe (0..1)."""
    graine(g)
    t = T(d)
    f = np.array([f_t(x) for x in t]) if callable(f_t) else np.full(len(t), float(f_t))
    v = np.array([vib(x) for x in t]) if callable(vib) else np.full(len(t), float(vib))
    f = f * (1 + v * np.sin(2 * np.pi * vib_f * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.16 * np.sin(2 * ph + 0.4) + 0.04 * np.sin(3 * ph + 1.0)
    fm = float(np.median(f))
    s = filtre_mobile(bruit(d), lambda tt: max(150.0, f_t(min(max(tt, 0), d)) * 0.85) if callable(f_t) else fm * 0.85,
                      lambda tt: min(8000.0, f_t(min(max(tt, 0), d)) * 1.25) if callable(f_t) else fm * 1.25)
    x = norm(x) + souffle_ * norm(s)
    a = np.array([a_t(x_) for x_ in t])
    return norm(x * a)


def flop(g):
    """Le ventre qui tombe sur le sol lisse : coup sourd mou (pas de claquement), petite bouffée d'air « pff » et une
    bulle grave (« blop ») : cartoon et doux."""
    graine(g)
    d = 0.32
    t = T(d)
    out = piste(d)
    # coup sourd : sinus qui glisse 150 -> 68 Hz, éteint en ~60 ms (le poids du corps)
    f = 68 + 82 * np.exp(-t / 0.025)
    ph = 2 * np.pi * np.cumsum(f) / SR
    poser(out, norm(np.sin(ph) * np.exp(-t / 0.055) * (1 - np.exp(-t / 0.002))), 0, 0.9)
    # bouffée d'air écrasée sous le ventre : bruit 300-2200 Hz, 35 ms
    poser(out, norm(bande(bruit(0.12), 300, 2200, 0.3) * env(N(0.12), 0.002, 0.035)), 0, 0.55)
    # « blop » : bulle grave qui remonte (200 -> 430 Hz), le côté cartoon
    fb = 430 + (200 - 430) * np.exp(-t / 0.02)
    phb = 2 * np.pi * np.cumsum(fb) / SR
    poser(out, norm(np.sin(phb) * np.exp(-t / 0.045) * (1 - np.exp(-t / 0.001))), 0.006, 0.45)
    return norm(out)


def chhh(g, d, f_hi0=4800.0, f_hi1=2400.0, profil=1.4):
    """La glisse sur un sol ciré : souffle large et lisse (pas de grain), dont l'aigu descend quand on ralentit,
    qui frémit un peu (le corps qui ondule) et s'éteint avec la vitesse ((1 - u) ** profil)."""
    graine(g)
    t = T(d)
    u = t / d
    x = filtre_mobile(bruit(d), lambda tt: 700.0 - 200.0 * min(max(tt / d, 0), 1),
                      lambda tt: f_hi0 + (f_hi1 - f_hi0) * min(max(tt / d, 0), 1))
    trem = 0.85 + 0.15 * np.sin(2 * np.pi * 9.0 * t + 0.7)
    e = np.clip(t / 0.03, 0, 1) * (1 - u) ** profil * trem
    return norm(norm(x) * e)


def ressort(g, d=0.55, f0=170.0, f1=420.0, wob=0.24, wob_f=17.0, dec=0.16):
    """« Boïoïoïng » : une corde-ressort pincée dont la note grimpe très vite (f0 -> f1 en ~60 ms) et qui oscille
    (la hauteur tremble à wob_f Hz, de moins en moins), harmoniques de lame, éteinte en ~0,3 s."""
    graine(g)
    t = T(d)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.028))
    f = f * (1 + wob * np.exp(-t / 0.13) * np.sin(2 * np.pi * wob_f * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.38 * np.sin(2 * ph + 0.3) + 0.14 * np.sin(3 * ph + 0.9) + 0.05 * np.sin(4 * ph + 1.7)
    x = x * np.exp(-t / dec) * (1 - np.exp(-t / 0.0015))
    return norm(x)


# ============================================================ LES SONS
def glisse_depart():
    d = 1.0
    out = piste(d)
    # 1. « houuip ! » : le sifflet monte pendant le plongeon (ré5 -> ré6, en s'accélérant), coupé doux au « flop »
    def f_mont(tt):
        u = min(max(tt / 0.18, 0), 1)
        return f_("D5") * 2 ** (u ** 0.8)
    def a_mont(tt):
        if tt < 0.015:
            return tt / 0.015
        if tt < 0.17:
            return 1.0
        return max(0.0, 1 - (tt - 0.17) / 0.05)
    poser(out, sifflet(11, 0.24, f_mont, a_mont, vib=0.004, souffle_=0.12), 0.0, 0.62)
    # 2. le « flop » du ventre, pile à PLONGEON
    poser(out, flop(21), PLONGEON, 0.95)
    # 3. la glisse qui ralentit
    poser(out, chhh(31, d - PLONGEON - 0.01), PLONGEON + 0.005, 0.30)
    # 4. « wiiiouu » : le sifflet redescend doucement (la5 -> ré5) avec un vibrato qui s'élargit (il se dandine)
    dd = 0.70
    def f_desc(tt):
        u = min(max(tt / dd, 0), 1)
        return f_("A5") * (f_("D5") / f_("A5")) ** (u ** 1.3)
    def a_desc(tt):
        u = tt / dd
        return min(1.0, tt / 0.05) * max(0.0, 1 - u) ** 1.1
    poser(out, sifflet(41, dd, f_desc, a_desc, vib=lambda tt: 0.006 + 0.018 * min(tt / dd, 1), vib_f=7.0,
                       souffle_=0.08), PLONGEON + 0.06, 0.55)
    # 5. paillettes (les étincelles qui giclent du ventre), de plus en plus rares
    poser(out, ls.paillettes(51, 0.75, n=9, t_moy=0.18, accorde=0.9, dec=(0.03, 0.07)), PLONGEON + 0.02, 0.16)
    return out


def glisse_boing():
    d = 0.6
    out = piste(d)
    poser(out, ls.pop(61, 300.0, 900.0, 0.1), 0.0, 0.35)          # le « pop » du départ du bond
    poser(out, ressort(62), 0.004, 1.0)
    # la, ré : deux notes claires sur l'éclat d'étoiles
    poser(out, hq.glock(f_("A6"), 0.4, 0.13, g=63, maillet=0.15), 0.10, 0.22)
    poser(out, hq.glock(f_("D7"), 0.4, 0.12, g=64, maillet=0.15), 0.17, 0.20)
    return out


def glisse_bonk():
    d = 0.85
    out = piste(d)
    poser(out, ls.bonk(71, f0=250.0, d=0.35, dec=0.075), 0.0, 1.0)  # le front contre le mur (bois feutré)
    poser(out, norm(ws.coup_sourd(120, 60, 0.15, 0.04)), 0.0, 0.35)
    # les petites étoiles qui tournent autour de la tête : 4 notes qui tournent (fa# la fa# ré), de plus en plus douces
    for k, (nm, t) in enumerate((("F#7", 0.13), ("A7", 0.25), ("F#7", 0.37), ("D7", 0.49))):
        poser(out, hq.glock(f_(nm), 0.35, 0.10, g=72 + k, maillet=0.12), t, 0.22 * (1 - 0.16 * k))
    poser(out, ls.paillettes(76, 0.6, n=5, t_moy=0.12, accorde=1.0, dec=(0.03, 0.06)), 0.12, 0.07)
    return out


SONS = {"LG_Glisse_Depart": glisse_depart, "LG_Glisse_Boing": glisse_boing, "LG_Glisse_Bonk": glisse_bonk}
# cible de sonie M400 (dB) : sous les grands moments du lobby (Achat -12, Palier -11), au niveau des petits sons
# (Revele_Standard -15) : on glisse souvent, ça ne doit jamais fatiguer
NIVEAUX = {
    "LG_Glisse_Depart": dict(cible=-16.0, piece=ls.PIECE_SALLE, queue=0.12),
    "LG_Glisse_Boing": dict(cible=-16.0, piece=ls.PIECE_SALLE, queue=0.10),
    "LG_Glisse_Bonk": dict(cible=-15.0, piece=ls.PIECE_SALLE, queue=0.12),
}
DESCRIPTIONS = {
    "LG_Glisse_Depart": "Sifflet qui monte (plongeon) 0,00-0,20 ; FLOP du ventre à 0,20 ; glisse « chhh » qui ralentit "
                        "+ sifflet qui redescend 0,26-0,96 ; paillettes.",
    "LG_Glisse_Boing": "« pop » + ressort « boïoïoïng » à 0,00 (note qui monte en 60 ms puis tremble) ; la à 0,10, ré à 0,17.",
    "LG_Glisse_Bonk": "« bonk » de bois feutré à 0,00 ; étoiles fa# la fa# ré à 0,13 / 0,25 / 0,37 / 0,49.",
}
# instants à mesurer : (libellé, instant prévu, bande)
EVTS = {
    "LG_Glisse_Depart": [("début du sifflet", 0.0, (400, 2500)), ("FLOP du ventre", PLONGEON, (40, 400))],
    "LG_Glisse_Boing": [("ressort", 0.0, (120, 1200)), ("note la6", 0.10, (1600, 2000)), ("note ré7", 0.17, (2200, 2600))],
    "LG_Glisse_Bonk": [("bonk", 0.0, (150, 1500)), ("1re étoile", 0.13, (2700, 3200))],
}


def fabriquer(nom):
    return ls.finaliser(SONS[nom](), nom, **NIVEAUX[nom])


def mesures(nom, x):
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    lignes = []
    for lib, t, b in EVTS.get(nom, []):
        e = hq.env_bande(xp, b)
        tm, cr = bs.attaque(xp, e, t + P / SR, 0.012, 0.025, True)
        tm = max(tm - P / SR, 0.0)
        lignes.append("  - %s : **%.3f** (prévu %.3f, écart %+.0f ms) — crête locale %.1f dBFS"
                      % (lib, tm, t, (tm - t) * 1000, cr))
    return lignes


def ecrire_sons_md(res):
    L = ["# Sons de la GLISSADE du lobby — synthèse : audio/lobby_v3/glisse_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. M400 = sonie momentanée maximale",
         "(pondération K, 400 ms glissantes) mesurée comme pour les sons LB_ du lobby (audio/lobby/SONS.md) : les LB_",
         "vont de -27 (tic) à -8,5 (victoire) ; ces 3 sons sont réglés à -16 / -16 / -15 (petits sons rejoués souvent).",
         "Ils se jouent tous au MÊME volume dans le jeu (0,6 x volume des effets, comme les LB_).", ""]
    for nom, x in res:
        c, r, r150 = ws.stats(x)
        hf8, hf10, bas, centre = ls.diag(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS ; **M400 %.1f** (cible %.1f) ; centre %d Hz ; "
                 "> 8 kHz %.2f %% ; < 150 Hz %.1f %%" % (len(x) / SR, c, r, ls.m400(x), NIVEAUX[nom]["cible"], centre,
                                                         hf8, bas))
        L.append("- " + DESCRIPTIONS[nom])
        L += mesures(nom, x)
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")


if __name__ == "__main__":
    res = []
    for nom in SONS:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        hf8, hf10, bas, centre = ls.diag(x)
        print("%-18s %.2f s crête %5.1f RMS %5.1f M400 %5.1f (cible %5.1f) centre %4d >8k %.2f%% <150 %.1f%% "
              "bords %.4f/%.4f limiteur %.1f dB" % (nom, len(x) / SR, c, r, ls.m400(x), NIVEAUX[nom]["cible"], centre,
                                                     hf8, bas, abs(x[0]), abs(x[-1]), ls.DRIVE.get(nom, 0.0)))
        res.append((nom, x))
    ecrire_sons_md(res)
