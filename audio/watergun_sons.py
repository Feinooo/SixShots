"""
SIX SHOTS — « WATER GUN » : tous les sons de l'arme, FABRIQUÉS ICI (synthèse, aucun enregistrement d'autrui).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/watergun_sons.py [noms...]

Sortie : audio/watergun/<nom>.wav (44,1 kHz, 16 bits, mono) + une image <nom>.png (enveloppe + spectrogramme) pour
vérifier à l'œil que chaque coup tombe au bon moment. Chaque son d'animation est UN fichier calé sur l'animation
(les moments sont les mêmes que dans src/ReplicatedStorage/AnimsWaterGun.lua : changer les deux ensemble).

L'eau : modèle physique des bulles (une bulle qui naît dans l'eau « chante » une sinusoïde amortie dont la hauteur
dépend de son rayon : f = 3,26 / r, et qui monte un peu en fin de vie près de la surface). Une giclée, un clapotis,
une éclaboussure ou un glouglou = des dizaines de bulles bien réparties + un souffle filtré. Le reste : bruits filtrés
(pression, air), modes amortis (clics, plastique, métal), petites cloches FM (touches « futuristes »).
"""
import numpy as np, wave, os, sys, math, struct, zlib

SR = 44100
ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "watergun")
os.makedirs(SORTIE, exist_ok=True)
rng = np.random.default_rng(20261209)


# ============================================================ outils
def T(d):
    return np.arange(int(round(d * SR))) / SR


def piste(d):
    return np.zeros(int(round(d * SR)))


def poser(dst, src, t0=0.0, gain=1.0):
    i = int(round(t0 * SR))
    if i >= len(dst) or i + len(src) <= 0:
        return dst
    a = max(0, -i)
    n = min(len(src) - a, len(dst) - max(i, 0))
    dst[max(i, 0):max(i, 0) + n] += src[a:a + n] * gain
    return dst


def bruit(d):
    return rng.standard_normal(int(round(d * SR)))


def bande(x, lo=0.0, hi=SR / 2, pente=0.12):
    """Filtre passe-bande doux (FFT, phase nulle). pente en octaves."""
    n = len(x)
    if n == 0:
        return x
    N = 1 << int(np.ceil(np.log2(n + 16)))
    X = np.fft.rfft(x, N)
    f = np.fft.rfftfreq(N, 1 / SR)
    lf = np.log2(np.maximum(f, 1.0))
    m = np.ones_like(f)
    if lo > 0:
        m *= 1 / (1 + np.exp(-(lf - np.log2(lo)) / pente))
    if hi < SR / 2:
        m *= 1 / (1 + np.exp((lf - np.log2(hi)) / pente))
    return np.fft.irfft(X * m, N)[:n]


def env(n_ou_d, att, dec, tenue=0.0):
    """Montée linéaire (att s), plateau (tenue s), puis décroissance exponentielle (constante dec s)."""
    n = n_ou_d if isinstance(n_ou_d, int) else int(round(n_ou_d * SR))
    t = np.arange(n) / SR
    a = np.clip(t / att, 0, 1) if att > 0 else np.ones(n)
    return a * np.exp(-np.maximum(t - att - tenue, 0) / dec)


def fondu(x, fin=0.01):
    k = min(len(x), int(fin * SR))
    if k > 1:
        x[-k:] *= np.linspace(1, 0, k)
    return x


def balayage_sin(f0, f1, d, courbe="exp", phase=0.0):
    t = T(d)
    if courbe == "exp":
        f = f0 * (f1 / f0) ** (t / d)
    else:
        f = f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR + phase)


# ============================================================ l'eau
def bulle(r_mm, amp=1.0, sigma=0.3, phase=None):
    """Une bulle de rayon r (mm) : sinusoïde amortie, hauteur f0 = 3260 / r Hz, qui monte de sigma en fin de vie."""
    f0 = 3260.0 / r_mm
    d = 0.043 * f0 + 0.0014 * f0 ** 1.5
    dur = min(0.6, 7.0 / d)
    t = T(dur)
    f = f0 * (1 + sigma * d * t)
    ph = 2 * np.pi * np.cumsum(f) / SR + (rng.random() * 6.283 if phase is None else phase)
    return amp * np.sin(ph) * np.exp(-d * t) * (1 - np.exp(-t / 0.0003))


def rayon_loi(r_min, r_max, alpha=2.2):
    u = rng.random()
    a = 1 - alpha
    return (r_min ** a + u * (r_max ** a - r_min ** a)) ** (1 / a)


