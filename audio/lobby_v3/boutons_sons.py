# -*- coding: utf-8 -*-
"""
SIX SHOTS (« SixShot Revolvers ») — LOBBY v3 : les SONS DES BOUTONS du lobby (survol de la souris + clic, + un son
« onglet » et un son « retour / fermer »). Fabriqués ici, de zéro : synthèse numpy faite maison, aucun enregistrement,
aucun son repris d'un jeu, d'un clip ou d'un artiste. Contrat : docs/lobby_v3/CONTRAT_SONS_V3.md.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/lobby_v3/boutons_sons.py [--famille NOM]

Sortie :
  - audio/lobby_v3/boutons/essais/ : les 5 FAMILLES essayées (Fx_<Famille>_Survol / _Clic / _Onglet / _Retour, .wav +
    .png) + planche_familles.png (une ligne par famille ; colonnes : survol, clic, onglet, retour) ;
  - audio/lobby_v3/boutons/ : la famille GARDÉE (FAMILLE_GARDEE, ou --famille NOM) en fichiers à envoyer sur Roblox :
    BTN_Survol_1..2, BTN_Clic_1..3, BTN_Onglet_1, BTN_Retour_1 (.wav 44,1 kHz 16 bits mono + .png) ;
  - audio/lobby_v3/boutons/SONS.md : toutes les mesures (réécrit à chaque lancement).

Outils : audio/lobby_sons.py (lb) importé tel quel par son chemin (jamais modifié), et à travers lui les outils de
watergun (ws), basique (bs) et hollyquill (hq) : cloches cristallines, glockenspiel, boîte à musique, marimba, chocs,
réverbération courte, limiteur à anticipation, sonie M400 (la même mesure que les sons LB_ du lobby).

Les 5 familles (chacune : survol, clic, onglet, retour) :
  F1 Bulle        : bulle d'eau stylisée (« plip » / « bloop » dont la hauteur grimpe) ;
  F2 Cristal      : petite cloche de verre et glockenspiel (« tic » cristallin / « pling » à deux notes) ;
  F3 Bois         : marimba et boîte à musique (« tok » de bois feutré / « plong » rond) ;
  F4 Gomme        : synthé doux (« pop » feutré / « boup » FM qui s'arrondit + petit poids grave) ;
  F5 BulleCristal : le corps de la bulle (le « bloop » qui monte) + l'étincelle de la cloche du lobby.
Règles de timbre (public jeune, entendu des centaines de fois) :
  - RÉ MAJEUR (ré fa# la, la signature du lobby) ; attaque arrondie (1-2 ms), jamais un clic sec ;
  - rien au-dessus de ~9 kHz, rien sous 70 Hz (petits haut-parleurs) ; pas de saturation (gain + limiteur doux) ;
  - le SURVOL monte en hauteur dans le jeu (PlaybackSpeed jusqu'à x1,68, la 6te majeure) : son fichier ne contient
    rien au-dessus de 5,3 kHz (5,3 x 1,68 = 8,9 kHz) ;
  - niveaux (sonie M400, comme les LB_) : survol -26, onglet -21,5, retour -21, clic -18 ; tous se jouent au même
    Volume que les LB_ (0,6 x volume des effets) : la hiérarchie est DANS les fichiers.
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans audio/__pycache__
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))            # audio/lobby_v3
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("lobby_sons", os.path.join(AUDIO, "lobby_sons.py"))
lb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lb)
hq, bs, ws = lb.hq, lb.bs, lb.ws                             # les mêmes modules d'outils (même hasard)

SR = ws.SR
N, poser, bande, bruit, norm, f_ = hq.N, ws.poser, ws.bande, ws.bruit, bs.norm, lb.f_

SORTIE = os.path.join(ICI, "boutons")
ESSAIS = os.path.join(SORTIE, "essais")
os.makedirs(ESSAIS, exist_ok=True)

FAMILLE_GARDEE = "BulleCristal"

# niveaux (sonie M400 maximale, pondération K, 400 ms glissantes : lb.m400)
CIBLES = {"Survol": -26.0, "Onglet": -21.5, "Retour": -21.0, "Clic": -18.0}
CRETE = 10 ** (-1.0 / 20)                # crête max -1 dBFS
LP_SURVOL = 5300.0                       # plafond du survol (x 1,68 au pas le plus haut = 8,9 kHz)
LP = 8500.0                              # plafond des autres
# pièces (réverbération courte de ws : durée, constante, dosage, bande) : on est « tout près », dans l'interface
PIECE_SURVOL = (0.16, 0.025, 0.05, 400, 5000)
PIECE_CLIC = (0.32, 0.055, 0.09, 350, 7500)
# pas du glissando du survol (demi-tons, gamme pentatonique de ré : ré mi fa# la si), aller-retour
PAS_SURVOL = (0, 2, 4, 7, 9)
# survols très rapprochés (balayage rapide) : un peu plus doux en jeu (SonsBoutons.lua : RAPPROCHE / RAPPROCHE_GAIN)
RAPPROCHE, RAPPROCHE_GAIN = 0.09, 0.75
# l'étincelle du clic change de note d'une variante à l'autre (notes de l'accord de ré) : 3 clics très proches
PLING = ("D7", "A6", "F#6")


def graine(g):
    lb.graine(g)


# ============================================================ OUTILS DE TIMBRE
def glisse(n, f0, f1, tau, derive=0.0):
    """Trajectoire de hauteur : de f0 vers f1 (approche exponentielle de constante tau), puis une petite dérive
    (derive = +6 % sur toute la durée : la bulle qui « chante » en remontant vers la surface)."""
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / tau) if tau > 0 else np.full(n, float(f1))
    if derive:
        f = f * (1 + derive * t / max(t[-1], 1e-6))
    return f


def ton(d, f, harm=((1, 1.0),), att=0.0015, dec=0.05, tenue=0.0, pente=0.6):
    """Note à hauteur fixe ou mobile (f : nombre ou tableau) : harmoniques (rang, poids), chacune s'éteint plus vite
    que la fondamentale (dec / rang^pente) ; attaque en sin² (att s), tenue (s), extinction exponentielle (dec s).
    Une harmonique qui dépasserait 9 kHz n'est pas ajoutée (rien qui siffle, pas de repliement)."""
    n = N(d)
    t = np.arange(n) / SR
    f = np.full(n, float(f)) if np.isscalar(f) else np.asarray(f)[:n]
    ph = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros(n)
    for k, a in harm:
        if k * f.max() > 9000:
            continue
        out += a * np.sin(k * ph) * np.exp(-np.maximum(t - att - tenue, 0) / (dec / k ** pente))
    if att > 0:
        out *= np.where(t < att, np.sin(0.5 * np.pi * np.clip(t / att, 0, 1)) ** 2, 1.0)
    return out


