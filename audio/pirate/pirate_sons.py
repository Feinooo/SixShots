# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « CURSED TREASURE » (Pirate, LEGENDARY) : ses 14 sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste, aucune mélodie connue.
Outils importés tels quels (jamais modifiés) : audio/moustique/moustique_sons.py (mq), qui charge lui-même audio/dawnlotus (dl : mesures,
niveaux, détecteur aveugle), audio/basique_sons.py (bs) et audio/watergun_sons.py (ws).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/pirate/pirate_sons.py [noms...]
        [--couches] part d'énergie de chaque couche   [--sans-md] ne réécrit pas SONS.md (plusieurs générations en parallèle)
        [--md] réécrit seulement SONS.md              [--verif] contrôles : bords, aigus, notes, pas masqués, comparaisons

Sortie (ici) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme log, traits clairs = moments du contrat)
+ SONS.md (durée, instants MESURÉS dans le .wav, crête, RMS, référence de niveau).

Direction : docs/pirate/DIRECTION_ARTISTIQUE.md §6-8 ; moments : docs/pirate/CONTRAT_SONS.md §2 (tables en MAJUSCULES : les changer
avec les animations). Gamme : ré dorien (ré mi fa sol la si do) ; le 5e kill et le couvercle se posent sur ré - la.

Les timbres, chacun un petit modèle physique :
  - DOUBLON : un disque d'or épais, libre. Ses modes (rapports 1 / 1,72 / 2,30 / 3,62 / 3,90 / 5,4 : ceux d'une plaque ronde) sont chacun
    un doublet qui bat (la pièce n'est jamais parfaitement ronde), la force de contact est longue (l'or est mou : 0,3 ms) donc aucun
    aigu perçant, tout s'éteint en 0,15-0,45 s, et la pièce a une masse : elle bascule et se pose en deux ou trois contacts ;
  - PLATINE À SILEX : gros ressort, cran de demi-armé puis plein armé (deux temps), silex qui racle l'acier, étincelles ;
  - FONTE : 8 modes graves très amortis (la fonte grise boit le son) ;
  - BOIS DE COQUE : planches de chêne (90-1800 Hz, 5-35 ms) ; il GRINCE par à-coups (colle puis glisse, 18-60 fois par seconde), chaque
    à-coup fait sonner la planche ;
  - VOLET DE SABORD : petit panneau épais + ferrure + charnière qui râle un instant ;
  - PETIT CANON : onde de choc (une poussée puis une dépression), poudre qui crépite, grave rond sans glissement de hauteur ;
  - SOUFFLE DE LA CALE : air grave (60-220 Hz) qui passe dans un volume accordé sur ré - la, et respire ;
  - TURQUOISE : verre soufflé (1-3 kHz), très bas niveau ;
  - LE TRÉSOR RÉSONNE : les pièces et les coups font sonner par sympathie des plaques d'or accordées sur ré - la (l'accord naît des coups
    eux-mêmes : ni cloche, ni orgue, ni chœur) ;
  - POUSSIÈRE D'OR : centaines de grains minuscules, de plus en plus rares.
Rien au-dessus de ~9 kHz. Une graine par élément (reproductible à l'octet près).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans les __pycache__ des autres dossiers
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("moustique_sons", os.path.join(AUDIO, "moustique", "moustique_sons.py"))
mq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mq)
dl, bs, ws = mq.dl, mq.bs, mq.ws

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps = bs.etincelle, bs.mat, bs.corps
graine, R, N, db, lisse, rms1, profil, bouts = dl.graine, dl.R, dl.N, dl.db, dl.lisse, dl.rms1, dl.profil, dl.bouts
Mix, env_bande, impulsions = dl.Mix, dl.env_bande, dl.impulsions
sonie, niveau, richesse, diagnostic = dl.sonie, dl.niveau, dl.richesse, dl.diagnostic
hz, lent, fin_douce, pile, dense, glissante, surface = mq.hz, mq.lent, mq.fin_douce, mq.pile, mq.dense, mq.glissante, mq.surface
SORTIE = ICI

CLIC, BAS, MED = (1500, None), (30, 260), (250, 3000)          # bandes de mesure
DOUBLONS = ("A5", "B5", "C6", "D6", "E6", "F6")                # les 6 doublons du barillet : un degré de ré dorien plus haut à chaque fois


# ============================================================ FRAPPER UN OBJET
def choc(dur):
    """La force du contact : une seule poussée arrondie (aire 1). Plus elle est longue, moins il y a d'aigus."""
    n = max(3, N(dur))
    s = np.sin(np.pi * (np.arange(n) + 0.5) / n) ** 1.5
    return s / s.sum()


def frappe(objet, d, contact=0.0003, dec=1.0, h=1.0, jumeau=0.5, ecart=0.005, poids=None, fmax=7400.0, juste=False):
    """Un objet frappé : ses modes partent ensemble (attaque franche), chacun doublé d'un jumeau à peine désaccordé ; le contact arrondit.
    juste : les doublets sont centrés sur la note demandée (pièces d'or accordées)."""
    fs, dcs, ams = objet
    ams = ams if poids is None else [a * p for a, p in zip(ams, poids)]
    t = T(d)
    x = np.zeros_like(t)
    for f, dc, a in zip(fs, dcs, ams):
        alea = R().uniform(-0.005, 0.005)
        f = f * h * (1 - 0.38 * ecart if juste else 1 + alea)
        if f > fmax or a <= 0:
            continue
        x += a * np.sin(2 * np.pi * f * t) * np.exp(-t / (dc * dec))
        if jumeau:
            f2 = f * (1 + (ecart if juste else ecart * R().uniform(0.4, 1.0) * R().choice([-1, 1])))
            x += jumeau * a * np.sin(2 * np.pi * f2 * t + R().uniform(-0.7, 0.7) * (0.35 if juste else 1.0)) * np.exp(-t / (dc * dec * 0.9))
    return norm(convol(x, choc(contact))[:len(t)])


FONTE = ([312, 498, 741, 1043, 1467, 2012, 2790, 3720], [0.052, 0.048, 0.041, 0.033, 0.025, 0.018, 0.012, 0.008], [0.70, 0.90, 1.0, 0.95, 0.80, 0.60, 0.42, 0.26])
PLATINE = ([1130, 1690, 2370, 3260, 4310, 5480], [0.0150, 0.0125, 0.0098, 0.0072, 0.0050, 0.0034], [0.75, 1.0, 0.90, 0.65, 0.42, 0.24])      # platine, noix, gâchette : acier épais, huilé
RESSORT = ([438, 704, 1090, 1660], [0.0190, 0.0150, 0.0110, 0.0080], [0.8, 1.0, 0.7, 0.4])                                                   # le grand ressort
COQUE = ([94, 146, 213, 304, 431, 611, 868, 1240, 1770], [0.034, 0.032, 0.028, 0.024, 0.019, 0.014, 0.010, 0.007, 0.0045], [0.45, 0.70, 0.90, 1.0, 0.95, 0.80, 0.60, 0.42, 0.26])
VOLET = ([238, 372, 551, 806, 1165, 1660, 2340], [0.024, 0.020, 0.0155, 0.0115, 0.0080, 0.0055, 0.0038], [0.60, 0.90, 1.0, 0.85, 0.65, 0.42, 0.24])
FERRURE = ([655, 1018, 1493, 2140, 2985, 3960], [0.0210, 0.0175, 0.0135, 0.0100, 0.0068, 0.0045], [0.70, 1.0, 0.90, 0.65, 0.42, 0.25])
CUIVRE = ([692, 1086, 1571, 2240, 3050], [0.0115, 0.0098, 0.0078, 0.0056, 0.0038], [0.9, 1.0, 0.75, 0.45, 0.25])                              # douille noircie : matte


# ============================================================ LES PIÈCES D'OR
DISQUE = (1.0, 1.72, 2.30, 3.62, 3.90, 5.40)                   # modes d'un disque épais libre
DISQUE_DEC = (1.0, 0.80, 0.66, 0.42, 0.37, 0.22)


def piece(g, f, d=0.42, dec=0.052, contact=0.00030, plat=0.5, clair=1.0, poids=0.45, tic=0.30, pose=3, ecart=0.0050):
    """Un doublon qui touche quelque chose : tintement rond et mat, et la masse de l'or dessous.
    dec : extinction du premier mode (s ; -60 dB en 6,9 dec) ; plat : 0 = il tombe sur la tranche, 1 = à plat ; pose : nombre de contacts (il
    bascule d'un bord sur l'autre) ; poids : le choc sourd ; tic : le bruit du contact."""
    graine(g)
    n = N(d)
    out = np.zeros(n)
    t, a = 0.0, 1.0
    dt = R().uniform(0.0055, 0.0085)
    for i in range(pose):
        p = float(np.clip(plat + (0.35 if i % 2 else 0.0), 0, 1))
        am = [1.0, 0.34 + 0.50 * p, 0.86 - 0.30 * p, 0.34, 0.30, 0.11]
        am = [q * clair ** (0.55 * k) for k, q in enumerate(am)]
        L = d - t
        if L < 0.02:
            break
        x = frappe(([f * r for r in DISQUE], [dec * r for r in DISQUE_DEC], am), L, contact, jumeau=0.62, ecart=ecart, fmax=6800.0, juste=True)
        poser(out, x, t, a)
        poser(out, etincelle(1500, 5200, 0.00035), t, tic * a)
        if poids:
            poser(out, mat(210, 950, 0.0065, min(0.05, L), 0.0004), t, poids * a)
            poser(out, corps(190, 118, 0.0095, min(0.07, L)), t, 0.75 * poids * a)
        t += dt
        dt *= R().uniform(0.72, 0.95)
        a *= R().uniform(0.34, 0.50)
    return fin_douce(norm(out), d)


def egal(x, cible=-14.0):
    """Même force à l'oreille (sonie des 90 premières ms) pour des pièces de hauteurs différentes ; crête plafonnée à 1,15."""
    k = 10 ** ((cible - sonie(x[:N(0.09)])) / 20)
    return x * min(k, 1.15 / np.max(np.abs(x)))


def doublon(g, f, d=0.55, dec=0.062, masse=1.0, table=0.8, plein=1.8, clair=1.0, grave=82.0, pose=0.0):
    """LE doublon maudit qui CLAQUE : une grosse pièce posée d'un coup sur le chêne. La pièce, la planche, la main derrière."""
    out = piste(d)
    poser(out, piece(g, f, d, dec, 0.00022, 0.75, clair, 0.5, 0.65, 3), 0, 1.15)
    graine(g + 1)
    poser(out, piece(g + 2, 0.5 * f * 1.006, min(d, 0.3), 0.6 * dec, 0.00042, 0.9, 0.7, 0.0, 0.0, 1), 0, 0.42 * masse)      # l'épaisseur du métal, une octave dessous
    graine(g + 3)
    poser(out, frappe(COQUE, min(d, 0.25), 0.00055, 1.0, 1.12, 0.5), 0, table)
    poser(out, mat(230, 2300, 0.0050, 0.05, 0.0002), 0, 0.55 * table)
    if pose:                                                                   # elle finit de se poser : de tout petits contacts de plus en plus serrés
        t, dt, a = 0.150, 0.082, pose
        for i in range(7):
            if t > d - 0.06:
                break
            poser(out, piece(g + 20 + i, f * (1 + 0.01 * (-1) ** i), 0.15, 0.024, 0.00030, 0.9, 0.9, 0.35, 0.35, 1), t, a)
            t, dt, a = t + dt, 0.74 * dt, 0.80 * a
    if masse:
        n = N(min(d, 0.35))
        t = np.arange(n) / SR
        f1 = grave * (1 + 0.55 * np.exp(-t / 0.010))
        s = np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-t / 0.030) + 0.55 * np.sin(4 * np.pi * np.cumsum(f1) / SR + 0.4) * np.exp(-t / 0.026)
        poser(out, norm(s * (1 - np.exp(-t / 0.0007))), 0, 0.40 * masse)
    return fin_douce(dense(out, plein), d)


def _banque(g, notes, k, d=0.30, dec=(0.022, 0.046), poids=0.20, clair=1.0, tic=0.28):
    graine(g)
    gr = R().integers(1, 10 ** 8, k)
    de = R().uniform(*dec, k)
    pl = R().random(k)
    dt = R().uniform(-0.14, 0.14, k)
    return [piece(int(gr[i]), hz(notes[i % len(notes)]) * 2 ** (dt[i] / 12), d, de[i], 0.00028, pl[i], clair, poids, tic, int(2 + (i % 2))) for i in range(k)]


def cascade(g, d, instants, forces, notes=("A5", "D6", "E6", "F6", "A6", "D6", "G6", "A5"), k=18, tient=0.30, **kw):
    """Des pièces qui tombent sur des pièces : chacune sa hauteur, sa tranche, sa force. instants (s) et forces : tableaux. Les faibles sont
    étouffées par le tas (courtes), les fortes sonnent."""
    bq = _banque(g, notes, k, tient, **kw)
    graine(g + 7)
    ordre = R().integers(0, k, len(instants))
    out = piste(d + 0.4)
    fm = np.max(forces)
    for i, (t, a) in enumerate(zip(instants, forces)):
        q = bq[int(ordre[i])]
        if a < 0.7 * fm:
            q = q * np.exp(-np.arange(len(q)) / SR / 0.022)
        poser(out, q, t, a)
    return norm(out[:N(d)] * bouts(N(d), 0.0001, 0.05))


def tirages(g, n, a, b, prof=None, ecart=0.006):
    """n instants entre a et b tirés selon prof(u), jamais deux à moins d'« ecart » s (on entend des pièces, pas du bruit)."""
    graine(g)
    us = dl._tirer(prof, 6 * n)
    ts = []
    for u in us:
        v = a + u * (b - a)
        if len(ts) < n and all(abs(v - w) >= ecart for w in ts):
            ts.append(v)
    return np.sort(ts)


