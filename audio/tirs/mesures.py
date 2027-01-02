# -*- coding: utf-8 -*-
"""
SIX SHOTS : mesures des tirs (docs/skins_v2/CONTRAT_TIRS.md).

    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B audio/tirs/mesures.py

Relit tous les Tir_<Id>.wav, contrôle le contrat, écrit MESURES.md, matrice_distance.png et planche_spectres.png.

Définitions (les mêmes pour tous) :
  sonie     : pondération K (UIT-R BS.1770, les deux filtres), moyenne sur les 300 premières ms, en LUFS mono
  crête     : plus grande valeur absolue (dBFS) et son instant
  attaque   : de 10 % à 90 % de la crête, en microsecondes / instant de la crête, en ms
  téléphone : la même sonie sans rien sous 350 Hz (ce que rend un haut-parleur de téléphone)
  coup      : de combien les 20 premières ms dominent la plus forte tranche de 20 ms qui suit (un tir, pas un souffle)
  60-180 Hz : niveau efficace de la bande sur 200 ms, par rapport au son entier (dB)
  descente  : instant à partir duquel la crête locale (5 ms) reste 20 dB sous la crête du fichier
  2,5-5 kHz : plus longue durée où la bande (RMS 10 ms) reste au-dessus de -26 dBFS (25 dB sous la crête)
  > 10 kHz  : part d'énergie après 30 ms (dB)
  note seule: part d'énergie du partiel le plus fort au-dessus de 250 Hz (25 à 250 ms) : près de 1 = « bip »
  distance  : voir distance()
"""
import os
import sys
import wave
import numpy as np

SR = 44100
ICI = os.path.dirname(os.path.abspath(__file__))


def N(d):
    return int(round(d * SR))


def lire(chemin):
    with wave.open(chemin, "rb") as w:
        n, c, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        larg = w.getsampwidth()
        b = w.readframes(n)
    if larg == 2:
        x = np.frombuffer(b, "<i2").astype(float) / 32768
    else:
        a = np.frombuffer(b, np.uint8).reshape(-1, 3).astype(np.int32)
        x = (((a[:, 0] | a[:, 1] << 8 | a[:, 2] << 16) ^ 0x800000) - 0x800000) / 8388608.0
    x = x.reshape(-1, c).mean(1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    return x


_K = {}


def rep_k(Nf):
    """Réponse complexe des deux filtres K (coefficients de la norme, recalculés pour 44,1 kHz)."""
    if Nf not in _K:
        z = np.exp(-2j * np.pi * np.fft.rfftfreq(Nf))
        f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
        K = np.tan(np.pi * f0 / SR)
        Vh, Vb = 10 ** (G / 20), (10 ** (G / 20)) ** 0.4996667741545416
        a0 = 1 + K / Q + K * K
        h = ((Vh + Vb * K / Q + K * K) + 2 * (K * K - Vh) * z + (Vh - Vb * K / Q + K * K) * z ** 2) / a0
        h /= 1 + 2 * (K * K - 1) / a0 * z + (1 - K / Q + K * K) / a0 * z ** 2
        f0, Q = 38.13547087602444, 0.5003270373238773
        K = np.tan(np.pi * f0 / SR)
        a0 = 1 + K / Q + K * K
        h *= (1 - 2 * z + z ** 2) / (1 + 2 * (K * K - 1) / a0 * z + (1 - K / Q + K * K) / a0 * z ** 2)
        _K[Nf] = h
    return _K[Nf]


def pond_k(x):
    Nf = 1 << int(np.ceil(np.log2(len(x) + 4096)))
    return np.fft.irfft(np.fft.rfft(x, Nf) * rep_k(Nf), Nf)[:len(x)]


def sonie300(x):
    y = pond_k(x)[:N(0.3)]
    return -0.691 + 10 * np.log10(np.sum(y ** 2) / N(0.3) + 1e-12)


def franchise(x):
    """De combien (dB) les 20 premières ms dominent la plus forte tranche de 20 ms qui suit (après 45 ms), pondération K."""
    y = pond_k(x)
    c = np.concatenate([[0], np.cumsum(y ** 2)])
    k = N(.02)
    a = np.arange(N(.045), len(x) - k, N(.002))
    return 10 * np.log10((c[k] + 1e-12) / ((c[a + k] - c[a]).max() + 1e-12))


def bande_dure(x, lo, hi):
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(n + 2048)))
    f = np.fft.rfftfreq(Nf, 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1e-3)) ** 12) / (1 + (f / hi) ** 12)
    return np.fft.irfft(np.fft.rfft(x, Nf) * m, Nf)[:n]