def plip(f, d=0.075, g=1, dec=0.016, depart=0.80, tau=0.006, derive=0.06, air=0.06, h2=0.10, att=0.0012):
    """Petite bulle (« plip ») : la note part de depart x f, rejoint f en ~2 tau et continue de monter un peu (dérive),
    attaque arrondie, extinction rapide ; + un souffle d'air de 4 ms (la bulle qui crève) très discret."""
    graine(g)
    n = N(d)
    x = ton(d, glisse(n, f * depart, f, tau, derive), ((1, 1.0), (2, h2), (3, h2 * 0.3)), att=att, dec=dec)
    if air:
        poser(x, norm(bande(bruit(0.004), 1200, 4500, 0.3) * ws.env(N(0.004), 0.0002, 0.0008)), 0, air)
    return norm(x)


def bloop(f0, f1, d=0.22, g=1, tau=0.010, dec=0.05, tenue=0.008, att=0.002, derive=0.0,
          harm=((1, 1.0), (2, 0.18), (3, 0.05))):
    """« Bloop » : une note ronde dont la hauteur glisse de f0 vers f1 (vers le haut = joyeux, vers le bas = retour)."""
    graine(g)
    return norm(ton(d, glisse(N(d), f0, f1, tau, derive), harm, att=att, dec=dec, tenue=tenue))


