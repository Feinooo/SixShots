# -*- coding: utf-8 -*-
"""
SIX SHOTS — sons « REVOLVER CLASSIQUE » communs aux 5 skins de base du Sheriff.
Fabriqués de zéro (synthèse numpy, aucun enregistrement), avec les outils de audio/watergun_sons.py
(comme audio/couteau_baril_sons.py).

Lancer avec le Python de Blender :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/basique_sons.py [noms...]
Sortie : audio/basique/<nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme)
         + audio/basique/SONS.md (durées, instants MESURÉS des transitoires, crête, RMS), réécrit à chaque lancement
           à partir de tous les .wav présents (on peut donc ne refaire qu'un son).

La DÉTONATION n'est pas ici : le pilote la choisit (son sous licence du Creator Store) et la pose sur
Basique_Tir_Meca, à 0,000 (le chien s'abat = le coup part).

Ambiance : revolver classique en acier, mécanique bien huilée. Recette de chaque choc métallique :
  - l'attaque : un « tic » de bruit très court (0,3-0,8 ms) : c'est ce qui le rend lisible dans Roblox ;
  - les pièces : CHAQUE pièce de l'arme a ses modes (sinus amortis, fréquences inharmoniques, chacun doublé d'un jumeau
    à peine désaccordé qui le fait « frémir »), excités par un petit coup de bruit (convolution) : timbre de métal
    frappé, pas de bip. Les mêmes modes servent partout (même carcasse, même barillet) : c'est le MÊME revolver ;
  - la masse : un petit coup grave court + un « chunk » de bruit médium (sans eux, un clic sonne en plastique) ;
  - rien d'électronique, et rien qui siffle au-dessus de 8 kHz (modes <= 6,4 kHz, adoucissement final à 9 kHz).

Chaque élément a sa graine : une couche seule (Couche_*.wav) et la même couche dans une piste complète sont identiques
(seuls la petite réverbération et le mastering de la piste s'ajoutent).
Moments (s depuis le début de l'action en jeu) : tables TIR, SORTIE, RECH, INSP ci-dessous (changer avec les animations) ;
série de kills 1 -> 5 : table KS (Basique_Kill_1..5).
"""
import importlib.util, os, sys, wave
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("watergun_sons", os.path.join(ICI, "watergun_sons.py"))
ws = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ws)

SR = ws.SR
T, piste, poser, bruit, bande, env = ws.T, ws.piste, ws.poser, ws.bruit, ws.bande, ws.env
coup_sourd, reverb, mastering = ws.coup_sourd, ws.reverb, ws.mastering

SORTIE = os.path.join(ICI, "basique")
os.makedirs(SORTIE, exist_ok=True)

rng = ws.rng


# ============================================================ outils
def graine(g):
    """Remet le hasard à une graine fixe (ws.bruit, ws.reverb et nos fonctions puisent tous dans ws.rng)."""
    global rng
    ws.rng = np.random.default_rng(g)
    rng = ws.rng


def norm(x):
    m = np.max(np.abs(x))
    return x / m if m > 0 else x


def convol(a, b):
    n = len(a) + len(b) - 1
    N = 1 << int(np.ceil(np.log2(n)))
    return np.fft.irfft(np.fft.rfft(a, N) * np.fft.rfft(b, N), N)[:n]


def adoucir(x, hi=9000):
    """Retire doucement ce qui dépasse ~9 kHz (pente large : aucun pré-écho sur les attaques)."""
    return bande(x, 0, hi, 0.3)


def master(x, crete_db, satur, queue):
    """Le mastering des outils (saturation douce, crête, fondu de fin), puis on re-filtre au-dessus de 9 kHz : la
    saturation fabrique de petites harmoniques aiguës (3 x 3,5 kHz = 10,5 kHz) qu'on ne veut pas."""
    y = adoucir(mastering(adoucir(x), crete_db, satur, queue))
    y *= 10 ** (crete_db / 20) / (np.max(np.abs(y)) + 1e-9)
    k = int(0.0002 * SR)                    # 0,2 ms de montée : le fichier part de 0 (une attaque à 0,000 reste franche)
    y[:k] *= np.linspace(0, 1, k)
    return ws.fondu(y, queue)


# ============================================================ les pièces du revolver (modes : fréquences, amortis, poids)
# fréquences inharmoniques (aucun rapport entier : sinon le métal « chante » une note -> jouet ou bip)
CARCASSE = ([742, 1108, 1563, 2187, 2871, 3694, 4580],
            [0.085, 0.072, 0.060, 0.045, 0.033, 0.024, 0.016],
            [0.70, 1.00, 0.90, 0.75, 0.55, 0.40, 0.28])
BARILLET = ([1291, 1987, 2764, 3618, 4932],
            [0.055, 0.042, 0.032, 0.022, 0.014],
            [0.80, 1.00, 0.80, 0.55, 0.35])
CHIEN = ([2873, 3941, 5207, 6334],                 # chien, détente, arrêtoir : petites pièces dures
         [0.010, 0.0075, 0.0055, 0.004],
         [1.00, 0.85, 0.60, 0.40])
PETITES = ([3386, 4627, 5874],                     # cliquet, verrou, ressorts : toutes petites pièces
           [0.0055, 0.0042, 0.003],
           [1.00, 0.75, 0.50])


def resonance(pieces, d, dec_x=1.0, pente=0.0, battement=0.004, excit=0.0005, hauteur=1.0, jumeau=0.55):
    """La pièce frappée : ses modes (sinus amortis) excités par un petit coup de bruit (convolution).
    dec_x : résonance plus longue (>1) ou plus courte (<1) ; pente < 0 assourdit les aigus, > 0 les renforce ;
    battement : chaque mode a un jumeau légèrement désaccordé (poids jumeau) : le métal frémit au lieu de biper ;
    excit : durée du coup (plus court = plus d'aigus)."""
    fs, decs, amps = pieces
    t = T(d)
    ir = np.zeros_like(t)
    for f, dc, a in zip(fs, decs, amps):
        f = f * hauteur * (1 + rng.uniform(-0.004, 0.004))
        a = a * (f / 2000.0) ** pente
        ir += a * np.sin(2 * np.pi * f * t + rng.random() * 6.283) * np.exp(-t / (dc * dec_x))
        if battement:
            f2 = f * (1 + battement * rng.uniform(0.5, 1.0) * rng.choice([-1, 1]))
            ir += jumeau * a * np.sin(2 * np.pi * f2 * t + rng.random() * 6.283) * np.exp(-t / (dc * dec_x * 0.9))
    ex = bruit(0.004) * env(0.004, 0.00004, excit)
    return norm(convol(ex, ir)[:len(t)])


def etincelle(lo=1800, hi=10000, dec=0.0005, d=0.006):
    """L'attaque : un « tic » de bruit très court (métal contre métal). C'est lui qui rend le coup lisible."""
    return norm(bande(bruit(d), lo, hi, 0.25) * env(d, 0.00005, dec))


def mat(lo, hi, dec, d=0.05, att=0.0003):
    """« Chunk » : bruit médium très court (la masse qui encaisse)."""
    return norm(bande(bruit(d), lo, hi, 0.3) * env(d, att, dec))


def corps(f0, f1, dec, d=0.15):
    """Petit coup grave (sinus qui glisse) : le poids de l'acier."""
    return norm(coup_sourd(f0, f1, d, dec))


def filtre_mobile(x, lo_t, hi_t, pente=0.35, fen=1024, pas=256):
    """Passe-bande dont les bornes bougent dans le temps (STFT + recouvrement) : souffles de geste."""
    n = len(x)
    w = np.hanning(fen)
    pad = np.concatenate([np.zeros(fen), x, np.zeros(fen)])
    out = np.zeros_like(pad)
    poids = np.zeros_like(pad)
    lf = np.log2(np.maximum(np.fft.rfftfreq(fen, 1 / SR), 1.0))
    for a in range(0, len(pad) - fen, pas):
        t = (a + fen / 2 - fen) / SR
        lo, hi = lo_t(t), hi_t(t)
        m = 1 / (1 + np.exp(-(lf - np.log2(lo)) / pente)) / (1 + np.exp((lf - np.log2(hi)) / pente))
        out[a:a + fen] += np.fft.irfft(np.fft.rfft(pad[a:a + fen] * w) * m, fen) * w
        poids[a:a + fen] += w ** 2
    return (out / np.maximum(poids, 1e-3))[fen:fen + n]


