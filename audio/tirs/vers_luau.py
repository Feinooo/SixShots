# -*- coding: utf-8 -*-
"""SIX SHOTS : écrit la table des tirs dans src/ReplicatedStorage/TirsSkins.lua (2027-01-02).
   python.exe -I -B audio/tirs/vers_luau.py
Un tir = le son maison (Tir_<Id>.wav, ID Roblox dans ids.json) + une vraie détonation (COUPS) + parfois un vrai bruit de matière (MATIERES).
Les sons du Creator Store ont été mesurés dans Studio (AudioPlayer -> AudioAnalyzer) : crête, seconde du début, seconde de la crête.
Les couches sont calées sur leur début et dosées par rapport au son maison : DB_COUP et DB_MATIERE, ou reglages.json pour un skin (coup, matiere : dB ;
   finC, finM : durée gardée ; apres, apresM : retard en s ; matiere = null : aucune), tiré de NOTES.md."""
import json, os, re, sys, wave
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(os.path.dirname(ICI))
CIBLE = RACINE + "/src/ReplicatedStorage/TirsSkins.lua"
V_SON = 1.1       # volume du son maison (x volume des effets du joueur) : aussi fort que le Water Gun, sans saturer avec ses couches
DB_COUP, DB_MATIERE = -5.0, -7.0
# id : (crête mesurée, seconde du début)
COUPS = {
    9117396996: (.68, .041), 9112912848: (.47, .004), 9119295553: (.55, .002), 9113024509: (.77, .002), 9119134538: (.77, .009),
    9119297471: (.62, .013), 9113852810: (.57, .002), 9117402631: (.57, .002), 9118173739: (.59, .004), 9117399536: (.57, .006),
    9119296003: (.55, .002), 9113853005: (.62, .004), 9113852799: (.58, .006), 9118174272: (.58, .004), 9117397684: (.65, .004),
    9119297480: (.62, .002), 9118174539: (.56, .004), 9119135785: (.77, .053), 9112912106: (.53, .011), 9117397321: (.67, .004),
    9119296692: (.62, .004), 9117400585: (.54, .004), 9114727096: (.73, .009), 9118173988: (.58, .004), 9112912168: (.51, .009),
    9113024827: (.78, .002), 9119297787: (.62, .002), 9119135495: (.77, .009), 9117400892: (.58, .011), 9119296200: (.59, .002),
    9114729298: (.78, .036), 9118174271: (.56, .004), 9114729252: (.76, .028), 9118173992: (.55, .004), 9114727561: (.72, .009),
    9116973607: (.98, .023), 9113852499: (.55, .006), 9119298326: (.56, .002), 9114727327: (.72, .009), 86036041526253: (.43, .009),
    9119297238: (.61, .002), 9117399285: (.61, .004), 9113024631: (.78, .002),
}
# id : (crête, début, crête atteinte en ms après le début, durée gardée)
MATIERES = {
    9116673678: (1.0, .004, 15, .60), 9125675123: (1.0, .172, 133, .55), 9114592252: (1.0, .616, 2, .40), 9117891586: (1.0, .102, 51, .50),
    9117983605: (.98, .309, 123, .35), 9114592245: (.72, .430, 2, .45), 9120826936: (.70, .129, 154, .45), 9113445305: (.59, .002, 2, .35),
    9120663217: (.45, .193, 7, .20), 9116233544: (.49, .518, 115, .55), 9114630843: (.48, .254, 98, .50), 9125620110: (.90, .345, 139, .45),
    9114277757: (.46, .011, 40, .55), 9117985933: (.69, .266, 72, .60), 9113133597: (.43, .004, 22, .30), 9119743648: (.42, .624, 11, .30),
    9119594718: (.66, .009, 96, .45), 9116329927: (.69, .119, 62, .60), 9116230964: (.80, .620, 130, .60), 9120705982: (1.0, .032, 58, .60),
    9116235387: (.64, .983, 128, .50), 9114592102: (.88, .736, 12, .45), 9119594928: (.98, .236, 128, .50), 9117988143: (.55, .223, 109, .35),
    9120314645: (.50, .038, 22, .90), 9116973611: (.99, .004, 47, .45), 9117982781: (.78, .009, 72, .55), 9114858583: (1.0, .347, 124, .60),
    9114086455: (.99, .004, 58, .80), 9117982449: (.80, .013, 94, .80), 9114001369: (.51, .028, 0, .15), 9125573849: (.34, .002, 2, .12),
    9125675096: (.98, .172, 137, 1.0), 9114559389: (.70, .019, 4, .45), 9117987817: (.64, .091, 141, .40), 9117891377: (.87, .006, 107, .60),
    9116235720: (.62, .251, 79, .70),
}
# skin : (détonation, vitesse, matière ou None, vitesse de la matière)
SKINS = {
    "Service": (9117396996, 1, None, 1), "Frontier": (9112912848, .92, None, 1), "Marshal": (9119295553, 1, None, 1),
    "Ironclad": (9113024509, 1, 9116673678, 1), "Tactical": (9119134538, 1, None, 1),
    "Sovereign": (9119297471, 1, 9125675123, 1), "Glacier": (9113852810, 1, 9114592252, 1.05), "Venom": (9117402631, 1, 9117891586, .9),
    "Solaris": (9118173739, 1, 9117983605, 1.1), "Crimsonite": (9117399536, 1, 9114592245, .9), "Sakura": (9119296003, 1, 9120826936, 1.15),
    "Cobalt": (9113853005, 1, 9113445305, 1), "Viper": (9113852799, 1.03, 9120663217, 1), "Nebula": (9118174272, 1, 9116233544, 1),
    "Aegis": (9117397684, 1, 9114630843, 1),
    "Valkyrie": (9119297480, 1, 9125620110, 1.1), "Tempest": (9118174539, 1, 9114277757, 1), "Phantom": (9119135785, 1, None, 1),
    "Inferno": (9112912106, 1, 9117985933, 1), "Chronos": (9117397321, 1, 9113133597, 1.15), "Ronin": (9119296692, 1, 9119743648, 1),
    "Pulse": (9117400585, 1.03, 9119594718, 1.1), "Eclipse": (9114727096, .95, 9116329927, 1), "Zenith": (9118173988, 1, 9116230964, 1.05),
    "Vortex": (9112912168, 1, 9120705982, 1),
    "Astral": (9113024827, 1, 9116235387, 1), "Obsidian": (9112912168, .84, 9114592102, .8), "Seraph": (9119297787, 1, None, 1),
    "Specter": (9119135495, .94, None, 1), "Plasma": (9117400892, 1, 9119594928, 1), "Kitsune": (9119296200, 1, 9117988143, 1.1),
    "Kraken": (9114729298, .95, 9120314645, 1), "Titan": (9118174271, .95, 9116973611, .95), "Nova": (9114729252, 1, 9117982781, 1.05),
    "Frostwyrm": (9118173992, .95, 9114858583, 1),
    "Gaia": (9114727561, 1, 9114086455, 1), "Pirate": (9116973607, 1, 9117982449, .95), "Mosquito": (9113852499, 1.06, 9114001369, 1),
    "Dawnlotus": (9119298326, 1, 9125573849, 1), "Requiem": (9114727327, .92, 9125675096, .9), "Reckoning": (9118174272, .92, 9114559389, .9),
    "Wyrmfire": (9112912106, .88, 9117987817, .95), "Hollyquill": (86036041526253, 1, None, 1), "Blackthorn": (9119297238, 1, None, 1),
    "Switchback": (9117399285, 1.03, None, 1), "Andromeda": (9113024631, .95, 9116235720, .95),
}


