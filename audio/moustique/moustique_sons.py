# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « MOSQUITO » (LEGENDARY) : ses 15 sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste, aucune mélodie connue.
Outils importés tels quels (jamais modifiés) : audio/basique_sons.py (bs), audio/watergun_sons.py (ws) et les mesures de
audio/dawnlotus/dawnlotus_sons.py (dl).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/moustique/moustique_sons.py [noms...]
        [--couches] part d'énergie de chaque couche   [--sans-md] ne réécrit pas SONS.md (plusieurs générations en parallèle)
        [--md] réécrit seulement SONS.md              [--verif] contrôles : moustique agaçant, battements, notes, comparaisons

Sortie (ici) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme log, traits clairs = moments du contrat)
+ SONS.md (durée, instants MESURÉS dans le .wav, crête, RMS, référence de niveau).

Direction : docs/moustique/DIRECTION_ARTISTIQUE.md §6-8 ; moments : docs/moustique/CONTRAT_SONS.md §3 (tables en MAJUSCULES : les
changer avec les animations). Gamme : si bémol phrygien (si b, do b, ré b, mi b, fa, sol b, la b).

Les timbres, chacun un petit modèle physique :
  - AILES : souffle feutré (200-900 Hz) dont chaque coup d'aile est une bouffée (montée vive, chute douce ; l'aile remonte plus faible).
    Elles battent à si b1 (58,3 Hz) ou fa2 (87,3 Hz) : le froissement lui-même chante la quinte, sans aucune note tenue. Chaque
    battement dure moins de 0,5 s (le code refuse plus long) ;
  - DÉPLOIEMENT : grand souffle soyeux dont la bande glisse, plis d'éventail très doux, la membrane se tend au bout ;
  - AMPOULE : verre fin PLEIN, donc court et mat (modes d'un petit tube, 20-60 ms). Les 6 ampoules du barillet ont chacune leur note ;
  - SÉRUM : une colonne qui monte dans un tube fin : résonance qui glisse vers le haut (f, 3f, 5f), souffle, et des parois de verre
    accordées qui s'allument au passage. Aucune bulle, aucun glouglou ;
  - CŒUR : double coup sourd (58 -> 46 Hz) + chair, avec un peu d'octave pour les petits haut-parleurs ;
  - DARD : pointe d'acier (coup de fouet de 5 ms), coque laquée qui encaisse, grave court qui tombe sur si b1 ;
  - AIGUILLE : lame fine qui glisse ; HORLOGERIE : crans, chien, loquet : acier noir et rubis, 3-10 ms ;
  - INSECTES : passages individuels (0,12-0,4 s) qui approchent et s'éloignent (la bande et le battement baissent en passant) ;
  - PATTES : petits grains secs de chitine.
Rien au-dessus de ~9 kHz. Une graine par élément (reproductible à l'octet près).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans les __pycache__ des autres dossiers
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("dawnlotus_sons", os.path.join(AUDIO, "dawnlotus", "dawnlotus_sons.py"))
dl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dl)
bs, ws = dl.bs, dl.ws

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, corps, resonance = bs.etincelle, bs.mat, bs.corps, bs.resonance
graine, R, N, db, lisse, rms1, profil, bouts = dl.graine, dl.R, dl.N, dl.db, dl.lisse, dl.rms1, dl.profil, dl.bouts
modes_ir, Mix, env_bande, decalage, impulsions = dl.modes_ir, dl.Mix, dl.env_bande, dl.decalage, dl.impulsions
sonie, niveau, richesse, diagnostic = dl.sonie, dl.niveau, dl.richesse, dl.diagnostic
SORTIE = ICI


# ============================================================ outils
_DEMI = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(nom):
    """'Bb4' -> 466,2 Hz ; 'Cb5' -> 493,9 Hz (la 440)."""
    return 440.0 * 2 ** ((_DEMI[nom[0]] - nom[1:].count("b") + 12 * (int(nom[-1]) - 4)) / 12)


CLIC, BAS, SOIE = (1500, None), (30, 260), (250, 3000)          # bandes de mesure
SIB, FA = hz("Bb1"), hz("F2")            # 58,27 et 87,31 : les deux battements d'ailes
AMPOULES = ("Db6", "Eb6", "F6", "Gb6", "Ab6", "Bb6")     # la note de chaque ampoule du barillet


def lent(d, hi, lo=0.0):
    """Fluctuation au hasard (bruit gardé entre lo et hi Hz), écart-type 1 ; tirée sur au moins 1 s : juste même pour un son bref."""
    n = N(d)
    m = bande(bruit(max(d, 1.0)), lo, hi, 0.35)
    m = m / (np.std(m) + 1e-12)
    return m[:n]


def fin_douce(x, d):
    return norm(x * bouts(len(x), 0.0002, min(0.03, d * 0.3)))


def pile(out, src, t, gain, bande_=None):
    """Pose un coup ROND (cœur, souffle) à t : son vrai début est à 0, son corps ne se lit que ~10 ms après ; on l'avance de 45 % de ce
    retard, pour que les deux lectures (à l'aveugle, dans sa bande) encadrent l'instant."""
    out(src, t + 0.45 * decalage(src, bande_), gain)


# ============================================================ LES AILES
def _bouffee(fr, a=0.12):
    """Un coup d'aile (fr : place dans le cycle, 0..1) : montée vive, chute douce."""
    return fr / a * np.exp(1 - fr / a)


def coups(ph, second=0.32, irreg=0.16):
    """Train de bouffées : l'aile s'abat, puis remonte (plus faible) ; chaque coup a sa force."""
    k = np.floor(ph).astype(int)
    k2 = np.floor(ph + 0.47).astype(int)
    f1 = np.exp(irreg * R().standard_normal(k[-1] + 3))
    f2 = np.exp(irreg * R().standard_normal(k2[-1] + 3))
    return f1[k] * _bouffee(ph - k) + second * f2[k2] * _bouffee(ph + 0.47 - k2)


def ailes(g, d, f_a=SIB, f_b=None, c_a=430.0, c_b=None, pic=0.32, raideur=3.2, largeur=0.85, soie=0.26, ronron=0.40, creux=0.90,
          second=0.32, prof=None):
    """UN battement d'ailes (moins de 0,5 s) : cadence f_a -> f_b (Hz), couleur du souffle c_a -> c_b (Hz). ronron : la pression de
    l'air à la cadence du battement (3 premiers harmoniques, sous 260 Hz) ; soie : frôlement clair."""
    assert d < 0.5, "un battement d'ailes dure moins de 0,5 s"
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    f_b, c_b = f_b or f_a, c_b or c_a
    fb = f_a * (f_b / f_a) ** u * np.exp(0.014 * lent(d, 9.0))
    ph = np.cumsum(fb) / SR + 0.02
    m = coups(ph, second)
    m = (1 - creux) + creux * m / (np.sqrt(np.mean(m ** 2)) + 1e-9)

    def c(tt):
        return c_a * (c_b / c_a) ** min(max(tt / d, 0.0), 1.0)
    k = 2 ** largeur
    x = rms1(filtre_mobile(bruit(d), lambda tt: c(tt) / k, lambda tt: c(tt) * k, 0.30)) * m
    x += soie * rms1(filtre_mobile(bruit(d), lambda tt: 3.0 * c(tt), lambda tt: min(9.0 * c(tt), 5200.0), 0.35)) * m ** 1.3
    r = sum(a * np.sin(2 * np.pi * h * ph + p) for h, a, p in ((1, 1.0, 0.0), (2, 0.55, 0.7), (3, 0.24, 1.3)))
    x = np.tanh(0.55 * (x + ronron * rms1(r)))                                                  # feutré : aucune pointe
    p = forme_cloche(n, pic, raideur) if prof is None else np.asarray(prof, float)[:n]
    return norm(x * p * bouts(n, 0.003, 0.02))


def frisson(g, d=0.22, f_a=SIB * 1.12, f_b=FA, **k):
    """Un frisson d'ailes : départ net, la cadence s'accélère puis s'éteint."""
    n = N(d)
    t = np.arange(n) / SR
    p = (1 - np.exp(-t / 0.006)) * np.clip((d - t) / (0.75 * d), 0, 1) ** 1.3 * (1 + 0.5 * np.exp(-((t - 0.3 * d) / (0.2 * d)) ** 2))
    k.setdefault("c_a", 520.0)
    k.setdefault("c_b", 380.0)
    return ailes(g, d, f_a, f_b, prof=p, **k)


def deploiement(g, d, ouvre=True, f_a=330.0, f_b=1250.0, pic=0.55, plis=6, soie=0.32, raideur=2.6, vif=0.35):
    """Les ailes se déploient (la bande monte) ou se recouchent (elle descend) : UN grand souffle soyeux, fait de quelques plis très
    doux comme un éventail de soie ; air grave dessous."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    fa, fz = (f_a, f_b) if ouvre else (f_b, f_a)

    def c(tt):
        v = min(max(tt / d, 0.0), 1.0)
        return fa * (fz / fa) ** (v * v * (3 - 2 * v))
    x = rms1(filtre_mobile(bruit(d), lambda tt: c(tt) / 1.9, lambda tt: c(tt) * 1.7, 0.32))
    y = rms1(filtre_mobile(bruit(d), lambda tt: 2.2 * c(tt), lambda tt: min(5.5 * c(tt), 6000.0), 0.32))
    z = rms1(bande(bruit(d), 90, 320, 0.35))
    ph = plis * (u ** 0.8 if ouvre else u ** 1.25) + 0.05
    m = 1 - vif + vif * 1.6 * coups(ph, 0.0, 0.25)
    x = (x + soie * y * m ** 1.6 + 0.40 * z) * m * np.exp(0.10 * lent(d, 16.0, 3.0))
    return norm(np.tanh(0.7 * x) * forme_cloche(n, pic, raideur) * bouts(n, 0.003, 0.02))


def voile(g, f=SIB * 2, d=0.16, force=1.0):
    """La membrane se tend au bout de sa course : « foup » rond, la hauteur remonte à peine (une voile, pas un tambour)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    ft = f * (1.22 - 0.30 * np.exp(-t / 0.018))
    s = np.sin(2 * np.pi * np.cumsum(ft) / SR) * np.exp(-t / 0.032) * (1 - np.exp(-t / 0.0012))
    x = 0.8 * norm(s) + 0.8 * norm(bande(bruit(d), 170, 1100, 0.35) * env(n, 0.0008, 0.016))
    x += 0.30 * norm(bande(bruit(d), 1200, 4200, 0.35) * env(n, 0.0004, 0.010))
    return fin_douce(x, d) * force


def accord_ailes(g, d, notes=("Bb2", "F3", "Bb3", "F4", "Bb4", "F5"), poids=(0.8, 0.9, 1.0, 0.8, 0.6, 0.35), cadence=SIB, pic=0.25, raideur=2.6, tau=0.030):
    """Les ailes CHANTENT la quinte : le même souffle battu passe dans des nervures accordées sur si b et fa (tous multiples du
    battement). C'est encore du souffle, pas un orgue ; moins de 0,5 s, comme tout battement."""
    assert d < 0.5
    graine(g)
    n = N(d)
    ph = np.cumsum(cadence * np.exp(0.006 * lent(d, 6.0))) / SR + 0.02
    ex = bruit(d) * (0.12 + coups(ph, 0.25, 0.12))
    t = T(0.16)
    ir = sum(a * np.exp(-t / (tau * (233.0 / hz(q)) ** 0.35)) * np.sin(2 * np.pi * hz(q) * t + R().random() * 6.283) * (hz(q) / 233.0) ** 0.5 for q, a in zip(notes, poids))
    x = rms1(convol(ex, ir)[:n]) + 0.30 * rms1(bande(ex, 300, 1500, 0.35))
    return norm(np.tanh(0.6 * x) * forme_cloche(n, pic, raideur) * bouts(n, 0.003, 0.03))


# ============================================================ LE VERRE
def ampoule(g, f, d=0.24, dec=0.038, tic=0.45, plein=0.45, clair=1.0, jumeau=0.003):
    """Une ampoule de verre fin, pleine de sérum : tintement court et mat (modes 1 / 2,76 / 5,40 d'un petit tube), le liquide
    étouffe et donne un petit « toc » dessous. dec : extinction du premier mode (s)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r, a, dc in ((1.0, 1.0, 1.0), (2.76, 0.42 * clair, 0.55), (5.40, 0.13 * clair, 0.30)):
        if r * f > 7600:
            continue
        ft = r * f * (1 + 0.006 * np.exp(-t / 0.006))
        ph = 2 * np.pi * np.cumsum(ft) / SR
        out += a * np.exp(-t / (dec * dc)) * (np.sin(ph + R().random() * 6.283) + 0.5 * np.sin(ph * (1 + jumeau * R().choice([-1, 1])) + R().random() * 6.283))
    out *= 1 - np.exp(-t / 0.00018)
    out = norm(out)
    poser(out, norm(np.sin(np.pi * f * t[:N(0.05)] + 0.6) * env(N(0.05), 0.0003, 0.0085)), 0, plein)     # le liquide, une octave dessous
    poser(out, etincelle(2600, 8000, 0.0003), 0, tic)
    poser(out, mat(700, 2600, 0.0022, 0.02), 0, 0.30 * tic)
    return fin_douce(out, d)


def verre_vide(g, f, d=0.24):
    """Une ampoule VIDE : plus claire, creuse, à peine touchée."""
    graine(g)
    x = modes_ir([f, 2.76 * f, 0.62 * f], [0.052, 0.024, 0.014], [1.0, 0.32, 0.45], d, 0.004, 0.5)
    x *= 1 - np.exp(-T(d) / 0.0003)
    x = norm(x)
    poser(x, etincelle(2600, 7000, 0.0003), 0, 0.35)
    return fin_douce(x, d)


def verre_chante(g, f, d, att=0.03, dec=0.18, souffle=0.22):
    """Le bord d'un verre fin effleuré : presque une seule fréquence, deux parois qui battent lentement, un voile de souffle accordé.
    Attaque douce : ni cloche ni clochette."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / (0.45 * att))) ** 1.5 * np.exp(-np.maximum(t - att, 0) / dec)
    p = 2 * np.pi * f * t
    b = 1.1 + 0.7 * R().random()
    x = np.sin(p) + 0.6 * np.sin(p + 2 * np.pi * b * t + 1.0) + 0.10 * np.sin(2 * p + 0.5) * np.exp(-t / (0.4 * dec))
    x += souffle * 1.4 * (lent(d, 0.02 * f) * np.cos(p) + lent(d, 0.02 * f) * np.sin(p))
    return norm(x * e * np.exp(0.08 * lent(d, 7.0)) * bouts(n, 0.001, min(0.08, 0.3 * d)))


def bris(g, d=0.5, n=26, notes=("F6", "Bb6", "Db7", "F7", "Bb7"), dec=0.13, poudre=0.5):
    """Le verre fin éclate : un craquement net, puis des éclats accordés, courts, de plus en plus rares (jamais une vitrine qui tombe)."""
    graine(g)
    gr = R().integers(1, 10 ** 8, n)
    ts = np.sort(R().exponential(dec, n))
    ch = R().integers(0, len(notes), n)
    dt = R().uniform(-0.12, 0.12, n)
    am = R().uniform(0.3, 1.0, n)
    dc = R().uniform(0.010, 0.030, n)
    m = N(d)
    out = piste(d)
    graine(g + 1)
    poser(out, norm(bande(bruit(d), 1700, 6800, 0.35) * env(m, 0.0002, 0.012)), 0, poudre)
    for a, b in ((0.0, 1.0), (0.0021, 0.7), (0.0052, 0.5)):
        poser(out, etincelle(2200, 8000, 0.0004), a, 0.8 * b)
    for i in range(n):
        if ts[i] < d - 0.06:
            f = hz(notes[ch[i]]) * 2 ** (dt[i] / 12)
            poser(out, ampoule(int(gr[i]), f, 0.12, dc[i], 0.5, 0.25), ts[i], am[i] * np.exp(-ts[i] / (2.2 * dec)))
    return norm(out * bouts(m, 0.0001, 0.05))


# ============================================================ LE SÉRUM
def serum(g, d, f_a, f_b, courbe=1.0, forme=None, lueur=0.75, air=0.30, parois=0.55, notes=("Db5", "F5", "Ab5", "Bb5", "Db6", "F6"),
          fin=0.018, queue=0.30, dec=0.075, montee=0.8):
    """Une gorgée de sérum monte dans un tube fin : la résonance glisse de f_a à f_b (avec ses rangs 3 et 5 : tube fermé), souffle qui
    la suit, et les parois de verre accordées qui s'allument quand elle les traverse. Lisse du début à la fin : aucun glouglou."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = t / d
    f = f_a * (f_b / f_a) ** (u ** courbe)
    ph = 2 * np.pi * np.cumsum(f) / SR
    e = (0.16 + 0.84 * u ** montee) if forme is None else np.asarray(forme, float)[:n]
    e = e * np.clip(t / min(0.02, 0.25 * d), 0, 1) ** 1.2 * np.clip((d - t) / fin, 0, 1) ** 0.7
    x = np.zeros(n)
    for h, a in ((1, 1.0), (3, 0.30), (5, 0.10)):
        s = np.clip((7000 - h * f) / 1500, 0, 1) * a
        x += lueur * s * (np.sin(h * ph + 0.4 * h) + 0.45 * np.sin(h * ph * 1.0045 + 1.7 * h))
        L = 90.0                                                              # souffle accordé, large de 90 Hz : lisse, il ne tremble pas
        x += 0.30 * s * (lent(d, L) * np.cos(h * ph) + lent(d, L) * np.sin(h * ph))

    def ft(tt):
        return f_a * (f_b / f_a) ** (min(max(tt / d, 0.0), 1.0) ** courbe)
    x += air * rms1(filtre_mobile(bruit(d), lambda tt: 1.2 * ft(tt), lambda tt: min(5.0 * ft(tt), 6000.0), 0.35))
    x = np.concatenate([x * e, np.zeros(N(queue))])
    if parois:
        fs = [hz(k) for k in notes]
        ir = modes_ir(fs, [dec * (900.0 / q) ** 0.3 for q in fs], [1.0] * len(fs), 0.30, 0.003, 0.5)
        y = convol(x, ir)[:len(x)]
        x = norm(x) + parois * norm(y)
    return norm(x * bouts(len(x), 0.001, 0.05))


# ============================================================ LE CŒUR
def battement(g, f0=74.0, f1=47.0, dec=0.075, chair=0.55, octave=0.46, d=0.32):
    """Un coup de cœur : sourd, rond, sans aucune résonance (ce n'est pas un tambour)."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.020)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / dec) + octave * np.sin(2 * ph + 0.5) * np.exp(-t / (0.55 * dec)) + 0.4 * octave * np.sin(3 * ph + 1.0) * np.exp(-t / (0.35 * dec))
    x *= 1 - np.exp(-t / 0.0010)
    x = norm(x) + chair * norm(bande(bruit(d), 70, 480, 0.35) * env(n, 0.0008, 0.018))
    return fin_douce(x, d)


def coeur(g, ecart=0.130, second=0.62, d=0.45, **k):
    """« Toum-tam » : le premier coup, puis le second, plus court, un rien plus haut."""
    out = piste(d)
    poser(out, battement(g, **k), 0, 1.0)
    poser(out, battement(g + 1, 80.0, 54.0, 0.050, 0.55, 0.46, 0.24), ecart, second)
    return norm(out * bouts(N(d), 0.0002, 0.05))


# ============================================================ LE DARD, L'AIGUILLE
POINTE = ([2140, 3390, 4870, 6320], [0.0110, 0.0082, 0.0060, 0.0040], [0.9, 1.0, 0.70, 0.40])        # pointe d'acier fine
THORAX = ([174.6, 277.2, 466.2, 698.5], [0.030, 0.023, 0.020, 0.014], [0.9, 0.9, 0.9, 0.5])            # le thorax creux qui encaisse : fa ré b si b fa
THORAX_QUINTE = ([174.6, 233.1, 466.2, 698.5], [0.030, 0.026, 0.020, 0.014], [0.9, 1.0, 0.9, 0.5])     # ... et sur la quinte si b - fa pour les résolutions
CHITINE = ([395, 640, 965, 1420, 2050, 2890], [0.022, 0.019, 0.016, 0.012, 0.009, 0.006], [0.70, 1.0, 0.90, 0.65, 0.42, 0.25])   # coque laquée


def fouet(f_a=7200.0, f_b=1300.0, dec=0.0022, d=0.02):
    """Le claquement de la pointe : une oscillation qui tombe de 7 à 1,3 kHz en 5 ms (sec et fin)."""
    t = T(d)
    f = f_b + (f_a - f_b) * np.exp(-t / 0.0011)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec))