def piece_en_vol(g, f, d, tours=(8.0, 17.0, 6.5), sommet=0.55, dec=0.36, air=0.16):
    """La pièce tourne sur elle-même en l'air : elle rayonne par ses deux faces, donc on l'entend battre deux fois par tour. Elle accélère
    sous la chiquenaude puis ralentit ; un peu d'air brassé avec elle."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    a, m, b = tours
    v = np.where(u < sommet, a + (m - a) * np.sin(0.5 * np.pi * np.clip(u / sommet, 0, 1)), b + (m - b) * np.cos(0.5 * np.pi * np.clip((u - sommet) / (1 - sommet), 0, 1)))
    ph = 2 * np.pi * np.cumsum(v) / SR
    face = 0.5 + 0.5 * np.cos(2 * ph)                                         # vers nous : fort ; de chant : presque rien
    x = np.zeros(n)
    for i, (r, q, w) in enumerate(zip(DISQUE[:5], (1.0, 0.85, 0.70, 0.40, 0.34), (1.0, 0.62, 0.55, 0.20, 0.15))):
        fd = f * r * (1 + 0.0022 * np.sin(2 * ph + i))
        p = 2 * np.pi * np.cumsum(fd) / SR
        x += w * np.exp(-(t / (dec * q)) ** 1.3) * (np.sin(p) + 0.6 * np.sin(p * (1 + 0.0032 * (-1) ** i) + 0.8)) * (0.16 + 0.84 * face ** (1.0 + 0.15 * i))
    x = norm(x)
    y = norm(bande(bruit(d), 420, 2400, 0.4) * (0.10 + 0.90 * face ** 1.6) * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.6)
    return norm((x + air * y) * bouts(n, 0.0004, 0.02))


def poussiere(g, d, densite=520.0, dec=0.11, notes=("A6", "D7", "E7", "F7", "A7", "D6"), air=0.22, attaque=0.0015, grave=1.0):
    """Poussière d'or : des grains minuscules (éclats de la même matière que les pièces), serrés puis de plus en plus rares, et le voile d'air
    qui les porte. Ni sable ni clochettes : chaque grain dure 3 à 12 ms."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    bq = []
    for i in range(20):
        f = hz(notes[i % len(notes)]) * 2 ** (R().uniform(-0.6, 0.6) / 12) * grave
        dc = R().uniform(0.003, 0.012)
        q = frappe(([f, 1.72 * f, 2.30 * f], [dc, 0.7 * dc, 0.5 * dc], [1.0, 0.6, 0.35]), 0.06, 0.00016, jumeau=0.5, ecart=0.01, fmax=6800.0)
        poser(q, etincelle(2000, 6000, 0.0002), 0, 0.35)
        bq.append(norm(q))
    p = np.exp(-t / dec) * np.clip(t / attaque, 0, 1) * np.clip((d - t) / (0.35 * d), 0, 1) ** 0.6
    out = np.zeros(n)
    lam = densite * p
    k = int(R().poisson(lam.sum() / SR))
    for i in (np.sort(R().choice(n, max(k, 1), p=lam / lam.sum())) if lam.sum() > 0 else ()):
        poser(out, bq[int(R().integers(20))], i / SR, min(R().exponential(0.55) + 0.12, 1.6) * (0.35 + 0.65 * p[i]))
    a = norm(bande(bruit(d), 700, 3600, 0.45)) * p ** 0.8 * np.exp(0.18 * lent(d, 18.0, 3.0))
    return norm((norm(out) + air * a) * bouts(n, 0.0002, 0.04))


# ============================================================ LA PLATINE À SILEX, LA FONTE
def silex(g, d=0.10, racle=0.016, feu=0.45, clair=1.0):
    """Le silex claque sur la batterie : choc de pierre, 16 ms de raclage qui descend (la pierre arrache l'acier), une gerbe d'étincelles."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = piste(d)
    poser(out, etincelle(1300, 7600, 0.0005), 0, 0.95)
    poser(out, frappe(([1480, 2310, 3370, 4620], [0.0040, 0.0034, 0.0026, 0.0018], [0.8, 1.0, 0.8, 0.5]), 0.05, 0.00016, 1.0, clair), 0, 0.85)
    m = N(racle + 0.010)
    u = np.arange(m) / SR
    lam = 5200.0 * np.clip(u / 0.0012, 0, 1) * np.exp(-np.maximum(u - 0.3 * racle, 0) / (0.45 * racle))
    gr = convol(impulsions(lam, 0.9), dl.modes_ir([2150 * clair, 3060 * clair, 4180 * clair, 5350 * clair], [0.0030, 0.0025, 0.0018, 0.0013], [0.8, 1.0, 0.8, 0.5], 0.02))[:n]
    r = piste(d)
    poser(r, gr)
    poser(out, norm(r), 0.0010, 0.55)
    f = norm(bande(bruit(d), 1700, 6200, 0.35) * np.clip(t / 0.003, 0, 1) * np.exp(-t / 0.013))
    poser(out, f, 0.002, 0.30 * feu)
    for i in range(int(9 * feu) + 2):
        poser(out, etincelle(2400, 7000, 0.0003), 0.006 + R().exponential(0.018), feu * R().uniform(0.10, 0.42))
    return fin_douce(out[:n], d)


def braise(g, d, n=14, prof=None, fin=0.35):
    """Le silex crépite : de petites étincelles séparées, sèches, sur un souffle de braise."""
    graine(g)
    m = N(d)
    out = piste(d)
    ts = np.sort(dl._tirer(prof, n)) * (d - 0.012)
    ts[0] = 0.0
    for i, t in enumerate(ts):
        a = R().uniform(0.25, 1.0) if i else 1.0
        poser(out, etincelle(1700, 6800, R().uniform(0.0002, 0.0006), 0.008), t, a)
        fr = R().uniform(1500, 3600)
        poser(out, frappe(([fr, 1.61 * fr], [0.0030, 0.0020], [1.0, 0.6]), 0.02, 0.00012), t, 0.55 * a)
    p = np.ones(m) if prof is None else prof(np.linspace(0, 1, m))
    s = norm(bande(bruit(d), 1100, 4200, 0.4) * p * np.exp(0.35 * lent(d, 40.0, 8.0)))
    return norm((norm(out) + fin * s) * bouts(m, 0.0001, min(0.03, 0.3 * d)))


def cran(g, h=1.0, lourd=1.0, gras=1.0):
    """Un cran du barillet : l'arrêtoir tombe dans son encoche. Lourd, huilé : un « tok » d'acier épais, jamais un tic de montre."""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, etincelle(1500, 6500, 0.0004), 0, 0.62)
    poser(out, frappe(PLATINE, 0.07, 0.00018, 0.9, h), 0, 0.62)
    poser(out, frappe(FONTE, d, 0.00030, 0.42, h), 0.0003, 0.50 * lourd)
    poser(out, mat(280 * h, 1700, 0.0042), 0, 0.48 * gras)
    poser(out, corps(250 * h, 128 * h, 0.0090, 0.06), 0, 0.42 * lourd)
    return fin_douce(out, d)


CHIEN_C2 = 0.026         # dans chien_arme, le plein armé (le coup principal) arrive 26 ms après le demi-armé


def chien_arme(g, d=0.20, h=1.0, premier=0.42):
    """Le chien de platine se relève en DEUX temps : demi-armé, le grand ressort qui se bande, plein armé (à CHIEN_C2)."""
    graine(g)
    c = CHIEN_C2
    out = piste(d)
    poser(out, etincelle(1700, 6500, 0.0004), 0, 0.55 * premier)
    poser(out, frappe(PLATINE, 0.05, 0.00020, 0.7, 1.12 * h), 0, 0.75 * premier)
    poser(out, mat(400, 2000, 0.0030), 0, 0.50 * premier)
    m = N(c - 0.006)                                                          # le ressort se bande : raclement gras
    lam = 2600.0 * np.linspace(0.3, 1.0, m)
    poser(out, norm(convol(impulsions(lam, 0.8), dl.modes_ir([880, 1420, 2210], [0.004, 0.003, 0.002], [1.0, 0.8, 0.5], 0.02))[:m] * np.linspace(0.2, 1, m)), 0.005, 0.10)
    poser(out, etincelle(1300, 7200, 0.0006), c, 0.88)
    poser(out, frappe(PLATINE, 0.09, 0.00020, 1.15, 0.94 * h), c, 0.80)
    poser(out, frappe(RESSORT, 0.10, 0.00035, 1.0, h), c, 0.46)
    poser(out, frappe(FONTE, d - c, 0.00035, 0.55, h), c + 0.0003, 0.40)
    poser(out, mat(260, 1900, 0.0058), c, 0.52)
    poser(out, corps(205, 104, 0.0150, 0.10), c, 0.52)
    return fin_douce(out, d)


def chien_abattu(g, d=0.17):
    """Au tir : le grand ressort lâche, le chien s'abat, le barillet indexe 3 ms après. Lourd et serré."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1200, 7600, 0.0006), 0, 1.0)
    poser(out, frappe(PLATINE, 0.09, 0.00018, 1.0, 0.92), 0, 0.80)
    poser(out, frappe(RESSORT, 0.10, 0.00035, 0.9), 0, 0.52)
    poser(out, frappe(FONTE, d, 0.00035, 0.62), 0.0003, 0.55)
    poser(out, mat(210, 1800, 0.0062), 0, 0.66)
    poser(out, corps(195, 92, 0.0200, 0.13), 0, 0.66)
    poser(out, etincelle(2000, 7000, 0.0003), 0.0032, 0.36)
    poser(out, frappe(PLATINE, 0.05, 0.00016, 0.6, 1.2), 0.0034, 0.30)
    return fin_douce(out, d)


def clac(g, d=0.36):
    """Le barillet se referme : CLAC de fonte et de bronze, verrou 5 ms après."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(900, 7600, 0.0008), 0, 1.0)
    poser(out, frappe(FONTE, 0.30, 0.00026, 1.0, 1.0), 0, 0.92)
    poser(out, frappe(PLATINE, 0.12, 0.00018, 1.3, 0.86), 0, 0.62)
    poser(out, mat(180, 1700, 0.0085), 0, 0.72)
    poser(out, corps(176, 82, 0.0300, 0.2), 0, 0.78)
    poser(out, frappe(COQUE, 0.16, 0.00050, 0.8, 1.2), 0.0005, 0.40)
    poser(out, etincelle(1900, 7200, 0.0005), 0.0052, 0.62)
    poser(out, frappe(PLATINE, 0.09, 0.00018, 1.1, 1.08), 0.0054, 0.62)
    return fin_douce(out, d)


def paume(g, lourd=1.0, d=0.26):
    """Calée en main : choc plein, bois + fonte (la crosse dans la paume, le métal qui suit)."""
    graine(g)
    out = piste(d)
    poser(out, mat(240, 2500, 0.0050, 0.05, 0.0003), 0, 0.95)
    poser(out, frappe(COQUE, 0.20, 0.00045, 1.05, 1.18), 0, 0.92)
    poser(out, frappe(FONTE, d, 0.00040, 0.75), 0.0006, 0.50)
    poser(out, mat(90, 700, 0.0150, 0.12, 0.0009), 0, 0.62)
    poser(out, corps(142, 70, 0.0280, 0.17), 0, 0.80 * lourd)
    poser(out, etincelle(1300, 6500, 0.0005), 0, 0.42)
    return fin_douce(out, d)


def cuir(g, d, prof=None):
    """Cuir épais qui plie : petits craquements gras et serrés (250-1500 Hz), sans une seule note."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, 0.45, 2.5) if prof is None else np.asarray(prof, float)[:n]
    v = np.exp(0.7 * lent(d, 14.0, 3.0))
    ir = dl.modes_ir([285, 430, 660, 985, 1450], [0.0065, 0.0055, 0.0042, 0.0030, 0.0020], [0.8, 1.0, 0.9, 0.6, 0.35], 0.04)
    x = norm(convol(impulsions(330.0 * p * v / np.mean(v), 1.1), ir)[:n]) + 0.35 * norm(bande(bruit(d), 350, 1900, 0.4) * p * v)
    return norm(x * bouts(n, 0.001, 0.02))


def glisse_metal(g, d, f_a=900.0, f_b=2100.0, pic=0.6, raideur=3.0):
    """Le métal lourd glisse contre le cuir : raclement grave et serré dont la couleur monte."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, pic, raideur)

    def c(tt):
        return f_a * (f_b / f_a) ** min(max(tt / d, 0.0), 1.0)
    x = convol(impulsions(2400.0 * p + 1.0, 0.8), dl.modes_ir([870, 1310, 1960, 2840, 3900], [0.010, 0.008, 0.006, 0.0042, 0.003], [0.9, 1.0, 0.8, 0.5, 0.3], 0.05))[:n]
    y = filtre_mobile(bruit(d), lambda tt: 0.7 * c(tt), lambda tt: 1.5 * c(tt), 0.25)
    return norm((norm(x) + 0.8 * norm(y)) * p * bouts(n, 0.001, 0.015))


def geste(g, d, f0=210.0, f1=640.0, f2=300.0, pic=0.5, raideur=3.5):
    """L'arme lourde passe dans l'air : souffle rond et sombre."""
    return dl.souffle_geste(g, d, f0, f1, f2, pic, 0.35, raideur)


# ============================================================ LE BOIS DU NAVIRE
def planche(g, h=1.0, d=0.24, dec=1.0, dur=0.7, fer=0.0, poids=0.5):
    """Un coup de bois massif. h < 1 : plus grosse pièce ; dur : l'attaque ; fer : une ferrure qui suit."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(900, 5200, 0.0006), 0, 0.55 * dur)
    poser(out, frappe(COQUE, d, 0.00050 / h ** 0.5, dec, h), 0, 1.0)
    poser(out, mat(190 * h, 1700 * h ** 0.4, 0.0075 * dec, 0.08), 0, 0.62)
    if poids:
        poser(out, corps(150 * h, 78 * h, 0.022 * dec, min(d, 0.2)), 0, poids)
    if fer:
        poser(out, frappe(FERRURE, min(d, 0.15), 0.00022, 1.0), 0.0012, fer)
    return fin_douce(out, d)


