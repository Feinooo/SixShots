# -*- coding: utf-8 -*-
"""
CouleursSkins.X.teinte réécrite en Python, appliquée à CHAQUE Color3.fromRGB des modules d'effets des couteaux.
  python -I -B teintes.py            une image par couteau : planches/teintes_<couteau>.png (à gauche la teinte du module, puis les 4 couleurs)
"""
import json, math, os, re, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
MODULES = {
    "Monarch": ["src/ReplicatedStorage/AnimsMonarch.lua", "src/ReplicatedStorage/FinisherMonarch.lua"],
    "BigCatch": ["src/ReplicatedStorage/AnimsBigCatch.lua", "src/ReplicatedStorage/FinisherBigCatch.lua"],
    "LastTrain": ["src/ReplicatedStorage/AnimsLastTrain.lua", "src/ReplicatedStorage/FinisherLastTrain.lua"],
}


def lab(c):
    c = np.asarray(c, np.float64)
    c = np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
    l = np.cbrt(c @ np.array([0.4122214708, 0.5363325363, 0.0514459929]))
    m = np.cbrt(c @ np.array([0.2119034982, 0.6806995451, 0.1073969566]))
    s = np.cbrt(c @ np.array([0.0883024619, 0.2817188376, 0.6299787005]))
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def brut(L, a, b):
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def couleur(L, a, b):
    k = 1.0
    for _ in range(12):
        t = brut(L, a * k, b * k)
        if min(t) >= -0.002 and max(t) <= 1.002:
            break
        k *= 0.92
    gam = lambda x: x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    return tuple(int(round(255 * gam(min(max(x, 0), 1)))) for x in brut(L, a * k, b * k))


def teinte(p, ancres, c, finisher):
    """-> (couleur, rôle ou None)"""
    v0 = lab(np.array(c) / 255)
    proche, dm = None, math.inf
    for r, g, b, role in ancres:
        q = lab(np.array((r, g, b)) / 255)
        d = (0.5 * (q[0] - v0[0])) ** 2 + (q[1] - v0[1]) ** 2 + (q[2] - v0[2]) ** 2
        if d < dm:
            proche, dm = (q, role), d
    C = math.hypot(v0[1], v0[2])
    if proche is None or (C < 0.022 and dm > 1e-5):
        return c, None
    q, role = proche
    role = role.split("|")[1 if finisher else 0] if "|" in role else role
    if role == "garde":
        return c, role
    lum = p.get("lumieres", {})
    but = p["effets"].get(role) or (p.get(role) if role in ("corps", "crosse", "detail", "accent") else None) or lum.get("second" if role == "second_lumiere" else role)
    if but is None:
        return c, role + " ?"
    if dm <= 1e-5:
        return tuple(but), role
    v = lab(np.array(but) / 255)
    L = min(max(v[0] * min(max(v0[0] / max(q[0], 0.05), 0.35), 1.7), 0), 0.985)
    Cv = math.hypot(v[1], v[2]) * min(max(C / max(math.hypot(q[1], q[2]), 0.02), 0.15), 1.5)
    e = math.atan2(v0[2], v0[1]) - math.atan2(q[2], q[1])
    e = (e + math.pi) % (2 * math.pi) - math.pi
    h = math.atan2(v[2], v[1]) + 0.6 * min(max(e, -1), 1)
    return couleur(L, Cv * math.cos(h), Cv * math.sin(h)), role


def releve(f):
    """les Color3.fromRGB d'un module : [(ligne, nom ou début de ligne, (r, g, b))] ; et ce qui échappe à CouleursSkins"""
    t = open(os.path.join(RACINE, f), encoding="utf-8").read().split("\n")
    L, reste, passe = [], [], any("CouleursSkins" in l and "pour(script)" in l for l in t)
    for i, l in enumerate(t, 1):
        code = l.split("--")[0]
        n = re.match(r"\s*(?:local\s+)?([\w.]+)\s*=", code)
        for k, m in enumerate(re.finditer(r"fromRGB\((\d+),\s*(\d+),\s*(\d+)\)", code)):
            L.append((i, (n.group(1) if n else code.strip()[:14]) + (" %d" % k if code.count("fromRGB") > 1 else ""), tuple(int(x) for x in m.groups())))
        for m in re.finditer(r"Color3\.(new|fromHSV|fromHex)\([^)]*\)|BrickColor\S*", code):
            reste.append((i, m.group(0)))
    return L, reste, passe


if __name__ == "__main__":
    sys.path[:0] = [ICI, os.path.join(RACINE, "blender", "couleurs")]
    from outils_couleurs import texte, rect, ecrire
    from ancres import ANCRES
    P = json.load(open(os.path.join(RACINE, "docs", "couteaux", "couleurs", "palettes_couteaux.json"), encoding="utf-8"))
    for b, fichiers in MODULES.items():
        if b not in ANCRES:
            continue
        T = [p for p in P if p["base"] == b]
        R = [(f, *releve(f)) for f in fichiers]
        n = sum(max(len(r[1]), 1) + 1 for r in R)
        a = np.zeros((60 + n * 34, 1330, 3), np.float32) + 0.13
        for j, x in enumerate(["module"] + [p["court"] for p in T]):
            texte(a, x, 290 + j * 206, 14, 20)
        y = 52
        for f, L, reste, passe in R:
            nom = os.path.basename(f)
            print(nom, ": passe par CouleursSkins" if passe else ": aucun Color3, rien à traduire" if not L and not reste else ": NE PASSE PAS par CouleursSkins", "| hors traduction :", reste or "rien")
            texte(a, nom + ("" if L else "  (aucune teinte dans ce module)"), 10, y + 6, 14, (1, .85, .5))
            y += 34
            for i, q, c in L:
                texte(a, "l. %d  %s" % (i, q), 10, y + 6, 14)
                rect(a, 290, y, 120, 28, c)
                texte(a, "%d,%d,%d" % c, 294, y + 6, 14, (0, 0, 0) if sum(c) > 380 else (1, 1, 1))
                s = []
                for j, p in enumerate(T):
                    v, role = teinte(p, ANCRES[b], c, nom.startswith("Finisher"))
                    rect(a, 496 + j * 206, y, 120, 28, v)
                    texte(a, "%d,%d,%d" % v, 500 + j * 206, y + 6, 14, (0, 0, 0) if sum(v) > 380 else (1, 1, 1))
                    texte(a, str(role)[:10], 620 + j * 206, y + 6, 14, (.7, .7, .75))
                    s.append("%s %s" % (p["court"], v))
                print("  l.%-4d %-12s %-16s [%s] %s" % (i, q, c, role, " | ".join(s)))
                y += 34
        s = os.path.join(ICI, "planches", "teintes_%s.png" % b.lower())
        ecrire(a, s)
        print(s)