def dense(x, k):
    """Un coup plus plein pour la même crête (courbe douce sur l'élément seul, jamais sur le mélange)."""
    return norm(np.tanh(k * norm(x)))


def dard(g, d=0.40, grave=1.0, f0=175.0, f1=SIB, dec=0.045, fin=1.0, coque=0.55, air=0.35, plein=1.0, thorax=0.8, long_=1.0, notes=THORAX):
    """Le dard frappe : claquement sec et fin, coque laquée, grave court qui tombe sur si b1."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    out = piste(d)
    poser(out, fouet(), 0, 0.95 * fin)
    poser(out, etincelle(1500, 8200, 0.0005), 0, 0.75 * fin)
    poser(out, resonance(POINTE, 0.08, 1.0, excit=0.0003), 0.0002, 0.50 * fin)
    poser(out, resonance(CHITINE, 0.12, 1.0), 0.0003, coque)
    poser(out, mat(320, 3000, 0.0050, 0.05, 0.0002), 0, 0.60)
    if thorax:
        poser(out, resonance(notes, 0.22, long_, excit=0.0008), 0.0002, thorax)
        poser(out, mat(170, 760, 0.0115 * long_, 0.14, 0.0004), 0, 0.85 * thorax)
    f = f1 + (f0 - f1) * np.exp(-t / 0.017)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) * np.exp(-t / dec) + 0.40 * np.sin(2 * ph + 0.4) * np.exp(-t / (0.6 * dec)) + 0.15 * np.sin(3 * ph + 0.9) * np.exp(-t / (0.4 * dec)))
    poser(out, norm(s * (1 - np.exp(-t / 0.0007))), 0, 0.95 * grave)
    poser(out, norm(bande(bruit(d), 140, 1500, 0.4) * env(n, 0.0008, 0.020)), 0, air)                 # l'air chassé
    return fin_douce(dense(out, plein), d)


def aiguille(g, d, f_a=1900.0, f_b=4300.0, pic=0.8, raideur=3.0, lumiere=0.0):
    """La lame fine glisse dans son fourreau : grains très serrés qui font chanter l'acier + filet d'air accordé qui monte."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, pic, raideur)
    x = convol(impulsions(3800.0 * p + 1.0, 0.7), modes_ir([2480, 3310, 4420, 5680], [0.016, 0.013, 0.009, 0.006], [0.8, 1.0, 0.7, 0.4], 0.06))[:n]

    def c(tt):
        return f_a * (f_b / f_a) ** min(max(tt / d, 0.0), 1.0)
    y = filtre_mobile(bruit(d), lambda tt: 0.85 * c(tt), lambda tt: 1.2 * c(tt), 0.10)
    out = norm(norm(x) * p) + 0.75 * norm(rms1(y) * p)
    if lumiere:
        u = np.linspace(0, 1, n)
        for f, a in ((hz("Bb6"), 1.0), (hz("F7"), 0.6)):
            out += lumiere * a * np.sin(2 * np.pi * np.cumsum(f * 2 ** (-0.35 * (1 - u) ** 2)) / SR) * p
    return norm(out * bouts(n, 0.001, 0.015))


# ============================================================ L'HORLOGERIE (acier noir, rubis, chitine laquée)
ACIER = ([2380, 3290, 4410, 5730], [0.0085, 0.0066, 0.0050, 0.0036], [1.0, 0.85, 0.60, 0.38])
RUBIS = ([3420, 4680, 6050], [0.0046, 0.0036, 0.0026], [1.0, 0.75, 0.45])
BARIL = ([1010, 1622, 2390, 3340, 4520], [0.040, 0.032, 0.024, 0.017, 0.011], [0.80, 1.0, 0.80, 0.50, 0.28])


def cran(g, hauteur=1.0, doux=1.0):
    """Un cran de haute horlogerie : « tk » net, minuscule, plein."""
    graine(g)
    d = 0.10
    out = piste(d)
    poser(out, etincelle(2300 * hauteur, 8000, 0.0003), 0, 0.75 / doux)
    poser(out, resonance(RUBIS, 0.05, 1.0, hauteur=hauteur), 0.0002, 0.60)
    poser(out, resonance(BARIL, d, 0.35, hauteur=hauteur), 0.0004, 0.28)
    poser(out, resonance(CHITINE, 0.05, 0.5, hauteur=1.2), 0.0003, 0.25)
    poser(out, corps(340 * hauteur, 170 * hauteur, 0.006, 0.04), 0, 0.26)
    return fin_douce(out, d)


CHIEN_C2 = 0.016         # dans chien_arme, le clic principal arrive 16 ms après le début