def rms_env(x, fen=0.010):
    k = max(1, N(fen))
    c = np.concatenate([[0.0], np.cumsum(x ** 2)])
    a = np.clip(np.arange(len(x)) - k // 2, 0, len(x))
    b = np.clip(a + k, 0, len(x))
    return np.sqrt(np.maximum(c[b] - c[a], 0) / k)


def crete_env(x, fen=0.005):
    k = N(fen)
    m = int(np.ceil(len(x) / k))
    return np.array([np.abs(x[i * k:(i + 1) * k]).max() for i in range(m)]), k


def plus_long(b):
    m = c = 0
    for v in b:
        c = c + 1 if v else 0
        m = max(m, c)
    return m


def centre(x, t0, t1):
    s = x[N(t0):N(t1)]
    if len(s) < 64:
        return 0.0
    S = np.abs(np.fft.rfft(s * np.hanning(len(s)), 8192)) ** 2
    f = np.fft.rfftfreq(8192, 1 / SR)
    return float(np.sum(S * f) / (np.sum(S) + 1e-20))


def note_seule(x):
    fen, pas = 2048, 512
    f = np.fft.rfftfreq(fen, 1 / SR)
    k0 = np.searchsorted(f, 250)
    P, E = [], []
    for a in range(N(0.025), N(0.25), pas):
        s = x[a:a + fen]
        if len(s) < fen:
            s = np.pad(s, (0, fen - len(s)))
        S = np.abs(np.fft.rfft(s * np.hanning(fen))) ** 2
        S = S[k0:]
        i = int(np.argmax(S))
        P.append(S[max(0, i - 2):i + 3].sum() / (S.sum() + 1e-15))
        E.append(S.sum())
    E = np.sqrt(np.array(E))
    return float(np.sum(np.array(P) * E) / (E.sum() + 1e-15))


def mesurer(x):
    m = {}
    a = np.abs(x)
    c = a.max()
    i = int(np.argmax(a))
    m["duree"] = len(x) / SR
    m["crete"] = 20 * np.log10(c + 1e-12)
    m["t_crete"] = i / SR * 1000
    i90 = int(np.argmax(a >= 0.9 * c))
    i10 = int(np.argmax(a >= 0.1 * c))
    m["debut"] = i10 / SR * 1000
    m["montee_us"] = (i90 - i10) / SR * 1e6
    m["asym"] = 20 * np.log10(max(x.max(), 1e-9) / max(-x.min(), 1e-9))
    m["sonie"] = sonie300(x)
    m["telephone"] = sonie300(bande_dure(x, 350, 30000))
    m["facteur"] = m["crete"] - m["sonie"]
    s = x[:N(0.2)]
    g = bande_dure(s, 60, 180)
    m["grave"] = 10 * np.log10(np.sum(g ** 2) / np.sum(s ** 2) + 1e-12)
    S = np.abs(np.fft.rfft(x[:N(0.3)], 65536)) ** 2
    f = np.fft.rfftfreq(65536, 1 / SR)
    m["bandes"] = [int(round(100 * S[(f >= a) & (f < b)].sum() / S.sum())) for a, b in ((0, 180), (180, 600), (600, 2000), (2000, 6000), (6000, 23000))]
    e, k = crete_env(x)
    sous = np.nonzero(e > c * 0.1)[0]
    m["descente"] = (sous[-1] + 1) * k / SR
    e2 = rms_env(bande_dure(x, 2500, 5000))
    m["aigu_tenu"] = plus_long(e2 > 10 ** (-26 / 20)) / SR
    h = bande_dure(x, 10000, 30000)
    m["sifflet"] = 10 * np.log10(np.sum(h[N(0.03):] ** 2) / np.sum(x ** 2) + 1e-12)
    m["note"] = note_seule(x)
    for cle, (t0, t1) in dict(c0=(0, 0.012), c1=(0.03, 0.08), c2=(0.12, 0.25)).items():
        m[cle] = centre(x, t0, t1)
    m["coup"] = franchise(x)
    m["fin"] = 20 * np.log10(np.abs(x[-N(0.002):]).max() / c + 1e-9)
    return m


REGLES = [
    ("crete", lambda v: -1.15 <= v <= -0.95, "crête -1,0"),
    ("t_crete", lambda v: v < 12, "crête avant 12 ms"),
    ("facteur", lambda v: v >= 9, "punch >= 9 dB"),
    ("descente", lambda v: v <= 0.45, "-20 dB avant 0,45 s"),
    ("aigu_tenu", lambda v: v <= 0.12, "2,5-5 kHz <= 0,12 s"),
    ("sifflet", lambda v: v <= -30, "rien au-dessus de 10 kHz"),
    ("grave", lambda v: v >= -11, "grave 60-180 Hz"),
    ("duree", lambda v: 0.449 <= v <= 1.101, "0,45 à 1,10 s"),
    ("coup", lambda v: v >= 2.5, "le coup domine"),
    ("note", lambda v: v <= 0.55, "pas de bip"),
]


# ============================================================ ce qui distingue deux tirs
FR = np.array([0, 5, 12, 22, 35, 55, 80, 110, 150, 200, 260, 330, 420, 540]) / 1000.0
BARK = np.array([40, 100, 200, 300, 400, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150, 3700, 4400, 5300, 6400, 7700, 9500, 12000])


def carte(x):
    """Ce qu'on entend : niveau (dB, pondéré K) dans 23 bandes de Bark et 13 tranches de temps, borné à 42 dB sous le maximum ;
    plus la « matière » de chaque tranche : tonal ou bruit, battements (10-30 Hz, 30-90 Hz, 90-250 Hz)."""
    y = pond_k(np.pad(x, (0, max(0, N(0.6) - len(x)))))[:N(0.6)]
    # banc de filtres gaussiens (phase nulle, étalement < 3 ms au-dessus de 300 Hz)
    Nf = 1 << int(np.ceil(np.log2(len(y) + 4096)))
    f = np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1)
    Y = np.fft.rfft(y, Nf)
    P = np.zeros((23, 13))
    for b in range(23):
        m = np.clip((f - BARK[b]) / (0.25 * (BARK[b + 1] - BARK[b])) + 0.5, 0, 1) * np.clip((BARK[b + 1] - f) / (0.25 * (BARK[b + 1] - BARK[b])) + 0.5, 0, 1)
        z = np.fft.irfft(Y * m, Nf)[:len(y)]
        c = np.concatenate([[0], np.cumsum(z ** 2)])
        for k in range(13):
            a, e = N(FR[k]), N(FR[k + 1])
            P[b, k] = (c[e] - c[a]) / (e - a)
    Q = np.pad(P, ((1, 1), (0, 0)), mode="edge")
    P = .25 * Q[:-2] + .5 * Q[1:-1] + .25 * Q[2:]              # (les hasards du bruit ne comptent pas)
    L = 10 * np.log10(P + 1e-12)
    L = np.maximum(L, L.max() - 42)
    # matière
    mat = np.zeros((4, 13))
    env = np.sqrt(np.maximum(rms_env(bande_dure(y, 250, 9000), 0.0015) ** 2, 1e-12))
    for k in range(3, 13):
        a, e = N(FR[k]), N(FR[k + 1])
        fen = max(e - a, 2048)
        s = y[a:a + fen]
        s = np.pad(s, (0, fen - len(s)))
        S = np.abs(np.fft.rfft(s * np.hanning(fen), 8192)) ** 2
        ff = np.fft.rfftfreq(8192, 1 / SR)
        S = S[(ff > 250) & (ff < 9000)]
        q = np.sort(S)[::-1]
        mat[0, k] = np.sum(q[:60]) / (S.sum() + 1e-15)          # part d'énergie dans les pics les plus forts : tonal (1) ou bruit (0)
    le = np.log(env + 1e-4)
    for j, (lo, hi) in enumerate(((10, 30), (30, 90), (90, 250))):
        b = bande_dure(np.pad(le - np.linspace(le[0], le[-1], len(le)), (2048, 2048)), lo, hi)[2048:-2048]
        c = np.concatenate([[0], np.cumsum(b ** 2)])
        for k in range(4, 12):
            a, e = max(0, N(FR[k] - 0.015)), min(len(b), N(FR[k + 1] + 0.015))
            mat[j + 1, k] = np.sqrt((c[e] - c[a]) / (e - a))
    return L, mat


