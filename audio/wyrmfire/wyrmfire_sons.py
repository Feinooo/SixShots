# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « WYRMFIRE » (revolver dragon, MYTHIC) : TOUS ses sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste.
Outils : audio/watergun_sons.py (ws) et audio/basique_sons.py (bs), importés tels quels (jamais modifiés).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/wyrmfire/wyrmfire_sons.py [noms...] [--couches]

Sortie (ici, dans audio/wyrmfire/) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme)
+ SONS.md (durée, instants MESURÉS des transitoires comparés aux moments du contrat, crête, RMS, référence de niveau),
réécrit à chaque lancement à partir de tous les .wav présents (on peut ne refaire qu'un son).
--couches : affiche la part d'énergie de chaque couche (pour équilibrer).

Direction : docs/wyrmfire/DIRECTION_ARTISTIQUE.md §4 ; moments : docs/wyrmfire/CONTRAT_SONS.md (tables en
MAJUSCULES ci-dessous : changer les deux ensemble). Rien du bundle HOLLYQUILL (ni grelot, ni cloche de cristal,
ni boîte à musique, ni neige, ni glace) : feu, forge, pierre et os, le dragon, tambours de guerre et gong.

Chaque timbre est un modèle physique simple :
  - feu qui GRONDE : souffle turbulent bas-médium (corps 55-750 Hz, pente douce jusqu'à 3,6 kHz) dont l'intensité
    fluctue en log (houle lente + langues de flamme 3-18 Hz, bandes décorrélées) + grondement 30-110 Hz ;
    « fwoomp » d'embrasement = coup de pression grave + souffle dont la bande S'OUVRE (300 Hz -> 2,5-3,2 kHz) puis
    se referme ; crépitement = événements de Poisson très inégaux, chacun une petite fracture (1 à 3 micro-clics),
    3 tailles (grains, craquements, braises qui pètent avec un petit corps qui sonne) ; grésillement = flux dense de
    micro-clics aigus ; vapeur = bruit large (1,1-8,8 kHz) qui siffle doucement autour de 3,4 kHz ;
  - forge : enclume = modes inharmoniques d'acier massif accordés (le plus grave sur la note) + marteau + masse ;
    tambour de guerre = membrane (rapports de Bessel 1 / 1,59 / 2,14 ...) dont la hauteur retombe après le coup
    (tension), peau qui claque, fût, air poussé ; gong = cœur sombre (ré) + nuée de 70 partiels dont les aigus
    « fleurissent » après le coup ;
  - pierre et os : mâchoire = dents d'ivoire (2 chocs à 1,5-3 ms) + os qui sonne court + bronze ; craquement de
    pierre / charbon = fracture sèche + fractures secondaires dispersées + crunch + masse ; écailles qui raclent =
    stick-slip sur de petites plaques d'obsidienne ; grincement de mâchoire = stick-slip de la charnière dont la
    cadence glisse (le bronze et l'os sonnent à chaque accroc) ; lave qui bouillonne = grosses bulles visqueuses
    (70-210 Hz qui montent) qui crèvent ;
  - le dragon : source glottique (impulsions de Rosenberg dérivées) très grave, jitter (dérive au hasard), shimmer,
    SOUS-HARMONIQUES (une impulsion sur deux plus faible et décalée = doublement de période), rugosité (modulation
    irrégulière 14-46 Hz), chaos au sommet du rugissement, souffle d'aspiration pulsé par la glotte + turbulence,
    le tout passé dans un conduit vocal de grande taille (formants 135 / 250-550 / 620-950 / 1200-1500 / 2100 / 3200
    Hz qui bougent avec l'ouverture de la gueule), saturation douce (grain).
Gamme : ré phrygien (ré mi♭ fa sol la si♭ do) : enclumes des kills ré -> fa -> sol -> la, gong et tambours en ré,
6 cartouches de la recharge ré mi♭ fa sol la si♭. Rien au-dessus de ~9 kHz. Une graine par élément (reproductible).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans audio/__pycache__ (on ne touche qu'à audio/wyrmfire)
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("basique_sons", os.path.join(AUDIO, "basique_sons.py"))
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)
ws = bs.ws                               # le même module d'outils que bs (même hasard)

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps, resonance = bs.etincelle, bs.mat, bs.corps, bs.resonance
SORTIE = ICI


# ============================================================ outils
def graine(g):
    """Remet le hasard à une graine fixe (ws.bruit, bs.resonance et nos fonctions puisent tous dans ws.rng)."""
    bs.graine(g)


def R():
    return ws.rng


def N(d):
    return int(round(d * SR))


def db(v):
    return 20 * np.log10(v + 1e-12)


_DEMI = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    """'D6' -> 1174,7 Hz ; 'Eb6', 'Bb5' : bémols ; 'F#4' : dièse (la 440)."""
    acc = nom[1:-1]
    k = _DEMI[nom[0]] + acc.count("#") - acc.count("b") + 12 * (int(nom[-1]) - 4)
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
    """x ramené à un RMS de 1 (pour mélanger des sources de crêtes très différentes : impulsions contre bruit)."""
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


def profil(d, fn):
    return fn(np.linspace(0, 1, N(d)))


def modes_ir(fs, decs, amps, d, battement=0.0, jumeau=0.5, fmax=8600.0):
    """Réponse d'un objet frappé : sinus amortis (phase au hasard), chacun doublé d'un jumeau désaccordé."""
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


def impulsions(lam, puiss=1.3):
    """Flux de micro-impulsions (Poisson inhomogène : densité lam par seconde, un tableau), amplitudes très inégales."""
    n = len(lam)
    out = np.zeros(n)
    tot = float(np.sum(lam))
    if tot <= 0:
        return out
    k = int(R().poisson(tot / SR))
    if k == 0:
        return out
    idx = R().choice(n, k, p=lam / tot)
    np.add.at(out, idx, R().exponential(1.0, k) ** puiss * R().choice([-1.0, 1.0], k))
    return out


class Mix:
    """Une piste : on y pose les couches (comme ws.poser) en gardant la trace de chacune (ligne du code, instant, gain,
    crête, énergie totale et énergie des 150 premières ms) : c'est ce qui sert à équilibrer (option --couches)."""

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
        lignes = []
        for ligne, t0, gain, pk, en, en150 in sorted(self.couches, key=lambda c: -c[4]):
            lignes.append("    l.%4d  t=%.3f  gain %.3f  crête %6.1f dB  énergie %5.1f %%  (150 ms : %5.1f %%)"
                          % (ligne, t0, gain, db(pk / crete), 100 * en / e, 100 * en150 / e150))
        return "\n".join(lignes)


def env_bande(x, bande_):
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


def caler_sommet(y, t, bande_=(200, 1600)):
    """Décale un souffle pour que le sommet PERÇU (enveloppe lissée 20 ms dans la bande) tombe à t."""
    pad = N(0.02)
    e = lisse(env_bande(np.concatenate([np.zeros(pad), y]), bande_), 0.02)
    dt = t - (np.argmax(e) - pad) / SR
    k = N(abs(dt))
    if k == 0:
        return y
    if dt > 0:
        return np.concatenate([np.zeros(k), y])[:len(y)]
    return np.concatenate([y[k:], np.zeros(k)])


def decalage(y, bande_=None, avant=0.012, apres=0.020):
    """Décalage (s) à ajouter à l'instant où l'on pose y pour que son attaque MESURÉE (même mesure qu'à la
    vérification : bs.attaque dans la bande, passage à 30 % de la montée) tombe pile sur cet instant (une attaque
    grave et ronde ne se « lit » que quelques ms après le début du son)."""
    P = N(0.02)
    xp = np.concatenate([np.zeros(P), y])
    tm, _ = bs.attaque(xp, env_bande(xp, bande_), P / SR, avant, apres, True)
    return -(tm - P / SR)


def souffle_cale(d, f0, f1, f2, pic, g, corps_grave=0.25, raideur=12.0):
    """Souffle de geste de bs (bande qui monte puis redescend), enveloppe recalée sur une cloche qui culmine à
    pic x d (3 corrections), puis décalé pour que le maximum mesuré tombe pile."""
    x = bs.souffle_geste(d, f0, f1, f2, pic, g, corps_grave)
    n = len(x)
    cible = forme_cloche(n, pic, raideur)
    for _ in range(3):
        e = lisse(env_bande(x, (150, 4000)), 0.02)
        gain = np.clip(cible / (e / (e.max() + 1e-12) + 1e-3), 0, 4)
        x = x * lisse(gain, 0.008)
    return norm(caler_sommet(x, pic * d, (150, 4000)))


# ============================================================ LE FEU
def flammes(g, d, prof=None, lo=70.0, hi=750.0, clair=0.35, grave=0.3, vif=1.0, f_haut=3600.0, houle_=0.40):
    """Le feu qui GRONDE (pas un bruit blanc) : corps turbulent lo-hi Hz (pentes douces), un peu de clair au-dessus
    (jusqu'à f_haut), grondement 30-110 Hz dessous ; chaque bande fluctue à sa façon, en log : houle lente
    (< 2,5 Hz) + langues de flamme (3-18 Hz) : des bouffées irrégulières, pas une vibration."""
    graine(g)
    n = N(d)
    corps_ = bande(bruit(d), lo, hi, 0.5)
    haut = bande(bruit(d), hi * 0.85, f_haut, 0.4)
    sous = bande(bruit(d), 30, 110, 0.35)
    houle = mod_lente(d, 2.5)
    l1 = mod_lente(d, 14.0, 3.0)
    l2 = mod_lente(d, 18.0, 4.0)
    rond = mod_lente(d, 5.0)
    x = (rms1(corps_ * np.exp(houle_ * houle + 0.60 * vif * l1))
         + clair * rms1(haut * np.exp(houle_ * houle + 0.80 * vif * l2))
         + grave * rms1(sous * np.exp(0.35 * rond)))
    if prof is None:
        t = np.arange(n) / SR
        prof = np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.03, 0, 1)
    return norm(x * prof[:n])


def _noyau(lo, hi, dec, d):
    return norm(bande(bruit(d), lo, hi, 0.3) * env(N(d), 0.00004, dec))


BRAISE = ([640, 1010, 1580, 2270], [0.0075, 0.0055, 0.004, 0.003], [1.0, 0.8, 0.5, 0.3])   # le petit corps d'une braise


def crepitement(g, d, densite, taille=1.0, clair=1.0, pops=0.12, sous_clics=0.6):
    """Crépitement de braises : événements de Poisson (densite : nombre/s, ou tableau par échantillon), amplitudes très
    inégales ; chaque craquement = 1 à 3 micro-clics serrés (la fracture se propage) ; 3 tailles : braises qui pètent
    (choc 0,35-3,2 kHz + petit corps qui sonne), craquements (1,1-6,5 kHz), grains vifs (2,4-8,2 kHz) ; 3 variantes
    de timbre par taille."""
    graine(g)
    n = N(d)
    lam = np.full(n, float(densite)) if np.ndim(densite) == 0 else np.asarray(densite, float)[:n]
    if len(lam) < n:
        lam = np.concatenate([lam, np.zeros(n - len(lam))])
    tot = lam.sum()
    if tot <= 0:
        return piste(d)
    k = int(R().poisson(tot / SR))
    if k == 0:
        return piste(d)
    idx = R().choice(n, k, p=lam / tot)
    amp = np.minimum(R().exponential(1.0, k) ** 1.5, 4.0) * (lam[idx] / lam.max()) ** 0.3
    classe = R().random(k)
    var = R().integers(0, 3, k)
    pistes = np.zeros((3, 3, n))
    for i, a, c, v in zip(idx, amp, classe, var):
        cl = 0 if c < pops else (1 if c < pops + 0.42 else 2)
        pistes[cl, v, i] += a * R().choice([-1.0, 1.0])
        if R().random() < sous_clics:
            for _ in range(int(R().integers(1, 3))):
                j = i + N(R().uniform(0.0003, 0.0035))
                if j < n:
                    pistes[cl, v, j] += a * R().uniform(0.25, 0.7) * R().choice([-1.0, 1.0])
    out = np.zeros(n)
    gains = (1.25 * taille, 1.0, 0.55)
    for cl in range(3):
        for v in range(3):
            if not pistes[cl, v].any():
                continue
            if cl == 0:
                ker = _noyau(350, 3200, 0.0016, 0.014)
                ker[:N(0.012)] += 0.7 * norm(modes_ir([f * R().uniform(0.85, 1.2) for f in BRAISE[0]], BRAISE[1],
                                                      BRAISE[2], 0.012))
            elif cl == 1:
                ker = _noyau(1100 * clair, 6500, 0.0007, 0.006)
            else:
                ker = _noyau(2400 * clair, 8200, 0.00035, 0.004)
            out += gains[cl] * convol(pistes[cl, v], norm(ker))[:n]
    return norm(out)


def gresillement(g, d, prof=None, densite=5000.0, lo=2300.0, hi=7800.0):
    """Grésillement (métal brûlant, graisse, braise mouillée) : flux très dense de micro-clics aigus + fin souffle."""
    graine(g)
    n = N(d)
    p = np.ones(n) if prof is None else np.asarray(prof)[:n]
    x = bande(impulsions(np.full(n, densite) * p, 1.2), lo, hi, 0.3)
    h = bande(bruit(d), lo * 1.1, hi, 0.4) * np.exp(0.35 * mod_lente(d, 40.0, 8.0)) * p
    return norm(norm(x) + 0.3 * norm(h))


def braise(g, grave=1.0, gres=0.18):
    """Une braise qui pète : craquement sec (2 micro-clics en 0,6-1,8 ms), petit corps qui sonne (« pok »), chunk,
    fine traînée de grésillement."""
    graine(g)
    d = 0.14
    out = piste(d)
    poser(out, etincelle(900, 8000, 0.0004), 0, 1.0)
    poser(out, etincelle(1500, 8000, 0.0003), R().uniform(0.0006, 0.0018), 0.6)
    poser(out, norm(modes_ir([f * grave * R().uniform(0.9, 1.1) for f in BRAISE[0]], BRAISE[1], BRAISE[2], 0.03)),
          0.0002, 0.55)
    poser(out, mat(300, 1800, 0.003, 0.03), 0, 0.4)
    n = N(0.1)
    poser(out, gresillement(g + 1, 0.1, np.exp(-np.arange(n) / SR / 0.025), 4000), 0.004, gres)
    return norm(out)


def gerbe_etincelles(g, d=0.5, force=1.0, t_dec=0.12, clair=1.25):
    """Gerbe d'étincelles / de braises (coup de marteau, secousse) : salve dense de grains vifs dès 0, qui s'éclaircit
    et retombe (t_dec), + grésillement."""
    n = N(d)
    t = np.arange(n) / SR
    lam = 1400 * force * np.exp(-t / t_dec) * np.clip(t / 0.003, 0, 1) + 12
    x = crepitement(g, d, lam, taille=0.35, clair=clair, pops=0.05)
    x = norm(x) + 0.25 * gresillement(g + 1, d, np.exp(-t / (t_dec * 1.3)))
    poser(x, etincelle(1500, 8500, 0.0004), 0, 0.9)
    return norm(x * np.clip((d - t) / 0.03, 0, 1))


def fwoomp(g, d=0.7, ouvre=0.06, f_haut=2400.0, queue=0.15, pression=1.0, grave=1.0, roule=0.5):
    """« FWOOMP » d'embrasement : la pression (coup grave 87 -> 42 Hz qui pousse, attaque 3 ms) ; le souffle dont la
    bande S'OUVRE (haut de bande 300 Hz -> f_haut en « ouvre » s, puis se referme vers 650 Hz) et fluctue ; le front
    de flamme (petit « pff » médium très court : le coup reste lisible) ; le feu qui roule ensuite."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    fp = (52 + 58 * np.exp(-t / 0.05)) * grave
    p = np.sin(2 * np.pi * np.cumsum(fp) / SR) * (1 - np.exp(-t / 0.0015)) * np.exp(-t / 0.12)

    def haut(tt):
        if tt < ouvre:
            return 300 * (f_haut / 300) ** max(tt / ouvre, 0.0)
        return f_haut * (650 / f_haut) ** min((tt - ouvre) / (0.5 * d), 1.0)
    s = filtre_mobile(bruit(d), lambda tt: 55.0, haut, 0.4)
    e = (1 - np.exp(-t / 0.002)) * np.exp(-np.maximum(t - ouvre * 0.7, 0) / queue)
    s = s * e * np.exp(0.3 * mod_lente(d, 14.0, 3.0))
    a = bande(bruit(d), 200, 3000, 0.35) * env(n, 0.0003, 0.008)
    out = pression * norm(p) + 1.1 * norm(s) + 0.6 * norm(a)
    if roule:
        pr = np.clip((t - ouvre * 0.5) / (ouvre + 0.02), 0, 1) * np.exp(-np.maximum(t - ouvre, 0) / (queue * 1.6))
        pr *= np.clip((d - t) / 0.03, 0, 1)
        out += roule * flammes(g + 1, d, pr, clair=0.3, grave=0.4)
    return norm(out)


def vapeur(g, d, att=0.006, dec=0.12, tenue=0.0, lo=1100.0, hi=8800.0, sifflet=0.15, f_sif=3400.0, corps_=0.25,
           prof=None):
    """Jet de vapeur : bruit large (lo-hi) qui siffle doucement (bande étroite autour de f_sif), turbulence rapide (le
    jet crachote), un peu de corps médium (la pression) ; rien au-dessus de 9 kHz."""
    graine(g)
    n = N(d)
    x = norm(bande(bruit(d), lo, hi, 0.3)) * np.exp(0.25 * mod_lente(d, 60.0, 15.0))
    x += sifflet * norm(bande(bruit(d), f_sif * 0.95, f_sif * 1.05, 0.05)) * np.exp(0.3 * mod_lente(d, 6.0))
    x += corps_ * norm(bande(bruit(d), 250, 1300, 0.35))
    e = env(n, att, dec, tenue) if prof is None else np.asarray(prof)[:n]
    return norm(x * e * np.clip((d - np.arange(n) / SR) / 0.02, 0, 1))


def grondement(g, d, prof=None, lo=30.0, hi=140.0, medium=0.35):
    """Grondement grave (lave, sol, gorge du dragon) : bruit 30-140 Hz qui fluctue lentement + un peu de médium-grave
    (140-420 Hz) pour les petits haut-parleurs."""
    graine(g)
    n = N(d)
    x = norm(bande(bruit(d), lo, hi, 0.35) * np.exp(0.35 * mod_lente(d, 3.0)))
    x += medium * norm(bande(bruit(d), hi, hi * 3, 0.4) * np.exp(0.4 * mod_lente(d, 6.0)))
    t = np.arange(n) / SR
    p = np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.05, 0, 1) if prof is None else np.asarray(prof)[:n]
    return norm(x * p)


def vent(g, d, prof=None):
    """Vent léger (l'air chaud qui monte et emporte les braises) : bande 320-1800 Hz qui ondule lentement."""
    graine(g)
    n = N(d)
    v = filtre_mobile(bruit(d), lambda tt: 320 + 120 * np.sin(2 * np.pi * 0.8 * tt),
                      lambda tt: 1300 + 450 * np.sin(2 * np.pi * 0.8 * tt + 0.9), 0.4)
    v = v * np.exp(0.35 * mod_lente(d, 2.0))
    t = np.arange(n) / SR
    p = np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.1, 0, 1) if prof is None else np.asarray(prof)[:n]
    return norm(v * p)


def fff(g, d=0.22):
    """Petit « fff » d'embrasement (un œil qui s'allume) : bande qui s'ouvre (700 -> 3,8 kHz en 25 ms) et retombe,
    quelques grains, une pointe de poids."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR

    def haut(tt):
        if tt < 0.025:
            return 700 * (3800 / 700) ** max(tt / 0.025, 0.0)
        return 3800 * (1200 / 3800) ** min((tt - 0.025) / 0.15, 1.0)
    s = filtre_mobile(bruit(d), lambda tt: 250.0, haut, 0.35)
    e = (1 - np.exp(-t / 0.003)) * np.exp(-np.maximum(t - 0.015, 0) / 0.06)
    out = norm(s * e)
    out += 0.25 * crepitement(g + 1, d, 160 * np.exp(-t / 0.08), taille=0.3, clair=1.2)
    poser(out, corps(140, 70, 0.02, 0.1), 0, 0.22)
    return norm(out * np.clip((d - t) / 0.02, 0, 1))


def pff(g, d):
    """La gueule crachote (tir à vide) : « pff-pf-pf-pf » étouffé (4 bouffées molles, bande 140-1600 Hz + un peu de
    bas)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    e = np.zeros(n)
    for t0, a in ((0.0, 1.0), (0.06, 0.65), (0.13, 0.5), (0.20, 0.38)):
        e += a * (t >= t0) * np.clip((t - t0) / 0.006, 0, 1) * np.exp(-np.maximum(t - t0 - 0.006, 0) / 0.035)
    out = norm(bande(bruit(d), 140, 1600, 0.4) * e) + 0.3 * norm(bande(bruit(d), 50, 160, 0.3) * e)
    return norm(out * np.clip((d - t) / 0.02, 0, 1))


# ============================================================ LA FORGE
ENCLUME = ([1.0, 1.506, 2.174, 2.683, 3.331, 3.942, 4.715, 5.618],     # acier massif : modes inharmoniques
           [0.50, 0.40, 0.30, 0.24, 0.17, 0.13, 0.09, 0.065],
           [1.0, 0.62, 0.85, 0.45, 0.55, 0.32, 0.28, 0.18])
MARTEAU = ([2950, 4130, 5370], [0.012, 0.008, 0.006], [1.0, 0.6, 0.4])


def enclume(g, f, d=0.7, eclat=1.0, masse=1.0):
    """Coup de marteau sur l'enclume : choc du marteau (tic + ses modes), l'acier massif qui sonne longtemps (modes
    inharmoniques, le plus grave sur f, jumeaux qui frémissent), « chunk » et masse grave ; plafond 8,6 kHz."""
    graine(g)
    out = piste(d)
    fs, decs, amps = ENCLUME
    k = sum(1 for r in fs if f * r < 8600)
    pieces = ([f * r for r in fs[:k]], decs[:k], amps[:k])
    poser(out, etincelle(1400, 9500, 0.0004), 0, 0.9 * eclat)
    poser(out, resonance(pieces, d, 1.0, 0.0, battement=0.0025, excit=0.0002), 0.0002, 1.0)
    poser(out, resonance(MARTEAU, 0.05, excit=0.0002), 0.0003, 0.25 * eclat)
    poser(out, mat(260, 2400, 0.005), 0, 0.55 * masse)
    poser(out, corps(320, 140, 0.02, 0.15), 0, 0.5 * masse)
    return norm(out)


MEMBRANE = ([1.0, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501],    # membrane circulaire (Bessel)
            [1.0, 0.55, 0.36, 0.30, 0.22, 0.18, 0.15, 0.12],          # multiplicateurs d'amortissement
            [1.0, 0.60, 0.42, 0.30, 0.24, 0.17, 0.12, 0.09])


def tambour(g, f0=73.4, d=0.9, dec=0.40, peau=1.0, glisse=0.3, air=0.35, bois=0.0, fond=1.0):
    """Tambour de guerre grave : membrane (modes de Bessel) dont la hauteur retombe juste après le coup (la tension
    de la peau), peau qui claque (attaque), le fût (bois 170-520 Hz), l'air poussé (40-160 Hz) ; bois : le claquement
    sec de la mailloche sur le cerclage (600-2500 Hz) ; fond : poids du mode fondamental."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for j, (r, kd, a) in enumerate(zip(*MEMBRANE)):
        a = a * (fond if j == 0 else 1.0)
        fr = f0 * r * (1 + glisse * np.exp(-t / 0.035))
        x += a * np.sin(2 * np.pi * np.cumsum(fr) / SR + R().random() * 0.5) * np.exp(-t / (dec * kd))
    x = norm(x * (1 - np.exp(-t / 0.0012)))
    x += peau * 0.55 * norm(bande(bruit(d), 140, 2800, 0.35) * env(n, 0.0002, 0.010))
    x += 0.30 * norm(bande(bruit(d), 170, 520, 0.3) * env(n, 0.001, 0.045))
    x += air * norm(bande(bruit(d), 40, 160, 0.3) * env(n, 0.002, 0.12))
    if bois:
        x += bois * norm(bande(bruit(d), 600, 2500, 0.3) * env(n, 0.0001, 0.004))
        x += 0.5 * bois * norm(modes_ir([830, 1370, 2110], [0.012, 0.008, 0.005], [1.0, 0.6, 0.35], d))
    return norm(x * np.clip((d - t) / 0.03, 0, 1))


def gong(g, f0=146.8, d=1.8, eclat=1.0, n_nuee=70, coeur_=1.0):
    """Gong de guerre (tam-tam) : un cœur sombre (f0 et ses premiers modes, presque immobiles), puis une nuée de
    partiels inharmoniques 220 Hz-5,5 kHz dont les aigus FLEURISSENT après le coup (montée de 50 à 400 ms : le
    métal transfère son énergie vers l'aigu) avant de s'éteindre ; coup de mailloche feutrée."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for r, dc, a in zip([1.0, 1.505, 2.02, 2.51, 3.03], [1.3, 0.95, 0.75, 0.58, 0.46], [1.0, 0.6, 0.45, 0.3, 0.2]):
        fr = f0 * r * (1 + R().uniform(-0.003, 0.003))
        x += a * np.sin(2 * np.pi * fr * t + R().random() * 6.283) * np.exp(-t / dc)
        x += 0.4 * a * np.sin(2 * np.pi * fr * 1.0035 * t + R().random() * 6.283) * np.exp(-t / dc)
    nuee = np.zeros(n)
    for _ in range(n_nuee):
        fk = float(np.exp(R().uniform(np.log(220), np.log(5500))))
        u = np.log(fk / 220) / np.log(25)
        monte = 0.05 + 0.35 * u
        dc = R().uniform(0.35, 1.0) * (1.5 - 0.9 * u)
        a = R().uniform(0.3, 1.0) * (fk / 220) ** -0.45
        nuee += a * np.sin(2 * np.pi * fk * t + R().random() * 6.283) * (1 - np.exp(-t / monte)) * np.exp(-t / dc)
    x = coeur_ * norm(x) + 0.55 * eclat * norm(nuee)
    x += 0.45 * norm(bande(bruit(d), 80, 1200, 0.35) * env(n, 0.0008, 0.015))
    x *= (1 - np.exp(-t / 0.002)) * np.clip((d - t) / 0.05, 0, 1)
    return norm(x)


# ============================================================ PIERRE ET OS (le revolver d'obsidienne et de bronze)
CARC_WF = ([588, 913, 1342, 1897, 2560, 3390],                  # obsidienne (peu métal) : sonne court et sombre
           [0.034, 0.029, 0.023, 0.017, 0.013, 0.0095], [0.75, 1.0, 0.85, 0.65, 0.45, 0.3])
BRONZE_WF = ([1012, 1597, 2283, 3105, 4127],                    # bronze ancien : griffe, bagues, bord des chambres
             [0.085, 0.066, 0.049, 0.034, 0.022], [0.8, 1.0, 0.75, 0.5, 0.3])
ACIER_WF = ([2690, 3720, 4880, 6010], [0.010, 0.0076, 0.0056, 0.0041], [1.0, 0.85, 0.6, 0.4])   # acier bleui
PETITES_WF = ([3210, 4390, 5560], [0.0055, 0.0042, 0.0031], [1.0, 0.75, 0.5])
BARIL_WF = ([1180, 1834, 2571, 3420, 4610], [0.040, 0.031, 0.024, 0.017, 0.011], [0.8, 1.0, 0.8, 0.55, 0.35])
OS = ([1420, 2260, 3180, 4410, 5620], [0.009, 0.0066, 0.0048, 0.0034, 0.0025], [1.0, 0.85, 0.6, 0.4, 0.25])
PIERRE = ([540, 880, 1330, 1960, 2710, 3600], [0.010, 0.008, 0.006, 0.0045, 0.0034, 0.0025],
          [0.8, 1.0, 0.85, 0.6, 0.4, 0.25])
ECAILLE = ([1650, 2480, 3370, 4520], [0.0042, 0.0032, 0.0025, 0.002], [1.0, 0.8, 0.6, 0.4])


def machoire(g, grave=1.0, metal=0.5, d=0.3, masse=1.0):
    """La mâchoire qui CLAQUE : les dents d'ivoire se rencontrent (2 chocs, haut et bas, à 1,5-3 ms), l'os sonne
    court (« clok »), le bronze de la mâchoire résonne un peu, chunk et poids (la tête est lourde)."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1200, 9000, 0.0005), 0, 1.0)
    poser(out, resonance(OS, 0.06, 1.0, excit=0.0003, hauteur=grave), 0.0002, 0.9)
    t2 = R().uniform(0.0015, 0.003)
    poser(out, etincelle(1500, 8000, 0.0004), t2, 0.55)
    poser(out, resonance(OS, 0.05, 0.8, hauteur=grave * 1.07), t2, 0.45)
    poser(out, resonance(BRONZE_WF, d, 0.7, -0.1, hauteur=grave), 0.0005, 0.32 * metal)
    poser(out, mat(250, 1800, 0.006), 0, 0.55)
    poser(out, corps(190 * grave, 85 * grave, 0.022, 0.15), 0, 0.5 * masse)
    return norm(out)


def craquement(g, n_frac=8, etale=0.06, grave=1.0, d=0.45, masse=0.6, clair=1.0):
    """Pierre / charbon qui craque : fracture principale très sèche (3 chocs en 2,5 ms), corps de pierre court,
    crunch médium, masse grave ; puis fractures secondaires dispersées (etale s), de plus en plus petites."""
    graine(g)
    out = piste(d)
    for dt, a in ((0.0, 1.0), (R().uniform(0.0006, 0.0012), 0.7), (R().uniform(0.0015, 0.0025), 0.45)):
        poser(out, etincelle(500 * grave * clair, 9000, 0.0004), dt, a)
    poser(out, resonance(PIERRE, 0.08, 1.0, battement=0.0, excit=0.0003, hauteur=grave), 0.0002, 0.75)
    poser(out, mat(180 * grave, 2600, 0.008), 0, 0.6)
    poser(out, corps(130 * grave, 60 * grave, 0.03, 0.2), 0, masse)
    for i in range(n_frac):
        tf = min(R().exponential(etale * 0.45), etale * 1.5) + 0.004
        a = R().uniform(0.25, 0.7) * (1 - 0.6 * i / max(n_frac, 1))
        poser(out, etincelle(700 * clair, 8500, 0.0003), tf, 0.8 * a)
        poser(out, resonance(PIERRE, 0.04, 0.6, hauteur=grave * R().uniform(0.85, 1.3)), tf + 0.0002, 0.5 * a)
    return norm(out)


def raclement(g, d, prof=None, densite=2200.0, vagues=7.0):
    """Écailles d'obsidienne qui raclent : stick-slip (accrocs au hasard) qui fait sonner de petites plaques de pierre
    vitreuse (1,6-4,5 kHz, très amorties) + frottement ; en vagues (une rangée d'écailles après l'autre)."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, 0.5, 3.0) if prof is None else np.asarray(prof)[:n]
    vag = 0.5 + 0.5 * np.abs(np.sin(np.pi * np.cumsum(vagues * (1 + 0.3 * mod_lente(d, 3.0))) / SR))
    imp = impulsions(densite * p * vag, 1.3)
    x = convol(imp, modes_ir(*ECAILLE, 0.02))[:n]
    fr = bande(bruit(d), 700, 4500, 0.35) * p * vag
    return norm(norm(x) + 0.4 * norm(fr))


def grincement(g, d, f_a=28.0, f_b=60.0, grave=1.0, attaque=1.0):
    """La mâchoire qui s'ouvre : stick-slip de la charnière (accrocs dont la cadence glisse f_a -> f_b Hz,
    irréguliers) qui font sonner le bronze et l'os (modes 520-2400 Hz) : un grincement grave, pas un bip. Le premier
    accroc est franc (la gueule se décolle)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    rate = f_a * (f_b / f_a) ** (t / d) * np.exp(0.15 * mod_lente(d, 8.0))
    ph = np.cumsum(rate) / SR + 0.999
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0] + 1
    p = np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.04, 0, 1)
    ex = np.zeros(n)
    ex[idx] = R().exponential(1.0, len(idx)) ** 0.7 * (0.6 + 0.4 * R().random(len(idx)))
    if len(idx):
        ex[idx[0]] = 2.2 * attaque
    ex[0] = 2.2 * attaque
    ir = modes_ir([520 * grave, 845 * grave, 1290 * grave, 1760 * grave, 2380 * grave],
                  [0.03, 0.022, 0.016, 0.012, 0.009], [0.8, 1.0, 0.8, 0.55, 0.35], 0.1, battement=0.004)
    x = convol(ex, ir)[:n] * np.maximum(p, (t < 0.012))
    x = norm(x) + 0.15 * norm(bande(bruit(d), 400, 3000, 0.35) * p)
    return norm(x * np.clip((d - t) / 0.03, 0, 1))


def bulles_lave(g, d, n=12, f_lo=70.0, f_hi=210.0):
    """La lave qui bouillonne : grosses bulles visqueuses (sinus grave qui monte en gonflant : 70-210 Hz) qui crèvent
    (« plop » : petit claquement 250-2200 Hz + coup grave)."""
    graine(g)
    out = piste(d)
    for _ in range(n):
        L = R().uniform(0.07, 0.18)
        tb = R().uniform(0, max(d - L - 0.02, 0.01))
        f0 = float(np.exp(R().uniform(np.log(f_lo), np.log(f_hi))))
        tt = T(L)
        f = f0 * (1 + 0.8 * (tt / L) ** 1.5)
        ph = 2 * np.pi * np.cumsum(f) / SR
        bub = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * np.clip(tt / L, 0, 1)) ** 0.6
        a = R().uniform(0.4, 1.0)
        poser(out, bub, tb, 0.8 * a)
        poser(out, norm(bande(bruit(0.03), 250, 2200, 0.3) * env(N(0.03), 0.0002, 0.003)), tb + L - 0.004, 0.45 * a)
        poser(out, corps(f0 * 1.6, f0 * 0.8, 0.012, 0.06), tb + L - 0.004, 0.35 * a)
    return norm(out)


def debris(g, d, n=14, grave=1.0):
    """Débris de roche qui retombent : chocs sourds (chunk + masse + pierre qui sonne court), denses au début."""
    graine(g)
    out = piste(d)
    for _ in range(n):
        tb = R().random() ** 1.3 * (d - 0.12)
        a = R().uniform(0.3, 1.0)
        poser(out, mat(130 * grave, 1500, R().uniform(0.006, 0.014), 0.06, 0.0008), tb, a)
        poser(out, corps(R().uniform(110, 170) * grave, 60 * grave, 0.02, 0.1), tb, 0.5 * a)
        poser(out, resonance(PIERRE, 0.04, 0.5, hauteur=R().uniform(0.8, 1.3)), tb + 0.0003, 0.35 * a)
    return norm(out)


def effondrement(g, d=1.1):
    """Il S'EFFONDRE en cendres : craquement friable (le charbon s'émiette), coup sourd (la masse touche le sol),
    souffle (nuage de cendres : bande qui se referme), cendres qui coulent et retombent (grains)."""
    graine(g)
    out = piste(d)
    n = N(d)
    t = np.arange(n) / SR
    poser(out, craquement(g + 1, n_frac=12, etale=0.12, grave=1.15, masse=0.3, d=0.4), 0, 0.85)
    poser(out, ws.coup_sourd(115, 50, 0.45, 0.09), 0.004, 0.7)
    poser(out, mat(90, 900, 0.03, 0.2, 0.002), 0.008, 0.6)
    graine(g + 2)
    s = filtre_mobile(bruit(d), lambda tt: 120.0, lambda tt: 2200 * (700 / 2200) ** min(max(tt, 0) / 0.6, 1.0), 0.4)
    poser(out, norm(s * env(n, 0.02, 0.28)), 0.005, 0.55)
    lam = 2500 * np.exp(-t / 0.18) + 300 * np.exp(-t / 0.6)
    poser(out, crepitement(g + 3, d, lam, taille=0.3, clair=0.7, pops=0.0), 0.01, 0.35)
    return norm(out * np.clip((d - t) / 0.05, 0, 1))


def coeur(g, force=1.0):
    """Un battement de cœur de dragon : coup très grave et mat (sinus 68 -> 38 Hz) + son harmonique (pour les petits
    haut-parleurs) + chair (bruit 50-320 Hz) + petite claque mate du muscle. Aucune résonance métallique."""
    graine(g)
    d = 0.35
    n = N(d)
    t = np.arange(n) / SR
    f = 38 + 30 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.075)
    s2 = np.sin(2 * np.pi * np.cumsum(2.1 * f) / SR) * (1 - np.exp(-t / 0.0015)) * np.exp(-t / 0.04)
    x = 0.7 * norm(s) + 0.45 * norm(s2)
    x += 0.55 * norm(bande(bruit(d), 60, 400, 0.35) * env(n, 0.002, 0.03))
    poser(x, mat(120, 900, 0.008, 0.05, 0.001), 0, 0.4)
    return norm(x * np.clip((d - t) / 0.03, 0, 1)) * force


# ============================================================ LA MÉCANIQUE (acier bleui, obsidienne, bronze)
def chien_abattu_wf(g):
    """Le chien d'acier bleui s'abat (mécanique lourde et sèche) et le barillet indexe dans le même geste (3 ms) :
    tic + chien + carcasse d'obsidienne courte + bronze des chambres + chunk et masse."""
    graine(g)
    d = 0.20
    out = piste(d)
    poser(out, etincelle(1300, 9000, 0.0005), 0, 0.9)
    poser(out, resonance(ACIER_WF, 0.07, excit=0.0003), 0.0003, 0.7)
    poser(out, resonance(CARC_WF, d, 1.0, -0.2), 0.0005, 0.55)
    poser(out, resonance(BRONZE_WF, d, 0.6, -0.1), 0.0006, 0.18)
    poser(out, mat(200, 1500, 0.007), 0, 0.65)
    poser(out, corps(210, 92, 0.022, 0.15), 0, 0.6)
    poser(out, etincelle(2400, 9000, 0.0003), 0.003, 0.4)
    poser(out, resonance(BARIL_WF, 0.08, 0.6), 0.0033, 0.3)
    return norm(out)


def chien_vide_wf(g):
    """Le chien s'abat sur une chambre vide : clic sec et creux (moins de masse), la gueule vide résonne un peu."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, etincelle(1600, 9500, 0.0004), 0, 0.95)
    poser(out, resonance(ACIER_WF, 0.07, 0.9, hauteur=1.03), 0.0003, 0.7)
    poser(out, resonance(([560, 905, 1330], [0.022, 0.016, 0.011], [1.0, 0.7, 0.45]), 0.12, battement=0.002),
          0.0004, 0.42)
    poser(out, resonance(CARC_WF, d, 0.5), 0.0005, 0.22)
    poser(out, mat(450, 2400, 0.004), 0, 0.35)
    return norm(out)


def index_wf(g, hauteur=1.0):
    """Petit « tk » de pièce (loquet, arrêtoir)."""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, etincelle(2200 * hauteur, 9000, 0.00035), 0, 0.8)
    poser(out, resonance(PETITES_WF, 0.06, 1.1, hauteur=0.95 * hauteur), 0.0003, 0.6)
    poser(out, resonance(BARIL_WF, d, 0.5, hauteur=hauteur), 0.0005, 0.25)
    poser(out, corps(380 * hauteur, 190 * hauteur, 0.006, 0.04), 0, 0.2)
    return norm(out)


CHIEN_C2 = 0.020      # dans chien_arme_wf, le clic principal (le chien se bloque) arrive 20 ms après le début


def chien_arme_wf(g):
    """Armement : petit clic (l'arrêtoir libère le barillet), le barillet tourne, puis le CLIC principal à 20 ms
    (le chien se bloque en position armée) avec la carcasse."""
    graine(g)
    d = 0.22
    out = piste(d)
    poser(out, etincelle(2200, 9000, 0.0004), 0, 0.3)
    poser(out, resonance(PETITES_WF, 0.05, 1.1, hauteur=0.92), 0.0003, 0.25)
    fr = bande(bruit(0.018), 2200, 6500, 0.3) * np.linspace(0.3, 1.0, N(0.018)) ** 1.2
    poser(out, norm(fr), 0.002, 0.05)
    c = CHIEN_C2
    poser(out, etincelle(1500, 9500, 0.0005), c, 0.9)
    poser(out, resonance(ACIER_WF, 0.08, 1.1, hauteur=0.95), c + 0.0003, 0.7)
    poser(out, resonance(CARC_WF, d - c, 0.8, -0.1), c + 0.0005, 0.35)
    poser(out, mat(300, 1800, 0.006), c, 0.4)
    poser(out, corps(230, 110, 0.014, 0.1), c, 0.4)
    return norm(out)


def glisse_metal(g, d):
    """Le barillet bascule : glissé acier contre acier (accrocs serrés colorés par le barillet) en forme de cloche."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, 0.35, 2.5)
    x = convol(impulsions(1800 * p, 1.2), modes_ir(*BARIL_WF, 0.03))[:n]
    x = norm(x) + 0.5 * norm(bande(bruit(d), 2000, 6500, 0.3) * p)
    return norm(x * p)


def ejection_wf(g):
    """La tige pousse les douilles : départ net, 6 traînées de laiton contre acier (cliquetis), butée de l'étoile."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, etincelle(1800, 8000, 0.0005), 0, 0.8)
    poser(out, resonance(PETITES_WF, 0.04, hauteur=0.8), 0.0003, 0.45)
    poser(out, mat(380, 2200, 0.006), 0, 0.3)
    gl = piste(d)
    for _ in range(6):
        t0 = R().uniform(0.0005, 0.006)
        L = R().uniform(0.05, 0.08)
        u = np.arange(N(L)) / N(L)
        poser(gl, bande(bruit(L), 1800, 6500, 0.2) * np.clip(u / 0.03, 0, 1) * (1 - u) ** 1.6, t0, R().uniform(0.6, 1.0))
    laiton = ([2580, 3640, 4750, 5880], [0.006, 0.005, 0.004, 0.003], [1.0, 0.8, 0.6, 0.4])
    acc = impulsions(np.where(T(d) < 0.075, 1500.0, 0.0), 1.0) * np.exp(-T(d) / 0.03)
    poser(out, norm(gl), 0.0005, 0.28)
    poser(out, norm(convol(norm(gl) + 0.8 * norm(acc), modes_ir(*laiton, 0.03))[:len(gl)]), 0.0005, 0.55)
    poser(out, resonance(BARIL_WF, 0.12, 0.5), 0.085, 0.25)
    poser(out, etincelle(2500, 8000, 0.0004), 0.085, 0.2)
    return norm(out)


def douille_wf(g, f0=None, rebonds=2):
    """Une douille brûlante tombe : tintement de laiton léger (1 à 3 rebonds), chacun avec un petit grésillement."""
    graine(g)
    d = 0.30
    out = piste(d)
    f0 = f0 or R().uniform(3000, 3800)
    md = ([f0, f0 * R().uniform(1.34, 1.42), f0 * R().uniform(1.80, 1.90)], [0.030, 0.021, 0.014], [1.0, 0.6, 0.4])
    t, a, dt = 0.0, 1.0, R().uniform(0.045, 0.07)
    for _ in range(rebonds):
        poser(out, etincelle(2500, 8000, 0.0003), t, 0.5 * a)
        poser(out, resonance(md, 0.15, R().uniform(0.7, 1.1), battement=0.003, excit=0.0003), t + 0.0002, a)
        poser(out, mat(500, 2200, 0.003), t, 0.2 * a)
        m = N(0.09)
        poser(out, gresillement(g + 7, 0.09, np.exp(-np.arange(m) / SR / 0.03), 3500), t + 0.003, 0.22 * a)
        t += dt
        dt *= R().uniform(0.45, 0.65)
        a *= R().uniform(0.3, 0.5)
    return norm(bande(out, 0, 7000, 0.35))


CART_PRE = 0.030      # dans cartouche_wf, le choc arrive 30 ms après le début (le glissement le précède)


def cartouche_wf(g):
    """Une cartouche entre : glissement court (laiton dans la chambre, 30 ms) puis clic net (le culot bute)."""
    graine(g)
    d = 0.15
    out = piste(d)
    m = N(CART_PRE)
    poser(out, norm(bande(bruit(CART_PRE), 1500, 6000, 0.3) * np.linspace(0, 1, m) ** 1.5), 0, 0.2)
    c = CART_PRE
    poser(out, etincelle(1800, 8500, 0.0004), c, 0.5)
    poser(out, mat(330, 2600, 0.004), c, 0.65)
    poser(out, resonance(([1380, 2190, 3260], [0.009, 0.007, 0.005], [1.0, 0.7, 0.5]), 0.06), c, 0.4)
    poser(out, corps(300, 150, 0.008, 0.05), c, 0.35)
    return norm(out)


def tic_metal(g, f, dec=0.035, grain=0.3):
    """Petit « tic » de métal chaud (qui refroidit, ou braise qui touche le métal) : tic sec + 3 modes inharmoniques
    courts accordés sur f (1 / 2,32 / 3,91) + un grain de braise."""
    graine(g)
    d = 0.15
    out = piste(d)
    poser(out, etincelle(1500, 8500, 0.0003), 0, 0.6)
    poser(out, norm(modes_ir([f, f * 2.32, f * 3.91], [dec, dec * 0.55, dec * 0.35], [1.0, 0.45, 0.25], d,
                             battement=0.003)) * (1 - np.exp(-T(d) / 0.0004)), 0.0002, 1.0)
    poser(out, _noyau(1800, 7500, 0.0006, 0.006), R().uniform(0.004, 0.012), grain)
    return norm(out)


def fermeture_wf(g):
    """Le barillet se referme : CLAC franc (le plus fort de la recharge) : grue contre carcasse d'obsidienne, barillet
    et bronze qui sonnent, verrou à 4 ms, masse, le barillet se cale (2 micro-chocs)."""
    graine(g)
    d = 0.45
    out = piste(d)
    poser(out, etincelle(1000, 9500, 0.0008), 0, 1.0)
    poser(out, resonance(BARIL_WF, 0.3, 1.0, 0.2), 0.0005, 0.72)
    poser(out, resonance(CARC_WF, d, 1.0, 0.0), 0.0008, 0.55)
    poser(out, resonance(BRONZE_WF, d, 0.8, 0.0), 0.0008, 0.25)
    poser(out, mat(200, 1900, 0.008), 0, 0.6)
    poser(out, corps(220, 100, 0.03, 0.2), 0, 0.55)
    poser(out, etincelle(2500, 9000, 0.0004), 0.004, 0.6)
    poser(out, resonance(ACIER_WF, 0.08, 1.2, hauteur=1.05, excit=0.0003), 0.0042, 0.75)
    poser(out, resonance(PETITES_WF, 0.04, hauteur=0.9), 0.009, 0.12)
    poser(out, resonance(PETITES_WF, 0.04, hauteur=1.05), 0.014, 0.07)
    return norm(out)


def paume_wf(g):
    """La crosse gainée de cuir de dragon claque dans la paume : claque de cuir (très courte), choc sourd de la main,
    la griffe de bronze tinte à peine."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, mat(250, 3000, 0.004, 0.05, 0.0003), 0, 1.0)
    poser(out, mat(90, 800, 0.016, 0.1, 0.001), 0, 0.8)
    poser(out, corps(150, 72, 0.024, 0.15), 0, 0.55)
    poser(out, resonance(BRONZE_WF, 0.15, 0.5, -0.2, hauteur=1.1), 0.005, 0.12)
    poser(out, resonance(PETITES_WF, 0.05, 1.2, hauteur=0.85), 0.007, 0.15)
    return norm(out)


# ============================================================ LE DRAGON (voix)
def glotte(Tn, ouvert=0.5, ferme=0.12):
    """Une période d'onde glottique de Rosenberg, dérivée (choc à la fermeture) : Tn échantillons."""
    Tn = max(int(Tn), 8)
    Tp = max(int(ouvert * Tn), 2)
    Tc = max(int(ferme * Tn), 2)
    gl = np.zeros(Tn + 1)
    k = np.arange(Tp)
    gl[:Tp] = 0.5 * (1 - np.cos(np.pi * k / Tp))
    m = min(Tc, Tn + 1 - Tp)
    gl[Tp:Tp + m] = np.cos(0.5 * np.pi * np.arange(m) / Tc)
    dg = np.diff(gl)
    return dg / (np.max(np.abs(dg)) + 1e-12)


def formants_dragon(ouv, taille=1.0, poitrine=0.55):
    """Conduit vocal d'une très grosse bête (formants bas et serrés) ; ouv(t) 0..1 = ouverture de la gueule."""
    k = 1.0 / taille
    return [(lambda tt: 135.0 * k, 80.0, poitrine),                    # poitrine
            (lambda tt: (250 + 300 * ouv(tt)) * k, 150.0, 1.0),        # F1 (monte quand la gueule s'ouvre)
            (lambda tt: (620 + 330 * ouv(tt)) * k, 210.0, 0.78),       # F2
            (lambda tt: (1200 + 300 * ouv(tt)) * k, 300.0, 0.45),      # F3
            (lambda tt: (2100 + 250 * ouv(tt)) * k, 420.0, 0.25),      # F4
            (lambda tt: 3200.0 * k, 650.0, 0.12)]                      # F5


def conduit(x, formants, plancher=0.03, hi=5200.0, fen=2048, pas=256):
    """Filtre du conduit vocal, variable dans le temps (TFCT + recouvrement) : somme de résonances (lorentziennes)
    dont la fréquence suit le temps, + passe-haut 28 Hz et passe-bas doux à hi."""
    n = len(x)
    w = np.hanning(fen)
    pad = np.concatenate([np.zeros(fen), x, np.zeros(fen)])
    out = np.zeros_like(pad)
    poids = np.zeros_like(pad)
    f = np.fft.rfftfreq(fen, 1 / SR)
    fixe = 1 / (1 + (f / hi) ** 6) / (1 + (28.0 / np.maximum(f, 1.0)) ** 4)
    for a in range(0, len(pad) - fen, pas):
        tc = (a + fen / 2 - fen) / SR
        H = np.full_like(f, plancher)
        for F, B, gn in formants:
            H += gn / (1 + ((f - F(tc)) / (B / 2)) ** 2)
        out[a:a + fen] += np.fft.irfft(np.fft.rfft(pad[a:a + fen] * w) * H * fixe, fen) * w
        poids[a:a + fen] += w ** 2
    return (out / np.maximum(poids, 1e-3))[fen:fen + n]


def voix(g, d, f0, amp, ouverture, souffle=0.5, voise=1.0, sub=0.3, jitter=0.04, shimmer=0.25, rugosite=0.35,
         f_rug=(16.0, 38.0), ouvert=0.5, ferme=0.12, satur=1.8, hi=5200.0, taille=1.0, chaos=0.0, poitrine=0.55):
    """Voix de dragon : impulsions glottiques à la hauteur f0 (tableau Hz) avec jitter (dérive au hasard < 11 Hz),
    micro-jitter de chaque période, shimmer (force de chaque impulsion), SOUS-HARMONIQUES (une impulsion sur deux
    plus faible et avancée : doublement de période -> f0/2), chaos (hauteur qui part en vrille, 20-70 Hz) ; souffle
    d'aspiration pulsé par la glotte + turbulence ; rugosité (modulation irrégulière f_rug) ; conduit vocal (formants
    qui suivent l'ouverture de la gueule) ; enveloppe amp ; saturation douce (grain)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    f0 = np.full(n, float(f0)) if np.ndim(f0) == 0 else np.asarray(f0, float)[:n]
    f = f0 * np.exp(jitter * mod_lente(d, 11.0))
    if chaos:
        f = f * np.exp(chaos * 0.06 * mod_lente(d, 70.0, 20.0))
    ph = np.cumsum(f) / SR + 0.98                       # la 1re impulsion part tout de suite
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0] + 1
    src = np.zeros(n + N(0.1))
    for k, i in enumerate(idx):
        Tn = SR / f[i]
        a = float(np.exp(shimmer * R().standard_normal()))
        dec = 0
        if k % 2:
            a *= 1 - sub
            dec = int(sub * 0.15 * Tn)
        i2 = int(i - dec + R().normal(0, 0.008 * Tn))
        if i2 < 0:
            continue
        gl = glotte(Tn, ouvert, ferme)
        src[i2:i2 + len(gl)] += a * gl
    src = src[:n]
    asp_e = lisse(np.abs(src), 0.0025)
    asp_e = asp_e / (asp_e.max() + 1e-12)
    asp = bande(bruit(d), 200, 6500, 0.4) * (0.3 + 0.7 * asp_e)
    turb = bande(bruit(d), 120, 4000, 0.4)
    s = voise * rms1(src) + souffle * (0.7 * rms1(asp) + 0.4 * rms1(turb))      # mélange à RMS égal
    if rugosite:
        s = s * (1 + rugosite * np.tanh(mod_lente(d, f_rug[1], f_rug[0])))
    oc = ouverture if callable(ouverture) else (lambda tt, v=float(ouverture): v)
    y = norm(conduit(s, formants_dragon(oc, taille, poitrine), hi=hi)) * np.asarray(amp)[:n]
    y = np.tanh(satur * y) / np.tanh(satur)
    return norm(y * np.clip((d - t) / 0.01, 0, 1))


def grognement(g, d, f_a=48.0, f_b=40.0, ouverture=0.15, att=0.05, rel=0.25, rug=0.55, souffle=0.28, satur=1.5,
               taille=1.0, poitrine=0.55):
    """Grognement grave (gueule presque fermée) : hauteur très basse (f_a -> f_b), impulsions sèches (voix de
    « friture »), rugosité forte 14-30 Hz."""
    n = N(d)
    t = np.arange(n) / SR
    f0 = f_a * (f_b / f_a) ** (t / d)
    amp = np.clip(t / att, 0, 1) ** 1.3 * np.clip((d - t) / rel, 0, 1) ** 1.2
    return voix(g, d, f0, amp, ouverture, souffle=souffle, voise=1.0, sub=0.3, jitter=0.05, shimmer=0.3,
                rugosite=rug, f_rug=(14.0, 30.0), ouvert=0.35, ferme=0.07, satur=satur, hi=4200.0, taille=taille,
                poitrine=poitrine)


def rugissement(g, d, f_base=62.0, f_pic=130.0, t_pic=0.15, f_fin=50.0, att=0.010, ouv_max=1.0, chaos=0.5,
                fin_nette=0.06, taille=1.0, souffle=0.38, poitrine=0.55):
    """RUGISSEMENT : la hauteur monte vite (f_base -> f_pic en t_pic), flotte, puis retombe (-> f_fin) ; la gueule
    s'ouvre en grand (formants qui montent) puis se referme ; beaucoup de souffle, sous-harmoniques, chaos au sommet,
    saturation (le grain d'une gorge énorme)."""
    n = N(d)
    t = np.arange(n) / SR
    up = 1 - (1 - np.clip(t / t_pic, 0, 1)) ** 2
    down = np.clip((t - 0.55 * d) / (0.45 * d), 0, 1) ** 1.3
    f0 = (f_base + (f_pic - f_base) * up) * (f_fin / f_pic) ** down

    def ouv(tt):
        return ouv_max * (0.25 + 0.75 * min(max(tt / t_pic, 0), 1)) * (1 - 0.6 * min(max((tt - 0.7 * d) / (0.3 * d), 0), 1))
    gonfle = 0.55 + 0.45 * np.sin(0.5 * np.pi * np.clip(t / (1.6 * t_pic), 0, 1))       # il enfle jusqu'au sommet
    amp = ((1 - np.exp(-t / att)) * gonfle * np.exp(-np.maximum(t - 1.6 * t_pic, 0) / (0.38 * d))
           * np.exp(0.12 * mod_lente(d, 6.0)) * np.clip((d - t) / fin_nette, 0, 1))
    return voix(g, d, f0, amp, ouv, souffle=souffle, voise=1.0, sub=0.38, jitter=0.035, shimmer=0.22,
                rugosite=0.25, f_rug=(22.0, 46.0), ouvert=0.55, ferme=0.12, satur=1.4, hi=5500.0, taille=taille,
                chaos=chaos, poitrine=poitrine)


def inspiration(g, d, f_a=36.0, f_b=58.0, pic=0.9, courbe=1.6):
    """Le dragon INSPIRE (grave, qui monte) : souffle aspiré par le conduit (formants qui s'ouvrent : la hauteur perçue
    monte), un fond de voix très grave à peine voisé (f_a -> f_b), qui gonfle jusqu'à pic x d puis se coupe."""
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    f0 = f_a * (f_b / f_a) ** u
    amp = np.clip(u / pic, 0, 1) ** courbe * np.clip((1 - u) / max(1 - pic, 0.02), 0, 1) ** 0.7
    return voix(g, d, f0, amp, lambda tt: 0.05 + 0.55 * min(max(tt / d, 0), 1), souffle=1.0, voise=0.35, sub=0.2,
                jitter=0.06, shimmer=0.35, rugosite=0.5, f_rug=(10.0, 28.0), ouvert=0.4, ferme=0.1, satur=1.3,
                hi=4500.0)


def expiration(g, d, ouv=0.75, feu=0.4, naseaux=False, att=0.06):
    """Le dragon EXPIRE : long souffle chaud (bruit dans le conduit) qui gronde (voix très grave, peu voisée,
    rugueuse) + le feu qui roule dans la gorge ; naseaux : gueule fermée, plus sourd."""
    n = N(d)
    t = np.arange(n) / SR
    amp = np.clip(t / att, 0, 1) ** 1.2 * np.exp(-np.maximum(t - 0.15, 0) / (d * 0.45)) * np.clip((d - t) / 0.08, 0, 1)
    f0 = 46 * (38 / 46) ** (t / d)
    v = voix(g, d, f0, amp, 0.08 if naseaux else ouv, souffle=1.0, voise=0.4, sub=0.25, jitter=0.05, shimmer=0.3,
             rugosite=0.45, f_rug=(12.0, 30.0), ouvert=0.4, ferme=0.08, satur=1.4,
             hi=3500.0 if naseaux else 4800.0)
    return norm(norm(v) + feu * flammes(g + 1, d, amp, clair=0.2, grave=0.5))


# ============================================================ GRANDS ÉVÉNEMENTS
def explosion_feu(g, d=1.3, grave=1.0, crep=1.0, boum=0.8):
    """Grande explosion de feu : boum grave (pression), fwoomp large dont la bande s'ouvre jusqu'à 3,2 kHz, flammes qui
    roulent et retombent, crépitement dense qui s'éclaircit."""
    graine(g)
    out = piste(d)
    n = N(d)
    t = np.arange(n) / SR
    poser(out, ws.boum_grave(d, 78 * grave, 36 * grave, 1.0, 0.30), 0, boum)
    poser(out, fwoomp(g + 1, d, ouvre=0.06, f_haut=3200.0, queue=0.30, pression=0.6, roule=0.9), 0, 1.0)
    lam = 60 + 900 * np.exp(-t / 0.25)
    poser(out, crepitement(g + 2, d, lam, taille=1.3), 0.01, 0.35 * crep)
    return norm(out * np.clip((d - t) / 0.05, 0, 1))


def chomp(g):
    """CHOMP : les mâchoires géantes se referment : énorme claquement d'os et de pierre (2 rangées de dents à 4 ms),
    boum grave, craquement, chunk."""
    graine(g)
    d = 0.9
    out = piste(d)
    poser(out, machoire(g + 1, grave=0.72, metal=0.3, d=0.4), 0, 1.0)
    poser(out, machoire(g + 2, grave=0.66, metal=0.2, d=0.4), 0.004, 0.75)
    poser(out, ws.boum_grave(0.8, 95, 40, 1.0, 0.18), 0, 0.9)
    poser(out, craquement(g + 3, n_frac=6, etale=0.05, grave=0.8), 0.002, 0.6)
    poser(out, mat(120, 1600, 0.012, 0.08, 0.0005), 0, 0.8)
    return norm(out)


def sol_fendu(g, d=1.4):
    """Le sol se fend : BOUM grave + la roche craque (fracture principale puis fissures qui courent 0,35 s)."""
    graine(g)
    out = piste(d)
    poser(out, ws.boum_grave(1.3, 72, 30, 1.0, 0.40), 0, 1.0)
    poser(out, craquement(g + 1, n_frac=16, etale=0.25, grave=0.6, masse=0.8, d=0.7), 0, 0.9)
    poser(out, mat(80, 1200, 0.02, 0.15, 0.001), 0, 0.6)
    return norm(out)


# ============================================================ LES SONS DU SHERIFF
TICS = ("D6", "Eb6", "F6", "G6", "A6", "Bb6")       # les 6 cartouches : ré phrygien qui monte


# ---------------- TIR : couche de feu (sous la détonation licenciée)
TIR = {"coup": 0.000, "machoire": 0.110, "grogne": 0.20}


def tir_couche():
    """FWOOMP (souffle grave qui s'ouvre) + braises qui retombent + grésillement + petite queue de grognement."""
    d = 0.90
    out = Mix(d)
    out(fwoomp(4101, 0.80, ouvre=0.045, f_haut=2600.0, queue=0.13, pression=0.9, roule=0.55), TIR["coup"], 1.0)
    n = N(0.86)
    t = np.arange(n) / SR
    out(crepitement(4102, 0.86, 30 + 520 * np.exp(-t / 0.16) * np.clip(t / 0.01, 0, 1), taille=0.9), 0.008, 0.70)
    out(gresillement(4103, 0.5, np.exp(-np.arange(N(0.5)) / SR / 0.12)), 0.01, 0.10)
    out(grognement(4104, 0.62, 50.0, 41.0, ouverture=0.18, att=0.08, rel=0.30, rug=0.6), TIR["grogne"], 0.60)
    return out


# ---------------- TIR : mécanique (chien + index à 0, la mâchoire claque à 0,110)
def tir_meca():
    d = 0.20
    out = Mix(d)
    out(chien_abattu_wf(4201), TIR["coup"], 1.0)
    out(machoire(4203, grave=1.0, metal=0.6, d=0.09), TIR["machoire"], 0.75)
    return out


# ---------------- TIR À VIDE
VIDE = {"clic": 0.000, "crachote": (0.03, 0.30), "braises": (0.085, 0.165, 0.235)}


def vide():
    d = 0.35
    out = Mix(d)
    out(chien_vide_wf(4301), VIDE["clic"], 1.0)
    a, b = VIDE["crachote"]
    out(pff(4302, b - a), a, 0.32)
    for i, t in enumerate(VIDE["braises"]):
        out(braise(4310 + 3 * i, grave=1.0 + 0.1 * i), t, (0.30, 0.22, 0.16)[i])
    return out


# ---------------- SORTIE (0,85 s)
SORTIE_T = {"reveil": (0.00, 0.26), "frappe": 0.28, "sommet": 0.30, "cale": 0.40, "arme": 0.48, "lave": (0.50, 0.80)}


def sortie():
    d = 0.85
    out = Mix(d)
    S = SORTIE_T
    a, b = S["reveil"]
    out(inspiration(4401, b - a + 0.01, 36.0, 60.0, pic=0.9), a, 0.45)                    # inspiration qui monte
    out(raclement(4402, b - a, profil(b - a, lambda u: forme_cloche(len(u), 0.6, 3.0))), a + 0.01, 0.22)
    out(souffle_cale(0.30, 300, 1000, 600, 0.7, g=4403), a, 0.10)                         # l'arme sort
    fr = piste(0.30)
    poser(fr, fwoomp(4404, 0.30, ouvre=0.025, f_haut=3000.0, queue=0.06, pression=0.6, roule=0.25), 0, 0.45)
    poser(fr, rugissement(4405, 0.20, 72.0, 120.0, 0.030, 70.0, att=0.006, chaos=0.4, fin_nette=0.05), 0, 0.95)
    out(fr, S["frappe"] + decalage(fr, (40, 2000), 0.012, 0.010), 1.0)                                    # il FRAPPE
    out(machoire(4406, grave=1.0, metal=0.5), S["cale"], 0.85)                              # CLAC de mâchoire
    out(paume_wf(4407), S["cale"] + 0.002, 0.55)                                            # + claque de la crosse
    out(chien_arme_wf(4408), S["arme"] - CHIEN_C2, 0.62)                                    # chien armé
    a, b = S["lave"]
    n = N(b - a)
    out(crepitement(4409, b - a, 40 + 420 * forme_cloche(n, 0.35, 3.0), taille=0.6, clair=1.1), a, 0.42)
    out(vapeur(4410, 0.2, att=0.05, dec=0.06, sifflet=0.3, corps_=0.1), b - 0.14, 0.10)    # retombe en petit sifflement
    return out


# ---------------- RECHARGE (2,00 s)
RECH = {"loquet": 0.10, "glisse": (0.105, 0.20), "tige": 0.36,
        "douilles": (0.415, 0.47, 0.525, 0.585, 0.645, 0.705), "cartouches": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30),
        "fermeture": 1.36, "ouvre": 1.46, "vapeur": (1.48, 1.72), "ferme": 1.74, "chien": 1.80, "pret": 1.86}


def recharge():
    d = 2.00
    out = Mix(d)
    Q = RECH
    out(souffle_cale(0.16, 380, 1300, 700, 0.35, g=4501), 0.0, 0.12)                       # coup de poignet
    out(index_wf(4502, 0.85), Q["loquet"], 0.45)                                            # loquet
    a, b = Q["glisse"]
    out(glisse_metal(4503, b - a), a, 0.14)                                                  # le barillet bascule
    out(index_wf(4504, 0.7), b + 0.005, 0.18)                                                # ... et bute
    out(ejection_wf(4505), Q["tige"], 0.50)                                                  # la tige : cliquetis
    out(vapeur(4506, 0.30, att=0.004, dec=0.08, sifflet=0.2), Q["tige"] + 0.004, 0.24)       # douilles brûlantes
    for i, t in enumerate(Q["douilles"]):                                                    # les 6 douilles tombent
        out(douille_wf(4510 + 10 * i, rebonds=2 if i % 2 else 1), t, 0.20 * (1 - 0.07 * i))
    for i, (t, nm) in enumerate(zip(Q["cartouches"], TICS)):                                 # 6 cartouches
        out(cartouche_wf(4580 + i), t - CART_PRE, 0.55)
        out(tic_metal(4590 + i, hz(nm), 0.045, 0.35), t + 0.003, 0.16 + 0.012 * i)          # tic de braise (ré phrygien)
    out(fermeture_wf(4600), Q["fermeture"], 1.0)                                             # CLAC
    out(grincement(4601, 0.07, 30.0, 55.0), Q["ouvre"], 0.30)                                # la gueule s'ouvre
    a, b = Q["vapeur"]
    out(vapeur(4602, b - a + 0.08, att=0.004, dec=0.10, tenue=0.03, sifflet=0.22), a, 0.55)  # le dragon EXPIRE la chaleur
    out(grognement(4603, b - a + 0.02, 50.0, 40.0, ouverture=0.4, att=0.03, rel=0.12, rug=0.6), a + 0.01, 0.40)
    out(machoire(4604, grave=1.05, metal=0.3), Q["ferme"], 0.36)                             # clac doux
    out(chien_arme_wf(4605), Q["chien"] - CHIEN_C2, 0.50)                                    # chien armé
    out(grondement(4606, 0.13), Q["pret"], 0.38)                                             # « prêt »
    out(crepitement(4607, 0.13, 160.0, taille=0.5), Q["pret"] + 0.004, 0.18)
    return out


# ---------------- INSPECTION (3,40 s)
INSP = {"leve": (0.00, 0.30, 0.15), "yeux": (0.40, 0.44), "ouvre": (0.55, 0.80), "expire": (0.70, 1.30),
        "clac": 1.40, "flanc": (1.60, 1.85, 1.72), "coeur": (2.00, 2.35), "poignet": (2.70, 2.85, 2.79),
        "gerbe": 2.80, "retour": 3.05}


def inspect():
    d = 3.40
    out = Mix(d)
    I = INSP
    a, b, m = I["leve"]
    out(souffle_cale(b - a + 0.04, 320, 1050, 520, m / (b - a + 0.04), g=4701), a, 0.25)     # on lève l'arme
    out(raclement(4702, 0.26, profil(0.26, lambda u: forme_cloche(len(u), 0.55, 3.0))), 0.03, 0.18)   # la tête tourne
    for i, t in enumerate(I["yeux"]):                                                        # les yeux s'allument
        out(fff(4710 + 3 * i), t, 0.34 - 0.04 * i)
    out(grognement(4716, 0.38, 44.0, 50.0, ouverture=0.12, att=0.12, rel=0.12, rug=0.55), I["yeux"][0] + 0.005, 0.20)
    a, b = I["ouvre"]
    out(grincement(4720, b - a, 22.0, 46.0), a, 0.30)                                        # la gueule s'ouvre
    a, b = I["expire"]
    out(expiration(4722, b - a, ouv=0.8, feu=0.55, att=0.08), a, 0.46)                       # le dragon expire
    out(machoire(4726, grave=0.98, metal=0.55), I["clac"], 0.90)                             # CLAC
    a, b, m = I["flanc"]
    out(souffle_cale(b - a, 300, 1100, 600, (m - a) / (b - a), g=4730), a, 0.24)             # on montre le flanc
    for k, t in enumerate(I["coeur"]):                                                       # 2 battements de cœur
        c = coeur(4740 + k)
        out(c, t + decalage(c, (30, 200), 0.012, 0.012), 0.80 if k == 0 else 0.55)
        n = N(0.30)
        lam = 30 + 700 * np.exp(-0.5 * ((np.arange(n) / SR - 0.06) / 0.035) ** 2)
        out(crepitement(4745 + k, 0.30, lam, taille=0.7), t, 0.20 if k == 0 else 0.15)       # la lave pulse
    a, b, m = I["poignet"]
    out(souffle_cale(b - a + 0.04, 400, 1500, 700, (m - a) / (b - a + 0.04), g=4750), a, 0.28)   # coup de poignet
    out(gerbe_etincelles(4752, 0.22, 1.0, 0.07), I["gerbe"], 0.42)                           # gerbe d'étincelles
    out(paume_wf(4760), I["retour"], 0.70)                                                   # retour en main (clac)
    out(index_wf(4761, 0.9), I["retour"] + 0.003, 0.30)
    n = N(0.32)
    out(crepitement(4762, 0.32, 170 * np.exp(-np.arange(n) / SR / 0.30) * np.clip((0.32 - np.arange(n) / SR) / 0.04, 0, 1),
                    taille=0.5), I["retour"] + 0.02, 0.36)
    return out


# ---------------- ATTENTE « le dragon fume » (1,60 s)
FUME = {"inspire": (0.10, 0.60), "expire": (0.70, 1.30), "braises": (0.84, 1.00, 1.17), "grogne": 1.40}


def attente_fume():
    d = 1.60
    out = Mix(d)
    F = FUME
    a, b = F["inspire"]
    out(inspiration(4801, b - a, 34.0, 56.0, pic=0.92, courbe=0.8), a, 0.60)
    a, b = F["expire"]
    out(expiration(4802, b - a, naseaux=True, feu=0.3, att=0.05), a, 0.60)
    for i, t in enumerate(F["braises"]):
        out(braise(4810 + 3 * i, grave=0.9 + 0.12 * i), t, (0.24, 0.30, 0.20)[i])
    gr = grognement(4820, 0.19, 54.0, 44.0, ouverture=0.18, att=0.008, rel=0.10, rug=0.5)
    out(gr, F["grogne"] + decalage(gr, (40, 400), 0.010, 0.015), 0.55)
    return out


# ---------------- ATTENTE « le dragon claque des mâchoires » (1,20 s)
CROC = {"clac": (0.25, 0.55), "grogne": (0.60, 1.00)}


def attente_croc():
    d = 1.20
    out = Mix(d)
    C = CROC
    out(machoire(4901, grave=1.02, metal=0.5), C["clac"][0], 0.68)
    out(gerbe_etincelles(4902, 0.22, 0.7, 0.06), C["clac"][0] + 0.002, 0.24)
    out(machoire(4904, grave=0.97, metal=0.6), C["clac"][1], 1.00)
    out(gerbe_etincelles(4905, 0.28, 1.0, 0.07), C["clac"][1] + 0.002, 0.32)
    a, b = C["grogne"]
    out(grognement(4907, b - a + 0.05, 54.0, 40.0, ouverture=0.2, att=0.03, rel=0.30, rug=0.6), a, 0.70)
    return out


# ---------------- SÉRIE DE KILLS 1 -> 5 (au-delà de 5, le jeu rejoue le 5 un peu plus aigu)
# Une forge qui s'emballe : le 1er coup est toujours l'enclume (ré, puis fa, sol, la : elle monte), chaque palier
# ajoute un coup de tambour de guerre (ré grave) ; 3 : + souffle de feu ; 4 : les coups accélèrent + grognement +
# rugissement de flammes ; 5 = WYRM : tambour + gong + grande explosion de feu + rugissement du dragon.
KILL = {
    1: {"d": 0.70, "enclume": "D6", "coups": ()},
    2: {"d": 0.80, "enclume": "F6", "coups": (0.150,)},
    3: {"d": 1.00, "enclume": "G6", "coups": (0.140, 0.280), "souffle": 0.300},
    4: {"d": 1.20, "enclume": "A6", "coups": (0.160, 0.280, 0.365), "grogne": 0.12, "flammes": 0.37},
    5: {"d": 1.80, "rugit": 0.040},
}


def kill(nk):
    K = KILL[nk]
    d = K["d"]
    out = Mix(d)
    if nk < 5:
        out(enclume(5200 + nk, hz(K["enclume"]), d=d, eclat=1.0 + 0.08 * (nk - 1)), 0.0, 1.0)        # l'enclume
        out(gerbe_etincelles(5210 + nk, min(d, 0.45 + 0.05 * nk), 0.8 + 0.15 * nk, 0.08 + 0.015 * nk), 0.002,
            0.30 + 0.07 * nk)                                                                         # gerbe de braises
        for i, t in enumerate(K["coups"]):                                                           # tambours
            fort = 1.0 if i == len(K["coups"]) - 1 else 0.85
            out(tambour(5220 + 10 * nk + i, hz("D2") * (1.0 + 0.03 * i), d=min(0.9, d - t), dec=0.18 + 0.04 * nk,
                        peau=1.5, air=0.15, bois=0.55, fond=0.7), t, 0.95 * fort)
        if K["coups"]:                                                                               # braises qui retombent
            tc = K["coups"][-1] + 0.008
            L = d - tc
            out(crepitement(5248 + nk, L, (120 + 40 * nk) * profil(L, lambda u: np.exp(-u / 0.35)), taille=0.8), tc,
                0.16 + 0.03 * nk)
        if "souffle" in K:                                                                           # souffle de feu
            out(fwoomp(5240 + nk, d - K["souffle"], ouvre=0.05, f_haut=2400.0, queue=0.12, pression=0.5, roule=0.6),
                K["souffle"], 0.42)
        if "grogne" in K:                                                                            # grognement
            out(grognement(5245, d - K["grogne"], 46.0, 52.0, ouverture=0.5, att=0.22, rel=0.45, rug=0.6,
                           poitrine=0.3), K["grogne"], 0.70)
        if "flammes" in K:                                                                           # rugissement de flammes
            L = d - K["flammes"]
            out(flammes(5246, L, profil(L, lambda u: np.clip(u / 0.12, 0, 1) * np.exp(-np.maximum(u - 0.15, 0) / 0.35)
                                         * np.clip((1 - u) / 0.05, 0, 1)), clair=0.6, grave=0.3, vif=1.2),
                K["flammes"], 0.60)
            out(crepitement(5247, L, 300.0 * profil(L, lambda u: np.exp(-u / 0.4)), taille=1.0), K["flammes"], 0.25)
    else:
        out(tambour(5251, hz("D2"), d=1.0, dec=0.30, peau=1.6, glisse=0.35, air=0.15, bois=0.5, fond=0.8), 0.0,
            0.70)                                                                                       # tambour
        out(gong(5252, hz("D3"), d=d, eclat=2.4, coeur_=0.6, n_nuee=90), 0.0, 0.40)                   # gong
        out(explosion_feu(5253, 1.2, grave=1.15, crep=1.6, boum=0.4), 0.0, 0.62)                      # explosion de feu
        out(rugissement(5254, 1.30, 60.0, 135.0, 0.16, 55.0, att=0.045, chaos=0.55, poitrine=0.25, taille=0.92,
                        souffle=0.6), K["rugit"], 1.00)                                                # WYRM
        out(gerbe_etincelles(5256, 1.2, 1.4, 0.30, clair=1.45), 0.002, 0.95)
    return out


# ---------------- FINISHER « INCINÉRATION » (2,60 s)
FIN = {"embrase": 0.00, "court": (0.05, 0.80), "fige": 0.85, "fentes": (0.85, 1.45), "tics": (0.98, 1.12, 1.26, 1.38),
       "effondre": 1.50, "envol": (1.50, 2.60)}


def finisher():
    d = 2.60
    out = Mix(d)
    F = FIN
    out(fwoomp(5001, 0.5, ouvre=0.05, f_haut=2800.0, queue=0.10, pression=0.7, roule=0.2), F["embrase"], 0.62)
    out(gresillement(5002, 0.5, np.exp(-np.arange(N(0.5)) / SR / 0.15)), F["embrase"] + 0.005, 0.22)
    a, b = F["court"]
    L = b - a + 0.05
    pr = profil(L, lambda u: np.clip(u / 0.06, 0, 1) * (0.15 + 0.85 * np.clip(u / 0.93, 0, 1) ** 2.0)
                * np.clip((1 - u) / 0.07, 0, 1))
    out(flammes(5003, L, pr, clair=0.55, grave=0.35, vif=0.5, houle_=0.12), a, 1.00)        # le feu court sur le corps
    out(norm(ws.montee(L, 300, 2400, 1.0)) * pr, a, 0.35)                                   # ... et s'éclaircit en montant
    out(crepitement(5004, L, 60 + 500 * pr, taille=1.0), a, 0.28)
    out(craquement(5010, n_frac=9, etale=0.07, grave=1.2, masse=0.35, clair=1.2), F["fige"], 1.0)   # statue de charbon
    a, b = F["fentes"]
    out(crepitement(5011, b - a, 120.0 * profil(b - a, lambda u: 0.5 + 0.5 * np.sin(np.pi * u))), a + 0.03, 0.22)
    for i, t in enumerate(F["tics"]):
        out(tic_metal(5020 + i, 2400 * (1 + 0.13 * i), 0.03, 0.2), t, 0.20)                # le métal refroidit
    out(grondement(5012, b - a + 0.08), a, 0.40)                                             # grondement grave
    out(effondrement(5030, 1.1), F["effondre"], 1.0)                                         # IL S'EFFONDRE
    a, b = F["envol"]
    L = b - a - 0.05
    out(crepitement(5031, L, 260.0 * profil(L, lambda u: np.exp(-u / 0.6) * np.clip((1 - u) / 0.12, 0, 1))),
        a + 0.05, 0.40)                                                                      # braises qui s'envolent
    out(vent(5032, L, profil(L, lambda u: np.clip(u / 0.15, 0, 1) * np.exp(-np.maximum(u - 0.15, 0) / 0.5)
                             * np.clip((1 - u) / 0.1, 0, 1))), a + 0.05, 0.28)
    return out


# ---------------- FINISHER SPÉCIAL « WYRM'S MAW » (3,60 s)
FIN_S = {"fend": 0.00, "bouillonne": (0.00, 0.50), "jaillit": (0.50, 1.10), "tambours": (1.20, 1.40, 1.60),
         "rugit": 1.80, "chomp": 2.25, "colonne": 2.40, "retombe": (2.40, 3.60)}


def finisher_special():
    d = 3.60
    out = Mix(d)
    F = FIN_S
    out(sol_fendu(5101, 1.4), F["fend"], 0.66)                                                # le sol se fend
    a, b = F["bouillonne"]
    out(bulles_lave(5103, b - a + 0.1, n=14), a + 0.04, 0.45)                                 # la lave bouillonne
    out(grondement(5104, b - a + 0.15, profil(b - a + 0.15, lambda u: np.clip(u / 0.1, 0, 1) * np.clip((1 - u) / 0.2, 0, 1))),
        a, 0.40)
    a, b = F["jaillit"]
    L = b - a + 0.08
    pr = profil(L, lambda u: np.clip(u / 0.05, 0, 1) * (0.15 + 0.85 * np.clip(u / 0.88, 0, 1) ** 1.8)
                * np.clip((1 - u) / 0.12, 0, 1))
    out(fwoomp(5105, 0.4, ouvre=0.04, f_haut=2600.0, queue=0.12, pression=0.6, roule=0.2), a, 0.32)   # la tête jaillit
    out(flammes(5106, L, pr, clair=0.55, grave=0.35, vif=0.6, houle_=0.15), a, 0.66)       # rugissement de flammes
    out(norm(ws.montee(L, 250, 2600, 1.0)) * pr, a, 0.28)                                   # ... qui monte
    out(debris(5107, b - a - 0.05, n=16), a + 0.05, 0.40)                                    # débris de roche
    for i, t in enumerate(F["tambours"]):                                                    # 3 tambours de guerre
        out(tambour(5110 + i, hz("D2"), d=0.6, dec=0.32, peau=1.2), t, 0.50 + 0.08 * i)
    tr = F["rugit"]
    ru = piste(F["chomp"] - tr + 0.005)
    poser(ru, rugissement(5120, len(ru) / SR, 64.0, 140.0, 0.15, 95.0, att=0.004, chaos=0.6, fin_nette=0.015,
                          taille=1.15, poitrine=0.4, souffle=0.45), 0, 1.0)
    poser(ru, fwoomp(5121, 0.4, ouvre=0.03, f_haut=2400.0, queue=0.12, pression=0.5, roule=0.4), 0, 0.45)
    dt = decalage(ru, (60, 1500), 0.010, 0.012)
    out(ru[:len(ru) - N(max(-dt, 0))], tr + dt, 1.25)                                        # RUGISSEMENT
    out(chomp(5130), F["chomp"], 0.90)                                                        # CHOMP
    out(explosion_feu(5140, 1.2, grave=1.0, crep=1.4), F["colonne"], 0.62)                              # colonne de feu
    a, b = F["retombe"]
    L = b - a
    out(crepitement(5141, L - 0.02, 400.0 * profil(L - 0.02, lambda u: np.exp(-u / 0.6) * np.clip((1 - u) / 0.1, 0, 1))),
        a + 0.02, 0.34)                                                                      # pluie de cendres
    out(vent(5142, L, profil(L, lambda u: np.clip(u / 0.12, 0, 1) * np.exp(-np.maximum(u - 0.12, 0) / 0.45)
                             * np.clip((1 - u) / 0.1, 0, 1))), a, 0.30)
    return out


# ============================================================ NIVEAUX (référence de chaque rôle) ET MASTERING
# cible : ("rms", dB) fichier entier ; ("r150", dB) 150 premières ms ; ("s400", dB) sonie des 400 premières ms ;
# ("sonie", dB) sonie du fichier entier (pondération K simplifiée : nos sons sont bien plus graves que ceux des
# références, à RMS égal ils sonneraient plus bas). Le limiteur à anticipation de bs ne fait que MONTER le niveau.
PIECE_ARME = (0.4, 0.07, 0.10, 300, 7000)        # l'arme tenue près de soi : petite pièce
PIECE_KILL = (1.0, 0.20, 0.17, 150, 6500)        # une forge voûtée : un peu d'espace
PIECE_FIN = (1.2, 0.25, 0.20, 120, 6000)

NIVEAUX = {
    "WF_Tir_Couche": dict(baisser=True, crete=-8.0, cible=("r150", -18.9), piece=(0.6, 0.12, 0.14, 200, 6500), queue=0.12,
                          ref="8 dB sous une détonation normalisée (proxy WG_Tir : crête -1, RMS150 -10,9), comme "
                              "HQ_Tir_Couche -> crête -8, RMS150 -18,9"),
    "WF_Tir_Meca": dict(baisser=True, crete=-1.0, cible=("r150", -17.1), piece=PIECE_ARME, queue=0.02, drive_max=3.0,
                        ref="Basique_Tir_Meca et HQ_Tir_Meca (crête -1, RMS150 -17,1)"),
    "WF_Vide": dict(baisser=True, crete=-1.0, cible=("r150", -20.2), piece=PIECE_ARME, queue=0.04, drive_max=3.0,
                    ref="Basique_Vide (crête -1, RMS150 -20,2 ; HQ_Vide -19,7)"),
    "WF_Sortie": dict(baisser=True, crete=-1.0, cible=("sonie", -19.9), piece=PIECE_ARME, queue=0.05,
                      ref="Basique_Sortie (RMS -21,0, sonie -20,1) et HQ_Sortie (RMS -20,9, sonie -19,6)"),
    "WF_Recharge": dict(baisser=True, crete=-1.0, cible=("sonie", -22.8), piece=PIECE_ARME, queue=0.06,
                        ref="Basique_Recharge (RMS -24,6, sonie -23,0) et HQ_Recharge (RMS -24,0, sonie -22,5)"),
    "WF_Inspect": dict(baisser=True, hp=40.0, drive_max=5.0, crete=-2.0, cible=("sonie", -18.9), piece=PIECE_ARME, queue=0.10,
                       ref="WG_Inspect (RMS -19,8, sonie -19,0) et HQ_Inspect (RMS -20,5, sonie -18,7)"),
    "WF_Attente_Fume": dict(baisser=True, crete=-2.0, cible=("sonie", -19.5), piece=PIECE_ARME, queue=0.10,
                            ref="HQ_Attente_Ebroue (RMS -21,5, sonie -19,0), -0,5 dB"),
    "WF_Attente_Croc": dict(baisser=True, crete=-2.0, cible=("sonie", -20.5), piece=PIECE_ARME, queue=0.10,
                            ref="entre HQ_Attente_Ebroue (sonie -19,0) et HQ_Attente_Barillet (sonie -21,8)"),
    "WF_Kill_1": dict(baisser=True, hp=45.0, crete=-1.0, cible=("s400", -11.2), piece=PIECE_KILL, queue=0.10, satur=1.3, drive_max=5.0,
                      ref="HQ_Kill_1 (sonie 400 ms -10,7) - 0,5 dB (Basique_Kill_1 -10,7)"),
    "WF_Kill_2": dict(baisser=True, hp=45.0, grave_db=-3.0, crete=-1.0, cible=("s400", -10.1), piece=PIECE_KILL, queue=0.10, satur=1.3, drive_max=5.0,
                      ref="HQ_Kill_2 (sonie 400 ms -9,6) - 0,5 dB (Basique_Kill_2 -9,4)"),
    "WF_Kill_3": dict(baisser=True, hp=45.0, grave_db=-3.0, crete=-1.0, cible=("s400", -9.4), piece=PIECE_KILL, queue=0.12, satur=1.3, drive_max=5.0,
                      ref="HQ_Kill_3 (sonie 400 ms -8,7) - 0,7 dB (Basique_Kill_3 -8,7)"),
    "WF_Kill_4": dict(baisser=True, hp=45.0, grave_db=-3.0, crete=-1.0, cible=("s400", -8.7), piece=PIECE_KILL, queue=0.14, satur=1.6, drive_max=6.5,
                      ref="HQ_Kill_4 (sonie 400 ms -7,9) - 0,8 dB (Basique_Kill_4 -7,8)"),
    "WF_Kill_5": dict(baisser=True, hp=45.0, grave_db=-3.0, crete=-1.0, cible=("s400", -6.9), piece=PIECE_KILL, queue=0.20, satur=1.8, drive_max=6.5,
                      ref="HQ_Kill_5 (sonie 400 ms -6,4) : visé -0,5 dB, obtenu -1,2 dB (limiteur plafonné à 6,5 dB pour garder le coup d'impact) ; +1,1 dB au-dessus du Kill_4 : le plus fort"),
    "WF_Finisher": dict(baisser=True, hp=40.0, crete=-1.0, cible=("sonie", -17.7), piece=PIECE_FIN, queue=0.15,
                        ref="HQ_Finisher (RMS -18,7, sonie -17,0) - 0,7 dB de sonie (WG_Finisher : sonie -17,4)"),
    "WF_Finisher_Special": dict(baisser=True, hp=40.0, crete=-1.0, cible=("sonie", -16.5), piece=PIECE_FIN, queue=0.15,
                                ref="HQ_Finisher_Special (RMS -17,3, sonie -16,2) - 0,3 dB ; +1,2 dB au-dessus de "
                                    "WF_Finisher"),
}

DRIVE = {}


def sonie(x):
    """Sonie approchée (pondération K simplifiée, sans porte) : pour comparer des timbres différents à RMS égal."""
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


def etagere(x, fc, gain_db, pente=0.5):
    """Étagère douce (FFT, phase nulle) : gain_db sous fc (pente en octaves)."""
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(n + 16)))
    f = np.fft.rfftfreq(Nf, 1 / SR)
    w = 1 / (1 + np.exp((np.log2(np.maximum(f, 1.0)) - np.log2(fc)) / pente))
    return np.fft.irfft(np.fft.rfft(x, Nf) * (1 + (10 ** (gain_db / 20) - 1) * w), Nf)[:n]


def finaliser(out, nom, crete=-1.0, cible=None, piece=PIECE_ARME, queue=0.03, satur=1.0, drive_max=4.0, ref="", g=None,
              baisser=False, hp=30.0, grave_db=0.0):
    """Pièce (réverbération courte de ws), passe-haut 30 Hz (rien d'inaudible qui mange la marge), retrait des aigus
    > 9 kHz, puis limiteur à anticipation (si besoin, pour atteindre la cible) et le mastering de bs (saturation
    douce, crête, 0,2 ms de montée, fondu de fin). baisser : au-dessus de la cible, on baisse le tout."""
    graine(g if g is not None else 9000 + sum(map(ord, nom)))
    if piece:
        out = ws.reverb(out, *piece)
    x = bande(out - np.mean(out), hp, SR / 2, 0.25)
    if grave_db:
        x = etagere(x, 160.0, grave_db)
    x = norm(bs.adoucir(x))

    def essai(gdb):
        return bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
    y, gdb = essai(0.0), 0.0
    if cible and niveau(y, cible[0]) < cible[1]:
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
    elif cible and baisser and niveau(y, cible[0]) > cible[1]:
        y = y * 10 ** ((cible[1] - niveau(y, cible[0])) / 20)
    DRIVE[nom] = gdb
    return y


SONS = {
    "WF_Tir_Couche": tir_couche,
    "WF_Tir_Meca": tir_meca,
    "WF_Vide": vide,
    "WF_Sortie": sortie,
    "WF_Recharge": recharge,
    "WF_Inspect": inspect,
    "WF_Attente_Fume": attente_fume,
    "WF_Attente_Croc": attente_croc,
    "WF_Kill_1": lambda: kill(1),
    "WF_Kill_2": lambda: kill(2),
    "WF_Kill_3": lambda: kill(3),
    "WF_Kill_4": lambda: kill(4),
    "WF_Kill_5": lambda: kill(5),
    "WF_Finisher": finisher,
    "WF_Finisher_Special": finisher_special,
}

MIXES = {}


def fabriquer(nom):
    p = dict(NIVEAUX[nom])
    p.pop("ref", None)
    m = SONS[nom]()
    MIXES[nom] = m
    return finaliser(m.x if isinstance(m, Mix) else m, nom, **p)


# ============================================================ MESURES (pour SONS.md)
# ("A", libellé, instant, bande, contrat?, avant, après, première) : attaque (bs.attaque : passage à 30 % de la montée)
# ("M", libellé, instant, bande, contrat?, demi-fenêtre)           : maximum d'un souffle / d'un rugissement
# ("Z", libellé, début, fin, bande)                                : zone continue (début / max / fin mesurés)
def A(lib, t, bande_=None, contrat=True, avant=0.012, apres=0.020, premiere=True):
    return ("A", lib, t, bande_, contrat, avant, apres, premiere)


def M(lib, t, bande_=(150, 4000), contrat=True, demi=0.06):
    return ("M", lib, t, bande_, contrat, demi)


def Z(lib, t0, t1, bande_=None, marge=0.05):
    return ("Z", lib, t0, t1, bande_, marge)


def autour(f, k=0.05):
    return (f * (1 - k), f * (1 + k))


def evenements():
    E = {}
    E["WF_Tir_Couche"] = [A("FWOOMP d'embrasement (poser la détonation ici)", TIR["coup"], None),
                          Z("crépitement de braises qui retombe", 0.0, 0.6, (2500, None)),
                          Z("petite queue de grognement", TIR["grogne"], 0.82, (40, 200))]
    E["WF_Tir_Meca"] = [A("le chien s'abat + le barillet indexe", TIR["coup"], (1500, None)),
                        A("la mâchoire se referme (claquement os / métal)", TIR["machoire"], (1500, None), True,
                          0.010, 0.010)]
    V = VIDE
    E["WF_Vide"] = [A("tir à vide (clic sec)", V["clic"], (1500, None)),
                    Z("la gueule crachote (pff étouffé)", *V["crachote"], (100, 900), 0.0)]
    E["WF_Vide"] += [A("braise qui pète %d" % (i + 1), t, (1500, None), False, 0.008, 0.010, False)
                     for i, t in enumerate(V["braises"])]
    S = SORTIE_T
    E["WF_Sortie"] = [Z("le dragon se réveille : inspiration grave qui monte", *S["reveil"], (150, 1500), 0.0),
                      Z("raclement d'écailles", *S["reveil"], (2500, None), 0.0),
                      A("il FRAPPE : fwoomp de flammes", S["frappe"], (40, 2000), True, 0.012, 0.010),
                      M("sommet du rugissement court", S["sommet"], (60, 1500), True, 0.03),
                      A("calé : CLAC de mâchoire + claque de la crosse", S["cale"], (1500, None), True, 0.012, 0.008),
                      A("chien armé (clic)", S["arme"], (1500, None), True, 0.010, 0.010),
                      Z("la lave chauffe (crépitement qui gonfle)", *S["lave"], (2500, None), 0.0)]
    Q = RECH
    ev = [A("loquet (clic)", Q["loquet"], (1500, None)),
          Z("le barillet bascule (glissé métallique)", 0.10, 0.21, (2000, 7000), 0.0),
          A("la tige pousse les douilles (cliquetis)", Q["tige"], (1500, None)),
          A("sifflement de vapeur (douilles brûlantes)", Q["tige"] + 0.004, (3000, 8500), False, 0.008, 0.015),
          Z("les 6 douilles tombent (tintements + grésillement)", 0.40, 0.75, (2800, 6000), 0.0)]
    ev += [A("douille %d" % (i + 1), t, (2800, 6000), False, 0.006, 0.010, False) for i, t in enumerate(Q["douilles"])]
    for i, (t, nm) in enumerate(zip(Q["cartouches"], TICS)):
        ev.append(A("cartouche %d : clic net" % (i + 1), t, (1500, None), True, 0.008, 0.008))
        ev.append(A("cartouche %d : tic de braise (%s)" % (i + 1, nm.replace("b", "♭")), t + 0.003,
                    autour(hz(nm), 0.04), False, 0.006, 0.010, False))
    ev += [A("le barillet se referme (CLAC)", Q["fermeture"], (1500, None)),
           A("la gueule s'ouvre (grincement de mâchoire)", Q["ouvre"], (400, 1400), True, 0.010, 0.012),
           A("le dragon EXPIRE : jet de vapeur", Q["vapeur"][0], (3000, 8500), True, 0.010, 0.012),
           Z("jet de vapeur (part fort et retombe)", *Q["vapeur"], (3000, 8500)),
           Z("grognement grave", *Q["vapeur"], (40, 200), 0.0),
           A("la gueule se referme (clac doux)", Q["ferme"], (1500, None), True, 0.010, 0.010),
           A("chien armé (clic)", Q["chien"], (1500, None), True, 0.010, 0.010),
           A("« prêt » : grondement grave", Q["pret"], (30, 200), True, 0.010, 0.015)]
    E["WF_Recharge"] = ev
    I = INSP
    E["WF_Inspect"] = [Z("on lève l'arme, la tête tourne (souffle + écailles)", I["leve"][0], I["leve"][1], (150, 4000)),
                       A("œil 1 : « fff » d'embrasement", I["yeux"][0], (700, 4000), True, 0.010, 0.012),
                       A("œil 2 : « fff »", I["yeux"][1], (700, 4000), False, 0.010, 0.012, False),
                       Z("début de grognement", I["yeux"][0], 0.78, (40, 200)),
                       A("la gueule s'ouvre lentement (grincement)", I["ouvre"][0], (400, 1400), True, 0.010, 0.012),
                       Z("grincement de mâchoire", *I["ouvre"], (400, 1400)),
                       Z("le dragon EXPIRE (souffle chaud qui gronde)", *I["expire"], (100, 1500)),
                       A("la gueule claque (CLAC)", I["clac"], (1500, None)),
                       M("on tourne l'arme : souffle (max)", I["flanc"][2], (150, 4000), False, 0.1),
                       Z("on montre le flanc (souffle)", I["flanc"][0], I["flanc"][1], (150, 4000)),
                       A("battement de cœur 1 (THUMP)", I["coeur"][0], (30, 200), True, 0.012, 0.012),
                       A("battement de cœur 2 (thump)", I["coeur"][1], (30, 200), True, 0.012, 0.012),
                       Z("coup de poignet (souffle)", I["poignet"][0], I["poignet"][1], (150, 4000)),
                       A("gerbe d'étincelles", I["gerbe"], (2500, None), True, 0.008, 0.010),
                       A("retour en main (clac)", I["retour"], (1500, None), True, 0.006, 0.010),
                       Z("traîne de braises", I["retour"] + 0.03, 3.40, (2500, None), 0.0)]
    F = FUME
    E["WF_Attente_Fume"] = [Z("inspiration grave qui monte", *F["inspire"], (100, 1500), 0.0),
                            Z("fumée par les naseaux (expiration douce)", *F["expire"], (100, 1500), 0.0)]
    E["WF_Attente_Fume"] += [A("braise qui pète %d" % (i + 1), t, (1500, None), False, 0.008, 0.010)
                             for i, t in enumerate(F["braises"])]
    E["WF_Attente_Fume"] += [A("petit grognement de fin", F["grogne"], (40, 400), True, 0.010, 0.015)]
    C = CROC
    E["WF_Attente_Croc"] = [A("CLAC n°1 + étincelles", C["clac"][0], (1500, None)),
                            A("CLAC n°2 (plus fort) + étincelles", C["clac"][1], (1500, None)),
                            Z("grognement court qui retombe", *C["grogne"], (40, 400), 0.0)]
    for nk in range(1, 6):
        K = KILL[nk]
        ev = [A("le kill (%s)" % ("enclume + gerbe de braises" if nk < 5 else "tambour + gong + explosion de feu"),
                0.000, None)]
        ev += [A("coup %d (tambour de guerre)" % (i + 2), t, (30, 3000), False, 0.010, 0.012, False)
               for i, t in enumerate(K.get("coups", ()))]
        if "souffle" in K:
            ev.append(A("souffle de feu", K["souffle"], (300, 2500), False, 0.006, 0.012, False))
        if nk == 5:
            ev.append(M("rugissement du dragon (sommet)", 0.32, (60, 1500), False, 0.2))
        E["WF_Kill_%d" % nk] = ev
    F = FIN
    ev = [A("embrasement (fwoomp + grésillement)", F["embrase"], None),
          Z("le feu court sur tout le corps (rugissement qui monte)", *F["court"], (100, 2000), 0.0),
          A("le corps se fige en charbon (craquement sec)", F["fige"], (1500, None)),
          Z("fentes de lave qui crépitent", F["fentes"][0] + 0.03, F["fentes"][1], (2500, None), 0.0),
          Z("grondement grave", *F["fentes"], (30, 200), 0.0)]
    ev += [A("tic de métal qui refroidit %d" % (i + 1), t, (2000, 6000), False, 0.006, 0.010, False)
           for i, t in enumerate(F["tics"])]
    ev += [A("il S'EFFONDRE (craquement friable)", F["effondre"], (1500, None)),
           A("il S'EFFONDRE (coup sourd, 30-200 Hz)", F["effondre"], (30, 200), False, 0.010, 0.020),
           Z("les braises s'envolent (crépitement + vent)", F["envol"][0] + 0.15, F["envol"][1], (2500, None), 0.0)]
    E["WF_Finisher"] = ev
    F = FIN_S
    ev = [A("le sol se fend (BOUM grave)", F["fend"], (30, 200)),
          A("le sol se fend (roche qui craque)", F["fend"], (1500, None), False),
          Z("la lave bouillonne (grondement + bulles)", *F["bouillonne"], (40, 400)),
          Z("la tête de feu jaillit (rugissement de flammes qui monte)", *F["jaillit"], (100, 2000), 0.0)]
    ev += [A("tambour de guerre %d" % (i + 1), t, (30, 3000), True, 0.010, 0.012) for i, t in enumerate(F["tambours"])]
    ev += [A("RUGISSEMENT du dragon", F["rugit"], (60, 1500), True, 0.010, 0.012),
           M("rugissement (maximum)", 2.04, (60, 1500), False, 0.12),
           A("CHOMP : les mâchoires se referment", F["chomp"], (1500, None)),
           A("CHOMP (boum)", F["chomp"], (30, 200), False, 0.010, 0.015),
           A("la tête éclate en colonne de feu", F["colonne"], (300, 3000), True, 0.010, 0.012, False),
           Z("le feu retombe, pluie de cendres", F["retombe"][0] + 0.15, F["retombe"][1], (2500, None), 0.0)]
    E["WF_Finisher_Special"] = ev
    return E


DESCRIPTIONS = {
    "WF_Tir_Couche": "Couche de feu du tir, SOUS la détonation licenciée : FWOOMP d'embrasement (coup de pression grave "
                     "+ souffle dont la bande s'ouvre 300 Hz -> 2,6 kHz puis se referme, flammes qui roulent), braises "
                     "qui crépitent et retombent, grésillement, petite queue de grognement (0,20 -> 0,82).",
    "WF_Tir_Meca": "Le chien d'acier bleui s'abat et le barillet indexe (mécanique lourde et sèche, carcasse "
                   "d'obsidienne courte + bronze), puis la mâchoire se referme à 0,110 (dents d'ivoire + os + bronze).",
    "WF_Vide": "Tir à vide : clic sec et creux, puis la gueule crachote (« pff-pf-pf » étouffé) et 3 braises pètent.",
    "WF_Sortie": "Sortie : le dragon se réveille (inspiration grave qui monte + raclement d'écailles), il FRAPPE "
                 "(fwoomp + rugissement court, sommet 0,30), il se cale (CLAC de mâchoire + claque de la crosse), chien "
                 "armé, la lave chauffe (crépitement qui gonfle puis petit sifflement).",
    "WF_Recharge": "Recharge : loquet + barillet qui bascule, la tige pousse les douilles (cliquetis) + vapeur, 6 douilles "
                   "qui tintent et grésillent, 6 cartouches (clic net + tic de braise ré mi♭ fa sol la si♭), CLAC, la "
                   "gueule s'ouvre (grincement), le dragon expire la chaleur (grand jet de vapeur + grognement), clac "
                   "doux, chien armé, « prêt » (grondement + crépitement).",
    "WF_Inspect": "Inspection : souffle + écailles, les yeux s'allument (2 « fff » + grognement), la gueule s'ouvre "
                  "lentement (grincement), le dragon expire (souffle chaud + flammes), CLAC, le flanc, 2 battements de "
                  "cœur (la lave pulse), coup de poignet + gerbe d'étincelles, retour en main + braises.",
    "WF_Attente_Fume": "Attente « le dragon fume » : inspiration grave qui monte, fumée par les naseaux (expiration "
                       "douce, 3 braises qui pètent), petit grognement de fin.",
    "WF_Attente_Croc": "Attente « le dragon claque des mâchoires » : CLAC + étincelles, CLAC plus fort + étincelles, "
                       "grognement court qui retombe.",
    "WF_Kill_1": "Kill 1 : un coup d'enclume brillant (ré) + gerbe de braises.",
    "WF_Kill_2": "Kill 2 : enclume (fa) + un tambour de guerre grave à 0,150.",
    "WF_Kill_3": "Kill 3 : enclume (sol) + 2 tambours (0,140 / 0,280) + souffle de feu (0,300).",
    "WF_Kill_4": "Kill 4 : enclume (la) + 3 tambours qui accélèrent (0,160 / 0,280 / 0,365) + grognement + rugissement "
                 "de flammes.",
    "WF_Kill_5": "Kill 5 « WYRM » (le plus fort ; 6+ = le même un peu plus aigu) : gros tambour (la grave) + gong de "
                 "guerre en ré + grande explosion de feu + rugissement du dragon (0,04 -> 1,34) + gerbe de braises.",
    "WF_Finisher": "INCINÉRATION : embrasement (fwoomp + grésillement), le feu court sur le corps (rugissement de "
                   "flammes qui monte jusqu'à 0,80 puis s'étouffe), statue de charbon (craquement sec à 0,85), fentes "
                   "de lave qui crépitent + 4 tics de métal qui refroidit + grondement, IL S'EFFONDRE (craquement "
                   "friable + coup sourd + nuage de cendres), braises qui s'envolent dans un vent léger.",
    "WF_Finisher_Special": "WYRM'S MAW : le sol se fend (BOUM + roche), la lave bouillonne (grondement + bulles), la "
                           "tête de feu jaillit (fwoomp + flammes qui montent + débris), 3 tambours de guerre, "
                           "RUGISSEMENT (1,80), CHOMP (2,25 : claquement géant + boum), colonne de feu (2,40), le feu "
                           "retombe (crépitement + vent qui s'éteignent).",
}


def richesse(x):
    """Nombre de tiers d'octave (200 Hz - 9 kHz) à moins de 24 dB du plus fort : la « largeur » du spectre."""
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
    """Renvoie les lignes de SONS.md pour un son + la liste des écarts (contrat)."""
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    cache = {}
    lignes, ecarts = [], []
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, contrat, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            if contrat:
                ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s — crête locale %.1f dBFS"
                          % (lib, tm, t, (tm - t) * 1000, "" if contrat else " [repère interne]", cr))
        elif ev[0] == "M":
            _, lib, t, b, contrat, demi = ev
            e = lisse(env_bande(x, b), 0.020)
            i0, i1 = max(N(t - demi), 0), min(N(t + demi), len(e) - 1)
            tm = (i0 + int(np.argmax(e[i0:i1]))) / SR
            if contrat:
                ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s" % (lib, tm, t, (tm - t) * 1000,
                                                                               "" if contrat else " [repère interne]"))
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