def chien_arme(g):
    """La patte arrière se relève : petit cran, puis le CLIC (à CHIEN_C2)."""
    graine(g)
    d = 0.17
    c = CHIEN_C2
    out = piste(d)
    poser(out, etincelle(2400, 7800, 0.0003), 0, 0.10)
    poser(out, resonance(RUBIS, 0.05, 0.9, hauteur=0.94), 0.0002, 0.10)
    poser(out, etincelle(1500, 8300, 0.0005), c, 0.90)
    poser(out, resonance(ACIER, 0.07, 1.05), c + 0.0003, 0.72)
    poser(out, resonance(CHITINE, d - c, 0.75), c + 0.0004, 0.42)
    poser(out, mat(320, 2100, 0.0050), c, 0.42)
    poser(out, corps(225, 108, 0.014, 0.1), c, 0.42)
    return fin_douce(out, d)


def chien_abattu(g):
    """Au tir : la patte s'abat et le barillet indexe 2,5 ms après : fin, serré, aucun jeu."""
    graine(g)
    d = 0.16
    out = piste(d)
    poser(out, etincelle(1500, 8500, 0.00045), 0, 1.0)
    poser(out, resonance(ACIER, 0.07, 0.95, excit=0.0003), 0.0002, 0.75)
    poser(out, resonance(CHITINE, d, 0.8), 0.0004, 0.55)
    poser(out, resonance(BARIL, d, 0.5), 0.0005, 0.22)
    poser(out, mat(260, 1900, 0.0055), 0, 0.58)
    poser(out, corps(220, 100, 0.020, 0.13), 0, 0.55)
    poser(out, etincelle(2600, 8300, 0.0003), 0.0025, 0.42)
    poser(out, resonance(RUBIS, 0.05, 1.0), 0.0027, 0.34)
    return fin_douce(out, d)


def chien_vide(g):
    """Le chien tombe sur une chambre vide : sec et CREUX (la chambre répond : un petit tube ouvert)."""
    graine(g)
    d = 0.16
    out = piste(d)
    poser(out, etincelle(1700, 8500, 0.0004), 0, 0.95)
    poser(out, resonance(ACIER, 0.06, 0.85, hauteur=1.05), 0.0002, 0.68)
    poser(out, resonance(([560, 1130, 1705], [0.016, 0.011, 0.007], [1.0, 0.65, 0.35]), 0.1, battement=0.002), 0.0004, 0.52)
    poser(out, mat(480, 2500, 0.0036), 0, 0.35)
    return fin_douce(out, d)


def clac(g):
    """Le barillet se referme : CLAC net : acier poli contre coque laquée, verrou 3,5 ms après."""
    graine(g)
    d = 0.34
    out = piste(d)
    poser(out, etincelle(1000, 8500, 0.0007), 0, 1.0)
    poser(out, resonance(BARIL, 0.25, 1.0, 0.1), 0.0004, 0.72)
    poser(out, resonance(CHITINE, 0.2, 1.3), 0.0006, 0.66)
    poser(out, mat(200, 2000, 0.0075), 0, 0.68)
    poser(out, corps(205, 92, 0.030, 0.2), 0, 0.70)
    poser(out, etincelle(2400, 8300, 0.0004), 0.0035, 0.60)
    poser(out, resonance(ACIER, 0.07, 1.15, excit=0.0003), 0.0037, 0.70)
    return fin_douce(out, d)


def paume(g, lourd=1.0):
    """Calée en main : choc plein et court (paume, crosse laquée)."""
    graine(g)
    d = 0.24
    out = piste(d)
    poser(out, mat(280, 2900, 0.0042, 0.05, 0.0003), 0, 1.0)
    poser(out, mat(95, 760, 0.015, 0.12, 0.0009), 0, 0.90)
    poser(out, corps(150, 70, 0.028, 0.17), 0, 0.80 * lourd)
    poser(out, resonance(CHITINE, 0.14, 0.9), 0.0005, 0.52)
    poser(out, etincelle(1500, 7200, 0.0004), 0, 0.36)
    return fin_douce(out, d)


def geste(g, d, f0=280.0, f1=900.0, f2=420.0, pic=0.5, soie=0.30, raideur=3.5):
    """L'arme passe dans l'air : souffle rond + un filet de soie."""
    x = dl.souffle_geste(g, d, f0, f1, f2, pic, 0.25, raideur)
    graine(g + 1)
    n = N(d)
    y = rms1(bande(bruit(d), 1500, 4600, 0.4)) * np.exp(0.22 * lent(d, 28.0, 6.0)) * forme_cloche(n, pic, raideur)
    return norm(x + soie * norm(y))


# ============================================================ LES INSECTES (individus), LES PATTES
def passage(g, d=0.26, cadence=80.0, c=900.0, pic=0.5, virage=0.30, proche=1.0, eclat=0.0):
    """UN insecte passe : son battement (cadence, Hz) module un souffle feutré ; en passant devant nous, la couleur et la cadence
    baissent (virage, en octaves). proche : plus il est près, plus c'est clair. eclat : une étincelle de verre au plus près."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    s = 0.5 * np.tanh((pic * d - t) / (0.18 * d))                             # +0,5 avant, -0,5 après
    fb = cadence * 2 ** (0.5 * virage * s) * np.exp(0.025 * lent(d, 11.0))
    ph = np.cumsum(fb) / SR + 0.03
    m = coups(ph, 0.22, 0.20) ** 1.25
    m = 0.04 + 0.96 * m / (np.sqrt(np.mean(m ** 2)) + 1e-9)

    def cc(tt):
        return c * 2 ** (virage * 0.5 * np.tanh((pic * d - tt) / (0.18 * d)))
    x = rms1(filtre_mobile(bruit(d), lambda tt: cc(tt) / 1.6, lambda tt: cc(tt) * 1.6, 0.28)) * m
    x += 0.40 * proche * rms1(filtre_mobile(bruit(d), lambda tt: 2.0 * cc(tt), lambda tt: min(4.5 * cc(tt), 6200.0), 0.3)) * m ** 1.2
    x += 0.22 * rms1(np.sin(2 * np.pi * ph) + 0.6 * np.sin(4 * np.pi * ph + 0.8))
    x = np.tanh(0.6 * x) * forme_cloche(n, pic, 8.0)
    x = norm(x)
    if eclat:
        poser(x, ampoule(g + 1, hz("F7"), 0.10, 0.018, 0.2, 0.0), pic * d, eclat)
    return norm(x * bouts(n, 0.003, 0.02))


def nuee(g, d, n, prof=None, fort=None, cad=(62.0, 108.0), coul=(650.0, 1700.0), duree=(0.13, 0.30), pic=(0.35, 0.65), ecart=0.03,
         virage=0.35):
    """Une nuée d'INDIVIDUS : n passages tirés selon prof(u), jamais deux à moins d'« ecart » s ; fort(u) : intensité au fil du temps."""
    graine(g)
    us = np.sort(dl._tirer(prof, 4 * n))
    ts, i = [], 0
    for u in us[R().permutation(4 * n)]:
        if len(ts) < n and all(abs(u * d - v) >= ecart for v in ts):
            ts.append(u * d)
    ts = np.sort(ts)
    m = len(ts)
    gr = R().integers(1, 10 ** 8, m)
    L, cd = R().uniform(*duree, m), np.exp(R().uniform(np.log(cad[0]), np.log(cad[1]), m))
    co, pc = np.exp(R().uniform(np.log(coul[0]), np.log(coul[1]), m)), R().uniform(*pic, m)
    pr = R().random(m) ** 1.4
    out = piste(d)
    for i in range(m):
        t0 = ts[i] - pc[i] * L[i]                                             # c'est le plus près qui tombe à ts
        if t0 < 0:
            t0 = 0.0
        if t0 + L[i] > d:
            L[i] = max(d - t0, 0.06)
        a = (0.30 + 0.70 * pr[i]) * (1.0 if fort is None else float(fort(ts[i] / d)))
        poser(out, passage(int(gr[i]), L[i], cd[i], co[i], pc[i], virage, 0.5 + 0.7 * pr[i]), t0, a)
    return norm(out * bouts(N(d), 0.002, 0.04))


def tac(g, f, lourd=0.0, dec=0.013, d=0.16):
    """Une patte se pose : pointe de verre et d'acier, minuscule. lourd : le poids d'une patte géante."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(2000, 7800, 0.0003), 0, 0.70)
    poser(out, ampoule(g + 1, f, 0.12, dec, 0.4, 0.5), 0, 0.85)
    graine(g + 2)
    poser(out, resonance(RUBIS, 0.05, 0.9), 0.0002, 0.35)
    poser(out, resonance(CHITINE, 0.07, 0.55, hauteur=1.15), 0.0003, 0.40)
    if lourd:
        poser(out, corps(150, 62, 0.034, d), 0, 0.95 * lourd)
        poser(out, mat(160, 1300, 0.0065, 0.05), 0, 0.65 * lourd)
        poser(out, resonance(POINTE, 0.08, 1.2), 0.0002, 0.45)
    return fin_douce(out, d)


def pattes(g, d, frottes=6):
    """Les pattes avant se frottent : allers et retours de petits grains secs de chitine, irréguliers ; aucune note (pas un grillon)."""
    graine(g)
    n = N(d)
    lam = np.zeros(n)
    t0, L0 = 0.0, d / (frottes + 0.3)
    bornes = []
    for i in range(frottes):
        L = L0 * R().uniform(0.85, 1.12)
        a, b = N(t0), min(N(t0 + 0.80 * L), n)
        if b - a > 10:
            v = np.linspace(0, 1, b - a)
            lam[a:b] = (v / 0.12) * np.exp(1 - v / 0.12) * 0.55 + 0.9 * np.sin(np.pi * v) ** 0.8
            lam[a:b] *= (1.0, 0.72)[i % 2] * R().uniform(0.85, 1.1)
            bornes.append(t0)
        t0 += L
    x = np.zeros(n)
    for j, (h, w) in enumerate(((1.0, 1.0), (1.32, 0.8), (0.76, 0.7))):       # trois petites pattes, trois hauteurs
        ir = modes_ir([1480 * h, 2230 * h, 3370 * h, 4710 * h], [0.0026, 0.0021, 0.0016, 0.0011], [0.7, 1.0, 0.8, 0.45], 0.02)
        x += w * norm(convol(impulsions(420.0 * lam, 0.9), ir)[:n])
    x = norm(x) + 0.16 * norm(bande(bruit(d), 900, 3600, 0.35) * lam)
    return norm(x * bouts(n, 0.0003, 0.02)), bornes


# ============================================================ LES GRANDS MOUVEMENTS
def souffle_coupe(g, d=0.10):
    """Le souffle de la victime est COUPÉ : l'air est avalé et s'arrête net (aucune voix)."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    x = filtre_mobile(bruit(d), lambda tt: 240.0 + 500 * max(tt / d, 0), lambda tt: 900.0 + 2300 * max(tt / d, 0), 0.3)
    return norm(rms1(x) * (0.25 + 0.75 * u) * np.clip((1 - u) * d / 0.004, 0, 1) * np.clip(u * d / 0.004, 0, 1))


def aspiration(g, d, f_a=260.0, f_b=2600.0, courbe=1.8, coupe=0.004):
    """Tout est aspiré, puis coupé net."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    x = filtre_mobile(bruit(d), lambda tt: 0.6 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), lambda tt: 1.8 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), 0.3)
    return norm(rms1(x) * u ** courbe * np.clip((1 - u) * d / coupe, 0, 1))


def souffle_geant(g, d=0.9, ouvre=0.055, haut=1500.0, queue=0.17, f0=112.0, f1=SIB, dec=0.17, att=0.0025, grave=1.0):
    """UN coup d'aile immense : la masse d'air part d'un bloc (la bande s'ouvre en 55 ms, puis se referme), le grave tombe sur si b1."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.040)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) * np.exp(-t / dec) + 0.42 * np.sin(2 * ph + 0.3) * np.exp(-t / (0.6 * dec)) + 0.18 * np.sin(3 * ph + 0.8) * np.exp(-t / (0.4 * dec)))
    s *= 1 - np.exp(-t / att)

    def hau(tt):
        if tt < ouvre:
            return 500 * (haut / 500) ** max(tt / ouvre, 0.0)
        return haut * (380 / haut) ** min((tt - ouvre) / (0.6 * d), 1.0)
    a = filtre_mobile(bruit(d), lambda tt: 95.0, hau, 0.35)
    e = np.clip(t / att, 0, 1) * (0.55 + 0.45 * np.clip(t / ouvre, 0, 1)) * np.exp(-np.maximum(t - ouvre, 0) / queue)
    return norm((0.72 * grave * norm(s) + 1.0 * norm(rms1(a) * e)) * bouts(n, 0.0003, 0.06))


def quinte_grave(g, d, dec=0.45, att=0.008, notes=(("Bb1", 1.0), ("F2", 0.75), ("Bb2", 0.60), ("F3", 0.30))):
    """Le grave plein de la résolution : si b - fa en ondes rondes, chacune avec son battement lent. Aucune saturation, aucun « wobble »."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for i, (nm, a) in enumerate(notes):
        f = hz(nm)
        p = R().random() * 6.283
        x += a * np.exp(-t / (dec * (58.27 / f) ** 0.25)) * (np.sin(2 * np.pi * f * t + p) + 0.35 * np.sin(2 * np.pi * (f + 0.7 + 0.3 * i) * t + p))
    return norm(x * (1 - np.exp(-t / att)) * bouts(n, 0.001, min(0.12, 0.3 * d)))