def distance(A, B):
    """Écart moyen entre deux cartes (dB). On laisse l'une glisser de ±3 bandes de Bark (et prendre le même niveau) avant de comparer :
    deux tirs identiques joués à des hauteurs différentes ont donc une distance presque nulle ; seuls le timbre et la forme comptent.
    La matière (tonal / bruit, battements) s'ajoute."""
    La, Ma = A
    Lb, Mb = B
    best = 1e9
    poids = np.array([0.7, 0.8, 0.9, 1, 1, 1.1, 1.1, 1.1, 1.1, 1, 0.9, 0.7, 0.5])
    x = np.arange(23.0)
    for s in np.arange(-3, 3.01, .5):
        u = np.clip(x + s, 0, 22)
        k = np.minimum(u.astype(int), 21)
        w = (u - k)[:, None]
        dedans = (x + s >= 0) & (x + s <= 22)
        a = La[dedans]
        b = (Lb[k] * (1 - w) + Lb[k + 1] * w)[dedans]
        d = a - b
        d = d - np.average(d.mean(0), weights=poids)
        v = np.sqrt(np.average((d ** 2).mean(0), weights=poids)) + 0.25 * abs(s)
        best = min(best, v)
    dm = np.array([14.0, 9.0, 7.0, 7.0])[:, None] * (Ma - Mb)
    return float(np.hypot(best, np.sqrt((dm[:, 3:12] ** 2).mean() * 2)))