def volet(g, h=1.0, d=0.12, ouvre=True, fort=1.0):
    """Un volet de sabord. Ouvert : la ferrure lâche, le panneau tape la butée, la charnière râle un instant. Fermé : un seul coup plein."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1100, 6200, 0.0005), 0, 0.70)
    poser(out, frappe(VOLET, d, 0.00036, 1.0 if ouvre else 1.35, h), 0, 1.0)
    poser(out, mat(260 * h, 1900, 0.0052), 0, 0.55)
    poser(out, frappe(FERRURE, min(d, 0.10), 0.00020, 0.9, 1.05 * h), 0.0009, 0.42)
    poser(out, corps(178 * h, 108 * h, 0.0130, 0.08), 0, 0.42 * fort)
    if ouvre:
        L = min(0.048, d - 0.02)
        m = N(L)
        u = np.linspace(0, 1, m)
        ph = np.cumsum(85.0 * (2.1 ** u) * np.exp(0.10 * lent(L, 60.0, 12.0))) / SR
        ex = np.zeros(m)
        ex[np.flatnonzero(np.diff(np.floor(ph)) > 0)] = 1.0
        q = convol(ex, dl.modes_ir([620 * h, 930 * h, 1410 * h, 2050 * h], [0.0052, 0.0044, 0.0034, 0.0024], [0.8, 1.0, 0.8, 0.45], 0.03))[:m]
        poser(out, norm(q * np.sin(np.pi * u) ** 0.8), 0.012, 0.20)
    return fin_douce(out, d)


def grincement(g, d, f_a=26.0, f_m=96.0, f_b=48.0, pic=0.55, h=1.0, sec=1.0, prof=None, medium=0.75):
    """La coque craque : le bois colle puis glisse, f_a -> f_m -> f_b fois par seconde (irrégulier : d'abord des grains, puis une plainte), et chaque à-coup fait sonner la planche
    (90-430 Hz, un peu de médium pour les petits haut-parleurs). Granulaire et bref : jamais une note, jamais une porte de film."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    v = np.where(u < pic, f_a * (f_m / f_a) ** (u / pic), f_m * (f_b / f_m) ** ((u - pic) / (1 - pic)))
    v = v * np.exp(0.09 * lent(d, 5.0, 0.8) + 0.020 * lent(d, 70.0, 15.0))
    ph = np.cumsum(v) / SR + 0.97
    k = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    p = (0.30 + 0.70 * forme_cloche(n, pic, 2.2)) if prof is None else np.asarray(prof, float)[:n]
    ex = np.zeros(n)
    ex[k] = np.exp(0.16 * R().standard_normal(len(k))) * p[k]
    fs = np.array([104, 149, 203, 268, 352, 462, 655, 915, 1290]) * h
    ir1 = dl.modes_ir(fs, [0.016, 0.016, 0.015, 0.013, 0.011, 0.009, 0.0065, 0.0050, 0.0036], [0.30, 0.55, 0.85, 1.0, 1.0, 0.85, 0.80 * medium, 0.62 * medium, 0.42 * medium], 0.09)
    ir2 = dl.modes_ir(fs * 1.13, [0.015, 0.015, 0.014, 0.012, 0.010, 0.008, 0.006, 0.0046, 0.0034], [0.25, 0.50, 0.80, 0.95, 1.0, 0.90, 0.90 * medium, 0.68 * medium, 0.46 * medium], 0.09)
    ex = convol(ex, choc(0.0009 / sec))[:n]
    x = norm(convol(ex * (1 - u), ir1)[:n] + convol(ex * u, ir2)[:n])       # la planche se tend : la couleur monte à peine
    fr = bande(bruit(d), 240 * h, 1300 * h, 0.4) * (np.mod(ph, 1.0) ** 2.0) * p      # le frottement monte avant chaque à-coup
    return norm((x + 0.08 * norm(fr)) * bouts(n, 0.0005, min(0.04, 0.25 * d)))


# ============================================================ LE CANON, LE SOUFFLE, LA LUEUR
def canon(g, taille=1.0, d=0.9, claque=1.0, long_=1.0, note=73.4, poudre=0.5):
    """Un petit canon de pont : onde de choc (poussée, dépression), poudre qui déchire puis crépite, grave rond posé sur ré (73 Hz). Le grave ne
    glisse pas : c'est une explosion dans un tube, pas une grosse caisse."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    tp = 0.0046 * taille ** 0.5
    onde = (1 - t / tp) * np.exp(-1.15 * t / tp) * np.clip(t / 0.00025, 0, 1)
    poser(out, norm(bande(onde, 26, 2600, 0.4)), 0, 0.72)
    s = np.zeros(n)
    for f, a, dc in ((note, 1.0, 0.085), (1.5 * note, 0.62, 0.066), (2 * note, 0.42, 0.046), (3.02 * note, 0.20, 0.030)):
        s += a * np.sin(2 * np.pi * f * t + 0.25) * np.exp(-t / (dc * long_ * taille ** 0.5))
    poser(out, norm(s * (1 - np.exp(-t / 0.0009))), 0, 0.42)

    def haut(tt):
        return 300 + 3000 * np.exp(-max(tt, 0.0) / (0.045 * long_))
    b = filtre_mobile(bruit(d), lambda tt: 95.0, haut, 0.35)
    poser(out, norm(rms1(b) * np.clip(t / 0.0008, 0, 1) * (0.72 * np.exp(-t / (0.036 * long_)) + 0.28 * np.exp(-t / (0.12 * long_)))), 0, 1.0)
    poser(out, etincelle(700, 6500, 0.0011, 0.014), 0, 0.85 * claque)
    poser(out, mat(500, 4200, 0.0060, 0.05, 0.0002), 0, 0.50 * claque)
    for i in range(int(10 * poudre)):                                         # la poudre finit de brûler
        poser(out, etincelle(900, 4200, 0.0007, 0.010), 0.010 + R().exponential(0.030 * long_), poudre * R().uniform(0.08, 0.30))
    return fin_douce(out[:n], d)


def souffle(g, d, prof, air=0.30, f_a=520.0, f_b=520.0, corps_=1.0):
    """Le souffle de la malédiction : l'air d'une cale (60-220 Hz) qui passe dans un volume accordé sur ré - la et RESPIRE (prof). Un filet d'air
    plus clair (f_a -> f_b) pour qu'on l'entende aussi sur un téléphone. Aucune voyelle : ce n'est pas une voix."""
    graine(g)
    n = N(d)
    p = np.asarray(prof, float)[:n]
    x = rms1(bande(bruit(d), 58, 225, 0.25))
    ir = dl.modes_ir([73.4, 110.0, 146.8, 220.0], [0.050, 0.042, 0.032, 0.022], [1.0, 0.95, 0.55, 0.30], 0.30, 0.01, 0.5)
    y = rms1(convol(bruit(d + 0.3), ir)[N(0.3):N(0.3) + n])
    z = rms1(filtre_mobile(bruit(d), lambda tt: 0.62 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), lambda tt: 1.9 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), 0.4))
    w = corps_ * (0.55 * x + 0.85 * y) + air * z * p ** 0.35
    return norm(w * np.exp(0.12 * lent(d, 7.0, 1.0)) * p * bouts(n, 0.003, min(0.05, 0.25 * d)))


def turquoise(g, d, f_a=1050.0, f_b=2300.0, prof=None, courbe=1.0):
    """La lueur de la malédiction court dans les gravures : verre soufflé, trois bandes d'air très étroites qui glissent ensemble et frémissent."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    f = f_a * (f_b / f_a) ** (u ** courbe)
    ph = 2 * np.pi * np.cumsum(f) / SR
    p = forme_cloche(n, 0.6, 2.6) if prof is None else np.asarray(prof, float)[:n]
    x = np.zeros(n)
    for h, a, L in ((1.0, 1.0, 75.0), (1.41, 0.55, 95.0), (2.0, 0.30, 130.0)):      # aucune onde pure : ni sifflet, ni sonar
        s = np.clip((3600 - h * f) / 700, 0, 1) * a
        x += s * (lent(d, L) * np.cos(h * ph) + lent(d, L) * np.sin(h * ph))
    x *= np.exp(0.40 * lent(d, 17.0, 4.0))
    return norm(x * p * bouts(n, 0.003, min(0.04, 0.3 * d)))


def filet(g, d, f_a=1050.0, f_b=2300.0, etinc=7):
    """L'énergie file dans la gravure : la lueur, le souffle grave qui la pousse, quelques étincelles de silex qu'elle laisse."""
    n = N(d)
    out = piste(d)
    poser(out, turquoise(g, d, f_a, f_b), 0, 0.42)
    poser(out, souffle(g + 1, d, forme_cloche(n, 0.45, 2.4), 0.55, 420.0, 900.0), 0, 0.62)
    graine(g + 2)
    for i in range(etinc):
        poser(out, etincelle(2200, 6400, 0.0004), d * (0.08 + 0.80 * (i + R().uniform(-0.3, 0.3)) / etinc), 0.16 * R().uniform(0.5, 1.0))
    return norm(out[:n])


def sympathie(x, notes, decs, poids, lo=250.0):
    """Le trésor résonne : ce qui frappe fait sonner des plaques d'or accordées (notes). L'accord naît des coups, il n'est joué par personne."""
    dmax = min(4.0 * max(decs), 2.0)
    t = T(dmax)
    ir = np.zeros_like(t)
    for q, dc, a in zip(notes, decs, poids):
        f = hz(q)
        ir += a * f ** 0.5 * np.exp(-t / dc) * (np.sin(2 * np.pi * f * t) + 0.55 * np.sin(2 * np.pi * (f + 0.8 + 1.1 * R().random()) * t + 0.6))
    return norm(convol(bande(x, lo, 5000, 0.3), ir)[:len(x)])