def nuee(d, n, t_moy, r_min, r_max, amp, alpha=2.2, sigma=(0.1, 0.8), t0=0.0, loi="exp"):
    """n bulles réparties dans le temps (loi exponentielle de moyenne t_moy, ou uniforme sur d) : clapotis, gerbes."""
    out = piste(d)
    for _ in range(n):
        r = rayon_loi(r_min, r_max, alpha)
        tb = t0 + (rng.exponential(t_moy) if loi == "exp" else rng.random() * t_moy)
        if tb > d - 0.01:
            continue
        a = amp * (r / r_max) ** 0.45 * (0.45 + 0.75 * rng.random())
        poser(out, bulle(r, a, rng.uniform(*sigma)), tb)
    return out


def souffle(d, lo, hi, att, dec, amp=1.0, tenue=0.0):
    """Souffle / jet : bruit filtré avec enveloppe."""
    return amp * bande(bruit(d), lo, hi) * env(int(round(d * SR)), att, dec, tenue)


def jet_pression(d=0.32, amp=1.0, clair=1.0):
    """Le « PSCHHT » d'un jet d'eau sous pression : bruit très clair qui s'assombrit vite + corps médium."""
    out = piste(d)
    poser(out, souffle(d, 3200, 11000, 0.002, 0.035, 0.9 * clair))
    poser(out, souffle(d, 900, 4800, 0.003, 0.085, 1.0))
    poser(out, souffle(d, 350, 1400, 0.006, 0.06, 0.45))
    return out * amp


def glouglou(d, debut_r, fin_r, glous=5, amp=1.0, t0=0.0):
    """Remplissage : des « glous » (salves de grosses bulles) de plus en plus aigus (le récipient se remplit)."""
    out = piste(d)
    for g in range(glous):
        tg = t0 + (d - t0 - 0.12) * g / max(1, glous - 1) + rng.uniform(-0.015, 0.015)
        k = g / max(1, glous - 1)
        r = debut_r + (fin_r - debut_r) * k
        for _ in range(7):
            rr = r * rng.uniform(0.7, 1.25)
            poser(out, bulle(rr, amp * rng.uniform(0.5, 1.0), rng.uniform(0.2, 0.9)), tg + rng.uniform(0, 0.05))
        poser(out, souffle(0.12, 200, 1600, 0.01, 0.04, 0.25 * amp), tg)
    return out


def clapotis(d=0.5, amp=1.0, grave=1.0):
    """Eau qui bouge dans un récipient fermé (secousse) : grosses bulles molles + petit ressac."""
    out = nuee(d, 26, d * 0.25, 2.2 * grave, 7.5 * grave, amp, alpha=1.6, sigma=(0.05, 0.5))
    poser(out, souffle(d, 250, 2200, 0.02, d * 0.3, 0.18 * amp))
    return out


# ============================================================ mécanique et air
def modes(freqs, decs, amp=1.0, d=0.12, attaque=0.0002):
    t = T(d)
    s = np.zeros_like(t)
    for f, dc in zip(freqs, decs):
        s += np.sin(2 * np.pi * f * t + rng.random() * 6.283) * np.exp(-t / dc)
    return amp * s * (1 - np.exp(-t / attaque))


def clic(hauteur=1.0, amp=1.0, dur=1.0):
    """Clic plastique dur (verrou, valve)."""
    d = 0.08
    s = modes([1700 * hauteur, 2900 * hauteur, 4600 * hauteur, 7100 * hauteur], [0.010 * dur, 0.007 * dur, 0.005 * dur, 0.003 * dur], 1.0, d)
    s += 0.9 * bande(bruit(d), 1800, 12000) * env(int(d * SR), 0.0002, 0.0018)
    return amp * s


def claque(amp=1.0, hauteur=1.0):
    """Verrouillage franc (fin de recharge) : clic + choc sourd + petite résonance métallique."""
    d = 0.25
    out = piste(d)
    poser(out, clic(hauteur * 0.85, 0.9, 1.3))
    poser(out, coup_sourd(160, 70, 0.12, 0.03) * 0.9)
    poser(out, modes([2350 * hauteur, 3720 * hauteur, 5480 * hauteur], [0.06, 0.04, 0.025], 0.25, d), 0.002)
    return out * amp


def coup_sourd(f0=95, f1=48, dur=0.2, dec=0.05):
    t = T(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.025)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec) * (1 - np.exp(-t / 0.0008))


