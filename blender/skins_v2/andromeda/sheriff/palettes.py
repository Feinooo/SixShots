# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : LES 4 COULEURS. Les teintes viennent du couteau (../couteau/palettes_andromeda.py fait foi) : on les lit, on ne les recopie pas.
palette(nom) -> ce qui change par rapport à peindre_andromeda_sheriff.BASE. Ici : seulement ce qui n'existe pas sur le couteau (six mondes, géante).
"""
import os, importlib.util
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
NOMS = ("RedGiant", "Pulsar", "Stardust", "Wormhole")
rgb = lambda *c: np.array(c, np.float32) / 255


def du_couteau():
    f = os.path.join(ICI, "..", "couteau", "palettes_andromeda.py")
    s = importlib.util.spec_from_file_location("palettes_couteau", f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


# six mondes par couleur : (sorte, 4 teintes) ; chacun reste différent des cinq autres, dans la gamme de la couleur
M = {
    "RedGiant": [("roche", (rgb(92, 34, 26), rgb(168, 62, 32), rgb(246, 156, 60), rgb(40, 16, 16))), ("bandes", (rgb(246, 206, 150), rgb(226, 128, 62), rgb(156, 52, 30), rgb(252, 234, 200))),
                 ("volutes", (rgb(222, 84, 38), rgb(150, 34, 24), rgb(252, 186, 92), rgb(86, 22, 22))), ("glace", (rgb(238, 212, 196), rgb(214, 158, 138), rgb(168, 58, 44), rgb(252, 244, 236))),
                 ("oceans", (rgb(128, 24, 30), rgb(232, 126, 70), rgb(246, 186, 120), rgb(252, 232, 214))), ("bandes", (rgb(196, 78, 82), rgb(126, 36, 52), rgb(244, 168, 150), rgb(240, 124, 96)))],
    "Pulsar": [("oceans", (rgb(20, 74, 122), rgb(120, 190, 210), rgb(214, 232, 238), rgb(246, 250, 252))), ("bandes", (rgb(206, 224, 234), rgb(122, 168, 192), rgb(54, 96, 126), rgb(246, 250, 252))),
               ("roche", (rgb(70, 82, 98), rgb(126, 142, 158), rgb(34, 42, 54), rgb(226, 236, 242))), ("glace", (rgb(226, 242, 246), rgb(160, 214, 228), rgb(24, 116, 160), rgb(250, 252, 252))),
               ("volutes", (rgb(70, 190, 214), rgb(24, 104, 142), rgb(206, 242, 246), rgb(12, 52, 82))), ("bandes", (rgb(74, 104, 168), rgb(34, 56, 112), rgb(150, 190, 232), rgb(112, 150, 210)))],
    "Stardust": [("oceans", (rgb(126, 104, 196), rgb(236, 170, 194), rgb(246, 214, 206), rgb(252, 246, 244))), ("bandes", (rgb(246, 224, 210), rgb(232, 166, 182), rgb(168, 104, 150), rgb(252, 244, 236))),
                 ("roche", (rgb(206, 112, 148), rgb(238, 166, 178), rgb(128, 66, 116), rgb(250, 238, 234))), ("glace", (rgb(222, 222, 246), rgb(176, 178, 232), rgb(112, 92, 176), rgb(250, 248, 252))),
                 ("volutes", (rgb(242, 208, 156), rgb(224, 164, 132), rgb(252, 238, 204), rgb(180, 116, 120))), ("bandes", (rgb(172, 132, 208), rgb(120, 84, 168), rgb(240, 176, 210), rgb(212, 184, 236)))],
    "Wormhole": [("oceans", (rgb(16, 108, 104), rgb(108, 66, 168), rgb(168, 128, 218), rgb(222, 246, 234))), ("bandes", (rgb(196, 236, 214), rgb(86, 190, 160), rgb(24, 98, 88), rgb(236, 250, 240))),
                 ("volutes", (rgb(136, 70, 204), rgb(74, 34, 132), rgb(206, 156, 244), rgb(40, 18, 82))), ("glace", (rgb(186, 244, 226), rgb(112, 218, 194), rgb(18, 112, 108), rgb(240, 252, 248))),
                 ("roche", (rgb(156, 104, 62), rgb(204, 152, 98), rgb(82, 52, 34), rgb(226, 240, 220))), ("bandes", (rgb(40, 168, 150), rgb(16, 92, 96), rgb(150, 100, 222), rgb(112, 226, 190)))],
}


def palette(nom):
    """la palette du Sheriff dans la couleur « nom » (None ou "base" : celle d'origine, calée elle aussi sur le couteau)"""
    Pc = du_couteau()
    q = Pc.palette(None if nom in (None, "base") else nom)
    c = {k: rgb(*v) for k, v in q.items() if isinstance(v, tuple)}
    m = lambda a, b, t: a + (b - a) * t
    p = dict(fond=c["ciel0"], fond_2=c["ciel1"], bras_1=c["bras0"], bras_2=c["bras1"], pointe=c["bras2"], nebuleuse=c["neb0"], nebuleuse_2=c["neb1"], noyau=m(c["noyau"], rgb(255, 255, 255), 0.25),
             coeur=m(c["noyau"], rgb(255, 255, 255), 0.65), halo=m(c["noyau1"], c["neb1"], 0.3), poussiere=c["poussiere"], etoile=rgb(226, 236, 250), etoile_2=m(c["etoile_c"], rgb(255, 255, 255), 0.2),
             gold=c["oro"], gold_c=c["or_c"], gold_s=c["or_s"], gold_t=m(c["oro"], c["or_s"], 0.28),
             laque=m(c["manche"], c["manche_a"], 0.10), laque_2=m(c["manche"], c["manche_g"], 0.45), laque_u=m(c["manche_a"], rgb(255, 255, 255), 0.10), laque_s=c["manche"] * 0.45,
             manche=m(c["ciel0"], c["manche"], 0.30), manche_2=c["ciel1"])
    # la planète du gyroscope est celle qui tourne autour de l'anneau du couteau
    p.update(geante=(c["pla1"], c["pla0"], c["pla0"] * 0.55, c["pla2"], c["pla0"] * 0.45), tache=c["pla3"], grave=c["manche_g"], grave_2=c["manche_a"], brume=c["manche_n"], manche=c["manche"])
    p["mire"] = m(c["feu"], c["feu_s"], 0.35)                               # le grain du guidon : franc sur le clair comme sur le sombre
    if nom in M:
        p["planetes"] = M[nom]
    return p
