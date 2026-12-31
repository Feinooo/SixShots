"""SIX SHOTS, WINGBEAT (Monarch) : contrôle chiffré des gestes. Lancé par simuler.py -- controle ; écrit controle.txt (ce dossier).
Tout est mesuré sur AnimsMonarch.lua rejoué par simuler.py, au pas de 1/240 s (sauf mention)."""
import json, math, os, sys
import numpy as np

def tout(S, opt):
    mod = S.Module(); G = mod.GESTES; att = S.attributs(); L = []; alertes = []
    def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1])
    def titre(t): dire(); dire(t); dire("-" * len(t))
    def ok(c, texte):
        if not c: alertes.append(texte)
        return "OK" if c else "À VOIR"
    NOM = {mod.SORTIE: "sortie", mod.INSPECTIONS[0]: "inspection A", mod.INSPECTIONS[1]: "inspection B", mod.ATTENTES[0]: "attente A", mod.ATTENTES[1]: "attente B",
           mod.COUPS[0]: "coup 1", mod.COUPS[1]: "coup 2", mod.COUPS[2]: "coupe"}
    GESTES = [mod.SORTIE, *mod.INSPECTIONS, *mod.ATTENTES]; COUPS = mod.COUPS; Pt = S.points_pleins(0.03)
    def evt(n): return [(0, "geste", n)] if n in GESTES else [(0, "coup", COUPS.index(n) + 1)] if COUPS.index(n) < 2 else [(0, "coupe")]
    H = 1 / 240; jeu = {n: S.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GESTES + COUPS}
    classic = {n: S.jouer(None, [(0, "coup", i + 1)] if i < 2 else [(0, "coupe")], 0.80, pas=H)[0] for i, n in enumerate(COUPS)}
    monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ S.place(im, piece).T)[:, :3]
    GROUPES = {"lame": ["Teinte_Lame"], "aile B": ["Corps_MancheB"], "aile A": ["Corps_MancheA"]}

    dire("WINGBEAT (Monarch) : contrôle des gestes, écrit par simuler.py -- controle. Ne pas remplir à la main.")
    dire("Module : AnimsMonarch.lua ; formules et nombres lus dans src/ (ArenaJeu.client.lua) ; pas de temps 1/240 s.")

    titre("1. POING ET AVANT-BRAS TRAVERSÉS (bloc du bras droit, 0,96 x 0,93, prolongé jusqu'au coude)")
    dire("Tenu dans la main, donc dans le poing par construction : l'aile A ; la lame rangée dedans (L > 165) ; l'aile B rabattue contre l'aile A (moins de 25 degrés).")
    dire("Compté comme traversé : la lame ou l'aile B dans le bloc hors de ces positions, à plus de 0,02 stud de profondeur, et dans l'écran.")
    def dedans_ecran(P):
        q, z = S.ecran(P, math.tan(math.radians(40)), 16 / 9); return ((z > 0.4) & (q[:, 0] > 0) & (q[:, 0] < 1920) & (q[:, 1] > 0) & (q[:, 1] < 1080)).any()
    for n in GESTES + COUPS:
        r = {}
        for im in jeu[n]:
            v = im["val"]; s = (v["Lame"] + v["MancheB"]) % 360; tenu = {"lame": v["Lame"] > 165, "aile B": min(s, 360 - s) < 25}
            if n in COUPS and all(abs(x) < 1e-6 for x in v.values()): continue        # (couteau verrouillé : place et bras du Classic, à l'identique)
            for g in ("lame", "aile B"):
                if tenu[g]: continue
                P = monde(im, GROUPES[g][0], Pt[GROUPES[g][0]]); m, p = S.dans_poing(P, im["brasD"])
                if p > 0.02 and dedans_ecran(P[m]): r.setdefault(g, []).append((p, im["t"], v["Lame"], v["MancheB"]))
        txt = "rien" if not r else " ; ".join("%s : %.0f ms, au pire %.2f stud à %.3f s (L %.0f, B %.0f)" % (g, len(l) * H * 1000, *max(l)) for g, l in r.items())
        dire("  %-13s %-7s %s" % (NOM[n], ok(not r or max(x[0] for l in r.values() for x in l) < 0.06, "poing traversé : " + NOM[n]), txt))

    titre("2. RÉTICULE (carré de 80 px autour du centre, écran 1080p) : caché par le couteau ? par le bras ?")
    BRAS = np.array([(x, y, -0.5 + i * 0.05, 1) for i in range(81) for x in np.linspace(-.48, .48, 9) for y in np.linspace(-.465, .465, 9)])
    def couvert(im, vue):
        z = {}
        for g, ps in GROUPES.items():
            q, prof = S.ecran(monde(im, ps[0], Pt[ps[0]]), vue["tan"], vue["asp"]); q = q[prof > 0.4]; c = np.array([540 * vue["asp"], 540])
            if len(q) and (abs(q - c).max(1) < 40).any(): z[g] = 1
        q, prof = S.ecran((BRAS @ im["brasD"].T)[:, :3], vue["tan"], vue["asp"]); q = q[prof > 0.4]
        if len(q) and (abs(q - [540 * vue["asp"], 540]).max(1) < 40).any(): z["bras"] = 1
        return z
    vue80 = dict(tan=math.tan(math.radians(40)), asp=16 / 9)
    for n in GESTES + COUPS:
        res = [couvert(im, vue80) for im in jeu[n][::4]]; c = {k: sum(k in r for r in res) / 60 for k in ("lame", "aile A", "aile B", "bras")}
        ref = ""
        if n in COUPS:
            rc = [couvert(im, vue80) for im in classic[n][::4]]; ref = "   (Classic au même coup : lame %.2f s, bras %.2f s)" % (sum("lame" in r for r in rc) / 60, sum("bras" in r for r in rc) / 60)
        t = ", ".join("%s %.2f s" % (k, v) for k, v in c.items() if v)
        dire("  %-13s %-7s %s%s" % (NOM[n], ok(n in COUPS or not t, "réticule : " + NOM[n]), t or "jamais", ref))

    titre("2 bis. HAUTEUR À L'ÉCRAN (tout le couteau, au 1/60 s) : au-dessus de la barre XP (690 sur 764, 90,3 % de la hauteur) et loin du réticule")
    dire("  pixels d'un écran de 764 de haut, champ 80 (vérifié face à une capture du jeu : inspection A à 0,65 s, pivots à y 563 et pointe à y 755 avant correction, les mêmes dans le jeu)")
    dire("  sortie : comptée dès 0,10 s, quand le couteau entre par le bas. Téléphone (844x390, BarrePasse) : barre entre 78,5 et 82 % de la hauteur, cartes d'armes sous 87 %.")
    contour = lambda c: np.concatenate([a + (b - a) * np.linspace(0, 1, 6)[:-1, None] for a, b in zip(np.array(c), np.roll(np.array(c), -1, 0))])
    CT = {p: np.concatenate([np.column_stack([np.full(len(k), x), k]) for k in [contour(L[0][0])] for x in (L[0][1], L[-1][1])]) for p, L in S.pieces_contours().items() if p in ("Teinte_Lame", "Corps_MancheA", "Corps_MancheB")}
    def cadrage(im, fov=80):
        t = math.tan(math.radians(fov / 2)); q = np.concatenate([S.ecran(monde(im, p, CT[p]), t, 2.475, 764)[0] for p in CT]) - [2.475 * 382, 382]
        b, z = S.ecran((BRAS @ im["brasD"].T)[:, :3], t, 2.475, 764); b = b[z > 0.4] - [2.475 * 382, 382]
        w = np.concatenate([S.ecran(monde(im, p, Pt[p]), t, 2.475, 764)[0] for p in CT]) - [2.475 * 382, 382]; u = w * [620 / 764, 620 / 764] + [0, 310]   # (unités du HUD de téléphone, 620 de haut)
        dans = lambda x0, x1, y0, y1: (u[:, 0] > x0) & (u[:, 0] < x1) & (u[:, 1] > y0) & (u[:, 1] < y1)
        tel = (dans(-130, 130, 487, 508) | dans(-122, 122, 538, 614) | (np.hypot(u[:, 0] - 140, u[:, 1] - 494) < 24)).mean() * 100
        return q[:, 1].max() + 384, np.linalg.norm(q, axis=1).min(), np.linalg.norm(b, axis=1).min(), b[:, 1].min() + 382, tel
    for n in GESTES:
        J = [(im["t"], *cadrage(im)) for im in jeu[n][::4] if n != mod.SORTIE or im["t"] >= 0.0999]; b = max(J, key=lambda x: x[1]); r = min(J, key=lambda x: x[2]); f = {k: max(cadrage(im, k)[0] for im in jeu[n][::4] if n != mod.SORTIE or im["t"] >= 0.0999) for k in (60, 100)}
        dire("  %-13s %-7s point le plus bas %3.0f à %.3f s ; réticule : couteau à %.0f px au plus près (%.3f s, %d image(s) sous 90 px), bras à %.0f px ; haut du bras à %.0f ; téléphone : couteau caché par la barre et les cartes d'armes à %.0f %% en moyenne, %.0f %% au pire ; champ 60 / 100 : plus bas %.0f / %.0f" % (NOM[n], ok(b[1] <= 690 and r[2] >= 75, "hauteur : " + NOM[n]),
             b[1], b[0], r[2], r[0], sum(x[2] < 90 for x in J), min(x[3] for x in J), min(x[4] for x in J), sum(x[5] for x in J) / len(J), max(x[5] for x in J), f[60], f[100]))
    im = jeu[mod.ATTENTES[0]][0]; dire("  (au repos, le couteau du Classic comme celui-ci : point le plus bas %.0f au champ 80, %.0f au champ 60 ; caché à %.0f %% au téléphone)" % (cadrage(im)[0], cadrage(im, 60)[0], cadrage(im)[4]))

    titre("3. VITESSE MAXIMALE PAR PIÈCE (degrés par seconde ; limites : 1 950 par axe, soit 32 degrés par image à 60 i/s ; 2 500 à l'écran, soit 42)")
    dire("  relative = autour de son axe ; à l'écran = somme lame + aile B + paume + flip (ce que l'œil voit). Coups : pendant le retour visible (dès 0,55 s).")
    for n in GESTES + COUPS:
        J = [im for im in jeu[n] if n in GESTES or im["t"] >= 0.55]; V = lambda f: max(abs((f(b) - f(a) + 180) % 360 - 180) / H for a, b in zip(J, J[1:]))
        g = lambda k: (lambda im: im["val"].get(k, 0)); fl = lambda im: math.degrees(im["flip"]); eL = lambda im: im["val"]["Lame"] + im["val"]["Paume"] + fl(im); eB = lambda im: eL(im) + im["val"]["MancheB"]
        a = [V(g(k)) for k in ("Lame", "MancheB", "Paume", "Roulis")] + [V(eL), V(eB)]
        dire("  %-13s %-7s Lame %5.0f  MancheB %5.0f  Paume %5.0f  Roulis %5.0f  |  à l'écran : lame %5.0f, aile B %5.0f  |  Avance %.1f studs/s" % (NOM[n], ok(max(a[:4]) <= 1950 and max(a[4:]) <= 2500, "vitesse : " + NOM[n]), *a, V(g("Avance"))))

    titre("4. VALEURS DE FIN (tout doit revenir au repos : angles à 0 ou à un tour complet, glissières à 0, main à moins de 0,002)")
    for n in GESTES + COUPS:
        P = {k: c[-1][1] for k, c in G[n]["pieces"].items()}; bad = {k: v for k, v in P.items() if (abs((v + 180) % 360 - 180) if k not in ("Avance", "Dos") else abs(v)) > 0.01}
        f = [k for k, c in G[n]["pieces"].items() for x in c if k in ("Lame", "MancheB") and not -0.01 <= x[1] <= 180.01]
        d = G[n].get("droite"); m = max(abs(np.array(d[-1][1:7]))) if d else 0; fl = G[n]["flip"][-1][1] if G[n].get("flip") else 0
        dire("  %-13s %-7s %s ; main %.3f ; flip %.1f ; butées (0 à 180) %s" % (NOM[n], ok(not bad and not f and m < 0.002 and fl == 0, "fin : " + NOM[n]), ", ".join("%s %g" % x for x in P.items()), m, fl, "respectées" if not f else "DÉPASSÉES " + str(f)))
    im = [i for i in S.jouer(mod, evt(mod.SORTIE), 0.65, pas=1 / 240)[0] if abs(i["t"] - 0.6) < 1e-6][0]
    d = np.linalg.norm(im["pD"][:3, 3]); a = math.degrees(S.rot_vers(im["pD"])[1])
    dire("  V pendant la sortie (l'inspection part à 0,60 s, sans fondu de la main) : main à %.3f stud et %.1f degré(s) du repos (saut d'une image : %.0f px) : %s" % (d, a, d * 160, ok(d < 0.035 and a < 2, "main à 0,60 s de la sortie")))

    titre("5. CONTACTS : chocs trouvés dans les courbes (une pièce atteint sa butée à plus de 150 degrés/s) face à contacts.json")
    C = json.load(open(os.path.join(S.ICI, "contacts.json"), encoding="utf-8"))
    for n in GESTES:
        dur = G[n]["duree"]; ch = []
        for k in ("Lame", "MancheB"):
            c = G[n]["pieces"].get(k, [])
            for a, b in zip(c, c[1:]):
                if b[1] in (0, 180) and abs(b[1] - a[1]) > 0.5:
                    v = (b[1] - S.valeur(c, b[0] - 1e-3 / dur)) / 1e-3
                    if abs(v) > 150: ch.append((b[0] * dur, k, b[1], abs(v)))
        ch.sort(); fic = {mod.SORTIE: "MN_Sortie", mod.INSPECTIONS[0]: "MN_InspectA", mod.INSPECTIONS[1]: "MN_InspectB", mod.ATTENTES[0]: "MN_AttenteA", mod.ATTENTES[1]: "MN_AttenteB"}[n]
        dire("  %-13s chocs : %s" % (NOM[n], " ; ".join("%.3f %s à %d (%d/s)" % (t, k, b, v) for t, k, b, v in ch if v > 400)))
        for t, nom in C[fic]:
            if any(x in nom.lower() for x in ("tic", "clac")): e = min(abs(t - x[0]) for x in ch); dire("      %-18s %.3f : choc le plus proche à %.0f ms : %s" % (nom, t, e * 1000, ok(e < 0.006, "contact %s %.3f" % (fic, t))))
    dire("  Coups : son du retour 1 à 0,670 s, du retour 2 à 0,660 s ; chocs des courbes : " + " ; ".join("%s %s" % (NOM[n], ", ".join("%.3f %s" % (b[0], k) for k in ("Lame", "MancheB") for c in [G[n]["pieces"].get(k, [])] for a, b in zip(c, c[1:]) if b[1] == 0 and a[1] > 20)) for n in COUPS))

    titre("6. LA LAME PENDANT LES COUPS : milieu et pointe de la lame visible, face au Classic au même instant")
    dire("  (coupe : jusqu'à 0,48 s, ensuite le couteau est caché par le bras puis revient)"); dire("  (le touché se calcule avec la lame fantôme du Classic : ici on vérifie que l'image dit la même chose)")
    MIL = np.array([[0, -1.64, 0.0], [0, -2.30, -0.016]])
    fen = {COUPS[0]: (0.0, 0.19), COUPS[1]: (0.06, 0.45), COUPS[2]: (0.0, 0.48)}
    def ecart(a, b): return np.linalg.norm(monde(a, "Teinte_Lame", MIL) - monde(b, "Teinte_Lame", MIL), axis=1)
    for n in COUPS:
        e = max(ecart(a, b).max() for a, b in zip(jeu[n], classic[n]) if fen[n][0] <= a["t"] <= fen[n][1]); v = max(max(abs(a["val"]["Lame"]), abs(a["val"]["MancheB"])) for a in jeu[n] if a["t"] <= fen[n][1])
        dire("  %-13s %-7s de %.2f à %.2f s : écart maximal %.4f stud ; pièces à %.1f degré(s) au plus (0 = ouvert, verrouillé)" % (NOM[n], ok(e < 0.01, "lame du " + NOM[n]), *fen[n], e, v))
    dire("  Coup lancé au milieu d'un geste (les pièces rejoignent leur place en 0,08 s) : écart restant du milieu de la lame, pire départ possible (tous les 1/60 s) :")
    for n in GESTES:
        for num in (1, 2):
            pire = {}
            for k in range(0 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
                t0 = k / 60; d0 = max(0, k - 2); J, _ = S.jouer(mod, [(0, "geste", n), (t0, "coup", num)], t0 + 0.12, debut=d0); R, _ = S.jouer(None, [(0, "coup", num)], 0.12)
                for i, r in enumerate(R):
                    e = np.linalg.norm(monde(J[k - d0 + i], "Teinte_Lame", MIL[:1]) - monde(r, "Teinte_Lame", MIL[:1]))
                    if e > pire.get(i, (0,))[0]: pire[i] = (e, t0)
            dire("  %-13s coup %d : " % (NOM[n], num) + "  ".join("%.0f ms %.2f" % (i * 1000 / 60, pire.get(i, (0,))[0]) for i in range(0, 8)) + " stud")
    for n in ("sortieCouteau", "inspectionCouteau"):              # la même mesure sur les gestes du Classic, pour comparer
        pire = {}
        for k in range(10, int(S.CLASSIC[n]["duree"] * 60) + 1):
            J, _ = S.jouer(None, [(0, "geste", n), (k / 60, "coup", 1)], k / 60 + 0.12, debut=k - 2); R, _ = S.jouer(None, [(0, "coup", 1)], 0.12)
            for i, r in enumerate(R): pire[i] = max(pire.get(i, 0), np.linalg.norm(monde(J[2 + i], "Teinte_Lame", MIL[:1]) - monde(r, "Teinte_Lame", MIL[:1])))
        dire("  (Classic, %s, coup 1 : " % n + "  ".join("%.0f ms %.2f" % (i * 1000 / 60, pire[i]) for i in range(8)) + " stud)")

    titre("7. AUTRES ÉCRANS : le bout du bras (côté coude) apparaît-il ? les pièces passent-elles trop près de l'œil ?")
    for fov, asp, nom in ((60, 16 / 9, "60"), (80, 16 / 9, "80"), (100, 16 / 9, "100"), (80, 20 / 9, "80 en 20:9"), (100, 20 / 9, "100 en 20:9")):
        for n in GESTES + COUPS:
            J = S.jouer(mod, evt(n), G[n]["duree"], pas=1 / 120, fov=fov, aspect=asp)[0]; vu, pres, K = 0, 9, []
            CJ = S.jouer(None, evt(n) if n in COUPS else [], 0.8, pas=1 / 120, fov=fov, aspect=asp)[0] if n in COUPS else []
            def bout(im):
                for cle, lg in (("brasD", S._b[6]), ("brasG", 4.8)):
                    q = np.array([(im[cle] @ np.array([x, y, lg, 1]))[:3] for x in (-.5, -.25, 0, .25, .5) for y in (-.485, 0, .485)]); e, z = S.ecran(q, math.tan(math.radians(fov / 2)), asp)
                    if ((z > 0.4) & (e[:, 0] > 0) & (e[:, 0] < 1080 * asp) & (e[:, 1] > 0) & (e[:, 1] < 1080)).any(): return True
                return False
            vu = sum(bout(im) for im in J) / 120; vc = sum(bout(im) for im in CJ) / 120
            for im in J:
                if n in COUPS and im["t"] < 0.5: continue
                pres = min(pres, min(-monde(im, p, Pt[p])[:, 2].max() for p in Pt))
            if vu > 0 or fov == 80 and asp < 2 or pres < 0.45: dire("  champ %-12s %-13s %-7s bout du bras visible %.2f s%s ; pièce la plus proche de l'œil à %.2f (plan proche 0,40)" % (nom, NOM[n], ok(vu <= vc and pres > 0.42, "bras %s : %s" % (nom, NOM[n])), vu, " (Classic %.2f s)" % vc if n in COUPS else "", pres))
        v = dict(tan=math.tan(math.radians(fov / 2)), asp=asp); c = {NOM[n]: sum(bool(couvert(im, v)) for im in jeu[n][::4]) / 60 for n in GESTES}
        for n in GESTES:
            q = [(im["t"], couvert(im, v)) for im in jeu[n][::4]]
            if any(r for _, r in q): dire("      %s : %s" % (NOM[n], ", ".join("%.3f s %s" % (t, "+".join(r)) for t, r in q if r)))
        dire("  champ %-12s réticule caché par un geste : %s ; poing traversé : comme au § 1 (le bras ne dépend du champ que pendant un coup)" % (nom, ", ".join("%s %.2f s" % x for x in c.items() if x[1]) or "jamais"))

    titre("8. RELANCE EN RAFALE ET COUPURES : à chaque image possible, plus grand saut d'une image à la suivante (60 i/s)")
    dire("  ArenaJeu (vers la ligne 10373) mélange une seconde fois les pièces d'une inspection relancée (`f.extras`), en ligne droite : elles se décollent.")
    dire("  saut = déplacement à l'écran de la pointe, du bout de l'aile B et du bout de l'aile A, en pixels à 1080p ; « seul » = le geste non coupé.")
    B = {"Teinte_Lame": [0, -2.3, -.016], "Corps_MancheB": [0, .45, -.2], "Corps_MancheA": [0, .45, .2]}
    def sauts(J): 
        q = np.array([[S.ecran(monde(im, p, np.array([c])), vue80["tan"], vue80["asp"])[0][0] for p, c in B.items()] for im in J]); return np.linalg.norm(np.diff(q, axis=0), axis=2).max(1)
    def jointures(im):                                           # les pivots restent-ils assemblés ? (écart entre deux pièces au même axe)
        a = np.array([[0, -.98, .085]]); b = np.array([[0, -.98, -.085]])
        return max(np.linalg.norm(monde(im, "Corps_MancheA", a) - monde(im, "Teinte_Lame", a)), np.linalg.norm(monde(im, "Corps_MancheB", b) - monde(im, "Teinte_Lame", b)))
    for n in mod.INSPECTIONS + mod.ATTENTES + [mod.SORTIE]:
        seul = sauts(S.jouer(mod, evt(n), G[n]["duree"])[0]).max()
        for quoi, ev in (("V", "V"), ("coup 1", "coup")):
            if quoi == "V" and n == mod.SORTIE: continue
            pire, pire1, dec, dec1 = (0, 0), 0, (0, 0), 0
            for k in range(1 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
                t0 = k / 60; e = (t0, "V") if ev == "V" else (t0, "coup", 1)
                for dbl in (True, False):
                    J = S.jouer(mod, [(0, "geste", n), e], t0 + 0.12, debut=max(0, k - 2), fondu_double=dbl)[0]
                    s = sauts(J).max() if ev == "V" else 0; pire, pire1 = (max(pire, (s, t0)), pire1) if dbl else (pire, max(pire1, s))
                    d = max(jointures(i) for i in J)
                    if dbl: dec = max(dec, (d, t0))
                    else: dec1 = max(dec1, d)
            if ev == "V": dire("  %-13s coupée par V      : sans le second fondu : saut maximal %4.0f px, pièces décollées %.3f stud | dans le jeu d'aujourd'hui : %4.0f px, %.3f stud (coupée à %.3f s) | geste non coupé : %4.0f px" % (NOM[n], pire1, dec1, pire[0], *dec, seul))
            else: dire("  %-13s coupée par un coup : pièces décollées de leur axe %.4f stud (0 = toujours assemblées) ; le coup lui-même saute comme le Classic" % (NOM[n], dec[0]))

    titre("9. ÉCHELLE : l'image à ECHELLE_VUE 0,25 (réduit et rapproché) est-elle la même ?")
    im = jeu[mod.INSPECTIONS[0]][200]; P = monde(im, "Teinte_Lame", Pt["Teinte_Lame"]); e1, _ = S.ecran(P, vue80["tan"], vue80["asp"]); e2, _ = S.ecran(P * 0.25, vue80["tan"], vue80["asp"])
    dire("  écart maximal : %.6f px" % abs(e1 - e2).max())
    try:
        import verif_moteur; titre("10. LE VRAI CODE DU JEU (Couteaux.lua et les fonctions d'ArenaJeu, exécutés par LuaJIT) FACE AU SIMULATEUR"); verif_moteur.comparer(S, mod, dire, ok)
    except FileNotFoundError as e: dire("  non fait :", e)
    dire(); dire("À VOIR : " + ("rien" if not alertes else "".join("\n  - " + a for a in alertes)))
    open(os.path.join(S.ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