def course_pompe(d=0.16, amp=1.0, aller=True):
    """Un coup de pompe : souffle d'air comprimé (« chhk ») + frottement plastique, puis butée."""
    out = piste(d + 0.12)
    n = int(d * SR)
    t = np.arange(n) / SR
    forme = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    air = bande(bruit(d), 700 if aller else 500, 5200 if aller else 3800) * forme
    poser(out, air * 0.8)
    frot = bande(bruit(d), 2500, 9000) * forme * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * t))
    poser(out, frot * 0.18)
    poser(out, clic(0.75 if aller else 0.6, 0.55, 1.4), d * 0.92)
    poser(out, coup_sourd(130, 60, 0.12, 0.025) * 0.55, d * 0.92)
    return out * amp


def grincement_ressort(amp=1.0, d=0.22, hauteur=1.0):
    """Ressort métallique qui se tend : partiels inharmoniques qui vibrent un peu."""
    t = T(d)
    s = np.zeros_like(t)
    for f, dc, a in ((1830, 0.09, 1.0), (2990, 0.07, 0.7), (4410, 0.05, 0.5), (6120, 0.03, 0.3)):
        f = f * hauteur
        s += a * np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * 9 * t)) * np.exp(-t / dc)
    return amp * s * (1 - np.exp(-t / 0.002))


def sifflement_pression(d, f0, f1, amp=1.0):
    """Petite plainte qui monte : la pression qui grimpe (touche « futuriste », discrète)."""
    t = T(d)
    s = balayage_sin(f0, f1, d) + 0.35 * balayage_sin(f0 * 2.01, f1 * 2.01, d)
    s *= (1 + 0.15 * np.sin(2 * np.pi * 6 * t))
    return amp * s * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.8


def froissement(d=0.25, amp=1.0):
    """Main qui saisit / mouvement d'arme (tissu + air)."""
    return souffle(d, 400, 5000, d * 0.35, d * 0.25, amp) * (0.6 + 0.4 * np.abs(np.sin(np.linspace(0, 7, int(round(d * SR))))))


def cloche(f, dur=1.0, dec=0.3, indice=2.2, ratio=1.41, amp=1.0):
    """Petite cloche FM (touche brillante, aquatique-électronique)."""
    t = T(dur)
    I = indice * np.exp(-t / (dec * 0.4))
    s = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * ratio * t)) * np.exp(-t / dec)
    return amp * s * (1 - np.exp(-t / 0.0015))