def ecrire_sons_md():
    kills = [os.path.join(SORTIE, "WF_Kill_%d.wav" % k) for k in range(1, 6)]
    if all(os.path.exists(p) for p in kills):
        xs = [bs.lire_wav(p) for p in kills]
        serie = ("sonie des 400 premières ms %s ; sonie du fichier entier %s ; RMS %s ; richesse %s"
                 % (" -> ".join("%.1f" % sonie(x[:N(0.4)]) for x in xs),
                    " -> ".join("%.1f" % sonie(x) for x in xs), " -> ".join("%.1f" % ws.stats(x)[1] for x in xs),
                    " -> ".join(str(richesse(x)) for x in xs)))
    else:
        serie = "(série incomplète)"
    L = ["# Sons du Sheriff « WYRMFIRE » (revolver dragon) — synthèse : audio/wyrmfire/wyrmfire_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du",
         "fichier (= début de l'action en jeu), MESURÉS dans le .wav : attaque = passage à 30 % de la montée de",
         "l'enveloppe dans la bande indiquée (bs.attaque) ; souffles / rugissements = maximum de l'enveloppe lissée",
         "(20 ms) ; zones = début / maximum / fin de l'énergie (seuil 25 %) dans la bande. « Repère interne » = pas un",
         "moment du contrat. Sonie = pondération K simplifiée sans porte (nos sons sont bien plus graves que les",
         "références : on compare à sonie égale) ; richesse = nombre de tiers d'octave 200 Hz-9 kHz à moins de 24 dB",
         "du plus fort ; « < 200 Hz » = part d'énergie sous 200 Hz.", "",
         "## Pour caler et équilibrer",
         "- **Tir** : lancer la détonation licenciée, WF_Tir_Couche et WF_Tir_Meca au même instant (attaques à 0,000).",
         "  WF_Tir_Couche est déjà ≈ 8 dB sous une détonation normalisée (crête -8 dBFS) : la jouer au MÊME Volume que",
         "  la détonation. WF_Tir_Meca est au niveau de Basique_Tir_Meca / HQ_Tir_Meca (même Volume qu'eux, ≈ 0,45 x",
         "  la détonation) ; sa mâchoire claque à 0,110 (l'animation de la gueule se referme à ce moment-là).",
         "- **Série de kills WF_Kill_1..5** : la montée est DANS les fichiers (%s) :" % serie,
         "  même Volume pour les 5 (comme HQ_Kill_1..5 et Basique_Kill_1..5). 6e et plus : rejouer le 5 un peu plus",
         "  aigu (PlaybackSpeed 1,06 / 1,12…).",
         "- **Finishers** : même Volume que les finishers Hollyquill / Water Gun ; le Spécial est déjà 1,2 dB au-dessus.",
         "- **Gestes** (sortie, recharge, inspection, attentes) : même Volume que les sons équivalents des skins de base.",
         "- Si une animation est accélérée, régler PlaybackSpeed dans le même rapport.", ""]
    ecarts = []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = bs.lire_wav(chemin)
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre, bas = diagnostic(x)
        L.append("## %s.wav" % nom)
        L.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (RMS des 150 premières ms %.1f dBFS) ; sonie %.1f "
                 "(400 premières ms %.1f) ; richesse %d ; centre %d Hz ; < 200 Hz %.0f %% ; > 8 kHz %.2f %% ; "
                 "> 10 kHz %.3f %%" % (len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas,
                                      hf8, hf10))
        L.append("- référence de niveau : " + NIVEAUX[nom]["ref"])
        L.append("- " + DESCRIPTIONS[nom])
        lignes, ec = mesurer(nom, x)
        L += lignes
        ecarts += ec
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = fabriquer(nom)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre, bas = diagnostic(x)
        print("%-20s %.2f s crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f rich %2d centre %4d <200 %2.0f%% "
              ">8k %.2f%% >10k %.3f%% bords %.4f/%.4f limiteur %.1f dB"
              % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas, hf8, hf10,
                 abs(x[0]), abs(x[-1]), DRIVE.get(nom, 0.0)))
        if "--couches" in sys.argv and isinstance(MIXES.get(nom), Mix):
            print(MIXES[nom].rapport())
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (demandé %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