def fm_bloop(f0, f1, d, g=1, tau=0.012, ratio=1.0, indice=1.4, tau_i=0.02, dec=0.07, att=0.002, tenue=0.0):
    """« Boup » de synthé doux : sinus modulé en fréquence (porteuse qui glisse de f0 vers f1, modulante = ratio x
    porteuse), indice de modulation qui retombe vite : brillant à l'attaque, puis pur et rond."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(glisse(n, f0, f1, tau)) / SR
    x = np.sin(ph + indice * np.exp(-t / tau_i) * np.sin(ratio * ph))
    e = np.exp(-np.maximum(t - att - tenue, 0) / dec)
    e *= np.where(t < att, np.sin(0.5 * np.pi * np.clip(t / att, 0, 1)) ** 2, 1.0)
    return norm(x * e)


def contact(g, lo=500, hi=2600, dec=0.0018, d=0.02):
    """Le doigt qui touche (un « tk » feutré, médium, très court) : donne la netteté sans piquer."""
    graine(g)
    return bs.mat(lo, hi, dec, d)


def cloche(nm, d, dec, g, brillance=0.8, frappe=0.10, glock_=0.3):
    """La cloche du lobby (lb.note_cloche : cloche cristalline + lame de glockenspiel), sans grave (chaleur 0)."""
    return lb.note_cloche(nm, d, dec, g, brillance, 0.0, frappe, glock_)


# ============================================================ LES 5 FAMILLES
# Chaque fonction renvoie une piste (np.array) qui commence à 0,000 (aucun silence avant l'attaque).
# v = variante (survol : 0-1 ; clic : 0-2 = note de l'étincelle PLING[v]).

# ---- F1 BULLE
def bulle_survol(v=0):
    return plip(f_("D6") * (1 + 0.0035 * v), 0.075, g=101 + v, dec=0.016, h2=0.10 + 0.03 * v)


def bulle_clic(v=0):
    d = 0.22
    out = lb.Mix(d)
    out(bloop(f_("A4"), f_("D6"), d, g=111, tau=0.011, dec=0.055, tenue=0.008), 0, 1.0)            # le « bloop »
    out(bloop(f_("A3"), f_("D5"), d, g=112, tau=0.011, dec=0.035, tenue=0.004,
              harm=((1, 1.0), (2, 0.1))), 0, 0.30)                                                    # corps (octave dessous)
    out(contact(113), 0, 0.08)
    out(plip(f_(PLING[v]) / 2, 0.12, g=114 + v, dec=0.03, depart=0.9, air=0.0), 0.030, 0.22)        # 2e petite bulle
    return out.x


def bulle_onglet(v=0):
    d = 0.13
    out = lb.Mix(d)
    out(bloop(f_("D5"), f_("A5"), d, g=121, tau=0.008, dec=0.032, tenue=0.004), 0, 1.0)
    out(contact(122), 0, 0.06)
    return out.x


def bulle_retour(v=0):
    d = 0.18
    out = lb.Mix(d)
    out(bloop(f_("D6"), f_("A5"), d, g=131, tau=0.022, dec=0.045, tenue=0.006), 0, 1.0)            # le bloop descend
    out(bloop(f_("D5"), f_("A4"), d, g=132, tau=0.022, dec=0.035, harm=((1, 1.0), (2, 0.1))), 0, 0.35)
    out(contact(133, 400, 2000), 0, 0.06)
    return out.x


# ---- F2 CRISTAL
def cristal_survol(v=0):
    f = f_("D6") * (1 + 0.0035 * v)
    x = norm(hq.cloche_cristal(f, 0.075, 0.020, g=201 + v, brillance=0.45, frappe=0.06))
    x = x + 0.5 * hq.glock(f, 0.075, 0.016, g=211 + v, maillet=0.05)
    return norm(x)


def cristal_clic(v=0):
    d = 0.22
    out = lb.Mix(d)
    out(hq.glock(f_("A6"), 0.15, 0.05, g=221, maillet=0.08), 0, 0.35)                                # « pi- »
    out(cloche(PLING[v], d - 0.028, 0.08, 222 + v, 0.75, 0.12, 0.3), 0.028, 1.0)                  # « -ling »
    out(ton(0.15, f_("D5"), ((1, 1.0), (2, 0.1)), att=0.002, dec=0.03), 0.028, 0.15)                # un peu de corps
    return out.x


def cristal_onglet(v=0):
    d = 0.13
    out = lb.Mix(d)
    out(hq.glock(f_("F#6"), d, 0.045, g=231, maillet=0.08), 0, 1.0)
    out(hq.cloche_cristal(f_("F#6"), d, 0.05, g=232, brillance=0.4, frappe=0.05), 0.001, 0.35)
    return out.x


def cristal_retour(v=0):
    d = 0.20
    out = lb.Mix(d)
    out(cloche("A6", 0.12, 0.05, 241, 0.6, 0.08, 0.25), 0, 0.7)
    out(cloche("D6", d - 0.045, 0.07, 242, 0.5, 0.06, 0.2), 0.045, 1.0)
    return out.x


# ---- F3 BOIS
def bois_survol(v=0):
    return lb.marimba(f_("D6") * (1 + 0.0035 * v), 0.075, 0.020, g=301 + v, maillet=0.06)


def bois_clic(v=0):
    d = 0.22
    out = lb.Mix(d)
    out(lb.marimba("A5", 0.15, 0.07, 311, 0.08), 0, 0.5)                                             # « pl- »
    out(lb.marimba("D6", d - 0.026, 0.09, 312, 0.08), 0.026, 1.0)                                    # « -ong »
    out(hq.boite(f_(PLING[v]), d - 0.026, 0.08, g=313 + v), 0.026, 0.22)                             # la lame qui tinte
    return out.x


def bois_onglet(v=0):
    return lb.marimba("F#5", 0.13, 0.06, 321, 0.08)


def bois_retour(v=0):
    d = 0.20
    out = lb.Mix(d)
    out(lb.marimba("A5", 0.15, 0.06, 331, 0.06), 0, 0.8)
    out(lb.marimba("D5", d - 0.05, 0.07, 332, 0.06), 0.05, 1.0)
    return out.x


# ---- F4 GOMME
def gomme_survol(v=0):
    d = 0.065
    out = lb.Mix(d)
    graine(401 + v)
    out(norm(ton(d, glisse(N(d), 700.0, f_("D6") * (1 + 0.0035 * v), 0.004), ((1, 1.0), (2, 0.25)), att=0.001,
                 dec=0.013)), 0, 1.0)
    out(contact(411 + v, 500, 2500, 0.0015), 0, 0.12)
    return out.x


def gomme_clic(v=0):
    d = 0.20
    out = lb.Mix(d)
    out(fm_bloop(f_("D5"), f_("D6"), d, g=421, tau=0.012, indice=1.4, tau_i=0.02, dec=0.06), 0, 1.0)  # « boup »
    graine(422)
    out(bs.corps(170, 120, 0.018, 0.12), 0, 0.22)                                                     # petit poids
    out(ton(0.12, f_(PLING[v]), ((1, 1.0),), att=0.004, dec=0.04), 0.012, 0.08)                      # reflet
    return out.x


def gomme_onglet(v=0):
    return fm_bloop(f_("A5"), f_("D6"), 0.12, g=431, tau=0.008, indice=1.0, tau_i=0.012, dec=0.035)


def gomme_retour(v=0):
    d = 0.18
    out = lb.Mix(d)
    out(fm_bloop(f_("D6"), f_("A5"), d, g=441, tau=0.02, indice=1.0, tau_i=0.015, dec=0.05), 0, 1.0)
    graine(442)
    out(bs.corps(150, 110, 0.015, 0.1), 0, 0.15)
    return out.x


# ---- F5 BULLE CRISTAL (le corps rond de la bulle + l'étincelle de la cloche du lobby)
def bullecristal_survol(v=0):
    d = 0.075
    f = f_("D6") * (1 + 0.0035 * v)
    out = lb.Mix(d)
    out(plip(f, d, g=501 + v, dec=0.015, h2=0.08 + 0.03 * v, air=0.05), 0, 1.0)                     # la bulle
    out(hq.cloche_cristal(2 * f, d, 0.018, g=511 + v, brillance=0.3, frappe=0.04), 0.002, 0.16)      # son reflet
    return out.x


def bullecristal_clic(v=0):
    d = 0.22
    out = lb.Mix(d)
    out(bloop(f_("A5"), f_("D6"), d, g=521, tau=0.009, dec=0.045, tenue=0.006), 0, 1.0)              # « bl- » qui monte
    out(bloop(f_("A4"), f_("D5"), d, g=522, tau=0.009, dec=0.032, tenue=0.004,
              harm=((1, 1.0), (2, 0.1))), 0, 0.28)                                                    # le corps
    out(contact(523), 0, 0.07)
    out(cloche(PLING[v], d - 0.020, 0.07, 524 + v, 0.7, 0.10, 0.3), 0.020, 0.36)                    # « -ing » qui brille
    return out.x


def bullecristal_onglet(v=0):
    d = 0.13
    out = lb.Mix(d)
    out(bloop(f_("D5"), f_("A5"), d, g=531, tau=0.007, dec=0.030, tenue=0.004), 0, 1.0)
    out(cloche("A6", d - 0.012, 0.06, 532, 0.6, 0.06, 0.25), 0.012, 0.18)
    out(contact(533), 0, 0.05)
    return out.x


def bullecristal_retour(v=0):
    d = 0.18
    out = lb.Mix(d)
    out(bloop(f_("D6"), f_("A5"), d, g=541, tau=0.02, dec=0.045, tenue=0.006), 0, 1.0)               # descend
    out(bloop(f_("D5"), f_("A4"), d, g=542, tau=0.02, dec=0.035, harm=((1, 1.0), (2, 0.1))), 0, 0.30)
    out(cloche("A5", d - 0.03, 0.07, 543, 0.5, 0.05, 0.2), 0.03, 0.16)
    out(contact(544, 400, 2000), 0, 0.05)
    return out.x


FAMILLES = {
    "Bulle": dict(code="F1", Survol=bulle_survol, Clic=bulle_clic, Onglet=bulle_onglet, Retour=bulle_retour,
                  idee="bulle d'eau stylisée : « plip » au survol, « bloop » qui monte + 2e petite bulle au clic"),
    "Cristal": dict(code="F2", Survol=cristal_survol, Clic=cristal_clic, Onglet=cristal_onglet, Retour=cristal_retour,
                    idee="petite cloche de verre : « tic » cristallin au survol, « pi-ling » à deux notes au clic"),
    "Bois": dict(code="F3", Survol=bois_survol, Clic=bois_clic, Onglet=bois_onglet, Retour=bois_retour,
                 idee="marimba feutré : « tok » au survol, « pl-ong » + lame de boîte à musique au clic"),
    "Gomme": dict(code="F4", Survol=gomme_survol, Clic=gomme_clic, Onglet=gomme_onglet, Retour=gomme_retour,
                  idee="synthé doux : « pop » feutré au survol, « boup » FM qui s'arrondit + petit poids grave au clic"),
    "BulleCristal": dict(code="F5", Survol=bullecristal_survol, Clic=bullecristal_clic, Onglet=bullecristal_onglet,
                         Retour=bullecristal_retour,
                         idee="la bulle (le « bloop » rond qui monte) + l'étincelle de la cloche du lobby"),
}
TYPES = ("Survol", "Clic", "Onglet", "Retour")


# ============================================================ FINITION (sans saturation : gain + limiteur doux)
def finaliser(x, nom, quoi):
    """Pièce (réverbération courte), grave coupé sous 110 Hz, plafond (5,3 kHz survol / 8,5 kHz autres), gain qui
    amène la sonie M400 sur sa cible ; si la crête dépasse alors -1 dBFS : limiteur à anticipation (bs.limiteur) puis
    re-filtrage (rien de neuf dans les aigus), jusqu'à 6 essais ; enfin crête <= -1 dBFS, 0,2 ms de montée (le fichier
    part de 0), fondu de fin en cos² (25 ms survol, 45 ms autres : la queue s'éteint, jamais coupée net). Renvoie
    (signal, réduction du limiteur en dB)."""
    graine(9100 + sum(map(ord, nom)))
    survol = quoi == "Survol"
    lp = LP_SURVOL if survol else LP
    x = np.concatenate([x, np.zeros(N(0.02))])                  # place pour la queue de la pièce
    x = ws.reverb(x, *(PIECE_SURVOL if survol else PIECE_CLIC))
    x = norm(bande(x - np.mean(x), 110.0, lp, 0.2))
    cible = CIBLES[quoi]
    reduc = 0.0
    y = x * 10 ** ((cible - lb.m400(x)) / 20)
    for _ in range(6):
        pk = np.max(np.abs(y))
        if pk <= CRETE:
            break
        reduc = max(reduc, 20 * np.log10(pk / CRETE))
        y = bande(bs.limiteur(y, CRETE * 0.97), 110.0, lp, 0.2)
        y = y * 10 ** ((cible - lb.m400(y)) / 20)
    pk = np.max(np.abs(y))
    if pk > CRETE:
        y *= CRETE / pk
    k = N(0.0002)
    y[:k] *= np.linspace(0, 1, k)
    kf = N(0.025 if survol else 0.045)
    y[-kf:] *= np.cos(np.linspace(0, np.pi / 2, kf)) ** 2
    return y, reduc


# ============================================================ MESURES
def vitesse(x, s):
    """Le son tel que Roblox le joue avec PlaybackSpeed = s (hauteur et durée changent ensemble)."""
    n = int(len(x) / s)
    return np.interp(np.arange(n) * s, np.arange(len(x)), x)


def enveloppe(x, fen=0.0005):
    return hq.lisse(np.abs(x), fen)


def mesures(x):
    c, r, r150 = ws.stats(x)
    hf8, hf10, bas, centre = lb.diag(x)
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    s = X.sum() + 1e-20
    p25 = 100 * X[(f >= 2000) & (f < 5000)].sum() / s
    p53 = 100 * X[f > LP_SURVOL].sum() / s
    b = X[(f >= 200) & (f <= 8000)] + 1e-20
    plat = float(np.exp(np.mean(np.log(b))) / np.mean(b))
    e = enveloppe(x)
    i40 = min(len(e), N(0.04))
    m = e[:i40].max()
    i10 = int(np.argmax(e[:i40] >= 0.1 * m))
    i90 = int(np.argmax(e[:i40] >= 0.9 * m))
    e5 = hq.lisse(np.abs(x), 0.005)
    au_dessus = np.nonzero(e5 > e5.max() * 10 ** (-30 / 20))[0]
    utile = (au_dessus[-1] + 1) / SR if len(au_dessus) else 0.0
    return dict(duree=len(x) / SR, utile=utile, crete=c, rms=r, m400=lb.m400(x), sonie=hq.sonie(x),
                richesse=hq.richesse(x), centre=centre, p25=p25, p8=hf8, p53=p53, bas=bas, plat=plat,
                depart=i10 / SR * 1000, attaque=(i90 - i10) / SR * 1000)


def glissando(x):
    """Le survol à chaque pas du glissando : sonie M400, durée, part au-dessus de 9 kHz, correction de volume (dB)
    qui garde la même sonie à tous les pas."""
    lignes = []
    m0 = lb.m400(x)
    for p in PAS_SURVOL:
        y = vitesse(x, 2 ** (p / 12))
        X = np.abs(np.fft.rfft(y)) ** 2
        f = np.fft.rfftfreq(len(y), 1 / SR)
        lignes.append((p, 2 ** (p / 12), lb.m400(y), len(y) / SR, 100 * X[f > 9000].sum() / (X.sum() + 1e-20),
                       m0 - lb.m400(y)))
    return lignes


def rafale(sons, ecart, vitesses, gains=None):
    """Plusieurs sons joués à la suite (un toutes les « ecart » s), vitesses et gains donnés : crête et sonie."""
    d = ecart * (len(vitesses) - 1) + max(len(s) for s in sons) / SR / min(vitesses) + 0.05
    out = np.zeros(N(d))
    for i, sp in enumerate(vitesses):
        y = vitesse(sons[i % len(sons)], sp)
        poser(out, y, i * ecart, 1.0 if gains is None else gains[i])
    return np.max(np.abs(out)), lb.m400(out)


# ============================================================ IMAGES (enveloppe, enveloppe en dB, spectrogramme)
def rendu(x, L=900, canevas=0.25, plafond=None):
    """Image (H x L x 3) à échelle de temps FIXE (canevas s pour toute la largeur : on compare les sons entre eux) :
      - haut : enveloppe (crête bleue, RMS clair) ; repères tous les 10 ms (gris), 50 ms (clair), 100 ms (rouge) ;
      - milieu : enveloppe en dB (0 à -60 dB sous la crête, vert) ;
      - bas : spectrogramme 0-12 kHz (fenêtre 512, normalisé sur 60 dB sous son maximum) ; ligne rouge à 9 kHz,
        orange au plafond du survol (5,3 kHz)."""
    H1, H2, H3 = 90, 70, 200
    img = np.zeros((H1 + H2 + H3, L, 3))
    n = len(x)
    ech = canevas * SR / L                                  # échantillons par colonne
    pk = np.max(np.abs(x)) + 1e-12
    for i in range(L):
        a, b = int(i * ech), int((i + 1) * ech)
        if a >= n:
            break
        c = x[a:min(b, n)]
        if len(c) == 0:
            continue
        hp = int(min(1, np.max(np.abs(c))) * (H1 / 2 - 2))
        hr = int(min(1, np.sqrt(np.mean(c ** 2))) * (H1 / 2 - 2))
        img[H1 // 2 - hp:H1 // 2 + hp + 1, i] = (90, 140, 200)
        img[H1 // 2 - hr:H1 // 2 + hr + 1, i] = (200, 235, 255)
        v = 20 * np.log10(np.max(np.abs(c)) / pk + 1e-9)
        y = int(np.clip(-v / 60, 0, 1) * (H2 - 1))
        img[H1 + y:H1 + H2, i] = (40, 110, 60)
        img[H1 + y, i] = (120, 255, 140)
    for k in range(int(canevas * 100) + 1):
        xk = int(round(k * 0.01 * SR / ech))
        if xk < L:
            col = (255, 90, 60) if k % 10 == 0 else ((150, 150, 150) if k % 5 == 0 else (70, 70, 70))
            img[:H1 + H2, xk] = np.maximum(img[:H1 + H2, xk], col) if k % 10 else col
    fen = 512
    w = np.hanning(fen)
    pad = np.concatenate([np.zeros(fen // 2), x, np.zeros(fen + int(canevas * SR))])
    nb = int(12000 / (SR / fen))
    S = np.zeros((L, nb))
    for i in range(L):
        a = int(i * ech)
        S[i] = np.abs(np.fft.rfft(pad[a:a + fen] * w))[:nb]
    dbs = 20 * np.log10(S + 1e-9)
    v = np.clip((dbs - (dbs.max() - 60)) / 60, 0, 1)
    idx = np.linspace(0, nb - 1, H3).astype(int)
    vv = v[:, idx][:, ::-1].T                               # (H3, L), aigus en haut
    img[H1 + H2:, :, 0] = vv * 255
    img[H1 + H2:, :, 1] = vv ** 0.7 * 200
    img[H1 + H2:, :, 2] = (1 - vv) * 60 + vv * 120
    for fl, col in ((9000, (255, 60, 60)), (plafond, (255, 160, 40))):
        if fl:
            yl = H1 + H2 + int((1 - fl / 12000) * (H3 - 1))
            img[yl, ::3] = col
    img[H1 - 1, :] = (60, 60, 80)
    img[H1 + H2 - 1, :] = (60, 60, 80)
    return np.clip(img, 0, 255)


def ecrire(x, chemin_sans_ext, plafond=None):
    ws.ecrire_wav(chemin_sans_ext + ".wav", x)
    ws.ecrire_png(chemin_sans_ext + ".png", rendu(x, plafond=plafond))


def planche(images, chemin, sep=6):
    """Assemble des rendus en grille : images = liste de lignes, chaque ligne = liste d'images de même hauteur."""
    lignes = []
    for ligne in images:
        morceaux = []
        for k, im in enumerate(ligne):
            if k:
                morceaux.append(np.full((im.shape[0], sep, 3), 255.0))
            morceaux.append(im)
        lignes.append(np.concatenate(morceaux, axis=1))
    larg = max(l.shape[1] for l in lignes)
    out = []
    for k, l in enumerate(lignes):
        if k:
            out.append(np.full((sep, larg, 3), 255.0))
        if l.shape[1] < larg:
            l = np.concatenate([l, np.zeros((l.shape[0], larg - l.shape[1], 3))], axis=1)
        out.append(l)
    ws.ecrire_png(chemin, np.concatenate(out, axis=0))


# ============================================================ FABRICATION
def fabriquer(fam, quoi, v=0):
    nom = "%s_%s_%s_v%d" % (FAMILLES[fam]["code"], fam, quoi, v)
    return finaliser(FAMILLES[fam][quoi](v), nom, quoi)


def fichiers_gardes(fam):
    """Les fichiers à envoyer sur Roblox : (nom du fichier, type, variante)."""
    return [("BTN_Survol_1", "Survol", 0), ("BTN_Survol_2", "Survol", 1),
            ("BTN_Clic_1", "Clic", 0), ("BTN_Clic_2", "Clic", 1), ("BTN_Clic_3", "Clic", 2),
            ("BTN_Onglet_1", "Onglet", 0), ("BTN_Retour_1", "Retour", 0)]


def fmt(m):
    return ("%.3f s (utile %.3f) | crête %.1f | RMS %.1f | **M400 %.1f** | sonie %.1f | centre %d Hz | 2-5 kHz %.1f %% "
            "| > 5,3 kHz %.2f %% | > 8 kHz %.3f %% | < 150 Hz %.2f %% | platitude %.3f | richesse %d | départ %.2f ms "
            "| attaque %.2f ms") % (m["duree"], m["utile"], m["crete"], m["rms"], m["m400"], m["sonie"], m["centre"],
                                    m["p25"], m["p53"], m["p8"], m["bas"], m["plat"], m["richesse"], m["depart"],
                                    m["attaque"])


ENTETE = """# Sons des BOUTONS du lobby (LOBBY v3) — synthèse : audio/lobby_v3/boutons_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Mesures faites DANS les .wav :
- **M400** = sonie momentanée maximale (pondération K, 400 ms glissantes, comme les LB_ du lobby : audio/lobby/SONS.md) :
  c'est la cible de niveau ; sonie = même pondération sur tout le fichier ;
- utile = durée jusqu'à -30 dB sous la crête ; départ = instant où l'enveloppe passe 10 % de sa crête (0 = réponse
  immédiate) ; attaque = montée 10 % -> 90 % (sous ~0,5 ms ça « claque », au-dessus de ~3 ms ça devient mou) ;
- centre = centre de gravité du spectre ; 2-5 kHz = la zone où l'oreille est la plus sensible (trop d'énergie là =
  son qui pique et qui fatigue) ; platitude = 0 son pur, 1 bruit (souffle, grésillement) ; richesse = nombre de
  tiers d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort (le « corps ») ; < 150 Hz = ce qu'un téléphone ne rend pas.
- Images (.png) : même échelle de temps pour tous (0,25 s sur toute la largeur ; repères 10 ms gris, 50 ms clairs,
  100 ms rouges) ; haut = enveloppe ; milieu = enveloppe en dB (0 à -60) ; bas = spectrogramme 0-12 kHz (ligne rouge
  9 kHz, orange 5,3 kHz = plafond du survol).
"""


def ecrire_sons_md(essais, gardes, gliss, rafales, fam):
    L = [ENTETE, "## Niveaux visés (M400)",
         "- survol %.1f ; onglet %.1f ; retour %.1f ; clic %.1f. Repères du lobby : LB_Roulette_Tic -27, LB_Fermer -25, "
         "LB_Ouvrir -24, LB_Refus -17, LB_Revele_Standard -15, LB_Achat -12. **Tous les BTN_ se jouent au même Volume "
         "que les LB_** (0,6 x volume des effets) : la hiérarchie est dans les fichiers." % (
             CIBLES["Survol"], CIBLES["Onglet"], CIBLES["Retour"], CIBLES["Clic"]), ""]
    L += ["## FAMILLE GARDÉE : %s (%s)" % (fam, FAMILLES[fam]["code"]), "", CHOIX.strip(), ""]
    L += ["## Fichiers à envoyer (audio/lobby_v3/boutons/)", ""]
    for nom, quoi, v, m, red in gardes:
        L.append("- **%s.wav** (%s%s) : %s%s" % (nom, quoi, ", étincelle " + PLING[v] if quoi == "Clic" else
                                                ("" if quoi != "Survol" else ", variante %d" % (v + 1)), fmt(m),
                                                (" | limiteur %.1f dB" % red) if red > 0.05 else ""))
    L += ["", "## Glissando du survol (PlaybackSpeed en jeu, BTN_Survol_1)", "",
          "Pas (demi-tons) | vitesse | M400 | durée | > 9 kHz | correction de volume pour garder la même sonie",
          "---|---|---|---|---|---"]
    for p, sp, mm, dd, h9, corr in gliss:
        L.append("%d | %.4f | %.1f | %.3f s | %.3f %% | %+.1f dB (x %.3f)" % (p, sp, mm, dd, h9, corr, 10 ** (corr / 20)))
    L += ["", "## Rafales (plusieurs sons de suite, comme en jeu)", ""]
    for lib, (pk, mm) in rafales:
        L.append("- %s : crête %.1f dBFS ; M400 %.1f" % (lib, 20 * np.log10(pk + 1e-12), mm))
    L += ["", "## Les 5 familles essayées (audio/lobby_v3/boutons/essais/, variante 1 ; planche_familles.png = une ligne",
          "par famille F1..F5, colonnes survol / clic / onglet / retour)", ""]
    for fam_, d in FAMILLES.items():
        L.append("### %s %s : %s" % (d["code"], fam_, d["idee"]))
        for quoi in TYPES:
            m, red = essais[(fam_, quoi)]
            L.append("- %s : %s%s" % (quoi, fmt(m), (" | limiteur %.1f dB" % red) if red > 0.05 else ""))
        L.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")


CHOIX = """
**En 3 phrases (pour le user)** :
1. Une petite bulle fait « plip » quand la souris passe sur un bouton et « bloop » (une note qui monte) quand on
   clique, avec une petite étincelle de la cloche du lobby par-dessus : ça sonne « récompense », sans jamais piquer.
2. Quand on passe sur plusieurs boutons à la suite, les « plip » montent comme un xylophone (ré mi fa# la si) puis
   redescendent ; après 0,6 s sans survol ils repartent du début : on a envie de jouer avec.
3. Les 3 clics sont presque pareils (seule l'étincelle change de note) et le survol est 8 dB plus doux que le clic :
   on peut l'entendre 200 fois sans se lasser.

**Pourquoi pas les autres (mesures des essais, même sonie M400 pour tous)** :
- F2 Cristal : son clic met 91 % de son énergie entre 2 et 5 kHz (là où l'oreille est la plus sensible : ça pique
  et ça fatigue) et son survol attaque en 0,4 ms (un « tic » sec). Écarté.
- F3 Bois : très doux (attaque 2,4 ms) mais pauvre (richesse 3-4), rien ne monte, et la note principale du clic
  n'arrive qu'à 28 ms (petite note avant) : gentil, pas « dopamine ».
- F4 Gomme : bons chiffres, mais c'est un « boup » de synthé avec un petit poids grave : loin des cloches du lobby
  (les LB_ sont tous en cloches de cristal en ré majeur), et le grave ne passe pas sur un téléphone.
- F1 Bulle : la plus douce (2-5 kHz <= 1,5 %, centre ~1 000 Hz) mais un peu terne : un « plip » d'eau sans éclat.
- **F5 BulleCristal** garde la douceur de la bulle (survol : 3 % entre 2 et 5 kHz, platitude 0 = aucun souffle,
  attaque 0,8 ms = net mais rond, durée utile 55-62 ms) et ajoute l'éclat de la cloche du lobby (clic : 12,5 % entre
  2 et 5 kHz pour l'étincelle ré, 2 % pour la et fa#), la note qui MONTE (le sentiment de « gagné ») et le même
  timbre que les LB_ : les boutons font partie de la même famille que les caisses et les récompenses.
- Si le user préfère une autre famille : relancer le script avec `--famille Bulle` (ou Cristal, Bois, Gomme) puis
  renvoyer les BTN_*.wav ; le module ne change pas.
"""


if __name__ == "__main__":
    fam = FAMILLE_GARDEE
    if "--famille" in sys.argv:
        fam = sys.argv[sys.argv.index("--famille") + 1]
        assert fam in FAMILLES, "familles : " + ", ".join(FAMILLES)
    # 1. les essais : 5 familles x 4 sons (variante 1)
    essais, rendus = {}, []
    for fam_, d in FAMILLES.items():
        ligne = []
        for quoi in TYPES:
            y, red = fabriquer(fam_, quoi, 0)
            essais[(fam_, quoi)] = (mesures(y), red)
            plaf = LP_SURVOL if quoi == "Survol" else None
            ecrire(y, os.path.join(ESSAIS, "%s_%s_%s" % (d["code"], fam_, quoi)), plaf)
            ligne.append(rendu(y, L=420, plafond=plaf))
            m = essais[(fam_, quoi)][0]
            print("%-3s %-13s %-7s %.3f s utile %.3f crête %5.1f M400 %5.1f centre %4d 2-5k %5.1f%% >5,3k %5.2f%% "
                  ">8k %.3f%% <150 %.2f%% plat %.3f rich %2d att %.2f ms lim %.1f"
                  % (d["code"], fam_, quoi, m["duree"], m["utile"], m["crete"], m["m400"], m["centre"], m["p25"],
                     m["p53"], m["p8"], m["bas"], m["plat"], m["richesse"], m["attaque"], red))
        rendus.append(ligne)
    planche(rendus, os.path.join(ESSAIS, "planche_familles.png"))
    # 2. la famille gardée, en fichiers à envoyer
    gardes, sons = [], {}
    for nom, quoi, v in fichiers_gardes(fam):
        y, red = fabriquer(fam, quoi, v)
        ecrire(y, os.path.join(SORTIE, nom), LP_SURVOL if quoi == "Survol" else None)
        gardes.append((nom, quoi, v, mesures(y), red))
        sons[nom] = y
        print("GARDÉ %-13s %s" % (nom, fmt(gardes[-1][3])))
    # 3. glissando et rafales
    gliss = glissando(sons["BTN_Survol_1"])
    corr = [10 ** (g[5] / 20) for g in gliss]
    s1, s2 = sons["BTN_Survol_1"], sons["BTN_Survol_2"]
    aller = [0, 2, 4, 7, 9, 7, 4, 2]
    vit = [2 ** (p / 12) for p in aller]
    gains = [corr[PAS_SURVOL.index(p)] for p in aller]
    clics = [sons["BTN_Clic_1"], sons["BTN_Clic_2"], sons["BTN_Clic_3"]]
    rafales = [
        ("8 survols en 0,7 s (balayage de la barre du bas, glissando aller-retour, volume corrigé)",
         rafale([s1, s2], 0.10, vit, gains)),
        ("8 survols au plus serré (un toutes les 45 ms, anti-rafale), SANS adoucir", rafale([s1, s2], 0.045, vit, gains)),
        ("8 survols au plus serré, AVEC le jeu (x %.2f quand le survol d'avant a moins de %d ms)" % (RAPPROCHE_GAIN,
         RAPPROCHE * 1000), rafale([s1, s2], 0.045, vit, [g * (RAPPROCHE_GAIN if i else 1) for i, g in enumerate(gains)])),
        ("5 clics à 0,15 s (les 3 variantes)", rafale(clics, 0.15, [1.0] * 5)),
        ("survol puis clic 0,25 s après (le geste normal)", rafale([s1, clics[0]], 0.25, [1.0, 1.0])),
    ]
    for lib, (pk, mm) in rafales:
        print("RAFALE %s : crête %.1f dBFS M400 %.1f" % (lib, 20 * np.log10(pk + 1e-12), mm))
    for p, sp, mm, dd, h9, c in gliss:
        print("GLISS pas %d vitesse %.4f M400 %.1f durée %.3f >9k %.3f%% correction %+.1f dB" % (p, sp, mm, dd, h9, c))
    ecrire_sons_md(essais, gardes, gliss, rafales, fam)
    print("SONS.md écrit (famille gardée : %s)." % fam)
