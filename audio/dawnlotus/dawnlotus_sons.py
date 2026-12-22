# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « DAWNLOTUS » (jardin de lotus à l'aube, LEGENDARY) : ses 15 sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste, aucune mélodie
connue. Outils : audio/basique_sons.py (bs) et audio/watergun_sons.py (ws), importés tels quels (jamais modifiés).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/dawnlotus/dawnlotus_sons.py [noms...] [--couches]

Sortie (ici) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme en échelle log, traits dorés =
moments du contrat) + SONS.md (durée, instants MESURÉS dans le WAV, crête, RMS, référence), réécrit à chaque lancement
à partir de tous les .wav présents (on peut donc ne refaire qu'un son). --couches : part d'énergie de chaque couche.

Direction : docs/dawnlotus/DIRECTION_ARTISTIQUE.md §2, §6, §8 ; moments : docs/dawnlotus/CONTRAT_SONS.md (tables en
MAJUSCULES ci-dessous : les changer avec les animations). Gamme : ré majeur pentatonique (ré mi fa# la si).

Les timbres, chacun un petit modèle physique :
  - CORDE de cithare : guide d'onde Karplus-Strong (retard fractionnaire de Lagrange, filtre d'amortissement dans la boucle),
    pincée au plectre un peu avant le quart de la longueur (peigne), deux brins à peine désaccordés (le second s'éteint plus lentement :
    double décroissance et battement), hauteur qui retombe juste après le pincement (tension) ou qui glisse d'en dessous,
    caisse en bois (9 modes courts), « toc » du plectre ; registre ré3-la5 (bien plus grave et boisé que les « harpes »
    du Kitsune et du Seraph) ;
  - GOUTTE dans une jarre (suikinkutsu) : impact, bulle dont la hauteur MONTE en se refermant, bulle satellite, et la
    jarre qui répond (modes inharmoniques courts + air de la cavité) : ni un bip, ni une clochette ;
  - FLÛTE de bambou : souffle (bruit accordé autour de chaque harmonique + air large), harmoniques qui s'éclaircissent quand on
    souffle fort, attaque soufflée, note prise d'en dessous, vibrato lent qui arrive après coup ;
  - BOL chantant : 5 partiels, chacun une paire qui bat lentement, mailloche feutrée ; fondamentale grave ;
  - PÉTALES : souffle soyeux 1,5-6 kHz dont la bande glisse (monte quand il s'ouvre, descend quand il se ferme), qui frémit
    irrégulièrement, + grain très fin et serré (jamais de craquement de papier) + un peu d'air médium ;
  - EAU : nuages de bulles (modèle de ws.bulle) suivant un profil, courant (bande qui ondule), gerbes avec la cavité qui se
    referme (« thoup » grave qui remonte) ;
  - ÉCLOSION : « whoomp » rond (sous-grave qui descend, attaque 5 ms, souffle dont la bande s'ouvre) ;
  - MÉCANIQUE : laque (courte et chaude), or rose, réceptacle du barillet, petites pièces d'acier : précise et soyeuse.
Rien au-dessus de ~9 kHz. Une graine par élément (reproductible).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans audio/__pycache__ (on ne touche qu'à audio/dawnlotus)
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("basique_sons", os.path.join(AUDIO, "basique_sons.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
ws = bs.ws

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps, resonance = bs.etincelle, bs.mat, bs.corps, bs.resonance
SORTIE = ICI


# ============================================================ outils
def graine(g):
    bs.graine(g)


def R():
    return ws.rng


def N(d):
    return int(round(d * SR))


def db(v):
    return 20 * np.log10(v + 1e-12)


_DEMI = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    """'D5' -> 587,3 Hz ; 'F#4' -> 370,0 Hz (la 440)."""
    k = _DEMI[nom[0]] + nom.count("#") + 12 * (int(nom[-1]) - 4)
    return 440.0 * 2 ** (k / 12)


def lisse(e, fen=0.015):
    k = max(1, N(fen))
    return np.convolve(e, np.ones(k) / k, mode="same")


def mod_lente(d, hi, lo=0.0):
    """Fluctuation au hasard (bruit gardé entre lo et hi Hz), centrée, écart-type 1."""
    m = bande(bruit(d), lo, hi, 0.35)
    m = m - np.mean(m)
    return m / (np.std(m) + 1e-12)


def rms1(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def profil(d, fn):
    return fn(np.linspace(0, 1, N(d)))


def bouts(n, deb=0.004, fin=0.03):
    """Fondus de début et de fin (s) : rien ne commence ni ne finit par un clic."""
    t = np.arange(n) / SR
    return np.clip(t / max(deb, 1e-5), 0, 1) * np.clip((n / SR - t) / fin, 0, 1)


def modes_ir(fs, decs, amps, d, battement=0.0, jumeau=0.5, fmax=7000.0):
    t = T(d)
    ir = np.zeros_like(t)
    for f, dc, a in zip(fs, decs, amps):
        if f > fmax or a <= 0:
            continue
        ir += a * np.sin(2 * np.pi * f * t + R().random() * 6.283) * np.exp(-t / dc)
        if battement:
            f2 = f * (1 + battement * R().uniform(0.5, 1.0) * R().choice([-1, 1]))
            ir += jumeau * a * np.sin(2 * np.pi * f2 * t + R().random() * 6.283) * np.exp(-t / (dc * 0.9))
    return ir


def causal_pb(x, fc):
    """Passe-bas causal à un pôle (aucun pré-écho : l'attaque reste à sa place)."""
    k = np.exp(-2 * np.pi * fc / SR)
    m = min(len(x), int(12 / max(1 - k, 1e-3)) + 8)
    return convol(x, (1 - k) * k ** np.arange(m))[:len(x)]


class Mix:
    """Une piste : on y pose les couches en gardant la trace de chacune (option --couches)."""

    def __init__(self, d):
        self.x = piste(d)
        self.couches = []

    def __call__(self, src, t0=0.0, gain=1.0):
        y = piste(len(self.x) / SR)
        poser(y, src, t0, gain)
        self.x += y
        self.couches.append((sys._getframe(1).f_lineno, t0, gain, np.max(np.abs(y)), np.sum(y ** 2),
                             np.sum(y[:N(0.15)] ** 2)))
        return self

    def rapport(self):
        e = sum(c[4] for c in self.couches) + 1e-12
        e150 = sum(c[5] for c in self.couches) + 1e-12
        crete = np.max(np.abs(self.x)) + 1e-12
        return "\n".join("    l.%4d  t=%.3f  gain %.3f  crête %6.1f dB  énergie %5.1f %%  (150 ms : %5.1f %%)"
                         % (li, t0, gn, db(pk / crete), 100 * en / e, 100 * en150 / e150)
                         for li, t0, gn, pk, en, en150 in sorted(self.couches, key=lambda c: -c[4]))


def env_bande(x, bande_):
    """Enveloppe (Hilbert) du son gardé dans la bande."""
    lo, hi = bande_ if bande_ else (None, None)
    y = bande(x, lo or 0.0, hi or SR / 2, 0.25) if (lo or hi) else x
    n = len(y)
    Nf = 1 << int(np.ceil(np.log2(n)))
    h = np.zeros(Nf)
    h[0] = 1
    h[1:Nf // 2] = 2
    h[Nf // 2] = 1
    e = np.abs(np.fft.ifft(np.fft.fft(y, Nf) * h)[:n])
    return np.convolve(e, np.ones(9) / 9, mode="same")


def decalage(y, bande_=None, avant=0.012, apres=0.020):
    """Décalage (s) à ajouter à l'instant où l'on pose y pour que son attaque MESURÉE (bs.attaque : 30 % de la montée) tombe
    pile sur cet instant (une attaque ronde ne se lit que quelques ms après le début du son)."""
    P = N(0.02)
    xp = np.concatenate([np.zeros(P), y])
    tm, _ = bs.attaque(xp, env_bande(xp, bande_), P / SR, avant, apres, True)
    return -(tm - P / SR)


def souffle_geste(g, d, f0, f1, f2, pic, corps_grave=0.2, raideur=5.0):
    """L'arme qui passe dans l'air (souffle de bs) : enveloppe recalée sur une cloche qui culmine à pic x d."""
    x = bs.souffle_geste(d, f0, f1, f2, pic, g, corps_grave)
    n = len(x)
    cible = forme_cloche(n, pic, raideur)
    for _ in range(3):
        e = lisse(env_bande(x, (150, 4000)), 0.02)
        x = x * lisse(np.clip(cible / (e / (e.max() + 1e-12) + 1e-3), 0, 4), 0.008)
    return norm(x)


# ============================================================ LA CORDE (Karplus-Strong)
CAISSE = ([112, 193, 284, 411, 583, 822, 1175, 1640, 2290],                 # caisse de paulownia : modes courts
          [0.045, 0.038, 0.030, 0.024, 0.018, 0.013, 0.009, 0.007, 0.005],
          [0.55, 0.85, 1.0, 0.9, 0.75, 0.6, 0.45, 0.3, 0.2])


def _boucle(P, amorti, dec):
    """Filtre de la boucle : amortissement (3 points) x retard fractionnaire de Lagrange (4 points) x perte par tour.
    Renvoie (retard entier M, 6 coefficients)."""
    M = int(P - 2.0)
    x = P - 1.0 - M
    l0 = -(x - 1) * (x - 2) * (x - 3) / 6
    l1 = x * (x - 2) * (x - 3) / 2
    l2 = -x * (x - 1) * (x - 3) / 2
    l3 = x * (x - 1) * (x - 2) / 6
    p = np.exp(-P / (SR * dec))
    a, c = amorti * p, (1 - 2 * amorti) * p
    return M, (a * l0, a * l1 + c * l0, a * (l2 + l0) + c * l1, a * (l3 + l1) + c * l2, a * l2 + c * l3, a * l3)


def _guide_onde(exc, f_t, dec, amorti):
    """Une corde : ce qui en sort revient après une période (retard fractionnaire), un peu affaibli (dec) et un peu
    assourdi (amorti, filtre symétrique à 3 points) : les aigus meurent avant les graves, comme sur une vraie corde."""
    n = len(exc)
    O = 1200
    y = np.zeros(n + O)
    i = 0
    f_l = f_t.tolist()
    fini = 0.0
    M, h = 0, None
    while i < n:
        f = f_l[i]
        if abs(f - fini) > 1e-5 * f:
            M, h = _boucle(SR / f, amorti, dec)
            fini = f
        L = min(96 if i > 9000 else 48, M, n - i)
        a = O + i - M
        y[O + i:O + i + L] = (exc[i:i + L] + h[0] * y[a:a + L] + h[1] * y[a - 1:a - 1 + L] + h[2] * y[a - 2:a - 2 + L]
                              + h[3] * y[a - 3:a - 3 + L] + h[4] * y[a - 4:a - 4 + L] + h[5] * y[a - 5:a - 5 + L])
        i += L
    return y[O:]


def corde(g, f, d=1.0, dec=0.55, clair=1.0, pos=0.235, glisse=0.0, t_glisse=0.06, vib=0.0, plectre=1.0, bois=1.0,
          etouffe=0.0):
    """Corde de cithare pincée au plectre. dec : extinction de la fondamentale (s) ; clair : plectre plus dur ; glisse : la
    note part « glisse » demi-tons plus bas et monte en t_glisse (le doigt pousse la corde) ; etouffe : la main se pose sur
    la corde après ce temps."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    ft = f * (1 + 0.006 * np.exp(-t / 0.022))
    if glisse:
        ft = ft * 2 ** (-glisse / 12 * np.exp(-(t / t_glisse) ** 2))
    if vib:
        ft = ft * 2 ** (vib / 1200 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.10) / 0.18, 0, 1))
    P = SR / f
    # le plectre lâche la corde : impulsion arrondie + un peu de bruit d'ongle, puis peigne (position du pincement)
    L = N(0.016)
    e = np.zeros(max(n, L))
    w = max(4, int(SR * 0.00032 / clair))
    e[:w] += 0.5 * (1 - np.cos(2 * np.pi * (np.arange(w) + 0.5) / w)) / w * 9
    e[:L] += 0.10 * plectre * bruit(L / SR)[:L] * np.exp(-np.arange(L) / SR / 0.0013)
    k = max(1, int(round(pos * P)))
    e2 = e.copy()
    e2[k:] -= 0.92 * e[:-k]
    e2 = causal_pb(causal_pb(e2[:n], 0.9 * f + 330 * clair), 6000 * clair)
    a = float(np.clip(0.070 * (P / 100) / clair, 0.004, 0.24))
    det = 2 ** (R().uniform(1.0, 2.2) / 1200)
    y = 0.72 * _guide_onde(e2, ft, dec * 0.40, a * 0.9) + 0.34 * _guide_onde(e2, ft * det, dec * 1.25, a * 1.15)
    ir = modes_ir(*CAISSE, 0.14, battement=0.004)
    y = norm(y)
    y = y + 0.26 * bois * norm(convol(y, ir)[:n])
    toc = piste(0.05)
    poser(toc, norm(bande(bruit(0.012), 1100, 5200, 0.35) * env(N(0.012), 0.00006, 0.0011)), 0, 1.0)
    poser(toc, norm(convol(bruit(0.002) * env(N(0.002), 0.00005, 0.0005), ir)[:N(0.05)]), 0.0001, 0.8 * bois)
    y = norm(y)
    poser(y, toc, 0, 0.36 * plectre)
    if etouffe:
        y *= np.exp(-np.maximum(t - etouffe, 0) / 0.030)
    return norm(y * bouts(n, 0.00012, min(0.05, d * 0.25)))


def disperser(x, retard=0.005, f1=350.0):
    """Raideur de la corde : les graves arrivent un peu après les aigus (retard à 0 Hz, moitié à f1). Même spectre, même attaque
    (les aigus ne bougent pas), mais les harmoniques ne tombent plus toutes ensemble : plus de corps pour la même crête."""
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(n + N(0.05))))
    f = np.fft.rfftfreq(Nf, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x, Nf) * np.exp(-2j * np.pi * retard * f1 * np.log1p(f / f1)), Nf)[:n]


def arpege(g, notes, pas, d, dec=0.6, montee=0.0, clair=1.0, **k):
    """Notes égrenées (pas : écart en s, ou liste d'instants) ; montee : chaque note un peu plus forte."""
    out = piste(d)
    for i, nm in enumerate(notes):
        ti = pas[i] if np.ndim(pas) else i * pas
        poser(out, corde(g + i, hz(nm), max(d - ti, 0.1), dec, clair, **k), ti,
              (1 + montee * i) * (hz(nm) / 300.0) ** -0.12)
    return out


# ============================================================ LA GOUTTE (jarre enterrée du jardin)
JARRE = ([1.51, 2.08, 2.79, 3.62, 4.70], [0.115, 0.080, 0.050, 0.032, 0.020], [1.0, 0.75, 0.45, 0.26, 0.13])


def goutte(g, f, d=0.6, montee=0.16, jarre=1.0, dec=1.0, tic=1.0, poids=0.0, satellite=0.30, retard=0.0015, hi=5200.0):
    """Une goutte tombe dans la jarre. montee : part de hauteur que la bulle gagne en se refermant (négative : elle
    retombe, « triste ») ; jarre : résonance ; dec : longueur ; poids : coup grave sous la goutte (goutte profonde)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    # l'impact à la surface
    ti = norm(bande(bruit(0.010), 700, 4800, 0.4) * env(N(0.010), 0.00006, 0.0010))
    poser(out, ti, 0, 0.42 * tic)
    # la bulle : elle naît sous l'impact, sa hauteur monte pendant qu'elle remonte vers la surface ; la jarre prolonge sa note
    tau = 0.034 * (600.0 / f) ** 0.40 * dec
    tj = 0.17 * (520.0 / f) ** 0.25 * dec
    fb = f * (1 - montee * np.exp(-t / (0.9 * tau)))
    ph = 2 * np.pi * np.cumsum(fb) / SR
    att = 1 - np.exp(-t / min(0.0006, 0.25 / f))
    q = 0.20 * jarre
    b = att * (np.sin(ph) * ((1 - q) * np.exp(-t / (1.25 * tau)) + q * np.exp(-t / tj))
               + 0.35 * q * np.sin(1.0036 * ph + 0.9) * np.exp(-t / tj) * np.clip(t / (2 * tau), 0, 1)
               + 0.20 * np.sin(2 * ph + 0.4) * np.exp(-t / (0.8 * tau)) + 0.07 * np.sin(3 * ph + 1.1) * np.exp(-t / (0.5 * tau)))
    poser(out, b, retard, 1.0)
    if satellite:
        ts = retard + R().uniform(0.55, 0.95) * tau + 0.004
        fs = f * R().uniform(1.75, 2.15)
        tt = T(min(0.12, d))
        fsb = fs * (1 + 0.22 * np.clip(tt / 0.03, 0, 1))
        sb = np.sin(2 * np.pi * np.cumsum(fsb) / SR) * np.exp(-tt / (0.55 * tau)) * (1 - np.exp(-tt / 0.0006))
        poser(out, sb, ts, satellite)
    # la jarre répond : modes inharmoniques accordés sur f + l'air de la cavité (réflexions serrées)
    r, dc, am = JARRE
    ir = modes_ir([f * q for q in r], [c * dec * (520.0 / f) ** 0.25 for c in dc], am, min(d, 1.4), battement=0.0035,
                  jumeau=0.45, fmax=hi)
    rep = norm(convol(out[:N(0.03)] * np.linspace(1, 0, len(out[:N(0.03)])), ir)[:n])
    cav = bande(bruit(min(d, 0.35)), 0.8 * f, min(4.2 * f, 4200), 0.4) * np.exp(-T(min(d, 0.35)) / (0.045 * dec))
    for dt, a in ((0.0023, 0.8), (0.0041, 0.6), (0.0067, 0.45), (0.0109, 0.3)):
        poser(cav, np.array([np.max(np.abs(cav)) * a * R().choice([-1, 1])]), dt)
    air = piste(d)
    poser(air, norm(convol(out[:N(0.02)], cav)))
    rp = piste(d)
    poser(rp, rep)
    out = norm(out) + 0.17 * jarre * rp + 0.13 * jarre * air
    if poids:
        poser(out, corps(max(1.05 * f, 105), max(0.42 * f, 46), 0.045, min(d, 0.3)), 0, poids)
    return norm(out * bouts(n, 0.0001, min(0.05, d * 0.3)))


def gouttelettes(g, d, n, notes=None, prof=None, f_lo=700.0, f_hi=2600.0, court=0.45):
    """Pluie de gouttes : la plupart sans note (bulles courtes au hasard), quelques-unes accordées (notes) ; prof(u) :
    densité au fil du temps."""
    graine(g)
    graines = R().integers(1, 10 ** 8, n)
    us = np.sort(_tirer(prof, n))
    ton = R().random(n)
    choix = R().integers(0, 1000, n)
    fr = np.exp(R().uniform(np.log(f_lo), np.log(f_hi), n))
    am = R().uniform(0.35, 1.0, n)
    out = piste(d)
    for i in range(n):
        note = notes is not None and ton[i] < 0.45
        f = hz(notes[choix[i] % len(notes)]) if note else fr[i]
        tg = us[i] * (d - 0.08)
        poser(out, goutte(int(graines[i]), f, 0.32 if note else 0.14, montee=0.20, jarre=0.8 if note else 0.35,
                          dec=0.75 if note else court, tic=0.8, satellite=0.25), tg,
              am[i] * (1.0 if note else 0.7) * (700.0 / f) ** 0.25)
    return norm(out)


def _tirer(prof, n):
    """n instants (0..1) tirés selon la densité prof(u)."""
    if prof is None:
        return R().random(n)
    u = np.linspace(0, 1, 2001)
    c = np.cumsum(np.maximum(prof(u), 0) + 1e-9)
    return np.interp(R().random(n), c / c[-1], u)


# ============================================================ LA FLÛTE DE BAMBOU
def flute(g, notes, d, att=0.05, rel=0.14, souffle=0.30, vib=16.0, clair=1.0, porte=0.035, prise=0.5, forme=None,
          vib_tard=0.22):
    """Flûte de bambou. notes = [(instant, Hz), ...] jouées liées (porte : durée du glissé entre deux notes) ; prise : la
    première note est prise d'en dessous (demi-tons) ; vib : vibrato lent (cents) qui arrive après vib_tard ; forme : courbe
    d'intensité (tableau) en plus des fondus."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    lf = np.full(n, np.log2(notes[0][1]))
    for (ta, fa) in notes[1:]:
        lf[N(ta):] = np.log2(fa)
    k = max(3, N(porte))
    w = np.hanning(k + 2)[1:-1]
    lf = np.convolve(np.concatenate([np.full(k, lf[0]), lf, np.full(k, lf[-1])]), w / w.sum(), mode="same")[k:k + n]
    lf = lf - prise / 12 * np.exp(-t / 0.035)
    lfo = np.sin(2 * np.pi * np.cumsum(4.5 * np.exp(0.08 * mod_lente(d, 1.5))) / SR)
    arrive = np.clip((t - vib_tard) / 0.25, 0, 1)
    lf = lf + (vib * lfo * arrive + 3.0 * mod_lente(d, 6.0)) / 1200
    ph = 2 * np.pi * np.cumsum(2 ** lf) / SR
    e = np.clip(t / att, 0, 1) ** 1.3 * np.clip((d - t) / rel, 0, 1) ** 1.2
    if forme is not None:
        e = e * np.asarray(forme)[:n]
    e = e * (1 + 0.10 * lfo * arrive) * np.exp(0.06 * mod_lente(d, 9.0))
    f_moy = 2 ** np.mean(lf)
    son = np.zeros(n)
    air = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.40), (3, 0.20), (4, 0.075), (5, 0.045), (6, 0.02)):
        if h * f_moy > 6500:
            break
        ah = a * clair ** (h - 1) * e ** (1 + 0.30 * (h - 1))
        son += ah * np.sin(h * ph + 0.7 * h)
        # souffle accordé : bruit étroit (± 70 Hz) autour de l'harmonique
        nc, ns = mod_lente(d, 70.0), mod_lente(d, 70.0)
        air += 0.55 * a ** 0.7 * (nc * np.cos(h * ph) + ns * np.sin(h * ph)) * e
    large = rms1(bande(bruit(d), max(900, 1.2 * f_moy), 4300, 0.45)) * e * np.exp(0.2 * mod_lente(d, 22.0, 3.0))
    x = son + souffle * (0.55 * air + 0.27 * large)
    # attaque soufflée (le jet d'air accroche le biseau) : souffle + octave qui sort un instant
    m = N(min(0.12, d))
    tt = np.arange(m) / SR
    jet = norm(bande(bruit(m / SR), 1.4 * f_moy, min(5.5 * f_moy, 5200), 0.35)) * np.exp(-tt / 0.024) * (1 - np.exp(-tt / 0.004))
    x[:m] += 0.42 * souffle / 0.3 * jet * min(1.0, 0.06 / max(att, 0.02))
    x[:m] += 0.22 * np.sin(2 * ph[:m]) * np.exp(-tt / 0.030) * np.clip(tt / 0.006, 0, 1)
    return norm(x * bouts(n, 0.002, min(0.04, rel)))


# ============================================================ LE BOL CHANTANT
def bol(g, f0, d=1.6, dec=1.0, att=0.010, mailloche=0.30, clair=1.0, bat=1.0):
    """Bol chantant : 5 partiels, chacun une paire de fréquences voisines (l'ovale du bol) qui bat lentement ; frappé à la
    mailloche feutrée (attaque douce) ; le 2e partiel chante la quinte."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for r, dc, a, b in zip((1.0, 2.985, 5.04, 7.92, 10.9), (1.0, 0.62, 0.34, 0.17, 0.10), (1.0, 0.50, 0.24, 0.09, 0.035),
                           (1.1, 1.9, 3.1, 4.3, 5.5)):
        f = f0 * r
        if f > 5500:
            continue
        p = R().random() * 6.283
        a = a * clair ** (0 if r == 1 else 1)
        ea = 1 - np.exp(-t / (att / (1 + 0.25 * r)))
        x += a * ea * np.exp(-t / (dc * dec)) * (np.sin(2 * np.pi * f * t + p)
                                                + 0.75 * np.sin(2 * np.pi * (f + b * bat) * t + p))
    x = norm(x)
    poser(x, mat(110, 850, 0.010, 0.08, 0.0025), 0, mailloche)
    return norm(x * bouts(n, 0.001, min(0.15, d * 0.3)))


# ============================================================ LES PÉTALES
def impulsions(lam, puiss=1.0):
    """Flux de micro-impulsions (Poisson : densité lam par seconde, un tableau)."""
    n = len(lam)
    out = np.zeros(n)
    tot = float(np.sum(lam))
    k = int(R().poisson(tot / SR)) if tot > 0 else 0
    if k:
        idx = R().choice(n, k, p=lam / tot)
        np.add.at(out, idx, R().exponential(1.0, k) ** puiss * R().choice([-1.0, 1.0], k))
    return out


def soie(g, d, prof, f_a=1900.0, f_b=3400.0, largeur=0.45, fremit=0.55, grain=0.45, air=0.20):
    """Matière « pétale » qui frotte : souffle dont la bande (centrée f_a -> f_b, ± largeur octave) glisse, qui frémit
    irrégulièrement (deux bandes décorrélées, 7-30 Hz), grain très serré et peu contrasté (soyeux), un peu d'air médium.
    prof : enveloppe (tableau)."""
    graine(g)
    n = N(d)
    p = np.asarray(prof, float)[:n]
    if np.ndim(f_a) == 0:
        def fc(tt):
            return f_a * (f_b / f_a) ** min(max(tt / d, 0.0), 1.0)
    else:
        fa_t = np.asarray(f_a, float)

        def fc(tt):
            return fa_t[min(max(int(tt * SR), 0), len(fa_t) - 1)]
    kl = 2 ** largeur
    s1 = filtre_mobile(bruit(d), lambda tt: fc(tt) / kl, lambda tt: fc(tt), 0.28)
    s2 = filtre_mobile(bruit(d), lambda tt: fc(tt), lambda tt: min(fc(tt) * kl, 6200.0), 0.28)
    x = rms1(s1) * np.exp(fremit * mod_lente(d, 24.0, 5.0)) + 0.72 * rms1(s2) * np.exp(1.2 * fremit * mod_lente(d, 34.0, 9.0))
    gr = impulsions(3200.0 * np.ones(n), 0.55)
    gr = filtre_mobile(gr, lambda tt: fc(tt) * 0.8, lambda tt: min(fc(tt) * 1.7, 6200.0), 0.25)
    x = x + grain * rms1(gr) * np.exp(fremit * mod_lente(d, 45.0, 12.0))
    x = x + air * rms1(bande(bruit(d), 320, 1250, 0.4)) * np.exp(0.3 * mod_lente(d, 14.0, 3.0))
    return norm(x * p)


def petale(g, d=0.20, ouvre=True, att=0.004, dec=0.050, f=2300.0, **k):
    """Un pétale qui s'ouvre (la bande monte) ou se replie (elle descend) : départ net mais soyeux."""
    n = N(d)
    t = np.arange(n) / SR
    p = (1 - np.exp(-t / att)) * np.exp(-np.maximum(t - 2 * att, 0) / dec) * np.clip((d - t) / 0.03, 0, 1)
    fin = min(d, 3.0 * dec + 2 * att)
    u = np.clip(t / fin, 0, 1) ** 0.8
    fa, fz = (0.78 * f, 1.75 * f) if ouvre else (1.60 * f, 0.72 * f)
    return soie(g, d, p, fa * (fz / fa) ** u, None, **k)


def froissement(g, d, n, prof=None, grands=False, ouvre=True, amp_prof=None):
    """Beaucoup de pétales qui frottent : n pétales de tailles diverses tirés selon prof(u), + leur matière commune."""
    graine(g)
    us = np.sort(_tirer(prof, n))
    gg = R().integers(1, 10 ** 8, n)
    f = R().uniform(1500, 2600, n) if grands else R().uniform(2000, 3300, n)
    dc = R().uniform(0.05, 0.11, n) if grands else R().uniform(0.03, 0.065, n)
    a = R().uniform(0.45, 1.0, n)
    out = piste(d)
    for i in range(n):
        dp = min(4.5 * dc[i], 0.42)
        tp = us[i] * max(d - dp, 0.01)
        ap = 1.0 if amp_prof is None else float(np.interp(us[i], np.linspace(0, 1, 101), amp_prof(np.linspace(0, 1, 101))))
        poser(out, petale(int(gg[i]), dp, ouvre, 0.010 if grands else 0.005, dc[i], f[i], air=0.40 if grands else 0.18), tp,
              a[i] * ap)
    return norm(out * bouts(N(d), 0.002, 0.03))


def fwip(g, d=0.26):
    """« Fwip » : les pétales sont PROJETÉS par le tir. Attaque immédiate (0,1 ms), la bande file 5 -> 2 kHz en 40 ms, puis
    trois battements de pétales qui s'éloignent."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = filtre_mobile(bruit(d), lambda tt: 1500 + 900 * np.exp(-max(tt, 0) / 0.03),
                      lambda tt: 2900 + 3300 * np.exp(-max(tt, 0) / 0.045), 0.28, 512, 128)
    x = rms1(x) * (1 - np.exp(-t / 0.00025)) * (np.exp(-t / 0.013) + 0.42 * np.exp(-t / 0.055))
    x = norm(x)
    for i, (tb, a) in enumerate(((0.046, 0.30), (0.092, 0.20), (0.146, 0.12))):
        poser(x, petale(g + 1 + i, 0.10, False, 0.005, 0.020, 2900 - 250 * i), tb, a)
    graine(g + 9)
    poser(x, norm(bande(bruit(0.02), 500, 5200, 0.4) * env(N(0.02), 0.00005, 0.0016)), 0, 0.75)      # le claquement de l'air
    return norm(x * bouts(n, 0.0001, 0.04))


# ============================================================ L'EAU
def bulles(g, d, n, prof=None, r_min=1.0, r_max=6.0, alpha=1.8, sigma=(0.1, 0.7), amp_prof=None):
    """Nuage de bulles (ws.bulle) dont la densité suit prof(u)."""
    graine(g)
    out = piste(d)
    us = np.sort(_tirer(prof, n))
    for u in us:
        r = ws.rayon_loi(r_min, r_max, alpha)
        a = (r / r_max) ** 0.45 * R().uniform(0.45, 1.2) * (1.0 if amp_prof is None else amp_prof(u))
        poser(out, ws.bulle(r, a, R().uniform(*sigma)), u * (d - 0.03))
    return norm(out * bouts(N(d), 0.001, 0.02))


def courant(g, d, prof, f_a=260.0, f_b=520.0, tours=0.0, phase=0.0, clair=0.5):
    """L'eau qui glisse : bande basse-médium (f_a -> f_b) qui ondule ; tours > 0 : le remous tourne (le son passe d'avant en
    arrière, tours par seconde, tableau accepté) ; clair : ruissellement 900-3200 Hz par-dessus."""
    graine(g)
    n = N(d)
    p = np.asarray(prof, float)[:n]
    tr = np.cumsum(np.full(n, float(tours)) if np.ndim(tours) == 0 else np.asarray(tours, float)[:n]) / SR
    c = 0.5 - 0.5 * np.cos(2 * np.pi * (tr + phase)) if np.any(tr) else np.full(n, 0.6)
    onde = 0.10 * mod_lente(d, 5.0)

    def fc(tt):
        i = min(max(int(tt * SR), 0), n - 1)
        return f_a * (f_b / f_a) ** (i / n) * 2 ** (0.75 * c[i] + onde[i])
    x = filtre_mobile(bruit(d), lambda tt: fc(tt) / 1.9, lambda tt: fc(tt) * 1.8, 0.30)
    y = filtre_mobile(bruit(d), lambda tt: fc(tt) * 2.6, lambda tt: fc(tt) * 6.0, 0.35)
    m = 0.35 + 0.65 * c
    x = rms1(x) * np.exp(0.22 * mod_lente(d, 9.0, 1.0)) + clair * rms1(y) * np.exp(0.45 * mod_lente(d, 26.0, 6.0)) * m
    return norm(x * p * m)


def remous(g, d, prof, n_bulles=30, r_min=1.6, r_max=7.5, f_a=240.0, f_b=520.0, tours=0.0, phase=0.0, clair=0.35, bul=1.15):
    """Remous : l'eau qui glisse + ses bulles, sur le même profil (tableau)."""
    p = np.asarray(prof, float)[:N(d)]
    u = np.linspace(0, 1, len(p))

    def pf(v):
        return np.interp(v, u, p)
    return norm(courant(g, d, p, f_a, f_b, tours, phase, clair)
                + bul * bulles(g + 1, d, n_bulles, pf, r_min, r_max, 1.6, (0.1, 0.6), pf))


def gerbe(g, d=0.7, taille=1.0, clair=1.0, thoup=1.0, retombe=1.0):
    """Éclaboussure : claque de l'eau, couronne claire, cavité qui se referme (« thoup » : 120 -> 235 Hz, 35 ms après), nuage de
    bulles, gouttes qui retombent."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = piste(d)
    poser(out, norm(bande(bruit(d), 260, 3600, 0.4) * env(n, 0.0004, 0.030 * taille)), 0, 0.85)
    poser(out, mat(300, 4200, 0.0045, 0.05, 0.0002), 0, 0.95)
    cour = filtre_mobile(bruit(d), lambda tt: 1300.0, lambda tt: 6200 * (2600 / 6200) ** min(max(tt, 0) / (0.35 * taille), 1.0), 0.35)
    poser(out, norm(cour * env(n, 0.005, 0.110 * taille) * np.exp(0.45 * mod_lente(d, 34.0, 7.0))), 0.001, 0.66 * clair)
    tt = T(0.16)
    fth = (118 + 125 * np.clip(tt / 0.09, 0, 1) ** 1.3) / taille ** 0.5
    th = np.sin(2 * np.pi * np.cumsum(fth) / SR) * np.sin(np.pi * np.clip(tt / 0.16, 0, 1)) ** 0.7
    poser(out, th, 0.028 * taille, 0.34 * thoup)
    poser(out, corps(165, 72, 0.030, 0.2), 0, 0.50 * thoup)
    poser(out, bulles(g + 1, d, int(110 * taille), lambda u: np.exp(-u * d / (0.13 * taille)), 0.8, 6.0 * taille, 2.0, (0.1, 0.5),
                      lambda u: np.exp(-u * d / (0.20 * taille))), 0.003, 0.80)
    if retombe:
        poser(out, bulles(g + 2, d, int(60 * taille), lambda u: np.exp(-((u * d - 0.24 * taille) / (0.15 * taille)) ** 2), 0.6, 2.6, 2.2,
                          (0.1, 0.5)), 0, 0.34 * retombe)
    return norm(out * bouts(n, 0.0001, min(0.06, d * 0.3)))


def onde(g, f, d=0.55):
    """Une onde qui court sur l'étang : petite goutte ronde, sa jarre lointaine, un clapot qui s'éloigne."""
    n = N(d)
    out = goutte(g, f, d, montee=0.10, jarre=1.3, dec=1.15, tic=0.55, satellite=0.15)
    c = courant(g + 1, d, profil(d, lambda u: np.clip(u / 0.05, 0, 1) * np.exp(-u / 0.25)), 420, 240, clair=0.35)
    return norm(out + 0.35 * c * bouts(n, 0.002, 0.05))


# ============================================================ L'ÉCLOSION
def whoomp(g, d=0.9, f0=98.0, f1=44.0, dec=0.20, ouvre=0.07, haut=1500.0, att=0.005, souffle=0.75, queue=0.16):
    """« Whoomp » rond : le sous-grave plonge (f0 -> f1) avec son octave (petits haut-parleurs), l'air poussé, et un souffle dont
    la bande s'OUVRE en « ouvre » s puis se referme. Attaque ronde (att) : une fleur géante, pas une explosion."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.060)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) * np.exp(-t / dec) + 0.42 * np.sin(2 * ph + 0.3) * np.exp(-t / (0.55 * dec))
         + 0.16 * np.sin(3 * ph + 0.8) * np.exp(-t / (0.35 * dec))) * (1 - np.exp(-t / att)) ** 1.2

    def hau(tt):
        if tt < ouvre:
            return 220 * (haut / 220) ** max(tt / ouvre, 0.0)
        return haut * (420 / haut) ** min((tt - ouvre) / (0.55 * d), 1.0)
    a = filtre_mobile(bruit(d), lambda tt: 70.0, hau, 0.35)
    e = np.clip(t / (0.6 * ouvre), 0, 1) ** 0.6 * np.exp(-np.maximum(t - ouvre, 0) / queue)
    a = norm(a * e * np.exp(0.15 * mod_lente(d, 8.0, 1.0)))
    return norm((norm(s) + souffle * a) * bouts(n, 0.0005, 0.06))


def depart(g):
    """Le premier instant d'une éclosion : claque d'eau ronde + pétales projetés + plectre (le moment se lit au millième)."""
    graine(g)
    out = piste(0.30)
    poser(out, mat(180, 2600, 0.007, 0.06, 0.0002), 0, 0.9)
    poser(out, goutte(g + 1, hz("D4"), 0.28, montee=0.28, dec=0.8, tic=1.5, retard=0.0), 0, 0.8)
    poser(out, fwip(g + 2, 0.22), 0, 0.7)
    return norm(out)


def toum(g, f0=118.0, f1=54.0, dec=0.055, d=0.35):
    """« Toum » mat : le bouton géant se ferme (coup sourd, étouffé, sans résonance)."""
    graine(g)
    out = piste(d)
    poser(out, corps(f0, f1, dec, d), 0, 1.0)
    poser(out, corps(2.1 * f0, 2.1 * f1, 0.45 * dec, d), 0, 0.45)
    poser(out, mat(90, 620, 0.016, 0.12, 0.0008), 0, 0.75)
    return norm(out)


def vent(g, d, prof, f_a=420.0, f_b=1500.0):
    """Souffle de vent léger : bande 1,3 octave qui ondule doucement."""
    graine(g)
    n = N(d)
    o1, o2 = 0.35 * mod_lente(d, 1.6), 0.25 * mod_lente(d, 2.4)

    def i(tt):
        return min(max(int(tt * SR), 0), n - 1)
    v = filtre_mobile(bruit(d), lambda tt: f_a * 2 ** o1[i(tt)], lambda tt: f_b * 2 ** o2[i(tt)], 0.35)
    return norm(rms1(v) * np.exp(0.25 * mod_lente(d, 5.0, 0.8)) * np.asarray(prof, float)[:n])


# ============================================================ LA LIBELLULE
def ailes(g, d, prof, f_a=41.0, f_b=44.0, proche=None, doux=1.0):
    """Quatre ailes minuscules : battement (f_a -> f_b par seconde, irrégulier) qui module un froissement très fin, les deux
    paires un peu décalées + le petit ronron harmonique du battement (130-900 Hz). proche (0..1) : plus elle est près, plus
    c'est clair."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    p = np.asarray(prof, float)[:n]
    q = np.ones(n) if proche is None else np.asarray(proche, float)[:n]
    fb = f_a * (f_b / f_a) ** (t / d) * np.exp(0.030 * mod_lente(d, 7.0))
    ph = np.cumsum(fb) / SR
    b1 = np.exp(-((ph % 1.0) - 0.30) ** 2 / (2 * 0.095 ** 2))
    b2 = np.exp(-(((ph + 0.46) % 1.0) - 0.30) ** 2 / (2 * 0.11 ** 2))
    batt = b1 + 0.62 * b2
    fro = rms1(bande(bruit(d), 1300, 3000, 0.35)) + 0.75 * q * rms1(bande(bruit(d), 2600, 5600, 0.35))
    ron = np.zeros(n)
    for h in range(3, 21):
        fh = h * np.mean(fb)
        ron += np.exp(-((np.log2(fh / 540.0)) / 0.62) ** 2) * np.sin(2 * np.pi * h * ph + R().random() * 6.283)
    x = 0.62 * fro * batt / (np.sqrt(np.mean(batt ** 2)) + 1e-9) + 0.55 * doux * rms1(ron)
    return norm(x * p)


# ============================================================ LA MÉCANIQUE (laque prune, or rose, réceptacle)
LAQUE = ([472, 748, 1103, 1594, 2236, 3015], [0.030, 0.026, 0.021, 0.015, 0.011, 0.008], [0.80, 1.0, 0.82, 0.55, 0.36, 0.20])
OR_ROSE = ([1131, 1716, 2473, 3396, 4487], [0.052, 0.042, 0.032, 0.022, 0.014], [0.80, 1.0, 0.72, 0.45, 0.24])
RECEPT = ([937, 1496, 2221, 3087, 4216], [0.036, 0.029, 0.022, 0.016, 0.011], [0.85, 1.0, 0.78, 0.50, 0.28])
ACIER = ([2517, 3566, 4731, 5862], [0.0092, 0.0070, 0.0052, 0.0038], [1.0, 0.84, 0.58, 0.36])
PETIT = ([3050, 4210, 5380], [0.0052, 0.0040, 0.0030], [1.0, 0.74, 0.46])


def chien_abattu(g):
    """Le chien s'abat, le barillet indexe 3 ms après : sec et précis, la laque amortit (soyeux), l'or rose chante à peine."""
    graine(g)
    d = 0.18
    out = piste(d)
    poser(out, etincelle(1400, 8800, 0.00045), 0, 0.95)
    poser(out, resonance(ACIER, 0.07, excit=0.0003), 0.0003, 0.70)
    poser(out, resonance(LAQUE, d, 0.9, -0.1), 0.0004, 0.55)
    poser(out, resonance(OR_ROSE, d, 0.6, -0.1), 0.0006, 0.16)
    poser(out, mat(220, 1700, 0.006), 0, 0.60)
    poser(out, corps(225, 98, 0.020, 0.14), 0, 0.55)
    poser(out, etincelle(2400, 8500, 0.0003), 0.003, 0.35)
    poser(out, resonance(RECEPT, 0.09, 0.6), 0.0032, 0.28)
    poser(out, petale(g + 1, 0.06, False, 0.002, 0.012, 2600), 0.004, 0.06)
    return norm(out)


def chien_vide(g):
    """Le chien tombe sur une alvéole vide : clic sec et creux."""
    graine(g)
    d = 0.2
    out = piste(d)
    poser(out, etincelle(1600, 9000, 0.0004), 0, 0.95)
    poser(out, resonance(ACIER, 0.07, 0.9, hauteur=1.04), 0.0003, 0.70)
    poser(out, resonance(([618, 952, 1384], [0.018, 0.013, 0.009], [1.0, 0.7, 0.45]), 0.1, battement=0.002), 0.0004, 0.40)
    poser(out, resonance(LAQUE, d, 0.5), 0.0005, 0.22)
    poser(out, mat(450, 2400, 0.004), 0, 0.35)
    return norm(out)


def index(g, hauteur=1.0):
    """Petit « tk » de pièce (loquet, arrêtoir)."""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, etincelle(2100 * hauteur, 8800, 0.00035), 0, 0.8)
    poser(out, resonance(PETIT, 0.06, 1.1, hauteur=hauteur), 0.0003, 0.6)
    poser(out, resonance(OR_ROSE, d, 0.5, hauteur=hauteur), 0.0005, 0.25)
    poser(out, corps(360 * hauteur, 180 * hauteur, 0.006, 0.04), 0, 0.22)
    return norm(out)


CHIEN_C2 = 0.018      # dans chien_arme, le clic principal arrive 18 ms après le début


def chien_arme(g):
    """Armement au pouce : petit cran, puis le CLIC (à CHIEN_C2)."""
    graine(g)
    d = 0.2
    out = piste(d)
    poser(out, etincelle(2200, 8800, 0.0004), 0, 0.26)
    poser(out, resonance(PETIT, 0.05, 1.0, hauteur=0.92), 0.0003, 0.24)
    c = CHIEN_C2
    poser(out, etincelle(1500, 9000, 0.0005), c, 0.90)
    poser(out, resonance(ACIER, 0.08, 1.05, hauteur=0.96), c + 0.0003, 0.70)
    poser(out, resonance(LAQUE, d - c, 0.8, -0.1), c + 0.0005, 0.35)
    poser(out, resonance(OR_ROSE, d - c, 0.5), c + 0.0006, 0.12)
    poser(out, mat(300, 1900, 0.0055), c, 0.42)
    poser(out, corps(235, 112, 0.014, 0.1), c, 0.40)
    return norm(out)


def bascule(g, d=0.10):
    """Le barillet bascule : glissé huilé, très doux, puis il bute."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, 0.45, 2.5)
    x = convol(impulsions(1500 * p, 0.8), modes_ir(*RECEPT, 0.03))[:n]
    return norm(norm(x) * p + 0.6 * norm(bande(bruit(d), 1700, 5200, 0.3) * p))


def fermeture(g):
    """Le barillet se referme : CLAC plein (grue contre laque, réceptacle et or rose qui sonnent, verrou à 4 ms)."""
    graine(g)
    d = 0.40
    out = piste(d)
    poser(out, etincelle(1000, 9000, 0.0008), 0, 1.0)
    poser(out, resonance(RECEPT, 0.3, 1.1, 0.1), 0.0005, 0.70)
    poser(out, resonance(LAQUE, d, 1.2, 0.0), 0.0007, 0.62)
    poser(out, resonance(OR_ROSE, d, 0.9, 0.0), 0.0008, 0.25)
    poser(out, mat(190, 1900, 0.008), 0, 0.65)
    poser(out, corps(215, 96, 0.030, 0.2), 0, 0.65)
    poser(out, etincelle(2400, 8800, 0.0004), 0.004, 0.55)
    poser(out, resonance(ACIER, 0.08, 1.2, hauteur=1.04, excit=0.0003), 0.0042, 0.70)
    return norm(out)


def paume(g, doux=1.0):
    """L'arme se cale dans la main : clac doux et plein (paume + crosse laquée), l'or rose tinte à peine."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, mat(260, 3000, 0.0045, 0.05, 0.0003), 0, 1.0)
    poser(out, mat(90, 820, 0.017, 0.12, 0.0010), 0, 0.90)
    poser(out, corps(158, 74, 0.026, 0.16), 0, 0.70)
    poser(out, resonance(LAQUE, 0.15, 1.0, -0.1), 0.0006, 0.42)
    poser(out, etincelle(1500, 7500, 0.0004), 0, 0.30 / doux)
    poser(out, resonance(OR_ROSE, 0.15, 0.5, -0.2), 0.005, 0.10)
    return norm(out)


def tup(g):
    """Le bouton de la bouche se referme : petit « tup » doux (chair de pétale + laque)."""
    graine(g)
    d = 0.075
    out = piste(d)
    poser(out, mat(320, 2200, 0.0045, 0.05, 0.0004), 0, 0.90)
    poser(out, corps(330, 175, 0.013, 0.06), 0, 0.85)
    poser(out, resonance(LAQUE, 0.07, 0.5), 0.0004, 0.35)
    poser(out, petale(g + 1, 0.07, False, 0.002, 0.014, 2300), 0, 0.22)
    return norm(out)


def alveole(g, hauteur=1.0):
    """La graine touche le fond de son alvéole : clic net, petit et plein."""
    graine(g)
    d = 0.09
    out = piste(d)
    poser(out, etincelle(1800, 8500, 0.0004), 0, 0.75)
    poser(out, mat(380, 2800, 0.0035), 0, 0.60)
    poser(out, resonance(RECEPT, 0.08, 0.45, hauteur=1.15 * hauteur), 0.0002, 0.55)
    poser(out, corps(310 * hauteur, 160 * hauteur, 0.008, 0.05), 0, 0.32)
    return norm(out)


def etoffe(g, d=0.45, pic=0.4):
    """On lève l'arme : étoffe (manche) + un peu d'air."""
    n = N(d)
    x = soie(g, d, forme_cloche(n, pic, 3.0), 1300, 1700, 0.8, fremit=0.35, grain=0.25, air=0.9)
    return norm(x + 0.6 * souffle_geste(g + 1, d, 300, 900, 480, pic))


# ============================================================ LES SONS
# ---------------- TIR : couche sous la détonation
TIR = {"coup": 0.000, "tup": 0.120}


def tir_couche():
    """« Fwip » de pétales projetés + goutte grave percutante + corde pincée très courte (la) ; queue d'eau légère."""
    d = 0.90
    out = Mix(d)
    out(fwip(4101, 0.26), TIR["coup"], 1.00)
    out(goutte(4102, 208.0, 0.45, montee=0.36, jarre=0.8, dec=0.85, tic=1.3, poids=0.45, satellite=0.35, retard=0.0), TIR["coup"], 0.74)
    out(corde(4103, hz("A4"), 0.42, dec=0.42, clair=1.45, plectre=1.6, etouffe=0.13), TIR["coup"], 0.92)
    out(corde(4104, hz("A3"), 0.42, dec=0.40, clair=1.35, etouffe=0.11), 0.0004, 0.48)
    out(bulles(4105, 0.80, 40, lambda u: np.exp(-u / 0.28), 0.8, 4.0, 1.9, (0.2, 0.9), lambda u: np.exp(-u / 0.55)), 0.035, 0.42)
    out(gouttelettes(4106, 0.70, 9, None, lambda u: np.exp(-u / 0.5), 650, 1900), 0.13, 0.17)
    return out


# ---------------- TIR : mécanique
def tir_meca():
    d = 0.20
    out = Mix(d)
    out(chien_abattu(4201), TIR["coup"], 1.0)
    out(tup(4202), TIR["tup"], 0.42)
    return out


# ---------------- TIR À VIDE
VIDE = {"clic": 0.000, "goutte": 0.060}


def vide():
    d = 0.35
    out = Mix(d)
    out(chien_vide(4301), VIDE["clic"], 1.0)
    gt = bande(goutte(4302, hz("A3") * 1.02, 0.28, montee=-0.16, jarre=0.45, dec=0.85, tic=0.45, satellite=0.0, hi=1500), 0, 1300, 0.4)
    out(norm(gt), VIDE["goutte"], 0.46)
    return out


# ---------------- SORTIE (0,85 s)
SORTIE_T = {"eau": (0.00, 0.28), "froisse": 0.34, "cale": 0.40, "lotus": (0.46, 0.54, 0.62), "chien": 0.50, "goutte": 0.72}
SORTIE_NOTES = ("A4", "D5", "F#5")


def sortie():
    d = 0.85
    out = Mix(d)
    S = SORTIE_T
    a, b = S["eau"]
    L = b - a + 0.08
    pr = profil(L, lambda u: np.clip(u / 0.05, 0, 1) * (0.22 + 0.78 * np.clip(u / 0.74, 0, 1) ** 1.4) * np.clip((1 - u) / 0.24, 0, 1) ** 1.2)
    out(remous(4401, L, pr, 46, 1.2, 6.5, 230, 620, clair=0.35), a, 0.50)                       # l'arme sort de l'eau
    out(bulles(4403, 0.34, 12, lambda u: np.exp(-u / 0.4), 0.8, 2.2, 2.0, (0.1, 0.5)), 0.42, 0.10)   # elle ruisselle
    out(petale(4404, 0.12, False, 0.002, 0.026, 2400, air=0.5), S["froisse"], 0.40)            # froissement
    out(paume(4405), S["cale"], 0.88)                                                          # calée en main
    for i, (t, nm) in enumerate(zip(S["lotus"], SORTIE_NOTES)):                                # le lotus s'ouvre
        out(corde(4410 + i, hz(nm), d - t, dec=0.50, clair=1.15, plectre=1.2, glisse=0.35 if i == 2 else 0.0, t_glisse=0.03), t, 0.42 + 0.06 * i)
        out(petale(4415 + i, 0.17, True, 0.004, 0.040, 2100 + 300 * i), t, 0.17 + 0.02 * i)
    out(chien_arme(4420), S["chien"] - CHIEN_C2, 0.52)                                         # chien armé
    out(goutte(4421, hz("A5"), 0.13, montee=0.22, dec=0.55, tic=0.6), S["goutte"], 0.20)       # queue de goutte
    return out


# ---------------- RECHARGE (2,00 s)
RECH = {"loquet": 0.10, "glisse": (0.105, 0.20), "envol": (0.36, 0.70), "graines": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30),
        "ferme": 1.36, "lotus": (1.50, 1.61, 1.72), "chien": 1.80, "pret": 1.88}
GRAINES = ("A4", "B4", "D5", "E5", "F#5", "A5")          # les 6 graines montent dans la gamme


def recharge():
    d = 2.00
    out = Mix(d)
    Q = RECH
    out(souffle_geste(4501, 0.16, 360, 1200, 650, 0.35), 0.0, 0.10)
    out(index(4502, 0.88), Q["loquet"], 0.46)                                                   # loquet
    a, b = Q["glisse"]
    out(bascule(4503, b - a), a, 0.11)                                                           # le barillet bascule
    out(paume(4504), b + 0.004, 0.16)                                                            # ... et bute, sourd
    a, b = Q["envol"]
    L = b - a + 0.04
    out(index(4505, 0.75), a, 0.24)                                                              # la tige
    pv = profil(L, lambda u: np.clip(u / 0.015, 0, 1) * (0.55 + 0.45 * np.sin(np.pi * np.clip(u / 0.55, 0, 1))) * (1 - u) ** 0.8)
    out(vent(4506, L, pv, 380, 1500), a, 0.16)                                                   # souffle
    for i, dt in enumerate((0.0, 0.040, 0.085, 0.135, 0.190, 0.250)):                            # 6 graines -> 6 pétales
        out(petale(4560 + i, 0.15, True, 0.003, 0.034 - 0.002 * i, 2000 + 210 * i), a + dt, 0.42 * (1 - 0.10 * i))
    for i, (t, nm) in enumerate(zip(Q["graines"], GRAINES)):                                     # 6 graines
        out(alveole(4510 + i, 1.0 + 0.03 * i), t, 0.62)
        out(goutte(4520 + i, hz(nm), 0.34, montee=0.17, dec=0.80, jarre=1.0, tic=0.7, retard=0.0008), t, 0.38 + 0.02 * i)
    out(fermeture(4530), Q["ferme"], 1.30)                                                        # CLAC plein
    out(bol(4531, hz("D4"), 0.62, dec=0.28, att=0.006, mailloche=0.0), Q["ferme"] + 0.004, 0.13) # bol très léger
    ts = Q["lotus"]
    out(petale(4540, 0.16, False, 0.005, 0.040, 2300, air=0.4), ts[0], 0.26)                    # se referme
    out(petale(4541, 0.14, False, 0.005, 0.032, 2000, air=0.4), ts[0] + 0.045, 0.20)
    out(petale(4542, 0.18, True, 0.005, 0.045, 2200), ts[1], 0.26)                              # se rouvre
    out(petale(4543, 0.17, True, 0.005, 0.040, 2600), ts[1] + 0.05, 0.22)
    out(chien_arme(4550), Q["chien"] - CHIEN_C2, 0.50)                                           # chien armé
    out(goutte(4551, hz("D5"), 0.12, montee=0.20, dec=0.55, tic=0.6), Q["pret"], 0.30)          # « prêt »
    return out


# ---------------- INSPECTION (4,20 s)
INSP = {"leve": (0.00, 0.45), "petales": (0.50, 0.62, 0.74, 0.86, 0.98, 1.10), "goutte1": 1.20, "goutte2": 1.75,
        "tourne": (2.15, 2.45), "bouche": 2.60, "souffle": (2.75, 3.20), "replie": (3.45, 3.70), "cale": 3.85}
# la petite musique : (instant, note, force, glissé)
INSP_NOTES = ((0.04, "D4", 0.55, 0.0), (0.27, "A4", 0.42, 0.0), (1.20, "D3", 0.66, 0.0), (1.48, "F#4", 0.55, 0.5),
              (1.75, "E4", 0.50, 0.0), (2.05, "B3", 0.55, 0.0), (2.38, "D4", 0.55, 0.0), (2.80, "A4", 0.52, 0.5),
              (3.18, "F#4", 0.50, 0.0), (3.85, "D4", 0.60, 0.0))
INSP_PETALES = ("A4", "B4", "D5", "E5", "F#5", "A5")


def inspect():
    d = 4.20
    out = Mix(d)
    I = INSP
    a, b = I["leve"]
    out(etoffe(4701, b - a, 0.42), a, 0.22)                                                      # on lève l'arme
    for i, (t, nm, a_, gl) in enumerate(INSP_NOTES):                                             # la cithare
        out(corde(4710 + i, hz(nm), min(1.7, d - t), dec=0.95, clair=0.95, glisse=gl, t_glisse=0.075, vib=9.0, plectre=0.9),
            t, a_)
    for i, (t, nm) in enumerate(zip(I["petales"], INSP_PETALES)):                                # le lotus s'ouvre
        out(petale(4730 + i, 0.20, True, 0.003, 0.042, 1950 + 170 * i), t, 0.30)
        out(goutte(4740 + i, hz(nm), 0.40, montee=0.12, dec=0.95, jarre=1.2, tic=0.9, satellite=0.18), t, 0.32 + 0.012 * i)
    t = I["goutte1"]
    out(goutte(4750, hz("D4"), 0.9, montee=0.20, dec=1.25, jarre=1.1, tic=0.9, poids=0.55), t, 0.72)      # grosse goutte
    out(bol(4751, hz("D3"), 2.6, dec=1.05, att=0.012), t, 0.42)                                 # l'onde (bol)
    out(courant(4752, 0.8, profil(0.8, lambda u: np.clip(u / 0.08, 0, 1) * np.exp(-u / 0.3)), 420, 230, clair=0.3), t + 0.03, 0.09)
    out(goutte(4753, hz("A4"), 0.6, montee=0.18, dec=0.95, tic=0.7), I["goutte2"], 0.40)        # deuxième goutte
    a, b = I["tourne"]
    out(souffle_geste(4754, b - a, 300, 1050, 560, 0.5), a, 0.20)                               # on tourne l'arme
    out(petale(4755, 0.16, True, 0.002, 0.035, 2300), I["bouche"], 0.34)                        # la bouche s'ouvre
    out(tup(4756), I["bouche"], 0.24)
    # la flûte entre à 2,2 : la4 - si4 - ré5, retombe sur la4, fa#4
    fl = flute(4760, ((0.0, hz("A4")), (0.36, hz("B4")), (0.62, hz("D5")), (1.10, hz("A4")), (1.42, hz("F#4"))), 1.95, att=0.10,
               rel=0.45, souffle=0.34, vib=18.0, prise=0.6,
               forme=profil(1.95, lambda u: np.interp(u, (0, 0.15, 0.32, 0.50, 0.62, 1.0), (0.6, 0.7, 1.0, 0.95, 0.75, 0.45))))
    out(fl, 2.20, 0.36)
    a, b = I["souffle"]
    L = b - a + 0.12
    out(vent(4761, L, forme_cloche(N(L), 0.40, 3.0), 420, 1700), a - 0.01, 0.26)                # un souffle emporte des pétales
    out(froissement(4762, L, 8, lambda u: np.sin(np.pi * u)), a + 0.02, 0.30)
    a, b = I["replie"]
    for i in range(4):                                                                           # le lotus se replie
        out(petale(4770 + i, 0.17, False, 0.006, 0.042, 2500 - 160 * i), a + (b - a) * i / 3.6, 0.30)
    out(paume(4780), I["cale"], 0.62)                                                            # calée en main
    return out


# ---------------- ATTENTE « la libellule » (2,60 s)
LIB = {"arrive": (0.00, 0.70), "pose": 0.70, "fremit": (1.20, 1.45), "part": (1.90, 2.50)}


def attente_libellule():
    d = 2.60
    out = Mix(d)
    B = LIB
    a, b = B["arrive"]
    L = b - a + 0.015
    pr = profil(L, lambda u: (0.06 + 0.94 * u ** 1.6) * np.clip(u / 0.05, 0, 1) * np.clip((1 - u) / 0.05, 0, 1)
                * (1 + 0.18 * np.sin(2 * np.pi * 2.3 * u)))
    out(ailes(4801, L, pr, 39.0, 46.0, profil(L, lambda u: 0.15 + 0.85 * u ** 1.5)), a, 0.62)   # elle s'approche
    out(goutte(4802, hz("A5"), 0.45, montee=0.20, dec=0.85, tic=0.8), B["pose"], 0.66)           # elle se pose
    out(corde(4803, hz("D5"), 0.55, dec=0.30, clair=0.8, plectre=0.6), B["pose"] + 0.002, 0.20)
    for i, t in enumerate(B["fremit"]):                                                           # deux frémissements
        L = 0.13 if i == 0 else 0.16
        n = N(L)
        x = np.arange(n) / SR
        out(ailes(4810 + i, L, np.clip(x / 0.003, 0, 1) * np.exp(-x / (0.05 + 0.01 * i)) * np.clip((L - x) / 0.02, 0, 1), 52.0, 44.0,
                  doux=0.7), t, 0.50 + 0.08 * i)
    a, b = B["part"]
    L = b - a + 0.05
    pr = profil(L, lambda u: np.clip(u / 0.04, 0, 1) * (1 - u) ** 1.7 * (1 + 0.15 * np.sin(2 * np.pi * 2.0 * u + 1)))
    out(ailes(4820, L, pr, 50.0, 40.0, profil(L, lambda u: 1 - 0.85 * u)), a, 0.62)             # elle repart
    out(petale(4821, 0.10, True, 0.004, 0.020, 2600), a, 0.12)
    return out


# ---------------- ATTENTE « la rosée » (1,80 s)
ROSEE = {"roule": (0.35, 0.85), "tombe": 1.20, "fremit": (1.30, 1.60)}


def roulement_goutte(g, f_a, f_b, d=0.24):
    """La goutte roule dans la feuille : petit glissé liquide (bulle qui ne crève pas : hauteur qui monte, tremble, le poids de
    l'eau qui ballotte) + fine traînée humide."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    fr = f_a * (f_b / f_a) ** (0.5 - 0.5 * np.cos(np.pi * np.clip(u / 0.7, 0, 1)))
    fr = fr * 2 ** ((55 * np.sin(2 * np.pi * 13.0 * t) * np.exp(-u / 0.5)) / 1200)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    e = (1 - np.exp(-t / 0.0025)) * np.exp(-np.maximum(u - 0.12, 0) / 0.34) * (1 - 0.35 * np.sin(2 * np.pi * 13.0 * t) ** 2)
    x = (np.sin(ph) + 0.24 * np.sin(2 * ph + 0.5) * np.exp(-u / 0.3) + 0.10 * np.sin(2.76 * ph)) * e
    x += 0.20 * norm(filtre_mobile(bruit(d), lambda tt: f_a * 1.6, lambda tt: f_b * 3.0, 0.3)) * e
    poser(x, norm(bande(bruit(0.008), 800, 4200, 0.4) * env(N(0.008), 0.0001, 0.0011)), 0, 0.22)
    return norm(x * bouts(n, 0.0003, 0.04))


def attente_rosee():
    d = 1.80
    out = Mix(d)
    B = ROSEE
    out(vent(4901, 0.9, forme_cloche(N(0.9), 0.45, 3.0), 360, 1100), 0.0, 0.06)
    out(roulement_goutte(4902, hz("A4") * 0.94, hz("D5"), 0.26), B["roule"][0], 0.46)
    out(roulement_goutte(4903, hz("B4") * 0.94, hz("E5") * 1.02, 0.28), B["roule"][1], 0.54)
    t = B["tombe"]
    out(goutte(4904, hz("D5"), 0.6, montee=0.22, dec=1.35, jarre=1.4, tic=1.0, poids=0.25), t, 1.0)     # PLOC résonant
    out(bol(4905, hz("D4"), 0.6, dec=0.45, att=0.010, mailloche=0.0), t + 0.004, 0.34)           # l'onde
    out(courant(4906, 0.5, profil(0.5, lambda u: np.clip(u / 0.1, 0, 1) * np.exp(-u / 0.3)), 480, 260, clair=0.3), t + 0.02, 0.12)
    a, b = B["fremit"]
    out(froissement(4907, b - a + 0.05, 7, lambda u: np.exp(-u / 0.5), ouvre=False), a, 0.30)    # les pétales frémissent
    return out


# ---------------- SÉRIE DE KILLS 1 -> 5 (6 et plus : le jeu rejoue le 5 un peu plus aigu)
KILL = {
    1: {"d": 0.80, "notes": (("D4", 0.000),), "gouttes": (("D3", 0.000),)},
    2: {"d": 0.90, "notes": (("D4", 0.000), ("A4", 0.110)), "gouttes": (("D3", 0.000), ("A3", 0.110))},
    3: {"d": 1.10, "notes": (("D4", 0.000), ("F#4", 0.090), ("A4", 0.180)), "gouttes": (("D3", 0.000), ("D4", 0.180)), "gerbe": 0.180},
    4: {"d": 1.30, "notes": (("D4", 0.000), ("E4", 0.065), ("F#4", 0.130), ("A4", 0.195), ("B4", 0.260)),
        "gouttes": (("D3", 0.000),), "flute": 0.250, "remous": 0.05, "gerbe": 0.262},
    5: {"d": 2.20, "notes": (("D3", 0.000), ("A3", 0.090), ("D4", 0.160), ("F#4", 0.225), ("A4", 0.290), ("D5", 0.355), ("F#5", 0.420),
                             ("A5", 0.485)), "flute": 0.535, "pluie": 0.60},
}


# Réglages du kill 5. corps : niveau de la corde une fois la pincée passée ; tient : durée pleine de chaque note (s), puis elle
# s'efface devant la suivante (c'est ce creux qui rend l'arpège lisible, pas le limiteur) ; le reste = gains des couches.
K5 = {"corps": 0.344, "tient": 0.0487, "raide": 4.71, "plectre": 0.5, "clair": 1.05, "cordes": 1.4,
      "notes": (0.599, 0.693, 1.35, 1.293, 0.917, 1.247, 0.91, 0.965),        # équilibre des 8 cordes (crêtes égales dans le mixage)
      "octave": 1.273, "disp": 0.0075, "whoomp": 0.90, "depart": 0.50, "bol": 0.836, "flute": 0.491, "petales": 0.474, "pluie": 0.50,
      "gerbe": 0.14, "grave": 0.70}


def kill(nk):
    K = KILL[nk]
    d = K["d"]
    g0 = 5000 + 100 * nk
    out = Mix(d)
    out(fwip(g0 + 60, 0.20), 0.0, (0.0, 0.08, 0.15, 0.30, 0.40, 0.45)[nk])                                              # la signature du skin : pétales projetés
    if nk < 5:
        for i, (nm, t) in enumerate(K["notes"]):                                                 # les cordes
            fin = i == len(K["notes"]) - 1
            f = hz(nm)
            out(corde(g0 + i, f, d - t, dec=(0.75 if nk < 4 else 0.55) + (0.20 if fin else 0), clair=0.85 + 0.20 * nk, plectre=1.3 + 0.2 * nk,
                      glisse=0.3 if nk == 4 and fin else 0.0), t, 1.0 + 0.06 * i)
            if fin:                                                                               # la dernière doublée à l'octave
                out(corde(g0 + 10 + i, 2 * f, d - t, dec=0.60, clair=1.3, plectre=1.2), t + 0.002, 0.10 + 0.06 * nk)
        for i, (nm, t) in enumerate(K["gouttes"]):                                               # les gouttes
            f = hz(nm)
            out(goutte(g0 + 20 + i, f, min(d - t, 1.1), montee=0.26, dec=0.95, jarre=1.0, tic=1.6, poids=0.45 if i == 0 else 0.30),
                t, (0.66 + 0.04 * nk if nk < 4 else 0.74) if i == 0 else 0.62)
            out(goutte(g0 + 25 + i, 2 * f if f < 200 else f * 1.5, min(d - t, 0.5), montee=0.20, dec=0.7, tic=1.4), t + 0.001, 0.36)
        if "gerbe" in K:                                                                          # éclaboussure
            out(gerbe(g0 + 30, d - K["gerbe"], 0.85 + 0.15 * (nk - 3)), K["gerbe"], 0.58 if nk == 3 else 0.46)
        if "remous" in K:
            t = K["remous"]
            L = d - t
            pr = profil(L, lambda u: np.clip(u / 0.22, 0, 1) ** 1.4 * np.exp(-np.maximum(u - 0.24, 0) / 0.30))
            out(remous(g0 + 40, L, pr, 80, 1.2, 7.0, 240, 640, tours=2.2, clair=0.4), t, 0.32)
        if "flute" in K:                                                                          # la flûte s'élance
            t = K["flute"]
            L = d - t
            out(flute(g0 + 50, ((0.0, hz("B4")), (0.055, hz("D5")), (0.115, hz("F#5")), (0.180, hz("A5"))), L, att=0.012, rel=0.45,
                      souffle=0.36, vib=20.0, porte=0.03, prise=0.7, clair=1.1, vib_tard=0.30,
                      forme=profil(L, lambda u: np.interp(u, (0, 0.2, 0.45, 1), (0.7, 1.0, 0.85, 0.4)))), t, 0.56)
    else:
        fin = K["notes"][-1][1]                                                                   # instant de la dernière corde
        n = N(d)
        tt = np.arange(n) / SR
        tenue = 0.56 + 0.44 * np.clip((tt - fin - 0.02) / 0.16, 0, 1)                             # nappes 5 dB plus bas pendant l'arpège
        cede = 1 - 0.80 * np.clip((tt - 1.40) / 0.55, 0, 1)                                       # les bols cèdent la place à la goutte finale (2,02)
        w = whoomp(g0 + 1, 0.34, 104, 46, 0.075, 0.045, 1900, att=0.0030, souffle=0.55, queue=0.040)       # WHOOMP bref...
        w *= np.exp(-np.maximum(np.arange(len(w)) / SR - 0.075, 0) / 0.022)                       # ... qui s'efface avant 0,12
        out(w, 0.0, K5["whoomp"])
        dp = depart(g0 + 3)
        out(dp * (0.25 + 0.75 * np.exp(-np.arange(len(dp)) / SR / 0.022)), 0.0, K5["depart"])
        for i, (nm, t) in enumerate(K["notes"]):                                                 # grand arpège : pincée franche, puis la corde s'efface
            f = hz(nm)
            c = corde(g0 + 10 + i, f, min(d - t, 1.9), dec=0.85, clair=K5["clair"], plectre=K5["plectre"], glisse=0.4 if i == 7 else 0.0)
            u = np.arange(len(c)) / SR
            if K5["disp"]:
                c = disperser(c, K5["disp"])
            c = 0.30 * c / (np.sqrt(np.mean(c[:N(0.04)] ** 2)) + 1e-9)                            # toutes les notes à la même force
            c = c * (K5["corps"] + (1 - K5["corps"]) / (1 + (u / K5["tient"]) ** K5["raide"]))
            if i < 2:                                                                            # les deux graves doublées à l'octave : le kill est plein dès 0,000
                c8 = disperser(corde(g0 + 90 + i, 2 * f, len(c) / SR, dec=0.60, clair=K5["clair"], plectre=K5["plectre"]), K5["disp"])
                c = c + K5["octave"] * 0.30 * c8 / (np.sqrt(np.mean(c8[:N(0.04)] ** 2)) + 1e-9) * (0.25 + 0.75 / (1 + (u / K5["tient"]) ** K5["raide"]))
            out(c, t, K5["cordes"] * K5["notes"][i])
            if i == 7:                                                                           # la dernière, doublée à l'octave
                c2 = corde(g0 + 19, 2 * f, 0.9, dec=0.6, clair=1.6, plectre=1.6)
                out(c2 * (0.30 + 0.70 * np.exp(-np.arange(len(c2)) / SR / 0.030)), t + 0.001, 0.30 * K5["cordes"])
        b = bol(g0 + 20, hz("D3"), d, dec=1.60, att=0.010, clair=1.5)
        out(b * (tenue * cede)[:len(b)], 0.002, K5["bol"])                                                # bol chantant
        if K5["grave"]:                                                                          # le grand bol (ré2) entre quand l'arpège a fini : l'ampleur
            b = bol(g0 + 21, hz("D2"), d - fin - 0.04, dec=0.48, att=0.045, mailloche=0.0, bat=0.6)
            out(b * cede[-len(b):], fin + 0.04, K5["grave"])
        t = K["flute"]
        L = d - t
        out(flute(g0 + 30, ((0.0, hz("D5")), (0.08, hz("F#5")), (0.16, hz("A5")), (0.26, hz("D6"))), L, att=0.03, rel=0.9, souffle=0.34,
                  vib=20.0, porte=0.035, prise=0.7, clair=1.1, vib_tard=0.40,
                  forme=profil(L, lambda u: np.interp(u, (0, 0.16, 0.5, 1), (0.5, 1.0, 0.72, 0.25)))), t, K5["flute"])    # la flûte entre après la dernière corde
        out(froissement(g0 + 40, 1.1, 12, lambda u: np.exp(-((u - 0.52) / 0.20) ** 2), grands=True), 0.08, K5["petales"])   # tous les pétales, après l'arpège
        out(gerbe(g0 + 45, 0.9, 0.7, thoup=0.0) * np.exp(-np.arange(N(0.9)) / SR / 0.05), 0.0, K5["gerbe"])
        t = K["pluie"]
        out(gouttelettes(g0 + 50, d - t - 0.05, 26, ("D5", "F#5", "A5", "D6"), lambda u: np.exp(-u / 0.45)), t, K5["pluie"])      # pluie
    return out


# ---------------- FINISHER « MIRROR POND » (2,80 s)
FIN = {"ploc": 0.00, "ondes": (0.10, 0.25, 0.40), "monte": (0.35, 0.85), "clos": 0.85, "suspens": (0.85, 1.30), "battement": 1.05,
       "eclosion": 1.30, "petits": (1.40, 1.50, 1.60, 1.70), "retrait": (2.30, 2.80)}
FIN_PETITS = ("F#5", "A5", "B5", "D6")


def accord_ouvert(g, notes, d, dec=0.8, pas=0.011, clair=1.2):
    """Accord de cithare arpégé très serré (un seul geste, du grave à l'aigu)."""
    return norm(arpege(g, notes, pas, d, dec, 0.05, clair, plectre=1.8))


def retrait(g, d, n=22):
    """L'eau se retire : le courant s'assombrit et s'éloigne, les dernières bulles descendent, une dernière goutte."""
    p = profil(d, lambda u: np.clip(u / 0.22, 0, 1) ** 0.8 * (1 - u) ** 1.1)
    x = remous(g, d, p, n, 1.4, 6.5, 620, 210, clair=0.55, bul=0.9)
    return norm(x)


def finisher():
    d = 2.80
    out = Mix(d)
    F = FIN
    out(goutte(6001, hz("D3"), 0.9, montee=0.30, dec=1.3, jarre=1.2, tic=1.2, poids=1.0), F["ploc"], 0.74)    # ploc grave
    out(whoomp(6002, 0.6, 88, 46, 0.12, 0.06, 900, souffle=0.9, queue=0.10), F["ploc"], 0.42)  # + souffle
    for i, (t, nm) in enumerate(zip(F["ondes"], ("A3", "D4", "F#4"))):                           # trois ondes
        out(onde(6010 + 5 * i, hz(nm), 0.6), t, 0.44 - 0.03 * i)
    a, b = F["monte"]
    L = b - a + 0.02
    pr = lambda u: 0.20 + 0.80 * u ** 1.4
    out(froissement(6030, L, 18, lambda u: 0.5 + u, grands=True, amp_prof=pr), a, 0.46)         # les grands pétales montent
    pz = profil(L, lambda u: np.clip(u / 0.05, 0, 1) * (0.12 + 0.88 * u ** 1.6) * np.clip((1 - u) / 0.05, 0, 1))
    out(soie(6031, L, pz, 1500, 2700, 0.9, fremit=0.3, air=0.8), a, 0.34)
    out(courant(6032, L, pz, 200, 420, clair=0.3), a, 0.28)
    out(toum(6033), F["clos"], 0.70)                                                             # clos
    a, b = F["suspens"]
    L = b - a - 0.012
    out(flute(6040, ((0.0, hz("A4")), (0.16, hz("B4")), (0.30, hz("D5"))), L, att=0.06, rel=0.030, souffle=0.45, vib=10.0, porte=0.10, prise=0.3,
              forme=profil(L, lambda u: 0.25 + 0.75 * u ** 1.5)), a, 0.40)                       # note tenue qui monte
    out(bol(6041, hz("A3"), L, dec=2.0, att=0.12, mailloche=0.0), a, 0.14)
    ba = toum(6042, 82, 46, 0.060)
    out(ba, F["battement"] + decalage(ba, (30, 260)), 0.46)                                      # battement
    t = F["eclosion"]                                                                            # ÉCLOSION
    out(whoomp(6050, 1.2, 100, 42, 0.24, 0.07, 1700, att=0.004, souffle=0.8, queue=0.20), t, 1.0)
    out(accord_ouvert(6060, ("D3", "A3", "D4", "F#4", "A4", "D5"), 1.4, 1.0, 0.009, 1.5), t, 1.00)
    out(bol(6070, hz("D3"), 1.45, dec=0.85, att=0.008), t + 0.001, 0.42)
    out(froissement(6071, 0.85, 14, lambda u: np.exp(-u / 0.28), grands=True), t + 0.01, 0.42)
    out(depart(6072), t, 0.62)
    for i, (tt, nm) in enumerate(zip(F["petits"], FIN_PETITS)):                                  # quatre petites gouttes
        out(goutte(6080 + i, hz(nm), 0.5, montee=0.20, dec=0.95, jarre=1.2, tic=2.2), tt, 0.60 - 0.02 * i)
    out(froissement(6090, 0.9, 9, lambda u: 1 - 0.6 * u), 1.75, 0.12)                            # les pétales retombent
    a, b = F["retrait"]
    out(retrait(6091, b - a, 20), a, 0.30)                                                       # l'eau se retire
    out(goutte(6095, hz("D5"), 0.35, montee=0.16, dec=0.8), 2.44, 0.13)
    return out


# ---------------- FINISHER SPÉCIAL « KOI ASCENSION » (3,90 s)
FIN_S = {"ploc": 0.00, "koi": (0.10, 0.95), "clos": 0.95, "bond": 1.05, "sommet": 1.45, "plonge": (1.85, 1.92), "eclosion": 2.00,
         "pluie": (2.00, 3.30), "retrait": (3.30, 3.90)}


def finisher_special():
    d = 3.90
    out = Mix(d)
    F = FIN_S
    out(goutte(7001, 98.0, 1.1, montee=0.34, dec=1.35, jarre=1.2, tic=1.3, poids=1.1), F["ploc"], 0.80)    # ploc très grave
    out(goutte(7002, hz("D3"), 0.9, montee=0.25, dec=1.2, tic=0.8), 0.004, 0.40)
    out(whoomp(7003, 0.8, 92, 40, 0.18, 0.08, 1000, souffle=0.9, queue=0.14), F["ploc"], 0.55)
    a, b = F["koi"]                                                                              # deux koï tournent
    L = b - a
    n = N(L)
    tours = np.linspace(1.5, 3.4, n)
    pk = profil(L, lambda u: np.clip(u / 0.10, 0, 1) * (0.35 + 0.65 * u ** 1.2) * np.clip((1 - u) / 0.05, 0, 1))
    out(remous(7010, L, pk, 44, 1.6, 7.5, 230, 420, tours=tours, phase=0.0, clair=0.6), a, 0.50)
    out(remous(7012, L, pk, 44, 1.1, 5.0, 330, 640, tours=tours, phase=0.5, clair=0.7), a, 0.44)
    out(froissement(7014, 0.50, 12, lambda u: 0.4 + u, grands=True, ouvre=False), 0.45, 0.26)     # le bouton se referme
    out(toum(7015, 122, 52, 0.06), F["clos"], 0.62)
    t = F["bond"]                                                                                # BOND
    out(gerbe(7020, 0.75, 1.15), t, 0.84)
    out(gerbe(7025, 0.65, 0.85, clair=1.2), t + 0.040, 0.52)
    out(corde(7028, hz("D4"), 0.6, dec=0.60, clair=1.3), t, 0.44)
    L = F["sommet"] - t + 0.38
    out(flute(7030, ((0.0, hz("D5")), (0.13, hz("F#5")), (0.24, hz("A5")), (0.352, hz("D6"))), L, att=0.018, rel=0.30, souffle=0.36, vib=16.0,
              porte=0.13, prise=1.0, clair=1.1, vib_tard=0.46,
              forme=profil(L, lambda u: np.interp(u, (0, 0.50, 0.60, 1), (0.60, 1.0, 0.8, 0.35)))), t, 0.60)   # d'un trait
    out(arpege(7035, ("D4", "F#4", "A4", "D5", "F#5"), 0.072, 0.75, 0.30, 0.05, 1.1), t + 0.06, 0.24)
    out(bulles(7045, 0.40, 26, lambda u: 1 - u, 0.6, 2.4, 2.1, (0.3, 0.9)), 1.42, 0.17)          # gouttes en l'air
    out(froissement(7046, 0.40, 7, None), 1.42, 0.10)
    for i, tt in enumerate(F["plonge"]):                                                         # elles replongent
        out(gerbe(7050 + 5 * i, 0.55, 0.75 - 0.1 * i, clair=0.8, thoup=1.2), tt, 0.46 - 0.05 * i)
    t = F["eclosion"]                                                                            # ÉCLOSION D'OR
    out(whoomp(7060, 1.6, 104, 39, 0.32, 0.08, 1900, att=0.004, souffle=0.85, queue=0.28), t, 1.0)
    out(accord_ouvert(7070, ("D3", "A3", "D4", "F#4", "A4", "D5", "F#5", "A5"), 1.8, 1.25, 0.008, 1.6), t, 1.05)
    out(bol(7080, hz("D3"), 1.88, dec=1.2, att=0.008, clair=1.2), t + 0.001, 0.55)              # bol grave
    out(bol(7081, 73.42, 1.88, dec=1.2, att=0.010, clair=1.0), t + 0.001, 0.30)
    out(froissement(7082, 1.0, 17, lambda u: np.exp(-u / 0.30), grands=True), t + 0.01, 0.42)
    out(depart(7083), t, 0.72)
    out(arpege(7090, ("A4", "D5", "F#5", "A5", "D6"), 0.085, 1.3, 0.55, 0.04, 1.1), t + 0.17, 0.42)   # arpège
    a, b = F["pluie"]
    L = b - a
    out(gouttelettes(7100, L - 0.12, 40, ("D5", "F#5", "A5", "B5", "D6"), lambda u: 0.35 + np.exp(-u / 0.4)), a + 0.14, 0.34)
    out(froissement(7150, L - 0.2, 18, lambda u: 1 - 0.7 * u), a + 0.25, 0.19)                   # pluie de pétales
    out(flute(7160, ((0.0, hz("A4")), (0.34, hz("B4")), (0.62, hz("D5"))), 1.45, att=0.12, rel=0.6, souffle=0.38, vib=18.0, prise=0.5), a + 0.35, 0.24)
    a, b = F["retrait"]
    out(retrait(7170, b - a, 24), a, 0.32)                                                       # l'eau se retire
    out(goutte(7175, hz("D5"), 0.32, montee=0.16, dec=0.85), 3.52, 0.14)
    return out


# ============================================================ NIVEAUX (référence de chaque rôle) ET MASTERING
PIECE_ARME = (0.4, 0.07, 0.09, 300, 6500)        # l'arme tenue près de soi
PIECE_JARDIN = (0.9, 0.17, 0.15, 220, 5500)      # jardin : quelques murs bas, l'eau
PIECE_ETANG = (1.2, 0.24, 0.19, 180, 5200)       # le grand étang des finishers

NIVEAUX = {
    "DL_Tir_Couche": dict(presence=1.0, pointes=2.5, crete=-8.0, cible=("r150", -18.9), piece=(0.5, 0.09, 0.09, 260, 6000), queue=0.12, drive_max=4.0,
                          ref="-8 dB sous une détonation normalisée : WF / HQ / RQ_Tir_Couche (RMS150 -18,9 / -18,9 / -19,0)"),
    "DL_Tir_Meca": dict(crete=-1.0, cible=("r150", -17.1), piece=PIECE_ARME, queue=0.02, drive_max=3.0,
                        ref="WF / RQ / HQ / Basique_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1 / -17,1)"),
    "DL_Vide": dict(crete=-1.0, cible=("r150", -20.2), piece=PIECE_ARME, queue=0.04, drive_max=3.0,
                    ref="WF / RQ / Basique_Vide (RMS150 -20,2 tous les trois ; HQ_Vide -19,7)"),
    "DL_Sortie": dict(presence=2.0, pointes=0.0, crete=-1.0, cible=("sonie", -19.8), piece=PIECE_ARME, queue=0.05,
                      ref="WF / RQ / HQ_Sortie (sonie -19,9 / -19,8 / -19,6)"),
    "DL_Recharge": dict(presence=1.5, pointes=0.0, crete=-1.0, cible=("sonie", -22.7), piece=PIECE_ARME, queue=0.05,
                        ref="WF / RQ / HQ_Recharge (sonie -22,8 / -22,6 / -22,5)"),
    "DL_Inspect": dict(presence=2.5, pointes=0.0, crete=-2.0, cible=("sonie", -18.8), piece=PIECE_JARDIN, queue=0.12, drive_max=5.0,
                       ref="WF / WG / HQ_Inspect (sonie -18,9 / -19,0 / -18,7 ; RQ -18,1)"),
    "DL_Attente_Libellule": dict(crete=-2.0, cible=("sonie", -20.8), piece=PIECE_JARDIN, queue=0.08,
                                 ref="WF_Attente_Croc / RQ_Attente_Lame (sonie -20,5 / -20,7), un poil dessous : c'est minuscule"),
    "DL_Attente_Rosee": dict(presence=2.0, pointes=0.0, crete=-2.0, cible=("sonie", -20.2), piece=PIECE_JARDIN, queue=0.10,
                             ref="entre WF_Attente_Fume et WF_Attente_Croc (sonie -19,5 / -20,5)"),
    "DL_Kill_1": dict(presence=0.0, pointes=2.0, hp=45.0, crete=-1.0, cible=("s400", -13.6), piece=PIECE_JARDIN, queue=0.10, satur=1.0, drive_max=5.0,
                      ref="série : WF -11,2 / RQ -11,7 / HQ -13,5 (sonie des 400 premières ms)"),
    "DL_Kill_2": dict(presence=1.5, pointes=2.0, hp=45.0, crete=-1.0, cible=("s400", -11.4), piece=PIECE_JARDIN, queue=0.10, satur=1.0, drive_max=5.0,
                      ref="série : WF -10,1 / RQ -10,1 / HQ -11,3"),
    "DL_Kill_3": dict(presence=3.5, pointes=3.5, hp=45.0, crete=-1.0, cible=("s400", -10.0), piece=PIECE_JARDIN, queue=0.12, satur=1.1, drive_max=5.0,
                      ref="série : WF -9,4 / RQ -9,4 / HQ -9,1"),
    "DL_Kill_4": dict(presence=4.0, pointes=2.0, hp=45.0, crete=-1.0, cible=("s400", -8.7), piece=PIECE_JARDIN, queue=0.14, satur=1.2, drive_max=6.0,
                      ref="série : WF -8,7 / RQ -8,6 / HQ -7,4"),
    "DL_Kill_5": dict(presence=5.34, pointes=3.0, hp=42.0, crete=-1.0, cible=("s400", -7.8), piece=PIECE_JARDIN, queue=0.22, satur=0.6, drive_max=0.5,
                      ref="série : WF -7,6 / RQ -7,5 / HQ -6,4 (un poil sous le Hollyquill)"),
    "DL_Finisher": dict(presence=3.5, pointes=1.0, hp=38.0, crete=-1.0, cible=("sonie", -17.5), piece=PIECE_ETANG, queue=0.12,
                        ref="WF / WG / RQ_Finisher (sonie -17,7 / -17,4 / -17,0), HQ -17,0"),
    "DL_Finisher_Special": dict(presence=3.0, pointes=1.0, hp=38.0, crete=-1.0, cible=("sonie", -16.5), piece=PIECE_ETANG, queue=0.12,
                                ref="WF / RQ_Finisher_Special (sonie -16,5 / -15,8), HQ -16,2"),
}

DRIVE = {}


def sonie(x):
    """Sonie approchée (pondération K simplifiée, sans porte), la même que wyrmfire_sons.py."""
    Nf = 1 << int(np.ceil(np.log2(len(x))))
    X = np.fft.rfft(x, Nf)
    f = np.maximum(np.fft.rfftfreq(Nf, 1 / SR), 1.0)
    w = 1 / np.sqrt(1 + (38.0 / f) ** 4) * (1 + (10 ** (4 / 20) - 1) / (1 + (1500 / f) ** 2))
    y = np.fft.irfft(X * w, Nf)[:len(x)]
    return -0.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12)


def niveau(y, quoi):
    if quoi == "s400":
        return sonie(y[:N(0.4)])
    if quoi == "sonie":
        return sonie(y)
    return db(np.sqrt(np.mean((y[:N(0.15)] if quoi == "r150" else y) ** 2)))


def etagere_haute(x, fc, gain_db, pente=0.5):
    """Étagère douce : gain_db au-dessus de fc (FFT, phase nulle)."""
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(n + 16)))
    f = np.fft.rfftfreq(Nf, 1 / SR)
    w = 1 / (1 + np.exp(-(np.log2(np.maximum(f, 1.0)) - np.log2(fc)) / pente))
    return np.fft.irfft(np.fft.rfft(x, Nf) * (1 + (10 ** (gain_db / 20) - 1) * w), Nf)[:n]


def arrondi(x, gdb, genou=0.6):
    """Arrondit les toutes petites pointes d'attaque (< 1 ms, quand plusieurs coups tombent ensemble) : linéaire jusqu'au genou,
    puis courbe douce. Évite que le limiteur ne creuse les 40 ms qui suivent."""
    y = norm(x) * 10 ** (gdb / 20)
    a = np.abs(y)
    return np.sign(y) * np.where(a < genou, a, genou + (1 - genou) * np.tanh((a - genou) / (1 - genou)))


def finaliser(out, nom, crete=-1.0, cible=None, piece=PIECE_ARME, queue=0.03, satur=0.8, drive_max=4.0, ref="", hp=32.0,
              presence=0.0, pointes=0.0):
    """Petite réverbération, passe-haut, présence (étagère au-dessus de 1,3 kHz), retrait des aigus > 9 kHz, pointes arrondies,
    limiteur à anticipation si besoin pour atteindre la cible, puis le mastering de bs (saturation douce, crête, 0,2 ms de
    montée, fondu de fin). Au-dessus de la cible : on baisse."""
    graine(9000 + sum(map(ord, nom)))
    if piece:
        out = ws.reverb(out, *piece)
    x = bande(out - np.mean(out), hp, SR / 2, 0.25)
    if presence:
        x = etagere_haute(x, 1300.0, presence)
    x = norm(bs.adoucir(x))
    if pointes:
        x = norm(arrondi(x, pointes))

    def essai(gdb):
        return bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
    y, gdb = essai(0.0), 0.0
    if niveau(y, cible[0]) < cible[1]:
        lo, hi = 0.0, drive_max
        if niveau(essai(hi), cible[0]) < cible[1]:
            lo = hi
        else:
            for _ in range(9):
                mi = 0.5 * (lo + hi)
                if niveau(essai(mi), cible[0]) < cible[1]:
                    lo = mi
                else:
                    hi = mi
        gdb = hi
        y = essai(gdb)
    else:
        y = y * 10 ** ((cible[1] - niveau(y, cible[0])) / 20)
    DRIVE[nom] = gdb
    return y


SONS = {
    "DL_Tir_Couche": tir_couche,
    "DL_Tir_Meca": tir_meca,
    "DL_Vide": vide,
    "DL_Sortie": sortie,
    "DL_Recharge": recharge,
    "DL_Inspect": inspect,
    "DL_Attente_Libellule": attente_libellule,
    "DL_Attente_Rosee": attente_rosee,
    "DL_Kill_1": lambda: kill(1),
    "DL_Kill_2": lambda: kill(2),
    "DL_Kill_3": lambda: kill(3),
    "DL_Kill_4": lambda: kill(4),
    "DL_Kill_5": lambda: kill(5),
    "DL_Finisher": finisher,
    "DL_Finisher_Special": finisher_special,
}
MIXES = {}


def fabriquer(nom):
    p = dict(NIVEAUX[nom])
    m = SONS[nom]()
    MIXES[nom] = m
    return finaliser(m.x, nom, **p)


# ============================================================ MESURES (pour SONS.md)
# ("A", libellé, instant, bande, contrat?, avant, après, première) : attaque (bs.attaque : passage à 30 % de la montée)
# ("M", libellé, instant, bande, contrat?, demi-fenêtre)           : maximum de l'enveloppe lissée
# ("Z", libellé, début, fin, bande)                                : zone continue (début / max / fin mesurés, seuil 25 %)
def A(lib, t, bande_=None, contrat=True, avant=0.012, apres=0.016, premiere=True):
    return ("A", lib, t, bande_, contrat, avant, apres, premiere)


def M(lib, t, bande_=(150, 4000), contrat=True, demi=0.06):
    return ("M", lib, t, bande_, contrat, demi)


def Z(lib, t0, t1, bande_=None, marge=0.05):
    return ("Z", lib, t0, t1, bande_, marge)


PET = (1500, 6000)
CLIC = (1500, None)


def evenements():
    E = {}
    E["DL_Tir_Couche"] = [A("fwip + goutte grave + corde (poser la détonation ici)", 0.000, None),
                          Z("queue d'eau légère", 0.08, 0.85, (500, 3500), 0.0)]
    E["DL_Tir_Meca"] = [A("chien + index du barillet", 0.000, CLIC), A("le bouton de la bouche se referme (« tup »)", TIR["tup"], (250, 2500))]
    E["DL_Vide"] = [A("clic sec", 0.000, CLIC), A("une goutte triste, étouffée", VIDE["goutte"], (120, 700), True, 0.012, 0.016, False)]
    S = SORTIE_T
    E["DL_Sortie"] = [Z("l'arme sort de l'eau (remous qui monte)", *S["eau"], (150, 1500), 0.04),
                      A("froissement", S["froisse"], PET), A("calée en main (clac doux et plein)", S["cale"], None),
                      A("chien armé (clic)", S["chien"], CLIC, True, 0.010, 0.010, False)]
    E["DL_Sortie"] += [A("lotus, note %d (%s)" % (i + 1, nm), t, (900, 6000), True, 0.012, 0.012, False)
                       for i, (t, nm) in enumerate(zip(S["lotus"], SORTIE_NOTES))]
    E["DL_Sortie"] += [A("queue de goutte", S["goutte"], (700, 4000), False, 0.010, 0.015, False)]
    Q = RECH
    ev = [A("loquet, le barillet bascule", Q["loquet"], CLIC), A("les graines tirées s'envolent (souffle + pétales)", Q["envol"][0], CLIC),
          Z("pétales qui s'envolent", *Q["envol"], PET, 0.0)]
    ev += [A("graine %d (goutte %s + clic)" % (i + 1, nm), t, CLIC) for i, (t, nm) in enumerate(zip(Q["graines"], GRAINES))]
    ev += [A("le barillet se referme (CLAC)", Q["ferme"], CLIC), A("le lotus se referme (pétales)", Q["lotus"][0], PET),
           Z("lotus : se referme puis se rouvre", Q["lotus"][0], Q["lotus"][2], PET, 0.0),
           A("chien armé (clic)", Q["chien"], CLIC, True, 0.010, 0.010, False), A("goutte « prêt »", Q["pret"], (450, 4000), True, 0.012, 0.015, False)]
    E["DL_Recharge"] = ev
    I = INSP
    ev = [Z("on lève l'arme (étoffe)", *I["leve"], (1000, 5000), 0.0)]
    ev += [A("pétale %d + note %s" % (i + 1, nm), t, (1300, 6000), True, 0.012, 0.015, False) for i, (t, nm) in enumerate(zip(I["petales"], INSP_PETALES))]
    ev += [A("grosse goutte, première onde (bol)", I["goutte1"], None, True, 0.012, 0.015, False),
           A("deuxième goutte, plus petite", I["goutte2"], (700, 5000), True, 0.012, 0.015, False),
           Z("on tourne l'arme (souffle)", *I["tourne"], (300, 2500), 0.0),
           A("la bouche s'ouvre", I["bouche"], PET, True, 0.012, 0.015, False),
           Z("un souffle emporte des pétales (vent + pétales)", *I["souffle"], (1300, 5000)),
           Z("le lotus se replie", *I["replie"], PET),
           A("calée en main (clac doux)", I["cale"], (1000, None), True, 0.012, 0.012, False)]
    ev += [A("cithare %d (%s)" % (i + 1, nm), t, (900, 6000), False, 0.012, 0.015, False) for i, (t, nm, _, _) in enumerate(INSP_NOTES)]
    E["DL_Inspect"] = ev
    B = LIB
    E["DL_Attente_Libellule"] = [Z("la libellule arrive (s'approche)", *B["arrive"], (1300, 5600), 0.0), A("elle se pose (goutte)", B["pose"], (700, 5000), True, 0.012, 0.015, False),
                                 A("frémissement d'ailes 1", B["fremit"][0], (1300, 5600)), A("frémissement d'ailes 2", B["fremit"][1], (1300, 5600)),
                                 A("elle repart", B["part"][0], (1300, 5600)), Z("elle s'éloigne", *B["part"], (1300, 5600), 0.0)]
    B = ROSEE
    E["DL_Attente_Rosee"] = [A("la goutte roule 1", B["roule"][0], (350, 3000)), A("la goutte roule 2", B["roule"][1], (350, 3000)),
                             A("elle tombe : PLOC résonant", B["tombe"], None), Z("les pétales frémissent", *B["fremit"], PET, 0.0)]
    for nk in range(1, 6):
        K = KILL[nk]
        ev = [A("le kill", 0.000, None)]
        ev += [A("corde %d (%s)" % (i + 1, nm), t, (900, 6000), False, 0.012, 0.012, False) for i, (nm, t) in enumerate(K["notes"]) if i]
        if "gerbe" in K:
            ev.append(A("éclaboussure", K["gerbe"], (300, 5000), False, 0.012, 0.012, False))
        E["DL_Kill_%d" % nk] = ev
    F = FIN
    ev = [A("ploc grave + souffle", F["ploc"], None)]
    ev += [A("onde %d" % (i + 1), t, (700, 5000), True, 0.012, 0.015, False) for i, t in enumerate(F["ondes"])]
    ev += [Z("les grands pétales montent et se referment", *F["monte"], PET, 0.0), A("le bouton est clos (« toum » mat)", F["clos"], (40, 500), True, 0.012, 0.015, False),
           A("battement", F["battement"], (30, 260), True, 0.012, 0.015, False), Z("note tenue qui monte", *F["suspens"], (380, 700), 0.0),
           A("ÉCLOSION", F["eclosion"], (200, None))]
    ev += [A("petite goutte %d (%s)" % (i + 1, nm), t, (0.75 * hz(nm), 4500), True, 0.012, 0.015, False) for i, (t, nm) in enumerate(zip(F["petits"], FIN_PETITS))]
    ev += [Z("l'eau se retire", *F["retrait"], (150, 2500), 0.0)]
    E["DL_Finisher"] = ev
    F = FIN_S
    E["DL_Finisher_Special"] = [
        A("ploc très grave + souffle", F["ploc"], None), Z("deux remous qui tournent", *F["koi"], (250, 2500), 0.0),
        A("le bouton est clos", F["clos"], (40, 500), True, 0.012, 0.015, False),
        A("BOND (1re gerbe)", F["bond"], (300, 5000)),
        A("BOND (2e gerbe)", F["bond"] + 0.040, (300, 5000), False, 0.012, 0.012, False),
        ("F", "la flûte arrive au ré6 (hauteur suivie)", F["sommet"], hz("D6"), 540.0, 1260.0, True),
        A("la 1re replonge", F["plonge"][0], (300, 5000)),
        A("la 2e replonge", F["plonge"][1], (300, 5000)),
        A("ÉCLOSION D'OR", F["eclosion"], (200, None)),
        Z("pluie de pétales et de gouttes", 2.15, F["pluie"][1], (1300, 6000), 0.0), Z("l'eau se retire", *F["retrait"], (150, 2500), 0.0)]
    return E


DESCRIPTIONS = {
    "DL_Tir_Couche": "Couche du tir, SOUS la détonation licenciée : « fwip » de pétales projetés (attaque immédiate), goutte grave percutante "
                     "(la bulle monte de 133 à 208 Hz), corde pincée la4 + la3 étouffée à 130 / 110 ms, queue d'eau légère.",
    "DL_Tir_Meca": "Le chien s'abat et le barillet indexe (3 ms) : acier sec, laque qui amortit, or rose à peine ; à 0,120 le bouton de la bouche "
                   "se referme (« tup » doux).",
    "DL_Vide": "Clic sec et creux, puis une seule goutte étouffée dont la hauteur RETOMBE (triste).",
    "DL_Sortie": "L'arme sort de l'eau (remous qui monte et s'éclaircit), froissement, clac doux et plein en main, lotus qui s'ouvre (cithare la4 ré5 fa#5 "
                 "+ pétales), chien armé, petite goutte.",
    "DL_Recharge": "Loquet et barillet qui bascule ; les graines tirées s'envolent en pétales ; six graines (clic net + goutte la4 si4 ré5 mi5 fa#5 la5) ; "
                   "CLAC plein + bol très léger ; le lotus se referme puis se rouvre ; chien armé ; goutte « prêt » (ré5).",
    "DL_Inspect": "Petite musique originale : cithare ré4 la4 / ré3 fa#4 mi4 si3 ré4 la4 fa#4 / ré4, flûte la4 si4 ré5 la4 fa#4 à partir de 2,2. Étoffe, six "
                  "pétales (un froissement + une goutte accordée), grosse goutte + bol, deuxième goutte, souffle, bouche qui s'ouvre, vent et "
                  "pétales, lotus qui se replie, clac doux.",
    "DL_Attente_Libellule": "Ailes minuscules (battement 39-46 par seconde + froissement fin) qui s'approchent, une goutte quand elle se pose, deux "
                            "frémissements, elle repart.",
    "DL_Attente_Rosee": "La goutte roule deux fois (glissé liquide qui tremble), tombe (« ploc » résonant + bol, onde), les pétales frémissent.",
    "DL_Kill_1": "Kill 1 : une goutte profonde (ré3) + une corde (ré4).",
    "DL_Kill_2": "Kill 2 : deux notes (ré4, la4 à 0,110) + goutte double.",
    "DL_Kill_3": "Kill 3 : trois notes (ré4, fa#4, la4 à 0,180, doublée à l'octave) + éclaboussure.",
    "DL_Kill_4": "Kill 4 : montée rapide de cinq notes (ré mi fa# la si) + flûte qui s'élance jusqu'au la5 + remous et gerbe.",
    "DL_Kill_5": "Kill 5, ÉCLOSION (le plus fort ; 6+ = le même un peu plus aigu) : whoomp bref (effacé à 0,12), grand arpège ré3 -> la5 dont chaque corde "
                 "se détache (0 à 0,485), puis la flûte (ré5 -> ré6 dès 0,535), les bols (ré3 + ré2) et tous les pétales prennent la place, "
                 "pluie de gouttes.",
    "DL_Finisher": "MIRROR POND : ploc grave + souffle, trois ondes, grands pétales qui montent et se referment (« toum »), suspens (flûte la4 -> ré5, un "
                   "battement), ÉCLOSION (whoomp + accord de ré + bol + pétales), quatre gouttes (fa#5 la5 si5 ré6), l'eau se retire.",
    "DL_Finisher_Special": "KOI ASCENSION : ploc très grave, deux remous qui tournent de plus en plus vite, bouton clos, BOND (double gerbe + flûte ré5 -> ré6 d'un "
                           "trait), elles replongent, ÉCLOSION D'OR (accord large, bol grave, whoomp, arpège), pluie de pétales et de gouttes, "
                           "l'eau se retire.",
}


def richesse(x):
    """Nombre de tiers d'octave (200 Hz - 9 kHz) à moins de 24 dB du plus fort."""
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    bords = 200 * 2 ** (np.arange(0, 17) / 3)
    e = np.array([X[(f >= a) & (f < b)].sum() for a, b in zip(bords[:-1], bords[1:])])
    return int(np.sum(e > e.max() * 10 ** (-24 / 10)))


def diagnostic(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    s = X.sum() + 1e-12
    return 100 * X[f > 8000].sum() / s, 100 * X[f > 10000].sum() / s, (f * X).sum() / s, 100 * X[f < 200].sum() / s


def mesurer(nom, x):
    """Lignes de SONS.md pour un son + liste des écarts (contrat)."""
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    cache = {}
    lignes, ecarts = [], []
    tp = attaques_aveugles(x)
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, contrat, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            ta = max(float(tp[int(np.argmin(np.abs(tp - t)))]), 0.0)
            ecarts.append((nom, lib, t, ta, contrat))
            lignes.append("  - %s : **%.3f** à l'aveugle (demandé %.3f, écart %+.0f ms) ; %.3f près de l'instant demandé%s — crête locale %.1f dBFS"
                          % (lib, ta, t, (ta - t) * 1000, tm, "" if contrat else " [repère interne]", cr))
        elif ev[0] == "F":                                            # arrivée d'une note glissée : hauteur suivie, à 1,5 % près
            _, lib, t, f_but, lo, hi, contrat = ev
            tm = None
            ts = np.arange(t - 0.30, t + 0.20, 0.005)
            fs = []
            for u in ts:
                seg = x[N(u - 0.015):N(u + 0.015)]
                Sf = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 16))
                ff = np.fft.rfftfreq(1 << 16, 1 / SR)
                m = (ff > lo) & (ff < hi)
                fs.append(ff[m][np.argmax(Sf[m])])
            juste = np.abs(np.array(fs) / f_but - 1) < 0.015
            for i in range(len(ts) - 6):
                if juste[i:i + 6].all():
                    tm = float(ts[i])
                    break
            if tm is None:
                lignes.append("  - %s : NON TROUVÉE (demandé %.3f)" % (lib, t))
                ecarts.append((nom, lib, t, 99.0, contrat))
            else:
                ecarts.append((nom, lib, t, tm, contrat))
                lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)" % (lib, tm, t, (tm - t) * 1000))
        elif ev[0] == "M":
            _, lib, t, b, contrat, demi = ev
            e = lisse(env_bande(x, b), 0.020)
            i0, i1 = max(N(t - demi), 0), min(N(t + demi), len(e) - 1)
            tm = (i0 + int(np.argmax(e[i0:i1]))) / SR
            ecarts.append((nom, lib, t, tm, contrat))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s" % (lib, tm, t, (tm - t) * 1000, "" if contrat else " [repère interne]"))
        else:
            _, lib, t0, t1, b, marge = ev
            e = lisse(env_bande(x, b), 0.02)
            i0, i1 = max(N(t0 - marge), 0), min(N(t1 + marge), len(e) - 1)
            seg = e[i0:i1]
            k = np.nonzero(seg > 0.25 * seg.max())[0]
            lignes.append("  - %s : demandé %.2f -> %.2f s ; mesuré (bande %s) : début %.2f, max %.2f, fin %.2f s"
                          % (lib, t0, t1, "%s-%s Hz" % (b[0] or 0, b[1] or "") if b else "pleine",
                             (i0 + k[0]) / SR, (i0 + int(np.argmax(seg))) / SR, (i0 + k[-1]) / SR))
    return lignes, ecarts


def attaques_aveugles(x, seuil=1.5, ecart=0.025):
    """Toutes les attaques d'un fichier, SANS connaître les instants demandés : montée moyenne (dB, demi-octaves 80 Hz-9 kHz,
    trames de 11,6 ms au pas de 1,45 ms). Mêmes réglages pour les 15 sons. bs.attaque ne cherche qu'à ±15 ms de l'instant
    demandé : son écart est borné d'avance, elle ne peut donc pas prouver le calage à elle seule."""
    W, H, k = 512, 64, 5
    xp = np.concatenate([np.zeros(W), x, np.zeros(W)])
    n = (len(xp) - W) // H
    S = np.abs(np.fft.rfft(np.stack([xp[i * H:i * H + W] for i in range(n)]) * np.hanning(W), axis=1)) ** 2
    f = np.fft.rfftfreq(W, 1 / SR)
    bords = 2 ** np.arange(np.log2(80), np.log2(9000), 0.5)
    E = np.stack([S[:, (f >= a) & (f < b)].sum(1) for a, b in zip(bords[:-1], bords[1:]) if ((f >= a) & (f < b)).any()], 1)
    L = 10 * np.log10(E + E.max() * 1e-5)
    m = np.zeros(n)
    m[k:] = np.maximum(L[k:] - L[:-k], 0).mean(1)
    t = (np.arange(n) * H + W / 2 - W - k * H / 2) / SR
    o = []
    for i in np.argsort(-m):
        if m[i] < seuil:
            break
        if all(abs(t[i] - u) > ecart for u in o):
            o.append(t[i])
    return np.array(sorted(o))


def controle_aveugle(nom, x):
    """(libellé, demandé, attaque aveugle la plus proche, contrat ?) + part d'instants pris au hasard qui tomberaient à ±10 ms."""
    tp = attaques_aveugles(x)
    r = np.random.default_rng(1).uniform(0, len(x) / SR, 2000)
    hasard = np.mean(np.abs(tp[None] - r[:, None]).min(1) <= 0.010)
    return [(ev[1], ev[2], tp[int(np.argmin(np.abs(tp - ev[2])))], ev[4]) for ev in evenements().get(nom, []) if ev[0] == "A"], hasard


def ecrire_sons_md():
    kills = [os.path.join(SORTIE, "DL_Kill_%d.wav" % k) for k in range(1, 6)]
    serie = "(série incomplète)"
    if all(os.path.exists(p) for p in kills):
        xs = [bs.lire_wav(p) for p in kills]
        serie = ("sonie des 400 premières ms %s ; sonie du fichier entier %s ; RMS %s ; richesse %s"
                 % (" -> ".join("%.1f" % sonie(x[:N(0.4)]) for x in xs), " -> ".join("%.1f" % sonie(x) for x in xs),
                    " -> ".join("%.1f" % ws.stats(x)[1] for x in xs), " -> ".join(str(richesse(x)) for x in xs)))
    L = ["# Sons du Sheriff « DAWNLOTUS » (jardin de lotus à l'aube) — synthèse : audio/dawnlotus/dawnlotus_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement, aucune mélodie connue. Instants en secondes depuis le",
         "début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini, de deux façons : « à l'aveugle » (détecteur",
         "d'attaques qui ne connaît pas les instants demandés, mêmes réglages partout, lit ~2 ms trop tôt ; on prend l'attaque la",
         "plus proche) et « près de l'instant demandé » (bs.attaque, cherche seulement à ±15 ms : écart borné d'avance, à ne pas",
         "prendre comme preuve). Zones = début / maximum / fin de l'énergie (seuil 25 %), indicatives. « Repère",
         "interne » = pas un moment du contrat. Sonie = pondération K simplifiée (celle de Wyrmfire) ; richesse = nombre de tiers",
         "d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort. PNG : enveloppe + spectrogramme log 60 Hz-12 kHz, traits dorés = moments.", "",
         "## Pour caler et équilibrer",
         "- **Tir** : lancer la détonation licenciée, DL_Tir_Couche et DL_Tir_Meca au même instant (attaques à 0,000). DL_Tir_Couche est",
         "  déjà ≈ 8 dB sous une détonation normalisée : même Volume que la détonation. DL_Tir_Meca : même Volume que Basique / WF_Tir_Meca.",
         "- **Série de kills** : la montée est DANS les fichiers (%s) : même Volume pour" % serie,
         "  les 5. 6e et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06 / 1,09…).",
         "- **Finishers** : même Volume que ceux du Hollyquill / Wyrmfire ; le Spécial est déjà 1 dB au-dessus du normal.",
         "- **Gestes** : même Volume que les sons équivalents des autres skins. Animation accélérée : PlaybackSpeed dans le même rapport.", ""]
    ecarts = []
    i_ctrl = len(L)
    ctrl, hasards = [], []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = bs.lire_wav(chemin)
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre, bas = diagnostic(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (150 premières ms %.1f) ; sonie %.1f (400 premières ms %.1f) ; richesse %d ; "
                 "centre %d Hz ; < 200 Hz %.0f %% ; > 8 kHz %.2f %% ; > 10 kHz %.3f %%"
                 % (len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas, hf8, hf10))
        L.append("- référence de niveau : " + NIVEAUX[nom]["ref"])
        L.append("- " + DESCRIPTIONS[nom])
        lignes, ec = mesurer(nom, x)
        v, hasard = controle_aveugle(nom, x)
        ctrl += [abs(b - a) for _, a, b, c_ in v if c_]
        hasards.append(hasard)
        L += lignes
        ecarts += ec
        L.append("")
    if ctrl:
        L[i_ctrl:i_ctrl] = ["**Contrôle des instants à l'aveugle** : %d / %d attaques du contrat à ±10 ms (pire écart %.0f ms). Témoin : un instant pris"
                            % (sum(e <= 0.010 for e in ctrl), len(ctrl), 1000 * max(ctrl)),
                            "au hasard tomberait à ±10 ms d'une attaque dans %.0f %% des cas (sons denses : jusqu'à %.0f %%)."
                            % (100 * np.mean(hasards), 100 * max(hasards)), ""]
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


def image(x, chemin, marques=(), Lg=1400):
    """Enveloppe (haut) + spectrogramme log 60 Hz-12 kHz (bas) ; traits rouges = 0,1 s, dorés = moments du contrat."""
    H1, H2 = 150, 330
    img = np.zeros((H1 + H2, Lg, 3))
    n = len(x)
    for i, c in enumerate(np.array_split(np.abs(x), Lg)):
        a = int(min(1, c.max()) * (H1 / 2 - 2))
        r = int(min(1, np.sqrt(np.mean(c ** 2))) * (H1 / 2 - 2))
        img[H1 // 2 - a:H1 // 2 + a + 1, i] = (196, 98, 150)
        img[H1 // 2 - r:H1 // 2 + r + 1, i] = (255, 214, 226)
    fen = 2048
    w = np.hanning(fen)
    xp = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen)])
    f = 60 * (12000 / 60) ** np.linspace(1, 0, H2)
    idx = np.clip(f / (SR / fen), 0, fen // 2 - 1)
    i0 = idx.astype(int)
    fr = idx - i0
    for i in range(Lg):
        a = int(i * n / Lg)
        S = np.abs(np.fft.rfft(xp[a:a + fen] * w))
        v = np.clip((20 * np.log10(S[i0] * (1 - fr) + S[i0 + 1] * fr + 1e-6) + 25) / 72, 0, 1)
        img[H1:, i] = np.stack([v * 255, v ** 1.6 * 215, 50 * (1 - v) + v ** 0.8 * 150], 1)
    for k in range(int(n / SR * 10) + 1):
        xk = int(k * 0.1 * SR / n * Lg)
        if xk < Lg:
            img[H1 - (26 if k % 10 == 0 else 10):H1, xk] = (255, 90, 60)
    for t in marques:
        xk = int(t * SR / n * Lg)
        if xk < Lg:
            img[:H1:2, xk] = (255, 205, 90)
            img[H1::4, xk] = (255, 205, 90)
    ws.ecrire_png(chemin, img)


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        marques = [e[2] for e in evenements().get(nom, []) if e[0] in "AM" and e[4]] + \
                  [t for e in evenements().get(nom, []) if e[0] == "Z" for t in (e[2], e[3])]
        image(x, os.path.join(SORTIE, nom + ".png"), marques)
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre, bas = diagnostic(x)
        print("%-21s %.2f s crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f rich %2d centre %4d <200 %2.0f%% >8k %.2f%% >10k %.3f%% "
              "bords %.4f/%.4f limiteur %.1f dB" % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas,
                                                 hf8, hf10, abs(x[0]), abs(x[-1]), DRIVE.get(nom, 0.0)))
        if "--couches" in sys.argv:
            print(MIXES[nom].rapport())
    for nom, lib, t, tm, contrat in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (demandé %.3f s)%s" % (nom, lib, tm, t, "" if contrat else " [interne]"))
    print("SONS.md écrit.")