def quinte(g, d, dec=0.30, att=0.004, notes=(("D2", 1.0), ("A2", 0.62), ("D3", 0.34), ("A3", 0.15)), sub=0.45):
    """Le grave plein de la résolution (ré - la) : le ventre du coffre. Ondes rondes, chacune son battement lent ; ce qui dépasse 100 Hz s'éteint
    plus vite (les pas restent audibles)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = sub * np.sin(2 * np.pi * hz("D1") * t) * np.exp(-t / (0.8 * dec))
    for i, (nm, a) in enumerate(notes):
        f = hz(nm)
        dc = dec * (73.4 / f) ** 0.75
        x += a * np.exp(-t / dc) * (np.sin(2 * np.pi * f * t + 0.3 * i) + 0.30 * np.sin(2 * np.pi * (f + 0.8 + 0.4 * i) * t + R().random()))
    return norm(x * (1 - np.exp(-t / att)) * bouts(n, 0.0005, min(0.12, 0.3 * d)))


# ============================================================ L'OR QUI GAGNE LE CORPS, LA STATUE
def metal_tendu(g, d, prof, f_a=26.0, f_b=92.0, h_a=0.78, h_b=1.55, etapes=6):
    """Le métal se tend : il cède par à-coups de plus en plus serrés, et sa couleur monte (la statue se fige, l'or gagne)."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    ph = np.cumsum(f_a * (f_b / f_a) ** u * np.exp(0.22 * lent(d, 12.0, 2.0))) / SR + 0.95
    k = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    ex = np.zeros(n)
    p = np.asarray(prof, float)[:n]
    ex[k] = np.exp(0.40 * R().standard_normal(len(k))) * p[k]
    ex = convol(ex, choc(0.00035))[:n]
    x = np.zeros(n)
    c = np.linspace(0, 1, etapes)
    for i in range(etapes):
        h = h_a * (h_b / h_a) ** c[i]
        w = np.clip(1 - np.abs(u - c[i]) * (etapes - 1), 0, 1)
        ir = dl.modes_ir(np.array([415, 640, 930, 1330, 1880, 2600]) * h, [0.021, 0.019, 0.016, 0.012, 0.009, 0.006], [0.7, 1.0, 1.0, 0.8, 0.55, 0.35], 0.10, 0.006, 0.5)
        x += convol(ex * w, ir)[:n]
    fr = filtre_mobile(bruit(d), lambda tt: 420 * (h_b / h_a) ** min(max(tt / d, 0), 1), lambda tt: 1500 * (h_b / h_a) ** (1.4 * min(max(tt / d, 0), 1)), 0.35)
    return norm((norm(x) + 0.12 * norm(rms1(fr) * p * (0.4 + 0.6 * np.mod(ph, 1.0)))) * bouts(n, 0.002, 0.03))


def dorure(g, d, n=44, bas="A5", octaves=1.35, courbe=0.72):
    """L'or gagne le corps : de petites écailles d'or qui prennent l'une après l'autre, de plus en plus serrées, et dont la hauteur grimpe dans
    la gamme (ré dorien). Mat et doux : une matière qui prend, pas des clochettes."""
    gamme = [hz(q) for q in ("A5", "B5", "C6", "D6", "E6", "F6", "G6", "A6", "B6", "C7", "D7", "E7")]
    graine(g)
    u = (np.arange(n) / (n - 1.0)) ** courbe
    ts = u * (d - 0.09) + R().uniform(-0.004, 0.004, n)
    ts[0] = 0.0
    out = piste(d)
    for i in range(n):
        f = hz(bas) * 2 ** (octaves * (0.12 + 0.88 * u[i]) * R().uniform(0.72, 1.0))
        f = min(gamme, key=lambda q: abs(np.log(q / f)))
        dc = R().uniform(0.009, 0.022)
        x = frappe(([f, 1.72 * f, 2.30 * f], [dc, 0.7 * dc, 0.5 * dc], [1.0, 0.55, 0.35]), 0.11, 0.00026, ecart=0.008, fmax=6500.0)
        poser(x, etincelle(1700, 5600, 0.0003), 0, 0.30)
        poser(out, x, max(ts[i], 0.0), (0.45 + 0.55 * R().random()) * (0.45 + 0.55 * u[i]))
    return norm(out * bouts(N(d), 0.0001, 0.03))


def fissure(g, h=1.0, d=0.10, fort=1.0):
    """L'or se fend : craquement sec de métal épais, deux éclats."""
    graine(g)
    out = piste(d)
    for t, a in ((0.0, 1.0), (R().uniform(0.0016, 0.0030), 0.7), (R().uniform(0.0050, 0.0085), 0.42)):
        poser(out, etincelle(1000, 6800, 0.0005), t, a)
        poser(out, frappe(([590, 910, 1370, 2050, 2930], [0.012, 0.010, 0.008, 0.0055, 0.004], [0.7, 1.0, 0.9, 0.65, 0.4]), d - t, 0.00020, 1.0, h * R().uniform(0.93, 1.07)), t, 0.75 * a)
    poser(out, mat(230, 1500, 0.0060), 0, 0.60 * fort)
    return fin_douce(out, d)


def aiguille(g, h=1.0, d=0.07):
    """La rose des vents se trace : un petit cran de laiton, plein, sans aigu qui pique."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1700, 5600, 0.0003), 0, 0.60)
    poser(out, frappe(([1320, 1995, 2870, 3850], [0.0070, 0.0056, 0.0042, 0.0030], [0.9, 1.0, 0.7, 0.4]), d, 0.00020, 1.0, h), 0, 0.90)
    poser(out, mat(420, 1900, 0.0026, 0.03), 0, 0.45)
    return fin_douce(out, d)


def couvercle(g, d=0.80):
    """LE couvercle claque : chêne massif sur chêne, ferrures, l'air chassé du coffre, et son ventre qui répond sur ré - la."""
    out = piste(d)
    poser(out, planche(g, 0.62, 0.40, 1.7, 0.7, 0.0, 0.7), 0, 1.0)
    poser(out, planche(g + 1, 1.00, 0.30, 1.2, 1.0, 0.0, 0.4), 0.0004, 0.90)
    graine(g + 2)
    n = N(d)
    t = np.arange(n) / SR
    poser(out, etincelle(800, 7000, 0.0010, 0.012), 0, 1.0)
    poser(out, frappe(FERRURE, 0.20, 0.00022, 1.35, 0.90), 0.0008, 0.62)
    poser(out, frappe(FERRURE, 0.14, 0.00020, 1.0, 1.21), 0.0062, 0.34)
    poser(out, frappe(FONTE, 0.30, 0.00030, 1.1, 0.88), 0.0004, 0.50)
    poser(out, norm(bande(bruit(d), 80, 900, 0.4) * env(n, 0.0010, 0.030)), 0, 0.62)
    poser(out, quinte(g + 5, d, 0.17), 0, 0.72)
    return norm(out * bouts(n, 0.0002, 0.08))


def serrure(g, d=0.20):
    """La serrure du coffre : le pêne glisse (8 ms), puis tombe : gros fer."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1300, 6800, 0.0006), 0, 0.85)
    poser(out, frappe(FERRURE, 0.14, 0.00020, 1.25, 0.96), 0, 0.90)
    poser(out, frappe(PLATINE, 0.09, 0.00018, 1.2, 0.80), 0, 0.60)
    poser(out, frappe(RESSORT, 0.10, 0.00030, 1.0, 0.85), 0, 0.50)
    poser(out, mat(240, 1700, 0.0070), 0, 0.60)
    poser(out, corps(172, 88, 0.0200, 0.12), 0, 0.60)
    poser(out, etincelle(1800, 6200, 0.0004), 0.0190, 0.32)
    poser(out, frappe(PLATINE, 0.05, 0.00018, 0.8, 1.1), 0.0190, 0.30)
    return fin_douce(out, d)


# ============================================================ LES SONS
# ---------------- TIR : couche sous la détonation
TIR = {"coup": 0.000, "queue": (0.03, 0.35), "arme": 0.120}


def tir_couche():
    """Se pose SOUS la détonation : le silex claque, le petit canon tousse, la fonte et le bois répondent un court instant."""
    out = Mix(0.70)
    out(canon(1101, 0.62, 0.45, 0.9, 0.62, poudre=0.5), TIR["coup"], 0.95)
    out(silex(1102, 0.10, 0.016, 0.6), TIR["coup"], 0.62)
    graine(1103)
    out(frappe(FONTE, 0.40, 0.00030, 1.25), 0.0004, 0.40)
    out(planche(1104, 1.0, 0.24, 1.0, 0.6), 0.0006, 0.34)
    a, b = TIR["queue"]                                                                        # la queue : la fonte qui se tait, une planche, la poudre
    n = N(b - a + 0.06)
    graine(1105)
    q = frappe(([312, 498, 741, 1043, 1467], [0.105, 0.090, 0.072, 0.055, 0.040], [0.8, 1.0, 1.0, 0.75, 0.5]), n / SR, 0.0006) * np.clip(np.arange(n) / SR / 0.012, 0, 1)
    out(q * bouts(n, 0.001, 0.06), a, 0.105)
    out(grincement(1106, 0.16, 40.0, 78.0, 40.0, 0.4, 1.25), 0.115, 0.075)
    out(braise(1107, 0.20, 9, lambda u: np.exp(-3 * u)), 0.045, 0.060)
    return out


def tir_meca():
    out = Mix(0.20)
    out(chien_abattu(1201), TIR["coup"], 1.0)
    out(chien_arme(1210, 0.106), TIR["arme"] - CHIEN_C2, 0.58)
    return out


# ---------------- TIR À VIDE
VIDE = {"clic": 0.000, "etincelle": 0.050}


def vide():
    """Le silex tombe à sec : la platine claque dans le creux de la chambre, puis une étincelle maigre qui ne prend pas."""
    out = Mix(0.32)
    graine(1301)
    d = 0.18
    x = piste(d)
    poser(x, etincelle(1300, 7000, 0.0005), 0, 0.95)
    poser(x, frappe(PLATINE, 0.07, 0.00018, 0.85), 0, 0.72)
    poser(x, frappe(([468, 905, 1420], [0.018, 0.012, 0.0075], [1.0, 0.62, 0.35]), 0.12, 0.00040), 0.0003, 0.62)       # la chambre vide répond
    poser(x, frappe(FONTE, d, 0.00030, 0.45), 0.0003, 0.30)
    poser(x, mat(330, 2100, 0.0042), 0, 0.42)
    out(fin_douce(x, d), VIDE["clic"], 1.0)
    out(silex(1303, 0.05, 0.007, 0.12, 1.12), VIDE["clic"], 0.22)
    out(braise(1304, 0.115, 6, lambda u: np.exp(-4 * u), 0.22), VIDE["etincelle"], 0.24)
    return out


# ---------------- SORTIE (0,85 s)
SORTIE_T = {"monte": (0.00, 0.34), "cale": 0.40, "energie": (0.44, 0.70), "chien": 0.50}


def sortie():
    out = Mix(0.85)
    S = SORTIE_T
    a, b = S["monte"]
    L = b - a + 0.02
    out(cuir(1401, L, profil(L, lambda u: np.exp(-((u - 0.30) / 0.24) ** 2) + 0.35 * np.exp(-((u - 0.78) / 0.12) ** 2))), a, 0.34)      # le cuir plie...
    out(glisse_metal(1402, 0.27, 820, 2000, 0.72, 3.4), 0.06, 0.24)                                # ... le métal glisse...
    out(geste(1403, L, 200, 660, 330, 0.66, 3.6), a, 0.36)                                        # ... et l'arme monte d'un trait
    out(paume(1410), S["cale"], 1.0)
    out(piece(1412, hz("D6"), 0.22, 0.026, 0.00034, 0.4, 0.8, 0.0, 0.10, 2), S["cale"] + 0.012, 0.13)      # les doublons tressaillent
    a, b = S["energie"]
    out(silex(1420, 0.06, 0.008, 0.5, 1.05), a, 0.24)                                             # le silex prend...
    out(filet(1421, b - a + 0.03, 980.0, 2350.0, 7), a, 0.30)                                     # ... l'énergie file du chien à la bouche
    out(chien_arme(1430), S["chien"] - CHIEN_C2, 0.80)
    return out


# ---------------- RECHARGE (2,00 s)
RECH = {"loquet": 0.10, "douilles": (0.36, 0.60), "pieces": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30), "ferme": 1.36, "silex": (1.50, 1.72), "chien": 1.80, "pret": 1.88}
DOUILLES_T = (0.000, 0.043, 0.080, 0.121, 0.155, 0.188)


def douille(g, h=1.0, d=0.16):
    """Une douille noircie tombe : cuivre mat, déjà friable, qui se défait en poussière."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1100, 5200, 0.0004), 0, 0.50)
    poser(out, frappe(CUIVRE, 0.09, 0.00034, 1.0, h), 0, 0.85)
    poser(out, mat(300, 1500, 0.0045), 0, 0.50)
    poser(out, poussiere(g + 1, d - 0.006, 520.0, 0.026, ("A5", "D6", "F6", "A6"), 0.40), 0.004, 0.24)
    return fin_douce(out, d)


def recharge():
    out = Mix(2.00)
    Q = RECH
    out(geste(1501, 0.22, 200, 560, 330, 0.45), 0.0, 0.12)
    out(cran(1502, 0.92, 1.0), Q["loquet"], 0.62)                                                # loquet
    out(glisse_metal(1503, 0.13, 700, 1200, 0.45, 2.6), Q["loquet"] + 0.014, 0.12)                # le barillet bascule...
    out(planche(1504, 1.35, 0.14, 0.8, 0.5, 0.25, 0.4), 0.240, 0.27)                              # ... et bute, bois et fonte
    a, b = Q["douilles"]
    for i, dt in enumerate(DOUILLES_T):                                                        # six douilles noircies, de plus en plus légères
        out(douille(1510 + 3 * i, 1.0 + (0.10, -0.06, 0.04, -0.10, 0.08, -0.02)[i]), a + dt, 0.50 * 0.86 ** i)
    out(poussiere(1530, b - a + 0.05, 300.0, 0.110, ("A5", "D6", "F6", "A6"), 0.45), a, 0.10)
    for i, (t, nm) in enumerate(zip(Q["pieces"], DOUBLONS)):                                   # une pièce d'or entre dans une chambre
        out(glisse_metal(1540 + i, 0.030, 1100 + 90 * i, 1900 + 120 * i, 0.8, 2.5), t - 0.030, 0.055)
        out(egal(piece(1550 + i, hz(nm), 0.24, 0.036, 0.00026, 0.55, 1.0, 0.45, 0.50, 2)), t, 0.52 + 0.018 * i)
        graine(1560 + i)
        out(frappe(FONTE, 0.10, 0.00036, 0.55, 1.0 + 0.02 * i), t, 0.17)                           # le fond de la chambre
    out(clac(1570), Q["ferme"], 1.0)
    a, b = Q["silex"]
    out(silex(1580, 0.05, 0.007, 0.35, 1.0), a, 0.20)                                             # le silex se ranime
    out(braise(1581, b - a, 11, lambda u: 0.35 + 0.65 * u, 0.40), a, 0.20)
    out(turquoise(1582, b - a + 0.02, 1050, 1900), a, 0.10)
    out(chien_arme(1590, 0.18), Q["chien"] - CHIEN_C2, 0.62)
    pile(out, planche(1595, 0.62, 0.118, 0.75, 0.25, 0.0, 1.0), Q["pret"], 0.62, BAS)             # choc sourd de coque : prêt
    return out


# ---------------- INSPECTION (4,60 s)
INSP = {"leve": (0.00, 0.40), "crans": (0.45, 0.52, 0.61, 0.725, 0.87, 1.05), "sabords": (1.20, 1.30, 1.40, 1.50, 1.60), "energie": (1.20, 1.75), "saute": 1.95,
        "vol": (1.95, 2.60), "touche": 2.65, "tour": (3.00, 3.55), "cran": 3.275, "paume": 3.55, "souffle": (3.70, 4.05), "claquent": 4.05, "cale": 4.25}


def inspect():
    out = Mix(4.60)
    I = INSP
    a, b = I["leve"]                                                                           # on lève l'arme
    out(geste(1601, b - a, 200, 640, 330, 0.48, 3.0), a, 0.24)
    out(cuir(1602, 0.30), 0.02, 0.15)
    out(glisse_metal(1603, 0.22, 760, 1500, 0.6), 0.14, 0.08)
    for i, (t, nm) in enumerate(zip(I["crans"], DOUBLONS)):                                    # le barillet fait un tour : 6 crans, 6 doublons
        out(cran(1610 + i, 1.0 - 0.02 * i), t, 0.50)
        out(egal(piece(1620 + i, hz(nm), 0.42, 0.046 + 0.003 * i, 0.00030, 0.35, 0.95, 0.22, 0.22, 2)), t, 0.36 + 0.014 * i)
    for i, t in enumerate(I["sabords"]):                                                       # cinq volets s'ouvrent en cascade
        out(volet(1630 + i, 0.90 + 0.055 * i), t, 0.56 + 0.03 * i)
    a, b = I["energie"]                                                                        # l'énergie remonte le canon
    out(filet(1640, b - a, 950.0, 2300.0, 9), a, 0.25)
    out(poussiere(1645, 0.42, 160.0, 0.18, air=0.10), I["sabords"][-1], 0.09)                      # la lueur du trésor
    t = I["saute"]                                                                             # UNE PIÈCE SAUTE
    f = hz("D6")
    out(etincelle(1500, 6200, 0.0006, 0.010), t, 0.40)
    out(piece(1650, f, 0.30, 0.050, 0.00022, 0.25, 1.15, 0.30, 0.35, 1), t, 0.62)
    a, b = I["vol"]
    out(piece_en_vol(1651, f, b - a, (8.0, 17.0, 6.0), 0.52, 0.62, 0.22), a, 0.42)                       # elle tourne en l'air
    t = I["touche"]                                                                            # elle touche le canon, et devient poussière
    out(piece(1655, f, 0.34, 0.040, 0.00028, 0.7, 1.0, 0.55, 0.45, 3), t, 0.72)
    graine(1656)
    out(frappe(FONTE, 0.20, 0.00032, 0.9), t, 0.30)
    out(poussiere(1657, 0.34, 640.0, 0.090), t + 0.008, 0.34)
    a, b = I["tour"]                                                                           # un tour autour du doigt
    out(geste(1660, b - a, 190, 780, 250, 0.50, 4.0), a, 0.36)
    out(cran(1661, 0.88), I["cran"], 0.46)
    out(paume(1662, 0.8), I["paume"], 0.58)
    a, b = I["souffle"]                                                                        # le souffle de la malédiction
    out(souffle(1670, b - a, forme_cloche(N(b - a), 0.45, 2.6), 0.55, 420.0, 760.0), a, 0.27)
    out(turquoise(1671, b - a, 1700, 1050), a, 0.09)
    for i in range(5):                                                                         # les cinq volets claquent ensemble
        out(volet(1680 + i, 0.80 + 0.07 * i, 0.16, False), I["claquent"] + (0.0, 0.0006, 0.0015, 0.0024, 0.0040)[i], 0.42)
    out(planche(1690, 0.80, 0.22, 1.0, 0.6, 0.2), I["claquent"], 0.42)
    out(paume(1695), I["cale"], 0.78)
    return out


# ---------------- ATTENTE « la pièce » (2,40 s)
APIECE = {"roule": (0.30, 1.50), "bascule": 1.55, "poussiere": 1.70, "cale": 2.05}
ACCROCS = (0.000, 0.118, 0.262, 0.330, 0.505, 0.590, 0.790, 0.905, 1.060)      # les gravures qu'elle franchit


def roulement(g, d, f):
    """Une pièce roule sur la fonte gravée : un grain continu (la tranche cannelée), un balancement irrégulier, un petit choc à chaque gravure ;
    elle s'éloigne (moins fort, plus sombre)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    bal = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(6.2 * np.exp(0.28 * lent(d, 2.5))) / SR + 1.0)
    v = (0.55 + 0.45 * bal ** 1.5) * np.exp(0.22 * lent(d, 18.0, 3.0))
    ex = impulsions(1500.0 * v, 0.9)
    o = convol(ex, dl.modes_ir([f * r for r in DISQUE[:4]], [0.0075, 0.0062, 0.0050, 0.0034], [0.8, 1.0, 0.8, 0.4], 0.05, 0.006))[:n]      # la pièce, étouffée par le contact
    q = convol(ex, dl.modes_ir([312, 498, 741, 1043, 1467], [0.014, 0.013, 0.011, 0.009, 0.007], [0.7, 1.0, 1.0, 0.8, 0.5], 0.06))[:n]        # le canon dessous
    x = norm(0.8 * norm(o) + 0.9 * norm(q))
    x = x * (0.40 + 0.60 * bal) * np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.10, 0, 1) ** 0.7
    out = 0.85 * x
    for i, ta in enumerate(ACCROCS):
        poser(out, piece(g + 10 + i, f * (1 + 0.012 * (-1) ** i), 0.14, 0.013 + 0.004 * (i % 3), 0.00030, (0.1, 0.9, 0.4, 1.0, 0.0)[i % 5], 0.9, 0.35, 0.40, 1), ta,
              (1.0, 0.42, 0.66, 0.38, 0.60, 0.40, 0.62, 0.40, 0.55)[i])
    lo = filtre_mobile(out, lambda tt: 60.0, lambda tt: 6200 * (2300 / 6200) ** min(max(tt / d, 0), 1), 0.4)
    return norm(lo * (1 - 0.62 * u ** 0.9) * bouts(n, 0.0002, 0.02))


def attente_piece():
    out = Mix(2.40)
    B = APIECE
    f = hz("D6")
    out(geste(1701, 0.26, 180, 460, 280, 0.5), 0.02, 0.10)
    a, b = B["roule"]
    out(roulement(1710, b - a, f), a, 0.90)
    for i, (dt, w) in enumerate(((0.0, 1.0), (0.052, 0.62), (0.090, 0.45), (0.118, 0.32))):      # elle hésite (elle oscille de plus en plus vite), et bascule
        out(piece(1730 + i, f * (1.0 - 0.012 * i), 0.20, 0.026, 0.00032, 0.8, 0.9, 0.35, 0.30, 1), B["bascule"] + dt, 0.46 * w)
    out(poussiere(1740, 0.36, 640.0, 0.095), B["poussiere"], 0.50)                                # poussière
    out(turquoise(1741, 0.26, 1500, 2100), B["poussiere"], 0.07)
    out(paume(1750, 0.9), B["cale"], 0.80)
    return out


# ---------------- ATTENTE « le navire respire » (2,60 s)
NAV = {"craque": ((0.40, 0.66), (0.80, 0.99), (1.14, 1.50)), "volets": (0.70, 1.05), "silex": (1.30, 1.45), "energie": (1.50, 2.00), "cale": 2.30}


def attente_navire():
    out = Mix(2.60)
    B = NAV
    for i, ((a, b), w, h, fm) in enumerate(zip(B["craque"], (0.74, 0.54, 0.80), (1.05, 1.22, 0.94), (104.0, 132.0, 92.0))):      # la coque craque
        out(grincement(1801 + 3 * i, b - a, 24.0 + 4 * i, fm, 46.0, 0.58, h), a, w)
    out(souffle(1815, 1.10, profil(1.10, lambda u: np.sin(np.pi * u) ** 1.5), 0.30, 380.0, 480.0), 0.42, 0.13)      # l'air de la cale, à peine
    for i, t in enumerate(B["volets"]):                                                        # deux volets battent
        out(volet(1820 + i, 0.96 + 0.12 * i, 0.14), t, 0.72 - 0.06 * i)
        out(volet(1825 + i, 0.99 + 0.12 * i, 0.10, False), t + 0.062, 0.20)
    for i, t in enumerate(B["silex"]):                                                         # le silex crépite
        out(silex(1830 + 2 * i, 0.06, 0.008, 0.6, 1.0 + 0.08 * i), t, 0.42)
        out(braise(1840 + i, 0.115, 8, lambda u: np.exp(-2.5 * u), 0.25), t, 0.32)
    a, b = B["energie"]
    out(filet(1850, b - a, 950.0, 2200.0, 8), a, 0.38)                                            # l'énergie passe
    out(paume(1860, 0.9), B["cale"], 0.86)
    return out


# ---------------- SÉRIE DE KILLS 1 -> 5, V2 du 2026-12-23 (le user n'aimait pas la V1 : pièces mates, volets, grincements ; elle reste dans git, 421f146)
# Le MÊME coup à chaque kill, qui monte : un petit canon sec (l'impact) + deux pièces d'or claires qui TINTENT (note puis quinte). La note grimpe
# (la do ré fa), le coup grossit. Le 5e : bordée, les cinq notes d'affilée, puis l'accord du trésor. Plus de bois, de volet ni de souffle.
OR_CLAIR = (1.0, 2.0, 2.76, 4.07, 5.40, 6.90)                  # la note, son octave, puis l'éclat du métal
KILL = {
    1: {"d": 0.70, "tintes": ((0.030, "A5"), (0.095, "D6"))},
    2: {"d": 0.80, "tintes": ((0.030, "C6"), (0.095, "F6"))},
    3: {"d": 1.00, "tintes": ((0.030, "D6"), (0.090, "F6"), (0.150, "A6"))},
    4: {"d": 1.30, "tintes": ((0.030, "F6"), (0.085, "C6"), (0.140, "F6"), (0.195, "C7"))},
    5: {"d": 2.20, "canons": (0.0, 0.130), "tintes": ((0.150, "A5"), (0.215, "C6"), (0.280, "D6"), (0.345, "F6"), (0.410, "A6")), "final": 0.500, "pluie": (0.560, 1.350)},
}


def tinte(g, f, d=0.6, dec=0.13, eclat=1.0, corps_=0.55, tic=0.5):
    """Une pièce d'or qui TINTE : une note claire et tenue (fondamentale + octave), l'éclat du métal très court par-dessus, une octave dessous
    pour la chaleur. Deux modes jumeaux à 0,25 % : elle scintille au lieu de sonner comme un bip."""
    graine(g)
    t = T(d)
    x = np.zeros_like(t)
    for k, (r, a, dc) in enumerate(zip(OR_CLAIR, (1.0, 0.42, 0.55 * eclat, 0.34 * eclat, 0.22 * eclat, 0.12 * eclat), (1.0, 0.62, 0.48, 0.26, 0.17, 0.11))):
        q = f * r
        if q > 9500:
            continue
        x += a * np.exp(-t / (dec * dc)) * (np.sin(2 * np.pi * q * t) + 0.55 * np.sin(2 * np.pi * q * 1.0025 * t + 0.5 * k))
    x += corps_ * np.sin(np.pi * f * t) * np.exp(-t / (0.45 * dec))                            # l'octave dessous : la masse de l'or
    x = norm(x * np.clip(t / 0.0006, 0, 1))
    poser(x, etincelle(2200, 8000, 0.0004), 0, tic)
    return fin_douce(norm(x), d)


def coup(g, force=1.0, d=0.42):
    """L'impact : un petit canon SEC. Claquement, poussée grave qui tombe en 40 ms, presque pas de queue : ça tape et ça se tait."""
    graine(g)
    out = piste(d)
    poser(out, dense(canon(g, 0.42 + 0.16 * force, min(d, 0.36), 1.15, 0.42 + 0.16 * force, 73.4, 0.25), 2.2), 0, 1.0)
    t = T(min(d, 0.24))
    f1 = 62.0 + 150.0 * np.exp(-t / 0.016)
    poser(out, np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-t / (0.038 + 0.010 * force)) * np.clip(t / 0.0006, 0, 1), 0, 0.80)
    poser(out, mat(900, 5200, 0.0045, 0.04, 0.0002), 0, 0.55)
    return fin_douce(norm(out), d)