def quinte_verre(g, d, pas=0.030, dec=0.26, notes=("Bb5", "F6", "Bb6", "F7"), att=0.018, poids=(1.0, 0.8, 0.5, 0.25)):
    """L'accord de verre si b - fa : des bords de verre effleurés l'un après l'autre, du grave à l'aigu."""
    out = piste(d)
    for i, nm in enumerate(notes):
        L = d - i * pas
        if L > 0.08:
            poser(out, verre_chante(g + i, hz(nm), L, att, dec * (1 - 0.10 * i)), i * pas, poids[i])
            poser(out, ampoule(g + 20 + i, hz(nm), min(0.2, L), 0.030, 0.35, 0.3), i * pas, 0.45 * poids[i])
    return norm(out)


def eclatement(out, g, t, fin, ampleur=1.0, grand=False):
    """L'éclatement des finishers : attaque franche, verre, grave, grand froissement, quinte si b - fa, la nuée part en gerbe."""
    L = fin - t
    out(dard(g, 0.4, 0.45, 160.0, SIB, 0.05, fin=0.9, plein=2.0, thorax=1.0, notes=THORAX_QUINTE), t, 0.80 * ampleur)
    out(souffle_geant(g + 5, min(L, 1.2 if grand else 0.8), 0.06 if grand else 0.04, 1700, 0.20 if grand else 0.12, 118.0, SIB, 0.24 if grand else 0.12), t,
        1.0 * ampleur)
    out(bris(g + 10, 0.6, 34 if grand else 26), t, (0.42 if grand else 0.50) * ampleur)
    out(ailes(g + 20, 0.46, SIB, SIB * 0.9, 620, 330, 0.10, 3.0, soie=0.34), t + 0.004, 0.62 * ampleur)
    out(accord_ailes(g + 25, 0.48 if grand else 0.42, pic=0.16, raideur=2.3), t + 0.003, (0.52 if grand else 0.46) * ampleur)
    out(quinte_grave(g + 30, min(L, 1.3 if grand else 0.8), 0.42 if grand else 0.20), t + 0.004, (0.42 if grand else 0.30) * ampleur)
    out(quinte_verre(g + 40, min(L, 1.1 if grand else 0.8), 0.026, 0.30 if grand else 0.22), t + 0.012, (0.42 if grand else 0.34) * ampleur)


# ============================================================ LES SONS
# ---------------- TIR : couche sous la détonation
TIR = {"coup": 0.000, "verre": (0.02, 0.12), "ailes": (0.05, 0.30), "arme": 0.120}


def tir_couche():
    """Se pose SOUS la détonation : le dard (pointe + grave court), un éclat de verre très bref, les ailes qui retombent."""
    out = Mix(0.70)
    out(dard(1101, 0.30, 0.55, 175.0, 66.0, 0.028, fin=1.0, coque=0.70, plein=2.6, thorax=0.9, long_=1.3), TIR["coup"], 1.0)
    for i, (t, nm, a) in enumerate(((0.020, "F7", 0.30), (0.038, "Bb6", 0.26), (0.062, "Db7", 0.16))):      # éclat de verre
        out(ampoule(1110 + i, hz(nm), 0.07, 0.013, 0.6, 0.2), t, a)
    a, b = TIR["ailes"]
    out(frisson(1120, b - a + 0.02, 92.0, 50.0, c_a=640.0, c_b=300.0, soie=0.20), a, 0.27)                  # froissement grave qui retombe
    return out


def tir_meca():
    out = Mix(0.20)
    out(chien_abattu(1201), TIR["coup"], 1.0)
    out(chien_arme(1210), TIR["arme"] - CHIEN_C2, 0.50)
    return out


# ---------------- TIR À VIDE
VIDE = {"clic": 0.000, "verre": 0.060}


def vide():
    out = Mix(0.32)
    out(chien_vide(1301), VIDE["clic"], 1.0)
    out(verre_vide(1302, hz("Db6"), 0.24), VIDE["verre"], 0.22)
    return out


# ---------------- SORTIE (0,85 s)
SORTIE_T = {"glisse": (0.00, 0.34), "cale": 0.40, "ailes": (0.42, 0.66), "chien": 0.50}


def sortie():
    out = Mix(0.85)
    S = SORTIE_T
    a, b = S["glisse"]
    n = N(b - a + 0.03)                                                                        # courbe en S : deux vagues qui se fondent
    u = np.linspace(0, 1, n)
    x = geste(1401, b - a + 0.03, 260, 760, 520, 0.38, 0.45, 3.0) + 0.95 * geste(1403, b - a + 0.03, 420, 1350, 700, 0.74, 0.55, 5.0)
    s = 0.55 * np.exp(-((u - 0.34) / 0.15) ** 2) + np.exp(-((u - 0.76) / 0.13) ** 2) + 0.06               # deux vagues : le S
    out(norm(norm(x) * s * np.clip(u / 0.06, 0, 1) * np.clip((1 - u) / 0.12, 0, 1)), a, 0.42)
    out(aiguille(1405, 0.20, 2100, 3600, 0.75), 0.15, 0.07)
    out(paume(1410, 0.75), S["cale"], 0.95)
    a, b = S["ailes"]
    L = b - a
    out(deploiement(1420, 0.5 * L + 0.02, True, 380, 1200, 0.72, 4), a, 0.22)                  # elles s'ouvrent...
    out(deploiement(1421, 0.5 * L + 0.05, False, 300, 1150, 0.25, 4), a + 0.5 * L, 0.21)       # ... et se referment, d'un seul souffle
    out(ailes(1422, L, SIB, FA, 480, 430, 0.5, 2.6), a, 0.27)
    out(chien_arme(1430), S["chien"] - CHIEN_C2, 0.84)
    out(accord_ailes(1424, L, ("Bb3", "F4", "Bb4", "F5", "Bb5"), (0.6, 0.8, 1.0, 0.8, 0.5), pic=0.45, raideur=3.0), a, 0.26)      # leurs nervures chantent si b - fa
    out(ampoule(1440, hz("F6"), 0.18, 0.040), 0.640, 0.26)                                     # deux ampoules répondent, tout bas
    out(ampoule(1441, hz("Bb6"), 0.15, 0.034), 0.685, 0.17)
    return out


# ---------------- RECHARGE (2,00 s)
RECH = {"loquet": 0.10, "brume": (0.36, 0.60), "ampoules": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30), "ferme": 1.36, "frisson": (1.50, 1.72),
        "chien": 1.80, "pret": 1.88}


def brume(g, d):
    """Les six douilles s'évaporent : une bouffée feutrée qui se dissout, et six verres très fins qui s'éteignent."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = filtre_mobile(bruit(d), lambda tt: 700 - 380 * min(max(tt / d, 0), 1), lambda tt: 3600 * (1100 / 3600) ** min(max(tt / d, 0), 1), 0.35)
    x = norm(rms1(x) * (1 - np.exp(-t / 0.0012)) * (0.45 * np.exp(-t / 0.018) + np.exp(-t / 0.075)) * np.clip((d - t) / 0.06, 0, 1))
    for i, nm in enumerate(("Bb6", "Ab6", "Gb6", "F6", "Eb6", "Db6")):                         # elles se vident : la note descend
        poser(x, verre_vide(g + 1 + i, hz(nm), min(0.12, d - 0.026 * i)), 0.0 if i == 0 else 0.026 * i + 0.004 * (i % 2), 0.30 * 0.87 ** i)
    return norm(x * bouts(n, 0.0002, 0.03))


def recharge():
    out = Mix(2.00)
    Q = RECH
    out(geste(1501, 0.20, 260, 700, 420, 0.4), 0.0, 0.10)
    out(cran(1502, 0.88), Q["loquet"], 0.52)                                                   # loquet fin
    out(aiguille(1503, 0.12, 1500, 2300, 0.4), Q["loquet"] + 0.012, 0.07)                      # le barillet bascule
    out(cran(1504, 0.72, 1.6), 0.232, 0.16)                                                    # ... et s'arrête
    a, b = Q["brume"]
    out(brume(1510, b - a), a, 0.30)
    for i, (t, nm) in enumerate(zip(Q["ampoules"], AMPOULES)):                                 # une perle monte, l'ampoule tinte
        f = hz(nm)
        out(serum(1520 + i, 0.062, 0.30 * f, 0.92 * f, 1.0, parois=0.0, queue=0.004, air=0.25, montee=1.3, fin=0.006), t - 0.062, 0.17 + 0.012 * i)
        out(ampoule(1540 + i, f, 0.16, 0.034, 0.60, 0.55), t, 0.46 + 0.025 * i)
        out(cran(1550 + i, 1.0 + 0.03 * i, 1.5), t, 0.16)
    out(clac(1560), Q["ferme"], 1.0)
    a, b = Q["frisson"]
    out(frisson(1570, b - a, SIB * 1.1, FA * 1.1), a, 0.36)
    out(chien_arme(1580), Q["chien"] - CHIEN_C2, 0.56)
    pile(out, battement(1590, d=0.12, dec=0.040), Q["pret"], 0.50, (30, 260))                  # un battement de cœur : prêt
    return out


# ---------------- INSPECTION (4,40 s)
INSP = {"leve": (0.00, 0.40), "crans": (0.45, 0.52, 0.61, 0.725, 0.87, 1.05), "deploie": (1.20, 1.50), "insectes": (1.30, 3.40),
        "recouche": 2.05, "gorgee": (2.20, 2.80), "tour": (3.05, 3.55), "cran": 3.30, "paume": 3.55, "frisson": (3.75, 3.95), "cale": 4.05}


def inspect():
    out = Mix(4.40)
    I = INSP
    a, b = I["leve"]
    out(geste(1601, b - a, 240, 720, 420, 0.45, 0.55), a, 0.30)                                # on lève l'arme : soie...
    out(aiguille(1603, 0.26, 1700, 3000, 0.7), 0.10, 0.10)                                     # ... et métal
    for i, (t, nm) in enumerate(zip(I["crans"], AMPOULES)):                                    # le barillet fait un tour : 6 crans, 6 ampoules
        out(cran(1610 + i, 1.0 - 0.02 * i, 1.4), t, 0.46)
        out(ampoule(1620 + i, hz(nm), 0.30, 0.046 + 0.004 * i, 0.35, 0.45), t, 0.34 + 0.02 * i)
    a, b = I["deploie"]                                                                        # LES AILES SE DÉPLOIENT
    out(voile(1630, SIB * 2, 0.12), a, 0.34)
    out(deploiement(1631, b - a + 0.12, True, 300, 1350, 0.60, 7, 0.40), a, 0.20)
    out(ailes(1632, 0.44, SIB, FA, 360, 620, 0.55, 2.8), a, 0.155)
    out(accord_ailes(1634, 0.48, pic=0.62, raideur=3.0), a, 0.165)
    out(voile(1633, SIB * 3, 0.14), b, 0.27)                                                   # la membrane se tend
    for i, (t, nm, w) in enumerate(((0.02, "Bb5", 1.0), (0.09, "Db6", 0.62), (0.16, "F6", 0.80), (0.24, "Bb6", 0.55), (0.30, "F7", 0.26))):
        out(verre_chante(1640 + i, hz(nm), 0.85, 0.05, 0.22), a + t, 0.36 * w)                 # l'accord de verre s'ouvre
        out(ampoule(1650 + i, hz(nm), 0.24, 0.045), a + t, 0.14 * w)
    for i, (t, L, cd, c, w) in enumerate(((1.82, 0.34, 84.0, 1000.0, 0.34), (2.94, 0.28, 97.0, 1300.0, 0.27), (3.36, 0.24, 76.0, 850.0, 0.18))):
        out(passage(1660 + 2 * i, L, cd, c, 0.5, 0.40, 1.0, 0.10), t - 0.5 * L, w)             # trois petits passages
    t = I["recouche"]                                                                          # elles se recouchent
    pile(out, deploiement(1670, 0.30, False, 300, 1150, 0.12, 5, 0.34, 3.2), t - 0.003, 0.40, SOIE)
    out(voile(1671, SIB * 1.5, 0.12), t + 0.150, 0.26)
    a, b = I["gorgee"]                                                                         # la gorgée remonte le canon
    out(serum(1680, b - a + 0.004, hz("Bb3"), hz("Bb5"), 1.25, parois=0.85, dec=0.12, queue=0.5, montee=0.9), a, 0.50)
    out(aiguille(1681, b - a, 1500, 4200, 0.85, 3.0), a, 0.05)
    out(ampoule(1682, hz("Bb6"), 0.40, 0.055), b, 0.30)
    a, b = I["tour"]                                                                           # un tour autour du doigt
    out(geste(1690, b - a, 220, 820, 300, 0.50, 0.35, 4.0), a, 0.48)
    out(cran(1692, 0.90, 1.2), I["cran"], 0.40)
    out(paume(1693, 0.7), I["paume"], 0.46)
    a, b = I["frisson"]
    pile(out, frisson(1694, b - a, SIB * 1.1, FA), a, 0.42, SOIE)
    out(paume(1695), I["cale"], 0.80)
    out(cran(1696, 0.95, 1.3), I["cale"], 0.22)
    return out


# ---------------- ATTENTE « toilette » (2,30 s)
TOIL = {"pattes": (0.35, 0.90), "frissons": ((1.10, 1.30), (1.55, 1.80)), "cale": 2.00}


def attente_toilette():
    out = Mix(2.30)
    B = TOIL
    out(geste(1701, 0.30, 240, 560, 380, 0.5, 0.5), 0.04, 0.10)
    a, b = B["pattes"]
    x, _ = pattes(1710, b - a, 6)
    out(x, a, 0.80)
    for i, (a, b) in enumerate(B["frissons"]):
        out(frisson(1720 + i, b - a, SIB * (1.05 + 0.1 * i), FA * (1.0 + 0.1 * i), c_a=500 + 60 * i), a, 0.62 + 0.14 * i)
    out(paume(1730, 0.8), B["cale"], 0.72)
    out(cran(1731, 0.95, 1.3), B["cale"], 0.18)
    return out


# ---------------- ATTENTE « visiteuse » (2,60 s)
VISI = {"approche": (0.20, 0.85), "pose": 0.90, "bat": (1.20, 1.40), "repond": (1.45, 1.70), "dissout": (2.00, 2.35)}


def dissolution(g, d):
    """L'insecte se dissout en étincelle : un filet de sérum qui monte et trois grains de verre de plus en plus fins."""
    out = piste(d + 0.15)
    poser(out, passage(g, 0.14, 92.0, 1200.0, 0.15, 0.2), 0, 0.55)
    poser(out, serum(g + 2, 0.75 * d, hz("Bb4"), hz("Bb6"), 0.9, forme=profil(0.75 * d, lambda u: (1 - 0.65 * u)), parois=0.9, lueur=0.7, air=0.16,
                     notes=("Bb5", "Db6", "F6", "Bb6"), queue=0.2), 0.0, 0.60)
    for i, (t, nm) in enumerate(((0.07, "Db6"), (0.14, "F6"), (0.205, "Bb6"), (0.265, "Db7"), (0.32, "F7"))):
        poser(out, ampoule(g + 5 + i, hz(nm), 0.14, 0.022, 0.4, 0.2), t * d / 0.35, 0.62 - 0.09 * i)
    return norm(out * bouts(len(out), 0.001, 0.05))


