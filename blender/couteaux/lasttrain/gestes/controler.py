"""SIX SHOTS, LAST TRAIN : contrôle chiffré des gestes et de l'état vivant. Lancé par simuler.py -- controle ; écrit controle.txt (ce dossier).
Tout est mesuré sur AnimsLastTrain.lua exécuté dans le vrai Couteaux.lua (moteur.py), au pas de 1/240 s (sauf mention)."""
import json, math, os, struct, zlib
import numpy as np

def png(chemin):
    """PNG 8 bits RVBA -> tableau 0..1 (sans dépendance)"""
    d = open(chemin, "rb").read(); i, z = 8, b""
    while i < len(d):
        n, t = struct.unpack(">I4s", d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, prof, typ = struct.unpack(">IIBB", c[:10])
        if t == b"IDAT": z += c
    assert prof == 8 and typ == 6; r = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * 4); o = np.zeros((h, w * 4), int); av = np.zeros(w * 4, int)
    for y in range(h):
        f, l = r[y, 0], r[y, 1:].astype(int)
        if f == 1:
            for x in range(4, w * 4): l[x] = (l[x] + l[x - 4]) & 255
        elif f == 2: l = (l + av) & 255
        elif f in (3, 4):
            for x in range(w * 4):
                a = l[x - 4] if x > 3 else 0; b = av[x]; c = av[x - 4] if x > 3 else 0
                if f == 3: l[x] = (l[x] + (a + b) // 2) & 255
                else:
                    p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c); l[x] = (l[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        o[y] = av = l
    return o.reshape(h, w, 4) / 255

def tout(S, opt):
    mod = S.Module(); G = mod.GESTES; L = []; alertes = []
    def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1])
    def titre(t): dire(); dire(t); dire("-" * len(t))
    def ok(c, texte):
        if not c: alertes.append(texte)
        return "OK" if c else "À VOIR"
    INSP = mod.INSPECTIONS[0]; A1, A2 = mod.ATTENTES; COUPS = mod.COUPS; GESTES = [mod.SORTIE, INSP, A1, A2]
    NOM = {mod.SORTIE: "sortie", INSP: "inspection", A1: "attente A", A2: "attente B", COUPS[0]: "coup 1", COUPS[1]: "coup 2", COUPS[2]: "coupe"}
    Pt = S.points_pleins(0.04); AV = {k: v[v[:, 1] < -0.45] for k, v in Pt.items() if k not in ("Corps_Manche", "Corps_Pommeau", "Corps_Foyer")}
    def evt(n): return [(0, "geste", n)] if n in GESTES else [(0, "coup", COUPS.index(n) + 1)] if COUPS.index(n) < 2 else [(0, "coupe")]
    H = 1 / 240; jeu = {n: S.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GESTES + COUPS}
    classic = {n: S.jouer(None, [(0, "coup", i + 1)] if i < 2 else [(0, "coupe")], 0.80, pas=H)[0] for i, n in enumerate(COUPS)}
    monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ S.place(im, piece).T)[:, :3]
    TAN = lambda fov: math.tan(math.radians(fov / 2))
    dire("LAST TRAIN : contrôle des gestes et de l'état vivant, écrit par simuler.py -- controle. Ne pas remplir à la main.")
    dire("Module : AnimsLastTrain.lua dans le vrai Couteaux.lua (LuaJIT) ; formules et nombres lus dans src/ (ArenaJeu.client.lua) ; pas de temps 1/240 s ; volumes : " + ("le vrai modèle (Knife_LastTrain.fbx)." if os.path.exists(S.POINTS) else "silhouettes.py."))

    titre("1. POING ET AVANT-BRAS TRAVERSÉS (bloc du bras droit, 0,96 x 0,93, prolongé jusqu'au coude)")
    dire("  Tenu dans le poing par construction : le manche, le pommeau, le châssis au-dessus de y -0,45 (et les braises, enfermées dans le châssis). Compté : tout le reste, dans l'écran, s'il entre de 0,06 stud (10 px) de plus qu'au repos.")
    dire("  Coups : au retour (dès 0,55 s). Avant, la place du couteau et celle du bras sont celles du Classic, qui passent l'une dans l'autre hors champ ou en 1 ou 2 images.")
    ENTRE = {g: max(0.02, S.dans_poing(monde(jeu[A1][0], g, P0), jeu[A1][0]["brasD"])[1]) for g, P0 in AV.items()}; dire("  (au repos : " + ", ".join("%s %.2f" % (g.replace("Corps_", ""), v) for g, v in ENTRE.items() if v > .02) + ")")
    def vus(P):
        q, z = S.ecran(P, TAN(80), 16 / 9); return ((z > 0.4) & (q[:, 0] > 0) & (q[:, 0] < 1920) & (q[:, 1] > 0) & (q[:, 1] < 1080)).any()
    for n in GESTES + COUPS:
        r = {}
        for im in jeu[n][::2]:
            if n in COUPS and im["t"] < .55: continue
            for g, P0 in AV.items():
                P = monde(im, g, P0); m, p = S.dans_poing(P, im["brasD"])
                if p > ENTRE[g] + .06 and vus(P[m]): r.setdefault(g, []).append((p, im["t"]))
        dire("  %-11s %-7s %s" % (NOM[n], ok(not r, "poing traversé : " + NOM[n]), "rien" if not r else " ; ".join("%s : %.0f ms, au pire %.2f stud à %.3f s" % (g.replace("Corps_", ""), len(l) * 2000 * H, *max(l)) for g, l in r.items())))

    titre("2. RÉTICULE (carré de 80 px autour du centre, 1080p) : caché par le couteau ? par le bras ?")
    BRAS = np.array([(x, y, -0.5 + i * 0.05, 1) for i in range(81) for x in np.linspace(-.48, .48, 9) for y in np.linspace(-.465, .465, 9)])
    def nuage(im, fov=80, asp=16 / 9):
        q, z = S.ecran(np.concatenate([monde(im, p, Pt[p]) for p in Pt]), TAN(fov), asp); return (q - [540 * asp, 540])[z > .4]
    def nuage_bras(im, fov=80, asp=16 / 9):
        q, z = S.ecran((BRAS @ im["brasD"].T)[:, :3], TAN(fov), asp); return (q - [540 * asp, 540])[z > .4]
    def couvert(im, fov=80, asp=16 / 9, C=False):
        z = {}
        for k, f in (("couteau", nuage), ("bras", nuage_bras)):
            q = f(im, fov, asp) if not (C and k == "couteau") else None
            if q is not None and len(q) and (abs(q).max(1) < 40).any(): z[k] = 1
        return z
    for n in GESTES + COUPS:
        r = [couvert(im) for im in jeu[n][::4]]; t = ", ".join("%s %.2f s" % (k, sum(k in x for x in r) / 60) for k in ("couteau", "bras") if any(k in x for x in r))
        ref = "   (Classic au même coup : bras %.2f s)" % (sum("bras" in couvert(im, C=True) for im in classic[n][::4]) / 60) if n in COUPS else ""
        dire("  %-11s %-7s %s%s" % (NOM[n], ok(n in COUPS or not t, "réticule : " + NOM[n]), t or "jamais", ref))

    titre("2 bis. HAUTEUR ET DISTANCE AU RÉTICULE (px à 1080p, réticule = 0 ; la barre XP commence à +432)")
    repos = jeu[A1][0]
    for n in GESTES:
        for fov, asp in ((80, 16 / 9), (60, 16 / 9), (100, 16 / 9), (80, 20 / 9)):
            J = [(im["t"], nuage(im, fov, asp), nuage_bras(im, fov, asp)) for im in jeu[n][::4] if n != mod.SORTIE or im["t"] >= .1999]; bas = max((q[:, 1].max(), t) for t, q, _ in J); pres = min((np.hypot(*q.T).min(), t) for t, q, _ in J); b = min(np.hypot(*q.T).min() for _, _, q in J)
            r0 = nuage(repos, fov, asp); e = "" if fov != 80 or asp > 2 else ok(bas[0] < 432 and pres[0] >= 90, "cadrage : " + NOM[n])
            dire("  %-11s champ %3d %-5s %-7s point le plus bas +%3.0f à %.3f s (au repos +%.0f) ; couteau à %3.0f px du réticule au plus près (%.3f s ; au repos %.0f), bras à %.0f" % (NOM[n], fov, "20:9" if asp > 2 else "", e, *bas, r0[:, 1].max(), *pres, np.hypot(*r0.T).min(), b))
    dire("  (sortie : comptée dès 0,20 s ; avant, le couteau entre par le bas et passe devant la barre, comme celui du Classic)")

    titre("3. VITESSES (degrés par seconde ; limites : 1 950 par axe, soit 32 degrés par image à 60 i/s ; 2 500 à l'écran)")
    dire("  coups : pendant le retour visible (dès 0,55 s). Roues : au pire des séries 0, 3 et 5 kills.")
    for n in GESTES + COUPS:
        V = lambda J, f: max(abs((f(b) - f(a) + 180) % 360 - 180) / H for a, b in zip(J, J[1:])); g = lambda k: (lambda im: im["val"][k]); J = [im for im in jeu[n] if n in GESTES or im["t"] >= .55]
        a = [V(J, g("Paume")), V(J, g("Roulis")), max(V(S.jouer(mod, evt(n), G[n]["duree"], pas=H, serie=s)[0], g("RoueA")) for s in (0, 3, 5)), V(J, lambda im: im["val"]["Paume"] + math.degrees(im["flip"]))]
        dire("  %-11s %-7s Paume %5.0f  Roulis %5.0f  roues %5.0f  |  la lame à l'écran %5.0f" % (NOM[n], ok(max(a[:3]) <= 1950 and a[3] <= 2500, "vitesse : " + NOM[n]), *a))

    titre("4. VALEURS DE FIN (Paume et Roulis à 0 ou à un tour complet, main à moins de 0,002 ; les roues gardent leur angle)")
    for n in GESTES + COUPS:
        P = {k: c[-1][1] for k, c in (G[n]["pieces"] or {}).items()}; bad = [k for k, v in P.items() if k != "RoueA" and abs((v + 180) % 360 - 180) > .01]; d = G[n].get("droite") if n in GESTES else None; m = max(abs(np.array(d[-1][1:7]))) if d else 0
        fl = [G[n][k][-1][1] if G[n].get(k) else 0 for k in ("flip", "roule")]; dire("  %-11s %-7s %s ; main %.3f ; flip %g, roulé %g" % (NOM[n], ok(not bad and m < .002 and not any(fl), "fin : " + NOM[n]), ", ".join("%s %g" % x for x in P.items()) or "pas de piste", m, *fl))
    im = min(jeu[mod.SORTIE], key=lambda i: abs(i["t"] - .6)); d = np.linalg.norm(im["pD"][:3, 3]); a = math.degrees(S.rot_vers(im["pD"])[1])
    dire("  V pendant la sortie (l'inspection part à 0,60 s, sans fondu de la main) : main à %.3f stud et %.1f degré(s) du repos : %s" % (d, a, ok(d < .035 and a < 2, "main à 0,60 s de la sortie")))
    im = min(jeu[mod.SORTIE], key=lambda i: abs(i["t"] - .16)); dire("  On frappe dès %.2f s de la sortie, comme avec le Classic (%.2f s) ; aux coups suivants, dès 0,48 s (réglage du jeu, inchangé)." % (G[mod.SORTIE]["bloque"], S.CLASSIC["sortieCouteau"]["bloque"]))

    titre("5. CONTACTS : les chocs des courbes face à contacts.json")
    C = json.load(open(os.path.join(S.ICI, "contacts.json"), encoding="utf-8"))
    def choc(n, t0):                                              # l'instant où la lame, lancée, s'arrête d'un coup (plus forte cassure de Paume autour de t0)
        c = G[n]["pieces"]["Paume"]; D = G[n]["duree"]; f = lambda t: S.valeur(c, t / D); e = .002; T = np.arange(t0 - .06, t0 + .06, .001); k = [abs(f(t + e) - 2 * f(t) + f(t - e)) / e for t in T]; i = int(np.argmax(k)); return T[i], k[i]
    for n, fic in ((mod.SORTIE, "LT_Sortie"), (INSP, "LT_Inspect")):
        for t, nom in C[fic]:
            if "CHOC" in nom or "frein" in nom: x, v = choc(n, t); dire("  %-11s %-10s %.3f : la lame tape à %.3f s (%.0f degrés/s arrêtés) : %s" % (NOM[n], nom, t, x, v, ok(abs(x - t) < .009, "contact %s %.2f" % (fic, t))))
            if "tchouf" in nom or "bouffee" in nom:
                v = min(abs(x[0] - t) for x in G[n]["vapeur"]); r = [im["t"] for a, im in zip(jeu[n], jeu[n][1:]) if im["t"] > t and im["val"]["RoueA"] != a["val"]["RoueA"]]
                dire("  %-11s %-10s %.3f : vapeur à %.0f ms ; les roues partent à %.3f s : %s" % (NOM[n], nom, t, v * 1000, r[0], ok(v < .005 and (r[0] - t < .01), "contact %s %.2f" % (fic, t))))
    dire("  coup 2 : bouffée et son à %s ; attente B : bouffée %s, son %s" % (G[COUPS[1]]["vapeur"][0][0], G[A2]["vapeur"][0][0], G[A2]["sons"][0][0]))

    titre("6. LA LAME PENDANT LES COUPS : milieu et pointe de la lame visible, face au Classic au même instant")
    MIL = np.array([[0, -1.64, 0.0], [0, -2.30, -0.016]]); fen = {COUPS[0]: (0.0, 0.19), COUPS[1]: (0.06, 0.45), COUPS[2]: (0.0, 0.48)}; e2 = lambda a, b: np.linalg.norm(monde(a, "Teinte_Lame", MIL) - (np.c_[MIL, np.ones(2)] @ (b["W"] @ S.ROT @ S.B2T).T)[:, :3], axis=1)
    dire("  (le touché se calcule avec la lame fantôme du Classic : ici on vérifie que l'image dit la même chose. 0,032 = la pointe, 0,016 à côté de l'axe, vue de l'autre côté)")
    for n in COUPS:
        e = max(e2(a, b).max() for a, b in zip(jeu[n], classic[n]) if fen[n][0] <= a["t"] <= fen[n][1]); rl = [im["roule"] for im in jeu[n] if fen[n][0] <= im["t"] <= fen[n][1]]
        dire("  %-11s %-7s de %.2f à %.2f s : écart maximal %.4f stud ; roulé de la lame pendant la touche : %.0f à %.0f degrés" % (NOM[n], ok(e < .04, "lame du " + NOM[n]), *fen[n], e, min(rl), max(rl)))
    dire("  Coup lancé au milieu d'un geste : écart restant du milieu de la lame avec le Classic, pire départ possible (tous les 1/60 s) :")
    for n in GESTES:
        for num in (1, 2):
            pire = {}; R, _ = S.jouer(None, [(0, "coup", num)], .12)
            for k in range(0 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1, 1 if n != INSP else 2):
                d0 = max(0, k - 2); J, _ = S.jouer(mod, [(0, "geste", n), (k / 60, "coup", num)], k / 60 + .12, debut=d0)
                for i, r in enumerate(R): pire[i] = max(pire.get(i, 0), e2(J[k - d0 + i], r)[0])
            dire("  %-11s coup %d : " % (NOM[n], num) + "  ".join("%.0f ms %.2f" % (i * 1000 / 60, pire[i]) for i in range(8)) + " stud")
    for n in ("sortieCouteau", "inspectionCouteau"):
        pire = {}; R, _ = S.jouer(None, [(0, "coup", 1)], .12)
        for k in range(10, int(S.CLASSIC[n]["duree"] * 60) + 1, 2):
            J, _ = S.jouer(None, [(0, "geste", n), (k / 60, "coup", 1)], k / 60 + .12, debut=k - 2)
            for i, r in enumerate(R): pire[i] = max(pire.get(i, 0), np.linalg.norm(((J[2 + i]["W"] - r["W"]) @ S.ROT @ S.B2T @ np.array([*MIL[0], 1]))[:3]))
        dire("  (Classic, %s, coup 1 : " % n + "  ".join("%.0f ms %.2f" % (i * 1000 / 60, pire[i]) for i in range(8)) + " stud)")

    titre("7. AUTRES ÉCRANS : le bout du bras (côté coude) apparaît-il ? les pièces passent-elles trop près de l'œil ? réticule ?")
    for fov, asp, nom in ((60, 16 / 9, "60"), (80, 16 / 9, "80"), (100, 16 / 9, "100"), (80, 20 / 9, "80 en 20:9"), (100, 20 / 9, "100 en 20:9")):
        def bout(im):
            for cle, lg in (("brasD", S._b[6]), ("brasG", 4.8)):
                q = np.array([(im[cle] @ np.array([x, y, lg, 1]))[:3] for x in (-.5, -.25, 0, .25, .5) for y in (-.485, 0, .485)]); e, z = S.ecran(q, TAN(fov), asp)
                if ((z > .4) & (e[:, 0] > 0) & (e[:, 0] < 1080 * asp) & (e[:, 1] > 0) & (e[:, 1] < 1080)).any(): return True
            return False
        for n in GESTES + COUPS:
            J = S.jouer(mod, evt(n), G[n]["duree"], fov=fov, aspect=asp)[0]; CJ = S.jouer(None, evt(n), .8, fov=fov, aspect=asp)[0] if n in COUPS else []; vu, vc = sum(map(bout, J)) / 60, sum(map(bout, CJ)) / 60
            pres = min([min(-monde(im, p, Pt[p])[:, 2].max() for p in Pt) for im in J if n in GESTES or im["t"] > .5]); ret = sum("couteau" in couvert(im, fov, asp) or "bras" in couvert(im, fov, asp) for im in J) / 60 if n in GESTES else 0
            if vu > vc or pres < .45 or ret or fov == 80 and asp < 2: dire("  champ %-12s %-11s %-7s bout du bras visible %.2f s%s ; pièce la plus proche de l'œil à %.2f (plan proche 0,40)%s" % (nom, NOM[n], ok(vu <= vc and pres > .42 and not ret, "écran %s : %s" % (nom, NOM[n])), vu, " (Classic %.2f s)" % vc if n in COUPS else "", pres, " ; réticule caché %.2f s" % ret if ret else ""))
        dire("  champ %-12s le reste : rien à signaler" % nom)

    titre("8. COUPURES ET RAFALES : à chaque image possible, plus grand saut d'une image à la suivante (60 i/s)")
    dire("  saut = déplacement à l'écran de la pointe, d'une roue et du pommeau (px à 1080p) ; « seul » = le geste non coupé. Roues : plus grand pas d'une image (32 degrés au plus).")
    B = {"Teinte_Lame": [0, -2.3, -.016], "Corps_RoueB": [0, -1.0, .33], "Corps_Pommeau": [0, .8, 0]}
    def sauts(J): q = np.array([[S.ecran(monde(im, p, np.array([c])), TAN(80), 16 / 9)[0][0] for p, c in B.items()] for im in J]); return np.linalg.norm(np.diff(q, axis=0), axis=2).max(1)
    pas = lambda J: max(abs((b["val"]["RoueA"] - a["val"]["RoueA"] + 180) % 360 - 180) for a, b in zip(J, J[1:]))
    for n in [INSP, A1, A2, mod.SORTIE]:
        seul = sauts(S.jouer(mod, evt(n), G[n]["duree"])[0]).max(); pV, pR = (0, 0), (0, 0)
        for k in range(1 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
            for ev in ("V", "coup"):
                for s in ((0, 5) if k % 3 == 0 else (0,)):
                    J = S.jouer(mod, [(0, "geste", n), (k / 60, "V") if ev == "V" else (k / 60, "coup", 1)], k / 60 + .25, serie=s, debut=max(0, k - 15) if n != mod.SORTIE else 0)[0]
                    if ev == "V" and n != mod.SORTIE: pV = max(pV, (sauts(J).max(), k / 60))
                    pR = max(pR, (pas(J), k / 60))
        dire("  %-11s %-7s coupée par V : saut maximal %4.0f px (à %.3f s) ; seul : %4.0f px ; roues, coupée par V ou par un coup : %.1f degrés par image au plus" % (NOM[n], ok(pR[0] <= 32 and pV[0] < max(260, 1.6 * seul), "coupure : " + NOM[n]), *pV, seul, pR[0]))
    J, v = S.jouer(mod, [(0.48 * i, "coup", i % 2 + 1) for i in range(8)] + [(0.1 + .96 * i, "kill") for i in range(4)], 5.0); r = [im["roule"] for im in J]
    vis = [im["t"] for a, im in zip(J, J[1:]) if abs(im["roule"] - a["roule"]) > 1 and im["tc"] is not None and im["tc"] > .02 and vus(monde(im, "Teinte_Lame", Pt["Teinte_Lame"]))]
    dire("  rafale de 8 coups et 4 kills : roulé de la lame qui bouge pendant qu'elle est à l'écran (hors image du clic) : %s ; roues : %.1f degrés par image au plus : %s" % ("jamais" if not vis else ", ".join("%.2f" % x for x in vis), pas(J), ok(not vis and pas(J) <= 32, "rafale")))

    titre("9. L'ÉTAT VIVANT : roues, foyer")
    for s in range(6):
        J, v = S.jouer(mod, [], 3.0, serie=s); a = np.unwrap(np.radians([im["val"]["RoueA"] for im in J])); f = np.array([im["foyer"] for im in J]); b = max(abs((im["val"]["RoueA"] + im["val"]["Bielle"] + 180) % 360 - 180) for im in J)
        dire("  série %d : %.2f tour/s ; foyer %s%s ; bielle = -RoueA à %.4f degré près" % (s, (a[-1] - a[0]) / 2 / math.pi / 3, "%.0f, %.0f, %.0f" % tuple(f.max(0)), " (respire : de %.0f à %.0f sur le rouge)" % (f[:, 0].min(), f[:, 0].max()) if np.ptp(f[:, 0]) else "", b))
    J, v = S.jouer(mod, [(.2, "mort")], 3.0, serie=5); f0 = [im["t"] for im in J if im["foyer"][0] <= 71]; w = [im["t"] for a, im in zip(J, J[1:]) if im["val"]["RoueA"] == a["val"]["RoueA"]]
    dire("  fin de série (5 -> 0) à 0,20 s : foyer éteint à %.2f s, roues arrêtées à %.2f s : %s" % (f0[0], w[0], ok(f0[0] < 1.8 and w[0] < 1.8, "fin de série")))
    J, v = S.jouer(mod, [(0, "coup", 1), (.10, "kill"), (.40, "coupe")], 2.2, serie=2); x = [((b["val"]["RoueA"] - a["val"]["RoueA"]) % 360) * 60 / 360 for a, b in zip(J, J[1:])]
    dire("  kill à 0,10 s (série 2 -> 3) : roues, tours/s : " + "  ".join("%.1f s %.1f" % (J[i]["t"], x[i]) for i in range(0, len(x), 12)) + " ; foyer à sa nouvelle couleur à %.2f s" % next(im["t"] for im in J if im["foyer"][0] >= 203))

    V3 = lambda J: [((b["val"]["RoueA"] - a["val"]["RoueA"]) % 360) / 6 for a, b in zip(J, J[1:])]
    J, v = S.jouer(mod, [], 1.0, serie=9); x = max(V3(J)); dire("  couteau sorti à 9 kills : roues à %.1f tours/s, aucune bouffée de kill (%d volute) : %s" % (x, max(len(im["vapeur"]) for im in J), ok(x < 2.3 and not any(im["vapeur"] for im in J), "sortie à 9 kills")))
    J, v = S.jouer(mod, [(0, "coup", 1), (.10, "kill_seul"), (.40, "coupe"), (.90, "serie")], 3.0, serie=1); x = V3(J); q = [im["t"] for a, im in zip(J, J[1:]) if len(im["vapeur"]) > len(a["vapeur"])]
    dire("  la série monte 0,8 s après le kill (serveur lent) : un seul coup de fouet (%.1f tours/s à 1,6 s, %.1f à 2,9 s), %d bouffée(s) : %s" % (x[96], x[-1], len(q), ok(x[96] < 1.6 and len(q) == 1, "série en retard")))

    titre("10. LA VAPEUR (px à 1080p ; bords des bouffées compris)")
    tex = png(S.FUMEE)[..., 3]; N = 110
    def opacite(P, fov):                                          # opacité cumulée la plus forte à l'écran
        q, z = S.ecran(np.array([p["pos"] for p in P]), TAN(fov), 16 / 9); r = np.array([p["taille"] / 2 / a * 540 / TAN(fov) for p, a in zip(P, z)]); lo, hi = (q - r[:, None] * 1.3).min(0), (q + r[:, None] * 1.3).max(0); k = max(hi - lo) / N
        X, Y = np.meshgrid(lo[0] + np.arange(N) * k, lo[1] + np.arange(N) * k); T = np.ones((N, N))
        for p, c, R in zip(P, q, r):
            a = p["rot"]; U, V = ((X - c[0]) * math.cos(a) + (Y - c[1]) * math.sin(a)) / (2 * R) + .5, (-(X - c[0]) * math.sin(a) + (Y - c[1]) * math.cos(a)) / (2 * R) + .5; o = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
            T *= 1 - tex[np.clip((V * 256).astype(int), 0, 255), np.clip((U * 256).astype(int), 0, 255)] * o * p["alpha"]
        return 1 - T.min()
    sc = S.scenes(mod); K = [(0, "coup", 1), (.1, "kill"), (.4, "coupe")]
    essais = {"sortie": sc["sortie"][2], "inspection": sc["inspection"][2], "attente B": sc["attente_B"][2], "coup 2": sc["coup_2"][2], "kill": K, "kill, puis on frappe": K + [(1.25, "coup", 2)], "repos": [], "coups enchaînés": sc["coups_enchaines"][2]}
    for fov in (60, 80, 100):
        for nom, ev in essais.items():
            for s in ((0, 4) if "kill" in nom else (5,) if nom == "repos" else (0, 5)):
                J, v = S.jouer(mod, ev, 5.5 if nom == "repos" else 3.0, serie=s, fov=fov); d, o, nb, tot, av = 9e9, 0, 0, 0, None
                for im in J:
                    P = im["vapeur"]; nb = max(nb, len(P)); tot += bool(P)
                    if not P: continue
                    q, z = S.ecran(np.array([p["pos"] for p in P]), TAN(fov), 16 / 9); r = np.array([p["taille"] / 2 / a * 540 / TAN(fov) * .75 for p, a in zip(P, z)]); d = min(d, (np.hypot(*(q - [960, 540]).T) - r).min()); o = max(o, opacite(P, fov)) if im is J[-1] or J.index(im) % 2 == 0 else o
                fr = sum(bool(im["vapeur"]) for im in J if im["tc"] is not None and im["tc"] < .5)
                dire("  champ %3d  %-22s série %d : %s" % (fov, nom, s, "aucune bouffée" if not nb else "%-7s à %3.0f px du réticule au plus près ; opacité au plus %2.0f %% ; %2d volutes au plus ; visible %.2f s ; pendant une frappe : %d image(s)" % (ok(d >= 150 and o <= .355 and not fr, "vapeur : %s, champ %d" % (nom, fov)), d, o * 100, nb, tot / 60, fr)))
    dire("  Pièces fabriquées : 4 parts et 4 émetteurs, à la première image de la vue ; aucune ensuite (moteur.py lève une erreur sinon : aucune levée sur tout ce contrôle).")
    J, v = S.jouer(mod, sc["inspection"][2], 1.2); v.lua.nettoyer(); im = v.image(1.21); dire("  Couteau rangé ou mort au milieu d'une bouffée (nettoyer) : il reste %d volute(s) : %s" % (len(im["vapeur"]), ok(not im["vapeur"], "nettoyer")))

    titre("11. LE VRAI CODE DU JEU (Couteaux.lua et ArenaJeu, exécutés par LuaJIT) FACE AU SIMULATEUR")
    import moteur; moteur.comparer(mod, dire, ok)
    dire(); dire("À VOIR : " + ("rien" if not alertes else "".join("\n  - " + a for a in dict.fromkeys(alertes))))
    open(os.path.join(S.ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