def kill(nk):
    K = KILL[nk]
    d = K["d"]
    g0 = 2000 + 100 * nk
    out = Mix(d)
    if nk < 5:
        out(coup(g0, 0.5 + 0.35 * nk, 0.36 + 0.05 * nk), 0.0, 1.0 + 0.12 * nk)
        for i, (t, nm) in enumerate(K["tintes"]):
            out(tinte(g0 + 10 + i, hz(nm), d - t, 0.100 + 0.012 * nk + 0.030 * i, 1.0, 0.60, 0.5), t, (0.60, 0.58, 0.54, 0.56)[i] + 0.02 * nk)
        if nk >= 3:                                                                            # une petite poignée derrière, claire
            graine(g0 + 30)
            ts = 0.20 + np.sort(R().random(4 * (nk - 2))) * 0.30
            for i, t in enumerate(ts):
                out(tinte(g0 + 40 + i, hz(("D7", "A7", "F7", "E7")[i % 4]), 0.22, 0.040, 1.2, 0.0, 0.4), float(t), 0.13)
        return out
    c1, c2 = K["canons"]                                                                       # la bordée
    out(coup(g0, 1.6, 0.50), c1, 1.15)
    out(dense(canon(g0 + 5, 1.25, 1.10, 1.1, 1.10), 3.0), c2, 1.15)
    out(coup(g0 + 6, 2.2, 0.55), c2, 0.80)
    for i, (t, nm) in enumerate(K["tintes"]):                                                  # les cinq notes de la série, d'un trait
        out(tinte(g0 + 10 + i, hz(nm), 0.55, 0.11 + 0.01 * i, 1.0, 0.55, 0.5), t, 0.78 + 0.03 * i)
    t = K["final"]                                                                             # le trésor : le coup et l'accord ré - la
    out(coup(g0 + 20, 1.4, 0.45), t, 0.80)
    for i, (nm, a) in enumerate((("D5", 0.42), ("A5", 0.46), ("D6", 0.60), ("F6", 0.34), ("A6", 0.46), ("D7", 0.40))):
        out(tinte(g0 + 25 + i, hz(nm), d - t - 0.012 * i, 0.42 - 0.03 * i, 0.55, 0.35, 0.3), t + 0.012 * i, a)
    out(quinte(g0 + 35, d - t, 0.30), t, 0.42)
    a, b = K["pluie"]                                                                          # quelques pièces claires retombent
    graine(g0 + 40)
    for i, u in enumerate(np.sort(R().random(18))):
        out(tinte(g0 + 50 + i, hz(("D7", "A6", "F7", "A7", "E7", "D7")[i % 6]), 0.30, 0.050, 1.1, 0.0, 0.4), float(a + (b - a) * u), 0.20 * (1 - 0.6 * float(u)))
    return out