def attente_visiteuse():
    out = Mix(2.60)
    B = VISI
    a, b = B["approche"]                                                                       # il approche : trois petits élans, de loin à près
    for i, (t, L, w, c) in enumerate(((0.20, 0.19, 0.16, 620.0), (0.40, 0.21, 0.30, 850.0), (0.62, 0.23, 0.56, 1150.0))):
        out(passage(1801 + 2 * i, L, 82.0 + 7 * i, c, 0.62, 0.12, 0.5 + 0.35 * i), t, w)
    out(tac(1810, hz("F6"), dec=0.030), B["pose"], 0.85)                                       # il se pose
    a, b = B["bat"]
    out(frisson(1820, b - a, 96.0, 108.0, c_a=1100.0, c_b=900.0, ronron=0.2, soie=0.35), a, 0.42)     # il bat des ailes
    a, b = B["repond"]
    out(frisson(1825, b - a, SIB, FA * 0.9, c_a=420.0, c_b=320.0, ronron=0.6), a, 0.85)        # l'arme répond, plus grave
    a, b = B["dissout"]
    pile(out, dissolution(1830, b - a), a, 0.55, (350, 4000))
    return out


# ---------------- SÉRIE DE KILLS 1 -> 5 (6 et plus : le jeu rejoue le 5 un peu plus aigu)
KILL = {
    1: {"d": 0.70, "gorgee": (0.050, 0.270, "Bb3", "F5")},
    2: {"d": 0.80, "gorgee": (0.050, 0.400, "Ab3", "Ab5"), "frisson": (0.300, 0.560)},
    3: {"d": 1.00, "verres": ((0.090, "Db6"), (0.180, "F6")), "gorgee": (0.090, 0.420, "Bb3", "Bb5"), "coeur": (0.600,)},
    4: {"d": 1.30, "verres": ((0.080, "Db6"), (0.160, "F6"), (0.240, "Ab6")), "gorgee": (0.060, 0.400, "Gb3", "Db6"), "frisson": (0.280, 0.740),
        "coeur": (0.500, 0.800)},
    5: {"d": 2.20, "gorgee": (0.020, 0.180, "Bb3", "Bb5"), "ouvre": 0.180, "coeur": (0.450, 0.620)},
}


def kill(nk):
    K = KILL[nk]
    d = K["d"]
    g0 = 2000 + 100 * nk
    out = Mix(d)
    if nk < 5:
        out(dard(g0, 0.40, 0.42 + 0.05 * nk, 180.0, 62.0, 0.034 + 0.006 * nk, fin=0.75 + 0.05 * nk, coque=0.62 + 0.04 * nk, air=0.60, plein=2.6, thorax=1.0, long_=1.9), 0.0, 1.0)
        a, b, na, nb = K["gorgee"]
        out(serum(g0 + 10, b - a, hz(na), hz(nb), 1.0, parois=0.35 + 0.12 * nk, queue=0.30, montee=0.7), a, 0.54 + 0.02 * nk)
        for i, (t, nm) in enumerate(K.get("verres", ())):
            out(ampoule(g0 + 20 + i, hz(nm), 0.28, 0.036, 0.60, 0.55), t, 0.58 + 0.04 * i)
        if "frisson" in K:
            a, b = K["frisson"]
            if nk == 2:
                out(frisson(g0 + 30, b - a, SIB * 1.1, FA), a, 0.40)
            else:                                                                              # frisson LARGE : les deux ailes, à la quinte
                out(ailes(g0 + 30, b - a, SIB, SIB * 1.1, 400, 560, 0.25, 3.2), a, 0.50)
                out(accord_ailes(g0 + 32, b - a, ("Bb2", "F3", "Ab3", "Db4", "F4"), (0.7, 0.9, 0.9, 0.8, 0.7), pic=0.3), a, 0.24)      # encore tendu : si b mineur 7
                out(ailes(g0 + 31, b - a - 0.04, FA, FA * 1.06, 640, 820, 0.35, 2.8, soie=0.35, ronron=0.3), a + 0.02, 0.30)
        for i, t in enumerate(K.get("coeur", ())):
            pile(out, coeur(g0 + 40 + 2 * i, 0.120), t, (0.62 if nk == 3 else 0.66 - 0.05 * i), (30, 260))
        if nk == 4:                                                                            # un fil de verre tendu (ré b - la b) relie les deux cœurs : rien n'est résolu
            for i, (nm, w) in enumerate((("Ab5", 0.15), ("Db6", 0.11))):
                out(verre_chante(g0 + 50 + i, hz(nm), 0.75, 0.10, 0.19), 0.46 + 0.04 * i, 1.3 * w)
            out(accord_ailes(g0 + 55, 0.40, ("Bb2", "F3", "Ab3", "Db4", "F4"), (0.7, 0.9, 0.9, 0.8, 0.7), cadence=FA, pic=0.30), 0.72, 0.30)      # les ailes reprennent leur souffle
        return out
    # 5 : GORGÉE PLEINE
    out(dard(g0, 0.45, 0.75, 190.0, SIB, 0.065, fin=0.95, coque=0.90, air=0.8, plein=3.4, thorax=1.2, long_=2.1, notes=THORAX_QUINTE), 0.0, 1.30)      # dard énorme
    a, b, na, nb = K["gorgee"]
    out(serum(g0 + 10, b - a, hz(na), hz(nb), 0.9, parois=0.7, queue=0.35, montee=0.6), a, 0.78)      # montée de sérum
    t = K["ouvre"]                                                                             # LES AILES S'OUVRENT EN GRAND
    out(voile(g0 + 20, SIB * 2, 0.18), t, 0.80)
    out(deploiement(g0 + 21, 0.46, True, 340, 1500, 0.30, 6, 0.42, 2.4), t, 0.46)
    out(ailes(g0 + 22, 0.47, SIB, SIB, 420, 620, 0.20, 2.4, soie=0.3), t, 0.58)
    out(accord_ailes(g0 + 24, 0.48, pic=0.20, raideur=2.2), t, 0.62)                            # l'accord si b - fa : ailes...
    out(quinte_grave(g0 + 30, d - t - 0.05, 0.95), t, 0.62)                                     # ... grave plein...
    out(quinte_verre(g0 + 35, 1.8, 0.035, 0.80), t + 0.004, 0.80)                               # ... et verre
    for i, tt in enumerate(K["coeur"]):                                                        # cœur puissant
        pile(out, battement(g0 + 50 + i, 86.0 + 6 * i, 49.0 + 5 * i, 0.085 - 0.02 * i, 0.5, 0.42), tt, 0.74 - 0.08 * i, (30, 260))
    for i, (tt, f, w) in enumerate(((0.70, FA, 0.80), (1.12, SIB, 0.64), (1.54, FA, 0.44))):     # les ailes reprennent la quinte, de plus en plus loin
        out(accord_ailes(g0 + 60 + i, 0.42, cadence=f, pic=0.35), tt, w)
        out(ailes(g0 + 65 + i, 0.40, f, f, 560 - 100 * i, 420 - 60 * i, 0.35, 2.6), tt, 0.6 * w)
    return out


# ---------------- FINISHER « LAST BITE » (2,60 s)
FIN = {"piqure": 0.00, "spirale": (0.10, 0.90), "boivent": (0.90, 1.55), "coeur": (1.15, 1.40), "aspire": (1.55, 1.65), "eclat": 1.65,
       "part": (1.65, 2.60)}
FIN_TACS = tuple(round(0.18 + 0.70 * (i / 11) ** 0.62, 3) for i in range(12))                  # de plus en plus serrés


