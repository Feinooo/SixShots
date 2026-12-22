# -*- coding: utf-8 -*-
"""
SIX SHOTS — Identité sonore complète du Sheriff LÉGENDAIRE « REQUIEM » (15 sons).
Synthèse 100 % originale en numpy (aucun enregistrement), mono 44,1 kHz 16 bits.
Direction sonore : sombre, aristocratique, surnaturel, profond et puissant (cloche sépulcrale
à tierce mineure, fer forgé lourd, chœur spectral sombre, sous-basses cinématiques).
Respect strict de la lisibilité compétitive :
  - RQ_Tir_Couche reste à -8 dB sous la détonation licenciée (AS_gun_shot-02), sans jamais la salir
  - Plafond spectral propre <= 8,5 kHz (< 0,05 % d'énergie > 8 kHz, aucun aigu métallique agressif)
  - Crêtes <= -1,0 dBFS, sonie/RMS calibrés sur les références du jeu (Wyrmfire / Basique / Hollyquill).

Lancement :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/requiem/requiem_sons.py
"""
import importlib.util
import os
import sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.dirname(ICI)

_spec_ws = importlib.util.spec_from_file_location("watergun_sons", os.path.join(AUDIO_DIR, "watergun_sons.py"))
ws = importlib.util.module_from_spec(_spec_ws)
_spec_ws.loader.exec_module(ws)

_spec_bs = importlib.util.spec_from_file_location("basique_sons", os.path.join(AUDIO_DIR, "basique_sons.py"))
bs = importlib.util.module_from_spec(_spec_bs)
_spec_bs.loader.exec_module(bs)

SR = ws.SR
T, piste, poser, bruit, bande, env = ws.T, ws.piste, ws.poser, ws.bruit, ws.bande, ws.env
graine, norm, convol = bs.graine, bs.norm, bs.convol
resonance, etincelle, mat, corps, filtre_mobile, forme_cloche = (
    bs.resonance, bs.etincelle, bs.mat, bs.corps, bs.filtre_mobile, bs.forme_cloche
)

SORTIE = ICI
os.makedirs(SORTIE, exist_ok=True)


def N(d):
    return int(round(d * SR))


def R():
    return ws.rng


def hz(note):
    """Note anglaise (ex: C3, Eb4, Db5, Ab4) -> Hz."""
    semi = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[note[0]]
    i = 1
    if len(note) > 2 and note[1] in ("#", "b"):
        semi += 1 if note[1] == "#" else -1
        i = 2
    octv = int(note[i:])
    return 440.0 * 2.0 ** ((semi - 9 + (octv - 4) * 12) / 12.0)


def mod_lente(d, f_hi=4.0, f_lo=0.25):
    return norm(bande(bruit(d), f_lo, f_hi, 0.35))


def env_bande(x, b=None):
    y = x if b is None else bande(x, b[0] or 0, b[1] or SR / 2, 0.3)
    return np.abs(y)


def lisse(e, fen=0.020):
    k = max(int(fen * SR), 1)
    return np.convolve(e, np.ones(k) / k, mode="same")


def sonie(x):
    """Pondération K simplifiée (identique à wyrmfire_sons.py pour comparaison directe)."""
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(max(n, 2))))
    f = np.fft.rfftfreq(Nf, 1.0 / SR)
    w = (1.0 / np.sqrt(1.0 + (120.0 / np.maximum(f, 1.0)) ** 4)) * (1.0 + 0.58 / (1.0 + (1500.0 / np.maximum(f, 1.0)) ** 2))
    y = np.fft.irfft(np.fft.rfft(x, Nf) * w, Nf)[:n]
    return float(20.0 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12))


def etagere(x, fc=160.0, gain_db=0.0, pente=0.35):
    if abs(gain_db) < 1e-4:
        return x
    n = len(x)
    Nf = 1 << int(np.ceil(np.log2(max(n, 2))))
    f = np.fft.rfftfreq(Nf, 1.0 / SR)
    w = 1.0 / (1.0 + np.exp((np.log2(np.maximum(f, 1.0)) - np.log2(fc)) / pente))
    return np.fft.irfft(np.fft.rfft(x, Nf) * (1.0 + (10.0 ** (gain_db / 20.0) - 1.0) * w), Nf)[:n]


def niveau(x, mode):
    if mode == "rms":
        return ws.stats(x)[1]
    if mode == "r150":
        return ws.stats(x)[2]
    if mode == "sonie":
        return sonie(x)
    if mode == "s400":
        return sonie(x[:N(0.4)])
    return ws.stats(x)[1]


# ============================================================ TIMBRES PROPRES À REQUIEM
# Fer forgé sépulcral sombre + argent vieilli : modes graves/médiums nobles, jamais criards (> 6,2 kHz exclus !)
CARC_RQ = ([520, 818, 1215, 1742, 2390, 3180],
           [0.068, 0.056, 0.044, 0.032, 0.022, 0.014],
           [0.85, 1.00, 0.88, 0.65, 0.42, 0.24])
BARIL_RQ = ([980, 1522, 2248, 3090, 4120],
            [0.058, 0.044, 0.032, 0.022, 0.013],
            [0.85, 1.00, 0.78, 0.50, 0.28])
ARGENT_RQ = ([1340, 2145, 3190, 4420, 5680],
             [0.095, 0.072, 0.050, 0.032, 0.018],
             [0.75, 1.00, 0.72, 0.45, 0.22])
LINCEUL_RQ = ([860, 1410, 2180, 3260, 4480],
              [0.042, 0.032, 0.024, 0.016, 0.010],
              [0.85, 1.00, 0.80, 0.52, 0.26])
CHIEN_RQ = ([2240, 3180, 4340, 5480],
            [0.012, 0.0085, 0.006, 0.004],
            [1.00, 0.82, 0.55, 0.30])
PETITES_RQ = ([2680, 3760, 4920],
              [0.006, 0.0045, 0.0032],
              [1.00, 0.72, 0.42])

# Rapports de partiels authentiques d'une cloche gothique de cathédrale (hum 0.5, prime 1.0, tierce mineure 1.189 !)
CLOCHE_RATIOS = (0.500, 1.000, 1.189, 1.500, 2.000, 2.512, 3.011, 3.985, 5.020)
CLOCHE_DECS = (1.35, 1.05, 0.88, 0.72, 0.58, 0.42, 0.30, 0.20, 0.13)
CLOCHE_AMPS = (0.48, 1.00, 0.72, 0.58, 0.66, 0.38, 0.28, 0.18, 0.10)