def forme_cloche(n, pic, raideur=4.0):
    """Enveloppe en cloche u^a (1-u)^b, maximum à pic (0..1), nulle au début et à la fin (pas de clic)."""
    u = np.linspace(0, 1, n)
    a, b = pic * raideur, (1 - pic) * raideur
    s = u ** a * (1 - u) ** b
    return s / (s.max() + 1e-12)


# ============================================================ LES COUCHES (une par geste mécanique)
def chien_abattu(g=101):
    """Le chien s'abat (tir) : « CLAC » sec. Attaque large bande + petites pièces aiguës + la carcasse qui sonne
    ~0,15 s (la « queue » métallique) + petit coup grave et « chunk » (la masse de l'acier)."""
    graine(g)
    d = 0.30
    out = piste(d)
    poser(out, etincelle(1500, 10000, 0.0005), 0, 0.85)
    poser(out, resonance(CHIEN, 0.08, excit=0.0003), 0.0003, 0.75)
    poser(out, resonance(CARCASSE, d, 0.85, -0.2), 0.0005, 0.42)
    poser(out, mat(250, 1600, 0.006), 0, 0.5)
    poser(out, corps(260, 115, 0.018, 0.12), 0, 0.45)
    return norm(out)


def chien_vide(g=111):
    """Le chien s'abat sur une chambre vide : clic sec et CREUX, très net (moins de masse que le tir, une petite
    résonance creuse dans le médium, carcasse plus courte)."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, etincelle(1600, 10000, 0.0004), 0, 0.95)
    poser(out, resonance(CHIEN, 0.07, 0.9, hauteur=1.04), 0.0003, 0.7)
    creux = ([612, 968, 1415], [0.022, 0.016, 0.011], [1.0, 0.7, 0.45])
    poser(out, resonance(creux, 0.12, battement=0.002), 0.0004, 0.42)
    poser(out, resonance(CARCASSE, d, 0.4), 0.0005, 0.18)
    poser(out, mat(500, 2400, 0.004), 0, 0.35)
    return norm(out)


def chien_arme(g=201):
    """Armement au pouce : « tch-tchk ». Clic 1 (0,000 : l'arrêtoir libère le barillet), le ressort et le barillet
    qui tourne entre les deux, clic 2 (0,025 : le chien se bloque en position armée), plus fort, avec la carcasse."""
    graine(g)
    d = 0.28
    out = piste(d)
    poser(out, etincelle(2200, 10000, 0.0004), 0, 0.5)
    poser(out, resonance(PETITES, 0.05, 1.1, hauteur=0.92), 0.0003, 0.42)
    poser(out, resonance(CARCASSE, 0.12, 0.35, 0.2), 0.0005, 0.08)
    fr = bande(bruit(0.024), 2200, 6500, 0.3) * np.linspace(0.3, 1.0, int(round(0.024 * SR))) ** 1.2
    poser(out, norm(fr), 0.002, 0.07)
    c2 = 0.025
    poser(out, etincelle(1500, 10000, 0.0006), c2, 0.85)
    poser(out, resonance(CHIEN, 0.08, 1.1, hauteur=0.95), c2 + 0.0003, 0.7)
    poser(out, resonance(CARCASSE, d - c2, 0.8, -0.1), c2 + 0.0005, 0.32)
    poser(out, mat(300, 1800, 0.006), c2, 0.4)
    poser(out, corps(240, 115, 0.014, 0.1), c2, 0.4)
    return norm(out)


def index_clic(g=301, hauteur=1.0):
    """L'arrêtoir tombe dans son cran (indexation du barillet) : « tk » net, petit et métallique.
    (hauteur 0,85 = le déverrouillage de la recharge.)"""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, etincelle(2400 * hauteur, 10000, 0.00035), 0, 0.8)
    poser(out, resonance(PETITES, 0.06, 1.2, hauteur=0.95 * hauteur), 0.0003, 0.6)
    poser(out, resonance(BARILLET, d, 0.4, hauteur=hauteur), 0.0005, 0.2)
    poser(out, corps(420 * hauteur, 210 * hauteur, 0.006, 0.04), 0, 0.18)
    return norm(out)


def cliquet(g=401, hauteur=1.0):
    """Un tic du cliquet quand le barillet tourne : plus petit et plus sec que l'indexation."""
    graine(g)
    d = 0.08
    out = piste(d)
    poser(out, etincelle(2800, 10000, 0.0003), 0, 0.75)
    poser(out, resonance(PETITES, 0.05, 0.9, hauteur=1.08 * hauteur), 0.0002, 0.6)
    poser(out, resonance(BARILLET, d, 0.25, 0.3, hauteur=hauteur), 0.0004, 0.14)
    return norm(out)


def ouverture(g=801):
    """Le barillet bascule et bute en position ouverte : « clac » métallique moyen (la grue touche la butée),
    avec un petit rebond 18 ms après."""
    graine(g)
    d = 0.30
    out = piste(d)
    poser(out, etincelle(1200, 9500, 0.0006), 0, 0.75)
    poser(out, resonance(BARILLET, d, 0.9, 0.15), 0.0005, 0.65)
    poser(out, resonance(CARCASSE, d, 0.75, -0.1), 0.0008, 0.38)
    poser(out, mat(250, 1700, 0.008), 0, 0.42)
    poser(out, corps(205, 95, 0.025, 0.15), 0, 0.38)
    poser(out, resonance(PETITES, 0.04, 1.0, hauteur=0.85), 0.018, 0.14)
    return norm(out)


def fermeture(g=701):
    """Le barillet se referme d'un coup sec : « CLAC » franc, le coup le plus fort de la recharge.
    Attaque large bande + le verrou qui claque + barillet ET carcasse qui sonnent (acier massif) + coup grave et
    « chunk » (la masse) + le barillet qui se cale (2 micro-chocs)."""
    graine(g)
    d = 0.45
    out = piste(d)
    poser(out, etincelle(1000, 10000, 0.0008), 0, 1.0)                 # la grue frappe la carcasse...
    poser(out, resonance(BARILLET, 0.3, 1.0, 0.2), 0.0005, 0.72)
    poser(out, resonance(CARCASSE, d, 1.0, 0.0), 0.0008, 0.5)
    poser(out, mat(220, 1900, 0.008), 0, 0.55)
    poser(out, corps(240, 112, 0.028, 0.2), 0, 0.5)                    # masse (médium-grave, pas une grosse caisse)
    poser(out, etincelle(2500, 9000, 0.0004), 0.004, 0.6)              # ... et le verrou claque 4 ms après : « cl-ACK »
    poser(out, resonance(CHIEN, 0.08, 1.2, hauteur=1.05, excit=0.0003), 0.0042, 0.8)
    poser(out, resonance(PETITES, 0.04, hauteur=0.9), 0.009, 0.12)
    poser(out, resonance(PETITES, 0.04, hauteur=1.05), 0.014, 0.07)
    return norm(out)


def ejection(g=501):
    """« SHHK » : la tige pousse l'étoile, les 6 douilles glissent ensemble hors des chambres (laiton contre acier) :
    petit clic au départ, 6 traînées de bruit décalées colorées par les modes du laiton, choc de fin de course à 85 ms."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, etincelle(1800, 8000, 0.0005), 0, 0.8)                  # la tige pousse l'étoile : départ net
    poser(out, resonance(PETITES, 0.04, hauteur=0.8), 0.0003, 0.45)
    poser(out, mat(400, 2200, 0.006), 0, 0.3)
    # le glissement : 6 traînées (une par douille), attaque immédiate puis décroissance (« shhk », pas « shhhh »)
    gl = piste(d)
    for _ in range(6):
        t0 = rng.uniform(0.0005, 0.006)
        L = rng.uniform(0.05, 0.08)
        u = np.arange(int(round(L * SR))) / (L * SR)
        poser(gl, bande(bruit(L), 1800, 6500, 0.2) * np.clip(u / 0.03, 0, 1) * (1 - u) ** 1.6, t0, rng.uniform(0.6, 1.0))
    # le raclage : micro-accrocs du laiton sur l'acier (impulsions au hasard) -> grain métallique, pas du souffle
    acc = piste(d)
    k = rng.poisson(1500 * 0.075)
    acc[rng.integers(0, int(0.075 * SR), k)] += rng.exponential(1.0, k) * rng.choice([-1, 1], k)
    acc *= np.exp(-T(d) / 0.03)
    laiton = ([2650, 3720, 4810, 5930], [0.006, 0.005, 0.004, 0.003], [1.0, 0.8, 0.6, 0.4])
    tl = T(0.03)
    ir = sum(a * np.sin(2 * np.pi * f * tl + rng.random() * 6.283) * np.exp(-tl / dc) for f, dc, a in zip(*laiton))
    poser(out, norm(gl), 0.0005, 0.28)
    poser(out, norm(convol(norm(gl) + 0.8 * norm(acc), ir)[:len(gl)]), 0.0005, 0.55)
    poser(out, resonance(BARILLET, 0.12, 0.5), 0.085, 0.25)               # fin de course : l'étoile bute
    poser(out, etincelle(2500, 8000, 0.0004), 0.085, 0.2)
    return norm(out)


DOUILLES_T = []   # instants (dans la couche) de chaque tintement, remplis par douilles_sol() pour SONS.md


def douilles_sol(g=601):
    """Les 6 douilles tombent et tintent au sol : laiton (modes 3-7 kHz propres à chaque douille), « tink » courts,
    1 à 3 rebonds de plus en plus rapprochés et faibles, petit « tap » du sol ; plus lointain : aigus adoucis + un peu
    plus de réverbération. 1er tintement à 0,000 (à poser à 0,55 dans la recharge)."""
    graine(g)
    d = 0.65
    out = piste(d)
    DOUILLES_T.clear()
    debuts = [0.000, 0.047, 0.101, 0.158, 0.219, 0.288]
    for i, t in enumerate(debuts):
        t = t + (rng.uniform(-0.008, 0.008) if i else 0.0)
        f0 = rng.uniform(3000, 3900)
        modes_d = ([f0, f0 * rng.uniform(1.34, 1.42), f0 * rng.uniform(1.80, 1.90)],
                   [0.040, 0.028, 0.018], [1.0, 0.6, 0.4])
        a = rng.uniform(0.65, 1.0) * (1 - 0.05 * i)
        dt = rng.uniform(0.045, 0.075)
        for _ in range(int(rng.integers(1, 4))):
            if t > d - 0.2:
                break
            tin = piste(0.2)
            poser(tin, etincelle(2500, 8000, 0.0003), 0, 0.5)
            poser(tin, resonance(modes_d, 0.2, rng.uniform(0.7, 1.2), battement=0.003, excit=0.0003), 0.0002, 1.0)
            poser(tin, mat(500, 2200, 0.003), 0, 0.2)
            poser(out, tin, t, a)
            DOUILLES_T.append(round(t, 3))
            t += dt
            dt *= rng.uniform(0.45, 0.65)
            a *= rng.uniform(0.3, 0.5)
    DOUILLES_T.sort()
    out = bande(out, 0, 6500, 0.35)
    out = reverb(out, 0.5, 0.09, 0.25, 400, 6000)
    return norm(out)


CART_PRE = 0.030   # dans Couche_Cartouche, le choc arrive 30 ms après le début (le glissement le précède)


def cartouche(g=1001):
    """Une cartouche entre dans sa chambre : glissement court (laiton dans l'acier, 30 ms) puis petit choc mat
    (le culot bute contre le barillet) à CART_PRE."""
    graine(g)
    d = 0.15
    out = piste(d)
    n = int(round(CART_PRE * SR))
    poser(out, norm(bande(bruit(CART_PRE), 1500, 6000, 0.3) * np.linspace(0, 1, n) ** 1.5), 0, 0.22)
    c = CART_PRE
    poser(out, etincelle(1800, 8000, 0.0004), c, 0.35)
    poser(out, mat(350, 2600, 0.004), c, 0.7)
    poser(out, resonance(([1480, 2310, 3390], [0.009, 0.007, 0.005], [1.0, 0.7, 0.5]), 0.06), c, 0.4)
    poser(out, corps(320, 160, 0.008, 0.05), c, 0.35)
    return norm(out)


def paume(g=901):
    """L'arme se cale dans la paume : choc sourd doux (main) + petit cliquetis du métal (le jeu des pièces : 6 ms)
    + petit clic à 20 ms."""
    graine(g)
    d = 0.25
    out = piste(d)
    poser(out, corps(150, 75, 0.022, 0.15), 0, 0.6)                   # un peu de poids...
    poser(out, mat(100, 800, 0.014, 0.1, 0.0012), 0, 1.0)              # ... surtout la main (bruit sourd, pas un « boum »)
    poser(out, mat(800, 3000, 0.005, 0.05, 0.0008), 0, 0.2)
    poser(out, resonance(PETITES, 0.05, 1.3, hauteur=0.85), 0.006, 0.22)
    poser(out, resonance(PETITES, 0.05, 1.0, hauteur=1.0), 0.020, 0.15)
    poser(out, resonance(CARCASSE, 0.15, 0.4, -0.3), 0.006, 0.07)
    return norm(out)


def souffle_geste(d=0.35, f0=350, f1=1300, f2=650, pic=0.4, g=1101, corps_grave=0.25):
    """L'arme qui bouge dans l'air : bruit filtré dont la bande monte puis redescend (elle passe près de l'oreille),
    enveloppe en cloche (maximum à pic x d), un peu de grave (le bras)."""
    graine(g)
    n = int(round(d * SR))

    def fc(tt):
        u = min(max(tt / d, 0.0), 1.0)
        return f0 * (f1 / f0) ** (u / pic) if u < pic else f1 * (f2 / f1) ** ((u - pic) / (1 - pic))

    forme = forme_cloche(n, pic)
    x = norm(filtre_mobile(bruit(d), lambda tt: fc(tt) / 1.9, lambda tt: fc(tt) * 1.9) * forme)
    x += corps_grave * norm(bande(bruit(d), 90, 350, 0.4) * forme)
    return norm(x)


def frottement(d=0.22, densite=900, lo=700, hi=4200, g=1201):
    """Cuir / tissu / peau qui frotte : micro-accrocs (stick-slip : impulsions au hasard filtrées) + souffle de tissu."""
    graine(g)
    n = int(round(d * SR))
    t = np.arange(n) / SR
    imp = np.zeros(n)
    k = rng.poisson(densite * d)
    imp[rng.integers(0, n, k)] += rng.exponential(1.0, k) * rng.choice([-1, 1], k)
    craq = norm(bande(imp, lo, hi, 0.3))
    tissu = norm(bande(bruit(d), 300, 3200, 0.3))
    mod = norm(bande(bruit(d), 0, 18, 0.5))
    forme = np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.06, 0, 1)
    return norm((0.6 * craq + tissu * (0.7 + 0.3 * mod)) * forme)


def rotation(d, g=1301, ralenti=False):
    """Le barillet qui tourne : léger frottement acier contre acier (très faible, sous les tics)."""
    graine(g)
    n = int(round(d * SR))
    t = np.arange(n) / SR
    x = bande(bruit(d), 2200, 6500, 0.3)
    forme = np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.02, 0, 1)
    if ralenti:
        forme *= np.exp(-t / (d * 0.5))
    return norm(x * forme)


# ============================================================ LES PISTES COMPLÈTES
def finir(out, crete=-1.0, satur=1.0, queue=0.03, piece=(0.4, 0.06, 0.10), g=1999):
    """Petite pièce (réverbération courte, l'arme est tenue près de soi), adoucissement > 9 kHz, mastering."""
    graine(g)
    if piece:
        out = reverb(out, piece[0], piece[1], piece[2], 300, 7000)
    return master(out, crete, satur, queue)


# ---------------- TIR (couche mécanique SOUS la détonation, 0,35 s)
TIR = {"chien": 0.000, "rotation": (0.015, 0.135), "index": 0.075}


def tir_meca():
    d = 0.35
    out = piste(d)
    poser(out, chien_abattu(), TIR["chien"], 1.0)
    a, b = TIR["rotation"]
    poser(out, rotation(b - a), a, 0.03)
    poser(out, index_clic(), TIR["index"], 0.45)
    return finir(out, queue=0.03)


# ---------------- TIR À VIDE (0,30 s)
def vide():
    d = 0.30
    out = piste(d)
    poser(out, chien_vide(), 0.000, 1.0)
    poser(out, rotation(0.12, 1302), 0.015, 0.025)
    poser(out, index_clic(302), 0.075, 0.38)
    return finir(out, queue=0.03)


# ---------------- SORTIE (geste de 0,55 s)
SORTIE_T = {"frottement": (0.00, 0.22), "souffle": (0.00, 0.30, 0.45), "paume": 0.330, "arme": 0.385}


def sortie():
    d = 0.65
    out = piste(d)
    a, b = SORTIE_T["frottement"]
    poser(out, frottement(b - a), a, 0.28)
    t0, ds, pic = SORTIE_T["souffle"]
    poser(out, souffle_geste(ds, 330, 1250, 600, pic, g=1102), t0, 0.30)
    poser(out, paume(), SORTIE_T["paume"], 0.5)
    poser(out, chien_arme(), SORTIE_T["arme"], 1.0)
    return finir(out, queue=0.04)


# ---------------- RECHARGE (2,00 s + traîne)
RECH = {
    "poignet": (0.00, 0.16, 0.30), "deverrou": 0.080, "bascule": (0.09, 0.13), "ouverture": 0.220, "ejection": 0.360,
    "douilles": 0.55, "cartouches": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30), "fermeture": 1.400,   # 6 balles, 1 par chambre
    "cliquets": (1.42, 0.0425, 9), "retour": (1.65, 0.30, 0.40),
}


def recharge():
    d = 2.25
    out = piste(d)
    R = RECH
    t0, ds, pic = R["poignet"]
    poser(out, souffle_geste(ds, 400, 1500, 700, pic, g=1103), t0, 0.22)               # coup de poignet
    poser(out, index_clic(311, 0.85), R["deverrou"], 0.28)                            # déverrouillage
    a, ds = R["bascule"]
    poser(out, rotation(ds, 1303) * np.linspace(0.3, 1, int(round(ds * SR))), a, 0.03)  # la grue pivote
    poser(out, ouverture(), R["ouverture"], 0.45)                                     # butée ouverte
    poser(out, ejection(), R["ejection"], 0.42)                                       # SHHK
    poser(out, douilles_sol(), R["douilles"], 0.24)                                   # au sol, plus loin
    for i, tc in enumerate(R["cartouches"]):                                          # les 6 balles, une par une
        # (2026-12-10 nuit, le user : « les petits bruits des balles qui rentrent un poil plus forts, + de satisfaction ») :
        # 0,50 -> 0,45 (avant 0,34 -> 0,24 : +3,4 à +5,5 dB) ; la fermeture (1,0) reste la crête, le reste ne bouge pas
        poser(out, cartouche(1001 + i), tc - CART_PRE, 0.50 - 0.01 * i)
    poser(out, rotation(0.40, 1304), 0.79, 0.025)                                     # le barillet tourne doucement
    poser(out, fermeture(), R["fermeture"], 1.0)                                      # CLAC
    t1, pas, nb = R["cliquets"]
    for k in range(nb):                                                               # un tour et demi : 9 tics réguliers
        poser(out, cliquet(401, 1.0 + 0.006 * ((k * 7) % 3 - 1)), t1 + k * pas, 0.2 * (1 + 0.06 * ((k * 5) % 3 - 1)))
    poser(out, rotation(t1 + nb * pas - 1.41, 1305), 1.41, 0.025)
    tp, ds, pic = R["retour"]
    poser(out, souffle_geste(ds, 300, 1100, 550, pic, g=1104), tp - pic * ds, 0.2)    # retour en joue (max à 1,65)
    return finir(out, queue=0.12)


# ---------------- INSPECTION (4,40 s + traîne)
INSP = {
    "leve": (0.05, 0.40, 0.35), "tics": (0.704, 0.796, 0.901, 1.026, 1.188, 1.580),
    "bascule": (1.87, 0.42, 0.35), "frotte": 1.90, "retour": (3.72, 0.36, 0.35), "paume": 4.25, "clic": 4.27,
}


def inspect():
    d = 4.65
    out = piste(d)
    I = INSP
    t0, ds, pic = I["leve"]
    poser(out, souffle_geste(ds, 280, 1000, 520, pic, g=1105), t0, 0.26)               # la main lève l'arme
    poser(out, rotation(0.95, 1306, True), 0.70, 0.03)                                 # le barillet tourne et ralentit
    # un cliquet = la même pièce sur les mêmes dents : le même tic, un peu plus grave à mesure que le barillet ralentit
    gains = (0.62, 0.54, 0.47, 0.41, 0.36, 0.31)                                       # le 1er plus fort, puis décroissants
    for k, (tc, gn) in enumerate(zip(I["tics"], gains)):
        poser(out, cliquet(421, 1.0 - 0.012 * k), tc, gn)
    t0, ds, pic = I["bascule"]
    poser(out, souffle_geste(ds, 300, 1150, 560, pic, g=1106), t0, 0.28)               # bascule (montrer le dessus)
    poser(out, frottement(0.14, 600, 900, 3800, g=1202), I["frotte"], 0.10)            # la paume glisse
    t0, ds, pic = I["retour"]
    poser(out, souffle_geste(ds, 320, 1200, 560, pic, g=1107), t0, 0.28)               # retour
    poser(out, paume(), I["paume"], 1.0)                                               # recalée dans la paume
    poser(out, index_clic(312), I["clic"], 0.45)                                       # petit clic métallique
    return finir(out, queue=0.12)


# ---------------- KILL (0,65 s) : « THOCK — tiiing … ting »
DOUILLE_KILL = ([1153, 1862, 2964, 4391, 5810],      # une douille de laiton, plus grave qu'en vrai : claire ET chaude
                [0.10, 0.21, 0.13, 0.075, 0.045],    # (pas de rapports entiers : métal, pas une note de synthé)
                [0.35, 1.00, 0.60, 0.38, 0.18])
KILL_T = {"thock": 0.000, "douille": 0.010, "rebonds": (0.135, 0.205)}


def kill():
    """Confirmation de kill des 5 skins de base : « THOCK — tiing … tk ». Un coup grave et mat (le poids de l'arme,
    épais : sinus qui glisse + bruit sourd + modes « bois » courts) fondu avec une douille de laiton qui sonne, claire
    et chaude (modes inharmoniques qui frémissent lentement), puis ses 2 petits rebonds au sol.
    Pas de synthé, pas de note électronique, rien du couteau (pas de souffle de lame, pas de mi aigu)."""
    graine(1401)
    d = 0.65
    out = piste(d)
    poser(out, etincelle(1200, 8000, 0.0006), 0, 0.35)
    poser(out, corps(195, 86, 0.045, 0.3), 0, 1.0)
    poser(out, mat(220, 1500, 0.010), 0, 0.75)
    bois = ([418, 697, 1163, 1710], [0.035, 0.024, 0.014, 0.009], [1.0, 0.8, 0.5, 0.3])
    poser(out, resonance(bois, 0.15, battement=0.0), 0.0005, 0.45)
    td = KILL_T["douille"]
    poser(out, resonance(DOUILLE_KILL, 0.6, battement=0.0025, excit=0.0004, jumeau=0.3), td, 0.5)
    poser(out, etincelle(2500, 8000, 0.0003), td, 0.25)
    for tr, gr in zip(KILL_T["rebonds"], (0.30, 0.15)):
        poser(out, resonance(DOUILLE_KILL, 0.4, 0.55, 0.2, battement=0.0025, excit=0.0003, jumeau=0.3), tr, gr)
        poser(out, etincelle(2500, 8000, 0.0003), tr, gr)
    return finir(out, satur=1.3, queue=0.08, piece=(0.6, 0.11, 0.16), g=1402)


# ---------------- SÉRIE DE KILLS 1 -> 5 (à partir du 6e kill, le jeu rejoue le 5 un peu plus aigu)
# Même famille que Basique_Kill (THOCK grave et mat + douille de laiton qui sonne + rebonds) ; chaque palier AJOUTE une
# pièce du même revolver :
#   1 : THOCK + douille + 2 rebonds (le kill de base, plus fort)
#   2 : + une 2e douille, plus claire (« THOCK-tiing ... ting »)
#   3 : + plus de corps + le chien qu'on réarme au pouce (« tch-tchk » : la couche de la sortie)
#   4 : + le barillet qu'on fait rouler (6 tics rapides) juste avant l'armement + 4 douilles en cascade
#   5 : le final : gros impact grave, barillet lancé qui ralentit puis se cale, pluie de 8 douilles, armement final
# Le laiton monte d'environ 5 % par palier (1,00 -> 1,215 : un peu plus de 3 demi-tons en tout) et s'éclaircit un peu.
# Même pièce (réverbération), même chaîne de mastering pour les 5 ; seul le volume visé change : RMS des 150 premières
# ms de -8,2 (palier 1, +3 dB sur Basique_Kill) à -7,0 dBFS (palier 5), crête -1 dBFS.
KS_HAUTEUR = {1: 1.00, 2: 1.05, 3: 1.10, 4: 1.155, 5: 1.215}
KS_POIDS = {1: 1.00, 2: 1.05, 3: 1.15, 4: 1.25, 5: 1.40}       # épaisseur et longueur du THOCK
KS_R150 = {1: -8.2, 2: -7.9, 3: -7.6, 4: -7.3, 5: -7.0}
KS_DUREE = {1: 0.65, 2: 0.80, 3: 1.00, 4: 1.20, 5: 1.60}
CLAIRE = 1.19                                                   # 2e douille : un peu plus petite, plus claire


def _ralenti(t0, n, dt0, acc):
    """n instants à partir de t0, l'écart grandit de acc à chaque fois (barillet qui ralentit)."""
    t, dt, out = t0, dt0, []
    for _ in range(n):
        out.append(round(t, 3))
        t += dt
        dt *= acc
    return tuple(out)


KS = {   # instants (s depuis le début du fichier) ; rebonds = (instant, hauteur relative, gain) ;
         # chutes (cascade, pluie) = (instant, hauteur relative, gain, nombre de rebonds)
    1: {"douille": 0.010, "rebonds": ((0.135, 1.0, 0.30), (0.205, 1.0, 0.15))},
    2: {"douille": 0.010, "douille2": 0.090,
        "rebonds": ((0.150, 1.0, 0.24), (0.215, CLAIRE, 0.28), (0.268, CLAIRE, 0.13))},
    3: {"douille": 0.010, "arme": 0.105, "douille2": 0.200,
        "rebonds": ((0.290, CLAIRE, 0.28), (0.345, CLAIRE, 0.14), (0.383, CLAIRE, 0.07))},
    4: {"douille": 0.010, "roule": _ralenti(0.060, 6, 0.030, 1.0), "arme": 0.240,
        "chutes": ((0.095, 1.12, 0.36, 2), (0.150, 0.95, 0.32, 1), (0.315, 1.25, 0.30, 2), (0.380, 1.04, 0.26, 2))},
    5: {"douille": 0.010, "roule": _ralenti(0.070, 12, 0.024, 1.12), "index": 0.650, "arme": 0.780,
        "chutes": ((0.090, 1.10, 0.38, 2), (0.135, 0.93, 0.34, 2), (0.200, 1.24, 0.32, 3), (0.255, 1.02, 0.30, 2),
                   (0.330, 1.33, 0.28, 2), (0.405, 0.97, 0.26, 3), (0.500, 1.18, 0.24, 2), (0.610, 1.28, 0.22, 1))},
}
KS_DRIVE = {}    # gain d'entrée du limiteur trouvé pour chaque palier (dB, pour le contrôle)


def modes_plafond(pieces, hauteur, fmax=7000.0):
    """Les modes d'une pièce, sans ceux qui dépasseraient fmax une fois transposés de hauteur (rien qui siffle)."""
    fs, decs, amps = pieces
    k = [i for i, f in enumerate(fs) if f * hauteur <= fmax]
    return [fs[i] for i in k], [decs[i] for i in k], [amps[i] for i in k]


def thock_kill(g, poids=1.0):
    """Le coup grave et mat du kill (recette de kill(), avec un corps un peu plus long : 70 ms au lieu de 45, c'est
    lui qui porte le volume) ; poids > 1 : plus épais, plus long, un peu plus grave."""
    graine(g)
    d = 0.40 + 0.30 * (poids - 1)
    out = piste(d)
    poser(out, etincelle(1200, 8000, 0.0006), 0, 0.35)
    poser(out, corps(195 / poids ** 0.35, 86 / poids ** 0.2, 0.070 * poids, d), 0, 1.0)
    poser(out, mat(220, 1500, 0.010 * poids), 0, 0.75)
    bois = ([418, 697, 1163, 1710], [0.035, 0.024, 0.014, 0.009], [1.0, 0.8, 0.5, 0.3])
    poser(out, resonance(bois, 0.15 * poids, poids, battement=0.0), 0.0005, 0.45)
    return norm(out)


def douille_kill(g, hauteur=1.0, d=0.6, eclat=0.0, longue=1.0):
    """La douille de laiton qui sonne (modes de DOUILLE_KILL transposés) + son petit « tic » d'attaque.
    eclat > 0 : aigus un peu plus présents ; longue > 1 : elle sonne plus longtemps."""
    graine(g)
    out = piste(d)
    poser(out, resonance(modes_plafond(DOUILLE_KILL, hauteur), d, longue, eclat, battement=0.0025, excit=0.0004,
                         jumeau=0.3, hauteur=hauteur), 0, 1.0)
    poser(out, etincelle(2500, 8000, 0.0003), 0, 0.5)
    return norm(out)


def rebond_kill(g, hauteur=1.0):
    """Un petit rebond de douille au sol : la même douille, plus brève, attaque plus marquée (comme dans kill())."""
    graine(g)
    d = 0.4
    out = piste(d)
    poser(out, resonance(modes_plafond(DOUILLE_KILL, hauteur), d, 0.55, 0.2, battement=0.0025, excit=0.0003,
                         jumeau=0.3, hauteur=hauteur), 0, 1.0)
    poser(out, etincelle(2500, 8000, 0.0003), 0, 1.0)
    return norm(out)


def roulement(g, instants, ralenti=0.0, gain_fin=1.0):
    """Le barillet qu'on fait rouler : un tic de cliquet à chaque instant (la même pièce sur les mêmes dents : le même
    tic ; ralenti > 0 : un peu plus grave à chaque tic, il ralentit) + le frottement acier contre acier dessous.
    Posé à instants[0]."""
    t0 = instants[0]
    out = piste(instants[-1] - t0 + 0.10)
    poser(out, rotation(instants[-1] - t0 + 0.02, g, ralenti > 0), 0, 0.10)
    n = len(instants)
    for k, t in enumerate(instants):
        poser(out, cliquet(g + 1, 1.0 - ralenti * k), t - t0, 1.0 + (gain_fin - 1.0) * k / max(n - 1, 1))
    return out


def douilles_kill(g, chutes, hauteur=1.0):
    """Des douilles qui tombent l'une après l'autre (cascade, pluie) : chacune sonne brièvement (plus courte que la
    douille principale : des « tink » distincts, pas un carillon), puis rebondit de plus en plus vite et faiblement.
    Instants absolus (posé à 0)."""
    graine(g)
    out = piste(max(c[0] for c in chutes) + 0.5)
    for t, hr, a, nb in chutes:
        h = hauteur * hr
        pieces = modes_plafond(DOUILLE_KILL, h)
        dt = 0.055
        for r in range(nb + 1):
            tin = piste(0.35)
            poser(tin, resonance(pieces, 0.35, 0.45 if r == 0 else 0.3, 0.2, battement=0.0025, excit=0.0003,
                                 jumeau=0.3, hauteur=h), 0, 1.0)
            poser(tin, etincelle(2500, 8000, 0.0003), 0, 0.8)
            poser(out, tin, t, a)
            t += dt
            dt *= 0.6
            a *= 0.4
    return out


def impact_final(g):
    """Le gros impact grave du 5e kill, sous le THOCK : coup sourd plus long et plus grave + « chunk » épais. Il gonfle
    en 8 ms (le THOCK donne l'attaque) : sa masse arrive juste après la crête au lieu de s'y empiler."""
    graine(g)
    d = 0.6
    out = piste(d)
    poser(out, corps(150, 72, 0.11, d), 0, 1.0)
    poser(out, mat(140, 1100, 0.025, 0.15, 0.004), 0, 0.5)
    k = int(0.008 * SR)
    out[:k] *= np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    return norm(out)


def limiteur(x, plafond=1.0, avance=0.0015, relache=0.040):
    """Limiteur à anticipation : le gain baisse en douceur JUSTE AVANT chaque crête (1,5 ms) puis remonte lentement
    (40 ms). Le corps du son se rapproche de sa crête sans écrêter (pas de craquement, contrairement à une saturation
    poussée)."""
    L = max(int(avance * SR), 1)
    a = np.concatenate([np.abs(x), np.zeros(L)])
    pk = np.lib.stride_tricks.sliding_window_view(a, L + 1).max(axis=1)[:len(x)]
    cible = np.minimum(1.0, plafond / (pk + 1e-12))
    k = np.exp(-1.0 / (relache * SR))
    g = np.empty(len(x))
    cur = 1.0
    for i, v in enumerate(cible.tolist()):          # chute immédiate (déjà anticipée), remontée exponentielle
        cur = v if v < cur else v + (cur - v) * k
        g[i] = cur
    g = np.convolve(np.concatenate([np.full(L, g[0]), g, np.full(L, g[-1])]), np.ones(L) / L, mode="same")
    return x * g[L:L + len(x)]


def master_kill(out, r150, n, queue=0.08, satur=1.5):
    """Mastering commun de la série : même pièce que Basique_Kill (réverbération 0,6 s, graine 1402), puis limiteur
    et le mastering des pistes (master) ; le gain d'entrée du limiteur est cherché pour atteindre le RMS visé des
    150 premières ms (crête -1 dBFS)."""
    graine(1402)
    out = reverb(out, 0.6, 0.11, 0.16, 300, 7000)
    x = norm(adoucir(out - np.mean(out)))
    n150 = int(0.15 * SR)

    def essai(gdb):
        y = master(limiteur(x * 10 ** (gdb / 20)), -1.0, satur, queue)
        return y, 20 * np.log10(np.sqrt(np.mean(y[:n150] ** 2)) + 1e-12)

    # balayage par pas de 0,5 dB (au-delà d'un gros écrasement le RMS ne monte plus), puis affinage entre deux pas
    lo, hi = None, 0.0
    while hi <= 8.0 and essai(hi)[1] < r150:
        lo, hi = hi, hi + 0.5
    if hi > 8.0:
        hi = 8.0                                     # cible hors d'atteinte sans écraser : on s'arrête à 8 dB
    elif lo is not None:
        for _ in range(10):
            mi = 0.5 * (lo + hi)
            if essai(mi)[1] < r150:
                lo = mi
            else:
                hi = mi
    KS_DRIVE[n] = hi
    return essai(hi)[0]


def kill_serie(n):
    """Kill n (1 à 5) de la série. Graines fixes : chaque élément a la sienne (reproductible)."""
    K, h, d = KS[n], KS_HAUTEUR[n], KS_DUREE[n]
    eclat = 0.06 * (n - 1)
    out = piste(d)
    poser(out, thock_kill(1411, KS_POIDS[n]), 0, 1.0)                                        # THOCK
    if n == 5:                                                                               # le final : plus gros
        poser(out, impact_final(1412), 0, 0.75)
    poser(out, douille_kill(1421, h, 0.8 + 0.1 * (n - 1), eclat, 1.2 * (1.0 + 0.08 * (n - 1))), K["douille"], 0.65)
    if "douille2" in K:                                                                      # 2e douille, plus claire
        poser(out, douille_kill(1422, h * CLAIRE, 0.5, eclat + 0.1), K["douille2"], 0.42)
    for i, (t, hr, a) in enumerate(K.get("rebonds", ())):
        poser(out, rebond_kill(1431 + i, h * hr), t, a)
    if "roule" in K:                                                                         # barillet qui roule
        if n == 5:
            poser(out, roulement(1441, K["roule"], 0.012, 0.45), K["roule"][0], 0.26)
        else:
            poser(out, roulement(1441, K["roule"], 0.0, 0.85), K["roule"][0], 0.24)
    if "index" in K:                                                                         # il se cale : « tk »
        poser(out, index_clic(1451), K["index"], 0.34)
    if "chutes" in K:                                                                        # douilles qui tombent
        poser(out, douilles_kill(1461 + n, K["chutes"], h), 0, 1.0)
    if "arme" in K:                                                                          # le chien réarmé
        poser(out, chien_arme(), K["arme"], 0.45 if n < 5 else 0.6)
    return master_kill(out, KS_R150[n], n)


# ---------------- couches seules (crête -3 dBFS, sans réverbération : le pilote les place lui-même)
def couche(f, queue=0.02):
    return lambda: master(f(), -3.0, 0.7, queue)


SONS = {
    "Basique_Tir_Meca": tir_meca,
    "Basique_Vide": vide,
    "Basique_Sortie": sortie,
    "Basique_Recharge": recharge,
    "Basique_Inspect": inspect,
    "Basique_Kill": kill,
    "Basique_Kill_1": lambda: kill_serie(1),
    "Basique_Kill_2": lambda: kill_serie(2),
    "Basique_Kill_3": lambda: kill_serie(3),
    "Basique_Kill_4": lambda: kill_serie(4),
    "Basique_Kill_5": lambda: kill_serie(5),
    "Couche_ChienArme": couche(chien_arme),
    "Couche_ChienAbattu": couche(chien_abattu),
    "Couche_Index": couche(index_clic, 0.01),
    "Couche_Ouverture": couche(ouverture),
    "Couche_Fermeture": couche(fermeture, 0.04),
    "Couche_Ejection": couche(ejection),
    "Couche_DouillesSol": couche(douilles_sol, 0.06),
    "Couche_Cartouche": couche(cartouche),
    "Couche_Cliquet": couche(cliquet, 0.01),
    "Couche_Paume": couche(paume),
    "Couche_Souffle": couche(souffle_geste, 0.0),
}


# ============================================================ mesure des transitoires (pour SONS.md)
def enveloppe(x, coupure):
    """Enveloppe d'amplitude (signal analytique) ; coupure (Hz) : on ne regarde que les aigus (coups métalliques)."""
    y = bande(x, coupure, SR / 2, 0.5) if coupure else x
    n = len(y)
    N = 1 << int(np.ceil(np.log2(n)))
    h = np.zeros(N)
    h[0] = 1
    h[1:N // 2] = 2
    h[N // 2] = 1
    e = np.abs(np.fft.ifft(np.fft.fft(y, N) * h)[:n])
    k = 9
    return np.convolve(e, np.ones(k) / k, mode="same")


def attaque(x, e, t, avant=0.012, apres=0.020, premiere=True):
    """Instant d'attaque mesuré près de t : la PREMIÈRE forte montée de l'enveloppe (>= 50 % de la plus forte de la
    fenêtre) par rapport aux 3 ms qui précèdent, puis on remonte jusqu'au passage à 30 % de cette montée.
    premiere=False : la PLUS FORTE montée de la fenêtre (mélanges denses, où ce qui sonne déjà « frémit » autant
    qu'un petit clic monte : séries de kills). Renvoie (instant s, crête locale dBFS)."""
    L = int(0.003 * SR)
    i0 = max(int((t - avant) * SR), L)
    i1 = min(int((t + apres) * SR), len(e) - 1)
    mins = np.lib.stride_tricks.sliding_window_view(e, L).min(axis=1)
    ks = np.arange(i0, i1)
    monte = e[ks] - mins[ks - L]
    j = int(np.argmax(monte >= 0.5 * monte.max())) if premiere else int(np.argmax(monte))
    while j + 1 < len(ks) and monte[j + 1] > monte[j]:      # sommet de cette montée
        j += 1
    kp = int(ks[j])
    base = mins[kp - L]
    seuil = base + 0.3 * (e[kp] - base)
    k = kp
    while k > kp - L and e[k - 1] > seuil:
        k -= 1
    crete = 20 * np.log10(np.max(np.abs(x[k:k + int(0.015 * SR)])) + 1e-9)
    return k / SR, crete


# événements de chaque fichier : (libellé, instant prévu (s), coupure de l'enveloppe Hz (None = toute la bande))
# ou ("~", libellé, texte) pour un souffle (pas d'attaque : on donne début et maximum prévus)
def _souffle(lib, t0, d, pic):
    return ("~", lib, "%.2f -> %.2f s, maximum vers %.2f s" % (t0, t0 + d, t0 + pic * d))


def evenements():
    E = {}
    E["Basique_Tir_Meca"] = [("chien abattu (poser la détonation ici)", 0.000, 1500),
                             ("index du barillet", TIR["index"], 2500),
                             ("~", "rotation du barillet (très faible)", "0.015 -> 0.135 s")]
    E["Basique_Vide"] = [("chien sur chambre vide", 0.000, 1500), ("index du barillet", 0.075, 2500)]
    t0, ds, pic = SORTIE_T["souffle"]
    E["Basique_Sortie"] = [("~", "frottement cuir/tissu", "0.00 -> 0.22 s"), _souffle("souffle (demi-tour)", t0, ds, pic),
                           ("paume (choc sourd)", SORTIE_T["paume"], None, 0.012, 0.004),
                           ("armement clic 1", SORTIE_T["arme"], 2000, 0.012, 0.015),
                           ("armement clic 2 (le plus fort)", SORTIE_T["arme"] + 0.025, 1500, 0.008, 0.015)]
    R = RECH
    ev = [_souffle("coup de poignet", *R["poignet"]),
          ("déverrouillage", R["deverrou"], 1500), ("barillet ouvert (butée)", R["ouverture"], 1500),
          ("éjection (début du shhk)", R["ejection"], 1500),
          ("1er tintement de douille au sol", R["douilles"], 3000)]
    ev += [("cartouche %d (choc, glissement 30 ms avant)" % (i + 1), tc, None, 0.006, 0.012)
           for i, tc in enumerate(R["cartouches"])]
    ev += [("FERMETURE (le plus fort)", R["fermeture"], 1500)]
    t1, pas, nb = R["cliquets"]
    ev += [("cliquet %d" % (k + 1), t1 + k * pas, 3000, 0.002 if k == 0 else 0.012, 0.020) for k in range(nb)]
    tp, ds, pic = R["retour"]
    ev += [_souffle("retour en joue", tp - pic * ds, ds, pic)]
    E["Basique_Recharge"] = ev
    I = INSP
    ev = [_souffle("la main lève l'arme", *I["leve"])]
    ev += [("tic %d" % (k + 1), tc, 3000) for k, tc in enumerate(I["tics"])]
    ev += [_souffle("bascule (+ frottement de paume à 1.90)", *I["bascule"]), _souffle("retour", *I["retour"]),
           ("paume (choc sourd)", I["paume"], None, 0.012, 0.010), ("petit clic métallique", I["clic"], 2000, 0.008, 0.015)]
    E["Basique_Inspect"] = ev
    E["Basique_Kill"] = [("thock (grave, mat)", 0.000, None, 0.012, 0.004),
                         ("douille (laiton)", KILL_T["douille"], 3000, 0.006, 0.010),
                         ("rebond 1", KILL_T["rebonds"][0], 3000, 0.006, 0.012),
                         ("rebond 2", KILL_T["rebonds"][1], 3000, 0.004, 0.010)]
    for n in range(1, 6):
        K = KS[n]
        ev = [("thock (grave, mat)" + (" + gros impact grave" if n == 5 else ""), 0.000, None, 0.012, 0.004),
              ("douille (laiton)", K["douille"], 3000, 0.006, 0.010)]
        # la suite tombe dans un mélange dense (le laiton sonne encore fort) : plus forte montée de la fenêtre, et
        # douilles/rebonds écoutés au-dessus de 4,5 kHz (leur « tic » d'attaque, pas les modes du laiton)
        if "douille2" in K:
            ev.append(("2e douille (plus claire)", K["douille2"], 4500, 0.006, 0.010, False))
        if "roule" in K:
            r = K["roule"]
            ev.append(("~", "barillet qui roule : %d tics" % len(r), ", ".join(fr(t) for t in r)
                       + (" (de plus en plus espacés : il ralentit)" if n == 5 else "")))
            ev.append(("1er tic du barillet", r[0], 3000, 0.006, 0.010, False))
        if "index" in K:
            ev.append(("le barillet se cale (« tk »)", K["index"], 2500, 0.006, 0.010, False))
        if "arme" in K:
            ev += [("chien réarmé, clic 1", K["arme"], 2000, 0.006, 0.010, False),
                   ("chien réarmé, clic 2 (le plus fort)", K["arme"] + 0.025, 1500, 0.006, 0.010, False)]
        for i, (t, hr, a) in enumerate(K.get("rebonds", ())):
            ev.append(("rebond %d" % (i + 1), t, 4500, 0.006, 0.010, False))
        if "chutes" in K:
            ev.append(("~", "%d douilles qui tombent (1er impact de chacune ; puis 1 à 3 rebonds)" % len(K["chutes"]),
                       ", ".join(fr(c[0]) for c in K["chutes"])))
        E["Basique_Kill_%d" % n] = ev
    E["Couche_ChienArme"] = [("clic 1", 0.000, 2000, 0.012, 0.015), ("clic 2 (le plus fort)", 0.025, 1500, 0.008, 0.015)]
    E["Couche_ChienAbattu"] = [("chien abattu", 0.000, 1500)]
    E["Couche_Index"] = [("index", 0.000, 2500)]
    E["Couche_Ouverture"] = [("butée", 0.000, 1500), ("~", "petit rebond (discret, dans la queue)", "0.018 s")]
    E["Couche_Fermeture"] = [("CLAC", 0.000, 1500)]
    E["Couche_Ejection"] = [("début du shhk", 0.000, 1500), ("fin de course", 0.085, 2000)]
    E["Couche_DouillesSol"] = [("1er tintement", 0.000, 3000)]
    E["Couche_Cartouche"] = [("~", "glissement", "0.000 -> 0.030 s"), ("choc mat", CART_PRE, None, 0.006, 0.012)]
    E["Couche_Cliquet"] = [("tic", 0.000, 3000)]
    E["Couche_Paume"] = [("choc sourd", 0.000, None, 0.012, 0.004), ("cliquetis", 0.006, 3000, 0.006, 0.008),
                         ("petit clic", 0.020, 3000, 0.006, 0.012)]
    E["Couche_Souffle"] = [_souffle("souffle", 0.0, 0.35, 0.4)]
    return E


DESCRIPTIONS = {
    "Basique_Tir_Meca": "Couche mécanique SOUS la détonation : chien qui s'abat (clac sec + queue de carcasse ~0,15 s), "
                        "frottement du barillet, index à 0,075. Aucune détonation.",
    "Basique_Vide": "Tir à vide : clic sec et creux du chien sur une chambre vide + petit tic d'indexation.",
    "Basique_Sortie": "Sortie : frottement cuir/tissu + souffle du demi-tour, l'arme se cale dans la paume, "
                      "armement « tch-tchk ».",
    "Basique_Recharge": "Recharge complète (2,00 s + traîne) : poignet, déverrouillage, ouverture, éjection, douilles "
                        "au sol, 6 cartouches une par une (une par chambre, toutes les 0,10 s de 0,80 à 1,30 : chaque "
                        "instant = la balle qui se cale au fond), CLAC de fermeture, 9 tics de cliquet, retour en joue.",
    "Basique_Inspect": "Inspection (4,40 s + traîne) : souffles des gestes, 6 tics du barillet qui ralentit, "
                       "frottement de paume, recalage dans la paume + petit clic.",
    "Basique_Kill": "Kill des 5 skins de base : « THOCK » grave et mat + douille de laiton claire et chaude "
                    "(frémissement lent) + 2 petits rebonds. (Ancien son unique, gardé ; la série est Basique_Kill_1..5.)",
    "Basique_Kill_1": "Série de kills, 1er : « THOCK — tiing … tk tk » : le coup grave et mat + la douille de laiton "
                      "+ 2 rebonds (Basique_Kill, plus fort et un peu plus plein).",
    "Basique_Kill_2": "Série, 2e : + une 2e douille, plus petite et plus claire (« THOCK-tiing … ting »), 3 rebonds ; "
                      "laiton 5 % plus haut.",
    "Basique_Kill_3": "Série, 3e : THOCK plus épais + le chien qu'on réarme au pouce (« tch-tchk ») + la 2e douille "
                      "et ses rebonds ; laiton 10 % plus haut.",
    "Basique_Kill_4": "Série, 4e : THOCK plus lourd + le barillet qu'on fait rouler (6 tics rapides) qui finit sur "
                      "l'armement + 4 douilles en cascade ; laiton 15 % plus haut.",
    "Basique_Kill_5": "Série, 5e = le final (le 6e et plus le rejouent un peu plus aigu) : gros impact grave sous le "
                      "THOCK, barillet lancé qui ralentit (12 tics) puis se cale (« tk »), pluie de 8 douilles, "
                      "armement final ; laiton 21 % plus haut.",
    "Couche_ChienArme": "Armement du chien : 2 clics à 25 ms, le 2e plus fort (le chien se bloque).",
    "Couche_ChienAbattu": "Chien qui s'abat (tir) : clac sec + carcasse qui sonne ~0,15 s + petite masse grave.",
    "Couche_Index": "Indexation du barillet : « tk » net. À PlaybackSpeed 0,85 = le déverrouillage de la recharge.",
    "Couche_Ouverture": "Barillet qui bute en position ouverte : clac métallique moyen + petit rebond.",
    "Couche_Fermeture": "Fermeture du barillet : CLAC métallique franc (le coup le plus fort de la recharge).",
    "Couche_Ejection": "Éjection : « shhk » des 6 douilles qui glissent hors des chambres + choc de fin de course.",
    "Couche_DouillesSol": "6 douilles de laiton qui tombent et tintent au sol, lointaines (rebonds irréguliers).",
    "Couche_Cartouche": "Une cartouche qui entre : glissement de 30 ms puis choc mat à 0,030 (poser 30 ms avant l'instant).",
    "Couche_Cliquet": "Un tic de cliquet du barillet qui tourne (petit, sec).",
    "Couche_Paume": "L'arme se cale dans la paume : choc sourd doux + cliquetis à 6 ms + petit clic à 20 ms.",
    "Couche_Souffle": "Souffle de geste (l'arme bouge dans l'air) : 0,35 s, maximum vers 0,14 s.",
}


def lire_wav(chemin):
    with wave.open(chemin, "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32767


def fr(v, nd=3):
    return ("%." + str(nd) + "f") % v


def diagnostic(x):
    """Pour l'auto-contrôle : part d'énergie au-dessus de 8 kHz et centre de gravité du spectre."""
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return 100 * X[f > 8000].sum() / (X.sum() + 1e-12), (f * X).sum() / (X.sum() + 1e-12)


def ecrire_sons_md():
    E = evenements()
    L = ["# Sons « revolver classique » des 5 skins de base (synthèse : audio/basique_sons.py)", "",
         "Mono 44,1 kHz 16 bits. Pistes complètes normalisées à -1 dBFS de crête, couches à -3 dBFS.",
         "Instants en secondes depuis le début du fichier (= début de l'action en jeu pour les pistes complètes),",
         "MESURÉS dans le .wav (attaque = passage à 30 % de la montée de l'enveloppe ; « crête locale » = crête des",
         "15 ms qui suivent). Les souffles n'ont pas d'attaque : on donne leur début et leur maximum prévus.", "",
         "## Pour caler et équilibrer",
         "- **Tir** : lancer la détonation licenciée ET Basique_Tir_Meca au même instant (attaque du chien à 0,000).",
         "  Tir_Meca ~7 dB sous la détonation (Volume ≈ 0,45 x celui de la détonation) : on entend la queue de carcasse",
         "  et l'index à 0,075 dans la traîne du coup, sans que ça claque par-dessus.",
         "- Toutes les pistes complètes ont la même crête (-1 dBFS) mais pas le même « poids » : points de départ",
         "  Vide 0,5 ; Sortie 0,5 ; Recharge 0,6 (crête = le CLAC) ; Inspect 0,45 (crête = la paume, tics de -6 à -11 dBFS) ;",
         "  Kill (ancien son unique) : RMS(150 ms) -11,3 dBFS contre -9,8 pour kill_couteau (joué à Volume 1,2).",
         "- **Série de kills Basique_Kill_1..5** (1er ... 5e kill de la série ; 6e et plus = le 5 rejoué un peu plus aigu) :",
         "  RMS(150 ms) -8,2 / -7,9 / -7,6 / -7,3 / -7,0 dBFS (le 1er : +3 dB sur l'ancien kill), crête -1 dBFS. La montée",
         "  est DANS les fichiers -> même Volume pour les 5 (1,2 comme l'ancien kill). Même pièce, même mastering",
         "  (limiteur à anticipation + saturation douce 1,5) ; laiton transposé de 1,00 / 1,05 / 1,10 / 1,155 / 1,215.",
         "- Pistes calées sur des animations de 0,55 s (sortie), 2,00 s (recharge), 4,40 s (inspection) : si une",
         "  animation est accélérée, régler PlaybackSpeed dans le même rapport (ou rebâtir avec les couches).",
         "- Un PlaybackSpeed au hasard entre 0,97 et 1,03 sur Tir_Meca / Vide évite l'effet « copier-coller » (±2 ms sur l'index).",
         "- **Rebâtir une piste avec les couches** (gains utilisés AVANT mastering, en dB par rapport au coup le plus fort) :",
         "  Recharge : Fermeture 0 ; Ouverture -6,9 ; Ejection -7,5 ; Cartouche -6,0 / -6,2 / -6,4 / -6,6 / -6,7 / -6,9 (12-10 nuit, avant -9,4 ... -12,4)",
         "  (6 balles, chocs à 0,80 / 0,90 / 1,00 / 1,10 / 1,20 / 1,30 ; poser chaque fichier 30 ms AVANT l'instant : son",
         "  choc est à 0,030) ; déverrouillage = Index à PlaybackSpeed 0,85, -11,1 ;",
         "  DouillesSol -12,4 (1er tintement à 0,000 -> poser à 0,55) ; Cliquet -14 (x9, tous les 42,5 ms dès 1,420) ;",
         "  Souffle -13 / -14. Inspect : Paume 0 ; tics (Cliquet) -4,2 puis -5,3 / -6,6 / -7,7 / -8,9 / -10,2 ; clic (Index)",
         "  -6,9 ; Souffle ≈ -11,5. Sortie : ChienArme 0 (posé à 0,385 : clics à 0,385 et 0,410) ; Paume -6 ; Souffle -10,5.",
         "  Tir_Meca : ChienAbattu 0 ; Index -6,9 à 0,075. Le mastering des pistes (saturation douce) resserre ces écarts",
         "  d'environ 1/4 ; les couches n'ont pas de réverbération (les pistes ont une petite pièce, mix 0,10).", ""]
    ecarts = []
    for nom in SONS:
        chemin = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(chemin):
            continue
        x = lire_wav(chemin)
        c, r, r150 = ws.stats(x)
        P = int(0.010 * SR)                       # 10 ms de silence devant : une attaque à 0,000 a un « avant »
        xp = np.concatenate([np.zeros(P), x])
        L.append("## %s.wav" % nom)
        L.append("- durée %s s ; crête %.1f dBFS ; RMS %.1f dBFS (RMS des 150 premières ms %.1f dBFS)"
                 % (fr(len(x) / SR, 2), c, r, r150))
        L.append("- " + DESCRIPTIONS[nom])
        envs = {}
        for ev in E[nom]:
            if ev[0] == "~":
                L.append("  - %s : %s" % (ev[1], ev[2]))
                continue
            lib, t, coup = ev[:3]
            fenetre = ev[3:] or (0.012, 0.020)
            if coup not in envs:
                envs[coup] = enveloppe(xp, coup)
            tm, cr = attaque(xp, envs[coup], t + P / SR, *fenetre)
            tm = max(tm - P / SR, 0.0)
            ecarts.append((nom, lib, t, tm))
            L.append("  - %s : **%s** (prévu %s) — crête locale %.1f dBFS" % (lib, fr(tm), fr(t), cr))
        if nom == "Couche_DouillesSol" and DOUILLES_T:
            L.append("  - tous les tintements (s) : " + ", ".join(fr(v) for v in DOUILLES_T))
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        x = SONS[nom]()
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        hf, centre = diagnostic(x)
        print("%-20s %.2f s  crête %.1f dBFS  RMS %.1f dBFS  RMS(150 ms) %.1f dBFS  >8 kHz %.2f %%  centre %4.0f Hz"
              % (nom, len(x) / SR, c, r, r150, hf, centre)
              + ("  limiteur %.1f dB" % KS_DRIVE[int(nom[-1])] if nom.startswith("Basique_Kill_") else ""))
    if "Couche_DouillesSol" not in noms and "Basique_Recharge" not in noms:
        douilles_sol()          # remplit DOUILLES_T pour SONS.md (même graine : mêmes instants)
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (prévu %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