def finisher():
    d = 2.60
    out = Mix(d)
    F = FIN
    out(dard(3001, 0.35, 0.8, 170.0, SIB, 0.05, fin=1.2), F["piqure"], 0.80)                     # piqûre nette
    out(souffle_coupe(3003, 0.095), 0.004, 0.30)                                               # + souffle coupé
    a, b = F["spirale"]                                                                        # l'essaim arrive en spirale
    for i, (tt, L) in enumerate(((0.165, 0.120), (0.340, 0.108), (0.500, 0.096), (0.645, 0.084), (0.785, 0.074))):
        out(passage(3010 + 2 * i, L, 78.0 + 6 * i, 720.0 + 210 * i, 0.45, 0.50, 0.5 + 0.15 * i), tt - 0.45 * L, 0.26 + 0.05 * i)      # cinq tours, plus vite et plus près ; un trou entre chacun
    for i, tt in enumerate(FIN_TACS):                                                          # ils se posent un à un
        out(tac(3040 + 3 * i, hz(("Bb5", "Db6", "Cb6", "F6", "Eb6", "Gb6")[i % 6]) * (1 + 0.02 * (i // 6))), tt, 0.42 + 0.018 * i)
    a, b = F["boivent"]                                                                        # ils boivent
    out(serum(3080, b - a, hz("Gb3"), hz("F5"), 1.35, parois=0.8, dec=0.10, queue=0.04, montee=0.7), a, 0.66)
    out(serum(3081, b - a - 0.10, hz("Db3"), hz("Bb4"), 1.2, parois=0.0, queue=0.02, montee=0.8, lueur=0.5), a + 0.05, 0.30)
    for i, tt in enumerate(F["coeur"]):
        pile(out, coeur(3090 + 2 * i, 0.110, 0.55, 0.20), tt, 0.56 + 0.12 * i, (30, 260))
    a, b = F["aspire"]
    out(aspiration(3095, 0.070), a, 0.34)                                                      # aspiration, puis presque le silence
    eclatement(out, 3100, F["eclat"], d, 1.25)
    a, b = F["part"]                                                                           # la nuée s'éloigne
    out(nuee(3150, b - a - 0.12, 9, lambda u: np.exp(-u / 0.6), lambda u: np.exp(-u / 0.45), coul=(700.0, 1700.0), duree=(0.12, 0.20), pic=(0.25, 0.45), ecart=0.075), a + 0.12, 0.42)
    return out


# ---------------- FINISHER SPÉCIAL « THE QUEEN » (3,80 s)
FIN_S = {"rassemble": (0.00, 0.55), "pattes": (0.60, 0.70, 0.80, 0.90, 1.00, 1.10), "aiguille": 1.25, "gorgees": (1.40, 1.75, 2.10),
         "silence": (2.40, 2.55), "battement": 2.55, "monte": (2.60, 3.80)}
REINE_PATTES = ("F6", "Eb6", "Db6", "Cb6", "Bb5", "F5")                                         # la cage se referme : elles descendent


def finisher_special():
    d = 3.80
    out = Mix(d)
    F = FIN_S
    a, b = F["rassemble"]                                                                      # l'essaim se rassemble
    L = b - a
    n = N(L)
    u = np.linspace(0, 1, n)
    graine(3201)
    gr = (np.sin(2 * np.pi * np.cumsum(SIB * 0.75 * (4 / 3) ** u) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(SIB * 0.75 * (4 / 3) ** u) / SR + 0.6)
          + 0.6 * rms1(bande(bruit(L), 50, 210, 0.35)))
    out(norm(gr * u ** 1.2 * np.clip((1 - u) * L / 0.05, 0, 1)), a, 0.60)                      # grave qui enfle
    out(deploiement(3203, L, True, 260, 1300, 0.80, 8, 0.45, 3.0), a, 0.36)                    # soie immense
    out(ailes(3205, 0.42, SIB * 0.85, SIB, 330, 480, 0.75, 3.0), b - 0.42, 0.32)
    out(nuee(3207, L, 6, lambda v: 1.0 + 0.0 * v, lambda v: 0.55 + 0.45 * v, duree=(0.11, 0.17), ecart=0.085), a, 0.36)
    for i, (t, nm) in enumerate(zip(F["pattes"], REINE_PATTES)):                               # ses six pattes se posent
        out(tac(3220 + 5 * i, hz(nm), 0.85 + 0.05 * i, 0.026, 0.22), t, 0.62 + 0.035 * i)
    t = F["aiguille"]                                                                          # l'aiguille de lumière
    out(aiguille(3250, 0.16, 2300, 4600, 0.10, 3.2, 0.55), t, 0.50)
    out(ampoule(3251, hz("Bb6"), 0.20, 0.050, 0.8, 0.2), t, 0.42)
    for i, (t, na, nb, L) in enumerate(((F["gorgees"][0], "Eb3", "F4", 0.26), (F["gorgees"][1], "Cb3", "Ab4", 0.28), (F["gorgees"][2], "Gb2", "Cb5", 0.285))):
        pile(out, coeur(3260 + 2 * i, 0.115, 0.55, 0.30, dec=0.075 + 0.012 * i), t + 0.003, 0.72 + 0.12 * i, (30, 260))     # un battement sur chacune
        out(serum(3270 + i, L, hz(na), hz(nb), 1.1, forme=profil(L, lambda v: 0.45 + 0.55 * v), parois=0.8, dec=0.09, queue=0.06, notes=("Db4", "F4", "Bb4", "Db5", "F5", "Bb5")),
            t + 0.004, 0.74 + 0.05 * i)
        out(ailes(3280 + i, L, SIB * (0.95 - 0.06 * i), SIB, 330 - 25 * i, 460, 0.5, 2.8), t + 0.01, 0.15 + 0.04 * i)
    # le vrai silence : tout ce qui précède est coupé (réverbération comprise)
    out.coupe = (F["silence"][0], F["silence"][1], out.x.copy())
    out.x[:] = 0
    eclatement(out, 3300, F["battement"], d, 1.25, True)                                       # UN battement d'ailes, éclatement
    out(deploiement(3340, 0.48, True, 300, 1300, 0.16, 5, 0.40, 2.6), F["battement"], 0.70)
    a, b = F["monte"]
    out(nuee(3350, b - a - 0.10, 12, lambda v: np.exp(-v / 0.7), lambda v: np.exp(-v / 0.45), coul=(750.0, 2100.0), duree=(0.12, 0.22), pic=(0.25, 0.45), ecart=0.085), a + 0.10, 0.62)
    for i, (t, nm) in enumerate(((2.95, "F6"), (3.12, "Bb6"), (3.34, "F7"))):                  # les dernières lueurs montent
        out(ampoule(3390 + i, hz(nm), 0.3, 0.045, 0.3, 0.2), t, 0.10 - 0.02 * i)
    return out


# ============================================================ NIVEAUX (référence de chaque rôle) ET MASTERING
PIECE_ARME = (0.35, 0.055, 0.08, 280, 5000)      # l'arme tenue près de soi, matière feutrée
PIECE_NUIT = (0.8, 0.14, 0.12, 180, 4300)        # l'air de la nuit : court, sombre
PIECE_REINE = (1.1, 0.21, 0.16, 150, 4000)       # la Reine : plus grand, toujours sombre

NIVEAUX = {
    "MQ_Tir_Couche": dict(crete=-8.0, cible=("r150", -18.9), piece=(0.4, 0.06, 0.07, 280, 5000), queue=0.12, drive_max=4.0, pointes=3.5,
                          ref="8 dB sous une détonation normalisée : WF / RQ / HQ / DL / RK_Tir_Couche (RMS150 -18,9 / -19,0 / -18,9 / -18,9 / -18,9)"),
    "MQ_Tir_Meca": dict(pointes=2.0, crete=-1.0, cible=("r150", -17.1), piece=PIECE_ARME, queue=0.02, drive_max=3.0,
                        ref="WF / RQ / HQ / DL / RK_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1 / -17,3 / -17,1)"),
    "MQ_Vide": dict(crete=-1.0, cible=("r150", -20.2), piece=PIECE_ARME, queue=0.04, drive_max=3.0,
                    ref="WF / RQ / DL / RK_Vide (RMS150 -20,2)"),
    "MQ_Sortie": dict(crete=-1.0, cible=("sonie", -19.8), piece=PIECE_ARME, queue=0.05, ref="WF / RQ / DL / RK_Sortie (sonie -19,9 / -19,8 / -19,8 / -19,8)"),
    "MQ_Recharge": dict(crete=-1.0, cible=("sonie", -22.7), piece=PIECE_ARME, queue=0.03, ref="WF / RQ / DL / RK_Recharge (sonie -22,8 / -22,6 / -22,7 / -22,6)"),
    "MQ_Inspect": dict(crete=-2.0, cible=("sonie", -18.9), piece=PIECE_NUIT, queue=0.12, drive_max=5.0, ref="WF / WG / DL / RK_Inspect (sonie -18,9 / -19,0 / -18,8 / -19,0)"),
    "MQ_Attente_Toilette": dict(crete=-2.0, cible=("sonie", -20.8), piece=PIECE_ARME, queue=0.08, ref="DL_Attente_Libellule / RQ_Attente_Lame / RK_Attente_Balance (sonie -20,8 / -20,7 / -20,4)"),
    "MQ_Attente_Visiteuse": dict(crete=-2.0, cible=("sonie", -20.8), piece=PIECE_NUIT, queue=0.10, ref="DL_Attente_Libellule / RQ_Attente_Lame / RK_Attente_Balance (sonie -20,8 / -20,7 / -20,4)"),
    "MQ_Kill_1": dict(presence=1.5, pointes=2.0, crete=-3.0, cible=("s400", -13.7), piece=PIECE_NUIT, queue=0.10, hp=42.0, satur=1.0, drive_max=4.0, ref="RK_Kill_1 (s400 -13,3), un poil dessous ; DL -13,6"),
    "MQ_Kill_2": dict(presence=1.5, pointes=3.0, crete=-2.4, cible=("s400", -12.2), piece=PIECE_NUIT, queue=0.10, hp=42.0, satur=1.0, drive_max=4.0, ref="RK_Kill_2 (s400 -11,8), un poil dessous ; DL -11,4"),
    "MQ_Kill_3": dict(presence=1.5, pointes=3.5, crete=-1.8, cible=("s400", -10.8), piece=PIECE_NUIT, queue=0.12, hp=42.0, satur=1.1, drive_max=4.0, ref="RK_Kill_3 (s400 -10,4), un poil dessous ; DL -10,0"),
    "MQ_Kill_4": dict(presence=1.5, pointes=3.0, crete=-1.4, cible=("s400", -10.3), piece=PIECE_NUIT, queue=0.14, hp=40.0, satur=1.1, drive_max=4.0, ref="RK_Kill_4 (s400 -10,2), un poil dessous ; DL -8,7"),
    "MQ_Kill_5": dict(presence=1.5, pointes=1.6, crete=-1.0, cible=("s400", -8.9), piece=PIECE_NUIT, queue=0.25, hp=38.0, satur=1.1, drive_max=4.0, ref="RK_Kill_5 (s400 -8,7), un poil dessous ; DL -7,8"),
    "MQ_Finisher": dict(pointes=1.5, crete=-1.0, cible=("sonie", -17.8), piece=PIECE_NUIT, queue=0.15, hp=36.0, satur=1.1, drive_max=4.0, ref="RK_Finisher (sonie -17,5), un poil dessous ; DL -17,5"),
    "MQ_Finisher_Special": dict(pointes=2.0, crete=-1.0, cible=("sonie", -16.9), piece=PIECE_REINE, queue=0.25, hp=34.0, satur=1.1, drive_max=4.0, ref="RK_Finisher_Special (sonie -16,6), un poil dessous ; DL -16,5"),
}
DRIVE = {}


def finaliser(m, nom, crete=-1.0, cible=None, piece=PIECE_ARME, queue=0.03, satur=0.8, drive_max=4.0, ref="", hp=32.0, presence=0.0, pointes=0.0):
    """Petite pièce sombre, passe-haut, présence (étagère au-dessus de 1,3 kHz), rien au-dessus de 9 kHz, limiteur à anticipation si besoin
    pour atteindre la cible (plafonné), mastering de bs (saturation douce, crête, 0,2 ms de montée, fondu de fin). Au-dessus : on baisse."""
    graine(9000 + sum(map(ord, nom)))
    out = ws.reverb(m.x, *piece) if piece else m.x
    coupe = getattr(m, "coupe", None)
    t = np.arange(len(out)) / SR
    if coupe:                                                                                  # le vrai silence du Spécial
        t0, t1, xa = coupe
        out = out + ws.reverb(xa, *piece) * np.clip((t0 - 0.002 - t) / 0.030, 0, 1) ** 1.5
    x = bande(out - np.mean(out), hp, SR / 2, 0.25)
    if presence:
        x = dl.etagere_haute(x, 1300.0, presence)
    x = norm(bs.adoucir(x))
    if pointes:
        x = norm(dl.arrondi(x, pointes))

    def essai(gdb):
        y = bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
        if coupe:
            y = y * np.where((t >= t0) & (t < t1 - 0.0004), 0.0, 1.0)
        return y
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


SONS = {"MQ_Tir_Couche": tir_couche, "MQ_Tir_Meca": tir_meca, "MQ_Vide": vide, "MQ_Sortie": sortie, "MQ_Recharge": recharge, "MQ_Inspect": inspect,
        "MQ_Attente_Toilette": attente_toilette, "MQ_Attente_Visiteuse": attente_visiteuse, "MQ_Kill_1": lambda: kill(1), "MQ_Kill_2": lambda: kill(2),
        "MQ_Kill_3": lambda: kill(3), "MQ_Kill_4": lambda: kill(4), "MQ_Kill_5": lambda: kill(5), "MQ_Finisher": finisher,
        "MQ_Finisher_Special": finisher_special}
DUREES = {"MQ_Tir_Couche": 0.70, "MQ_Tir_Meca": 0.20, "MQ_Vide": 0.32, "MQ_Sortie": 0.85, "MQ_Recharge": 2.00, "MQ_Inspect": 4.40, "MQ_Attente_Toilette": 2.30,
          "MQ_Attente_Visiteuse": 2.60, "MQ_Kill_1": 0.70, "MQ_Kill_2": 0.80, "MQ_Kill_3": 1.00, "MQ_Kill_4": 1.30, "MQ_Kill_5": 2.20, "MQ_Finisher": 2.60,
          "MQ_Finisher_Special": 3.80}


# ============================================================ MESURES (dans les .wav finis)
# A : attaque (à l'aveugle + bs.attaque dans la bande)   Z : zone (début / max / fin, seuil 25 %)
A, Z = dl.A, dl.Z


def evenements():
    E = {}
    E["MQ_Tir_Couche"] = [A("le dard frappe (poser la détonation ici)", 0.0, None), Z("éclat de verre", *TIR["verre"], (1700, 8000), 0.0),
                          Z("froissement d'ailes grave qui retombe", *TIR["ailes"], (150, 1200), 0.0)]
    E["MQ_Tir_Meca"] = [A("mécanique fine", 0.0, CLIC), A("le chien se réarme", TIR["arme"], CLIC, True, 0.010, 0.010, False)]
    E["MQ_Vide"] = [A("clic sec et creux", 0.0, CLIC), A("le verre vide tinte à peine", VIDE["verre"], (900, 4000), True, 0.010, 0.010, False)]
    S = SORTIE_T
    E["MQ_Sortie"] = [Z("glissement souple (air et soie)", *S["glisse"], SOIE, 0.0), A("calée en main", S["cale"], None),
                      A("les ailes s'ouvrent", S["ailes"][0], SOIE, False, 0.010, 0.012, False), Z("ailes : un seul souffle", *S["ailes"], (200, 1500), 0.0),
                      A("chien armé", S["chien"], CLIC, True, 0.010, 0.010, False)]
    Q = RECH
    ev = [A("loquet fin, le barillet bascule", Q["loquet"], CLIC), A("les douilles s'évaporent", Q["brume"][0], (900, 6000)), Z("brume et verre fin", *Q["brume"], (700, 6000), 0.0)]
    ev += [A("ampoule %d (%s)" % (i + 1, nm), t, CLIC, True, 0.010, 0.010, False) for i, (t, nm) in enumerate(zip(Q["ampoules"], AMPOULES))]
    ev += [A("CLAC du barillet", Q["ferme"], CLIC), A("frisson d'ailes", Q["frisson"][0], SOIE), Z("frisson d'ailes", *Q["frisson"], (200, 1500), 0.0),
           A("chien armé", Q["chien"], CLIC, True, 0.010, 0.010, False), A("un battement de cœur : prêt", Q["pret"], BAS, True, 0.012, 0.015, False)]
    E["MQ_Recharge"] = ev
    I = INSP
    ev = [Z("on lève l'arme (soie, métal)", *I["leve"], SOIE, 0.0)]
    ev += [A("cran %d + ampoule %s" % (i + 1, nm), t, CLIC, i in (0, 5), 0.010, 0.010, False) for i, (t, nm) in enumerate(zip(I["crans"], AMPOULES))]
    ev += [A("LES AILES SE DÉPLOIENT", I["deploie"][0], SOIE, True, 0.012, 0.015, False), Z("grand souffle soyeux", *I["deploie"], (250, 3000), 0.0),
           Z("petits passages d'insectes", *I["insectes"], (600, 4000), 0.0),
           A("elles se recouchent", I["recouche"], SOIE, True, 0.012, 0.015, False), A("la gorgée remonte le canon", I["gorgee"][0], (180, 1200), True, 0.012, 0.030, False),
           Z("la gorgée remonte le canon", *I["gorgee"], (200, 3000), 0.0), A("elle arrive (verre)", I["gorgee"][1], CLIC, True, 0.010, 0.010, False),
           Z("un tour autour du doigt (souffle rond)", *I["tour"], (200, 2500), 0.0), A("cran de métal au milieu", I["cran"], CLIC, True, 0.010, 0.010, False),
           A("l'arme revient dans la paume", I["paume"], None, True, 0.010, 0.010, False), A("dernier frisson", I["frisson"][0], SOIE, True, 0.012, 0.015, False),
           Z("dernier frisson", *I["frisson"], (200, 1500), 0.0), A("calée", I["cale"], None)]
    E["MQ_Inspect"] = ev
    B = TOIL
    ev = [A("les pattes se frottent", B["pattes"][0], (900, 6000)), Z("chitine, petits grains secs", *B["pattes"], (900, 6000), 0.0)]
    for i, (a, b) in enumerate(B["frissons"]):
        ev += [A("frisson d'ailes %d" % (i + 1), a, SOIE), Z("frisson d'ailes %d" % (i + 1), a, b, (200, 1500), 0.0)]
    E["MQ_Attente_Toilette"] = ev + [A("calée", B["cale"], None)]
    B = VISI
    E["MQ_Attente_Visiteuse"] = [Z("un insecte approche, de loin à près", *B["approche"], (400, 4000), 0.0), A("il se pose (tac de verre)", B["pose"], CLIC),
                                 A("il bat des ailes", B["bat"][0], (500, 4000)), Z("il bat des ailes", *B["bat"], (500, 4000), 0.0),
                                 A("l'arme répond, plus grave", B["repond"][0], (150, 1200), True, 0.012, 0.015, False), Z("l'arme répond", *B["repond"], (150, 1200), 0.0),
                                 A("il se dissout en étincelle", B["dissout"][0], (350, 4000), True, 0.012, 0.020), Z("étincelle", *B["dissout"], (400, 6000), 0.0)]
    for nk in range(1, 6):
        K = KILL[nk]
        ev = [A("LE KILL (dard)", 0.0, None)]
        ev += [A("tintement %d (%s)" % (i + 1, nm), t, CLIC, False, 0.010, 0.010, False) for i, (t, nm) in enumerate(K.get("verres", ()))]
        if nk < 5:
            ev.append(Z("gorgée qui monte", *K["gorgee"][:2], (180, 1500), 0.0))
        else:
            ev += [Z("montée de sérum", *K["gorgee"][:2], (180, 1500), 0.0), A("LES AILES S'OUVRENT EN GRAND", K["ouvre"], None, True, 0.010, 0.012, False)]
        if "frisson" in K:
            ev.append(Z("frisson d'ailes", *K["frisson"], (200, 1500), 0.0))
        ev += [A("cœur %d" % (i + 1), t, BAS, nk == 5, 0.012, 0.015, False) for i, t in enumerate(K.get("coeur", ()))]
        E["MQ_Kill_%d" % nk] = ev
    F = FIN
    ev = [A("piqûre", F["piqure"], None), Z("l'essaim arrive en spirale", *F["spirale"], (400, 4000), 0.0)]
    ev += [A("tac %d" % (i + 1), t, (2000, None), False, 0.008, 0.008, False) for i, t in enumerate(FIN_TACS)]
    ev += [Z("ils boivent (sérum qui monte)", *F["boivent"], (120, 1500), 0.0)]
    ev += [A("cœur %d" % (i + 1), t, BAS, True, 0.012, 0.015, False) for i, t in enumerate(F["coeur"])]
    ev += [Z("aspiration", *F["aspire"], (300, 4000), 0.0), A("ÉCLATEMENT", F["eclat"], None), Z("la nuée s'éloigne", *F["part"], (400, 4000), 0.0)]
    E["MQ_Finisher"] = ev
    F = FIN_S
    ev = [Z("l'essaim se rassemble (grave + soie)", *F["rassemble"], None, 0.0)]
    ev += [A("patte %d" % (i + 1), t, CLIC, True, 0.010, 0.010, False) for i, t in enumerate(F["pattes"])]
    ev += [A("l'aiguille de lumière", F["aiguille"], CLIC, True, 0.010, 0.012, False)]
    ev += [A("gorgée %d + cœur" % (i + 1), t, BAS, True, 0.012, 0.015, False) for i, t in enumerate(F["gorgees"])]
    ev += [A("UN BATTEMENT D'AILES, éclatement", F["battement"], None), Z("la nuée monte et s'éteint", *F["monte"], (400, 4000), 0.0)]
    E["MQ_Finisher_Special"] = ev
    return E


DESCRIPTIONS = {
    "MQ_Tir_Couche": "Se pose SOUS la détonation : le dard (claquement fin + grave court), un éclat de verre très bref, un froissement d'ailes grave qui retombe.",
    "MQ_Tir_Meca": "Le chien s'abat et le barillet indexe (2,5 ms) : acier noir, rubis, coque laquée ; à 0,120 le chien se réarme.",
    "MQ_Vide": "Clic sec et creux (la chambre vide répond), puis une ampoule vide tinte à peine.",
    "MQ_Sortie": "Deux vagues d'air et de soie (courbe en S), choc plein en main, les ailes s'ouvrent et se ferment d'un seul souffle, chien armé, deux ampoules répondent tout bas.",
    "MQ_Recharge": "Loquet fin, les douilles s'évaporent (brume + six verres qui descendent), six perles de sérum qui montent et six ampoules (ré b mi b fa sol b la b si b), CLAC, "
                   "frisson d'ailes, chien armé, un battement de cœur.",
    "MQ_Inspect": "Soie et métal, six crans qui ralentissent (chaque ampoule a la même note qu'à la recharge), grand déploiement des ailes + accord de verre si b ré b fa, trois insectes, les "
                  "ailes se recouchent, la gorgée remonte le canon, tour du doigt, paume, dernier frisson, calée.",
    "MQ_Attente_Toilette": "Pattes qui se frottent (six allers et retours de grains secs), deux frissons d'ailes, calée.",
    "MQ_Attente_Visiteuse": "Un insecte approche en trois élans, se pose (tac de verre), bat des ailes, l'arme répond plus grave, il se dissout en étincelle.",
    "MQ_Kill_1": "Le dard + une gorgée brève (si b -> fa).",
    "MQ_Kill_2": "Le dard + une gorgée plus longue (la b -> la b, deux octaves) + un frisson d'ailes.",
    "MQ_Kill_3": "Le dard, deux tintements (ré b, fa), la gorgée (si b -> si b), le premier battement de cœur.",
    "MQ_Kill_4": "Le dard, trois tintements qui montent (ré b, fa, la b), la gorgée, un frisson large (les ailes à la quinte), deux battements de cœur reliés par un fil de verre tendu (la b, ré b).",
    "MQ_Kill_5": "GORGÉE PLEINE : dard énorme, montée de sérum, ailes qui s'ouvrent en grand (0,18), cœur puissant (0,45 et 0,62), accord si b - fa (grave, verre, ailes).",
    "MQ_Finisher": "LAST BITE : piqûre + souffle coupé, l'essaim en spirale et douze tacs de plus en plus serrés, ils boivent (sérum, deux battements de cœur), aspiration, ÉCLATEMENT sur si b - fa, la "
                   "nuée s'éloigne.",
    "MQ_Finisher_Special": "THE QUEEN : l'essaim se rassemble, six pattes se posent, l'aiguille de lumière, trois gorgées de plus en plus profondes sur trois battements de cœur, VRAI SILENCE, un "
                           "battement d'ailes gigantesque sur si b - fa, la nuée monte et s'éteint.",
}


def glissante(x, fen=0.4):
    k = N(fen)
    return sonie(x) if len(x) <= k else max(sonie(x[i:i + k]) for i in range(0, len(x) - k + 1, N(0.05)))


def surface(x):
    """Surface sonore : trames de 50 ms x tiers d'octave (100 Hz-9 kHz) au-dessus de -50 dBFS, en secondes de spectre plein (20 bandes = 1).
    Contrairement à la richesse sur 16, elle ne plafonne pas : elle compte aussi combien de temps le son reste plein."""
    k = N(0.05)
    f = np.fft.rfftfreq(k, 1 / SR)
    b = 100 * 2 ** (np.arange(0, 21) / 3)
    m = 0
    for i in range(0, len(x) - k + 1, k):
        X = np.abs(np.fft.rfft(x[i:i + k] * np.hanning(k))) ** 2 * 2 / (k * np.sum(np.hanning(k) ** 2))
        m += sum(X[(f >= u) & (f < v)].sum() > 10 ** (-50 / 10) for u, v in zip(b[:-1], b[1:]))
    return m * 0.05 / 20


def moustique_agacant(x):
    """Le test du contrat §5. Trames de 93 ms au pas de 10 ms. Une RAIE = 1/6 d'octave dont le centre est entre 300 et 800 Hz.
    1) littéral : durée la plus longue où une raie (n'importe laquelle, même si elle bouge) dépasse TOUT LE RESTE du spectre de 6 dB ;
    2) sévère : durée la plus longue où une même raie dépasse de 6 dB la moyenne de ses voisines (une octave de chaque côté) ET reste à moins
       de 20 dB du son entier (donc audible), à un demi-ton près. Renvoie (durée 1, pire écart, durée 2)."""
    F, H = 4096, 441
    xp = np.concatenate([np.zeros(F // 2), x, np.zeros(F // 2)])
    n = (len(xp) - F) // H
    S = np.abs(np.fft.rfft(np.stack([xp[i * H:i * H + F] for i in range(n)]) * np.hanning(F), axis=1)) ** 2
    f = np.fft.rfftfreq(F, 1 / SR)
    c = 300 * 2 ** np.arange(0, np.log2(800 / 300) + 1e-9, 1 / 12)
    E = np.stack([S[:, (f >= q * 2 ** (-1 / 12)) & (f < q * 2 ** (1 / 12))].sum(1) for q in c], 1)
    vo = np.stack([S[:, ((f >= q / 2) & (f < q * 2 ** (-1 / 12))) | ((f >= q * 2 ** (1 / 12)) & (f < 2 * q))].sum(1) / 11.0 for q in c], 1)      # 11 bandes d'1/6 d'octave
    tot = S.sum(1)
    actif = tot > tot.max() * 1e-5
    e1 = 10 * np.log10((E.max(1) + 1e-12) / (tot - E.max(1) + 1e-12))
    v1 = actif & (e1 > 6)
    glob = 10 * np.log10(E + 1e-12) - 10 * np.log10(np.mean(tot) + 1e-12)
    v2 = (10 * np.log10((E + 1e-12) / (vo + 1e-12)) > 6) & (glob > -20)

    def course(v):
        m = k = 0
        for q in v:
            k = k + 1 if q else 0
            m = max(m, k)
        return m * H / SR
    v2l = v2 | np.pad(v2, ((0, 0), (1, 0)))[:, :-1] | np.pad(v2, ((0, 0), (0, 1)))[:, 1:]
    return course(v1), float(np.max(e1[actif])), max(course(v2l[:, j]) for j in range(len(c)))


def battement_continu(x):
    """Durée la plus longue où l'on entend battre à 45-110 Hz sans interruption : profondeur de modulation (45-110 Hz) de l'enveloppe du
    souffle (200-3000 Hz) au-dessus de 25 %, et souffle à moins de 26 dB de son maximum (trames de 60 ms)."""
    e = env_bande(x, (200, 3000))
    m = bande(e, 45, 110, 0.10)
    k = N(0.06)
    w = np.ones(k) / k
    niv = np.convolve(e, w, mode="same")
    pro = np.sqrt(np.convolve(m ** 2, w, mode="same")) * 1.414 / (niv + 1e-9)
    v = (pro > 0.25) & (niv > niv.max() * 10 ** (-26 / 20))
    b = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(int), [0]])))
    return max((b[1::2] - b[::2]) / SR) if len(b) else 0.0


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


def silence_special(x):
    a, b = FIN_S["silence"]
    return db(np.max(np.abs(x[N(a + 0.002):N(b - 0.002)])))


def ecrire_sons_md():
    L = ["# Sons du Sheriff « MOSQUITO » : audio/moustique/moustique_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a écoutés.**",
         "Instants en secondes depuis le début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini de deux façons : « à",
         "l'aveugle » (détecteur du Dawnlotus, qui ne connaît pas les instants demandés, mêmes réglages partout, lit ~2 ms trop tôt ; on prend",
         "l'attaque la plus proche) et « dans sa bande » (bs.attaque, ne cherche qu'à ±10-15 ms : écart borné d'avance, à ne pas prendre comme",
         "preuve). Zones : début / maximum / fin de l'énergie (seuil 25 %) à l'intérieur de la fenêtre demandée. « Repère interne » = pas un moment",
         "du contrat. Sonie = pondération K simplifiée (comme les autres skins) ; s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ;",
         "richesse = tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort (sur 16) : elle plafonne ; surface sonore = trames de 50 ms x tiers",
         "d'octave (100 Hz-9 kHz) au-dessus de -50 dBFS, en secondes de spectre plein.", ""]
    ks = [os.path.join(SORTIE, "MQ_Kill_%d.wav" % k) for k in range(1, 6)]
    if all(os.path.exists(p) for p in ks):
        xs = [bs.lire_wav(p) for p in ks]
        rk = [os.path.join(AUDIO, "reckoning", "RK_Kill_%d.wav" % k) for k in range(1, 6)]
        L += ["## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("durée (s)", lambda x: "%.1f" % (len(x) / SR)), ("crête (dBFS)", lambda x: "%.1f" % ws.stats(x)[0]), ("RMS (dBFS)", lambda x: "%.1f" % ws.stats(x)[1]),
                        ("sonie s400", lambda x: "%.1f" % sonie(x[:N(0.4)])), ("sonie, pointe", lambda x: "%.1f" % glissante(x)), ("sonie du fichier", lambda x: "%.1f" % sonie(x)),
                        ("énergie totale (dB)", lambda x: "%.1f" % (10 * np.log10(np.sum(x ** 2) / SR))), ("richesse (/16)", lambda x: "%d" % richesse(x)), ("surface sonore (s de spectre plein)", lambda x: "%.2f" % surface(x))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(x) for x in xs)))
        if all(os.path.exists(p) for p in rk):
            L.append("| Reckoning, s400 | %s |" % " | ".join("%.1f" % sonie(bs.lire_wav(p)[:N(0.4)]) for p in rk))
        L.append("")
    L += ["## Pour caler et équilibrer",
          "- **Tir** : lancer la détonation, MQ_Tir_Couche et MQ_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation normalisée : même",
          "  Volume que la détonation. La mécanique : même Volume que les autres *_Tir_Meca.",
          "- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).",
          "- **Finishers, gestes** : même Volume que ceux du Reckoning et du Dawnlotus.", ""]
    i_ctrl = len(L)
    ecarts, agac, hasard = [], [], []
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
        a1, pire, a2 = moustique_agacant(x)
        bc = battement_continu(x)
        agac.append((nom, a1, pire, a2, bc))
        L.append("  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant %.2f s au plus (pire écart %+.1f dB) ; raie fixe qui dépasse ses voisines : %.2f s ; battement continu : %.2f s"
                 % (a1, pire, a2, bc))
        if nom == "MQ_Finisher_Special":
            v = silence_special(x)
            L.append("  - vrai silence %.2f -> %.2f s : crête **%s** (demandé ≤ -45 dBFS)" % (*FIN_S["silence"], "< -96 dBFS" if v < -96 else "%.1f dBFS" % v))
        L.append("")
        tp = dl.attaques_aveugles(x)
        rd = np.random.default_rng(1).uniform(0, len(x) / SR, 2000)
        hasard.append(np.mean(np.abs(tp[None] - rd[:, None]).min(1) <= 0.010))
    ct = [abs(ta - t) for _, _, t, ta, _, c_ in ecarts if c_]
    if ct:
        L[i_ctrl:i_ctrl] = ["**Contrôle à l'aveugle** : %d / %d attaques du contrat à ±10 ms (pire écart %.0f ms). Témoin : un instant pris au hasard tomberait à ±10 ms d'une"
                            % (sum(e <= 0.010 for e in ct), len(ct), 1000 * max(ct)),
                            "attaque dans %.0f %% des cas (sons denses : jusqu'à %.0f %%)." % (100 * np.mean(hasard), 100 * max(hasard)), "",
                            "**Moustique agaçant** (contrat §5 : rien de tenu plus de 0,5 s entre 300 et 800 Hz qui dépasse le reste de 6 dB) : pire cas %.2f s, pire écart instantané %+.1f dB (%s). Battement d'ailes le plus long : %.2f s (%s)."
                            % (max(a[1] for a in agac), max(a[2] for a in agac), max(agac, key=lambda a: a[2])[0], max(a[4] for a in agac), max(agac, key=lambda a: a[4])[0]), ""]
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts, agac


def image(x, chemin, marques=(), Lg=1400):
    """Enveloppe (haut) + spectrogramme log 40 Hz-12 kHz (bas ; fenêtre longue sous 500 Hz, courte au-dessus) ; traits clairs = moments."""
    H1, H2 = 150, 360
    img = np.zeros((H1 + H2, Lg, 3))
    n = len(x)
    for i, c in enumerate(np.array_split(np.abs(x), Lg)):
        a = int(min(1, c.max()) * (H1 / 2 - 2))
        r = int(min(1, np.sqrt(np.mean(c ** 2))) * (H1 / 2 - 2))
        img[H1 // 2 - a:H1 // 2 + a + 1, i] = (150, 30, 60)
        img[H1 // 2 - r:H1 // 2 + r + 1, i] = (255, 150, 160)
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
            img[lig, i] = np.stack([v ** 0.9 * 255, v ** 2.6 * 225, 40 * (1 - v) + v ** 1.1 * 165], 1)
    for k in range(int(n / SR * 10) + 1):
        xk = int(k * 0.1 * SR / n * Lg)
        if xk < Lg:
            img[H1 - (26 if k % 10 == 0 else 10):H1, xk] = (170, 120, 255)
    for q in (100, 300, 800, 2000, 5000):                                      # repères de fréquence (300 et 800 : la zone du « bzzz »)
        y = H1 + int(round(np.log(12000 / q) / np.log(12000 / 40) * (H2 - 1)))
        img[y, ::14] = (120, 220, 200)
    for t in marques:
        xk = int(t * SR / n * Lg)
        if xk < Lg:
            img[:H1:2, xk] = (225, 230, 240)
            img[H1::4, xk] = (225, 230, 240)
    ws.ecrire_png(chemin, img)


# ============================================================ CONTRÔLES (--verif)
def tiers(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    b = 50 * 2 ** (np.arange(0, 24) / 3)
    e = 10 * np.log10(np.array([X[(f >= p) & (f < q)].sum() for p, q in zip(b[:-1], b[1:])]) / X.sum() + 1e-6)
    return e


def verif():
    print("== bords, continu, aigus")
    for nom in SONS:
        x = bs.lire_wav(os.path.join(SORTIE, nom + ".wav"))
        X = np.abs(np.fft.rfft(x)) ** 2
        f = np.fft.rfftfreq(len(x), 1 / SR)
        print("%-22s 1er %.4f dernier %.4f continu %+.5f > 9 kHz %.3f %% > 10 kHz %.4f %% durée %.3f (demandé %.2f)"
              % (nom, x[0], x[-1], x.mean(), 100 * X[f > 9000].sum() / X.sum(), 100 * X[f > 10000].sum() / X.sum(), len(x) / SR, DUREES[nom]))
    print("== écart moyen de couleur (dB, tiers d'octave 50 Hz-10 kHz) avec les autres skins, même rôle")
    roles = {"Tir_Couche": 1, "Tir_Meca": 1, "Vide": 1, "Sortie": 1, "Recharge": 1, "Inspect": 1, "Kill_1": 1, "Kill_2": 1, "Kill_3": 1, "Kill_4": 1, "Kill_5": 1, "Finisher": 1, "Finisher_Special": 1}
    for role in roles:
        a = tiers(bs.lire_wav(os.path.join(SORTIE, "MQ_%s.wav" % role)))
        s = []
        es = {}
        for d_, p in (("dawnlotus", "DL"), ("requiem", "RQ"), ("reckoning", "RK")):
            q = os.path.join(AUDIO, d_, "%s_%s.wav" % (p, role))
            if os.path.exists(q):
                es[p] = np.maximum(tiers(bs.lire_wav(q)), -45)
                s.append("%s %.1f" % (p, np.sqrt(np.mean((np.maximum(a, -45) - es[p]) ** 2))))
        k = list(es)
        s.append("   (entre eux : %s)" % " ".join("%s-%s %.1f" % (k[i], k[j], np.sqrt(np.mean((es[k[i]] - es[k[j]]) ** 2))) for i in range(len(k)) for j in range(i)))
        print("%-18s %s" % (role, "  ".join(s)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    noms = [a for a in args if a in SONS] or ([] if ("--md" in args or "--verif" in args) else list(SONS))
    for nom in noms:
        p = {k: v for k, v in NIVEAUX[nom].items()}
        m = SONS[nom]()
        x = finaliser(m, nom, **p)
        assert len(x) == N(DUREES[nom]), (nom, len(x) / SR)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ev = evenements().get(nom, [])
        image(x, os.path.join(SORTIE, nom + ".png"), [e[2] for e in ev if e[0] == "A" and e[4]] + [t for e in ev if e[0] == "Z" for t in (e[2], e[3])])
        c, r, r150 = ws.stats(x)
        h8, h10, centre, bas = diagnostic(x)
        print("%-21s %.2fs crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f pointe %5.1f rich %2d centre %4d <200 %2.0f%% >8k %.2f%% lim %.1f"
              % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), glissante(x), richesse(x), centre, bas, h8, DRIVE[nom]), flush=True)
        if "--couches" in args:
            print(m.rapport(), flush=True)
    if "--sans-md" not in args and (noms or "--md" in args):
        ec, ag = ecrire_sons_md()
        for nom, lib, t, ta, tm, contrat in ec:
            if abs(ta - t) > 0.010 or abs(tm - t) > 0.010:
                print("  /!\\ %s : %s demandé %.3f, à l'aveugle %.3f, dans sa bande %.3f%s" % (nom, lib, t, ta, tm, "" if contrat else " [interne]"))
        for nom, a1, pire, a2, bc in ag:
            print("  %-22s agaçant %.2f s (pire %+.1f dB) ; raie fixe %.2f s ; battement continu %.2f s" % (nom, a1, pire, a2, bc))
        print("SONS.md écrit.")
    if "--verif" in args:
        verif()