# ---------------- FINISHER « THE CAPTAIN'S DUE » (3,00 s)
FIN = {"doublon": 0.00, "or": (0.08, 0.75), "aiguille": (0.40, 0.85), "coffre": (0.70, 1.10), "poing": (1.30, 1.58), "eclate": 1.60, "pluie": (1.60, 2.10),
       "silence": (2.12, 2.19), "couvercle": 2.20, "serrure": 2.28, "poussiere": (2.30, 3.00)}
AIGUILLE_T = (0.400, 0.426, 0.453, 0.482, 0.514, 0.550, 0.591, 0.639, 0.697, 0.768, 0.850)      # elle tourne, puis s'arrête
FISSURES_T = (1.360, 1.430, 1.485, 1.528, 1.560)


def finisher():
    d = 3.00
    out = Mix(d)
    F = FIN
    out(doublon(3001, hz("A5"), 0.60, 0.064, 1.2, 0.9, 2.4, 1.0), F["doublon"], 0.86)                # le doublon claque et tinte
    a, b = F["or"]                                                                             # l'or gagne le corps
    L = b - a
    out(metal_tendu(3010, L, profil(L, lambda u: np.clip(u / 0.10, 0, 1) * (0.35 + 0.65 * u) * np.clip((1 - u) / 0.12, 0, 1)), 15.0, 52.0, 0.70, 1.30), a, 0.17)
    out(poussiere(3012, L, 240.0, 9.0, air=0.08, attaque=0.10), a, 0.10)
    out(dorure(3014, L), a, 0.34)                             # le front d'étincelles
    for i, t in enumerate(AIGUILLE_T):                                                         # la rose des vents : l'aiguille ralentit...
        out(aiguille(3020 + i, 1.10 - 0.022 * i), t, 0.30 + 0.010 * i if i < 10 else 0.54)
    out(cran(3035, 0.80, 0.8), F["aiguille"][1], 0.40)                                            # ... et s'arrête
    graine(3036)
    out(sympathie(out.x[:N(0.80)].copy(), ("D5", "A5", "D6"), (0.10, 0.09, 0.07), (0.8, 1.0, 0.6), 900.0) * bouts(N(0.80), 0.05, 0.10), 0, 0.10)      # la statue se met à sonner, tout bas, sur ré - la
    a, b = F["coffre"]                                                                         # le coffre s'ouvre
    out(serrure(3040, 0.14), a, 0.44)
    out(grincement(3041, b - a - 0.02, 22.0, 104.0, 62.0, 0.68, 0.90), a + 0.02, 0.42)
    out(planche(3043, 0.75, 0.24, 1.2, 0.6, 0.5, 0.8), b, 0.62)
    out(souffle(3045, 0.62, profil(0.62, lambda u: np.sin(np.pi * u ** 0.8) ** 1.3), 0.60, 360.0, 820.0), a + 0.04, 0.22)      # le Capitaine respire
    out(turquoise(3046, 0.42, 1000, 1700), a + 0.10, 0.06)
    out(poussiere(3047, 0.30, 180.0, 0.14, air=0.10), b, 0.12)
    a, b = F["poing"]                                                                          # le poing se ferme
    L = b - a
    out(metal_tendu(3050, L, profil(L, lambda u: (0.25 + 0.75 * u ** 1.4) * np.clip((1 - u) / 0.06, 0, 1)), 30.0, 130.0, 0.62, 1.15, 5), a, 0.36)
    graine(3052)
    n = N(L)
    v = np.linspace(0, 1, n)
    g_ = rms1(bande(bruit(L), 48, 190, 0.3)) * v ** 1.6 * np.clip((1 - v) * L / 0.012, 0, 1)
    out(norm(g_), a, 0.22)                                                                       # la pression monte
    for i, t in enumerate(FISSURES_T):                                                         # la statue se fissure
        out(fissure(3055 + i, 0.88 + 0.07 * i), t, 0.36 + 0.06 * i)
    t = F["eclate"]                                                                            # ELLE ÉCLATE EN PIÈCES
    out(canon(3070, 1.0, 0.45, 1.2, 0.70), t, 1.20)
    out(fissure(3072, 0.72, 0.16, 1.2), t, 0.85)
    out(doublon(3073, hz("D6"), 0.40, 0.050, 0.6, 0.6, 2.2), t, 0.50)
    a, b = F["pluie"]                                                                          # la pluie de pièces dans le coffre
    t1 = tirages(3080, 16, a, a + 0.075, None, 0.0030)
    t2 = tirages(3081, 36, a + 0.075, b - 0.03, lambda u: 0.45 + np.exp(-((u - 0.45) / 0.30) ** 2), 0.007)
    ts = np.concatenate([t1, t2])
    graine(3082)
    fb = 0.16 + 0.34 * R().random(len(t2)) ** 1.5
    fb[::5] = 1.0
    fo = np.concatenate([0.30 + 0.70 * R().random(len(t1)) ** 2, fb * np.interp(t2, [a, a + 0.25, b], [0.75, 1.0, 0.62])])
    cas = cascade(3083, d, ts, fo, ("A5", "D6", "F6", "E6", "D6", "A6", "C6", "G6"), 22, 0.30, dec=(0.018, 0.036), poids=0.12, clair=1.15, tic=0.70)
    out(cas, 0, 0.74)
    for i, tt in enumerate((1.735, 1.812, 1.874, 1.952, 2.022)):                                  # les premières tapent le bois du coffre
        out(planche(3090 + i, 1.15 + 0.06 * i, 0.12, 0.7, 0.5, 0.15, 0.4), tt, 0.46 - 0.04 * i)
    # presque le silence : tout ce qui précède s'éteint (résonance de la pièce comprise)
    out.coupe = (F["silence"][0], F["couvercle"], out.x.copy())
    out.x[:] = 0
    t = F["couvercle"]                                                                         # LE COUVERCLE CLAQUE
    lid = couvercle(3100)
    out(dense(lid, 2.2), t, 2.10)
    tr = cascade(3110, 0.40, np.array([0.016, 0.027, 0.041, 0.058, 0.083]), np.array([0.9, 0.7, 0.8, 0.5, 0.35]), ("A5", "D6", "F6"), 8, 0.25, dec=(0.018, 0.034))
    out(tr, t, 0.17)                                                                              # le trésor sursaute dedans
    ex = piste(d - t)
    poser(ex, lid)
    graine(3112)
    out(sympathie(ex, ("D4", "A4", "D5", "A5", "D6"), (0.17, 0.20, 0.20, 0.16, 0.12), (0.5, 0.9, 1.0, 0.7, 0.35)), t, 0.26)      # ré - la
    out(serrure(3115), F["serrure"], 0.95)                                                        # la serrure
    a, b = F["poussiere"]
    out(poussiere(3120, b - a, 420.0, 0.20, air=0.14, attaque=0.02), a, 0.26)                         # poussière d'or qui s'éteint
    out(turquoise(3121, 0.45, 1900, 1000), a, 0.06)
    return out


# ============================================================ LA PIÈCE OÙ L'ON EST : une cabine de bois
_IR = {}


def passe_haut(x, fc):
    """Passe-haut causal du 2e ordre (Butterworth) : rien ne sort avant l'attaque, contrairement à un filtre à phase nulle."""
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(n + SR)))
    q = 1j * np.fft.rfftfreq(Nf, 1 / SR) / fc
    return np.fft.irfft(np.fft.rfft(x, Nf) * q ** 2 / (q ** 2 + np.sqrt(2) * q + 1), Nf)[:n]


def cabine(g=77, duree=0.6, rt=0.42, net=0.6, clair=1.0):
    """Réponse d'une cabine de bois : réflexions très serrées (3-34 ms) des cloisons, puis une queue courte et sombre. Énergie 1."""
    cle = (g, duree, rt, net, clair)
    if cle in _IR:
        return _IR[cle]
    graine(g)
    n = N(duree)
    t = np.arange(n) / SR
    q = np.zeros(n)
    for lo, hi, k, a in ((60, 170, 0.75, 0.45), (170, 420, 0.80, 0.62), (420, 900, 1.0, 1.0), (900, 1900, 0.80, 0.85 * clair), (1900, 3800, 0.52, 0.50 * clair), (3800, 6500, 0.30, 0.20 * clair)):
        q += a * rms1(bande(bruit(duree), lo, hi, 0.18)) * np.exp(-6.91 * t / (rt * k))
    q *= 1 - np.exp(-np.maximum(t - 0.006, 0) / 0.012)
    e = np.zeros(n)
    for i, ms in enumerate((3.9, 6.7, 9.8, 14.3, 18.9, 25.1, 33.7)):
        x = bande(bruit(0.004), 220, 4600 * clair * 0.88 ** i + 500, 0.3) * env(N(0.004), 0.0001, 0.0007)
        poser(e, x / np.sqrt(np.sum(x ** 2)), ms / 1000, 0.76 ** i)
    e /= np.sqrt(np.sum(e ** 2))
    q /= np.sqrt(np.sum(q ** 2))
    ir = np.sqrt(net) * e + np.sqrt(1 - net) * q
    ir *= np.clip((duree - t) / 0.1, 0, 1)
    _IR[cle] = ir / np.sqrt(np.sum(ir ** 2))
    return _IR[cle]


# ============================================================ NIVEAUX (référence de chaque rôle) ET MASTERING
MAIN = (0.26, (77, 0.45, 0.30, 0.65, 1.0))          # (dosage, réponse) : l'arme tenue près de soi
CABINE = (0.36, (77, 0.75, 0.50, 0.55, 1.0))        # la cabine du capitaine
COUP = (0.16, (77, 0.45, 0.26, 0.72, 1.3))          # (V2 des kills) presque à sec : le coup reste net
PONT = (0.26, (78, 0.90, 0.60, 0.55, 1.2))          # le 5e kill : le pont, dehors
CALE = (0.44, (78, 1.10, 0.80, 0.45, 0.9))          # la cale, pour les grands moments

NIVEAUX = {
    "PI_Tir_Couche": dict(presence=2.0, crete=-8.0, cible=("r150", -18.9), piece=MAIN, queue=0.14, drive_max=4.0, pointes=2.5,
                          ref="8 dB sous une détonation normalisée : MQ / RK / DL_Tir_Couche (RMS150 -18,9 tous les trois)"),
    "PI_Tir_Meca": dict(crete=-1.0, cible=("r150", -17.1), piece=MAIN, queue=0.02, drive_max=3.0, pointes=1.5, ref="MQ / RK / DL_Tir_Meca (RMS150 -17,1 / -17,1 / -17,3)"),
    "PI_Vide": dict(crete=-1.0, cible=("r150", -20.2), piece=MAIN, queue=0.04, drive_max=3.0, ref="MQ / RK / DL_Vide (RMS150 -20,2 tous les trois)"),
    "PI_Sortie": dict(presence=2.0, crete=-1.0, cible=("sonie", -19.8), piece=MAIN, queue=0.05, ref="MQ / RK / DL_Sortie (sonie -19,8 tous les trois)"),
    "PI_Recharge": dict(presence=1.5, crete=-1.0, cible=("sonie", -22.7), piece=MAIN, queue=0.03, ref="MQ / RK / DL_Recharge (sonie -22,7 / -22,6 / -22,7)"),
    "PI_Inspect": dict(presence=2.0, crete=-2.0, cible=("sonie", -18.9), piece=CABINE, queue=0.12, drive_max=5.0, ref="MQ / RK / DL / WG_Inspect (sonie -18,9 / -19,0 / -18,8 / -19,0)"),
    "PI_Attente_Piece": dict(crete=-2.0, cible=("sonie", -20.8), piece=CABINE, queue=0.08, ref="MQ_Attente_* / DL_Attente_Libellule (sonie -20,8), RK_Attente_Balance (-20,4)"),
    "PI_Attente_Navire": dict(presence=2.0, crete=-2.0, cible=("sonie", -20.8), piece=CABINE, queue=0.08, ref="MQ_Attente_* / DL_Attente_Libellule (sonie -20,8), RK_Attente_Balance (-20,4)"),
    "PI_Kill_1": dict(presence=1.5, crete=-1.0, cible=("s400", -11.8), piece=COUP, queue=0.06, hp=38.0, satur=1.0, pointes=1.5, ref="V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat"),
    "PI_Kill_2": dict(presence=1.5, crete=-1.0, cible=("s400", -11.0), piece=COUP, drive_max=7.0, queue=0.08, hp=38.0, satur=1.0, pointes=1.5, ref="V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat"),
    "PI_Kill_3": dict(presence=1.5, crete=-1.0, cible=("s400", -10.2), piece=COUP, queue=0.10, hp=38.0, satur=1.0, pointes=1.5, ref="V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat"),
    "PI_Kill_4": dict(presence=1.5, crete=-1.0, cible=("s400", -9.4), piece=COUP, drive_max=7.0, queue=0.14, hp=38.0, satur=1.0, pointes=1.5, ref="V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat"),
    "PI_Kill_5": dict(presence=1.5, crete=-1.0, cible=("s400", -8.6), piece=PONT, queue=0.25, drive_max=7.0, hp=38.0, satur=1.0, pointes=1.5, ref="V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat"),
    "PI_Finisher": dict(presence=2.5, crete=-1.0, cible=("sonie", -17.8), piece=CALE, queue=0.20, hp=34.0, satur=1.0, pointes=1.5, ref="MQ / RK / DL / WG_Finisher (sonie -17,8 / -17,5 / -17,5 / -17,4) : un poil sous le Reckoning"),
}
DRIVE = {}