def cloche_funebre(g, f0, d=1.6, dec_x=1.0, brillance=1.0, battant=1.0, sub=0.55):
    """Cloche cathédrale gothique maudite : tierce mineure (1.189), bourdon grave, battement lent organique,
    coup de battant feutré (jamais strident), plafond strict < 7,4 kHz."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for r, dc, a in zip(CLOCHE_RATIOS, CLOCHE_DECS, CLOCHE_AMPS):
        fr = f0 * r
        if fr > 7400.0:
            continue
        pente = (r ** -0.25) if brillance < 1.0 else (r ** (0.15 * (brillance - 1.0)))
        ak = a * pente
        tau = max(dc * dec_x, 0.03)
        # Doublet légèrement désaccordé pour le frémissement de bronze massif
        ph1, ph2 = R().random() * 6.283, R().random() * 6.283
        # Léger glissement d'impact à l'attaque (0,8 % en 12 ms : réalisme de bronze frappé)
        f_inst = fr * (1.0 + 0.008 * np.exp(-t / 0.012))
        phase = 2.0 * np.pi * np.cumsum(f_inst) / SR
        env_p = (1.0 - np.exp(-t / (0.0012 + 0.0018 * (r < 1.0)))) * np.exp(-t / tau)
        x += ak * (np.sin(phase + ph1) + 0.48 * np.sin(phase * 1.0028 + ph2)) * env_p
    x = norm(x)
    # Choc de battant lourd + masse d'air grave
    if battant > 0:
        poser(x, norm(mat(180, 2200, 0.009, min(d, 0.08))), 0.0, 0.42 * battant)
        poser(x, norm(etincelle(1200, 6200, 0.0007, min(d, 0.015))), 0.0, 0.28 * battant)
    if sub > 0:
        sd = min(d, 0.35)
        poser(x, corps(max(f0 * 0.72, 72.0), max(f0 * 0.42, 36.0), 0.055, sd), 0.0, sub * 0.65)
    return norm(x * np.clip((d - t) / 0.04, 0, 1))


def choeur_spectral(g, freqs, d, att=0.14, rel=0.35, souffle=0.30, brillance=1.0, prof=None):
    """Chœur spectral sombre (voyelles 'oo'/'oh' gothiques filtrées en formants + nappe harmonique douce).
    Aucun buzz synthétique : uniquement une aura mystérieuse, profonde et élégante."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    # Source riche douce (fondamentale + harmoniques jusqu'à 7 avec légère dérive organique)
    voix = np.zeros(n)
    for f0 in freqs:
        vib = 1.0 + 0.0045 * np.sin(2.0 * np.pi * (4.2 + R().uniform(-0.4, 0.5)) * t + R().random() * 6.28)
        for h in range(1, 8):
            fh = f0 * h
            if fh > 4200.0:
                break
            a = (1.0 / (h ** 1.35)) * (1.0 if h <= 3 else brillance)
            ph = 2.0 * np.pi * np.cumsum(fh * vib) / SR + R().random() * 6.283
            voix += a * np.sin(ph)
            # Doublage chorus spectral subtil
            voix += 0.55 * a * np.sin(ph * 1.0038 + R().random() * 6.283)
    # 3 formants vocaux sombres ('oo' / 'oh' cathédrale : 320 Hz, 740 Hz, 1850 Hz)
    f1 = bande(voix, 210, 460, 0.22)
    f2 = bande(voix, 580, 960, 0.24)
    f3 = bande(voix, 1450, 2350 * brillance, 0.25)
    c = norm(f1 + 0.72 * f2 + 0.34 * brillance * f3)
    if souffle > 0:
        s = bande(bruit(d), 380, 2600 * brillance, 0.30) * np.exp(0.28 * mod_lente(d, 5.0, 0.4))
        c = norm(c + souffle * norm(s))
    if prof is None:
        e = np.clip(t / max(att, 0.005), 0, 1) ** 1.4 * np.clip((d - t) / max(rel, 0.01), 0, 1) ** 1.5
    else:
        e = np.asarray(prof)[:n]
    return norm(c * e)


def souffle_ombre(g, d, lo0=120.0, hi0=650.0, lo1=260.0, hi1=2900.0, pic=0.45, pression=0.55, raideur=3.8):
    """Souffle télékinétique sombre : balayage de bande fluide + pression grave feutrée."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    u = np.clip(t / max(d, 1e-4), 0, 1)
    # Courbe qui monte jusqu'à pic puis redescend
    def s_lo(tt):
        uu = min(max(tt / max(d, 1e-4), 0.0), 1.0)
        w = uu / max(pic, 0.05) if uu < pic else max(0.0, 1.0 - (uu - pic) / max(1.0 - pic, 0.05))
        return lo0 + (lo1 - lo0) * (w ** 0.9)

    def s_hi(tt):
        uu = min(max(tt / max(d, 1e-4), 0.0), 1.0)
        w = uu / max(pic, 0.05) if uu < pic else max(0.0, 1.0 - (uu - pic) / max(1.0 - pic, 0.05))
        return hi0 + (hi1 - hi0) * (w ** 0.85)

    x = filtre_mobile(bruit(d), s_lo, s_hi, 0.35) * forme_cloche(n, pic, raideur)
    x = x * np.exp(0.22 * mod_lente(d, 12.0, 1.5))
    out = norm(x)
    if pression > 0:
        sub = bande(bruit(d), 42.0, 155.0, 0.32) * forme_cloche(n, pic, raideur * 0.8)
        out = norm(out + pression * norm(sub))
    return out


def impact_abysse(g, d=1.1, f_start=112.0, f_end=34.0, dec=0.22, claque=0.8):
    """Impact cinématique abyssal : sub-drop profond 112 -> 34 Hz + déchirement d'air sombre."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    f = f_end + (f_start - f_end) * np.exp(-t / 0.055)
    sub = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * (1.0 - np.exp(-t / 0.0018)) * np.exp(-t / dec)
    # Harmonique 2 douce pour présence sur tous casques/HP
    sub += 0.32 * np.sin(4.0 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dec * 0.55))
    air = bande(bruit(d), 95, 2200, 0.35) * env(n, 0.0005, 0.095)
    out = norm(sub) + 0.55 * claque * norm(air)
    if claque > 0:
        poser(out, norm(mat(220, 2600, 0.008, min(d, 0.04))), 0.0, 0.45 * claque)
    return norm(out * np.clip((d - t) / 0.04, 0, 1))


def eclat_amethyste(g, f0=1046.5, d=0.45, n_grains=6, etale=0.14):
    """Fins éclats cristallins d'améthyste (partiels doux <= 6,2 kHz, jamais agressif)."""
    graine(g)
    out = piste(d)
    gamme = (1.0, 1.189, 1.500, 1.782, 2.000, 2.378)  # Do mineur / pentatonique sombre
    for i in range(n_grains):
        t0 = 0.0 if i == 0 else min(R().exponential(etale * 0.45) + 0.006, max(d - 0.06, 0.01))
        fr = f0 * gamme[i % len(gamme)] * R().uniform(0.995, 1.005)
        if fr > 6000.0:
            fr *= 0.5
        dur = min(0.28, d - t0)
        if dur < 0.03:
            continue
        tt = T(dur)
        note = (np.sin(2 * np.pi * fr * tt) * np.exp(-tt / 0.09)
                + 0.40 * np.sin(2 * np.pi * min(fr * 2.004, 6200.0) * tt) * np.exp(-tt / 0.045))
        note *= (1.0 - np.exp(-tt / 0.0012))
        poser(out, norm(note), t0, (0.95 - 0.10 * i))
    return norm(out)


