"""SIX SHOTS, ANDROMEDA v3 : contrôle chiffré des gestes. python.exe -I -B controler.py [rapide] ; écrit controle.txt (ce dossier).
Tout est mesuré sur AnimsAndromeda.lua rejoué par simuler.py (les formules du jeu), au pas de 1/240 s sauf mention ; la fin passe le vrai module dans une LuaJIT (verif_moteur.py)."""
import json, math, os, sys
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np, simuler as S

def tout(rapide=False):
    mod = S.Module(); G = mod.GESTES; L = []; alertes = []
    def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1])
    def titre(t): dire(); dire(t); dire("-" * len(t))
    def ok(c, texte):
        if not c: alertes.append(texte)
        return "OK" if c else "À VOIR"
    A = mod.INSPECTIONS[0]; C1, C2, C3 = COUPS = mod.COUPS; GESTES = [mod.SORTIE, A, *mod.ATTENTES]; NOM = dict(zip(GESTES + COUPS, ("sortie", "inspection", "attente A", "attente B", "coup 1", "coup 2", "coupe")))
    Pt = S.points_pleins(); LAME = "Teinte_Lame"; MANCHE = ("Corps_Manche", "Corps_Vis"); H = 1 / 240; SIX = [a["nom"] for a in mod.ARTICULATIONS][:6]
    evt = lambda n: [(0, "geste", n)] if n in GESTES else [(0, "coup", COUPS.index(n) + 1)] if n != C3 else [(0, "coupe")]
    jeu = {n: S.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GESTES + COUPS}; monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ S.place(im, piece).T)[:, :3]
    TAN = math.tan(math.radians(40)); ecr = lambda P, h=1080, tan=TAN, asp=16 / 9: S.ecran(P, tan, asp, h); val = lambda im, k: im["val"].get(k, 0.0)
    replie = lambda im: max(abs(val(im, k)) for k in SIX[:3]) < .05 and max(abs((val(im, k) + 180) % 360 - 180) for k in SIX[3:]) < 6   # le manche est dans le poing, comme au repos
    B = np.array([S.F_["anneau"]["centre"], S.F_["reperes"]["Marqueur_Pointe"]], float)
    dire("ANDROMEDA : contrôle des gestes, écrit par controler.py. Ne pas remplir à la main. Points : sommets du vrai FBX.")

    def ecart_ref(g, im, f):                                         # l'angle entre le couteau de l'image im et celui de l'image f du relevé, chacun face au regard
        px, z, Rv, _ = g.r.lire(f); K = S.place(im, LAME); O = (K @ np.append(M.ANNEAU_M, 1))[:3]; R = K[:3, :3] @ M.BASE
        return math.degrees(np.linalg.norm(M.rotvec((M.regard(M.ecran(O), M.F_JEU).T @ R) @ (M.regard(px, M.F_REF).T @ Rv).T)))

    titre("1. FIDÉLITÉ : l'angle entre notre couteau et celui de la référence, face au regard (les mêmes images ; repos exclus, voir NOTES.md)")
    import gestes as M, choregraphie as Ch
    D = Ch.tous(M, [mod.SORTIE, A, C1, C2])
    for n, g in D.items():
        e = []; d = []
        for im in jeu[n][::4]:
            f = g.T(im["t"]); k = min(int(round(im["t"] / g.pas)), len(g.ts) - 1)
            if g.w[k] > .01 or (n == C1 and 24 < f < 50): continue      # (hors de l'écran dans la référence : rien à comparer)
            e.append(ecart_ref(g, im, f))
        dire("  %-11s %-7s %d images : écart moyen %.1f degré(s), au pire %.1f" % (NOM[n], ok(np.mean(e) < 3 and max(e) < 8, "fidélité : " + NOM[n]), len(e), np.mean(e), max(e)))

    titre("2. LE BRAS ET LE COUTEAU (bloc 0,96 x 0,93) : ce que l'oeil voit")
    dire("  Le manche DANS le poing est voulu (au repos il y est). Vu : points du couteau (hors manche et col de l'anneau) à moins de 0,12 stud sous une face du bras tournée vers l'oeil, dans l'écran : on le VERRAIT entrer.")
    dire("  Caché : dans le bras mais plus profond, donc invisible. Un tour autour du doigt ne doit rien toucher du tout ; la main qui se ferme ou s'ouvre peut cacher.")
    COU = (Pt["Corps_Anneau"] - B[0]) @ np.array(S.F_["base"]["u"], float) < .12; seuil = 12
    r0 = S.Vue(mod, S.attributs()).image(0.0); HORS = {}                                     # (les points qui touchent déjà le poing au repos ne comptent pas)
    for p in Pt: q = (np.c_[Pt[p], np.ones(len(Pt[p]))] @ (S.inv(r0["brasD"]) @ S.place(r0, p)).T)[:, :3]; HORS[p] = (abs(q[:, 0]) > .53) | (abs(q[:, 1]) > .515) | (q[:, 2] < -.55)
    for n in GESTES + COUPS:
        vus, caches = [], []
        for im in jeu[n][::4]:
            I = S.inv(im["brasD"]); c = I[:3, 3]; nv = nc = 0
            for p in Pt:
                if p in MANCHE: continue
                P = Pt[p][COU & HORS[p]] if p == "Corps_Anneau" else Pt[p][HORS[p]]; M4 = I @ S.place(im, p); q = (np.c_[P, np.ones(len(P))] @ M4.T)[:, :3]; d = q - c; lo, hi = np.array([-.48, -.465, -.5]), np.array([.48, .465, 7]); w = np.where(abs(d) < 1e-9, 1e-9, d)
                t1, t2 = (lo - c) / w, (hi - c) / w; en, so = np.minimum(t1, t2).max(1), np.maximum(t1, t2).min(1); ded = (en < so) & (en < 1) & (so > 1); sous = (1 - en) * np.linalg.norm(d, axis=1)
                e, z = ecr(monde(im, p, P)); ec = (z > .4) & (e[:, 0] > 0) & (e[:, 0] < 1920) & (e[:, 1] > 0) & (e[:, 1] < 1080); nv += int((ded & ec & (sous > .03) & (sous < .12)).sum()); nc += int((ded & ec & (sous >= .12)).sum())
            if nv > seuil: vus.append((nv, im["t"]))
            if nc > seuil: caches.append(im["t"])
        dire("  %-11s %-7s on le verrait entrer : %s ; caché dans le bras : %s" % (NOM[n], ok(len(vus) <= 2, "bras : " + NOM[n]), "jamais" if not vus else "%d image(s) (%s), %d points sur 2 400 au pire" % (len(vus), ", ".join("%.2f" % x[1] for x in vus[:8]), max(vus)[0]),
             "jamais" if not caches else "%d image(s) entre %.2f et %.2f s" % (len(caches), min(caches), max(caches))))

    titre("3. RÉTICULE ET HAUTEUR (1080p, champ 80 ; carré de 80 px au centre ; hauteur : part de l'écran, 0 en haut)")
    BR = np.array([(x, y, -0.5 + i * .05, 1) for i in range(81) for x in np.linspace(-.48, .48, 9) for y in np.linspace(-.465, .465, 9)]); c0 = np.array([960, 540])
    for n in GESTES + COUPS:
        co, br, bas = [], [], []
        for im in jeu[n][::4]:
            q = np.concatenate([ecr(monde(im, p, Pt[p]))[0] for p in Pt]); z = np.concatenate([-monde(im, p, Pt[p])[:, 2] for p in Pt]); q = q[z > .4]; b, zb = ecr((BR @ im["brasD"].T)[:, :3]); b = b[zb > .4]
            if len(q) and (abs(q - c0).max(1) < 40).any(): co.append(im["t"])
            if len(b) and (abs(b - c0).max(1) < 40).any(): br.append(im["t"])
            bas.append((q[:, 1].max() / 1080 if len(q) else 9, im["t"]))
        sous = [t for y, t in bas if y > .90]; plages = []
        for t in sous:
            if plages and t - plages[-1][1] < .03: plages[-1][1] = t
            else: plages.append([t, t])
        retour = [t for t in co if t > .45]
        dire("  %-11s %-7s couteau au réticule : %s ; bras : %s ; plus bas que 90 %% : %s" % (NOM[n], ok(not (co or br) if n in GESTES else not retour, "réticule : " + NOM[n]), "jamais" if not co else "%.2f s (%.2f à %.2f)" % (len(co) / 60, min(co), max(co)),
             "jamais" if not br else "%.2f s" % (len(br) / 60), "jamais" if not plages else ", ".join("%.2f à %.2f s" % tuple(p) for p in plages)))

    titre("4. VITESSE ET FLUIDITÉ à 60 images par seconde (référence à la vraie vitesse : 1 941 degrés par seconde à la sortie, 1 697 à l'inspection, 1 114 et 1 333 aux coups)")
    dire("  Saut : l'image où le couteau tourne, ou se déplace, au moins 2,5 fois plus que l'image d'avant ET celle d'après. Mou : la plus longue plage sous 60 degrés/s et 60 px/s avant le retour au repos.")
    for n in GESTES + COUPS:
        R = [S.place(im, LAME)[:3, :3] for im in jeu[n]]; w = np.array([math.degrees(np.linalg.norm(M.rotvec(b @ a.T))) / H for a, b in zip(R, R[1:])]); i = int(w.argmax())
        J = jeu[n][::4]; q = np.array([ecr(monde(im, LAME, B))[0].ravel() for im in J]); vu = np.array([(-monde(im, LAME, B)[:, 2]).min() > .4 and ((q[k] > -200) & (q[k] < 2120)).all() for k, im in enumerate(J)])
        d = np.linalg.norm(np.diff(q, axis=0), axis=1) * vu[1:] * vu[:-1]; a = np.array([math.degrees(np.linalg.norm(M.rotvec(y @ x.T))) for x, y in zip(R[::4], R[::4][1:])]); sauts_ = []
        for m, seuil_, quoi in ((a, 9, "degrés"), (d, 60, "px")):
            for k in range(1, len(m) - 1):
                if m[k] > seuil_ and m[k] > 2.5 * max(m[k - 1], m[k + 1], 1e-6) and vu[max(0, k - 1):k + 3].all(): sauts_.append("%.2f s : %.0f %s" % (J[k]["t"], m[k], quoi))
        lent = (a * 60 < 60) & (d * 60 < 60); bouge = np.nonzero(~lent)[0]; fin = bouge.max() if len(bouge) else 0; p = (0, 0); c = 0
        for k in range(fin): c = c + 1 if lent[k] else 0; p = max(p, (c, k))
        dire("  %-11s %-7s %4.0f degrés/s au plus (à %.3f s), %2.0f par image ; %s ; %s ; immobile à partir de %.2f s" % (NOM[n], ok(w.max() < 2700 and not sauts_, "vitesse : " + NOM[n]), w.max(), jeu[n][i]["t"], a.max(), "aucun saut" if not sauts_ else "SAUTS " + ", ".join(sauts_),
             "mou : jamais" if p[0] < 4 else "tenue : %.2f s (jusqu'à %.2f)" % (p[0] / 60, J[p[1]]["t"]), J[fin]["t"] + 1 / 60))

    titre("4 bis. LES INSTANTS FORTS, face à la vidéo à VRAIE vitesse (mesurés : le moment où notre couteau ressemble le plus à l'image de la vidéo)")
    dire("  Temps de la vidéo : 85,7 images du relevé par seconde, depuis la première image du geste (ratio mesuré : ralenti à 35 %).")
    FORTS = {mod.SORTIE: (9, [(13, "le couteau part"), (25, "lame en haut"), (36, "demi-tour"), (48, "tour fini"), (62, "en main"), (72, "repos")]),
             A: (10, [(25, "lame en bas, devant"), (35, "le tour part"), (49, "lame en haut"), (63, "tour fini"), (84, "pose"), (232, "second tour : départ"), (247, "lame en haut"), (259, "second tour : fini"), (272, "en main"), (290, "repos")]),
             C1: (10, [(14, "la lame entre"), (17.7, "au centre"), (22, "elle sort")]), C2: (7, [(16, "elle monte"), (20, "au centre"), (24, "en haut")])}
    dire("  Sortie : la commande (0,60 s) est un cinquième plus vive que la vidéo (0,735 s) : on compare à la vidéo resserrée à 0,81.")
    for n, (f0, L_) in FORTS.items():
        g = D[n]; o = []; pire = 0
        for f, mot in L_:
            e = np.array([ecart_ref(g, im, f) for im in jeu[n]]); t0 = g.T.inverse(f); pres = np.array([abs(im["t"] - t0) for im in jeu[n]]); k = int(np.where(pres < .12, e, 999).argmin()); v = (f - f0) / Ch.VRAI * (.81 if n == mod.SORTIE else 1); o.append("%s %.3f / %.3f" % (mot, v, jeu[n][k]["t"])); pire = max(pire, abs(v - jeu[n][k]["t"]))
        dire("  %-11s (vidéo / nous, s) %s" % (NOM[n], " ; ".join(o))); dire("              écart au pire : %.0f ms %s" % (1000 * pire, ok(pire < (.09 if n == mod.SORTIE else .06), "instants : " + NOM[n])))

    titre("5. FIN DES GESTES ET TEMPS DU JEU")
    for n in GESTES + COUPS:
        P = {k: c[-1][1] for k, c in G[n]["pieces"].items()}; bad = {k: v for k, v in P.items() if abs(v if k in SIX[:3] else (v + 180) % 360 - 180) > .01}; im = jeu[n][-1]; d = S.jouer(mod, [], 0)[0][0]; e = abs(monde(im, LAME, Pt[LAME]) - monde(d, LAME, Pt[LAME])).max()
        dire("  %-11s %-7s pièces à 0 ou à un tour entier ; couteau à %.4f stud de sa place au repos" % (NOM[n], ok(not bad and e < .02, "fin : " + NOM[n]), e))
    im = [i for i in jeu[mod.SORTIE] if abs(i["t"] - .6) < 1e-6][0]; d = np.linalg.norm(im["pD"][:3, 3]); a = math.degrees(S.rot_vers(im["pD"])[1]); dire("  Sortie à 0,60 s : main à %.3f stud et %.2f degré du repos : %s" % (d, a, ok(d < .02 and a < 1, "main à 0,60 s")))
    for n in COUPS:
        t = []
        for im in jeu[n]:
            q, z = ecr(monde(im, LAME, Pt[LAME])); q = q[z > .4]
            if len(q) and q[:, 0].min() < 960 < q[:, 0].max() and abs(np.median(q[abs(q[:, 0] - 960) < 30][:, 1]) - 540 if (abs(q[:, 0] - 960) < 30).any() else 999) < 220: t.append(im["t"])
        t = [x for x in t if x < .4]; dire("  %-11s %-7s la lame passe au milieu de l'écran de %.3f à %.3f s (le couteau de base : 0,092 ; 0,150 ; 0,217)" % (NOM[n], ok(t and (min(t) <= .16 and max(t) >= .07 if n != C3 else .1 < min(t) < .3), "passage au centre : " + NOM[n]), min(t or [9]), max(t or [9])))

    titre("6. ENCHAÎNEMENTS : plus grand déplacement de l'anneau et de la pointe d'une image à la suivante (1/60 s, pixels à 1080p), sans compter les coupes franches voulues")
    def sauts(J): q = np.array([ecr(monde(im, LAME, B))[0] for im in J]); return np.linalg.norm(np.diff(q, axis=0), axis=2).max(1)
    def visible(im): q, z = ecr(np.concatenate([monde(im, p, Pt[p]) for p in Pt])); return ((z > .4) & (q[:, 0] > 0) & (q[:, 0] < 1920) & (q[:, 1] > 0) & (q[:, 1] < 1080)).mean()
    for nom, ev, d in (("1-2-1-2", [(0, "coup", 1), (.48, "coup", 2), (.96, "coup", 1), (1.44, "coup", 2)], 2.25),):
        J = S.jouer(mod, ev, d)[0]; s = sauts(J); dire("  %s : au plus %.0f px (à %.2f s) ; part du couteau visible à l'image d'avant et d'après chaque changement de coup : %s" % (nom, s.max(), J[int(s.argmax())]["t"], ", ".join("%.2f s : %.0f %% et %.0f %%" % (t, 100 * visible(J[int(round(t * 60)) - 1]), 100 * visible(J[int(round(t * 60))])) for t in (.48, .96, 1.44))))
    for n in [A] + mod.ATTENTES + [mod.SORTIE]:
        if rapide: break
        p = (0, 0); seul = sauts(S.jouer(mod, evt(n), G[n]["duree"])[0]).max()
        for k in range(2 if n != mod.SORTIE else 37, int(G[n]["duree"] * 60) + 1, 4): J = S.jouer(mod, [(0, "geste", n), (k / 60, "V")], k / 60 + .30, debut=max(0, k - 2))[0]; p = max(p, (sauts(J).max(), k / 60))
        dire("  V en plein %-11s %-7s au plus %.0f px d'une image à l'autre (coupé à %.2f s ; jamais coupé : %.0f ; permis : la vitesse de la sortie, 600)" % (NOM[n], ok(p[0] < 600, "relance : " + NOM[n]), *p, seul))

    titre("7. AUTRES ÉCRANS : bout du bras visible ? couteau trop près de l'oeil (plan proche : 0,40) ?")
    for fov, asp in ((70, 16 / 9), (80, 16 / 9), (100, 16 / 9), (80, 20 / 9), (100, 20 / 9)):
        t_ = math.tan(math.radians(fov / 2)); o = []
        for n in GESTES + COUPS:
            J = S.jouer(mod, evt(n), G[n]["duree"], pas=1 / 60, fov=fov, aspect=asp)[0]
            def bout(im):
                q = np.array([(im["brasD"] @ np.array([x, y, S._b[6], 1]))[:3] for x in (-.5, -.25, 0, .25, .5) for y in (-.485, 0, .485)]); e, z = S.ecran(q, t_, asp); return ((z > .4) & (e[:, 0] > 0) & (e[:, 0] < 1080 * asp) & (e[:, 1] > 0) & (e[:, 1] < 1080)).any()
            vu = sum(bout(im) for im in J) / 60; pres = min(min(-monde(im, p, Pt[p])[:, 2].max() for p in Pt) for im in J)
            if vu > .017 or pres < .45: o.append("%s (bout du bras %.2f s, au plus près %.2f)" % (NOM[n], vu, pres))
        dire("  champ %3d, écran %.2f : %s" % (fov, asp, ok(not o, "écran %d %.2f" % (fov, asp)) + (" " + " ; ".join(o) if o else "")))

    titre("8. LE VRAI CODE DU JEU (Couteaux.lua, les fonctions d'ArenaJeu et AnimsAndromeda.lua, exécutés par LuaJIT) FACE AU SIMULATEUR")
    import verif_moteur
    try:
        verif_moteur.comparer(S, mod, dire, ok); titre("9. L'ÉTAT VIVANT (le vrai module, de fausses pièces)"); verif_moteur.vivant(S, mod, dire, ok)
    except FileNotFoundError as e: dire("  non fait :", e)
    dire(); dire("À VOIR : " + ("rien" if not alertes else "".join("\n  - " + a for a in alertes)))
    open(os.path.join(ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
if __name__ == "__main__": tout("rapide" in sys.argv)