def goutte_num(f0, f1, dur=0.18, amp=1.0):
    """« Bloup » numérique : bulle stylisée (balayage montant rapide) + harmonique douce."""
    t = T(dur)
    f = f0 * (f1 / f0) ** np.clip(t / (dur * 0.35), 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.exp(-t / (dur * 0.3))
    return amp * s * (1 - np.exp(-t / 0.001))


def montee(d, lo0, lo1, amp=1.0):
    """Montée de souffle (riser) : une bande de bruit qui monte, en plusieurs tranches fondues."""
    out = piste(d)
    tranches = 10
    for i in range(tranches):
        k = i / (tranches - 1)
        c = lo0 * (lo1 / lo0) ** k
        seg = bande(bruit(d), c * 0.7, c * 1.6)
        t = np.arange(len(seg)) / SR
        poids = np.exp(-((t / d - k) ** 2) / (2 * 0.09 ** 2))
        out += seg * poids
    t = np.arange(len(out)) / SR
    return amp * out * (t / d) ** 1.4


def boum_grave(d=0.9, f0=70, f1=34, amp=1.0, dec=0.3):
    t = T(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec) * (1 - np.exp(-t / 0.004))
    s += 0.5 * bande(bruit(d), 30, 260) * np.exp(-t / (dec * 0.7))
    return amp * s


def verre_craque(amp=1.0):
    """Un craquement de verre : tic très sec + résonances aiguës courtes."""
    d = 0.06
    s = 0.9 * bande(bruit(d), 3000, 14000) * env(int(d * SR), 0.0001, 0.0012)
    s += modes([rng.uniform(4200, 5200), rng.uniform(6300, 7400), rng.uniform(8800, 10200)], [0.012, 0.008, 0.005], 0.5, d)
    return amp * s


def eclats_verre(d=0.7, n=60, amp=1.0):
    """Le verre qui vole en éclats : beaucoup de tintements aigus, denses au début."""
    out = piste(d)
    for _ in range(n):
        tb = rng.exponential(d * 0.18)
        if tb > d - 0.05:
            continue
        f = rng.uniform(3500, 11000)
        tin = modes([f, f * rng.uniform(1.4, 1.7), f * rng.uniform(2.1, 2.6)], [rng.uniform(0.02, 0.07), 0.02, 0.01],
                    rng.uniform(0.3, 1.0), 0.12)
        poser(out, tin, tb)
    poser(out, souffle(d, 2500, 14000, 0.001, 0.05, 0.8))
    return out * amp


def grosse_gerbe(d=1.4, amp=1.0, taille=1.0):
    """Éclaboussure massive : choc + gerbe (centaines de bulles) + ressac + gouttes qui retombent."""
    out = piste(d)
    poser(out, souffle(d, 120, 2400, 0.004, 0.16 * taille, 1.0))           # le corps « SPLASH »
    poser(out, souffle(d, 1800, 12000, 0.002, 0.07, 0.75))                 # l'écume claire
    poser(out, nuee(d, int(220 * taille), 0.10 * taille, 0.8, 9.0 * taille, 0.9, alpha=2.0, sigma=(0.1, 1.0)))
    poser(out, nuee(d, int(90 * taille), 0.35 * taille, 0.5, 2.5, 0.35, alpha=2.4, sigma=(0.2, 0.9)), 0.12)  # retombées
    poser(out, coup_sourd(110, 45, 0.3, 0.07) * 0.8)
    return out * amp


def pluie(d=1.2, n=70, amp=1.0, t_moy=None):
    """Gouttes qui retombent et tapotent (la fin d'une explosion d'eau)."""
    out = piste(d)
    for _ in range(n):
        tb = rng.random() ** 1.6 * (d - 0.05)
        r = rayon_loi(0.4, 2.2, 2.0)
        a = rng.uniform(0.2, 0.7) * (1 - tb / d) ** 0.7
        poser(out, bulle(r, a, rng.uniform(0.3, 1.0)), tb)
        if rng.random() < 0.4:
            poser(out, 0.25 * a * bande(bruit(0.01), 2000, 9000) * env(int(0.01 * SR), 0.0001, 0.0015), tb)
    return out * amp


def reverb(x, duree=0.7, tau=0.13, mix=0.16, lo=250, hi=7000, predelai=0.012):
    """Réverbération courte (réponse impulsionnelle synthétique) : place le son dans l'espace sans le noyer."""
    ir = bruit(duree) * np.exp(-T(duree) / tau)
    ir = bande(ir, lo, hi)
    ir[: int(predelai * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    n = len(x) + len(ir)
    N = 1 << int(np.ceil(np.log2(n)))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[: len(x)]
    return x + mix * y


def mastering(x, crete_db=-1.0, satur=1.6, queue=0.015):
    """Saturation douce (présence, sans écrêter), crête à -1 dBFS, fondu de fin."""
    x = x - np.mean(x)
    m = np.max(np.abs(x)) + 1e-9
    x = np.tanh(satur * x / m) / np.tanh(satur)
    x *= 10 ** (crete_db / 20) / (np.max(np.abs(x)) + 1e-9)
    return fondu(x, queue)


# ============================================================ LES SONS
# ---------------- TIR (0,6 s) : attaque nette + PSCHHT sous pression + corps grave + gouttelettes
def son_tir():
    d = 0.62
    out = piste(d)
    poser(out, clic(1.25, 0.65, 0.7))                                       # la valve claque (attaque)
    poser(out, jet_pression(0.34, 1.0, 1.0), 0.002)                         # le jet sous pression
    poser(out, coup_sourd(120, 52, 0.22, 0.045) * 0.95, 0.0)                # le corps : on SENT le coup
    tchou = balayage_sin(1500, 420, 0.07) * env(int(0.07 * SR), 0.002, 0.03)  # « tchiou » de l'eau qui part
    poser(out, bande(tchou, 300, 3000) * 0.35, 0.004)
    poser(out, nuee(0.5, 30, 0.07, 0.45, 2.0, 0.5, alpha=2.3, sigma=(0.3, 1.0)), 0.035)   # gouttelettes
    poser(out, nuee(0.5, 8, 0.05, 2.0, 4.0, 0.35, alpha=1.8, sigma=(0.1, 0.5)), 0.02)       # petit clapotis dans la boule
    return mastering(reverb(out, 0.5, 0.09, 0.14), -1.0, 1.9)


# ---------------- TIR À VIDE (0,3 s) : clic + pfff sans eau
def son_vide():
    d = 0.32
    out = piste(d)
    poser(out, clic(1.0, 0.8, 0.9))
    poser(out, souffle(0.2, 1200, 6000, 0.003, 0.03, 0.35), 0.003)
    poser(out, nuee(0.3, 5, 0.04, 0.5, 1.2, 0.25, sigma=(0.4, 1.0)), 0.02)
    return mastering(out, -3.0, 1.2)


# ---------------- RECHARGE (2,0 s) : moments (s) = part de la recharge x 2 (voir AnimsWaterGun.RECH)
RECH = {
    "prise": 0.00, "ouvre": 0.20, "remplit": (0.46, 1.02), "ferme": 1.04,
    "pompe1": 1.16, "pompe2": 1.44, "verrou": 1.70, "pret": 1.74,
}


def son_recharge():
    d = 2.25
    out = piste(d)
    R = RECH
    poser(out, froissement(0.22, 0.35), R["prise"])                          # la main bascule l'arme
    poser(out, clapotis(0.4, 0.4), 0.05)                                     # l'eau bouge dans la boule
    poser(out, clic(0.95, 0.8, 1.2), R["ouvre"])                             # VALVE : tchk
    poser(out, souffle(0.3, 1500, 9000, 0.004, 0.09, 0.5), R["ouvre"] + 0.005)   # la pression s'échappe : pssshh
    poser(out, grincement_ressort(0.22, 0.25, 0.9), R["ouvre"] + 0.02)       # le ressort se détend
    a, b = R["remplit"]
    poser(out, glouglou(b - a + 0.1, 6.5, 3.0, 5, 0.95), a)                  # l'eau entre : glou-glou de plus en plus aigu
    poser(out, souffle(b - a, 200, 1800, 0.06, 0.25, 0.35, b - a - 0.25), a)  # ruissellement
    poser(out, clic(1.2, 0.7, 0.9), R["ferme"])                              # valve refermée : tic plus aigu
    for k, cle in enumerate(("pompe1", "pompe2")):                           # 2 coups de pompe : la pression monte
        poser(out, course_pompe(0.11, 0.85, True), R[cle])
        poser(out, course_pompe(0.10, 0.75, False), R[cle] + 0.13)
        poser(out, grincement_ressort(0.16, 0.2, 1.0 + 0.12 * k), R[cle] + 0.03)
    poser(out, sifflement_pression(0.56, 520, 1250, 0.07), R["pompe1"])
    poser(out, claque(1.0, 1.0), R["verrou"])                                # VERROU : clac franc
    poser(out, souffle(0.12, 2500, 10000, 0.002, 0.03, 0.35), R["verrou"] + 0.02)   # petit pschit à la buse
    poser(out, cloche(1568, 0.6, 0.16, 1.4, 2.0, 0.16), R["pret"])           # « prêt » : petite note claire
    poser(out, cloche(2349, 0.5, 0.12, 1.0, 2.0, 0.08), R["pret"] + 0.05)
    return mastering(reverb(out, 0.5, 0.08, 0.12), -1.0, 1.5)


# ---------------- SORTIE (0,8 s) : moments = secondes depuis la sortie (voir AnimsWaterGun : lumière à 0,30 s)
def son_sortie():
    d = 0.9
    out = piste(d)
    poser(out, froissement(0.2, 0.45), 0.0)
    poser(out, clapotis(0.45, 0.55, 1.0), 0.07)                              # l'eau prend du retard et clapote
    poser(out, course_pompe(0.07, 0.45, True), 0.24)                         # petit coup de pompe d'armement
    poser(out, clic(1.15, 0.6, 1.0), 0.31)
    poser(out, goutte_num(520, 1500, 0.2, 0.32), 0.30)                       # mise sous tension : « bloup » qui monte
    poser(out, cloche(1975, 0.5, 0.14, 1.2, 2.0, 0.10), 0.33)
    return mastering(reverb(out, 0.4, 0.08, 0.12), -2.0, 1.3)


# ---------------- INSPECTION (3,4 s) : moments = part x 3,4 (voir GESTES.inspectionSheriffEau et INSP dans AnimsWaterGun)
def son_inspect():
    d = 3.6
    out = piste(d)
    poser(out, froissement(0.32, 0.35), 0.06)                                # présente le flanc gauche
    poser(out, clapotis(0.5, 0.75), 0.18 * 3.4 - 0.04)                       # 1er coup de poignet
    poser(out, clapotis(0.55, 0.85, 1.1), 0.25 * 3.4 - 0.04)                 # 2e
    poser(out, nuee(0.8, 10, 0.3, 1.5, 3.0, 0.18, sigma=(0.1, 0.4)), 0.32 * 3.4)   # l'eau se calme
    poser(out, froissement(0.3, 0.3), 0.56 * 3.4 - 0.12)                     # bascule par-dessus
    poser(out, course_pompe(0.10, 0.75, True), 0.70 * 3.4)                   # flanc droit : le pouce arme la pompe (on voit le piston)
    poser(out, course_pompe(0.09, 0.7, False), 0.70 * 3.4 + 0.12)
    poser(out, grincement_ressort(0.2, 0.2, 1.05), 0.70 * 3.4 + 0.02)
    poser(out, froissement(0.18, 0.3), 0.90 * 3.4 - 0.12)                    # retour en main
    poser(out, clic(1.0, 0.55, 1.2), 0.90 * 3.4)
    poser(out, clapotis(0.4, 0.5), 0.90 * 3.4 + 0.01)
    return mastering(reverb(out, 0.5, 0.08, 0.12), -2.0, 1.3)


# ---------------- KILLS 1 -> 5, puis 6+ (série spéciale)
# Même famille sonore, de plus en plus riche : « bloup » d'eau + petite gerbe + accord clair qui monte.
# Gamme : mi majeur pentatonique, chaque kill monte d'un cran ; à partir de 4 : grave + montée ; 5 : la grande vague.
NOTES = [659.3, 830.6, 987.8, 1108.7, 1318.5, 1661.2, 1975.5, 2217.5, 2637.0]


def accord(fs, dur, dec, amp, t0, out, ecart=0.0, indice=1.6):
    for i, f in enumerate(fs):
        poser(out, cloche(f, dur, dec, indice, 2.0, amp / (1 + 0.25 * i)), t0 + i * ecart)


def son_kill(n):
    d = {1: 0.8, 2: 0.9, 3: 1.05, 4: 1.25, 5: 2.1}[n]
    out = piste(d + 0.4)
    # le « bloup » (une grosse goutte stylisée) : 1, 2, 3 gouttes de plus en plus aiguës
    nb = min(n, 3)
    for i in range(nb):
        f0 = 380 * (1.12 ** (n - 1)) * (1.26 ** i)
        poser(out, goutte_num(f0, f0 * 2.6, 0.2, 0.55), 0.055 * i)
    # l'eau : petite gerbe dès le 1er, plus grosse ensuite
    poser(out, jet_pression(0.25, 0.35 + 0.08 * n, 0.8), 0.0)
    poser(out, nuee(0.6, 18 + 10 * n, 0.06 + 0.01 * n, 0.5, 2.5 + 0.6 * n, 0.32, sigma=(0.2, 1.0)), 0.01)
    # l'accord qui monte avec la série
    base = n - 1
    if n == 1:
        accord([NOTES[0], NOTES[2]], 0.7, 0.2, 0.35, 0.04, out)
    elif n == 2:
        accord([NOTES[1], NOTES[3]], 0.7, 0.22, 0.38, 0.04, out, 0.03)
    elif n == 3:
        accord([NOTES[2], NOTES[4], NOTES[6]], 0.9, 0.26, 0.42, 0.04, out, 0.035)
        poser(out, coup_sourd(110, 50, 0.3, 0.07) * 0.5, 0.0)
    elif n == 4:
        poser(out, montee(0.22, 500, 3000, 0.25), 0.0)
        accord([NOTES[3], NOTES[5], NOTES[7]], 1.0, 0.3, 0.46, 0.05, out, 0.04)
        poser(out, coup_sourd(100, 42, 0.4, 0.09) * 0.75, 0.0)
        poser(out, nuee(0.7, 30, 0.12, 0.6, 3.0, 0.25, sigma=(0.3, 1.0)), 0.15)
    else:  # 5 : la grande vague
        poser(out, grosse_gerbe(1.5, 0.75, 0.8), 0.0)
        poser(out, boum_grave(1.2, 75, 32, 0.9, 0.32), 0.0)
        accord([NOTES[4], NOTES[6], NOTES[8]], 1.6, 0.5, 0.5, 0.06, out, 0.05)
        for i, f in enumerate(NOTES[4:9]):                                   # cascade de gouttes qui brillent
            poser(out, cloche(f * 2, 0.5, 0.12, 1.2, 2.0, 0.12), 0.25 + 0.07 * i)
        poser(out, pluie(1.4, 50, 0.4), 0.3)
    return mastering(reverb(out, 0.9, 0.18, 0.2 + 0.02 * n), -1.0, 1.6)


def son_kill_serie():
    """Au-delà de 5 : la « série spéciale » (même base que le 5, plus serrée, finit sur une note qui monte).
    Le jeu la rejoue 1 cran plus haut à chaque kill (6, 7, 8...), comme la série RGX."""
    d = 1.9
    out = piste(d + 0.4)
    poser(out, goutte_num(600, 1700, 0.18, 0.5), 0.0)
    poser(out, goutte_num(800, 2300, 0.18, 0.45), 0.06)
    poser(out, grosse_gerbe(1.3, 0.7, 0.7), 0.0)
    poser(out, boum_grave(1.0, 80, 36, 0.8, 0.26), 0.0)
    for i, f in enumerate([NOTES[4], NOTES[5], NOTES[6], NOTES[8]]):         # petit arpège rapide qui monte
        poser(out, cloche(f, 0.8, 0.22, 1.5, 2.0, 0.34), 0.04 + 0.06 * i)
    accord([NOTES[6], NOTES[8], NOTES[8] * 1.5], 1.4, 0.45, 0.42, 0.3, out, 0.0)
    poser(out, pluie(1.2, 40, 0.35), 0.3)
    return mastering(reverb(out, 0.9, 0.2, 0.3), -1.0, 1.6)


# ---------------- FINISHER (normal, 2,6 s) : la boule se forme, se tend, se fissure, ÉCLATE, l'eau retombe
# moments (s) = ceux de Finishers / FinisherEau : FORME 0-0.55, TENSION 0.55-1.15 (fissures 0.80, 0.95, 1.05), ÉCLAT 1.15
FIN = {"forme": 0.0, "tension": 0.55, "fissures": (0.80, 0.95, 1.05, 1.10), "eclat": 1.15, "fin": 2.6}


def son_finisher():
    d = 3.0
    out = piste(d)
    F = FIN
    poser(out, jet_pression(0.3, 0.6), 0.0)                                  # impact : l'eau jaillit
    poser(out, glouglou(0.55, 7.0, 4.0, 4, 0.7), 0.02)                      # la boule se remplit en tourbillon
    poser(out, montee(F["eclat"] - 0.1, 300, 2600, 0.75), 0.1)
    poser(out, boum_grave(F["eclat"], 40, 55, 0.25, 9.0) * np.linspace(0, 1, int(round(F["eclat"] * SR))) ** 2, 0.0)   # grondement qui monte               # la pression monte
    poser(out, sifflement_pression(F["eclat"] - F["tension"], 420, 1500, 0.12), F["tension"])
    for i, tf in enumerate(F["fissures"]):                                   # le verre craque
        poser(out, verre_craque(0.55 + 0.12 * i), tf)
    poser(out, boum_grave(1.1, 72, 33, 1.0, 0.3), F["eclat"])                # ÉCLAT : boum
    poser(out, grosse_gerbe(1.5, 1.0, 1.0), F["eclat"])                      # la gerbe d'eau
    poser(out, eclats_verre(0.7, 50, 0.45), F["eclat"] + 0.005)              # les éclats de verre
    poser(out, pluie(1.2, 70, 0.45), F["eclat"] + 0.35)                      # l'eau retombe
    accord([NOTES[2], NOTES[4], NOTES[6]], 1.4, 0.45, 0.22, F["eclat"] + 0.02, out)
    return mastering(reverb(out, 1.0, 0.2, 0.22), -1.0, 1.5)


# ---------------- FINISHER SPÉCIAL (série >= 5, 3,4 s) : GEYSER -> boule géante -> TSUNAMI
FIN_S = {"tourbillon": 0.0, "geyser": 0.45, "boule": 0.9, "fissures": (1.35, 1.5, 1.62, 1.7, 1.76), "eclat": 1.82, "fin": 3.4}


def son_finisher_special():
    d = 3.8
    out = piste(d)
    F = FIN_S
    poser(out, jet_pression(0.35, 0.7), 0.0)
    poser(out, montee(F["geyser"], 200, 1200, 0.7), 0.0)                     # le tourbillon se lève
    poser(out, clapotis(0.6, 0.5, 1.3), 0.05)
    poser(out, grosse_gerbe(1.0, 0.65, 0.6), F["geyser"])                    # le geyser jaillit
    poser(out, boum_grave(0.8, 90, 45, 0.6, 0.2), F["geyser"])
    poser(out, glouglou(0.5, 8.0, 4.5, 4, 0.5), F["boule"])                  # la boule géante se remplit
    poser(out, montee(F["eclat"] - F["boule"], 300, 4200, 0.8), F["boule"])
    poser(out, boum_grave(F["eclat"] - F["boule"], 38, 52, 0.3, 9.0) * np.linspace(0, 1, int(round((F["eclat"] - F["boule"]) * SR))) ** 2, F["boule"])
    poser(out, sifflement_pression(F["eclat"] - F["boule"], 380, 1900, 0.1), F["boule"])
    for i, tf in enumerate(F["fissures"]):
        poser(out, verre_craque(0.6 + 0.1 * i), tf)
    poser(out, boum_grave(1.6, 64, 26, 1.0, 0.42), F["eclat"])               # TSUNAMI
    poser(out, grosse_gerbe(1.9, 1.0, 1.35), F["eclat"])
    poser(out, eclats_verre(0.9, 80, 0.5), F["eclat"] + 0.005)
    poser(out, pluie(1.5, 120, 0.5), F["eclat"] + 0.4)
    accord([NOTES[4], NOTES[6], NOTES[8]], 1.8, 0.6, 0.3, F["eclat"] + 0.03, out, 0.0)
    for i, f in enumerate(NOTES[3:9]):
        poser(out, cloche(f * 2, 0.5, 0.12, 1.1, 2.0, 0.1), F["eclat"] + 0.35 + 0.08 * i)
    return mastering(reverb(out, 1.2, 0.25, 0.26), -1.0, 1.5)


SONS = {
    "WG_Tir": son_tir,
    "WG_Vide": son_vide,
    "WG_Recharge": son_recharge,
    "WG_Sortie": son_sortie,
    "WG_Inspect": son_inspect,
    "WG_Kill_1": lambda: son_kill(1),
    "WG_Kill_2": lambda: son_kill(2),
    "WG_Kill_3": lambda: son_kill(3),
    "WG_Kill_4": lambda: son_kill(4),
    "WG_Kill_5": lambda: son_kill(5),
    "WG_Kill_Serie": son_kill_serie,
    "WG_Finisher": son_finisher,
    "WG_Finisher_Special": son_finisher_special,
}


# ============================================================ fichiers
def ecrire_wav(chemin, x):
    data = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data)


def ecrire_png(chemin, img):
    h, w, _ = img.shape
    brut = b"".join(b"\x00" + img[y].astype(np.uint8).tobytes() for y in range(h))
    def bloc(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b"")
    open(chemin, "wb").write(png)


def image(x, chemin, L=1200):
    """Enveloppe (haut, avec repères tous les 0,1 s) + spectrogramme 0-12 kHz (bas)."""
    H1, H2 = 140, 220
    img = np.zeros((H1 + H2, L, 3), dtype=np.float64)
    n = len(x)
    col = np.array_split(np.abs(x), L)
    for i, c in enumerate(col):
        if len(c) == 0:
            continue
        a = int(min(1, c.max()) * (H1 / 2 - 2))
        r = int(min(1, np.sqrt(np.mean(c ** 2))) * (H1 / 2 - 2))
        img[H1 // 2 - a:H1 // 2 + a + 1, i] = (90, 140, 200)
        img[H1 // 2 - r:H1 // 2 + r + 1, i] = (200, 235, 255)
    for k in range(int(n / SR * 10) + 1):
        xk = int(k * 0.1 * SR / n * L)
        if xk < L:
            img[:H1, xk] = (255, 90, 60) if k % 10 == 0 else (90, 70, 60)
    fen = 1024
    pas = max(1, (n - fen) // L)
    w = np.hanning(fen)
    for i in range(L):
        a = i * pas
        seg = x[a:a + fen]
        if len(seg) < fen:
            seg = np.pad(seg, (0, fen - len(seg)))
        S = np.abs(np.fft.rfft(seg * w))[: int(12000 / (SR / fen))]
        db = 20 * np.log10(S + 1e-6)
        v = np.clip((db + 20) / 70, 0, 1)
        idx = np.linspace(0, len(v) - 1, H2).astype(int)
        img[H1:, i] = np.stack([v[idx][::-1] * 255, v[idx][::-1] ** 0.7 * 200, (1 - v[idx][::-1]) * 60 + v[idx][::-1] * 120], 1)
    ecrire_png(chemin, img)


def stats(x):
    crete = 20 * np.log10(np.max(np.abs(x)) + 1e-9)
    rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    # RMS des 150 premières ms (ce que l'oreille retient de l'attaque)
    r150 = 20 * np.log10(np.sqrt(np.mean(x[: int(0.15 * SR)] ** 2)) + 1e-9)
    return crete, rms, r150


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = SONS[nom]()
        ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = stats(x)
        print("%-22s %.2f s  crête %.1f dBFS  RMS %.1f dBFS  RMS(150 ms) %.1f dBFS" % (nom, len(x) / SR, c, r, r150))