def clic_fer(g, pieces=CARC_RQ, masse=0.55, eclat=0.85, hauteur=1.0, d=0.16):
    """Mécanique lourde de fer forgé sépulcral + argent vieilli (précise, dense, zéro son plastique)."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(1400, 7400, 0.00045), 0.0, 0.90 * eclat)
    poser(out, resonance(pieces, d, 0.85, -0.08, battement=0.0035, excit=0.0003, hauteur=hauteur), 0.0002, 1.0)
    poser(out, mat(240, 2200, 0.0055), 0.0, 0.55 * masse)
    poser(out, corps(210 * hauteur, 88 * hauteur, 0.018, min(d, 0.10)), 0.0, 0.48 * masse)
    return norm(out)


def clic_chien(g, hauteur=1.0):
    """Chien gothique armé (double micro-clic de cran + résonance fer/argent nette)."""
    graine(g)
    out = piste(0.14)
    poser(out, etincelle(1700, 7600, 0.00035), 0.0, 0.95)
    poser(out, resonance(CHIEN_RQ, 0.05, 0.9, hauteur=hauteur), 0.0002, 0.90)
    poser(out, resonance(ARGENT_RQ, 0.11, 0.55, -0.15, hauteur=hauteur * 1.1), 0.0004, 0.36)
    poser(out, etincelle(2000, 7200, 0.0003), 0.014, 0.45)
    poser(out, mat(320, 2400, 0.004), 0.0, 0.42)
    return norm(out)


def clac_linceul(g, ouvrir=False):
    """Les deux linceuls flottants en fer forgé qui s'ouvrent ou se referment avec résonance argentée."""
    graine(g)
    out = piste(0.18)
    if ouvrir:
        poser(out, souffle_ombre(g + 1, 0.14, 240, 1200, 480, 3400, 0.35, 0.25), 0.0, 0.55)
        poser(out, clic_fer(g + 2, LINCEUL_RQ, 0.45, 0.85, 1.08, 0.14), 0.004, 0.95)
        poser(out, resonance(ARGENT_RQ, 0.15, 0.7, -0.1, hauteur=1.18), 0.006, 0.42)
    else:
        poser(out, clic_fer(g + 3, LINCEUL_RQ, 0.72, 1.0, 0.92, 0.15), 0.0, 1.0)
        poser(out, clic_fer(g + 4, ARGENT_RQ, 0.35, 0.7, 1.04, 0.11), 0.0035, 0.55)
        poser(out, corps(175, 74, 0.022, 0.10), 0.0, 0.52)
    return norm(out)


# ============================================================ TABLES DE TEMPS (VERROUILLÉES AUX ANIMS LUA)
TIR_T = dict(coup=0.000, linceul=0.105)
VIDE_T = dict(clic=0.000, soupir=(0.035, 0.31))
SORTIE_T = dict(whoosh=(0.00, 0.35), verrou=0.360, chien=0.480, aura=(0.48, 0.76))
RECH_T = dict(
    loquet=0.080,
    ejection=0.340,
    douilles=(0.390, 0.445, 0.500, 0.555, 0.610, 0.665),
    cartouches=(0.780, 0.880, 0.980, 1.080, 1.180, 1.280),
    fermeture=1.380,
    linceuls=1.500,
    chien=1.740,
)
RECH_NOTES = ("C5", "Db5", "Eb5", "F5", "G5", "Ab5")
INSP_T = dict(
    leve=(0.04, 0.44),
    linceuls_ouv=0.550,
    couronne=0.720,
    barillet_detache=1.120,
    levitation=(1.14, 2.28),
    etoile_balles=1.750,
    tourne=(2.32, 2.52),
    coeur1=2.550,
    coeur2=2.950,
    barillet_clac=3.650,
    linceuls_ferme=3.820,
    retour=4.120,
)
APPEL_T = dict(ouvre=0.480, appel=1.050, ferme=1.680, cale=1.920)
LAME_T = dict(lance=0.220, verrou=1.120, chien=1.580)
FIN_T = dict(sceau=0.000, arches=(0.06, 0.56), levite=(0.50, 1.04), glas=1.080, traîne=(1.14, 2.10))
FINS_T = dict(faille=0.000, piliers=(0.03, 0.52), descente=(0.36, 0.72), glas=(0.760, 1.060, 1.360),
              effondre=1.620, traîne=(1.68, 2.75))


# ============================================================ SYNTHÈSE DES 15 SONS
def rq_tir_couche():
    """Couche surnaturelle SOUS la détonation licenciée (-8 dB) : n'altère JAMAIS l'attaque balistique du Sheriff,
    ajoute une profondeur d'ombre aristocratique et une fine résonance sépulcrale en queue de tir."""
    d = 0.78
    out = piste(d)
    # Pression d'ombre grave instantanée (légèrement adoucie à 0 ms pour laisser l'impact balistique 100 % roi)
    poser(out, impact_abysse(101, 0.34, 98.0, 38.0, 0.11, claque=0.35), 0.0, 0.82)
    # Souffle sombre spectral qui s'épanouit juste derrière le coup de feu
    poser(out, souffle_ombre(102, 0.42, 180, 950, 380, 3200, 0.18, 0.45, 3.2), 0.008, 0.90)
    # Fine résonance harmonique de cloche sombre en Do mineur (discrète, mystique, jamais intrusive)
    poser(out, cloche_funebre(103, hz("C4"), 0.74, dec_x=0.42, brillance=0.72, battant=0.18, sub=0.15), 0.014, 0.42)
    # Soupir spectral très court qui referme la queue
    poser(out, choeur_spectral(104, [hz("C3"), hz("G3")], 0.64, att=0.06, rel=0.38, souffle=0.45, brillance=0.70), 0.08, 0.34)
    return out


def rq_tir_meca():
    """Mécanique du tir : chien lourd + indexation barillet à 0.000, puis claquement des linceuls à 0.105."""
    d = 0.24
    out = piste(d)
    poser(out, clic_fer(201, CARC_RQ, 0.72, 1.0, 0.96, 0.14), 0.000, 1.00)
    poser(out, clic_fer(202, BARIL_RQ, 0.38, 0.85, 1.06, 0.10), 0.002, 0.62)
    poser(out, clac_linceul(203, ouvrir=False), TIR_T["linceul"], 0.88)
    return out