def finaliser(m, nom, crete=-1.0, cible=None, piece=MAIN, queue=0.03, satur=0.8, drive_max=4.0, ref="", hp=32.0, presence=0.0, pointes=0.0):
    """Cabine de bois, passe-haut, rien au-dessus de 9 kHz, pointes arrondies, limiteur à anticipation si besoin pour atteindre la cible
    (plafonné), mastering de bs (saturation douce, crête, 0,2 ms de montée, fondu de fin). Au-dessus de la cible : on baisse."""
    dose, ir = piece
    out = m.x + dose * convol(m.x, cabine(*ir))[:len(m.x)]
    coupe = getattr(m, "coupe", None)
    t = np.arange(len(out)) / SR
    if coupe:                                                                                  # presque le silence avant le couvercle
        t0, t1, xa = coupe
        av = xa + dose * convol(xa, cabine(*ir))[:len(xa)]
        out = out + av * np.maximum(np.clip((t0 + 0.004 - t) / 0.050, 0, 1) ** 1.6, 0.0035 * (t < t1))
    x = passe_haut(out, hp)
    if presence:
        x = dl.etagere_haute(x, 1300.0, presence)
    x = norm(bs.adoucir(x))
    if pointes:
        x = norm(dl.arrondi(x, pointes))

    def essai(gdb):
        return bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
    y, gdb = essai(0.0), 0.0
    if niveau(y, cible[0]) < cible[1]:
        lo, hi = 0.0, drive_max
        if niveau(essai(hi), cible[0]) >= cible[1]:
            for _ in range(9):
                mi = 0.5 * (lo + hi)
                lo, hi = (mi, hi) if niveau(essai(mi), cible[0]) < cible[1] else (lo, mi)
        gdb = hi
        y = essai(gdb)
    else:
        y = y * 10 ** ((cible[1] - niveau(y, cible[0])) / 20)
    DRIVE[nom] = gdb
    return y


SONS = {"PI_Tir_Couche": tir_couche, "PI_Tir_Meca": tir_meca, "PI_Vide": vide, "PI_Sortie": sortie, "PI_Recharge": recharge, "PI_Inspect": inspect,
        "PI_Attente_Piece": attente_piece, "PI_Attente_Navire": attente_navire, "PI_Kill_1": lambda: kill(1), "PI_Kill_2": lambda: kill(2),
        "PI_Kill_3": lambda: kill(3), "PI_Kill_4": lambda: kill(4), "PI_Kill_5": lambda: kill(5), "PI_Finisher": finisher}
DUREES = {"PI_Tir_Couche": 0.70, "PI_Tir_Meca": 0.20, "PI_Vide": 0.32, "PI_Sortie": 0.85, "PI_Recharge": 2.00, "PI_Inspect": 4.60, "PI_Attente_Piece": 2.40,
          "PI_Attente_Navire": 2.60, "PI_Kill_1": 0.70, "PI_Kill_2": 0.80, "PI_Kill_3": 1.00, "PI_Kill_4": 1.30, "PI_Kill_5": 2.20, "PI_Finisher": 3.00}


# ============================================================ MESURES (dans les .wav finis)
# A : attaque (à l'aveugle + bs.attaque dans la bande)   Z : zone (début / max / fin, seuil 25 %)
A, Z = dl.A, dl.Z


def evenements():
    E = {}
    E["PI_Tir_Couche"] = [A("silex + petit canon (poser la détonation ici)", 0.0, None), Z("queue de fonte et de bois", *TIR["queue"], (200, 2000), 0.0)]
    E["PI_Tir_Meca"] = [A("mécanique lourde", 0.0, CLIC), A("demi-armé (premier temps)", TIR["arme"] - CHIEN_C2, CLIC, False, 0.010, 0.010, False),
                        A("le chien se réarme (plein armé)", TIR["arme"], CLIC, True, 0.010, 0.010, False)]
    E["PI_Vide"] = [A("le silex tombe à sec", 0.0, CLIC), A("étincelle maigre", VIDE["etincelle"], CLIC, True, 0.010, 0.010, False)]
    S = SORTIE_T
    E["PI_Sortie"] = [Z("cuir et métal qui montent", *S["monte"], MED, 0.0), A("calée en main (bois + fonte)", S["cale"], None),
                      A("le silex prend", S["energie"][0], CLIC, True, 0.010, 0.010, False), Z("l'énergie file", *S["energie"], (900, 3200), 0.0),
                      A("chien armé", S["chien"], CLIC, True, 0.010, 0.010, False)]
    Q = RECH
    ev = [A("loquet, le barillet bascule", Q["loquet"], CLIC), A("les douilles noircies tombent", Q["douilles"][0], CLIC), Z("six douilles, poussière", *Q["douilles"], (600, 6000), 0.0)]
    ev += [A("pièce %d (%s)" % (i + 1, nm), t, CLIC, True, 0.010, 0.010, False) for i, (t, nm) in enumerate(zip(Q["pieces"], DOUBLONS))]
    ev += [A("CLAC du barillet", Q["ferme"], CLIC), A("le silex se ranime", Q["silex"][0], CLIC), Z("braise", *Q["silex"], (900, 6000), 0.0),
           A("chien armé", Q["chien"], CLIC, True, 0.010, 0.010, False), A("choc sourd de coque : prêt", Q["pret"], BAS, True, 0.012, 0.015, False)]
    E["PI_Recharge"] = ev
    I = INSP
    ev = [Z("on lève l'arme", *I["leve"], MED, 0.0)]
    ev += [A("cran %d + doublon %s" % (i + 1, nm), t, CLIC, i in (0, 5), 0.010, 0.010, False) for i, (t, nm) in enumerate(zip(I["crans"], DOUBLONS))]
    ev += [A("sabord %d" % (i + 1), t, None, True, 0.010, 0.010, False) for i, t in enumerate(I["sabords"])]
    ev += [Z("l'énergie remonte", *I["energie"], (900, 3200), 0.0), A("UNE PIÈCE SAUTE", I["saute"], CLIC), Z("elle tourne en l'air", *I["vol"], (900, 4500), 0.0),
           A("elle touche le canon, poussière", I["touche"], CLIC), Z("un tour autour du doigt (souffle rond)", *I["tour"], (150, 1500), 0.0),
           A("cran au milieu", I["cran"], CLIC, True, 0.010, 0.010, False), A("retour dans la paume", I["paume"], None, True, 0.010, 0.010, False),
           Z("souffle de la malédiction", *I["souffle"], (50, 900), 0.0), A("les cinq volets claquent ensemble", I["claquent"], None, True, 0.010, 0.010, False),
           A("calée", I["cale"], None, True, 0.010, 0.010, False)]
    E["PI_Inspect"] = ev
    B = APIECE
    E["PI_Attente_Piece"] = [A("la pièce se pose et roule", B["roule"][0], CLIC), Z("elle roule, de près à loin", *B["roule"], (400, 5000), 0.0),
                             A("elle hésite et bascule", B["bascule"], CLIC, True, 0.010, 0.010, False), A("poussière", B["poussiere"], CLIC, True, 0.010, 0.012, False),
                             A("calée", B["cale"], None)]
    B = NAV
    ev = [A("la coque craque", B["craque"][0][0], (80, 1500), True, 0.012, 0.015, False)] + [Z("grincement %d" % (i + 1), a, b, (80, 1500), 0.0) for i, (a, b) in enumerate(B["craque"])]
    ev += [A("volet %d" % (i + 1), t, None, True, 0.010, 0.010, False) for i, t in enumerate(B["volets"])]
    ev += [A("le silex crépite %d" % (i + 1), t, CLIC, True, 0.010, 0.010, False) for i, t in enumerate(B["silex"])]
    E["PI_Attente_Navire"] = ev + [Z("l'énergie passe", *B["energie"], (900, 3200), 0.0), A("calée", B["cale"], None)]
    for nk in range(1, 5):
        E["PI_Kill_%d" % nk] = [A("LE KILL (le coup)", 0.0, None)] + [A("tinte %d (%s)" % (i + 1, nm), t, CLIC, False, 0.010, 0.010, False) for i, (t, nm) in enumerate(KILL[nk]["tintes"])]
    K = KILL[5]
    E["PI_Kill_5"] = ([A("BORDÉE, premier canon", K["canons"][0], None), A("deuxième canon", K["canons"][1], None, True, 0.010, 0.010, False)]
                      + [A("tinte %d (%s)" % (i + 1, nm), t, CLIC, False, 0.010, 0.010, False) for i, (t, nm) in enumerate(K["tintes"])]
                      + [A("L'ACCORD DU TRÉSOR", K["final"], None, True, 0.010, 0.010, False)])
    F = FIN
    ev = [A("le doublon claque et tinte", F["doublon"], None), Z("l'or gagne le corps", *F["or"], (400, 5000), 0.0)]
    ev += [A("aiguille, cran %d" % (i + 1), t, CLIC, i in (0, 10), 0.010, 0.010, False) for i, t in enumerate(AIGUILLE_T)]
    ev += [A("le coffre s'ouvre (serrure)", F["coffre"][0], CLIC, True, 0.010, 0.010, False), Z("bois et ferrures", *F["coffre"], (80, 1500), 0.0),
           A("le couvercle bute, ouvert", F["coffre"][1], None, True, 0.010, 0.010, False), Z("le poing se ferme", *F["poing"], (80, 4000), 0.0)]
    ev += [A("fissure %d" % (i + 1), t, CLIC, False, 0.010, 0.010, False) for i, t in enumerate(FISSURES_T)]
    ev += [A("ELLE ÉCLATE EN PIÈCES", F["eclate"], None), Z("pluie de pièces dans le coffre", *F["pluie"], (900, 6000), 0.0), A("LE COUVERCLE CLAQUE", F["couvercle"], None),
           A("serrure", F["serrure"], CLIC, True, 0.010, 0.010, False), Z("poussière d'or qui s'éteint", *F["poussiere"], (1000, 6500), 0.0)]
    E["PI_Finisher"] = ev
    return E


DESCRIPTIONS = {
    "PI_Tir_Couche": "Se pose SOUS la détonation : silex qui claque, toux de petit canon, courte queue de fonte et de bois.",
    "PI_Tir_Meca": "Le grand ressort lâche, le chien s'abat, le barillet indexe (3 ms) ; le chien se réarme en deux temps (demi-armé 0,094, plein armé 0,120).",
    "PI_Vide": "La platine claque dans la chambre vide, une étincelle maigre qui ne prend pas.",
    "PI_Sortie": "Cuir qui plie, métal qui glisse, souffle ; choc plein bois + fonte ; le silex prend, l'énergie file ; chien armé en deux temps.",
    "PI_Recharge": "Loquet, le barillet bute ; six douilles noircies qui se défont en poussière ; six doublons (la si do ré mi fa) ; CLAC ; le silex se ranime ; chien armé ; choc sourd de coque.",
    "PI_Inspect": "Six crans qui ralentissent (chaque doublon a la note qu'il a à la recharge), cinq sabords en cascade, l'énergie remonte, une pièce saute, tourne, retombe en poussière, tour du doigt, souffle, "
                  "les cinq volets claquent, calée.",
    "PI_Attente_Piece": "Une pièce roule sur la fonte gravée, de près à loin, hésite, bascule, poussière, calée.",
    "PI_Attente_Navire": "Trois grincements de coque, deux volets qui battent, le silex crépite deux fois, l'énergie passe, calée.",
    "PI_Kill_1": "Un coup de canon sec et deux pièces claires qui tintent (la, ré).",
    "PI_Kill_2": "Le même coup, un cran plus haut (fa, do).",
    "PI_Kill_3": "Encore plus haut, trois tintes (ré, fa, la) et quelques pièces derrière.",
    "PI_Kill_4": "Le plus haut, quatre tintes (fa, do, fa, do), une poignée de pièces : on sent que le 5e arrive.",
    "PI_Kill_5": "LE TRÉSOR : deux canons, les notes de la série d'un trait (la do ré fa la), le coup final et l'accord ré - la qui tient, des pièces qui retombent.",
    "PI_Finisher": "THE CAPTAIN'S DUE : doublon, l'or gagne le corps, la rose des vents, le coffre s'ouvre, le poing se ferme, la statue éclate en pièces, presque le silence, LE COUVERCLE (ré - la), la "
                   "serrure, poussière d'or.",
}


def pas_masques(x, seuil=-24.0):
    """Le test du contrat §1 : durée la plus longue où la bande des pas (100-500 Hz) reste au-dessus de « seuil » dBFS (RMS glissant 50 ms), et
    son maximum. Repères à -24 dBFS : MQ_Kill_5 0,54 s, RK_Kill_5 1,26 s, DL_Kill_5 1,21 s, RK_Inspect 0,60 s."""
    y = bande(x, 100, 500, 0.12)
    k = N(0.05)
    r = 10 * np.log10(np.convolve(y ** 2, np.ones(k) / k, mode="same") + 1e-12)
    b = np.flatnonzero(np.diff(np.concatenate([[0], (r > seuil).astype(int), [0]])))
    return (max((b[1::2] - b[::2]) / SR) if len(b) else 0.0), float(r.max())


def mesurer(nom, x):
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    tp = dl.attaques_aveugles(x)
    cache, lignes, ecarts = {}, [], []
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, contrat, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            ta = max(float(tp[int(np.argmin(np.abs(tp - t)))]), 0.0) if len(tp) else 9.0
            ecarts.append((nom, lib, t, ta, tm, contrat))
            lignes.append("  - %s : **%.3f** à l'aveugle (demandé %.3f, écart %+.0f ms) ; %.3f dans sa bande%s ; crête locale %.1f dBFS"
                          % (lib, ta, t, (ta - t) * 1000, tm, "" if contrat else " [repère interne]", cr))
        else:
            _, lib, t0, t1, b, marge = ev
            e = lisse(env_bande(x, b), 0.02)
            i0, i1 = max(N(t0 - marge), 0), min(N(t1 + marge), len(e) - 1)
            seg = e[i0:i1]
            k = np.nonzero(seg > 0.25 * seg.max())[0]
            lignes.append("  - %s : demandé %.2f -> %.2f s ; dans cette fenêtre (%s) : début %.2f, max %.2f, fin %.2f s"
                          % (lib, t0, t1, "%s-%s Hz" % (b[0] or 0, b[1] or "") if b else "tout le spectre", (i0 + k[0]) / SR, (i0 + int(np.argmax(seg))) / SR, (i0 + k[-1]) / SR))
    return lignes, ecarts