def fichier(i):
    for d in (ICI, RACINE + "/audio/skins_v3/tir", RACINE + "/audio/skins_v2/" + i.lower()):
        for n in ("Tir_%s.wav" % i, {"Switchback": "SS_Tir.wav", "Andromeda": "SA_Tir.wav"}.get(i, "-")):
            if os.path.exists(d + "/" + n):
                return d + "/" + n


def crete(chemin):
    with wave.open(chemin) as w:
        assert w.getsampwidth() == 2, chemin
        return float(np.abs(np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")).max()) / 32768


def n(x, d=3):
    return ("%.*f" % (d, x)).rstrip("0").rstrip(".").replace("0.", ".", 1) if x < 1 else ("%.*f" % (d, x)).rstrip("0").rstrip(".")


def main():
    ids = json.load(open(ICI + "/ids.json", encoding="utf-8")) if os.path.exists(ICI + "/ids.json") else {}
    regl = json.load(open(ICI + "/reglages.json", encoding="utf-8")) if os.path.exists(ICI + "/reglages.json") else {}
    lignes, sans = [], []
    for k, (c, vc, m, vm) in SKINS.items():
        if not ids.get(k):
            sans.append(k); continue
        r = regl.get(k, {})
        vs = V_SON * 10 ** (r.get("son", 0) / 20)
        ref = vs * crete(fichier(k))
        pc, dc = COUPS[c]
        def plus(f, retard):  # durée gardée (fondu) et retard, facultatifs
            return (", fin = " + n(f, 2) if f else "") + (", apres = " + n(retard, 3) if retard else "")
        l = "\t%s = { son = { %d, v = %s }, coup = { %d, de = %s, v = %s%s%s }" % (k, ids[k], n(vs, 2), c, n(dc), n(ref * 10 ** (r.get("coup", DB_COUP) / 20) / pc, 2), ", t = " + n(vc, 2) if vc != 1 else "", plus(r.get("finC"), r.get("apres")))
        if m and r.get("matiere", 0) is not None:
            pm, dm, tc, fin = MATIERES[m]
            # une attaque lente commence juste avant sa crête (35 ms au plus) : elle tombe avec le coup, pas après
            de = dm + max(0, tc / 1000 - .035)
            l += ", matiere = { %d, de = %s, v = %s%s, fin = %s }" % (m, n(de), n(ref * 10 ** (r.get("matiere", DB_MATIERE) / 20) / pm, 2), ", t = " + n(vm, 2) if vm != 1 else "", n(r.get("finM", fin), 2) + plus(None, r.get("apresM", r.get("apres"))))
        lignes.append(l + " },")
    s = open(CIBLE, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"
    a, b = s.index("M.TIRS = {"), s.index("-- [[FIN]]")
    s = s[:a] + nl.join(["M.TIRS = {"] + lignes + ["}", ""]) + s[b:]
    open(CIBLE, "w", encoding="utf-8", newline="").write(s)
    print(len(lignes), "tirs écrits ; sans son envoyé :", ", ".join(sans) or "aucun")
    d = [c for c, *_ in SKINS.values()]; print("détonations différentes :", len(set(d)), "sur", len(d))


if __name__ == "__main__":
    main()