def rq_vide():
    """Tir à vide : clic sec de fer creux + soupir spectral d'âme vide."""
    d = 0.36
    out = piste(d)
    poser(out, clic_fer(301, CHIEN_RQ, 0.45, 0.95, 1.12, 0.09), 0.000, 1.00)
    poser(out, souffle_ombre(302, 0.28, 220, 900, 360, 2100, 0.22, 0.25, 3.0), 0.035, 0.46)
    poser(out, choeur_spectral(303, [hz("C4")], 0.26, att=0.04, rel=0.18, souffle=0.6, brillance=0.6), 0.050, 0.22)
    return out


def rq_sortie():
    """Sortie / équipement (0.78 s) : appel télékinétique fluide, verrouillage sépulcral 0.360, chien armé 0.480."""
    d = 0.78
    out = piste(d)
    # Montée d'ombre télékinétique depuis le bas (0.00 -> 0.36)
    poser(out, souffle_ombre(401, 0.38, 120, 680, 320, 2950, 0.72, 0.62, 3.2), 0.00, 0.72)
    poser(out, choeur_spectral(402, [hz("C3"), hz("Eb3")], 0.44, att=0.10, rel=0.22, souffle=0.35, brillance=0.75), 0.04, 0.34)
    # Verrouillage magistral + linceuls en place + léger tintement funèbre (0.360)
    poser(out, clac_linceul(403, ouvrir=False), SORTIE_T["verrou"], 1.00)
    poser(out, cloche_funebre(404, hz("C4"), 0.40, dec_x=0.30, brillance=0.78, battant=0.30, sub=0.35), SORTIE_T["verrou"], 0.44)
    # Chien armé net et satisfaisant (0.480)
    poser(out, clic_chien(405, 1.02), SORTIE_T["chien"], 0.82)
    # Fin halo spectral qui se pose
    poser(out, eclat_amethyste(406, hz("C5"), 0.26, 3, 0.06), 0.49, 0.26)
    return out


def rq_recharge():
    """Rechargement télékinétique complet (2.00 s) : barillet en lévitation, 6 cartouches Phrygiennes, clac massif."""
    d = 2.00
    out = piste(d)
    # 0.080 : déverrouillage & détachement du barillet
    poser(out, clic_fer(501, BARIL_RQ, 0.60, 0.92, 1.04, 0.14), RECH_T["loquet"], 0.85)
    poser(out, souffle_ombre(502, 0.28, 160, 900, 380, 2600, 0.42, 0.38, 3.0), 0.085, 0.56)
    # Nappe de lévitation discrète pendant que le barillet flotte (0.14 -> 1.38)
    poser(out, choeur_spectral(503, [hz("C3"), hz("G3")], 1.24, att=0.18, rel=0.20, souffle=0.32, brillance=0.70), 0.14, 0.26)
    # 0.340 : impulsion télékinétique qui éjecte les 6 étuis maudits
    poser(out, impact_abysse(504, 0.24, 108, 46, 0.075, claque=0.65), RECH_T["ejection"], 0.72)
    poser(out, clic_fer(505, ARGENT_RQ, 0.35, 0.85, 1.15, 0.11), RECH_T["ejection"], 0.65)
    for i, td in enumerate(RECH_T["douilles"]):
        poser(out, resonance(ARGENT_RQ, 0.14, 0.55, 0.05, hauteur=1.22 + 0.06 * i), td, 0.30 - 0.025 * i)
        poser(out, etincelle(1800, 6800, 0.0003), td, 0.28 - 0.02 * i)
    # 0.780..1.280 : les 6 cartouches maudites se verrouillent en gamme Phrygienne ascendante
    for i, (tc, note) in enumerate(zip(RECH_T["cartouches"], RECH_NOTES)):
        poser(out, clic_fer(510 + i, BARIL_RQ, 0.48, 0.90, 0.98 + 0.035 * i, 0.11), tc, 0.76 + 0.03 * i)
        poser(out, cloche_funebre(520 + i, hz(note), 0.28, dec_x=0.20, brillance=0.82, battant=0.12, sub=0.0), tc + 0.002, 0.32 + 0.025 * i)
    # 1.380 : le barillet CLAQUE télékinétiquement dans la carcasse
    poser(out, clic_fer(530, CARC_RQ, 0.95, 1.00, 0.92, 0.22), RECH_T["fermeture"], 1.00)
    poser(out, impact_abysse(531, 0.28, 95, 38, 0.085, claque=0.55), RECH_T["fermeture"], 0.76)
    # 1.500 : les linceuls respirent et se referment
    poser(out, souffle_ombre(532, 0.24, 180, 1100, 420, 2900, 0.35, 0.30, 3.0), 1.44, 0.52)
    poser(out, clac_linceul(533, ouvrir=False), RECH_T["linceuls"], 0.74)
    # 1.740 : chien armé + impulsion finale « prêt »
    poser(out, clic_chien(534, 1.00), RECH_T["chien"], 0.80)
    poser(out, cloche_funebre(535, hz("C4"), 0.24, dec_x=0.22, brillance=0.65, battant=0.10, sub=0.25), 1.75, 0.28)
    return out