def refait(nom):
    """Le même tir, avec un autre tirage au sort : ce que vaut la distance entre deux sons qu'on prendrait pour le même."""
    import moteur
    import tirs_sons
    a = moteur.alea
    tirs_sons.alea = lambda *g: a(99, *g)
    y = moteur.finir(tirs_sons.TIRS[nom][1]())[0]
    tirs_sons.alea = a
    return distance(carte(lire(os.path.join(ICI, "Tir_%s.wav" % nom))), carte(y))


TEMOINS = ("Service", "Ironclad", "Solaris", "Kitsune", "Requiem", "Wyrmfire", "Tempest", "Inferno", "Frontier")


def principal():
    from concurrent.futures import ProcessPoolExecutor
    from images import planche, matrice
    import tirs_sons
    sys.stdout.reconfigure(encoding="utf-8")
    noms = list(tirs_sons.TIRS)
    ecarts_wav = []
    for n in noms:
        with wave.open(os.path.join(ICI, "Tir_%s.wav" % n), "rb") as w:
            if (w.getframerate(), w.getsampwidth(), w.getnchannels()) != (44100, 2, 1):
                ecarts_wav.append(n)
    X = {n: lire(os.path.join(ICI, "Tir_%s.wav" % n)) for n in noms}
    with ProcessPoolExecutor(8) as ex:
        M = dict(zip(noms, ex.map(mesurer, X.values())))
        C = list(ex.map(carte, X.values()))
        re = dict(zip(TEMOINS, ex.map(refait, TEMOINS)))
    D = np.array([[0.0 if i == j else distance(C[i], C[j]) for j in range(len(noms))] for i in range(len(noms))])
    D = (D + D.T) / 2
    rep = float(np.median(list(re.values())))
    wg = os.path.join(ICI, "..", "watergun", "WG_Tir.wav")
    W = mesurer(lire(wg)) if os.path.exists(wg) else None
    med = float(np.median([M[n]["sonie"] for n in noms]))
    fautes = {}
    for n in noms:
        f = [txt for cle, ok, txt in REGLES if not ok(M[n][cle])]
        if abs(M[n]["sonie"] - med) > 0.8:
            f.append("sonie à plus de 0,8 dB des autres")
        if M[n]["debut"] > 1.0:
            f.append("blanc avant l'attaque")
        if n in ecarts_wav:
            f.append("format du WAV")
        fautes[n] = f
    vois = {}
    for i, n in enumerate(noms):
        o = np.argsort(D[i] + 1e6 * (np.arange(len(noms)) == i))[:2]
        vois[n] = [(noms[k], D[i, k]) for k in o]
    L = ["# Mesures des tirs", "", "Écrit par `mesures.py` (définitions en tête de ce fichier). %d sons, contrat : docs/skins_v2/CONTRAT_TIRS.md." % len(noms), ""]
    nb = sum(1 for f in fautes.values() if f)
    L += ["- Contrat : **%s**." % ("les %d tirs passent" % len(noms) if nb == 0 else "%d tirs en défaut : " % nb + " ; ".join("%s (%s)" % (n, ", ".join(f)) for n, f in fautes.items() if f))]
    S = [M[n]["sonie"] for n in noms]
    v1 = np.array([vois[n][0][1] for n in noms])
    tri = sorted({tuple(sorted((n, vois[n][0][0]))) + (round(vois[n][0][1], 1),) for n in noms}, key=lambda a: a[2])
    L += ["- Sonie (300 ms, pondération K) : de %.1f à %.1f LUFS%s." % (min(S), max(S), "" if W is None else " ; le Water Gun est à %.1f (son jet tient plus longtemps) : pour l'égaler dans le jeu, monter ces tirs d'environ %.1f dB" % (W["sonie"], W["sonie"] - med)),
          "- Plus proche voisin : %.1f au minimum, %.1f en médiane. Repère, le même tir refait avec un autre hasard : %.1f en médiane (%s)." % (v1.min(), np.median(v1), rep, ", ".join("%s %.1f" % kv for kv in re.items())),
          "  Les tirs de feu et de poudre (Inferno, Frontier) bougent plus d'un tirage à l'autre, parce que leurs bouffées tombent au hasard : leur distance est moins sûre.",
          "- Les dix paires les plus proches : " + ", ".join("%s / %s %.1f" % t for t in tri[:10]) + ".",
          "- Seuils ajoutés aux exigences du contrat : énergie au-dessus de 10 kHz après 30 ms sous -30 dB (Water Gun : %s), grave 60-180 Hz au-dessus de -11 dB, note seule sous 0,55, coup au moins 2,5 dB au-dessus de la suite." % ("-" if W is None else "%.0f dB" % W["sifflet"]), "",
          "| Tir | Durée s | Sonie | Téléphone | Crête dBFS | à ms | Montée µs | Punch dB | Coup dB | 60-180 Hz dB | -20 dB à s | 2,5-5 kHz s | > 10 kHz dB | Note seule | Bandes % | Voisins |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in noms + (["(Water Gun)"] if W else []):
        m = M.get(n, W)
        L.append("| %s | %.2f | %.1f | %.1f | %.2f | %.1f | %.0f | %.1f | %.1f | %.1f | %.2f | %.3f | %.0f | %.2f | %s | %s |" % (
            n, m["duree"], m["sonie"], m["telephone"], m["crete"], m["t_crete"], m["montee_us"], m["facteur"], m["coup"], m["grave"], m["descente"], m["aigu_tenu"], m["sifflet"], m["note"],
            " ".join(str(b) for b in m["bandes"]), ", ".join("%s %.1f" % v for v in vois[n]) if n in vois else "-"))
    L += ["", "Bandes : < 180 Hz, 180-600, 600-2 000, 2 000-6 000, > 6 000 Hz (300 premières ms, même découpe que les vraies détonations mesurées par le pilote).",
          "Téléphone : la sonie sans rien sous 350 Hz. Plus elle est basse, plus le tir perd sur un petit haut-parleur."]
    with open(os.path.join(ICI, "MESURES.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    matrice(noms, D, os.path.join(ICI, "matrice_distance.png"), rep)
    planche([(n, X[n]) for n in noms], os.path.join(ICI, "planche_spectres.png"), colonnes=8, L=230, H=150)
    print("\n".join(L[4:11]))


if __name__ == "__main__":
    if "--brut" in sys.argv:
        for p in [a for a in sys.argv[1:] if a.endswith(".wav")]:
            x = lire(p)
            m = mesurer(x)
            print(os.path.basename(p), " ".join("%s=%s" % (k, v if isinstance(v, list) else "%.4g" % v) for k, v in m.items()))
    else:
        sys.path.insert(0, ICI)
        principal()
