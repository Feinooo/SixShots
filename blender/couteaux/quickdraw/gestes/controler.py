# -*- coding: utf-8 -*-
"""SIX SHOTS, QUICKDRAW : contrôle chiffré des gestes. Lancé par simuler.py -- controle ; écrit controle.txt (ce dossier).
Tout est mesuré sur AnimsQuickdraw.lua rejoué par simuler.py, au pas de 1/240 s (sauf mention). Mêmes contrôles que le papillon."""
import json, math, os, sys
import numpy as np

def tout(S, opt):
    mod = S.Module(); G = mod.GESTES; L = []; alertes = []
    def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1])
    def titre(t): dire(); dire(t); dire("-" * len(t))
    def ok(c, texte):
        if not c: alertes.append(texte)
        return "OK" if c else "À VOIR"
    A = mod.INSPECTIONS[0]; a1, a2 = mod.ATTENTES; COUPS = mod.COUPS
    NOM = {mod.SORTIE: "sortie", A: "inspection", a1: "attente A", a2: "attente B", COUPS[0]: "coup 1", COUPS[1]: "coup 2", COUPS[2]: "coupe"}
    GESTES = [mod.SORTIE, A, a1, a2]; Pt = S.points_pleins(0.03); PIECES = list(Pt)
    COURSE, COURSE_P = mod.COURSE, 0.20
    def evt(n): return [(0, "geste", n)] if n in GESTES else [(0, "coup", COUPS.index(n) + 1)] if COUPS.index(n) < 2 else [(0, "coupe")]
    H = 1 / 240; jeu = {n: S.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GESTES + COUPS}
    classic = {n: S.jouer(None, [(0, "coup", i + 1)] if i < 2 else [(0, "coupe")], 0.80, pas=H)[0] for i, n in enumerate(COUPS)}
    monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ S.place(im, piece).T)[:, :3]
    TAN80 = math.tan(math.radians(40)); vue80 = dict(tan=TAN80, asp=16 / 9)

    dire("QUICKDRAW : contrôle des gestes, écrit par simuler.py -- controle. Ne pas remplir à la main.")
    dire("Module : AnimsQuickdraw.lua ; formules et nombres lus dans src/ (ArenaJeu.client.lua) ; pas de temps 1/240 s.")

    titre("1. POING ET AVANT-BRAS TRAVERSÉS (bloc du bras droit, 0,96 x 0,93, prolongé jusqu'au coude)")
    dire("Tenu dans la main, donc dans le poing par construction : le manche (et la lame rangée dedans) tant qu'il pointe vers l'avant du poing (moins de 15 degrés).")
    dire("Compté comme traversé : le manche en train de tourner autour du doigt, ou la lame sortie, dans le bloc à plus de 0,02 stud, et dans l'écran.")
    def dedans_ecran(P):
        q, z = S.ecran(P, TAN80, 16 / 9); return ((z > 0.4) & (q[:, 0] > 0) & (q[:, 0] < 1920) & (q[:, 1] > 0) & (q[:, 1] < 1080)).any()
    for n in GESTES + COUPS:
        r = []
        for im in jeu[n]:
            v = im["val"]
            if n in COUPS and all(abs(x) < 1e-6 for x in v.values()): continue
            t = abs((v["Paume"] + 180) % 360 - 180); g = []
            if t > 15: g.append("Corps_Manche")
            if v["Lame"] < 0.05: g.append("Teinte_Lame")
            for p in g:
                P = monde(im, p, Pt[p] if p != "Teinte_Lame" else Pt[p][Pt[p][:, 1] < -1.04]); m, pr = S.dans_poing(P, im["brasD"])
                if pr > 0.02 and dedans_ecran(P[m]): r.append((pr, im["t"], p, t))
        txt = "rien" if not r else "%.0f ms, au pire %.2f stud à %.3f s (%s, tourné de %.0f)" % (len({x[1] for x in r}) * H * 1000, *max(r))
        dire("  %-11s %-7s %s" % (NOM[n], ok(not r or max(r)[0] < 0.06, "poing traversé : " + NOM[n]), txt))
    s = [im for im in jeu[A] if 0.02 < im["val"]["Dos"] < 0.83]
    dire("  Inspection : le manche passe devant le poing en %.0f ms et y rentre en %.0f ms, tourné de %.0f degrés au plus à ces moments-là." % (sum(im["t"] < .4 for im in s) * H * 1000, sum(im["t"] > .4 for im in s) * H * 1000, max(abs((im["val"]["Paume"] + 180) % 360 - 180) for im in s)))

    titre("2. RÉTICULE (carré de 80 px autour du centre, écran 1080p) : caché par le couteau ? par le bras ?")
    BRAS = np.array([(x, y, -0.5 + i * 0.05, 1) for i in range(81) for x in np.linspace(-.48, .48, 9) for y in np.linspace(-.465, .465, 9)])
    def couvert(im, vue):
        z = {}
        for p in PIECES:
            q, prof = S.ecran(monde(im, p, Pt[p]), vue["tan"], vue["asp"]); q = q[prof > 0.4]
            if len(q) and (abs(q - [540 * vue["asp"], 540]).max(1) < 40).any(): z["couteau"] = 1
        q, prof = S.ecran((BRAS @ im["brasD"].T)[:, :3], vue["tan"], vue["asp"]); q = q[prof > 0.4]
        if len(q) and (abs(q - [540 * vue["asp"], 540]).max(1) < 40).any(): z["bras"] = 1
        return z
    for n in GESTES + COUPS:
        res = [couvert(im, vue80) for im in jeu[n][::4]]; c = {k: sum(k in r for r in res) / 60 for k in ("couteau", "bras")}; ref = ""; bon = not any(c.values())
        if n in COUPS:
            rc = [couvert(im, vue80) for im in classic[n][::4]]; cc = {k: sum(k in r for r in rc) / 60 for k in ("couteau", "bras")}; bon = all(c[k] <= cc[k] + 0.018 for k in c)
            ref = "   (Classic au même coup : couteau %.2f s, bras %.2f s)" % (cc["couteau"], cc["bras"])
        dire("  %-11s %-7s %s%s" % (NOM[n], ok(bon, "réticule : " + NOM[n]), ", ".join("%s %.2f s" % (k, v) for k, v in c.items() if v) or "jamais", ref))

    titre("2 bis. HAUTEUR À L'ÉCRAN (tout le couteau, au 1/60 s) : au-dessus de la barre XP (690 sur 764, 90,3 % de la hauteur) et loin du réticule")
    dire("  pixels d'un écran de 764 de haut, champ 80. Sortie : comptée dès 0,10 s, quand le couteau est entré par le bas. Téléphone (844x390) : barre XP et cartes d'armes.")
    contour = lambda c: np.concatenate([a + (b - a) * np.linspace(0, 1, 6)[:-1, None] for a, b in zip(np.array(c), np.roll(np.array(c), -1, 0))])
    CT = {p: np.concatenate([np.column_stack([np.full(len(k), x), k]) for k in [contour(c[0][0])] for x in (c[0][1], c[0][2])]) for p, c in S.pieces_contours().items()}
    def cadrage(im, fov=80):
        t = math.tan(math.radians(fov / 2)); q = np.concatenate([S.ecran(monde(im, p, CT[p]), t, 2.475, 764)[0] for p in CT]) - [2.475 * 382, 382]
        b, z = S.ecran((BRAS @ im["brasD"].T)[:, :3], t, 2.475, 764); b = b[z > 0.4] - [2.475 * 382, 382]
        w = np.concatenate([S.ecran(monde(im, p, Pt[p]), t, 2.475, 764)[0] for p in CT]) - [2.475 * 382, 382]; u = w * [620 / 764, 620 / 764] + [0, 310]
        dans = lambda x0, x1, y0, y1: (u[:, 0] > x0) & (u[:, 0] < x1) & (u[:, 1] > y0) & (u[:, 1] < y1)
        tel = (dans(-130, 130, 487, 508) | dans(-122, 122, 538, 614) | (np.hypot(u[:, 0] - 140, u[:, 1] - 494) < 24)).mean() * 100
        return q[:, 1].max() + 382, np.linalg.norm(q, axis=1).min(), np.linalg.norm(b, axis=1).min(), b[:, 1].min() + 382, tel
    for n in GESTES:
        J = [(im["t"], *cadrage(im)) for im in jeu[n][::4] if n != mod.SORTIE or im["t"] >= 0.0999]; b = max(J, key=lambda x: x[1]); r = min(J, key=lambda x: x[2])
        f = {k: max(cadrage(im, k)[0] for im in jeu[n][::4] if n != mod.SORTIE or im["t"] >= 0.0999) for k in (60, 100)}
        dire("  %-11s %-7s point le plus bas %3.0f à %.3f s ; réticule : couteau à %.0f px au plus près (%.3f s), bras à %.0f px ; haut du bras à %.0f ; téléphone : couteau caché à %.0f %% en moyenne, %.0f %% au pire ; champ 60 / 100 : plus bas %.0f / %.0f" % (
            NOM[n], ok(b[1] <= 690 and r[2] >= 75, "hauteur : " + NOM[n]), b[1], b[0], r[2], r[0], min(x[3] for x in J), min(x[4] for x in J), sum(x[5] for x in J) / len(J), max(x[5] for x in J), f[60], f[100]))
    im = jeu[a1][0]; dire("  (au repos, comme le Classic : point le plus bas %.0f au champ 80, %.0f au champ 60 ; caché à %.0f %% au téléphone)" % (cadrage(im)[0], cadrage(im, 60)[0], cadrage(im)[4]))

    titre("3. VITESSE MAXIMALE (degrés par seconde ; limite 1 950 par axe, soit 32 degrés par image à 60 i/s ; 2 500 à l'écran)")
    dire("  Coups : pendant le retour visible (dès 0,55 s). La lame, elle, est faite pour être instantanée : sa course en ms.")
    for n in GESTES + COUPS:
        J = [im for im in jeu[n] if n in GESTES or im["t"] >= 0.55]; V = lambda f: max(abs((f(b) - f(a) + 180) % 360 - 180) / H for a, b in zip(J, J[1:]))
        g = lambda k: (lambda im: im["val"].get(k, 0)); ec = lambda im: im["val"]["Paume"] + math.degrees(im["flip"]) + math.degrees(math.atan2(im["pD"][1, 0], im["pD"][0, 0]))
        a, b, e = V(g("Paume")), V(g("Roulis")), V(ec)
        cl = [c for c in G[n]["pieces"].get("Lame", [])]; T = G[n]["duree"] if n in GESTES else 1; C = []
        for i, k in enumerate(cl):
            if k[1] in (0, COURSE) and i >= 2 and abs(cl[i - 2][1] - k[1]) == COURSE: C.append("%.0f ms (%s à %.3f)" % ((k[0] - cl[i - 2][0]) * T * 1000, "sort" if k[1] == 0 else "rentre", k[0] * T))
        dire("  %-11s %-7s Paume %5.0f  Roulis %5.0f  |  à l'écran %5.0f  |  lame : %s" % (NOM[n], ok(a <= 1950 and b <= 1950 and e <= 2500, "vitesse : " + NOM[n]), a, b, e, ", ".join(C) or "ne bouge pas"))

    titre("4. VALEURS DE FIN (tout revient au repos : angles à 0 ou à un tour complet, glissières à 0, main à moins de 0,002) et BUTÉES")
    for n in GESTES + COUPS:
        P = {k: c[-1][1] for k, c in G[n]["pieces"].items()}; bad = {k: v for k, v in P.items() if (abs((v + 180) % 360 - 180) if k in ("Paume", "Roulis") else abs(v)) > 0.001}
        f = [(k, x[1]) for k, c in G[n]["pieces"].items() for x in c if k == "Lame" and not -1e-6 <= x[1] <= COURSE + 1e-6 or k == "Poussoir" and not -1e-6 <= x[1] <= COURSE_P + 1e-6]
        d = G[n].get("droite") if n in GESTES else None; m = max(abs(np.array(d[-1][1:7]))) if d else 0
        dire("  %-11s %-7s %s ; main %.4f ; butées (lame 0 à 1,30, poussoir 0 à 0,20) %s" % (NOM[n], ok(not bad and not f and m < 0.002, "fin : " + NOM[n]), ", ".join("%s %g" % x for x in P.items()), m, "respectées" if not f else "DÉPASSÉES " + str(f)))
    im = [i for i in S.jouer(mod, evt(mod.SORTIE), 0.65, pas=1 / 240)[0] if abs(i["t"] - 0.6) < 1e-6][0]
    d = np.linalg.norm(im["pD"][:3, 3]); a = math.degrees(S.rot_vers(im["pD"])[1])
    dire("  V pendant la sortie (l'inspection part à 0,60 s, sans fondu de la main) : main à %.4f stud et %.2f degré(s) du repos : %s" % (d, a, ok(d < 0.02 and a < 1.5, "main à 0,60 s de la sortie")))
    dire("  Coup pendant la sortie : possible dès %.2f s, comme le Classic (%.2f) ; la lame est verrouillée à 0,160 s : %s" % (G[mod.SORTIE]["bloque"], S.CLASSIC["sortieCouteau"]["bloque"], ok(G[mod.SORTIE]["bloque"] == S.CLASSIC["sortieCouteau"]["bloque"], "délai de frappe")))

    titre("5. SONS ET CONTACTS : chaque choc de la lame a son son, lancé 0,055 s avant (sortie) ou 0,060 s avant (rentrée)")
    C = json.load(open(os.path.join(S.ICI, "contacts.json"), encoding="utf-8"))
    for n in GESTES + COUPS:
        T = G[n]["duree"] if n in GESTES else 1; cl = G[n]["pieces"].get("Lame", []); ch = []
        for i, k in enumerate(cl):
            if k[1] in (0, COURSE) and i >= 2 and abs(cl[i - 2][1] - k[1]) == COURSE: ch.append((k[0] * T, "Sort" if k[1] == 0 else "Rentre"))
        so = [(s[0], s[1]) for s in G[n].get("sons", [])]; t = []
        for tc, sens in ch:
            av = 0.055 if sens == "Sort" else 0.060; e = min((abs(tc - av - s[0]) for s in so if s[1] == "quickdraw" + sens), default=9)
            fic = min((abs(tc - c[0]) for c in C[n]["contacts"]), default=9)
            muet = n in COUPS and sens == "Rentre"                                     # (hors de l'écran : exprès sans bruit)
            t.append("%.3f %s : son %s, contacts.json à %s%s" % (tc, sens, "à %.1f ms de l'instant voulu" % (e * 1000) if not muet else "aucun (hors de l'écran)", "%.1f ms" % (fic * 1000) if not muet else "-", "" if ok(muet or e < 0.002 and fic < 0.002, "son %s %.3f" % (NOM[n], tc)) == "OK" else " À VOIR"))
        dire("  %-11s %s" % (NOM[n], " | ".join(t) or "aucun choc")); dire("              sons : " + (", ".join("%.3f %s x%g" % (s[0], s[1], s[2]) for s in G[n].get("sons", [])) or "aucun"))
    inconnus = [s[1] for n in GESTES + COUPS for s in G[n].get("sons", []) if s[1] not in mod.SONS]; dire("  Tous les noms sont dans SONS : %s ; premier son de chaque coup = le souffle (ArenaJeu le rejoue si on range le couteau tôt) : %s" % (ok(not inconnus, "sons inconnus"), ok(all(G[COUPS[i]]["sons"][0][1] == mod.SWISH[i] for i in (0, 1)), "souffle en premier")))

    titre("6. LA LAME PENDANT LES COUPS : milieu et pointe de la lame visible, face au Classic au même instant")
    dire("  (le touché se calcule avec la lame fantôme du Classic : ici on vérifie que l'image dit la même chose)")
    MIL = np.array([[0, -1.64, 0.0], [0, -2.30, -0.016]]); fen = {COUPS[0]: (0.0, 0.48), COUPS[1]: (0.0, 0.47), COUPS[2]: (0.0, 0.49)}
    ecart = lambda a, b: np.linalg.norm(monde(a, "Teinte_Lame", MIL) - monde(b, "Teinte_Lame", MIL), axis=1)
    for n in COUPS:
        e = max(ecart(a, b).max() for a, b in zip(jeu[n], classic[n]) if fen[n][0] <= a["t"] <= fen[n][1]); v = max(abs(a["val"]["Lame"]) for a in jeu[n] if a["t"] <= fen[n][1])
        dire("  %-11s %-7s de %.2f à %.2f s : écart maximal %.4f stud ; lame rentrée de %.3f au plus (0 = verrouillée)" % (NOM[n], ok(e < 0.01 and v < 1e-6, "lame du " + NOM[n]), *fen[n], e, v))
    dire("  Fenêtres de touche du Classic : coup 1 de 0 à 0,19 s, coup 2 de 0,06 à 0,45 s ; coups enchaînés dès 0,48 s.")
    dire("  Coup lancé au milieu d'un geste : pire départ possible (tous les 1/60 s). Écart du milieu de la lame avec le Classic / course qui reste à la lame (doit être 0 dès 50 ms) :")
    for n in GESTES:
        for num in (1, 2):
            pire, reste = {}, {}
            for k in range(0 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
                t0 = k / 60; d0 = max(0, k - 2); J, _ = S.jouer(mod, [(0, "geste", n), (t0, "coup", num)], t0 + 0.12, debut=d0); R, _ = S.jouer(None, [(0, "coup", num)], 0.12)
                for i, r in enumerate(R):
                    q = J[k - d0 + i]; e = np.linalg.norm(monde(q, "Teinte_Lame", MIL[:1]) - monde(r, "Teinte_Lame", MIL[:1])); pire[i] = max(pire.get(i, 0), e); reste[i] = max(reste.get(i, 0), q["val"]["Lame"])
            dire("  %-11s coup %d %-6s : " % (NOM[n], num, ok(max(reste[i] for i in range(3, 8)) < 1e-6, "lame pas sortie à 50 ms, " + NOM[n])) + "  ".join("%.0f ms %.2f/%.2f" % (i * 1000 / 60, pire[i], reste[i]) for i in range(8)))
    J, _ = S.jouer(mod, [(0, "coup", 1), (0.48, "coup", 2), (0.96, "coup", 1)], 1.45, pas=H)
    v = max(im["val"]["Lame"] for im in J); dire("  Coups enchaînés au plus vite (0,48 s) : la lame ne quitte jamais son verrou : %s (%.3f)" % (ok(v < 1e-6, "coups enchaînés"), v))
    pire = 0
    for k in range(29, 47):
        t0 = k / 60; J, _ = S.jouer(mod, [(0, "coup", 1), (t0, "coup", 2)], t0 + 0.12)
        pire = max(pire, max(im["val"]["Lame"] for im in J if im["t"] >= t0 + 0.049))
    dire("  Coup 2 lancé pendant le retour du coup 1, à toute image (0,48 à 0,77 s) : lame dehors 50 ms après au pire (la touche du coup 2 commence à 0,06 s) : %s (%.3f)" % (ok(pire < 1e-6, "coup 2 pendant le retour"), pire))

    titre("7. AUTRES ÉCRANS : le bout du bras (côté coude) apparaît-il ? les pièces passent-elles trop près de l'œil ? le réticule reste-t-il libre ?")
    for fov, asp, nom in ((60, 16 / 9, "60"), (80, 16 / 9, "80"), (100, 16 / 9, "100"), (80, 20 / 9, "80 en 20:9"), (100, 20 / 9, "100 en 20:9")):
        v = dict(tan=math.tan(math.radians(fov / 2)), asp=asp); bilan = []
        for n in GESTES + COUPS:
            J = S.jouer(mod, evt(n), G[n]["duree"], pas=1 / 120, fov=fov, aspect=asp)[0]; pres = 9
            CJ = S.jouer(None, evt(n), 0.8, pas=1 / 120, fov=fov, aspect=asp)[0] if n in COUPS else []
            def bout(im):
                for cle, lg in (("brasD", S._b[6]), ("brasG", 4.8)):
                    q = np.array([(im[cle] @ np.array([x, y, lg, 1]))[:3] for x in (-.5, -.25, 0, .25, .5) for y in (-.485, 0, .485)]); e, z = S.ecran(q, v["tan"], asp)
                    if ((z > 0.4) & (e[:, 0] > 0) & (e[:, 0] < 1080 * asp) & (e[:, 1] > 0) & (e[:, 1] < 1080)).any(): return True
                return False
            vu = sum(bout(im) for im in J) / 120; vc = sum(bout(im) for im in CJ) / 120
            for im in J:
                if n in COUPS and im["t"] < 0.5: continue
                pres = min(pres, min(-monde(im, p, Pt[p])[:, 2].max() for p in Pt))
            ret = [im["t"] for im in jeu[n][::4] if couvert(im, v)] if n in GESTES else []
            bon = ok(vu <= vc and pres > 0.42 and not ret, "champ %s : %s" % (nom, NOM[n]))
            bilan.append("%s %s (bras %.2f s%s, au plus près %.1f%s)" % (NOM[n], bon, vu, ", Classic %.2f" % vc if n in COUPS else "", pres, ", réticule %.2f s" % (len(ret) / 60) if ret else ""))
        dire("  champ %-12s " % nom + " ; ".join(bilan))

    titre("8. RELANCE EN RAFALE ET COUPURES : à chaque image possible, plus grand saut d'une image à la suivante (60 i/s)")
    dire("  saut = déplacement à l'écran de la bouche du manche et de son talon, en pixels à 1080p (la pointe est à part : elle est faite pour jaillir).")
    B = {"bouche": [0, -1.04, 0], "talon": [0, .70, 0]}
    def sauts(J, quoi="manche"):
        P = [("Corps_Manche", c) for c in B.values()] if quoi == "manche" else [("Teinte_Lame", [0, -2.3, -.016])]
        q = np.array([[S.ecran(monde(im, p, np.array([c])), TAN80, 16 / 9)[0][0] for p, c in P] for im in J]); return np.linalg.norm(np.diff(q, axis=0), axis=2).max(1)
    def glisse(im):                                              # la lame reste-t-elle dans son manche ? (écart en travers)
        a = np.linalg.inv(S.place(im, "Corps_Manche")) @ S.place(im, "Teinte_Lame"); return max(abs(a[0, 3]), abs(a[2, 3]))
    for n in GESTES:
        seul = sauts(S.jouer(mod, evt(n), G[n]["duree"])[0]).max()
        for quoi in ("V", "coup"):
            if quoi == "V" and n == mod.SORTIE: continue
            pire, dec, arr = (0, 0), 0, 0
            for k in range(1 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
                t0 = k / 60; J = S.jouer(mod, [(0, "geste", n), (t0, "V") if quoi == "V" else (t0, "coup", 1)], t0 + 0.25, debut=max(0, k - 2))[0]
                if quoi == "V":
                    pire = max(pire, (sauts(J).max(), t0)); K = [im for im in J if im["t"] >= t0]
                    if K[0]["val"]["Lame"] > 0.02: arr = max(arr, 1.30 - min(im["val"]["Lame"] for im in K if t0 + 0.034 <= im["t"] <= t0 + 0.13))
                dec = max(dec, max(glisse(i) for i in J))
            if quoi == "V": dire("  %-11s coupée par V       %-7s saut maximal du manche %4.0f px par image (coupée à %.3f s ; geste non coupé : %.0f px) ; lame rentrée qui ressort pour rien : %.3f stud ; lame hors de son rail %.4f" % (NOM[n], ok(pire[0] < 200 and arr < 0.06 and dec < 1e-6, "rafale : " + NOM[n]), *pire, seul, arr, dec))
            else: dire("  %-11s coupée par un coup %-7s lame hors de son rail %.4f (0 = toujours assemblés) ; la main saute comme celle du Classic" % (NOM[n], ok(dec < 1e-6, "rail : " + NOM[n]), dec))

    titre("9. ÉCHELLE : l'image à ECHELLE_VUE 0,25 (réduit et rapproché) est-elle la même ?")
    im = jeu[A][200]; P = monde(im, "Teinte_Lame", Pt["Teinte_Lame"]); dire("  écart maximal : %.6f px" % abs(S.ecran(P, TAN80, 16 / 9)[0] - S.ecran(P * 0.25, TAN80, 16 / 9)[0]).max())
    try:
        import verif_moteur; titre("10. LE VRAI CODE DU JEU (Couteaux.lua et les fonctions d'ArenaJeu, exécutés par LuaJIT) FACE AU SIMULATEUR"); verif_moteur.comparer(S, mod, dire, ok)
    except FileNotFoundError as e: dire("  non fait :", e)
    dire(); dire("À VOIR : " + ("rien" if not alertes else "".join("\n  - " + a for a in alertes)))
    open(os.path.join(S.ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