def rq_inspect():
    """Inspection rituelle en 4 actes (4.60 s) : linceuls, barillet en lévitation, cœur du sceau, refermeture."""
    d = 4.60
    out = piste(d)
    # Acte 1 (0.00 -> 1.05) : levée noble, ouverture majestueuse des linceuls, rotation couronne
    poser(out, souffle_ombre(601, 0.42, 130, 720, 280, 2400, 0.50, 0.42, 3.2), 0.04, 0.55)
    poser(out, clac_linceul(602, ouvrir=True), INSP_T["linceuls_ouv"], 0.88)
    poser(out, cloche_funebre(603, hz("G4"), 0.52, dec_x=0.34, brillance=0.78, battant=0.20, sub=0.20), INSP_T["linceuls_ouv"], 0.40)
    # Rotation de la couronne avant (0.720) : 3 cliquets argentés fluides
    for k in range(3):
        poser(out, clic_fer(604 + k, ARGENT_RQ, 0.32, 0.78, 1.08 + 0.06 * k, 0.10), INSP_T["couronne"] + k * 0.075, 0.52)

    # Acte 2 (1.05 -> 2.35) : barillet en lévitation + halo étoilé des 6 cartouches maudites
    poser(out, clic_fer(610, BARIL_RQ, 0.65, 0.90, 0.98, 0.16), INSP_T["barillet_detache"], 0.85)
    poser(out, souffle_ombre(611, 0.45, 140, 820, 360, 2800, 0.40, 0.48, 3.0), 1.12, 0.62)
    poser(out, choeur_spectral(612, [hz("C3"), hz("Eb3"), hz("G3")], 1.25, att=0.22, rel=0.30, souffle=0.35, brillance=0.85), 1.12, 0.52)
    # 1.750 : les 6 cartouches s'écartent en étoile autour du barillet -> arpège cristallin sombre
    poser(out, eclat_amethyste(613, hz("C5"), 0.56, 6, 0.16), INSP_T["etoile_balles"], 0.68)
    poser(out, cloche_funebre(614, hz("Eb4"), 0.58, dec_x=0.38, brillance=0.86, battant=0.15, sub=0.20), INSP_T["etoile_balles"], 0.42)

    # Acte 3 (2.35 -> 3.55) : présentation du Sceau 3D + 2 battements de cœur cathédrale
    poser(out, souffle_ombre(620, 0.28, 140, 880, 320, 2400, 0.50, 0.36, 3.4), 2.30, 0.50)
    poser(out, impact_abysse(621, 0.42, 102, 34, 0.14, claque=0.45), INSP_T["coeur1"], 0.92)
    poser(out, cloche_funebre(622, hz("C3"), 0.72, dec_x=0.45, brillance=0.68, battant=0.35, sub=0.45), INSP_T["coeur1"], 0.56)
    poser(out, impact_abysse(623, 0.54, 96, 32, 0.18, claque=0.55), INSP_T["coeur2"], 1.00)
    poser(out, cloche_funebre(624, hz("G3"), 0.76, dec_x=0.48, brillance=0.76, battant=0.30, sub=0.40), INSP_T["coeur2"], 0.54)
    poser(out, choeur_spectral(625, [hz("C3"), hz("Ab3"), hz("C4")], 0.72, att=0.08, rel=0.36, souffle=0.30, brillance=0.88), 2.94, 0.48)

    # Acte 4 (3.55 -> 4.60) : rappel télékinétique du barillet (3.650), fermeture linceuls (3.820), retour en main (4.120)
    poser(out, souffle_ombre(630, 0.24, 220, 1200, 420, 2900, 0.75, 0.35, 3.0), 3.44, 0.52)
    poser(out, clic_fer(631, CARC_RQ, 0.95, 1.00, 0.92, 0.22), INSP_T["barillet_clac"], 0.98)
    poser(out, impact_abysse(632, 0.26, 95, 40, 0.08, claque=0.48), INSP_T["barillet_clac"], 0.72)
    poser(out, clac_linceul(633, ouvrir=False), INSP_T["linceuls_ferme"], 0.88)
    poser(out, clic_chien(634, 1.00), INSP_T["retour"], 0.76)
    poser(out, eclat_amethyste(635, hz("C5"), 0.44, 4, 0.10), INSP_T["retour"] + 0.02, 0.30)
    return out


def rq_attente_appel():
    """Attente 1 « Appel des Âmes » (2.30 s) : respiration des linceuls + écho funèbre doux."""
    d = 2.30
    out = piste(d)
    poser(out, souffle_ombre(701, 0.55, 130, 720, 300, 2200, 0.60, 0.35, 3.2), 0.08, 0.48)
    poser(out, clac_linceul(702, ouvrir=True), APPEL_T["ouvre"], 0.78)
    poser(out, choeur_spectral(703, [hz("C3"), hz("Eb3")], 1.15, att=0.25, rel=0.42, souffle=0.38, brillance=0.72), 0.52, 0.48)
    poser(out, cloche_funebre(704, hz("Eb4"), 0.85, dec_x=0.45, brillance=0.72, battant=0.18, sub=0.25), APPEL_T["appel"], 0.62)
    poser(out, impact_abysse(705, 0.36, 92, 36, 0.12, claque=0.25), APPEL_T["appel"], 0.58)
    poser(out, clac_linceul(706, ouvrir=False), APPEL_T["ferme"], 0.80)
    poser(out, clic_fer(707, BARIL_RQ, 0.40, 0.75, 1.02, 0.14), APPEL_T["cale"], 0.60)
    return out


def rq_attente_lame():
    """Attente 2 « Couronne Sépulcrale » (2.00 s) : rotation rythmique de la couronne et de l'anneau runique."""
    d = 2.00
    out = piste(d)
    poser(out, clic_fer(750, ARGENT_RQ, 0.50, 0.90, 1.05, 0.14), LAME_T["lance"], 0.82)
    # 7 cliquets fluides qui ralentissent élégamment (0.24 -> 0.96)
    temps_r = (0.26, 0.34, 0.43, 0.54, 0.67, 0.82, 0.98)
    for i, tr in enumerate(temps_r):
        poser(out, clic_fer(760 + i, PETITES_RQ, 0.25, 0.82, 0.95 + 0.04 * (i % 3), 0.06), tr, 0.48 - 0.02 * i)
        poser(out, resonance(ARGENT_RQ, 0.10, 0.45, -0.05, hauteur=1.15 + 0.03 * i), tr, 0.30)
    poser(out, souffle_ombre(770, 0.82, 180, 900, 380, 2500, 0.35, 0.25, 3.0), 0.22, 0.44)
    # 1.120 : verrouillage net de la couronne
    poser(out, clac_linceul(771, ouvrir=False), LAME_T["verrou"], 0.95)
    poser(out, cloche_funebre(772, hz("G4"), 0.55, dec_x=0.35, brillance=0.76, battant=0.22, sub=0.22), LAME_T["verrou"], 0.48)
    # 1.580 : petit clic de chien + lueur finale
    poser(out, clic_chien(773, 1.04), LAME_T["chien"], 0.72)
    return out


