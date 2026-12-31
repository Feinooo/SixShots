"""SIX SHOTS, BIG CATCH (BigCatch) : contrôle chiffré des gestes. Lancé par simuler.py -- controle ; écrit controle.txt (ce dossier).
Repris de celui du papillon, réécrit pour un seul objet qui tourne sur son anneau.
Tout est mesuré sur AnimsBigCatch.lua rejoué par simuler.py, au pas de 1/240 s (sauf mention)."""
import json, math, os, sys
import numpy as np

def tout(S, opt):
    mod = S.Module(); G = mod.GESTES; L = []; alertes = []
    def dire(*a): L.append(" ".join(str(x) for x in a)); print(L[-1])
    def titre(t): dire(); dire(t); dire("-" * len(t))
    def ok(c, texte):
        if not c: alertes.append(texte)
        return "OK" if c else "À VOIR"
    A = mod.INSPECTIONS[0]; COUPS = mod.COUPS; GESTES = [mod.SORTIE, A, *mod.ATTENTES]
    NOM = {mod.SORTIE: "sortie", A: "inspection", mod.ATTENTES[0]: "attente A", mod.ATTENTES[1]: "attente B", COUPS[0]: "coup 1", COUPS[1]: "coup 2", COUPS[2]: "coupe"}
    Pt = S.points_pleins(0.03); LAME = "Teinte_Lame"; CORPS = [p for p in Pt if p != LAME]
    def evt(n): return [(0, "geste", n)] if n in GESTES else [(0, "coup", COUPS.index(n) + 1)] if COUPS.index(n) < 2 else [(0, "coupe")]
    H = 1 / 240; jeu = {n: S.jouer(mod, evt(n), G[n]["duree"], pas=H)[0] for n in GESTES + COUPS}
    classic = {n: S.jouer(None, [(0, "coup", i + 1)] if i < 2 else [(0, "coupe")], 0.80, pas=H)[0] for i, n in enumerate(COUPS)}
    monde = lambda im, piece, P: (np.c_[P, np.ones(len(P))] @ S.place(im, piece).T)[:, :3]
    bloc = lambda im, P: (np.c_[P, np.ones(len(P))] @ S.inv(im["brasD"]).T)[:, :3]
    ANN = np.array([[0, -0.30, -0.86]]); vue80 = dict(tan=math.tan(math.radians(40)), asp=16 / 9)
    val = lambda im, k: im["val"].get(k, 0.0)
    ecr = lambda P, v=vue80, h=1080: S.ecran(P, v["tan"], v["asp"], h)

    dire("BIG CATCH (BigCatch) : contrôle des gestes, écrit par simuler.py -- controle. Ne pas remplir à la main.")
    dire("Module : AnimsBigCatch.lua ; formules et nombres lus dans src/ (ArenaJeu.client.lua) ; pas de temps 1/240 s ; points : %s." % ("sommets du vrai FBX" if os.path.exists(S.POINTS) else "contours de la DA"))

    titre("1. L'ANNEAU RESTE AU MÊME POINT DE LA MAIN (repère du bloc du bras, studs ; rayon de l'anneau 0,235)")
    dire("Mesuré quand le couteau est sur le doigt (Doigt à plus de 95 % de sa course). Écart au poing : du centre de l'anneau à la surface du bloc.")
    dmax = max(c[1] for c in G[A]["pieces"]["Doigt"])
    for n in GESTES + COUPS:
        lim = max(c[1] for c in G[n]["pieces"]["Doigt"]); J = [im for im in jeu[n] if val(im, "Doigt") > 0.95 * lim and (n not in COUPS or n == COUPS[2] or im["t"] > 0.5)]
        q = np.array([bloc(im, monde(im, "Corps_Anneau", ANN))[0] for im in J]); d = np.linalg.norm(np.maximum(np.c_[abs(q[:, 0]) - .48, abs(q[:, 1]) - .465, -.5 - q[:, 2]], 0), axis=1); m = np.median(q, axis=0); e = np.linalg.norm(q - m, axis=1).max()
        dire("  %-11s %-7s place (%.2f ; %.2f ; %.2f), bouge de %.2f au plus pendant %.2f s ; écart au poing %.2f à %.2f" % (NOM[n], ok(d.max() < 0.42 and (n in COUPS or e < 0.15), "anneau : " + NOM[n]), *m, e, len(J) * H, d.min(), d.max()))
    dire("  (coups et coupe : la main du Classic tourne sur elle-même par rapport à l'avant-bras, l'anneau tourne avec elle ; au repos l'écart est de 0,37)")

    titre("2. POING ET AVANT-BRAS TRAVERSÉS (bloc du bras droit, 0,96 x 0,93, prolongé jusqu'au coude)")
    dire("Tenu dans la main (Doigt à moins de 60 % de sa course), le poisson est dans le poing : c'est voulu. Compté : tout le couteau sur le doigt, et la lame seule partout ; à plus de 0,02 stud, dans l'écran.")
    def dedans(P):
        q, z = ecr(P); return ((z > 0.4) & (q[:, 0] > 0) & (q[:, 0] < 1920) & (q[:, 1] > 0) & (q[:, 1] < 1080)).any()
    for n in GESTES + COUPS:
        r = {}
        for im in jeu[n]:
            for g, ps in (("lame", [LAME]), ("poisson", CORPS)):
                if g == "poisson" and val(im, "Doigt") < 0.6 * dmax: continue
                if n in COUPS and im["t"] < 0.13: continue            # (la frappe : tenu comme le Classic)
                P = np.concatenate([monde(im, p, Pt[p]) for p in ps]); m, p = S.dans_poing(P, im["brasD"])
                if p > 0.02 and dedans(P[m]): r.setdefault(g, []).append((p, im["t"], val(im, "Tour")))
        txt = "rien" if not r else " ; ".join("%s : %.0f ms, au pire %.2f stud à %.3f s (T %.0f)" % (g, len(l) * H * 1000, *max(l)) for g, l in r.items())
        ref = 0
        if n in COUPS:
            C = np.array([[0, y, z] for y in np.linspace(-.6, -2.3, 40) for z in np.linspace(-.17, .17, 9)])
            for im in classic[n]:
                P = monde(im, LAME, C); m, p = S.dans_poing(P, im["brasD"])
                if im["t"] >= 0.13 and p > ref and dedans(P[m]): ref = p
            txt += "   (la lame du Classic, au même coup : %.2f)" % ref
        dire("  %-11s %-7s %s" % (NOM[n], ok(not r or max(x[0] for l in r.values() for x in l) < max(0.10, ref), "poing traversé : " + NOM[n]), txt))

    titre("3. RÉTICULE (carré de 80 px autour du centre, écran 1080p) : caché par le couteau ? par le bras ?")
    BRAS = np.array([(x, y, -0.5 + i * 0.05, 1) for i in range(81) for x in np.linspace(-.48, .48, 9) for y in np.linspace(-.465, .465, 9)])
    def couvert(im, vue):
        z = {}; c = np.array([540 * vue["asp"], 540])
        for g, ps in (("couteau", list(Pt)),):
            q, prof = ecr(np.concatenate([monde(im, p, Pt[p]) for p in ps if p in im["ex"] or not im["ex"]]), vue); q = q[prof > 0.4]
            if len(q) and (abs(q - c).max(1) < 40).any(): z[g] = 1
        q, prof = ecr((BRAS @ im["brasD"].T)[:, :3], vue); q = q[prof > 0.4]
        if len(q) and (abs(q - c).max(1) < 40).any(): z["bras"] = 1
        return z
    for n in GESTES + COUPS:
        res = [(im["t"], couvert(im, vue80)) for im in jeu[n][::4]]; c = {k: sum(k in r for _, r in res) / 60 for k in ("couteau", "bras")}; ref = ""; tard = 0
        if n in COUPS:
            rc = [couvert(im, vue80) for im in classic[n][::4]]; ref = "   (Classic au même coup : lame %.2f s, bras %.2f s)" % tuple(sum(k in r for r in rc) / 60 for k in ("couteau", "bras"))
            tard = sum("couteau" in r for t, r in res if t > 0.45) / 60; ref += " ; pendant le retour : %.2f s" % tard
        t = ", ".join("%s %.2f s" % (k, v) for k, v in c.items() if v)
        dire("  %-11s %-7s %s%s" % (NOM[n], ok((n in COUPS or not t) and not tard and (n not in COUPS or c["couteau"] <= sum(any(r) for r in [list(x) for x in rc]) / 60 + 0.001), "réticule : " + NOM[n]), t or "jamais", ref))

    titre("3 bis. HAUTEUR À L'ÉCRAN (tout le couteau, au 1/60 s) : au-dessus de la barre XP (690 sur 764) et loin du réticule (90 px)")
    dire("  pixels d'un écran de 764 de haut, champ 80. Sortie : comptée dès 0,13 s, quand le couteau est entré par le bas. Coups : le retour, dès 0,56 s.")
    def cadrage(im, fov=80, asp=2.475):
        v = dict(tan=math.tan(math.radians(fov / 2)), asp=asp); q = np.concatenate([ecr(monde(im, p, Pt[p]), v, 764)[0] for p in Pt]) - [asp * 382, 382]
        b, z = ecr((BRAS @ im["brasD"].T)[:, :3], v, 764); b = b[z > 0.4] - [asp * 382, 382]
        return q[:, 1].max() + 382, np.linalg.norm(q, axis=1).min(), np.linalg.norm(b, axis=1).min(), q[:, 0].max()
    debut = lambda n: 0.129 if n == mod.SORTIE else 0.56 if n in COUPS else 0
    for n in GESTES + COUPS:
        I = [im for im in jeu[n][::4] if im["t"] >= debut(n)]; J = [(im["t"], *cadrage(im)) for im in I]; b = max(J, key=lambda x: x[1]); r = min(J, key=lambda x: x[2]); f = {k: max(cadrage(im, k)[0] for im in I) for k in (60, 100)}
        dire("  %-11s %-7s point le plus bas %3.0f à %.3f s (%d image(s) sous 690) ; réticule : couteau à %.0f px au plus près (%.3f s), bras à %.0f px ; bord droit à %.0f px du centre (l'écran 16:9 finit à 679) ; champ 60 / 100 : plus bas %.0f / %.0f"
             % (NOM[n], ok(b[1] <= (692 if n not in COUPS else 712) and r[2] >= (80 if n not in COUPS else 40), "hauteur : " + NOM[n]), b[1], b[0], sum(x[1] > 692 for x in J), r[2], r[0], min(x[3] for x in J), max(x[4] for x in J), f[60], f[100]))
    im = jeu[mod.ATTENTES[0]][0]; dire("  (au repos : point le plus bas %.0f au champ 80, %.0f au champ 60, comme le Classic)" % (cadrage(im)[0], cadrage(im, 60)[0]))

    titre("4. VITESSE : le tour a de l'élan (degrés par seconde ; limite 1 950, soit 32 degrés par image à 60 i/s)")
    dire("  haut = la lame passe au-dessus de l'anneau (T vers 210) ; bas = elle passe dessous (T vers 30). Une hélice aurait partout la même vitesse.")
    for n in GESTES + COUPS:
        c = G[n]["pieces"]["Tour"]; d = G[n]["duree"] if n in GESTES else 1.0; J = jeu[n] if n in GESTES else [im for im in jeu[n] if im["t"] >= 0.5 or n == COUPS[2]]
        T = np.array([val(im, "Tour") for im in J]); w = (np.diff(T) + 180) % 360 - 180; w = w / H; tt = np.array([im["t"] for im in J])[1:]; m = T[1:] % 360
        h = abs(w[(abs(m - 210) < 15) & (abs(w) > 60)]); b = abs(w[(abs(m - 30) < 15) & (abs(w) > 200)]); i = abs(w).argmax()
        dire("  %-11s %-7s maximum %5.0f à %.3f s ; en haut %s ; en bas %s" % (NOM[n], ok(abs(w).max() <= 1950, "vitesse : " + NOM[n]), abs(w).max(), tt[i], "%.0f à %.0f" % (h.min(), h.max()) if len(h) else "n'y passe pas", "%.0f à %.0f" % (b.min(), b.max()) if len(b) else "n'y passe pas lancé"))
        # (les tours qui se suivent)
    J = jeu[A]; T = np.array([val(im, "Tour") for im in J]); t = np.array([im["t"] for im in J])
    q = lambda v, t0, t1: float(np.interp(0, *(lambda s: (s[0], s[1]))((lambda k: ((T[k] - v) * (1 if T[k][-1] > T[k][0] else -1), t[k]))((t >= t0) & (t <= t1)))))
    dire("  inspection : 1er tour en %.2f s, 2e en %.2f s (il accélère) ; à l'envers : 1er en %.2f s, 2e en %.2f s (il s'essouffle)" % (q(360, .1, .8) - .09, .8 - q(360, .1, .8), q(360, .97, 1.6) - .97, 1.6 - q(360, .97, 1.6)))

    titre("5. VALEURS DE FIN (angles à 0 ou à un tour complet, glissière à 0, main à moins de 0,002)")
    for n in GESTES + COUPS:
        P = {k: c[-1][1] for k, c in G[n]["pieces"].items()}; bad = {k: v for k, v in P.items() if (abs((v + 180) % 360 - 180) if k != "Doigt" else abs(v)) > 0.01}
        d = G[n].get("droite"); m = max(abs(np.array(d[-1][1:7]))) if d else 0; fl = [G[n][k][-1][1] if G[n].get(k) else 0 for k in ("flip", "roule")]
        der = max(c[-1][0] for c in G[n]["pieces"].values()) if n in COUPS else 0
        dire("  %-11s %-7s %s ; main %.3f ; flip %.0f, roule %.0f%s" % (NOM[n], ok(not bad and m < 0.002 and not any(fl) and der <= 0.80, "fin : " + NOM[n]), ", ".join("%s %g" % x for x in P.items()), m, *fl, " ; tout est fini à %.3f s" % der if n in COUPS else ""))
    im = [i for i in S.jouer(mod, evt(mod.SORTIE), 0.65, pas=H)[0] if abs(i["t"] - 0.6) < 1e-6][0]; d = np.linalg.norm(im["pD"][:3, 3]); a = math.degrees(S.rot_vers(im["pD"])[1])
    dire("  V pendant la sortie (l'inspection part à 0,60 s, sans fondu de la main) : main à %.3f stud et %.1f degré(s) du repos : %s" % (d, a, ok(d < 0.02 and a < 1, "main à 0,60 s de la sortie")))

    titre("6. CONTACTS : les arrêts trouvés dans les courbes face à contacts.json")
    C = json.load(open(os.path.join(S.ICI, "contacts.json"), encoding="utf-8")); FIC = {mod.SORTIE: ("BC_Sortie", "BC_Sortie_b"), A: ("BC_Inspect",), mod.ATTENTES[0]: ("BC_AttenteA",), mod.ATTENTES[1]: ("BC_AttenteB",)}
    for n in GESTES + COUPS:
        d = G[n]["duree"] if n in GESTES else 1.0; ch = []
        for k, seuil in (("Tour", 300), ("Doigt", 2)):
            c = G[n]["pieces"][k]; v = lambda x: S.valeur(c, x / d)
            for x in c:
                t = x[0] * d; av, ap = (v(t) - v(t - 2e-3)) / 2e-3, (v(t + 6e-3) - v(t)) / 6e-3
                if (x[1] % 360 == 0) and t > 0.05 and abs(av) > seuil and abs(ap) < 0.9 * abs(av) and not any(abs(t - y[0]) < 0.12 and y[1] == k for y in ch): ch.append((t, k, abs(av)))
        dire("  %-11s %s" % (NOM[n], " ; ".join("%.3f %s (%s)" % (t, "le tour s'arrête" if k == "Tour" else "la paume se referme", "%.0f degrés/s" % v if k == "Tour" else "%.0f studs/s" % v) for t, k, v in sorted(ch)) or "aucun choc"))
        for f in FIC.get(n, ()):
            F = C[f]; T = F["T"]; ref = [(a / d, b, *c) for a, b, *c in T]; e = max(abs(S.valeur(ref, x) - S.valeur(G[n]["pieces"]["Tour"], x)) for x in np.linspace(0, 1, 900))
            dire("      %-12s courbe du moulinet identique à celle du module : %s (écart %.2f degré)" % (f, ok(e < 0.2, "contacts.json " + f), e))
            for t, nom in F["contacts"]: x = min(ch, key=lambda y: abs(y[0] - t)); dire("          %-10s %.3f : %s" % (nom, t, ok(abs(x[0] - t) < 0.006, "contact %s %.3f" % (f, t))))

    titre("7. LA GRIFFE PENDANT LES COUPS, face à la lame du Classic au même instant")
    dire("  (le touché se calcule avec la lame fantôme du Classic : ici on vérifie que l'image dit la même chose)")
    dire("  écart = distance à l'écran (1080p) entre trois points du milieu de la griffe et les trois points de même rang de la lame droite ; plat = part du plat tournée vers le joueur (0 : on ne voit que la tranche).")
    GR = np.array([[0, -1.36, .42], [0, -1.75, .33], [0, -2.1, .06]]); CL = np.array([[0, -1.35, 0], [0, -1.8, 0], [0, -2.3, -.016]])
    fen = {COUPS[0]: (0.03, 0.17), COUPS[1]: (0.075, 0.43), COUPS[2]: (0.0, 0.15)}
    def plat(im, P): M = S.place(im, LAME); q = monde(im, LAME, P[1:2])[0]; return abs(S.unit(q) @ M[:3, 0])
    def tranche(J, i, P, ap): q0, q1 = (ecr(monde(J[k], LAME, P[:1]))[0][0] for k in (i, i + 1)); M = S.place(J[i], LAME); f = ecr(monde(J[i], LAME, P[:1]) + ap * 0.2 * M[:3, 2])[0][0] - q0; v = q1 - q0; return f @ v / max(1e-6, np.linalg.norm(f) * np.linalg.norm(v))
    for n in COUPS:
        I = [i for i in range(0, len(jeu[n]) - 1, 4) if fen[n][0] <= jeu[n][i]["t"] <= fen[n][1]]
        e = [np.linalg.norm(ecr(monde(jeu[n][i], LAME, GR))[0] - ecr(monde(classic[n][i], LAME, CL))[0], axis=1).mean() for i in I]; pl = [plat(jeu[n][i], GR) for i in I]; pc = [plat(classic[n][i], CL) for i in I]
        dire("  %-11s %-7s de %.2f à %.2f s : écart moyen %.0f px, au pire %.0f ; plat visible %.2f en moyenne, %.2f au pire (Classic %.2f et %.2f)" % (NOM[n], ok(np.mean(e) < 40 and max(e) < 75, "griffe du " + NOM[n]), *fen[n], np.mean(e), max(e), np.mean(pl), min(pl), np.mean(pc), min(pc)))
        dire("              écarts par image : " + " ".join("%.0f" % x for x in e))
    dire("  Coup lancé au milieu d'un geste (les pièces rejoignent la main en 0,08 s) : angle restant du tour, pire départ possible (tous les 1/60 s) :")
    for n in GESTES:
        pire = {}
        for k in range(0 if n != mod.SORTIE else 10, int(G[n]["duree"] * 60) + 1):
            d0 = max(0, k - 2); J, _ = S.jouer(mod, [(0, "geste", n), (k / 60, "coup", 1)], k / 60 + 0.12, debut=d0)
            for i in range(8): pire[i] = max(pire.get(i, 0), abs((val(J[k - d0 + i], "Tour") + 180) % 360 - 180))
        dire("  %-11s " % NOM[n] + "  ".join("%.0f ms %.0f°" % (i * 1000 / 60, pire[i]) for i in range(8)) + "   " + ok(pire[5] < 1, "coup en plein " + NOM[n]))
    dire("  Coup relancé dès que le jeu le permet (0,48 s) : coups_enchaines, voir la planche ; bloque et durées : ceux du Classic (Couteaux.preparer).")

    titre("8. AUTRES ÉCRANS : le bout du bras (côté coude) apparaît-il ? quelque chose passe-t-il trop près de l'œil ? le réticule reste-t-il libre ?")
    for fov, asp, nom in ((60, 16 / 9, "60"), (80, 16 / 9, "80"), (100, 16 / 9, "100"), (60, 20 / 9, "60 en 20:9"), (80, 20 / 9, "80 en 20:9"), (100, 20 / 9, "100 en 20:9")):
        v = dict(tan=math.tan(math.radians(fov / 2)), asp=asp); tenu = []
        for n in GESTES + COUPS:
            J = S.jouer(mod, evt(n), G[n]["duree"], pas=1 / 120, fov=fov, aspect=asp)[0]; CJ = S.jouer(None, evt(n), 0.8, pas=1 / 120, fov=fov, aspect=asp)[0] if n in COUPS else []
            def bout(im):
                for cle, lg in (("brasD", S._b[6]), ("brasG", 4.8)):
                    q = np.array([(im[cle] @ np.array([x, y, lg, 1]))[:3] for x in (-.5, -.25, 0, .25, .5) for y in (-.485, 0, .485)]); e, z = S.ecran(q, v["tan"], asp)
                    if ((z > 0.4) & (e[:, 0] > 0) & (e[:, 0] < 1080 * asp) & (e[:, 1] > 0) & (e[:, 1] < 1080)).any(): return True
                return False
            vu = sum(bout(im) for im in J) / 120; vc = sum(bout(im) for im in CJ) / 120
            pres = min(min(-monde(im, p, Pt[p])[:, 2].max() for p in Pt) for im in J if n not in COUPS or im["t"] >= 0.5)
            ret = sum("couteau" in couvert(im, v) for im in J[::2] if n not in COUPS or im["t"] > 0.5) / 60; c = ok(vu <= vc + 0.017 and pres > 0.42 and not ret, "écran %s : %s" % (nom, NOM[n]))
            tenu.append("%s %s (bras %.2f s%s, au plus près %.2f, réticule %.2f s)" % (NOM[n], c, vu, " ; Classic %.2f" % vc if n in COUPS else "", pres, ret))
        dire("  champ %-12s " % nom + "\n                     ".join(tenu))
    dire("  (plan proche : 0,40. Champ 60 : tout est 1,45 fois plus gros, le bas du couteau du Classic au repos passe déjà sous la barre XP, voir 3 bis)")

    titre("9. RELANCE EN RAFALE ET COUPURES : à chaque image possible, plus grand saut d'une image à la suivante (60 i/s)")
    dire("  saut = déplacement à l'écran de la pointe, de l'anneau et de la queue du poisson, pixels à 1080p ; « seul » = le même geste jamais coupé. Tour = plus grande vitesse du tour, degrés par seconde.")
    B = np.array([[0, -2.1, .06], [0, -.30, -.86], [0, -.75, .23]])
    def sauts(J): q = np.array([ecr(monde(im, LAME, B))[0] for im in J]); return np.linalg.norm(np.diff(q, axis=0), axis=2)
    def vit(J): T = np.array([val(im, "Tour") for im in J]); return abs((np.diff(T) + 180) % 360 - 180).max() * 60
    for n in [A] + mod.ATTENTES:
        J = S.jouer(mod, evt(n), G[n]["duree"])[0]; s0 = sauts(J).max(0); p = (0, 0); pa = (0, 0); pv = (0, 0); couv = []
        for k in range(1, int(G[n]["duree"] * 60) + 1):
            J = S.jouer(mod, [(0, "geste", n), (k / 60, "V")], k / 60 + 0.30, debut=max(0, k - 2))[0]; s = sauts(J); p = max(p, (s[:, 0].max(), k / 60)); pa = max(pa, (s[:, 1].max(), k / 60)); pv = max(pv, (vit(J), k / 60))
            couv.append(sum("couteau" in couvert(i, vue80) for i in J))
        dire("  %-11s coupée par V : %-7s pointe %.0f px (coupée à %.3f s ; seul %.0f), anneau %.0f px (%.3f s ; seul %.0f) ; tour %.0f°/s (%.3f s) ; réticule couvert au passage : jamais pour %.0f %% des coupures, %d image(s) au pire"
             % (NOM[n], ok(p[0] < 1.45 * max(s0[0], 200) and pa[0] < 90 and pv[0] < 2600 and max(couv) <= 5, "relance : " + NOM[n]), *p, s0[0], *pa, s0[1], *pv, 100 * np.mean([c == 0 for c in couv]), max(couv)))
    J = S.jouer(mod, S.scenes(mod)["inspections_rafale"][2], 1.9)[0]; dire("  rafale V à 0 / 0,35 / 0,72 / 1,02 / 1,22 s : pointe %.0f px, anneau %.0f px au plus d'une image à l'autre" % tuple(sauts(J).max(0)[:2]))

    titre("10. ÉCHELLE : l'image à ECHELLE_VUE 0,25 (réduit et rapproché) est-elle la même ?")
    P = monde(jeu[A][200], LAME, Pt[LAME]); dire("  écart maximal : %.6f px" % abs(ecr(P)[0] - ecr(P * 0.25)[0]).max())
    try:
        import verif_moteur; titre("11. LE VRAI CODE DU JEU (Couteaux.lua et les fonctions d'ArenaJeu, exécutés par LuaJIT) FACE AU SIMULATEUR"); verif_moteur.comparer(S, mod, dire, ok)
    except FileNotFoundError as e: dire("  non fait :", e)
    dire(); dire("À VOIR : " + ("rien" if not alertes else "".join("\n  - " + a for a in alertes)))
    open(os.path.join(S.ICI, "controle.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