def silence_finisher(x):
    a, b = FIN["silence"]
    s = x[N(a + 0.002):N(b)]
    return db(np.max(np.abs(s))), db(np.sqrt(np.mean(s ** 2)))


def ecrire_sons_md():
    L = ["# Sons du Sheriff « CURSED TREASURE » (Pirate) : audio/pirate/pirate_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a écoutés.**",
         "Instants en secondes depuis le début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini de deux façons : « à",
         "l'aveugle » (détecteur du Dawnlotus, qui ne connaît pas les instants demandés, mêmes réglages partout ; on prend l'attaque la plus",
         "proche) et « dans sa bande » (bs.attaque, ne cherche qu'à ±10-15 ms : écart borné d'avance, à ne pas prendre comme preuve). Zones :",
         "début / maximum / fin de l'énergie (seuil 25 %) à l'intérieur de la fenêtre demandée. « Repère interne » = pas un moment du contrat.",
         "Sonie = pondération K simplifiée (comme les autres skins) ; s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ; richesse =",
         "tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort (sur 16) ; surface sonore = trames de 50 ms x tiers d'octave (100 Hz-9 kHz)",
         "au-dessus de -50 dBFS, en secondes de spectre plein ; pas masqués = plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS.", ""]
    ks = [os.path.join(SORTIE, "PI_Kill_%d.wav" % k) for k in range(1, 6)]
    if all(os.path.exists(p) for p in ks):
        xs = [bs.lire_wav(p) for p in ks]
        L += ["## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("durée (s)", lambda x: "%.1f" % (len(x) / SR)), ("crête (dBFS)", lambda x: "%.1f" % ws.stats(x)[0]), ("RMS (dBFS)", lambda x: "%.1f" % ws.stats(x)[1]),
                        ("sonie s400", lambda x: "%.1f" % sonie(x[:N(0.4)])), ("sonie, pointe", lambda x: "%.1f" % glissante(x)), ("sonie du fichier", lambda x: "%.1f" % sonie(x)),
                        ("énergie totale (dB)", lambda x: "%.1f" % (10 * np.log10(np.sum(x ** 2) / SR))), ("richesse (/16)", lambda x: "%d" % richesse(x)),
                        ("surface sonore (s de spectre plein)", lambda x: "%.2f" % surface(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(x) for x in xs)))
        for d_, p, lib in (("moustique", "MQ", "Mosquito"), ("reckoning", "RK", "Reckoning"), ("dawnlotus", "DL", "Dawnlotus")):
            q = [os.path.join(AUDIO, d_, "%s_Kill_%d.wav" % (p, k)) for k in range(1, 6)]
            if all(os.path.exists(v) for v in q):
                L.append("| %s, s400 | %s |" % (lib, " | ".join("%.1f" % sonie(bs.lire_wav(v)[:N(0.4)]) for v in q)))
        L.append("")
    L += ["## Pour caler et équilibrer",
          "- **Tir** : lancer la détonation, PI_Tir_Couche et PI_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation normalisée : même",
          "  Volume que la détonation. La mécanique : même Volume que les autres *_Tir_Meca.",
          "- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).",
          "- **Finisher, gestes** : même Volume que ceux du Mosquito, du Reckoning et du Dawnlotus.", ""]
    i_ctrl = len(L)
    ecarts, hasard, pas = [], [], []
    for nom in SONS:
        p = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(p):
            continue
        x = bs.lire_wav(p)
        c, r, r150 = ws.stats(x)
        h8, h10, centre, bas = diagnostic(x)
        L += ["## %s.wav" % nom,
              "- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (150 premières ms %.1f) ; sonie %.1f (s400 %.1f, pointe %.1f) ; richesse %d ; centre %d Hz ; < 200 Hz %.0f %% ; > 8 kHz %.2f %% ; > 10 kHz %.3f %%"
              % (len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), glissante(x), richesse(x), centre, bas, h8, h10),
              "- référence de niveau : " + NIVEAUX[nom]["ref"], "- " + DESCRIPTIONS[nom]]
        li, ec = mesurer(nom, x)
        L += li
        ecarts += ec
        pm, mx = pas_masques(x)
        pas.append((nom, pm))
        L.append("  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : %.2f s au plus ; maximum de la bande %.0f dBFS" % (pm, mx))
        if nom == "PI_Finisher":
            L.append("  - presque le silence %.2f -> %.2f s : crête **%.1f dBFS**, RMS %.1f dBFS" % (*FIN["silence"], *silence_finisher(x)))
        L.append("")
        tp = dl.attaques_aveugles(x)
        rd = np.random.default_rng(1).uniform(0, len(x) / SR, 2000)
        hasard.append(np.mean(np.abs(tp[None] - rd[:, None]).min(1) <= 0.010))
    ct = [abs(ta - t) for _, _, t, ta, _, c_ in ecarts if c_]
    if ct:
        hors = [q for q in pas if q[0] != "PI_Finisher"]
        L[i_ctrl:i_ctrl] = ["**Contrôle à l'aveugle** : %d / %d attaques du contrat à ±10 ms (pire écart %.0f ms). Témoin : un instant pris au hasard tomberait à ±10 ms d'une"
                            % (sum(e <= 0.010 for e in ct), len(ct), 1000 * max(ct)),
                            "attaque dans %.0f %% des cas (sons denses : jusqu'à %.0f %%)." % (100 * np.mean(hasard), 100 * max(hasard)), "",
                            "**Les pas restent audibles** (contrat §1 : aucune couche tenue plus de 0,6 s entre 100 et 500 Hz à fort niveau, hors finisher) : pire cas %.2f s (%s)."
                            % (max(q[1] for q in hors), max(hors, key=lambda q: q[1])[0]), ""]
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts, pas


def image(x, chemin, marques=(), Lg=1400):
    """Enveloppe (haut, or) + spectrogramme log 40 Hz-12 kHz (bas ; fenêtre longue sous 500 Hz, courte au-dessus) ; traits turquoise = moments."""
    H1, H2 = 150, 360
    img = np.zeros((H1 + H2, Lg, 3))
    n = len(x)
    for i, c in enumerate(np.array_split(np.abs(x), Lg)):
        a = int(min(1, c.max()) * (H1 / 2 - 2))
        r = int(min(1, np.sqrt(np.mean(c ** 2))) * (H1 / 2 - 2))
        img[H1 // 2 - a:H1 // 2 + a + 1, i] = (134, 88, 30)
        img[H1 // 2 - r:H1 // 2 + r + 1, i] = (240, 196, 110)
    f = 40 * (12000 / 40) ** np.linspace(1, 0, H2)
    for fen, sel in ((3072, f < 500), (1024, f >= 500)):
        w = np.hanning(fen)
        xp = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen)])
        idx = np.clip(f[sel] / (SR / fen), 0, fen // 2 - 1)
        i0 = idx.astype(int)
        fr = idx - i0
        lig = H1 + np.flatnonzero(sel)
        for i in range(Lg):
            a = int(i * n / Lg)
            S = np.abs(np.fft.rfft(xp[a:a + fen] * w)) * (2048 / fen) ** 0.7
            v = np.clip((20 * np.log10(S[i0] * (1 - fr) + S[i0 + 1] * fr + 1e-6) + 25) / 72, 0, 1)
            img[lig, i] = np.stack([v ** 0.85 * 255, v ** 1.7 * 220, 26 * (1 - v) + v ** 3.2 * 190], 1)
    for k in range(int(n / SR * 10) + 1):
        xk = int(k * 0.1 * SR / n * Lg)
        if xk < Lg:
            img[H1 - (26 if k % 10 == 0 else 10):H1, xk] = (120, 160, 255)
    for q in (100, 500, 900, 3800):                                            # repères : la bande des pas (100-500) et celle des pièces (900-3800)
        y = H1 + int(round(np.log(12000 / q) / np.log(12000 / 40) * (H2 - 1)))
        img[y, ::14] = (120, 220, 200)
    for t in marques:
        xk = int(t * SR / n * Lg)
        if xk < Lg:
            img[:H1:2, xk] = (60, 214, 190)
            img[H1::4, xk] = (60, 214, 190)
    ws.ecrire_png(chemin, img)


# ============================================================ CONTRÔLES (--verif)
def raie(x, f, demi=0.06):
    """Hauteur de la raie la plus forte à ±6 % de f (Hz), et de combien elle dépasse la médiane de son demi-ton élargi (dB)."""
    Nf = 1 << 18
    S = np.abs(np.fft.rfft(x * np.hanning(len(x)), Nf))
    fr = np.fft.rfftfreq(Nf, 1 / SR)
    m = (fr > f * (1 - demi)) & (fr < f * (1 + demi))
    v = (fr > f * 0.84) & (fr < f * 1.19)
    return fr[m][np.argmax(S[m])], db(S[m].max() / np.median(S[v]))


def verif():
    print("== bords, continu, aigus, durée")
    for nom in SONS:
        x = bs.lire_wav(os.path.join(SORTIE, nom + ".wav"))
        X = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1 / SR)
        print("%-18s 1er %.4f dernier %.4f continu %+.5f > 9 kHz %.3f %% > 10 kHz %.4f %% durée %.3f (demandé %.2f)"
              % (nom, x[0], x[-1], x.mean(), 100 * X[f > 9000].sum() / X.sum(), 100 * X[f > 10000].sum() / X.sum(), len(x) / SR, DUREES[nom]))
    print("== écart moyen de couleur (dB, tiers d'octave 50 Hz-10 kHz) avec les autres skins, même rôle")
    autres = (("moustique", "MQ_%s"), ("reckoning", "RK_%s"), ("dawnlotus", "DL_%s"), ("watergun", "WG_%s"), ("requiem", "RQ_%s"), ("epic_v2", "E_Kraken_%s"))
    for role in ("Tir_Couche", "Tir_Meca", "Vide", "Sortie", "Recharge", "Inspect", "Kill_1", "Kill_2", "Kill_3", "Kill_4", "Kill_5", "Finisher"):
        a = np.maximum(mq.tiers(bs.lire_wav(os.path.join(SORTIE, "PI_%s.wav" % role))), -45)
        s = []
        for d_, p in autres:
            q = os.path.join(AUDIO, d_, (p % role) + ".wav")
            if os.path.exists(q):
                s.append("%s %.1f" % (p.split("_%")[0].replace("E_", ""), np.sqrt(np.mean((a - np.maximum(mq.tiers(bs.lire_wav(q)), -45)) ** 2))))
        print("%-12s %s" % (role, "  ".join(s)))
    print("== notes : raie la plus proche, écart en centièmes de demi-ton, relief sur le voisinage")
    x = bs.lire_wav(os.path.join(SORTIE, "PI_Recharge.wav"))
    for t, nm in zip(RECH["pieces"], DOUBLONS):
        f, r = raie(x[N(t + 0.004):N(t + 0.055)], hz(nm))
        print("  recharge %.2f s %s : %.0f Hz (%+.0f), %.0f dB" % (t, nm, f, 1200 * np.log2(f / hz(nm)), r))
    for nom, a, b, ns in (("PI_Kill_5", 0.55, 1.4, ("D2", "A2", "D5", "A5", "D6", "A6", "D7")), ("PI_Finisher", 2.21, 2.75, ("D2", "A2", "D3", "D4", "A4", "D5", "A5", "D6"))):
        x = bs.lire_wav(os.path.join(SORTIE, nom + ".wav"))
        print("  %s %.2f-%.2f s : %s" % (nom, a, b, "  ".join("%s %+.0f (%.0f dB)" % (q, 1200 * np.log2(raie(x[N(a):N(b)], hz(q), 0.03)[0] / hz(q)), raie(x[N(a):N(b)], hz(q), 0.03)[1]) for q in ns)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    noms = [a for a in args if a in SONS] or ([] if ("--md" in args or "--verif" in args) else list(SONS))
    for nom in noms:
        m = SONS[nom]()
        x = finaliser(m, nom, **NIVEAUX[nom])
        assert len(x) == N(DUREES[nom]), (nom, len(x) / SR)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ev = evenements().get(nom, [])
        image(x, os.path.join(SORTIE, nom + ".png"), [e[2] for e in ev if e[0] == "A" and e[4]] + [t for e in ev if e[0] == "Z" for t in (e[2], e[3])])
        c, r, r150 = ws.stats(x)
        h8, h10, centre, bas = diagnostic(x)
        print("%-18s %.2fs crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f pointe %5.1f rich %2d surf %.2f centre %4d <200 %2.0f%% >8k %.2f%% lim %.1f pas %.2f"
              % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), glissante(x), richesse(x), surface(x), centre, bas, h8, DRIVE[nom], pas_masques(x)[0]), flush=True)
        if "--couches" in args:
            print(m.rapport(), flush=True)
    if "--sans-md" not in args and (noms or "--md" in args):
        ec, pas = ecrire_sons_md()
        for nom, lib, t, ta, tm, contrat in ec:
            if abs(ta - t) > 0.010 or abs(tm - t) > 0.010:
                print("  /!\\ %s : %s demandé %.3f, à l'aveugle %.3f, dans sa bande %.3f%s" % (nom, lib, t, ta, tm, "" if contrat else " [interne]"))
        for nom, pm in pas:
            if pm > 0.6 and nom != "PI_Finisher":
                print("  /!\\ %s : pas masqués %.2f s" % (nom, pm))
        print("SONS.md écrit.")
    if "--verif" in args:
        verif()