def rq_kill(nk):
    """Série de kills 1 -> 5 : progression musicale gothique cristalline et profonde en Do mineur,
    attaque franche (sans écrasement limiteur) qui perce proprement les combats -> crescendo REQUIEM !"""
    specs = {
        1: dict(d=0.82, note="C5",  hum="C4",  dec=0.45, brill=0.86, sub=0.22, choeur=None),
        2: dict(d=0.98, note="Eb5", hum="C4",  dec=0.54, brill=0.92, sub=0.32, choeur=["C3", "Eb4"]),
        3: dict(d=1.18, note="F5",  hum="C4",  dec=0.62, brill=0.96, sub=0.42, choeur=["C3", "F3", "Ab4"]),
        4: dict(d=1.40, note="G5",  hum="C4",  dec=0.72, brill=1.00, sub=0.50, choeur=["C3", "G3", "Bb4"]),
        5: dict(d=2.05, note="C5",  hum="C3",  dec=1.05, brill=1.05, sub=0.78, choeur=["C3", "Eb3", "G3", "C4", "Eb4"]),
    }
    sp = specs[nk]
    d = sp["d"]
    out = piste(d)
    g0 = 800 + nk * 30
    # Cloche gothique chantante + corps grave + éclats d'améthyste précis à 0.000
    poser(out, cloche_funebre(g0 + 1, hz(sp["note"]), d, dec_x=sp["dec"], brillance=sp["brill"], battant=0.95, sub=sp["sub"] * 0.6), 0.000, 1.00)
    poser(out, cloche_funebre(g0 + 11, hz(sp["hum"]), d, dec_x=sp["dec"] * 1.15, brillance=0.72, battant=0.35, sub=sp["sub"]), 0.001, 0.52 + 0.08 * nk)
    poser(out, impact_abysse(g0 + 2, min(d, 0.45), 115 + 5 * nk, 38, 0.09 + 0.02 * nk, claque=0.55 + 0.06 * nk), 0.000, 0.36 + 0.07 * nk)
    poser(out, eclat_amethyste(g0 + 3, hz(sp["note"]), min(d, 0.48), 4 + nk, 0.07 + 0.015 * nk), 0.002, 0.55 + 0.06 * nk)
    # Coups de résonance secondaires progressifs
    if nk == 2:
        poser(out, impact_abysse(g0 + 4, 0.30, 96, 38, 0.10, claque=0.42), 0.150, 0.48)
    elif nk == 3:
        poser(out, impact_abysse(g0 + 4, 0.30, 98, 38, 0.10, claque=0.45), 0.145, 0.52)
        poser(out, cloche_funebre(g0 + 5, hz("C5"), 0.68, dec_x=0.42, brillance=0.90, battant=0.55, sub=0.22), 0.270, 0.58)
    elif nk == 4:
        poser(out, impact_abysse(g0 + 4, 0.28, 100, 38, 0.10, claque=0.48), 0.145, 0.54)
        poser(out, impact_abysse(g0 + 5, 0.34, 108, 36, 0.12, claque=0.56), 0.295, 0.64)
        poser(out, cloche_funebre(g0 + 6, hz("C5"), 0.85, dec_x=0.50, brillance=0.94, battant=0.55, sub=0.28), 0.295, 0.64)
    elif nk == 5:
        # 5e kill REQUIEM : grand accord cathédrale C3 + C4 + G4 + C5 + Eb5 + vague spectrale majestueuse !
        poser(out, cloche_funebre(g0 + 4, hz("C4"), 1.85, dec_x=0.95, brillance=0.98, battant=0.90, sub=0.40), 0.000, 0.88)
        poser(out, cloche_funebre(g0 + 5, hz("G4"), 1.65, dec_x=0.82, brillance=0.92, battant=0.45, sub=0.15), 0.012, 0.62)
        poser(out, cloche_funebre(g0 + 7, hz("Eb5"), 1.45, dec_x=0.75, brillance=0.95, battant=0.35, sub=0.0), 0.022, 0.52)
        poser(out, souffle_ombre(g0 + 6, 1.35, 160, 1100, 420, 3800, 0.22, 0.55, 2.8), 0.018, 0.62)
    if sp["choeur"]:
        poser(out, choeur_spectral(g0 + 9, [hz(n) for n in sp["choeur"]], d - 0.04, att=0.06, rel=0.42,
                                   souffle=0.32, brillance=0.88 + 0.06 * nk), 0.025, 0.24 + 0.08 * nk)
    return out


def rq_finisher():
    """Finisher Normal « VERDICT DES ÂMES » (2.15 s) : sceau d'obsidienne, arches gothiques,
    suspension vive, puis GLAS DE CATHÉDRALE & implosion abyssale à 1.080 s !"""
    d = 2.15
    out = piste(d)
    # 0.000 : éruption du sceau octogonal d'obsidienne sous la victime
    poser(out, impact_abysse(901, 0.48, 118, 36, 0.16, claque=0.85), FIN_T["sceau"], 0.88)
    poser(out, clic_fer(902, CARC_RQ, 0.90, 0.95, 0.78, 0.24), 0.002, 0.68)
    # 0.06 -> 0.56 : 6 arches d'obsidienne qui montent + chœur spectral montant en tension
    poser(out, souffle_ombre(903, 0.62, 90, 620, 300, 2600, 0.65, 0.65, 2.6), 0.04, 0.66)
    for k in range(6):
        poser(out, clic_fer(910 + k, CARC_RQ, 0.55, 0.72, 0.72 + 0.06 * k, 0.15), 0.08 + k * 0.075, 0.38)
    poser(out, choeur_spectral(920, [hz("C3"), hz("Db3"), hz("G3")], 0.98, att=0.22, rel=0.14, souffle=0.32, brillance=0.88), 0.08, 0.58)
    # 0.50 -> 1.04 : lévitation + 3 anneaux d'argent contrarotatifs + aspiration brève avant 1.080
    poser(out, souffle_ombre(921, 0.52, 240, 1400, 120, 3400, 0.86, 0.42, 4.2), 0.52, 0.62)
    poser(out, eclat_amethyste(922, hz("G4"), 0.44, 6, 0.18), 0.56, 0.42)
    # 1.080 : CLIMAX — GLAS DE CATHÉDRALE + IMPLOSION ABYSSALE + GERBE D'ÂMES !
    poser(out, cloche_funebre(930, hz("C3"), 1.06, dec_x=0.82, brillance=1.00, battant=1.00, sub=0.85), FIN_T["glas"], 1.00)
    poser(out, cloche_funebre(931, hz("C4"), 1.02, dec_x=0.72, brillance=0.95, battant=0.70, sub=0.30), FIN_T["glas"] + 0.004, 0.74)
    poser(out, impact_abysse(932, 0.76, 126, 30, 0.24, claque=1.00), FIN_T["glas"], 1.00)
    poser(out, eclat_amethyste(933, hz("C5"), 0.68, 8, 0.20), FIN_T["glas"] + 0.015, 0.58)
    poser(out, choeur_spectral(934, [hz("C3"), hz("Eb3"), hz("G3"), hz("C4")], 1.02, att=0.04, rel=0.56, souffle=0.35, brillance=0.92), 1.09, 0.62)
    return out


def rq_finisher_special():
    """Finisher Spécial 5+ « CATHÉDRALE DU REQUIEM » (2.80 s) : 8 piliers gothiques, descente de la Cloche 3D,
    3 GLAS SOLENNELS (0.76 / 1.06 / 1.36 s), puis EFFONDREMENT ABYSSAL GRANDIOSE à 1.620 s !"""
    d = 2.80
    out = piste(d)
    # 0.000 : faille abyssale + 8 piliers cathédrale surgissant du sol
    poser(out, impact_abysse(950, 0.60, 128, 32, 0.20, claque=0.95), FINS_T["faille"], 0.92)
    poser(out, clic_fer(951, CARC_RQ, 1.00, 0.90, 0.68, 0.28), 0.002, 0.72)
    for k in range(4):
        poser(out, clic_fer(952 + k, CARC_RQ, 0.65, 0.75, 0.65 + 0.05 * k, 0.16), 0.08 + k * 0.10, 0.42)
    poser(out, souffle_ombre(958, 0.72, 80, 560, 260, 2400, 0.55, 0.75, 2.4), 0.03, 0.68)
    # 0.36 -> 0.72 : descente lourde de la grande Cloche Sépulcrale 3D + cliquetis de chaînes d'argent
    poser(out, souffle_ombre(960, 0.38, 140, 820, 340, 2800, 0.78, 0.62, 3.2), 0.36, 0.62)
    for k in range(5):
        poser(out, clic_fer(961 + k, ARGENT_RQ, 0.40, 0.80, 0.92 + 0.04 * k, 0.11), 0.40 + k * 0.06, 0.38)
    poser(out, choeur_spectral(968, [hz("C3"), hz("Eb3"), hz("G3")], 1.24, att=0.22, rel=0.18, souffle=0.30, brillance=0.88), 0.32, 0.55)

    # 0.760, 1.060, 1.360 : LES TROIS GLAS SOLENNELS DE LA CLOCHE (Eb3 -> Db3 -> C3 : descente Phrygienne fatale !)
    notes_glas = ("Eb3", "Db3", "C3")
    forces_glas = (0.82, 0.90, 0.98)
    for i, (tg, ng, fg) in enumerate(zip(FINS_T["glas"], notes_glas, forces_glas)):
        poser(out, cloche_funebre(970 + i, hz(ng), 0.75, dec_x=0.58, brillance=0.92, battant=0.95, sub=0.72), tg, fg)
        poser(out, impact_abysse(975 + i, 0.30, 108, 34, 0.10, claque=0.68), tg, 0.68 * fg)
        poser(out, eclat_amethyste(980 + i, hz(ng) * 4.0, 0.28, 4, 0.07), tg + 0.01, 0.36 * fg)

    # Aspiration brève avant l'effondrement (1.44 -> 1.61)
    poser(out, souffle_ombre(985, 0.19, 240, 1400, 95, 3600, 0.88, 0.50, 4.5), 1.43, 0.68)

    # 1.620 : GRAND EFFONDREMENT ABYSSAL — Cathédrale entière + bourdon C2/C3 + chœur majestueux + constellation d'âmes
    poser(out, impact_abysse(990, 0.98, 134, 28, 0.30, claque=1.00), FINS_T["effondre"], 1.00)
    poser(out, cloche_funebre(991, hz("C3"), 1.16, dec_x=0.92, brillance=1.05, battant=1.00, sub=0.90), FINS_T["effondre"], 1.00)
    poser(out, cloche_funebre(992, hz("C4"), 1.12, dec_x=0.78, brillance=1.00, battant=0.75, sub=0.25), FINS_T["effondre"] + 0.005, 0.78)
    poser(out, cloche_funebre(993, hz("G3"), 1.10, dec_x=0.74, brillance=0.88, battant=0.40, sub=0.20), FINS_T["effondre"] + 0.012, 0.56)
    poser(out, eclat_amethyste(994, hz("C5"), 0.88, 10, 0.26), FINS_T["effondre"] + 0.018, 0.64)
    poser(out, choeur_spectral(995, [hz("C3"), hz("Eb3"), hz("G3"), hz("C4")], 1.14, att=0.04, rel=0.64, souffle=0.38, brillance=0.96), 1.63, 0.72)
    return out


# ============================================================ CALIBRATION & MASTERING (aligné sur Wyrmfire/Basique)
PIECE_ARME = (0.016, 0.14, 0.16)
PIECE_CATH = (0.028, 0.36, 0.24)   # légère cathédrale sombre pour kills & finishers

NIVEAUX = {
    "RQ_Tir_Couche":       dict(crete=-8.0, cible=("r150", -19.0), baisser=True,  piece=PIECE_ARME, queue=0.04, satur=0.85, drive_max=3.0, ref="-8 dB sous détonation licenciée (comme WF_Tir_Couche)"),
    "RQ_Tir_Meca":         dict(crete=-2.5, cible=("r150", -17.2), baisser=True,  piece=PIECE_ARME, queue=0.02, satur=1.00, drive_max=4.0, ref="Calibré sur Basique_Tir_Meca / WF_Tir_Meca"),
    "RQ_Vide":             dict(crete=-3.0, cible=("r150", -20.2), baisser=True,  piece=PIECE_ARME, queue=0.03, satur=1.00, drive_max=4.0, ref="Calibré sur Basique_Vide / WF_Vide"),
    "RQ_Sortie":           dict(crete=-1.8, cible=("sonie", -19.8), baisser=True, piece=PIECE_ARME, queue=0.03, satur=1.00, drive_max=4.0, ref="Calibré sur Basique_Sortie / WF_Sortie"),
    "RQ_Recharge":         dict(crete=-3.5, cible=("sonie", -22.6), baisser=True, piece=PIECE_ARME, queue=0.03, satur=1.00, drive_max=4.0, ref="Calibré sur Basique_Recharge / WF_Recharge"),
    "RQ_Inspect":          dict(crete=-1.8, cible=("sonie", -18.8), baisser=True, piece=PIECE_ARME, queue=0.04, satur=1.00, drive_max=4.0, ref="Calibré sur WG_Inspect / WF_Inspect"),
    "RQ_Attente_Appel":    dict(crete=-2.5, cible=("sonie", -19.6), baisser=True, piece=PIECE_ARME, queue=0.04, satur=0.95, drive_max=4.0, ref="Calibré sur WF_Attente_Fume"),
    "RQ_Attente_Lame":     dict(crete=-2.2, cible=("sonie", -20.2), baisser=True, piece=PIECE_ARME, queue=0.03, satur=1.00, drive_max=4.0, ref="Calibré sur WF_Attente_Croc"),
    "RQ_Kill_1":           dict(crete=-1.2, cible=("s400", -11.2), baisser=True,  piece=PIECE_CATH, queue=0.04, satur=1.05, drive_max=5.0, ref="Série Kill 1 (sonie 400 ms -11.2)"),
    "RQ_Kill_2":           dict(crete=-1.2, cible=("s400", -10.2), baisser=True,  piece=PIECE_CATH, queue=0.04, satur=1.05, drive_max=5.5, ref="Série Kill 2 (sonie 400 ms -10.2)"),
    "RQ_Kill_3":           dict(crete=-1.0, cible=("s400", -9.3),  baisser=True,  piece=PIECE_CATH, queue=0.04, satur=1.08, drive_max=6.0, ref="Série Kill 3 (sonie 400 ms -9.3)"),
    "RQ_Kill_4":           dict(crete=-1.0, cible=("s400", -8.4),  baisser=True,  piece=PIECE_CATH, queue=0.04, satur=1.10, drive_max=6.5, ref="Série Kill 4 (sonie 400 ms -8.4)"),
    "RQ_Kill_5":           dict(crete=-1.0, cible=("s400", -7.4),  baisser=True,  piece=PIECE_CATH, queue=0.06, satur=1.12, drive_max=7.0, ref="Série Kill 5 REQUIEM (le plus fort, -7.4)"),
    "RQ_Finisher":         dict(crete=-1.4, cible=("sonie", -17.5), baisser=True, piece=PIECE_CATH, queue=0.06, satur=1.05, drive_max=5.5, ref="Calibré sur WF_Finisher (-17.5)"),
    "RQ_Finisher_Special": dict(crete=-1.0, cible=("sonie", -16.2), baisser=True, piece=PIECE_CATH, queue=0.08, satur=1.10, drive_max=6.0, ref="Calibré sur WF_Finisher_Special (+1.3 dB au-dessus du normal)"),
}

SONS = {
    "RQ_Tir_Couche":       rq_tir_couche,
    "RQ_Tir_Meca":         rq_tir_meca,
    "RQ_Vide":             rq_vide,
    "RQ_Sortie":           rq_sortie,
    "RQ_Recharge":         rq_recharge,
    "RQ_Inspect":          rq_inspect,
    "RQ_Attente_Appel":    rq_attente_appel,
    "RQ_Attente_Lame":     rq_attente_lame,
    "RQ_Kill_1":           lambda: rq_kill(1),
    "RQ_Kill_2":           lambda: rq_kill(2),
    "RQ_Kill_3":           lambda: rq_kill(3),
    "RQ_Kill_4":           lambda: rq_kill(4),
    "RQ_Kill_5":           lambda: rq_kill(5),
    "RQ_Finisher":         rq_finisher,
    "RQ_Finisher_Special": rq_finisher_special,
}

DRIVE = {}


def finaliser(out, nom, crete=-1.0, cible=None, piece=PIECE_ARME, queue=0.03, satur=1.0, drive_max=4.0, baisser=True):
    graine(9500 + sum(map(ord, nom)))
    if piece:
        out = ws.reverb(out, *piece)
    x = bande(out - np.mean(out), 28.0, SR / 2.0, 0.25)
    # Adoucissement strict <= 8.5 kHz : aucun aigu agressif/métallique
    x = norm(bs.adoucir(x, hi=8500))

    def essai(gdb):
        z = bs.limiteur(x * 10.0 ** (gdb / 20.0)) if gdb > 0 else x
        y = bs.master(z, crete, satur, queue)
        # Re-adoucir doucement à 8.5 kHz après saturation pour 0 harmonique stridente > 8.5 kHz
        y = bs.adoucir(y, hi=8500)
        pk = np.max(np.abs(y)) + 1e-12
        if pk > 10.0 ** (crete / 20.0):
            y *= 10.0 ** (crete / 20.0) / pk
        return y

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
        y = y * 10.0 ** ((cible[1] - niveau(y, cible[0])) / 20.0)
    DRIVE[nom] = gdb
    return y


def richesse(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    bords = 200.0 * 2.0 ** (np.arange(0, 17) / 3.0)
    e = np.array([X[(f >= a) & (f < b)].sum() for a, b in zip(bords[:-1], bords[1:])])
    return int(np.sum(e > e.max() * 10.0 ** (-24.0 / 10.0)))


def diagnostic(x):
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    s = X.sum() + 1e-12
    return 100.0 * X[f > 8000].sum() / s, 100.0 * X[f > 10000].sum() / s, (f * X).sum() / s, 100.0 * X[f < 200].sum() / s


def verifier_timing(nom, x):
    """Vérifie la précision des instants clés du contrat (<= 10 ms d'écart)."""
    checks = {
        "RQ_Tir_Meca":         [("chien + barillet", 0.000, (1200, None)), ("linceuls claquent", 0.105, (1000, None))],
        "RQ_Vide":             [("clic à vide", 0.000, (1200, None))],
        "RQ_Sortie":           [("verrou linceuls", 0.360, (800, None)), ("chien armé", 0.480, (1500, None))],
        "RQ_Recharge":         [("loquet", 0.080, (1000, None)), ("éjection", 0.340, (60, 2000)),
                                ("cartouche 1", 0.780, (1000, None)), ("cartouche 6", 1.280, (1000, None)),
                                ("barillet clac", 1.380, (80, 3000)), ("chien armé", 1.740, (1500, None))],
        "RQ_Inspect":          [("linceuls ouverts", 0.550, (800, None)), ("barillet détaché", 1.120, (1000, None)),
                                ("battement 1", 2.550, (30, 220)), ("battement 2", 2.950, (30, 220)),
                                ("barillet clac", 3.650, (100, 3000)), ("linceuls fermés", 3.820, (1000, None))],
        "RQ_Finisher":         [("sceau", 0.000, (30, 300)), ("glas climax", 1.620, (40, 2000))],
        "RQ_Finisher_Special": [("faille", 0.000, (30, 300)), ("glas 1", 1.100, (80, 1800)),
                                ("glas 2", 1.500, (80, 1800)), ("glas 3", 1.900, (80, 1800)),
                                ("effondrement", 2.250, (30, 2000))],
    }
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    lignes, alertes = [], []
    for lib, t_dem, b in checks.get(nom, []):
        eb = env_bande(xp, b)
        tm, cr = bs.attaque(xp, eb, t_dem + P / SR, 0.012, 0.020, True)
        tm = max(tm - P / SR, 0.0)
        ecart = (tm - t_dem) * 1000.0
        lignes.append("  - %s : **%.3f s** (demandé %.3f s, écart %+.0f ms) — crête locale %.1f dBFS" % (lib, tm, t_dem, ecart, cr))
        if abs(ecart) > 12.0:
            alertes.append((nom, lib, t_dem, tm))
    return lignes, alertes


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    md = [
        "# Sons du Sheriff LÉGENDAIRE « REQUIEM » — synthèse : `audio/requiem/requiem_sons.py`",
        "",
        "Mono 44,1 kHz 16 bits, 100 % synthétisés en numpy. Palette Do mineur / Phrygien sombre,",
        "cloche cathédrale gothique à tierce mineure (1,189), chœur spectral et fer forgé sépulcral.",
        "Plafond spectral propre <= 8,5 kHz (aucun aigu agressif), détonation balistique compétitive 100 % préservée.",
        "",
    ]
    alertes_tot = []
    for nom in noms:
        p = dict(NIVEAUX[nom])
        ref = p.pop("ref")
        x = finaliser(SONS[nom](), nom, **p)
        wav_p = os.path.join(SORTIE, nom + ".wav")
        ws.ecrire_wav(wav_p, x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        hf8, hf10, centre, bas = diagnostic(x)
        print("%-20s %.2f s crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f rich %2d centre %4d <200 %2.0f%% >8k %.2f%% >10k %.3f%% lim %.1f dB"
              % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas, hf8, hf10, DRIVE.get(nom, 0.0)))
        md.append("## %s.wav" % nom)
        md.append("- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (R150 %.1f) ; sonie %.1f (S400 %.1f) ; richesse %d ; centre %d Hz ; <200 Hz %.0f %% ; >8 kHz %.2f %% ; >10 kHz %.3f %%"
                  % (len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), richesse(x), centre, bas, hf8, hf10))
        md.append("- référence : " + ref)
        lignes, al = verifier_timing(nom, x)
        md += lignes
        alertes_tot += al
        md.append("")
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(md).rstrip() + "\n")
    for nom, lib, td, tm in alertes_tot:
        print("  /!\\ %s : %s mesuré %.3f s (demandé %.3f s)" % (nom, lib, tm, td))
    print("REQUIEM SONS TERMINÉS (%d WAVs) -> %s" % (len(noms), SORTIE))
