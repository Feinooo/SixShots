# -*- coding: utf-8 -*-
"""
SIX SHOTS — Suite sonore AAA des 10 skins Épiques v2 (synthèse physique & modale NumPy pure, zéro sample externe).

Lancement (Python de Blender) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I C:\\Users\\User\\Documents\\SixShots\\audio\\epic_v2\\epic_v2_sons.py [filtres...]

Sortie dans audio/epic_v2/ :
  - 60 fichiers WAV 44,1 kHz / 16 bits mono (6 par skin × 10 skins : Sortie, Inspect, Recharge, TirMeca, Kill, Finisher)
  - SONS.md : mesures complètes (durée, crête dBFS, RMS dBFS, RMS 150 ms, RMS actif, spectre > 9,5 kHz, détection de
    clics de bord / écrêtage, et vérification des instants clés).

Réutilise la boîte à outils DSP éprouvée de audio/watergun_sons.py et audio/basique_sons.py.
"""
import importlib.util
import math
import os
import sys
import wave
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.dirname(ICI)


def _charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ws = _charger_module("watergun_sons", os.path.join(AUDIO_DIR, "watergun_sons.py"))
bs = _charger_module("basique_sons", os.path.join(AUDIO_DIR, "basique_sons.py"))

SR = ws.SR
T, piste, poser, bruit, bande, env = ws.T, ws.piste, ws.poser, ws.bruit, ws.bande, ws.env
balayage_sin, bulle, nuee, souffle = ws.balayage_sin, ws.bulle, ws.nuee, ws.souffle
coup_sourd, cloche, montee, boum_grave, reverb = ws.coup_sourd, ws.cloche, ws.montee, ws.boum_grave, ws.reverb

norm, convol, resonance = bs.norm, bs.convol, bs.resonance
etincelle, mat, corps = bs.etincelle, bs.mat, bs.corps
filtre_mobile, forme_cloche = bs.filtre_mobile, bs.forme_cloche
souffle_geste, frottement, rotation = bs.souffle_geste, bs.frottement, bs.rotation

rng = bs.rng

SKINS = [
    "Astral", "Obsidian", "Seraph", "Specter", "Plasma",
    "Kitsune", "Kraken", "Titan", "Nova", "Frostwyrm",
]

ROLES = ["Sortie", "Inspect", "Recharge", "TirMeca", "Kill", "Finisher"]


# ============================================================ OUTILS DSP & MASTERING
def graine(g):
    """Synchronise la graine déterministe dans watergun_sons, basique_sons et ce module."""
    global rng
    bs.graine(int(g))
    rng = bs.rng


def adoucir(x, hi=9200.0, pente=0.28):
    """Passe-bas doux sans pré-écho (~9,2 kHz) : aucun sifflement agressif."""
    return bande(x, 0.0, hi, pente)


def fondu_debut_fin(x, debut=0.001, fin=0.03):
    """Fades cosinus début/fin garantissant 0.0 exact aux bords (zéro clic)."""
    y = np.array(x, dtype=np.float64, copy=True)
    n = len(y)
    k0 = min(n // 4, max(2, int(round(debut * SR))))
    if k0 > 1:
        u = np.linspace(0.0, 1.0, k0)
        y[:k0] *= 0.5 * (1.0 - np.cos(np.pi * u))
    k1 = min(n // 2, max(4, int(round(fin * SR))))
    if k1 > 1:
        u = np.linspace(0.0, 1.0, k1)
        y[-k1:] *= 0.5 * (1.0 + np.cos(np.pi * u))
    y[0] = 0.0
    y[-1] = 0.0
    return y


def limiteur_rapide(x, plafond=1.0, avance=0.0018, relache=0.045, bloc=8):
    """Limiteur à anticipation rapide par blocs de 0,18 ms (fidèle à bs.limiteur, 8x plus rapide)."""
    n = len(x)
    if n == 0:
        return x
    pad = (-n) % bloc
    xp = np.pad(np.abs(x), (0, pad))
    pk_b = xp.reshape(-1, bloc).max(axis=1)
    L_b = max(1, int(round(avance * SR / bloc)))
    ext = np.concatenate([pk_b, np.zeros(L_b)])
    la = np.lib.stride_tricks.sliding_window_view(ext, L_b + 1).max(axis=1)[:len(pk_b)]
    cible = np.minimum(1.0, plafond / (la + 1e-12))
    k = math.exp(-bloc / (relache * SR))
    gb = np.empty(len(cible), dtype=np.float64)
    cur = 1.0
    for i, v in enumerate(cible.tolist()):
        cur = v if v < cur else v + (cur - v) * k
        gb[i] = cur
    if L_b > 1:
        ker = np.ones(L_b) / L_b
        gb = np.convolve(np.concatenate([np.full(L_b, gb[0]), gb, np.full(L_b, gb[-1])]), ker, mode="same")[L_b:-L_b]
    t_b = (np.arange(len(gb)) + 0.5) * bloc
    g = np.interp(np.arange(n), t_b, gb)
    return x * g


def rms_db(x):
    return 20.0 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-12)


def crete_db(x):
    return 20.0 * math.log10(float(np.max(np.abs(x))) + 1e-12)


def master_epic(
    x,
    crete=-1.0,
    rms_cible=-11.5,
    max_drive=7.0,
    satur=1.38,
    fade_in=0.0015,
    fade_out=0.045,
    hi=9200.0,
    piece=(0.55, 0.11, 0.14, 240, 7200),
    g_rev=9901,
    silence_fenetre=None,
):
    """Chaîne de mastering unifiée AAA :
      1. Réverbération d'espace dédiée au skin
      2. Suppression DC + passe-bas doux 9,2 kHz
      3. Calibrage doux du drive du limiteur pour atteindre un RMS cohérent sans jamais écraser
      4. Saturation tanh douce + re-filtrage 9,2 kHz (élimine les harmoniques d'intermodulation > 9 kHz)
      5. Normalisation crête exacte à -1,0 dBFS + fondus cosinus début/fin (zéro clic).
    """
    y = np.array(x, dtype=np.float64, copy=True)
    if piece is not None:
        graine(g_rev)
        duree_r, tau_r, mix_r, lo_r, hi_r = piece
        y = reverb(y, duree_r, tau_r, mix_r, lo_r, hi_r)
    y = y - np.mean(y)
    y = adoucir(y, hi)
    # Pour Nova Finisher : garantit que la fenêtre de vide avant climax reste pure
    if silence_fenetre is not None:
        t_a, t_b, atten = silence_fenetre
        ia, ib = int(round(t_a * SR)), int(round(t_b * SR))
        w_n = ib - ia
        if w_n > 20:
            ramp = min(int(0.014 * SR), w_n // 3)
            env_s = np.ones(len(y))
            env_s[ia:ib] = atten
            env_s[ia:ia + ramp] = np.linspace(1.0, atten, ramp)
            env_s[ib - ramp:ib] = np.linspace(atten, 1.0, ramp)
            y *= env_s

    y = norm(y)
    cible_lin = 10.0 ** (crete / 20.0)

    def rendre(drive_db):
        z = limiteur_rapide(y * (10.0 ** (drive_db / 20.0)), plafond=1.0, avance=0.0018, relache=0.045)
        m = np.max(np.abs(z)) + 1e-12
        z = np.tanh(satur * z / m) / math.tanh(satur)
        z = adoucir(z, hi)
        z = z - np.mean(z)
        z = fondu_debut_fin(z, fade_in, fade_out)
        z *= cible_lin / (np.max(np.abs(z)) + 1e-12)
        return z

    z0 = rendre(0.0)
    r0 = rms_db(z0)
    if r0 >= rms_cible or max_drive <= 0.0:
        return z0

    lo_d, hi_d = 0.0, 0.0
    step = 0.75
    while hi_d < max_drive:
        nxt = min(max_drive, hi_d + step)
        if rms_db(rendre(nxt)) >= rms_cible:
            lo_d, hi_d = hi_d, nxt
            break
        lo_d, hi_d = nxt, nxt
    if hi_d > lo_d:
        for _ in range(7):
            mi = 0.5 * (lo_d + hi_d)
            if rms_db(rendre(mi)) < rms_cible:
                lo_d = mi
            else:
                hi_d = mi
    return rendre(hi_d)


# ============================================================ SYNTHÈSE PHYSIQUE & TEXTURES AAA
def env_cos(n, att_s, dec_s, tenue_s=0.0):
    """Enveloppe attaque cosinus + plateau + décroissance exponentielle."""
    t = np.arange(n) / SR
    a = np.ones(n)
    k = int(round(att_s * SR))
    if k > 1:
        k = min(k, n)
        a[:k] = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, k)))
    d = np.exp(-np.maximum(t - att_s - tenue_s, 0.0) / max(dec_s, 1e-4))
    return a * d


def cloche_douce(f, dur=0.9, dec=0.28, amp=1.0, ratio=2.0, indice=1.1, detune=0.0022):
    """Cloche / carillon FM velouté avec léger battement stéréo-like (jamais strident)."""
    t = T(dur)
    n = len(t)
    I = indice * np.exp(-t / max(dec * 0.35, 0.02))
    s1 = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * ratio * t))
    s2 = np.sin(2 * np.pi * f * (1.0 + detune) * t + 0.6 * I * np.sin(2 * np.pi * f * ratio * t) + 0.8)
    s = (0.68 * s1 + 0.32 * s2) * env_cos(n, 0.0025, dec)
    return amp * s


def note_harpe(f, dur=1.0, dec=0.35, amp=1.0, brillance=0.55):
    """Corde pincée chaleureuse (harpe dorée Seraph / koto Kitsune) par synthèse modale harmonique + pincement."""
    t = T(dur)
    n = len(t)
    s = np.zeros(n)
    harmoniques = [
        (1.0, 1.00, 1.00),
        (2.001, 0.52 * brillance, 0.65),
        (3.003, 0.28 * brillance, 0.42),
        (4.006, 0.14 * brillance, 0.28),
        (5.012, 0.07 * brillance, 0.18),
    ]
    for mult, a, dm in harmoniques:
        if f * mult > 7600:
            continue
        ph = rng.random() * 6.283
        s += a * np.sin(2 * np.pi * f * mult * t + ph) * np.exp(-t / max(dec * dm, 0.015))
    # Doux pincement de doigt / plectre
    pince = bande(bruit(min(dur, 0.02)), max(400, f * 0.8), min(6800, f * 4.5), 0.3) * env(min(dur, 0.02), 0.0004, 0.003)
    poser(s, norm(pince), 0.0, 0.18 * brillance)
    s *= env_cos(n, 0.002, dec * 1.4)
    return amp * norm(s)


def accord_prisme(freqs, dur=1.2, att=0.06, dec=0.45, amp=1.0, shimmer=0.25):
    """Accord soyeux verre/platine/céleste évolutif (Nova, Astral, Seraph)."""
    t = T(dur)
    n = len(t)
    s = np.zeros(n)
    for i, f in enumerate(freqs):
        w = 1.0 / (1.0 + 0.18 * i)
        ph1, ph2 = rng.random() * 6.283, rng.random() * 6.283
        vib = 1.0 + 0.0025 * np.sin(2 * np.pi * (3.2 + 0.7 * i) * t + ph1)
        s += w * np.sin(2 * np.pi * np.cumsum(f * vib) / SR + ph1)
        s += 0.45 * w * np.sin(2 * np.pi * f * 1.0035 * t + ph2)
        if f * 2.0 < 7200:
            s += shimmer * w * np.sin(2 * np.pi * f * 2.001 * t + ph2) * np.exp(-t / max(dec * 0.65, 0.08))
    e = env_cos(n, att, dec, max(0.0, dur * 0.25 - att))
    return amp * norm(s * e)


def gong_sanctuaire(f0=185.0, dur=1.8, amp=1.0, brillance=0.7):
    """Gong de sanctuaire / cloche de plongée en bronze : partiels inharmoniques chauds qui s'épanouissent."""
    t = T(dur)
    n = len(t)
    s = np.zeros(n)
    partiels = [
        (1.00, 1.00, 0.78),
        (1.52, 0.62, 0.60),
        (2.03, 0.55 * brillance, 0.48),
        (2.74, 0.36 * brillance, 0.36),
        (3.48, 0.24 * brillance, 0.25),
        (4.32, 0.15 * brillance, 0.17),
        (5.65, 0.09 * brillance, 0.12),
    ]
    for r, a, dec in partiels:
        f = f0 * r
        if f > 7000:
            continue
        ph = rng.random() * 6.283
        # Léger gonflement des partiels supérieurs après l'impact (effet bronze réel)
        batt = 1.0 + 0.18 * np.sin(2 * np.pi * rng.uniform(2.2, 5.8) * t + ph)
        s += a * batt * np.sin(2 * np.pi * f * t + ph) * np.exp(-t / (dec * dur * 0.55))
    # Impact de mailloche feutrée + attaque bronze
    poser(s, corps(f0 * 1.15, f0 * 0.58, 0.14, min(dur, 0.45)), 0.0, 0.75)
    poser(s, mat(200, 1800, 0.015, 0.08, 0.002), 0.0, 0.45)
    s *= env_cos(n, 0.004, dur * 0.52)
    return amp * norm(s)


def suzu_clochette(dur=0.45, amp=1.0, secousses=3, hauteur=1.0):
    """Clochette de sanctuaire japonaise suzu : bille métallique dans sphère creuse en laiton."""
    out = piste(dur)
    modes_suzu = (
        [2480, 3690, 4820, 6190],
        [0.095, 0.070, 0.048, 0.032],
        [0.85, 1.00, 0.65, 0.40],
    )
    for k in range(secousses):
        tk = (dur * 0.52) * k / max(1, secousses) + rng.uniform(0.0, 0.018)
        g = (1.0 - 0.18 * k) * rng.uniform(0.85, 1.05)
        poser(out, resonance(modes_suzu, min(0.28, dur - tk), 0.9, 0.1, battement=0.006, excit=0.0003, hauteur=hauteur * rng.uniform(0.98, 1.03)), tk, g)
        poser(out, etincelle(2800, 7800, 0.00035), tk, 0.35 * g)
    return amp * norm(out)


def hyoshigi_claque(amp=1.0, hauteur=1.0):
    """Claquement sec et résonant de bois laqué japonais (hyoshigi)."""
    d = 0.22
    out = piste(d)
    bois_laque = (
        [890, 1460, 2340, 3510],
        [0.038, 0.028, 0.018, 0.010],
        [0.75, 1.00, 0.78, 0.42],
    )
    poser(out, etincelle(1400, 7600, 0.00045), 0.0, 0.65)
    poser(out, resonance(bois_laque, d, 1.0, 0.0, battement=0.003, excit=0.00035, hauteur=hauteur), 0.0003, 1.0)
    poser(out, mat(550, 2600, 0.005, 0.04), 0.0, 0.55)
    poser(out, corps(340 * hauteur, 180 * hauteur, 0.015, 0.07), 0.0, 0.38)
    return amp * norm(out)


def papier_ofuda(dur=0.26, amp=1.0):
    """Bruissement vif et claquement de talisman en papier épais (ofuda)."""
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    b = bande(bruit(dur), 1100, 6800, 0.28)
    # Ondulation rapide du papier dans l'air
    mod = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * rng.uniform(11, 17) * t + rng.random() * 3.14))
    imp = np.zeros(n)
    k = max(4, int(dur * 38))
    imp[rng.integers(0, n, k)] += rng.exponential(0.8, k) * rng.choice([-1, 1], k)
    snap = bande(imp, 1600, 7400, 0.25)
    env_p = forme_cloche(n, 0.35, 3.2)
    return amp * norm((0.72 * norm(b) * mod + 0.45 * norm(snap)) * env_p)


def plumes_froisse(dur=0.38, amp=1.0, n_plumes=9, montant=True):
    """Déploiement soyeux de plumes métalliques dorées (Seraph)."""
    out = piste(dur)
    for i in range(n_plumes):
        frac = i / max(1, n_plumes - 1)
        ti = frac * dur * 0.62
        di = min(dur - ti, rng.uniform(0.09, 0.16))
        if di < 0.02:
            continue
        f_lo = (1400 + 1800 * frac) if montant else (3200 - 1500 * frac)
        f_hi = min(7800, f_lo * 2.4)
        s = bande(bruit(di), f_lo, f_hi, 0.3) * forme_cloche(int(round(di * SR)), 0.3, 3.5)
        poser(out, norm(s), ti, 0.45 + 0.35 * (frac if montant else 1 - frac))
        # Micro frémissement doré sur chaque plume
        f_or = (2100 + 1600 * frac) if montant else (3600 - 1300 * frac)
        poser(out, cloche_douce(f_or, min(0.18, dur - ti), 0.045, 0.14, 1.5, 0.5), ti + 0.005)
    return amp * norm(out)


def horlogerie_rouage(dur=0.35, cadence=0.032, amp=1.0, hauteur=1.0, accel=1.0):
    """Échappement et rouages d'astrolabe en laiton fin (Astral)."""
    out = piste(dur)
    rouage = ([2150, 3310, 4590, 5880], [0.016, 0.011, 0.007, 0.004], [0.75, 1.00, 0.68, 0.35])
    t = 0.0
    dt = cadence
    k = 0
    while t < dur - 0.03:
        h = hauteur * (1.0 + 0.03 * (k % 2) + 0.015 * k / 10.0)
        g = (0.75 + 0.25 * (k % 2)) * (0.65 + 0.35 * math.sin(math.pi * min(1.0, t / max(dur, 0.05))))
        poser(out, resonance(rouage, min(0.06, dur - t), 0.9, 0.1, battement=0.003, excit=0.00025, hauteur=h), t, g)
        poser(out, etincelle(2400, 7800, 0.00028), t, 0.4 * g)
        t += dt
        dt = max(0.016, dt * accel)
        k += 1
    # Très doux roulement de laiton dessous
    poser(out, bande(bruit(dur), 1800, 5200, 0.35) * forme_cloche(int(round(dur * SR)), 0.5, 2.5), 0.0, 0.14)
    return amp * norm(out)


def enclume_forge(amp=1.0, hauteur=1.0, dur=0.55):
    """Choc massif de forge bronze-basalte : enclume dense + coup sourd volcanique."""
    out = piste(dur)
    enclume = (
        [492, 836, 1348, 2115, 3190, 4420],
        [0.14, 0.16, 0.11, 0.075, 0.045, 0.025],
        [0.80, 1.00, 0.85, 0.65, 0.42, 0.22],
    )
    pierre = ([285, 470, 745, 1180], [0.045, 0.032, 0.020, 0.012], [1.0, 0.78, 0.50, 0.28])
    poser(out, etincelle(950, 7600, 0.00075), 0.0, 0.85)
    poser(out, corps(165 * hauteur, 62 * hauteur, 0.065, min(dur, 0.30)), 0.0, 0.95)
    poser(out, mat(160, 1350, 0.014, 0.08), 0.0, 0.80)
    poser(out, resonance(pierre, min(dur, 0.25), 1.0, -0.2, battement=0.002, excit=0.0006, hauteur=hauteur), 0.0004, 0.65)
    poser(out, resonance(enclume, dur, 1.0, -0.1, battement=0.0045, excit=0.0004, hauteur=hauteur), 0.0005, 0.82)
    return amp * norm(out)


def braise_crepite(dur=0.75, amp=1.0, densite=28.0, souffle_chaud=0.55):
    """Foyer basaltique : souffle thermique grave + crépitements secs de braise/magma."""
    out = piste(dur)
    n = len(out)
    # Souffle de chaleur grave et médium
    chaleur = bande(bruit(dur), 160, 1650, 0.35) * forme_cloche(n, 0.38, 2.8)
    gronde = bande(bruit(dur), 55, 220, 0.4) * forme_cloche(n, 0.45, 2.2)
    poser(out, norm(chaleur) * souffle_chaud + norm(gronde) * (0.45 * souffle_chaud), 0.0, 1.0)
    # Crépitements secs de lave / charbon
    nb = max(3, int(round(dur * densite)))
    for _ in range(nb):
        tc = rng.uniform(0.01, max(0.02, dur - 0.04))
        pop = bande(bruit(0.018), rng.uniform(1600, 3200), rng.uniform(5200, 7800), 0.25) * env(0.018, 0.00015, rng.uniform(0.0012, 0.0035))
        poser(out, norm(pop), tc, rng.uniform(0.25, 0.85))
    return amp * norm(out)


def vapeur_jet(dur=0.35, amp=1.0, lo=900, hi=6800, att=0.008, dec=0.11, f_corps=0.0):
    """Jet de vapeur / évent thermique / souffle cryo / purge pneumatique."""
    out = piste(dur)
    n = len(out)
    e = env_cos(n, att, dec, max(0.0, dur * 0.15 - att))
    s1 = norm(bande(bruit(dur), lo, hi, 0.3)) * e
    s2 = norm(bande(bruit(dur), max(180, lo * 0.35), min(hi, lo * 1.4), 0.35)) * env_cos(n, att * 1.5, dec * 1.2)
    out = 0.78 * s1 + 0.42 * s2
    if f_corps > 0:
        t = T(dur)
        out += 0.22 * np.sin(2 * np.pi * f_corps * t) * e
    return amp * norm(out)


def bobine_relais(f_hum=440.0, dur=0.18, amp=1.0, glisse=1.18):
    """Relais magnétique de bobine cuivre (Plasma) : clic céramique-cuivre + brève charge EM propre."""
    out = piste(dur)
    t = T(dur)
    n = len(t)
    relais = ([1890, 3140, 4720], [0.012, 0.008, 0.005], [0.85, 1.0, 0.55])
    poser(out, etincelle(2000, 7800, 0.00035), 0.0, 0.65)
    poser(out, resonance(relais, min(0.08, dur), 1.0, 0.0, battement=0.002), 0.0002, 0.75)
    poser(out, corps(280, 140, 0.014, min(0.08, dur)), 0.0, 0.42)
    # Charge magnétique douce (fondamentale + 2e harmonique, jamais agressive)
    f = f_hum * (glisse ** (t / max(dur, 0.01)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = (np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * env_cos(n, 0.004, dur * 0.38)
    poser(out, norm(hum), 0.002, 0.52)
    return amp * norm(out)


def arc_plasma(dur=0.40, amp=1.0, f_base=180.0, intensite=1.0):
    """Arc électrique plasma sculpté (impulsions ionisées + bourdonnement harmonique filtré < 8 kHz)."""
    out = piste(dur)
    n = len(out)
    t = np.arange(n) / SR
    # Impulsions d'arc modulées en rafale (effet haute tension organique)
    imp = np.zeros(n)
    k = max(8, int(round(dur * 240 * intensite)))
    idx = rng.integers(0, n, k)
    imp[idx] += rng.exponential(1.0, k) * rng.choice([-1, 1], k)
    # Enveloppe crépitante qui pulse
    pulse = 0.45 + 0.55 * (np.sin(2 * np.pi * rng.uniform(22, 36) * t + rng.random() * 6.28) > -0.15)
    crackle = norm(bande(imp * pulse, 1200, 7600, 0.28))
    # Corps électromagnétique (harmoniques chaudes contrôlées)
    buzz = np.zeros(n)
    for h, w in ((1, 0.8), (2, 0.55), (3, 0.38), (5, 0.22), (7, 0.12)):
        if f_base * h < 4800:
            buzz += w * np.sin(2 * np.pi * f_base * h * t + 0.4 * np.sin(2 * np.pi * 17 * t))
    buzz = norm(bande(buzz, 110, 4200, 0.3)) * pulse
    forme = env_cos(n, 0.005, dur * 0.42, max(0.0, dur * 0.25))
    out = (0.72 * crackle + 0.55 * buzz) * forme
    return amp * norm(out)


def verin_pneumatique(dur=0.28, amp=1.0, poids=1.0, avec_clank=True):
    """Vérin hydraulique/pneumatique Titan : *pssh* pressurisé suivi d'un *CLANK* acier lourd."""
    out = piste(dur)
    t_clank = dur * 0.46
    # Phase 1 : air comprimé + glissement chrome
    poser(out, vapeur_jet(t_clank + 0.06, 0.72, 750, 6200, 0.005, t_clank * 0.55), 0.0)
    gliss = bande(bruit(t_clank), 320, 2200, 0.3) * forme_cloche(int(round(t_clank * SR)), 0.5, 2.6)
    poser(out, norm(gliss), 0.0, 0.35)
    # Phase 2 : butée lourde fonte/chrome
    if avec_clank:
        acier = ([340, 612, 1085, 1840, 2910], [0.09, 0.07, 0.05, 0.032, 0.018], [0.9, 1.0, 0.82, 0.55, 0.30])
        poser(out, etincelle(900, 7400, 0.0007), t_clank, 0.80)
        poser(out, corps(148 / poids ** 0.25, 56 / poids ** 0.2, 0.055 * poids, min(dur - t_clank, 0.16)), t_clank, 1.0)
        poser(out, mat(140, 1250, 0.012, 0.07), t_clank, 0.78)
        poser(out, resonance(acier, max(0.08, dur - t_clank), 1.0, -0.15, battement=0.004, excit=0.0005), t_clank + 0.0005, 0.72)
    return amp * norm(out)


def sonar_ping(f0=740.0, dur=1.2, amp=1.0):
    """Ping sonar abyssal bathyscaphe (Kraken) : onde pure + harmonique sombre + résonance aquatique."""
    t = T(dur)
    n = len(t)
    # Légère dérive doppler abyssale
    f = f0 * (1.0 - 0.012 * (1.0 - np.exp(-t / 0.25)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (
        1.00 * np.sin(ph)
        + 0.36 * np.sin(2.0 * ph + 0.4) * np.exp(-t / (dur * 0.24))
        + 0.22 * np.sin(1.498 * ph + 1.1) * np.exp(-t / (dur * 0.32))
    )
    # Réflexion d'écho discret dans les abysses
    e = env_cos(n, 0.006, dur * 0.34)
    out = s * e
    poser(out, out * 0.26, 0.22)
    poser(out, out * 0.10, 0.44)
    return amp * norm(out)


def phase_spectre(f0=220.0, f1=68.0, dur=0.55, amp=1.0):
    """Onde spectrale furtive (Specter) : glissement sub-phase + souffle fantôme filtré en peigne."""
    t = T(dur)
    n = len(t)
    # Sub-phase propre
    f = f1 + (f0 - f1) * np.exp(-t / max(dur * 0.28, 0.05))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph) * env_cos(n, 0.012, dur * 0.36)
    # Souffle fantôme à filtrage en peigne (dédoublement spectral)
    b = bande(bruit(dur), 240, 3600, 0.32)
    delai = max(12, int(0.0038 * SR))
    peigne = b.copy()
    peigne[delai:] -= 0.72 * b[:-delai]
    peigne *= forme_cloche(n, 0.32, 3.0)
    return amp * norm(0.75 * norm(sub) + 0.55 * norm(peigne))


def glace_craque(amp=1.0, taille=1.0):
    """Craquement glacial net (Frostwyrm) : fracture sèche + modes cristallins propres."""
    d = 0.14 * max(0.7, taille)
    out = piste(d)
    cristal = (
        [2420 / taille ** 0.2, 3680 / taille ** 0.2, 5140 / taille ** 0.2, 6680 / taille ** 0.2],
        [0.032 * taille, 0.022 * taille, 0.014 * taille, 0.008 * taille],
        [0.75, 1.00, 0.72, 0.40],
    )
    poser(out, etincelle(2200, 8200, 0.00038), 0.0, 0.90)
    poser(out, resonance(cristal, d, 1.0, 0.15, battement=0.0035, excit=0.00025), 0.0002, 0.85)
    poser(out, mat(650, 2900, 0.0045, 0.04), 0.0, 0.45)
    poser(out, corps(260 / taille ** 0.2, 115 / taille ** 0.2, 0.016, 0.07), 0.0, 0.42)
    return amp * norm(out)


def eclats_glace(dur=1.1, n_eclats=48, amp=1.0, etalement=0.22):
    """Éclatement de glace et pluie de cristaux musicaux boréaux (Frostwyrm)."""
    out = piste(dur)
    gamme = [1480.0, 1760.0, 1975.5, 2217.5, 2637.0, 2960.0, 3520.0, 4435.0]
    poser(out, souffle(dur, 1800, 8200, 0.002, 0.09, 0.72), 0.0)
    for _ in range(n_eclats):
        tb = rng.exponential(dur * etalement)
        if tb > dur - 0.06:
            continue
        f = rng.choice(gamme) * rng.uniform(0.97, 1.04)
        dec = rng.uniform(0.035, 0.11)
        g = rng.uniform(0.28, 0.95) * (1.0 - 0.65 * tb / dur)
        modes_g = ([f, min(7800, f * 1.48), min(8200, f * 2.13)], [dec, dec * 0.6, dec * 0.35], [1.0, 0.55, 0.28])
        poser(out, resonance(modes_g, min(0.22, dur - tb), 1.0, 0.1, battement=0.004, excit=0.0002), tb, g)
    return amp * norm(out)


def roche_eboulement(dur=1.2, n_blocs=28, amp=1.0):
    """Éclatement de basalte et retombée de lourds blocs de pierre (Obsidian, Titan)."""
    out = piste(dur)
    poser(out, souffle(dur, 120, 1900, 0.004, 0.18, 0.85), 0.0)
    pierre = ([210, 385, 670, 1190], [0.045, 0.032, 0.020, 0.012], [1.0, 0.8, 0.5, 0.25])
    for i in range(n_blocs):
        tb = (rng.random() ** 1.45) * (dur - 0.09)
        h = rng.uniform(0.68, 1.45)
        g = rng.uniform(0.28, 0.95) * (1.0 - 0.55 * tb / dur)
        poser(out, corps(135 * h, 52 * h, 0.032, 0.12), tb, 0.72 * g)
        poser(out, mat(180 * h, 1400 * h, 0.009, 0.05), tb, 0.75 * g)
        poser(out, resonance(pierre, min(0.14, dur - tb), 0.8, -0.25, battement=0.002, hauteur=h), tb, 0.55 * g)
    return amp * norm(out)


def balise_ambre(f0=987.8, dur=0.22, amp=1.0):
    """Verrouillage d'une balise de chantier ambre au sol (Titan) : pieu acier + bip ambre industriel."""
    out = piste(dur)
    acier = ([520, 940, 1680, 2740], [0.04, 0.03, 0.02, 0.012], [0.9, 1.0, 0.6, 0.3])
    poser(out, corps(160, 68, 0.032, 0.12), 0.0, 0.85)
    poser(out, mat(200, 1600, 0.008, 0.05), 0.0, 0.65)
    poser(out, resonance(acier, 0.12, 0.9, -0.1), 0.0005, 0.65)
    # Double bip industriel ambre propre
    t = T(0.14)
    bip = (np.sin(2 * np.pi * f0 * t) + 0.22 * np.sin(2 * np.pi * f0 * 2 * t)) * env_cos(len(t), 0.002, 0.038)
    poser(out, norm(bip), 0.012, 0.52)
    return amp * norm(out)


def sifflement_chute(dur=0.28, f0=1850.0, f1=340.0, amp=1.0):
    """Sifflement de chute lourde (bélier cinétique Titan qui plonge du ciel)."""
    t = T(dur)
    n = len(t)
    s_ton = balayage_sin(f0, f1, dur, "exp") * 0.55 + balayage_sin(f0 * 1.49, f1 * 1.49, dur, "exp") * 0.22
    air = filtre_mobile(bruit(dur), lambda tt: max(180, f0 * (f1 / f0) ** (tt / dur) * 0.6),
                        lambda tt: min(7600, f0 * (f1 / f0) ** (tt / dur) * 2.2))
    cresc = (t / max(dur, 1e-4)) ** 1.45 * np.clip((dur - t) / 0.015, 0.0, 1.0)
    return amp * norm((0.62 * norm(s_ton) + 0.68 * norm(air)) * cresc)


def aspiration_vide(dur=0.22, amp=1.0, f0=1400.0, f1=160.0):
    """Aspiration dramatique dans le vide (Nova avant la supernova) : souffle inversé qui se pince au silence."""
    t = T(dur)
    n = len(t)
    u = t / max(dur, 1e-4)
    # Monte fortement jusqu'à 88% puis coupe net en douceur
    envel = (u ** 1.9) * np.clip((1.0 - u) / 0.12, 0.0, 1.0)
    b = filtre_mobile(bruit(dur), lambda tt: max(140, f0 * (f1 / f0) ** (tt / dur) * 0.55),
                      lambda tt: min(7200, f0 * (f1 / f0) ** (tt / dur) * 1.8))
    ton = balayage_sin(f0 * 0.5, f1 * 0.5, dur, "exp") + 0.4 * balayage_sin(f0, f1, dur, "exp")
    return amp * norm((0.68 * norm(b) + 0.55 * norm(ton)) * envel)


# ============================================================ PROFILS PHYSIQUES DES 10 SKINS
# Chaque skin possède ses propres modes (carcasse, barillet, chien, petites, cartouche, douille),
# sa gamme musicale / fréquences repères, et sa réverbération dédiée.
PROFILS = {
    "Astral": {
        "seed": 1000,
        "carcasse": ([680, 1085, 1612, 2340, 3180, 4290], [0.11, 0.095, 0.075, 0.055, 0.038, 0.024], [0.75, 1.0, 0.88, 0.68, 0.48, 0.28]),
        "barillet": ([1320, 2060, 2940, 3980, 5120], [0.075, 0.058, 0.042, 0.028, 0.018], [0.80, 1.0, 0.82, 0.55, 0.32]),
        "chien": ([2640, 3810, 5190], [0.014, 0.010, 0.006], [1.0, 0.82, 0.50]),
        "petites": ([3120, 4490, 5780], [0.008, 0.006, 0.004], [1.0, 0.72, 0.45]),
        "cartouche": ([1560, 2480, 3690], [0.016, 0.012, 0.008], [1.0, 0.75, 0.45]),
        "douille": ([2950, 4120, 5480], [0.055, 0.038, 0.022], [1.0, 0.65, 0.35]),
        "notes": [587.3, 659.3, 740.0, 880.0, 987.8, 1174.7, 1480.0, 1760.0],  # Ré maj pentatonique
        "piece": (0.72, 0.14, 0.18, 260, 7400),
        "poids": 0.95,
    },
    "Obsidian": {
        "seed": 2000,
        "carcasse": ([412, 688, 1065, 1620, 2390, 3310], [0.10, 0.088, 0.068, 0.048, 0.032, 0.020], [0.90, 1.0, 0.85, 0.65, 0.42, 0.24]),
        "barillet": ([760, 1240, 1890, 2710, 3680], [0.068, 0.052, 0.038, 0.025, 0.016], [0.90, 1.0, 0.78, 0.50, 0.28]),
        "chien": ([1890, 2860, 4120], [0.015, 0.010, 0.006], [1.0, 0.82, 0.48]),
        "petites": ([2240, 3390, 4680], [0.008, 0.006, 0.004], [1.0, 0.75, 0.42]),
        "cartouche": ([980, 1590, 2410], [0.015, 0.010, 0.007], [1.0, 0.75, 0.42]),
        "douille": ([1840, 2790, 3920], [0.042, 0.028, 0.018], [1.0, 0.65, 0.35]),
        "notes": [293.7, 349.2, 440.0, 523.3, 659.3],
        "piece": (0.68, 0.13, 0.16, 150, 6200),
        "poids": 1.28,
    },
    "Seraph": {
        "seed": 3000,
        "carcasse": ([820, 1310, 1980, 2840, 3920, 5120], [0.11, 0.095, 0.075, 0.052, 0.036, 0.022], [0.70, 1.0, 0.90, 0.70, 0.48, 0.28]),
        "barillet": ([1480, 2290, 3280, 4410, 5580], [0.078, 0.060, 0.042, 0.028, 0.018], [0.78, 1.0, 0.84, 0.58, 0.34]),
        "chien": ([2980, 4210, 5620], [0.014, 0.010, 0.006], [1.0, 0.82, 0.52]),
        "petites": ([3420, 4810, 6120], [0.009, 0.006, 0.004], [1.0, 0.75, 0.46]),
        "cartouche": ([1720, 2680, 3940], [0.018, 0.013, 0.009], [1.0, 0.76, 0.48]),
        "douille": ([3180, 4460, 5890], [0.062, 0.044, 0.026], [1.0, 0.68, 0.38]),
        "notes": [523.3, 659.3, 784.0, 987.8, 1174.7, 1480.0, 1568.0],  # Do Lydien / Maj9
        "piece": (0.82, 0.17, 0.20, 280, 7600),
        "poids": 0.90,
    },
    "Specter": {
        "seed": 4000,
        "carcasse": ([610, 980, 1540, 2280, 3260], [0.032, 0.025, 0.018, 0.013, 0.009], [0.85, 1.0, 0.78, 0.52, 0.28]),
        "barillet": ([1180, 1890, 2790, 3920], [0.024, 0.018, 0.013, 0.009], [0.85, 1.0, 0.70, 0.42]),
        "chien": ([2520, 3680, 4960], [0.007, 0.005, 0.0035], [1.0, 0.80, 0.48]),
        "petites": ([2940, 4280, 5590], [0.0045, 0.0035, 0.0025], [1.0, 0.75, 0.42]),
        "cartouche": ([1380, 2190, 3310], [0.008, 0.006, 0.004], [1.0, 0.72, 0.42]),
        "douille": ([2450, 3580, 4790], [0.022, 0.015, 0.010], [1.0, 0.62, 0.32]),
        "notes": [110.0, 146.8, 220.0, 329.6, 740.0, 1480.0],
        "piece": (0.38, 0.065, 0.09, 220, 6200),
        "poids": 0.88,
    },
    "Plasma": {
        "seed": 5000,
        "carcasse": ([920, 1490, 2260, 3290, 4520], [0.055, 0.044, 0.034, 0.024, 0.015], [0.78, 1.0, 0.84, 0.60, 0.34]),
        "barillet": ([1580, 2490, 3620, 4920], [0.042, 0.032, 0.022, 0.014], [0.82, 1.0, 0.75, 0.45]),
        "chien": ([2840, 4120, 5580], [0.010, 0.007, 0.0045], [1.0, 0.85, 0.55]),
        "petites": ([3320, 4690, 6080], [0.006, 0.0045, 0.003], [1.0, 0.78, 0.48]),
        "cartouche": ([1640, 2610, 3890], [0.012, 0.009, 0.006], [1.0, 0.75, 0.46]),
        "douille": ([2890, 4180, 5540], [0.035, 0.024, 0.015], [1.0, 0.65, 0.35]),
        "notes": [440.0, 554.4, 659.3, 880.0, 987.8, 1318.5, 1760.0],
        "piece": (0.52, 0.095, 0.13, 280, 7400),
        "poids": 0.96,
    },
    "Kitsune": {
        "seed": 6000,
        "carcasse": ([840, 1380, 2190, 3260, 4580], [0.062, 0.048, 0.034, 0.022, 0.014], [0.85, 1.0, 0.80, 0.52, 0.30]),
        "barillet": ([1260, 2040, 3080, 4290], [0.048, 0.036, 0.025, 0.016], [0.85, 1.0, 0.74, 0.42]),
        "chien": ([2410, 3620, 5020], [0.012, 0.0085, 0.0055], [1.0, 0.82, 0.50]),
        "petites": ([2890, 4260, 5690], [0.008, 0.0055, 0.0035], [1.0, 0.75, 0.45]),
        "cartouche": ([1420, 2280, 3460], [0.015, 0.011, 0.007], [1.0, 0.76, 0.44]),
        "douille": ([2680, 3910, 5240], [0.048, 0.034, 0.020], [1.0, 0.68, 0.38]),
        "notes": [587.3, 622.3, 784.0, 880.0, 932.3, 1174.7, 1244.5, 1568.0],  # Hirajoshi
        "piece": (0.74, 0.145, 0.17, 250, 7300),
        "poids": 0.92,
    },
    "Kraken": {
        "seed": 7000,
        "carcasse": ([465, 782, 1260, 1920, 2780, 3820], [0.125, 0.105, 0.082, 0.056, 0.036, 0.022], [0.88, 1.0, 0.86, 0.64, 0.40, 0.22]),
        "barillet": ([890, 1460, 2240, 3190, 4280], [0.082, 0.064, 0.045, 0.030, 0.018], [0.88, 1.0, 0.78, 0.52, 0.28]),
        "chien": ([2140, 3190, 4460], [0.016, 0.011, 0.007], [1.0, 0.80, 0.48]),
        "petites": ([2580, 3780, 5090], [0.009, 0.0065, 0.004], [1.0, 0.74, 0.42]),
        "cartouche": ([1120, 1840, 2790], [0.018, 0.013, 0.008], [1.0, 0.76, 0.45]),
        "douille": ([2180, 3240, 4490], [0.058, 0.040, 0.024], [1.0, 0.66, 0.36]),
        "notes": [185.0, 370.0, 554.4, 740.0, 1108.7],
        "piece": (0.80, 0.16, 0.19, 160, 6400),
        "poids": 1.20,
    },
    "Titan": {
        "seed": 8000,
        "carcasse": ([365, 620, 1020, 1590, 2360, 3280], [0.095, 0.078, 0.058, 0.040, 0.026, 0.016], [0.95, 1.0, 0.84, 0.60, 0.38, 0.20]),
        "barillet": ([690, 1150, 1790, 2610, 3590], [0.062, 0.048, 0.034, 0.022, 0.014], [0.92, 1.0, 0.76, 0.48, 0.26]),
        "chien": ([1760, 2690, 3890], [0.014, 0.010, 0.006], [1.0, 0.82, 0.48]),
        "petites": ([2180, 3290, 4580], [0.008, 0.006, 0.004], [1.0, 0.74, 0.42]),
        "cartouche": ([910, 1510, 2340], [0.014, 0.010, 0.006], [1.0, 0.76, 0.44]),
        "douille": ([1720, 2640, 3780], [0.040, 0.028, 0.018], [1.0, 0.65, 0.34]),
        "notes": [220.0, 329.6, 440.0, 659.3, 880.0, 1174.7],
        "piece": (0.62, 0.115, 0.15, 140, 6500),
        "poids": 1.38,
    },
    "Nova": {
        "seed": 9000,
        "carcasse": ([890, 1440, 2180, 3160, 4390, 5620], [0.105, 0.088, 0.068, 0.048, 0.032, 0.020], [0.72, 1.0, 0.88, 0.68, 0.46, 0.26]),
        "barillet": ([1540, 2410, 3490, 4720], [0.072, 0.055, 0.038, 0.024], [0.78, 1.0, 0.80, 0.50]),
        "chien": ([2890, 4180, 5610], [0.012, 0.0085, 0.0055], [1.0, 0.82, 0.50]),
        "petites": ([3360, 4780, 6180], [0.007, 0.005, 0.0035], [1.0, 0.76, 0.45]),
        "cartouche": ([1690, 2690, 3980], [0.016, 0.012, 0.008], [1.0, 0.75, 0.46]),
        "douille": ([3120, 4420, 5810], [0.055, 0.038, 0.022], [1.0, 0.66, 0.36]),
        "notes": [622.3, 784.0, 932.3, 1174.7, 1396.9, 1864.7],  # Mib Maj9 prismatique
        "piece": (0.78, 0.16, 0.18, 280, 7600),
        "poids": 0.90,
    },
    "Frostwyrm": {
        "seed": 10000,
        "carcasse": ([960, 1580, 2460, 3590, 4880, 6140], [0.085, 0.068, 0.050, 0.035, 0.022, 0.014], [0.75, 1.0, 0.88, 0.68, 0.46, 0.26]),
        "barillet": ([1680, 2640, 3840, 5190], [0.062, 0.046, 0.032, 0.020], [0.80, 1.0, 0.78, 0.48]),
        "chien": ([3080, 4420, 5890], [0.011, 0.008, 0.005], [1.0, 0.84, 0.52]),
        "petites": ([3560, 4980, 6340], [0.0065, 0.0048, 0.0032], [1.0, 0.76, 0.46]),
        "cartouche": ([1840, 2890, 4240], [0.015, 0.011, 0.007], [1.0, 0.76, 0.46]),
        "douille": ([3340, 4720, 6120], [0.052, 0.036, 0.022], [1.0, 0.68, 0.38]),
        "notes": [740.0, 880.0, 987.8, 1108.7, 1318.5, 1480.0, 1760.0],  # Fa# min pentatonique boréale
        "piece": (0.70, 0.14, 0.17, 300, 7800),
        "poids": 1.02,
    },
}


# ============================================================ COUCHES MÉCANIQUES ADAPTÉES AU SKIN
def meca_chien_arme(skin, g_off=0):
    """Armement du chien dans les matériaux exacts du skin (double clic *tch-tchk*)."""
    P = PROFILS[skin]
    graine(P["seed"] + 11 + g_off)
    w = P["poids"]
    d = 0.26
    out = piste(d)
    poser(out, etincelle(1900 / w ** 0.3, 8200, 0.0004), 0.0, 0.50)
    poser(out, resonance(P["petites"], 0.055, 1.0, hauteur=0.94), 0.0003, 0.45)
    c2 = 0.024 * (w ** 0.25)
    poser(out, etincelle(1400 / w ** 0.3, 8200, 0.00055), c2, 0.85)
    poser(out, resonance(P["chien"], 0.09, 1.05, hauteur=0.96), c2 + 0.0003, 0.78)
    poser(out, resonance(P["carcasse"], d - c2, 0.78, -0.1), c2 + 0.0005, 0.40)
    poser(out, mat(260 / w ** 0.2, 1800, 0.006 * w), c2, 0.46)
    poser(out, corps(235 / w ** 0.3, 105 / w ** 0.3, 0.016 * w, 0.11), c2, 0.48)
    return norm(out)


def meca_clic_skin(skin, hauteur=1.0, amp=1.0, g_off=0):
    """Indexation / déverrouillage dans les matériaux exacts du skin."""
    P = PROFILS[skin]
    graine(P["seed"] + 21 + g_off)
    w = P["poids"]
    d = 0.13
    out = piste(d)
    poser(out, etincelle(2100 * hauteur / w ** 0.25, 8000, 0.00036), 0.0, 0.80)
    poser(out, resonance(P["petites"], 0.065, 1.15, hauteur=0.96 * hauteur), 0.0003, 0.65)
    poser(out, resonance(P["barillet"], d, 0.42, hauteur=hauteur), 0.0005, 0.28)
    poser(out, corps(380 * hauteur / w ** 0.25, 185 * hauteur / w ** 0.25, 0.007 * w, 0.045), 0.0, 0.24)
    return amp * norm(out)


def meca_cliquet_skin(skin, hauteur=1.0, amp=1.0, g_off=0):
    """Tic fin de cliquet de barillet dans le matériau du skin."""
    P = PROFILS[skin]
    graine(P["seed"] + 31 + g_off)
    d = 0.085
    out = piste(d)
    poser(out, etincelle(2400 * hauteur, 8200, 0.0003), 0.0, 0.72)
    poser(out, resonance(P["petites"], 0.055, 0.95, hauteur=1.05 * hauteur), 0.0002, 0.65)
    poser(out, resonance(P["barillet"], d, 0.28, 0.2, hauteur=hauteur), 0.0004, 0.22)
    return amp * norm(out)


def meca_paume_skin(skin, amp=1.0, g_off=0):
    """L'arme se cale dans la paume avec le poids et la résonance propre au skin."""
    P = PROFILS[skin]
    graine(P["seed"] + 41 + g_off)
    w = P["poids"]
    d = 0.26
    out = piste(d)
    poser(out, corps(155 / w ** 0.28, 70 / w ** 0.25, 0.026 * w, 0.16), 0.0, 0.72)
    poser(out, mat(105, 820, 0.015 * w, 0.11, 0.0014), 0.0, 1.0)
    poser(out, resonance(P["petites"], 0.06, 1.2, hauteur=0.88), 0.006, 0.26)
    poser(out, resonance(P["carcasse"], 0.18, 0.45, -0.25), 0.006, 0.15)
    return amp * norm(out)


def meca_verrou_skin(skin, amp=1.0, hauteur=1.0, g_off=0):
    """Verrouillage franc (fermeture barillet ou lock de sortie) propre au skin."""
    P = PROFILS[skin]
    graine(P["seed"] + 51 + g_off)
    w = P["poids"]
    d = 0.42
    out = piste(d)
    poser(out, etincelle(1100 / w ** 0.25, 8400, 0.00075), 0.0, 1.0)
    poser(out, resonance(P["barillet"], 0.30, 1.0, 0.15, hauteur=hauteur), 0.0005, 0.76)
    poser(out, resonance(P["carcasse"], d, 1.0, 0.0, hauteur=hauteur), 0.0008, 0.56)
    poser(out, mat(200 / w ** 0.2, 1850, 0.009 * w), 0.0, 0.60)
    poser(out, corps(225 / w ** 0.28, 96 / w ** 0.25, 0.030 * w, 0.20), 0.0, 0.62)
    poser(out, etincelle(2300, 8200, 0.0004), 0.0045, 0.62)
    poser(out, resonance(P["chien"], 0.09, 1.15, hauteur=1.04 * hauteur, excit=0.0003), 0.0048, 0.78)
    return amp * norm(out)


# ============================================================ 1. SORTIE (10 SKINS)
DUREES_SORTIE = {
    "Astral": 0.88, "Obsidian": 0.94, "Seraph": 0.86, "Specter": 0.80, "Plasma": 0.90,
    "Kitsune": 0.88, "Kraken": 0.92, "Titan": 0.96, "Nova": 0.86, "Frostwyrm": 0.90,
}


def generer_sortie(skin):
    P = PROFILS[skin]
    d = DUREES_SORTIE[skin]
    graine(P["seed"] + 100)
    out = piste(d)

    if skin == "Astral":
        # draw 0.00-0.28, astrolabe horlogerie 0.14-0.36, lock laiton 0.38, chien 0.44
        poser(out, frottement(0.24, 700, 650, 3400, g=P["seed"] + 101), 0.00, 0.34)
        poser(out, souffle_geste(0.28, 360, 1450, 720, 0.46, g=P["seed"] + 102), 0.00, 0.42)
        poser(out, horlogerie_rouage(0.23, 0.030, 0.56, 1.05, 0.93), 0.14)
        poser(out, accord_prisme([P["notes"][0], P["notes"][3], P["notes"][5]], 0.48, 0.035, 0.20, 0.26), 0.18)
        poser(out, meca_verrou_skin(skin, 0.86, 1.06, 1), 0.38)
        poser(out, cloche_douce(P["notes"][5], 0.42, 0.15, 0.32, 2.0, 0.9), 0.382)
        poser(out, meca_chien_arme(skin, 1), 0.44, 0.95)
        poser(out, cloche_douce(P["notes"][6], 0.38, 0.13, 0.22, 2.0, 0.7), 0.465)

    elif skin == "Obsidian":
        # lourde levée 0.00-0.32, sifflement évents 0.24, enclume lock 0.42, chien lourd 0.50
        poser(out, souffle_geste(0.32, 190, 820, 380, 0.50, g=P["seed"] + 101, corps_grave=0.45), 0.00, 0.52)
        poser(out, frottement(0.26, 650, 450, 2600, g=P["seed"] + 102), 0.02, 0.32)
        poser(out, vapeur_jet(0.24, 0.56, 750, 5600, 0.008, 0.075), 0.24)
        poser(out, braise_crepite(0.42, 0.34, 24.0, 0.45), 0.24)
        poser(out, enclume_forge(0.95, 0.96, 0.46), 0.42)
        poser(out, meca_chien_arme(skin, 2), 0.50, 0.96)
        poser(out, corps(125, 52, 0.055, 0.22), 0.50, 0.45)

    elif skin == "Seraph":
        # levée gracieuse 0.00-0.26, déploiement plumes 0.18-0.34, carillon-verrou doré 0.38, chien 0.44
        poser(out, souffle_geste(0.26, 420, 1750, 880, 0.45, g=P["seed"] + 101, corps_grave=0.16), 0.00, 0.42)
        poser(out, plumes_froisse(0.20, 0.62, 8, True), 0.18)
        poser(out, meca_verrou_skin(skin, 0.85, 1.05, 3), 0.38)
        poser(out, cloche_douce(P["notes"][3], 0.44, 0.16, 0.36, 2.0, 0.9), 0.38)
        poser(out, note_harpe(P["notes"][4], 0.42, 0.16, 0.30, 0.65), 0.405)
        poser(out, meca_chien_arme(skin, 3), 0.44, 0.92)
        poser(out, note_harpe(P["notes"][6], 0.38, 0.14, 0.24, 0.60), 0.465)

    elif skin == "Specter":
        # snap-draw furtif 0.00-0.24, verrou silencieux sec *snick-clack* 0.30, chien discret 0.36
        poser(out, souffle_geste(0.24, 340, 1750, 640, 0.38, g=P["seed"] + 101, corps_grave=0.28), 0.00, 0.62)
        poser(out, frottement(0.20, 1200, 900, 4800, g=P["seed"] + 102), 0.01, 0.42)
        # *snick-clack* ultra-propre titane amorti à 0.30 (deux étages à 18 ms)
        poser(out, meca_clic_skin(skin, 1.12, 0.78, 4), 0.30)
        poser(out, meca_verrou_skin(skin, 0.92, 1.02, 4), 0.318)
        poser(out, phase_spectre(210, 58, 0.44, 0.68), 0.30)
        poser(out, meca_chien_arme(skin, 4), 0.36, 0.88)
        poser(out, cloche_douce(1480.0, 0.32, 0.10, 0.22, 2.0, 0.42), 0.382)

    elif skin == "Plasma":
        # levée 0.00-0.26, cascade 4 bobines 0.12/0.19/0.26/0.33, verrou magnétique 0.40, chien 0.46
        poser(out, souffle_geste(0.26, 380, 1550, 740, 0.44, g=P["seed"] + 101), 0.00, 0.38)
        freqs_b = [370.0, 440.0, 523.3, 659.3]
        for idx, tb in enumerate((0.12, 0.19, 0.26, 0.33)):
            poser(out, bobine_relais(freqs_b[idx], 0.15, 0.56 + 0.06 * idx, 1.15), tb)
        poser(out, meca_verrou_skin(skin, 0.92, 1.04, 5), 0.40)
        poser(out, corps(185, 78, 0.035, 0.15), 0.40, 0.58)
        poser(out, arc_plasma(0.14, 0.34, 240.0, 0.8), 0.402)
        poser(out, meca_chien_arme(skin, 5), 0.46, 0.92)
        poser(out, cloche_douce(880.0, 0.32, 0.11, 0.22, 2.0, 0.7), 0.482)

    elif skin == "Kitsune":
        # twirl agile 0.00-0.34, clochette suzu & ofuda 0.28, claque bois laqué 0.38, chien 0.44
        poser(out, souffle_geste(0.22, 420, 1850, 820, 0.42, g=P["seed"] + 101), 0.00, 0.44)
        poser(out, souffle_geste(0.20, 480, 2100, 920, 0.48, g=P["seed"] + 102), 0.14, 0.40)
        poser(out, papier_ofuda(0.24, 0.52), 0.22)
        poser(out, suzu_clochette(0.32, 0.58, 3, 1.04), 0.28)
        poser(out, hyoshigi_claque(0.95, 1.02), 0.38)
        poser(out, meca_chien_arme(skin, 6), 0.44, 0.88)
        poser(out, note_harpe(P["notes"][3], 0.38, 0.14, 0.28, 0.72), 0.46)
        poser(out, note_harpe(P["notes"][5], 0.34, 0.12, 0.22, 0.65), 0.50)

    elif skin == "Kraken":
        # levée maritime 0.00-0.30, vanne laiton & vapeur 0.24-0.42, claquement aiguille manomètre 0.44, chien 0.50
        poser(out, souffle_geste(0.30, 220, 960, 440, 0.48, g=P["seed"] + 101, corps_grave=0.40), 0.00, 0.48)
        poser(out, nuee(0.36, 16, 0.10, 2.2, 6.2, 0.30, alpha=1.8, sigma=(0.1, 0.5)), 0.06)
        # Vanne laiton (3 crans) + jet de vapeur
        for tv in (0.24, 0.30, 0.36):
            poser(out, meca_cliquet_skin(skin, 0.85, 0.45, int(tv * 100)), tv)
        poser(out, vapeur_jet(0.22, 0.62, 1100, 6200, 0.008, 0.075), 0.25)
        # Claquement aiguille manomètre + ping verre
        poser(out, meca_verrou_skin(skin, 0.82, 1.08, 7), 0.44)
        poser(out, cloche_douce(2620.0, 0.20, 0.055, 0.32, 1.41, 0.8), 0.442)
        poser(out, meca_chien_arme(skin, 7), 0.50, 0.96)
        poser(out, gong_sanctuaire(210.0, 0.38, 0.34, 0.55), 0.52)

    elif skin == "Titan":
        # lourde levée industrielle 0.00-0.34, vérins pneumatiques *pssh-CLANK* 0.28-0.46, gros verrou acier 0.48, chien 0.56
        poser(out, souffle_geste(0.34, 170, 740, 340, 0.52, g=P["seed"] + 101, corps_grave=0.52), 0.00, 0.52)
        poser(out, frottement(0.24, 520, 380, 2100, g=P["seed"] + 102), 0.04, 0.26)
        poser(out, verin_pneumatique(0.22, 0.85, 1.25, True), 0.28)
        poser(out, meca_verrou_skin(skin, 1.00, 0.92, 8), 0.48)
        poser(out, corps(120, 46, 0.06, 0.24), 0.48, 0.55)
        poser(out, meca_chien_arme(skin, 8), 0.56, 0.95)
        poser(out, vapeur_jet(0.18, 0.32, 950, 5200, 0.006, 0.055), 0.59)

    elif skin == "Nova":
        # arc fluide zéro-g 0.00-0.30, anneaux orbitaux harmoniques 0.22-0.40, verrou platine 0.42, chien 0.48
        poser(out, souffle_geste(0.30, 440, 1950, 920, 0.46, g=P["seed"] + 101, corps_grave=0.20), 0.00, 0.48)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3]], 0.46, 0.04, 0.20, 0.48, 0.34), 0.21)
        poser(out, meca_verrou_skin(skin, 0.88, 1.06, 9), 0.42)
        poser(out, cloche_douce(P["notes"][4], 0.38, 0.14, 0.36, 2.0, 0.65), 0.422)
        poser(out, meca_chien_arme(skin, 9), 0.48, 0.92)
        poser(out, cloche_douce(P["notes"][5], 0.34, 0.13, 0.24, 2.0, 0.55), 0.502)

    elif skin == "Frostwyrm":
        # slash rapide 0.00-0.28, crocs givrés qui claquent 0.26, souffle cryo & verrou 0.42, chien 0.48
        poser(out, souffle_geste(0.28, 480, 2600, 980, 0.38, g=P["seed"] + 101, corps_grave=0.30), 0.00, 0.58)
        poser(out, glace_craque(0.86, 0.94), 0.26)
        poser(out, glace_craque(0.65, 0.80), 0.292)
        poser(out, vapeur_jet(0.32, 0.66, 1300, 7400, 0.006, 0.11), 0.40)
        poser(out, meca_verrou_skin(skin, 0.92, 1.06, 10), 0.42)
        poser(out, meca_chien_arme(skin, 10), 0.48, 0.95)
        poser(out, eclats_glace(0.40, 18, 0.46, 0.30), 0.485)
        poser(out, accord_prisme([P["notes"][0], P["notes"][3]], 0.38, 0.015, 0.16, 0.26, 0.28), 0.49)

    return master_epic(
        out, crete=-1.0, rms_cible=-12.2, max_drive=5.8, satur=1.35,
        fade_in=0.0025, fade_out=0.045, piece=P["piece"], g_rev=P["seed"] + 199,
    )


# ============================================================ 2. INSPECT (10 SKINS)
DUREES_INSPECT = {
    "Astral": 4.25, "Obsidian": 4.15, "Seraph": 4.35, "Specter": 4.05, "Plasma": 4.25,
    "Kitsune": 4.45, "Kraken": 4.35, "Titan": 4.25, "Nova": 4.35, "Frostwyrm": 4.25,
}


def generer_inspect(skin):
    P = PROFILS[skin]
    d = DUREES_INSPECT[skin]
    graine(P["seed"] + 200)
    out = piste(d)

    if skin == "Astral":
        # levée 0.10, roulement barillet laiton 0.55-1.55 (6 tics doux),
        # déploiement astrolabe & accord céleste 1.85-2.95, repli horloger 3.45, paume 3.72
        poser(out, souffle_geste(0.38, 300, 1200, 580, 0.38, g=P["seed"] + 201), 0.10, 0.42)
        poser(out, frottement(0.26, 700, 600, 3200, g=P["seed"] + 202), 0.14, 0.26)
        poser(out, rotation(1.02, P["seed"] + 203, True), 0.55, 0.12)
        tics = (0.58, 0.72, 0.88, 1.06, 1.27, 1.50)
        for k, tc in enumerate(tics):
            poser(out, meca_cliquet_skin(skin, 1.04 - 0.015 * k, 0.62 - 0.05 * k, k), tc)
            poser(out, cloche_douce(P["notes"][k % 6], 0.35, 0.11, 0.18, 2.0, 0.7), tc + 0.006)
        # Déploiement astrolabe & accord céleste 1.85-2.95
        poser(out, souffle_geste(0.36, 360, 1400, 680, 0.42, g=P["seed"] + 204), 1.72, 0.35)
        poser(out, horlogerie_rouage(0.45, 0.032, 0.65, 1.0, 0.96), 1.85)
        poser(out, meca_clic_skin(skin, 1.08, 0.60, 20), 1.85)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][5]], 1.35, 0.14, 0.55, 0.62, 0.32), 1.92)
        for k, f in enumerate((P["notes"][3], P["notes"][5], P["notes"][6], P["notes"][7])):
            poser(out, cloche_douce(f, 0.55, 0.22, 0.34, 2.0, 0.8), 2.18 + 0.18 * k)
        # Repli horloger 3.45 & paume 3.72
        poser(out, horlogerie_rouage(0.24, 0.028, 0.58, 0.95, 1.04), 3.30)
        poser(out, meca_verrou_skin(skin, 0.82, 1.02, 21), 3.45)
        poser(out, souffle_geste(0.30, 340, 1250, 560, 0.40, g=P["seed"] + 205), 3.46, 0.36)
        poser(out, meca_paume_skin(skin, 0.95, 22), 3.72)
        poser(out, cloche_douce(P["notes"][5], 0.42, 0.15, 0.25, 2.0, 0.7), 3.74)

    elif skin == "Obsidian":
        # rotation lourde 0.15, 3 évents claquent ouverts 0.85/1.05/1.25, souffle chaud foyer 1.45-2.20,
        # fermeture 2.85/3.00/3.15, pose lourde 3.55
        poser(out, souffle_geste(0.48, 175, 760, 340, 0.42, g=P["seed"] + 201, corps_grave=0.48), 0.15, 0.55)
        poser(out, frottement(0.34, 620, 420, 2400, g=P["seed"] + 202), 0.22, 0.32)
        for k, te in enumerate((0.85, 1.05, 1.25)):
            poser(out, enclume_forge(0.72 + 0.08 * k, 0.92 + 0.06 * k, 0.28), te)
            poser(out, vapeur_jet(0.20, 0.44 + 0.06 * k, 700, 5000, 0.007, 0.065), te + 0.015)
        # Souffle chaud du foyer 1.45-2.20
        poser(out, braise_crepite(1.05, 0.72, 32.0, 0.82), 1.42)
        poser(out, boum_grave(0.95, 64, 42, 0.38, 0.45) * forme_cloche(int(round(0.95 * SR)), 0.42, 2.6), 1.48)
        poser(out, souffle_geste(0.40, 190, 820, 390, 0.45, g=P["seed"] + 203, corps_grave=0.42), 2.38, 0.45)
        # Fermeture 2.85 / 3.00 / 3.15
        for k, tf in enumerate((2.85, 3.00, 3.15)):
            poser(out, meca_verrou_skin(skin, 0.78 + 0.08 * k, 1.04 - 0.05 * k, 20 + k), tf)
        poser(out, souffle_geste(0.34, 200, 860, 380, 0.42, g=P["seed"] + 204, corps_grave=0.42), 3.25, 0.44)
        poser(out, meca_paume_skin(skin, 1.0, 25), 3.55)
        poser(out, corps(120, 48, 0.06, 0.25), 3.55, 0.55)

    elif skin == "Seraph":
        # levée 0.12, plumes + halo s'ouvrent 0.65-1.45, harpe/clics barillet 1.50-2.40,
        # bascule 2.65, repli doré 3.45, paume 3.80
        poser(out, souffle_geste(0.38, 360, 1550, 760, 0.38, g=P["seed"] + 201, corps_grave=0.16), 0.12, 0.42)
        poser(out, plumes_froisse(0.55, 0.72, 12, True), 0.65)
        poser(out, meca_clic_skin(skin, 1.06, 0.55, 1), 0.65)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][4]], 1.05, 0.14, 0.48, 0.56, 0.30), 0.78)
        # Harpe / clics barillet 1.50-2.40
        poser(out, rotation(0.92, P["seed"] + 202, True), 1.50, 0.08)
        for k in range(6):
            tk = 1.52 + 0.15 * k
            poser(out, meca_cliquet_skin(skin, 1.02 + 0.02 * k, 0.52, k), tk)
            poser(out, note_harpe(P["notes"][k % len(P["notes"])], 0.65, 0.25, 0.50, 0.68), tk + 0.01)
        # Bascule 2.65
        poser(out, souffle_geste(0.45, 380, 1650, 740, 0.42, g=P["seed"] + 203, corps_grave=0.16), 2.65, 0.45)
        poser(out, plumes_froisse(0.32, 0.42, 7, False), 2.88)
        # Repli doré 3.45 & paume 3.80
        poser(out, plumes_froisse(0.28, 0.58, 8, False), 3.24)
        poser(out, meca_verrou_skin(skin, 0.85, 1.06, 20), 3.45)
        poser(out, cloche_douce(P["notes"][4], 0.52, 0.20, 0.34, 2.0, 0.85), 3.455)
        poser(out, souffle_geste(0.28, 340, 1380, 640, 0.38, g=P["seed"] + 204), 3.55, 0.35)
        poser(out, meca_paume_skin(skin, 0.94, 21), 3.80)
        poser(out, cloche_douce(P["notes"][6], 0.38, 0.14, 0.22, 2.0, 0.7), 3.82)

    elif skin == "Specter":
        # cant tactique 0.10, silencieux coulisse 0.65/0.95, capot clic ouvre 1.35 & ferme 2.45,
        # contrôle barillet 2.80, snap retour 3.45
        poser(out, souffle_geste(0.32, 320, 1550, 580, 0.36, g=P["seed"] + 201, corps_grave=0.22), 0.10, 0.48)
        poser(out, frottement(0.22, 1100, 850, 4400, g=P["seed"] + 202), 0.12, 0.30)
        # Silencieux coulisse aller 0.65 & retour 0.95
        poser(out, rotation(0.22, P["seed"] + 203, False), 0.64, 0.28)
        poser(out, meca_clic_skin(skin, 0.94, 0.78, 10), 0.65)
        poser(out, corps(160, 74, 0.022, 0.10), 0.65, 0.38)
        poser(out, rotation(0.20, P["seed"] + 204, True), 0.94, 0.28)
        poser(out, meca_verrou_skin(skin, 0.86, 1.05, 11), 0.95)
        # Capot ouvre 1.35 + présence spectrale furtive 1.42-2.38 + ferme 2.45
        poser(out, meca_clic_skin(skin, 1.15, 0.82, 12), 1.35)
        poser(out, phase_spectre(180, 58, 0.96, 0.56), 1.42)
        poser(out, cloche_douce(1480.0, 0.65, 0.24, 0.16, 2.0, 0.35), 1.55)
        poser(out, meca_verrou_skin(skin, 0.88, 0.98, 13), 2.45)
        # Contrôle barillet 2.80 (3 clics secs amortis)
        poser(out, rotation(0.42, P["seed"] + 205, True), 2.78, 0.18)
        for k, tc in enumerate((2.80, 2.94, 3.09)):
            poser(out, meca_cliquet_skin(skin, 1.02 - 0.03 * k, 0.68 - 0.06 * k, 14 + k), tc)
        # Snap retour 3.45
        poser(out, souffle_geste(0.26, 360, 1750, 660, 0.42, g=P["seed"] + 206), 3.24, 0.46)
        poser(out, meca_paume_skin(skin, 0.96, 18), 3.45)
        poser(out, meca_clic_skin(skin, 1.08, 0.62, 19), 3.475)

    elif skin == "Plasma":
        # levée 0.12, cascade bobines avant 0.75-1.35, rotation cellules ouvertes 1.55-2.40,
        # cascade retour 2.65-3.10, verrouillage magnétique 3.55
        poser(out, souffle_geste(0.36, 340, 1450, 680, 0.40, g=P["seed"] + 201), 0.12, 0.42)
        freqs_av = [330.0, 440.0, 554.4, 659.3]
        for k, tb in enumerate((0.75, 0.93, 1.11, 1.29)):
            poser(out, bobine_relais(freqs_av[k], 0.20, 0.72, 1.16), tb)
        # Rotation cellules ouvertes 1.55-2.40
        poser(out, arc_plasma(0.88, 0.46, 165.0, 0.85), 1.55)
        for k in range(6):
            tk = 1.57 + 0.135 * k
            poser(out, meca_cliquet_skin(skin, 0.98 + 0.04 * k, 0.56, k), tk)
            poser(out, cloche_douce(P["notes"][k % 5], 0.24, 0.075, 0.22, 2.0, 0.6), tk + 0.005)
        # Cascade retour 2.65-3.10
        freqs_ret = [659.3, 554.4, 440.0, 330.0]
        for k, tb in enumerate((2.65, 2.79, 2.93, 3.07)):
            poser(out, bobine_relais(freqs_ret[k], 0.17, 0.68, 0.88), tb)
        # Verrouillage magnétique 3.55
        poser(out, souffle_geste(0.30, 360, 1500, 680, 0.42, g=P["seed"] + 202), 3.30, 0.40)
        poser(out, meca_verrou_skin(skin, 0.98, 1.02, 20), 3.55)
        poser(out, corps(175, 72, 0.042, 0.18), 3.55, 0.60)
        poser(out, meca_paume_skin(skin, 0.80, 21), 3.58)
        poser(out, cloche_douce(880.0, 0.40, 0.14, 0.26, 2.0, 0.7), 3.59)

    elif skin == "Kitsune":
        # levée & bruissement ofuda 0.15, joues s'ouvrent + suzu 0.85, demi-tour doigts 1.85-2.65,
        # claque bois hyoshigi 3.30, pose gracieuse 3.85
        poser(out, souffle_geste(0.38, 380, 1650, 740, 0.38, g=P["seed"] + 201), 0.15, 0.44)
        poser(out, papier_ofuda(0.34, 0.62), 0.22)
        # Joues s'ouvrent + suzu 0.85
        poser(out, meca_clic_skin(skin, 1.06, 0.65, 1), 0.85)
        poser(out, suzu_clochette(0.55, 0.74, 4, 1.02), 0.86)
        poser(out, note_harpe(P["notes"][0], 0.72, 0.28, 0.44, 0.72), 0.90)
        poser(out, note_harpe(P["notes"][1], 0.65, 0.25, 0.38, 0.70), 1.08)
        poser(out, note_harpe(P["notes"][3], 0.68, 0.28, 0.42, 0.68), 1.28)
        # Demi-tour doigts 1.85-2.65
        poser(out, souffle_geste(0.42, 420, 1950, 820, 0.44, g=P["seed"] + 202), 1.85, 0.52)
        poser(out, papier_ofuda(0.46, 0.58), 1.92)
        poser(out, souffle_geste(0.36, 460, 2100, 880, 0.48, g=P["seed"] + 203), 2.28, 0.48)
        poser(out, suzu_clochette(0.40, 0.48, 3, 1.08), 2.38)
        # Claque bois hyoshigi 3.30 & pose gracieuse 3.85
        poser(out, hyoshigi_claque(1.0, 1.0), 3.30)
        poser(out, note_harpe(P["notes"][5], 0.52, 0.20, 0.36, 0.65), 3.33)
        poser(out, souffle_geste(0.32, 360, 1450, 680, 0.40, g=P["seed"] + 204), 3.58, 0.38)
        poser(out, meca_paume_skin(skin, 0.88, 20), 3.85)
        poser(out, suzu_clochette(0.32, 0.42, 2, 1.12), 3.88)

    elif skin == "Kraken":
        # inclinaison manomètre 0.15, tapotement verre + aiguille 0.95,
        # retournement & roue vanne + vapeur 1.75-2.85, verrou lourd laiton 3.60
        poser(out, souffle_geste(0.44, 200, 920, 420, 0.42, g=P["seed"] + 201, corps_grave=0.42), 0.15, 0.50)
        poser(out, nuee(0.55, 22, 0.16, 2.4, 6.8, 0.36, alpha=1.7, sigma=(0.1, 0.45)), 0.22)
        # Tapotement verre x2 + aiguille manomètre + mini sonar interne 0.95
        verre_hublot = ([1820, 2890, 4240], [0.036, 0.024, 0.014], [0.85, 1.0, 0.55])
        for kt, tt in enumerate((0.95, 1.13)):
            poser(out, resonance(verre_hublot, 0.12, 1.0, 0.1, hauteur=1.0 + 0.04 * kt), tt, 0.78)
            poser(out, etincelle(2200, 7600, 0.0003), tt, 0.48)
        poser(out, meca_cliquet_skin(skin, 1.18, 0.62, 5), 1.24)
        poser(out, sonar_ping(680.0, 0.62, 0.38), 1.16)
        # Retournement 1.75 + roue vanne + vapeur 1.95-2.85
        poser(out, souffle_geste(0.44, 220, 1020, 460, 0.45, g=P["seed"] + 202, corps_grave=0.40), 1.75, 0.48)
        for k in range(6):
            tv = 1.96 + 0.095 * k
            poser(out, meca_cliquet_skin(skin, 0.86 + 0.03 * k, 0.58, 10 + k), tv)
        poser(out, vapeur_jet(0.58, 0.72, 950, 6200, 0.015, 0.18), 2.28)
        poser(out, nuee(0.65, 28, 0.18, 1.8, 5.5, 0.38, alpha=1.9, sigma=(0.15, 0.6)), 2.32)
        # Verrou lourd laiton 3.60
        poser(out, souffle_geste(0.36, 210, 880, 400, 0.42, g=P["seed"] + 203, corps_grave=0.42), 3.32, 0.44)
        poser(out, meca_verrou_skin(skin, 0.96, 0.95, 20), 3.60)
        poser(out, gong_sanctuaire(195.0, 0.58, 0.44, 0.52), 3.61)
        poser(out, meca_paume_skin(skin, 0.85, 21), 3.66)

    elif skin == "Titan":
        # levée lourde 0.15, double cycle vérins pneumatiques 0.85 & 1.45,
        # capot coulisse 1.95 & claque 3.15, gros verrou 3.60
        poser(out, souffle_geste(0.46, 160, 700, 320, 0.45, g=P["seed"] + 201, corps_grave=0.52), 0.15, 0.55)
        poser(out, frottement(0.30, 500, 360, 1900, g=P["seed"] + 202), 0.22, 0.28)
        # Double cycle vérins pneumatiques 0.85 & 1.45
        poser(out, verin_pneumatique(0.34, 0.88, 1.25, True), 0.85)
        poser(out, verin_pneumatique(0.34, 0.92, 1.32, True), 1.45)
        # Capot coulisse 1.95 & claque 3.15
        poser(out, meca_clic_skin(skin, 0.88, 0.68, 10), 1.95)
        poser(out, rotation(0.38, P["seed"] + 203, False), 1.96, 0.36)
        poser(out, vapeur_jet(0.52, 0.54, 720, 4800, 0.02, 0.18), 2.25)
        poser(out, balise_ambre(880.0, 0.24, 0.42), 2.58)
        poser(out, rotation(0.22, P["seed"] + 204, True), 2.94, 0.30)
        poser(out, meca_verrou_skin(skin, 0.96, 0.90, 11), 3.15)
        poser(out, corps(118, 46, 0.06, 0.24), 3.15, 0.62)
        # Gros verrou 3.60
        poser(out, souffle_geste(0.32, 180, 780, 350, 0.42, g=P["seed"] + 205, corps_grave=0.48), 3.36, 0.46)
        poser(out, meca_verrou_skin(skin, 1.0, 0.92, 12), 3.60)
        poser(out, meca_paume_skin(skin, 0.92, 13), 3.64)
        poser(out, vapeur_jet(0.22, 0.36, 900, 5200, 0.008, 0.07), 3.67)

    elif skin == "Nova":
        # inclinaison fluide 0.15, séparation anneaux orbitaux + harmonique figure-8 0.80-2.30,
        # bascule 2.65, réalignement 3.45, pose 3.85
        poser(out, souffle_geste(0.42, 420, 1850, 860, 0.42, g=P["seed"] + 201, corps_grave=0.18), 0.15, 0.44)
        # Séparation anneaux 0.80 + harmonique figure-8 0.80-2.30
        poser(out, meca_clic_skin(skin, 1.12, 0.64, 1), 0.80)
        poser(out, cloche_douce(P["notes"][3], 0.55, 0.22, 0.38, 2.0, 0.65), 0.805)
        # Figure-8 ondulante (deux vagues harmoniques fluides)
        pad1 = accord_prisme([P["notes"][0], P["notes"][1], P["notes"][2], P["notes"][3]], 1.55, 0.18, 0.62, 0.68, 0.34)
        t8 = np.arange(len(pad1)) / SR
        pad1 *= (0.72 + 0.28 * np.sin(2 * np.pi * 1.35 * t8))
        poser(out, pad1, 0.84)
        poser(out, souffle_geste(0.65, 520, 2200, 960, 0.48, g=P["seed"] + 202, corps_grave=0.12), 1.12, 0.32)
        poser(out, cloche_douce(P["notes"][4], 0.55, 0.20, 0.34, 2.0, 0.60), 1.58)
        poser(out, cloche_douce(P["notes"][5], 0.55, 0.20, 0.28, 2.0, 0.55), 1.98)
        # Bascule 2.65
        poser(out, souffle_geste(0.46, 440, 1950, 880, 0.44, g=P["seed"] + 203, corps_grave=0.16), 2.65, 0.46)
        # Réalignement 3.45 & pose 3.85
        poser(out, meca_verrou_skin(skin, 0.90, 1.06, 20), 3.45)
        poser(out, accord_prisme([P["notes"][1], P["notes"][3], P["notes"][4]], 0.58, 0.02, 0.22, 0.44, 0.28), 3.455)
        poser(out, souffle_geste(0.28, 380, 1550, 740, 0.38, g=P["seed"] + 204), 3.60, 0.34)
        poser(out, meca_paume_skin(skin, 0.92, 21), 3.85)
        poser(out, cloche_douce(P["notes"][4], 0.36, 0.12, 0.22, 2.0, 0.5), 3.87)

    elif skin == "Frostwyrm":
        # levée 0.15, crocs s'écartent + crête glisse + souffle cryo 0.80-1.90,
        # barillet cristallin 2.10-2.95, claquement glace 3.40, pose 3.75
        poser(out, souffle_geste(0.38, 420, 1950, 860, 0.40, g=P["seed"] + 201, corps_grave=0.22), 0.15, 0.46)
        # Crocs s'écartent 0.80 + crête glisse 1.05 + souffle cryo 1.20-1.90
        poser(out, glace_craque(0.86, 1.05), 0.80)
        poser(out, glace_craque(0.68, 0.88), 0.85)
        poser(out, rotation(0.28, P["seed"] + 202, False), 1.04, 0.30)
        poser(out, glace_craque(0.62, 0.82), 1.06)
        poser(out, vapeur_jet(0.75, 0.68, 1400, 7400, 0.03, 0.24), 1.18)
        poser(out, eclats_glace(0.65, 20, 0.42, 0.35), 1.24)
        # Barillet cristallin 2.10-2.95 (6 tics givrés + résonance glaciaire douce)
        poser(out, rotation(0.86, P["seed"] + 203, True), 2.10, 0.20)
        poser(out, accord_prisme([P["notes"][0], P["notes"][3]], 0.95, 0.12, 0.38, 0.34, 0.30), 2.12)
        tics_f = (2.12, 2.25, 2.40, 2.57, 2.75, 2.93)
        for k, tc in enumerate(tics_f):
            poser(out, meca_cliquet_skin(skin, 1.06 - 0.015 * k, 0.65 - 0.04 * k, k), tc)
            poser(out, cloche_douce(P["notes"][k % len(P["notes"])] * 1.5, 0.32, 0.11, 0.26, 1.5, 0.65), tc + 0.004)
        # Claquement glace 3.40 & pose 3.75
        poser(out, glace_craque(0.95, 1.12), 3.40)
        poser(out, meca_verrou_skin(skin, 0.86, 1.06, 20), 3.405)
        poser(out, souffle_geste(0.32, 400, 1750, 780, 0.40, g=P["seed"] + 204), 3.48, 0.44)
        poser(out, meca_paume_skin(skin, 0.94, 21), 3.75)
        poser(out, eclats_glace(0.42, 16, 0.42, 0.34), 3.77)

    return master_epic(
        out, crete=-1.0, rms_cible=-13.2, max_drive=7.5, satur=1.34,
        fade_in=0.003, fade_out=0.06, piece=P["piece"], g_rev=P["seed"] + 299,
    )


# ============================================================ 3. RECHARGE (2.15 s, 10 SKINS)
RECH_T = {
    "deverrou": 0.08,
    "ouverture": 0.22,
    "ejection": 0.36,
    "douilles": 0.54,
    "cartouches": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30),
    "fermeture": 1.40,
    "retour": 1.70,
}


def _ejection_skin(skin):
    P = PROFILS[skin]
    graine(P["seed"] + 310)
    d = 0.24
    out = piste(d)
    w = P["poids"]
    poser(out, etincelle(1700 / w ** 0.2, 7800, 0.0005), 0.0, 0.72)
    poser(out, resonance(P["petites"], 0.045, hauteur=0.84), 0.0003, 0.46)
    gl = piste(d)
    for _ in range(6):
        t0 = rng.uniform(0.0005, 0.006)
        L = rng.uniform(0.050, 0.078)
        u = np.arange(int(round(L * SR))) / (L * SR)
        poser(gl, bande(bruit(L), 1500 / w ** 0.2, 6500, 0.22) * np.clip(u / 0.04, 0, 1) * (1 - u) ** 1.5, t0, rng.uniform(0.6, 1.0))
    tl = T(0.035)
    ir = sum(a * np.sin(2 * np.pi * f * tl + rng.random() * 6.283) * np.exp(-tl / max(dc * 0.3, 0.004)) for f, dc, a in zip(*P["douille"]))
    poser(out, norm(gl), 0.0005, 0.32)
    poser(out, norm(convol(norm(gl), ir)[:len(gl)]), 0.0005, 0.56)
    poser(out, resonance(P["barillet"], 0.10, 0.45), 0.082, 0.28)
    return norm(out)


def _douilles_skin(skin):
    P = PROFILS[skin]
    graine(P["seed"] + 320)
    d = 0.55
    out = piste(d)
    for i, t in enumerate((0.000, 0.044, 0.095, 0.148, 0.205, 0.268)):
        a = rng.uniform(0.65, 1.0) * (1.0 - 0.06 * i)
        h = rng.uniform(0.93, 1.09)
        dt = rng.uniform(0.042, 0.068)
        for _ in range(2):
            if t > d - 0.12:
                break
            tin = piste(0.14)
            poser(tin, etincelle(2200, 7800, 0.0003), 0.0, 0.45)
            poser(tin, resonance(P["douille"], 0.14, rng.uniform(0.75, 1.15), battement=0.003, excit=0.0003, hauteur=h), 0.0002, 1.0)
            poser(out, tin, t, a)
            t += dt
            a *= 0.42
            dt *= 0.55
    return norm(bande(out, 0, 6800, 0.35))


def _cartouche_skin(skin, idx):
    """Cartouche #idx (0..5) : glissement court 28 ms puis choc mat & caractère du skin EXACTEMENT à 0.028 s."""
    P = PROFILS[skin]
    graine(P["seed"] + 330 + idx)
    pre = 0.028
    d = 0.14
    w = P["poids"]
    out = piste(d)
    n_pre = int(round(pre * SR))
    poser(out, norm(bande(bruit(pre), 1300 / w ** 0.2, 5800, 0.3) * np.linspace(0, 1, n_pre) ** 1.4), 0.0, 0.26)
    h = 0.96 + 0.022 * idx
    poser(out, etincelle(1700 / w ** 0.2, 7800, 0.00038), pre, 0.42)
    poser(out, mat(320 / w ** 0.2, 2400, 0.0045 * w), pre, 0.72)
    poser(out, resonance(P["cartouche"], 0.065, 1.0, hauteur=h), pre, 0.56)
    poser(out, corps(300 * h / w ** 0.25, 145 * h / w ** 0.25, 0.009 * w, 0.055), pre, 0.42)
    # Touche subtile propre au skin intégrée au verrouillage de chaque cartouche
    if skin == "Astral":
        poser(out, cloche_douce(P["notes"][idx % len(P["notes"])], 0.11, 0.032, 0.16, 2.0, 0.6), pre)
    elif skin == "Seraph":
        poser(out, note_harpe(P["notes"][idx % len(P["notes"])], 0.11, 0.035, 0.18, 0.62), pre)
    elif skin == "Plasma":
        poser(out, bobine_relais(360.0 + 55.0 * idx, 0.09, 0.28, 1.12), pre)
    elif skin == "Kitsune":
        poser(out, note_harpe(P["notes"][idx % len(P["notes"])], 0.10, 0.030, 0.17, 0.70), pre)
    elif skin == "Nova":
        poser(out, cloche_douce(P["notes"][idx % len(P["notes"])], 0.11, 0.035, 0.18, 2.0, 0.5), pre)
    elif skin == "Frostwyrm":
        poser(out, glace_craque(0.28, 0.72), pre)
    return norm(out), pre


def generer_recharge(skin):
    P = PROFILS[skin]
    w = P["poids"]
    d = 2.15
    graine(P["seed"] + 300)
    out = piste(d)
    R = RECH_T

    # 0.00 : geste initial de poignet
    poser(out, souffle_geste(0.16, 360 / w ** 0.25, 1450 / w ** 0.2, 650 / w ** 0.2, 0.34, g=P["seed"] + 301, corps_grave=0.28 * w), 0.00, 0.38)
    # 0.08 : déverrouillage
    poser(out, meca_clic_skin(skin, 0.86, 0.62, 1), R["deverrou"])
    if skin == "Plasma":
        poser(out, bobine_relais(420.0, 0.12, 0.34, 0.86), R["deverrou"])
    elif skin == "Titan":
        poser(out, vapeur_jet(0.11, 0.36, 900, 5200, 0.004, 0.038), R["deverrou"])
    elif skin == "Kitsune":
        poser(out, papier_ofuda(0.16, 0.34), 0.04)

    # 0.22 : ouverture barillet
    poser(out, rotation(0.12, P["seed"] + 302, False), 0.09, 0.08)
    poser(out, meca_verrou_skin(skin, 0.68, 0.92, 2), R["ouverture"])
    if skin == "Obsidian":
        poser(out, vapeur_jet(0.18, 0.42, 680, 4800, 0.006, 0.065), R["ouverture"] + 0.01)
    elif skin == "Seraph":
        poser(out, plumes_froisse(0.16, 0.40, 6, True), R["ouverture"])
    elif skin == "Kraken":
        poser(out, vapeur_jet(0.18, 0.48, 950, 5800, 0.005, 0.060), R["ouverture"] + 0.01)
    elif skin == "Frostwyrm":
        poser(out, vapeur_jet(0.18, 0.42, 1400, 7200, 0.005, 0.060), R["ouverture"] + 0.01)

    # 0.36 : éjection + 0.54 : chute douilles
    poser(out, _ejection_skin(skin), R["ejection"], 0.64)
    poser(out, _douilles_skin(skin), R["douilles"], 0.36)
    if skin == "Obsidian":
        poser(out, braise_crepite(0.32, 0.30, 22.0, 0.4), R["ejection"] + 0.02)
    elif skin == "Kraken":
        poser(out, nuee(0.34, 14, 0.10, 2.0, 5.5, 0.28, alpha=1.8), R["ejection"] + 0.04)
    elif skin == "Titan":
        poser(out, verin_pneumatique(0.18, 0.42, 1.1, False), R["ejection"])
    elif skin == "Frostwyrm":
        poser(out, eclats_glace(0.38, 12, 0.32, 0.30), R["douilles"])
    elif skin == "Kitsune":
        poser(out, suzu_clochette(0.28, 0.34, 2, 1.06), R["ejection"] + 0.04)
    elif skin == "Plasma":
        poser(out, arc_plasma(0.18, 0.30, 210.0, 0.7), R["ejection"])

    # 0.80..1.30 : 6 cartouches individuelles (crisp & satisfaisantes, sous le CLAC de fermeture)
    poser(out, rotation(0.54, P["seed"] + 303, False), 0.78, 0.08)
    for i, tc in enumerate(R["cartouches"]):
        c_wav, pre = _cartouche_skin(skin, i)
        poser(out, c_wav, tc - pre, 0.60 - 0.012 * i)

    # 1.40 : FERMETURE CLAQUANTE (le point culminant mécanique de la recharge)
    poser(out, meca_verrou_skin(skin, 1.25, 1.0, 3), R["fermeture"])
    if skin == "Astral":
        poser(out, horlogerie_rouage(0.24, 0.028, 0.48, 1.08, 0.96), 1.42)
        poser(out, cloche_douce(P["notes"][5], 0.48, 0.18, 0.36, 2.0, 0.8), 1.405)
    elif skin == "Obsidian":
        poser(out, enclume_forge(0.98, 0.94, 0.44), R["fermeture"])
        poser(out, braise_crepite(0.34, 0.38, 24.0, 0.45), 1.44)
    elif skin == "Seraph":
        poser(out, cloche_douce(P["notes"][4], 0.50, 0.19, 0.42, 2.0, 0.85), 1.402)
        poser(out, plumes_froisse(0.24, 0.42, 6, False), 1.43)
    elif skin == "Specter":
        poser(out, phase_spectre(165, 56, 0.34, 0.56), 1.40)
    elif skin == "Plasma":
        poser(out, corps(170, 68, 0.045, 0.20), 1.40, 0.68)
        poser(out, arc_plasma(0.20, 0.44, 260.0, 0.85), 1.405)
        for k, tb in enumerate((1.46, 1.52, 1.58)):
            poser(out, bobine_relais(440.0 + 110.0 * k, 0.12, 0.38, 1.12), tb)
    elif skin == "Kitsune":
        poser(out, hyoshigi_claque(1.04, 1.02), R["fermeture"])
        poser(out, suzu_clochette(0.36, 0.52, 3, 1.05), 1.43)
    elif skin == "Kraken":
        poser(out, gong_sanctuaire(200.0, 0.50, 0.50, 0.56), 1.405)
        poser(out, vapeur_jet(0.24, 0.46, 1100, 6000, 0.005, 0.075), 1.43)
    elif skin == "Titan":
        # Purge pneumatique juste avant 1.40 (sans chevaucher la 6e cartouche à 1.30) + gros CLANK à 1.40 !
        poser(out, verin_pneumatique(0.15, 0.86, 1.30, True), 1.331)
        poser(out, corps(115, 44, 0.070, 0.26), 1.40, 0.72)
        poser(out, vapeur_jet(0.26, 0.48, 860, 5200, 0.006, 0.085), 1.435)
    elif skin == "Nova":
        poser(out, accord_prisme([P["notes"][1], P["notes"][3], P["notes"][4]], 0.52, 0.015, 0.20, 0.46, 0.30), 1.405)
    elif skin == "Frostwyrm":
        poser(out, glace_craque(1.02, 1.08), R["fermeture"])
        poser(out, eclats_glace(0.38, 16, 0.42, 0.28), 1.415)

    # Courts cliquets d'indexation après fermeture (1.44..1.64)
    for k in range(5):
        poser(out, meca_cliquet_skin(skin, 1.0 + 0.01 * k, 0.32, 30 + k), 1.44 + 0.044 * k)

    # 1.70 : retour en joue fluide + calage final
    poser(out, souffle_geste(0.34, 300 / w ** 0.22, 1180 / w ** 0.2, 540 / w ** 0.2, 0.42, g=P["seed"] + 304, corps_grave=0.30 * w), 1.58, 0.52)
    poser(out, meca_paume_skin(skin, 0.58, 40), R["retour"])

    return master_epic(
        out, crete=-1.0, rms_cible=-13.0, max_drive=6.2, satur=1.36,
        fade_in=0.0025, fade_out=0.06, piece=P["piece"], g_rev=P["seed"] + 399,
    )


# ============================================================ 4. TIR MECA (0.40 s, 10 SKINS)
def generer_tir_meca(skin):
    """Couche mécanique & caractère du skin (0,40 s) posée sous la détonation du Sheriff sans la couvrir."""
    P = PROFILS[skin]
    w = P["poids"]
    d = 0.40
    graine(P["seed"] + 400)
    out = piste(d)

    # Base mécanique de chien abattu propre aux modes du skin (attaque immédiate à 0.000)
    poser(out, etincelle(1450 / w ** 0.25, 8400, 0.0005), 0.000, 0.85)
    poser(out, resonance(P["chien"], 0.09, excit=0.0003), 0.0003, 0.82)
    poser(out, resonance(P["carcasse"], 0.34, 0.90, -0.15), 0.0005, 0.56)
    poser(out, mat(240 / w ** 0.2, 1650, 0.007 * w), 0.000, 0.58)
    poser(out, corps(245 / w ** 0.28, 98 / w ** 0.25, 0.024 * w, 0.16), 0.000, 0.62)
    # Rotation & indexation du barillet à 0.075
    poser(out, rotation(0.11, P["seed"] + 401, False), 0.015, 0.07)
    poser(out, meca_clic_skin(skin, 1.02, 0.54, 1), 0.075)

    # Signature de matériau / mécanisme propre au skin (audible dans la traîne du coup)
    if skin == "Astral":
        poser(out, cloche_douce(P["notes"][5], 0.38, 0.15, 0.52, 2.0, 0.9), 0.004)
        poser(out, accord_prisme([P["notes"][0], P["notes"][3]], 0.35, 0.01, 0.14, 0.32, 0.28), 0.012)
        poser(out, horlogerie_rouage(0.22, 0.026, 0.46, 1.12, 0.95), 0.068)
    elif skin == "Obsidian":
        poser(out, enclume_forge(0.85, 0.95, 0.38), 0.001)
        poser(out, vapeur_jet(0.30, 0.62, 650, 5200, 0.005, 0.105), 0.016)
        poser(out, braise_crepite(0.30, 0.36, 28.0, 0.50), 0.040)
    elif skin == "Seraph":
        poser(out, cloche_douce(P["notes"][4], 0.38, 0.15, 0.54, 2.0, 0.85), 0.003)
        poser(out, note_harpe(P["notes"][2], 0.34, 0.14, 0.36, 0.68), 0.018)
        poser(out, plumes_froisse(0.24, 0.46, 6, True), 0.025)
    elif skin == "Specter":
        # Silencieux tactique sec + queue sub-phase furtive
        poser(out, phase_spectre(215, 58, 0.34, 0.78), 0.002)
        poser(out, vapeur_jet(0.20, 0.44, 1000, 5000, 0.002, 0.055), 0.002)
        poser(out, cloche_douce(1480.0, 0.26, 0.09, 0.22, 2.0, 0.38), 0.075)
    elif skin == "Plasma":
        poser(out, bobine_relais(520.0, 0.24, 0.68, 1.32), 0.002)
        poser(out, arc_plasma(0.28, 0.62, 220.0, 1.0), 0.004)
        poser(out, cloche_douce(880.0, 0.28, 0.10, 0.28, 2.0, 0.7), 0.075)
    elif skin == "Kitsune":
        poser(out, hyoshigi_claque(0.86, 1.05), 0.001)
        poser(out, suzu_clochette(0.32, 0.64, 3, 1.06), 0.052)
        poser(out, papier_ofuda(0.22, 0.42), 0.035)
        poser(out, note_harpe(P["notes"][3], 0.32, 0.13, 0.38, 0.72), 0.015)
    elif skin == "Kraken":
        poser(out, gong_sanctuaire(215.0, 0.38, 0.62, 0.60), 0.002)
        poser(out, vapeur_jet(0.28, 0.62, 920, 5800, 0.006, 0.095), 0.020)
        poser(out, nuee(0.30, 14, 0.09, 1.8, 5.2, 0.34, alpha=1.9), 0.040)
    elif skin == "Titan":
        # Recul de vérin pneumatique *THUNK-pssh*
        poser(out, corps(135, 50, 0.055, 0.24), 0.000, 0.75)
        poser(out, vapeur_jet(0.30, 0.68, 800, 5400, 0.004, 0.105), 0.015)
        poser(out, meca_verrou_skin(skin, 0.62, 0.94, 8), 0.075)
    elif skin == "Nova":
        poser(out, accord_prisme([P["notes"][2], P["notes"][4]], 0.38, 0.006, 0.15, 0.62, 0.34), 0.003)
        poser(out, cloche_douce(P["notes"][5], 0.30, 0.11, 0.30, 2.0, 0.55), 0.075)
    elif skin == "Frostwyrm":
        poser(out, glace_craque(0.85, 0.95), 0.002)
        poser(out, vapeur_jet(0.28, 0.60, 1450, 7400, 0.004, 0.095), 0.015)
        poser(out, eclats_glace(0.32, 16, 0.50, 0.30), 0.045)
        poser(out, cloche_douce(P["notes"][0], 0.30, 0.11, 0.32, 1.5, 0.68), 0.012)

    return master_epic(
        out, crete=-1.0, rms_cible=-12.0, max_drive=6.2, satur=1.40,
        fade_in=0.0004, fade_out=0.040, piece=P["piece"], g_rev=P["seed"] + 499,
    )


# ============================================================ 5. KILL (1.00 s, 10 SKINS)
def generer_kill(skin):
    """Signature d'élimination reconnaissable, punchy et musicale (1,00 s) — jamais stridente."""
    P = PROFILS[skin]
    d = 1.00
    graine(P["seed"] + 500)
    out = piste(d)

    if skin == "Astral":
        # Punch laiton + floraison astrolabe D5-A5-F#6 + horlogerie fine
        poser(out, corps(175, 72, 0.065, 0.32), 0.000, 0.92)
        poser(out, mat(220, 1600, 0.012, 0.07), 0.000, 0.65)
        poser(out, meca_verrou_skin(skin, 0.68, 1.04, 1), 0.000)
        poser(out, cloche_douce(P["notes"][0], 0.82, 0.28, 0.62, 2.0, 1.0), 0.008)
        poser(out, cloche_douce(P["notes"][3], 0.78, 0.28, 0.68, 2.0, 0.95), 0.052)
        poser(out, cloche_douce(P["notes"][6], 0.74, 0.26, 0.56, 2.0, 0.85), 0.102)
        poser(out, horlogerie_rouage(0.28, 0.028, 0.32, 1.12, 0.94), 0.04)
        poser(out, accord_prisme([P["notes"][0], P["notes"][3], P["notes"][5]], 0.75, 0.04, 0.28, 0.38, 0.30), 0.06)

    elif skin == "Obsidian":
        # Coup d'enclume de forge massif + sub basaltique + braise ardente
        poser(out, boum_grave(0.55, 92, 42, 0.85, 0.15), 0.000)
        poser(out, enclume_forge(1.0, 0.96, 0.74), 0.000)
        poser(out, enclume_forge(0.72, 1.32, 0.52), 0.055)
        poser(out, vapeur_jet(0.45, 0.56, 650, 5200, 0.006, 0.14), 0.020)
        poser(out, braise_crepite(0.85, 0.62, 38.0, 0.55), 0.040)

    elif skin == "Seraph":
        # Punch chaleureux + arpège harpe dorée C5-G5-B5-D6 + cloche cathédrale + plumes
        poser(out, corps(165, 68, 0.075, 0.35), 0.000, 0.85)
        poser(out, mat(200, 1400, 0.012, 0.07), 0.000, 0.58)
        poser(out, cloche_douce(P["notes"][0], 0.85, 0.30, 0.60, 2.0, 0.85), 0.004)
        for k, f in enumerate((P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][4])):
            poser(out, note_harpe(f, 0.78 - 0.08 * k, 0.28, 0.58, 0.70), 0.012 + 0.042 * k)
        poser(out, accord_prisme([P["notes"][2], P["notes"][3], P["notes"][4]], 0.76, 0.06, 0.30, 0.42, 0.28), 0.08)
        poser(out, plumes_froisse(0.32, 0.38, 7, True), 0.03)

    elif skin == "Specter":
        # Sub-phase tactique ultra-propre + snick titane + descente fantôme sombre + ping tritium lisible
        poser(out, boum_grave(0.55, 112, 42, 0.86, 0.16), 0.000)
        poser(out, meca_verrou_skin(skin, 0.92, 1.08, 4), 0.000)
        poser(out, phase_spectre(290, 56, 0.78, 0.82), 0.012)
        poser(out, meca_clic_skin(skin, 1.18, 0.68, 5), 0.082)
        poser(out, cloche_douce(1480.0, 0.55, 0.19, 0.44, 2.0, 0.45), 0.032)
        poser(out, cloche_douce(1108.7, 0.55, 0.20, 0.38, 2.0, 0.42), 0.115)

    elif skin == "Plasma":
        # Punch magnétique + double arc ascendant + ping de laboratoire harmonique
        poser(out, boum_grave(0.48, 125, 48, 0.92, 0.13), 0.000)
        poser(out, bobine_relais(440.0, 0.22, 0.76, 1.32), 0.000)
        poser(out, bobine_relais(659.3, 0.26, 0.74, 1.28), 0.068)
        poser(out, arc_plasma(0.38, 0.58, 220.0, 1.0), 0.005)
        poser(out, cloche_douce(880.0, 0.72, 0.26, 0.56, 2.0, 0.75), 0.070)
        poser(out, cloche_douce(1318.5, 0.65, 0.22, 0.44, 2.0, 0.65), 0.125)

    elif skin == "Kitsune":
        # Claque hyoshigi iconique + suzu + arpège Hirajoshi D5-Eb5-G5-A5 + gong doux
        poser(out, corps(170, 74, 0.065, 0.30), 0.000, 0.85)
        poser(out, hyoshigi_claque(0.95, 1.0), 0.000)
        poser(out, suzu_clochette(0.55, 0.68, 4, 1.04), 0.018)
        for k, f in enumerate((P["notes"][0], P["notes"][1], P["notes"][2], P["notes"][3])):
            poser(out, note_harpe(f, 0.72 - 0.07 * k, 0.26, 0.54, 0.72), 0.015 + 0.046 * k)
        poser(out, gong_sanctuaire(293.7, 0.82, 0.46, 0.65), 0.035)
        poser(out, papier_ofuda(0.28, 0.34), 0.06)

    elif skin == "Kraken":
        # Cloche de plongée bronze + ping sonar abyssal + bouillonnement profond
        poser(out, boum_grave(0.62, 88, 38, 0.84, 0.18), 0.000)
        poser(out, gong_sanctuaire(195.0, 0.88, 0.78, 0.66), 0.000)
        poser(out, sonar_ping(740.0, 0.86, 0.76), 0.025)
        poser(out, vapeur_jet(0.32, 0.48, 820, 5600, 0.008, 0.10), 0.015)
        poser(out, nuee(0.75, 46, 0.18, 1.3, 5.8, 0.58, alpha=1.9, sigma=(0.15, 0.7)), 0.04)

    elif skin == "Titan":
        # THUNK hydraulique massif + purge pneumatique + double tonalité ambre industrielle lisible
        poser(out, boum_grave(0.58, 96, 38, 0.82, 0.16), 0.000)
        poser(out, meca_verrou_skin(skin, 1.0, 0.94, 8), 0.000)
        poser(out, enclume_forge(0.72, 1.08, 0.52), 0.002)
        poser(out, vapeur_jet(0.42, 0.68, 850, 5800, 0.006, 0.13), 0.025)
        poser(out, balise_ambre(659.3, 0.34, 0.72), 0.042)
        poser(out, balise_ambre(880.0, 0.46, 0.78), 0.140)
        poser(out, verin_pneumatique(0.28, 0.58, 1.20, True), 0.09)

    elif skin == "Nova":
        # Sub-bloom soyeux + accord prismatique Mib Maj9 verre/platine + éclat orbital
        poser(out, boum_grave(0.55, 108, 46, 0.88, 0.16), 0.000)
        poser(out, meca_verrou_skin(skin, 0.64, 1.08, 9), 0.000)
        poser(out, accord_prisme([P["notes"][0], P["notes"][1], P["notes"][2], P["notes"][3], P["notes"][4]], 0.92, 0.022, 0.36, 0.82, 0.34), 0.006)
        poser(out, cloche_douce(P["notes"][3], 0.75, 0.25, 0.48, 2.0, 0.62), 0.045)
        poser(out, cloche_douce(P["notes"][5], 0.68, 0.22, 0.38, 2.0, 0.52), 0.110)

    elif skin == "Frostwyrm":
        # Punch glacial + éclatement cristal net + accord boréal Fa# min
        poser(out, boum_grave(0.50, 105, 44, 0.92, 0.14), 0.000)
        poser(out, glace_craque(1.0, 1.12), 0.000)
        poser(out, eclats_glace(0.82, 34, 0.76, 0.24), 0.015)
        poser(out, vapeur_jet(0.45, 0.48, 1500, 7600, 0.005, 0.14), 0.010)
        poser(out, cloche_douce(P["notes"][0], 0.72, 0.24, 0.44, 1.5, 0.70), 0.025)
        poser(out, cloche_douce(P["notes"][3], 0.68, 0.22, 0.40, 1.5, 0.65), 0.080)

    return master_epic(
        out, crete=-1.0, rms_cible=-11.0, max_drive=5.8, satur=1.40,
        fade_in=0.0006, fade_out=0.065, piece=P["piece"], g_rev=P["seed"] + 599,
    )


# ============================================================ 6. FINISHER (2.55 s, 10 SKINS)
FINISHER_CLIMAX = {
    "Astral": 0.80,
    "Obsidian": 0.90,
    "Seraph": 0.85,
    "Specter": 0.72,
    "Plasma": 0.80,
    "Kitsune": 0.85,
    "Kraken": 0.92,
    "Titan": 0.75,
    "Nova": 0.85,
    "Frostwyrm": 0.92,
}


def generer_finisher(skin):
    """Bande-son complète (2,55 s) calée exactement sur la narration et le CLIMAX unique de chaque skin."""
    P = PROFILS[skin]
    d = 2.55
    graine(P["seed"] + 600)
    out = piste(d)
    silence_fen = None

    if skin == "Astral":
        # Amorce 0.00, 3 anneaux montants 0.10-0.78, CLIMAX alignement éclipse & accord stellaire 0.80,
        # poussière d'étoiles 0.80-2.40
        poser(out, meca_verrou_skin(skin, 0.62, 1.05, 1), 0.00)
        poser(out, souffle_geste(0.32, 320, 1600, 740, 0.42, g=P["seed"] + 601), 0.00, 0.42)
        # 3 anneaux montants (0.12, 0.34, 0.56)
        ring_notes = (P["notes"][0], P["notes"][2], P["notes"][4])
        for k, tr in enumerate((0.12, 0.34, 0.56)):
            poser(out, horlogerie_rouage(0.24, 0.028 - 0.004 * k, 0.52 + 0.08 * k, 1.0 + 0.10 * k, 0.92), tr)
            poser(out, cloche_douce(ring_notes[k], 0.55, 0.22, 0.48 + 0.06 * k, 2.0, 0.9), tr)
        poser(out, montee(0.76, 260, 2800, 0.55), 0.04)
        # CLIMAX 0.80 : alignement éclipse + grand accord stellaire
        poser(out, boum_grave(1.15, 76, 34, 1.0, 0.34), 0.80)
        poser(out, meca_verrou_skin(skin, 0.85, 0.96, 2), 0.80)
        poser(out, gong_sanctuaire(293.7, 1.55, 0.65, 0.72), 0.802)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][5], P["notes"][6]], 1.65, 0.015, 0.68, 0.86, 0.36), 0.805)
        # Poussière d'étoiles en spirale 0.85-2.40
        for k in range(14):
            ts = 0.86 + 0.105 * k
            f = P["notes"][(k * 2) % len(P["notes"])] * (1.0 if k < 6 else 1.5)
            f = min(3520.0, f)
            poser(out, cloche_douce(f, 0.48, 0.16, 0.34 * (1.0 - 0.55 * k / 14.0), 2.0, 0.75), ts)
        poser(out, souffle(1.55, 900, 6200, 0.06, 0.55, 0.34), 0.82)

    elif skin == "Obsidian":
        # Éruption colonnes basalte 0.00-0.55, fissures magma 0.55-0.88,
        # CLIMAX éclatement monolithe pierre+braises 0.90, retombée 0.90-2.45
        poser(out, boum_grave(0.95, 58, 36, 0.68, 0.55) * np.linspace(0.25, 1.0, int(round(0.95 * SR))), 0.00)
        # 5 colonnes de basalte surgissent du sol
        for k, tc in enumerate((0.02, 0.15, 0.27, 0.39, 0.50)):
            poser(out, corps(125 - 6 * k, 46, 0.065, 0.24), tc, 0.76 + 0.04 * k)
            poser(out, mat(140, 1250, 0.018, 0.10), tc, 0.72)
            poser(out, enclume_forge(0.45 + 0.05 * k, 0.82 + 0.04 * k, 0.24), tc + 0.01)
        # Fissures magma 0.55-0.88
        poser(out, montee(0.35, 180, 1900, 0.64), 0.55)
        poser(out, braise_crepite(0.42, 0.64, 42.0, 0.75), 0.52)
        for k, tf in enumerate((0.58, 0.68, 0.77, 0.84)):
            poser(out, glace_craque(0.58 + 0.08 * k, 1.35), tf)  # fracture de roche dense
            poser(out, vapeur_jet(0.14, 0.44, 650, 4400, 0.004, 0.045), tf)
        # CLIMAX 0.90 : éclatement monolithe pierre + braises
        poser(out, boum_grave(1.35, 72, 28, 1.0, 0.38), 0.90)
        poser(out, enclume_forge(0.95, 0.84, 0.75), 0.90)
        poser(out, roche_eboulement(1.50, 36, 0.92), 0.905)
        poser(out, braise_crepite(1.50, 0.68, 38.0, 0.60), 0.94)

    elif skin == "Seraph":
        # Faisceau cathédrale 0.00-0.45, ailes déployées 0.35-0.82,
        # CLIMAX ascension dorée + harpe 0.85, plumes 0.85-2.50
        poser(out, souffle_geste(0.50, 260, 1850, 920, 0.52, g=P["seed"] + 601, corps_grave=0.22), 0.00, 0.52)
        poser(out, accord_prisme([P["notes"][0] * 0.5, P["notes"][0], P["notes"][2]], 0.90, 0.12, 0.45, 0.64, 0.28), 0.02)
        # Ailes déployées 0.35-0.82 + glissando de harpe montant
        poser(out, plumes_froisse(0.50, 0.82, 14, True), 0.35)
        poser(out, montee(0.50, 350, 3400, 0.52), 0.35)
        for k, f in enumerate(P["notes"]):
            poser(out, note_harpe(f, 0.62, 0.24, 0.44 + 0.04 * k, 0.72), 0.40 + 0.062 * k)
        # CLIMAX 0.85 : ascension dorée + harpe radieuse
        poser(out, boum_grave(1.15, 78, 38, 0.88, 0.32), 0.85)
        poser(out, gong_sanctuaire(261.6, 1.55, 0.72, 0.76), 0.85)
        poser(out, accord_prisme([P["notes"][0], P["notes"][1], P["notes"][2], P["notes"][3], P["notes"][4]], 1.60, 0.015, 0.66, 0.88, 0.36), 0.855)
        for k, f in enumerate((P["notes"][2], P["notes"][3], P["notes"][4], P["notes"][5], P["notes"][6])):
            poser(out, note_harpe(f, 0.95, 0.35, 0.50, 0.70), 0.88 + 0.075 * k)
        # Plumes ascendantes 0.92-2.50
        poser(out, plumes_froisse(1.45, 0.52, 16, True), 0.95)
        poser(out, souffle(1.50, 1100, 6400, 0.08, 0.52, 0.30), 0.92)

    elif skin == "Specter":
        # Onde furtive 0.00, dédoublement fantômes 0.18-0.68,
        # CLIMAX phase-vanish sub-basse 0.72, rubans d'ombre 0.72-2.25
        poser(out, phase_spectre(260, 68, 0.38, 0.72), 0.00)
        poser(out, meca_clic_skin(skin, 0.95, 0.55, 1), 0.00)
        # 2 dédoublements fantômes décalés (0.20 et 0.44)
        poser(out, phase_spectre(340, 88, 0.32, 0.72), 0.20)
        poser(out, meca_clic_skin(skin, 1.12, 0.52, 2), 0.20)
        poser(out, phase_spectre(440, 96, 0.28, 0.78), 0.44)
        poser(out, meca_clic_skin(skin, 1.24, 0.58, 3), 0.44)
        poser(out, aspiration_vide(0.24, 0.62, 1200, 180), 0.48)
        # CLIMAX 0.72 : phase-vanish sub-basse profonde + implosion furtive
        poser(out, boum_grave(1.30, 86, 26, 1.0, 0.42), 0.72)
        poser(out, meca_verrou_skin(skin, 0.88, 0.90, 4), 0.72)
        poser(out, phase_spectre(320, 44, 1.15, 0.85), 0.725)
        # Rubans d'ombre emportés par un courant furtif 0.76-2.25
        poser(out, souffle_geste(1.42, 220, 1450, 340, 0.28, g=P["seed"] + 602, corps_grave=0.35), 0.78, 0.62)
        poser(out, cloche_douce(1480.0, 0.85, 0.30, 0.22, 2.0, 0.38), 0.75)
        poser(out, cloche_douce(1108.7, 0.95, 0.34, 0.18, 2.0, 0.35), 0.96)

    elif skin == "Plasma":
        # Verrouillage anneau 0.00-0.30, arcs crépitants & pincement 0.30-0.78,
        # CLIMAX décharge plasma 0.80, étincelles 0.80-2.35
        poser(out, meca_verrou_skin(skin, 0.85, 0.95, 1), 0.00)
        poser(out, corps(160, 64, 0.055, 0.24), 0.00, 0.68)
        for k, tb in enumerate((0.06, 0.14, 0.22)):
            poser(out, bobine_relais(330.0 + 110.0 * k, 0.16, 0.56, 1.20), tb)
        # Arcs crépitants & pincement EM 0.30-0.78
        poser(out, arc_plasma(0.52, 0.78, 190.0, 1.25), 0.28)
        poser(out, balayage_sin(240.0, 1480.0, 0.50, "exp") * env_cos(int(round(0.50 * SR)), 0.04, 0.35, 0.38) * 0.42, 0.29)
        poser(out, montee(0.48, 350, 4200, 0.56), 0.31)
        # CLIMAX 0.80 : décharge plasma massive
        poser(out, boum_grave(1.15, 92, 32, 1.0, 0.32), 0.80)
        poser(out, arc_plasma(0.68, 0.96, 145.0, 1.45), 0.80)
        poser(out, souffle(0.65, 800, 7400, 0.002, 0.15, 0.78), 0.80)
        poser(out, cloche_douce(880.0, 1.15, 0.38, 0.48, 2.0, 0.9), 0.805)
        poser(out, cloche_douce(1318.5, 1.05, 0.34, 0.38, 2.0, 0.8), 0.84)
        # Étincelles ionisées & refroidissement bobines 0.90-2.35
        poser(out, arc_plasma(1.35, 0.52, 260.0, 0.75), 0.92)
        poser(out, balayage_sin(680.0, 140.0, 1.10, "exp") * env_cos(int(round(1.10 * SR)), 0.02, 0.38) * 0.26, 0.98)

    elif skin == "Kitsune":
        # 5 feux-follets en hélice + papier ofuda 0.00-0.82,
        # CLIMAX sceau masque kitsune + gong/suzu 0.85, pétales 0.85-2.50
        for k, tf in enumerate((0.04, 0.19, 0.35, 0.51, 0.67)):
            poser(out, souffle_geste(0.24, 380 + 80 * k, 1650 + 180 * k, 720 + 90 * k, 0.42, g=P["seed"] + 601 + k), tf, 0.48)
            poser(out, papier_ofuda(0.22, 0.54), tf + 0.02)
            poser(out, note_harpe(P["notes"][k % len(P["notes"])], 0.48, 0.18, 0.52, 0.74), tf + 0.01)
        poser(out, suzu_clochette(0.42, 0.50, 4, 1.0), 0.42)
        poser(out, montee(0.68, 320, 2600, 0.46), 0.15)
        # CLIMAX 0.85 : sceau masque kitsune + gong sanctuaire + hyoshigi + suzu
        poser(out, boum_grave(1.20, 74, 34, 1.05, 0.34), 0.85)
        poser(out, hyoshigi_claque(1.10, 0.96), 0.85)
        poser(out, gong_sanctuaire(196.0, 1.65, 1.05, 0.74), 0.852)
        poser(out, suzu_clochette(0.85, 0.80, 6, 1.04), 0.86)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][5]], 1.45, 0.02, 0.58, 0.56, 0.28), 0.865)
        # Pétales & flammes spirituelles 0.95-2.50
        for k in range(6):
            tp = 0.98 + 0.20 * k
            poser(out, papier_ofuda(0.26, 0.36 * (1.0 - 0.45 * k / 6.0)), tp)
            poser(out, note_harpe(P["notes"][(k + 3) % len(P["notes"])], 0.55, 0.22, 0.28 * (1.0 - 0.45 * k / 6.0), 0.65), tp + 0.03)

    elif skin == "Kraken":
        # Tourbillon + ping sonar profond 0.00-0.35, tentacules qui enlacent 0.30-0.88,
        # CLIMAX traction abyssale + geyser 0.92, bulles 0.92-2.55
        poser(out, souffle_geste(0.55, 160, 880, 380, 0.48, g=P["seed"] + 601, corps_grave=0.50), 0.00, 0.58)
        poser(out, sonar_ping(660.0, 0.92, 0.68), 0.03)
        poser(out, nuee(0.55, 28, 0.16, 2.2, 7.5, 0.45, alpha=1.8), 0.04)
        # 5 tentacules qui surgissent et enlacent (0.32..0.82)
        for k, tt in enumerate((0.32, 0.45, 0.57, 0.69, 0.80)):
            poser(out, souffle_geste(0.24, 180, 1250, 480, 0.36, g=P["seed"] + 605 + k, corps_grave=0.42), tt, 0.56)
            poser(out, corps(130 - 8 * k, 48, 0.055, 0.20), tt + 0.02, 0.62)
            poser(out, gong_sanctuaire(230.0 - 10.0 * k, 0.26, 0.32, 0.48), tt + 0.03)
            poser(out, nuee(0.28, 18, 0.08, 1.5, 5.8, 0.42, alpha=1.9), tt + 0.02)
        poser(out, montee(0.55, 140, 1500, 0.58), 0.36)
        # CLIMAX 0.92 : traction abyssale + geyser + cloche de plongée
        poser(out, boum_grave(1.45, 66, 26, 1.0, 0.44), 0.92)
        poser(out, gong_sanctuaire(165.0, 1.50, 0.72, 0.52), 0.92)
        poser(out, souffle(1.20, 150, 2600, 0.006, 0.26, 0.86), 0.92)
        poser(out, souffle(0.85, 1600, 7400, 0.004, 0.15, 0.62), 0.925)
        # Bulles abyssales remontantes 0.94-2.55
        poser(out, nuee(1.55, 165, 0.24, 0.9, 8.2, 0.82, alpha=2.0, sigma=(0.15, 0.95)), 0.93)
        poser(out, nuee(1.30, 85, 0.48, 0.6, 3.2, 0.48, alpha=2.3, sigma=(0.25, 0.95)), 1.18)
        poser(out, sonar_ping(554.4, 0.95, 0.32), 1.48)

    elif skin == "Titan":
        # 4 balises ambre 0.00-0.45, descente sifflement 0.50-0.74,
        # CLIMAX impact sismique bélier 0.75, débris & vapeur remontée 1.80-2.40
        for k, tb in enumerate((0.02, 0.13, 0.24, 0.35)):
            poser(out, balise_ambre(740.0 + 95.0 * k, 0.22, 0.68), tb)
        # Descente sifflement 0.49-0.745
        poser(out, sifflement_chute(0.26, 1950.0, 290.0, 0.86), 0.49)
        # CLIMAX 0.75 : impact sismique bélier massif
        poser(out, boum_grave(1.35, 74, 24, 1.0, 0.40), 0.75)
        poser(out, enclume_forge(0.95, 0.76, 0.68), 0.75)
        poser(out, meca_verrou_skin(skin, 0.95, 0.82, 8), 0.752)
        poser(out, roche_eboulement(1.10, 32, 0.88), 0.76)
        # Remontée hydraulique & vapeur 1.80-2.40
        poser(out, verin_pneumatique(0.32, 0.72, 1.35, True), 1.78)
        poser(out, vapeur_jet(0.62, 0.70, 720, 5600, 0.015, 0.22), 1.84)
        poser(out, balayage_sin(160.0, 340.0, 0.52, "exp") * forme_cloche(int(round(0.52 * SR)), 0.45, 2.5) * 0.32, 1.88)

    elif skin == "Nova":
        # Cœur stellaire 0.00-0.55, aspiration vide (quasi silence 0.74-0.83!),
        # CLIMAX supernova prismatique 0.85, nébuleuse 0.85-2.45
        poser(out, accord_prisme([P["notes"][0] * 0.5, P["notes"][0], P["notes"][2]], 0.58, 0.05, 0.26, 0.62, 0.30), 0.00)
        poser(out, boum_grave(0.54, 72, 52, 0.58, 0.24), 0.02)
        for k, f in enumerate((P["notes"][1], P["notes"][2], P["notes"][3])):
            poser(out, cloche_douce(f, 0.28, 0.09, 0.34, 2.0, 0.65), 0.14 + 0.14 * k)
        # Aspiration vide 0.52 -> 0.74 (se pince dans le silence total 0.74-0.83 !)
        poser(out, aspiration_vide(0.22, 0.84, 1850.0, 150.0), 0.52)
        # Fenêtre de silence dramatique préservée APRÈS réverbération !
        silence_fen = (0.745, 0.835, 0.0018)
        # CLIMAX 0.85 : supernova prismatique
        poser(out, boum_grave(1.40, 76, 28, 1.0, 0.40), 0.85)
        poser(out, souffle(0.85, 500, 7400, 0.003, 0.20, 0.74), 0.85)
        poser(out, accord_prisme([P["notes"][0], P["notes"][1], P["notes"][2], P["notes"][3], P["notes"][4], P["notes"][5]], 1.62, 0.012, 0.70, 0.92, 0.40), 0.852)
        for k in range(10):
            ts = 0.89 + 0.14 * k
            poser(out, cloche_douce(P["notes"][k % len(P["notes"])] * (1.0 if k < 5 else 1.5), 0.50, 0.18, 0.32 * (1.0 - 0.55 * k / 10.0), 2.0, 0.6), ts)
        # Nébuleuse soyeuse 0.90-2.45
        poser(out, souffle(1.50, 600, 5600, 0.08, 0.55, 0.36), 0.92)

    elif skin == "Frostwyrm":
        # Gel rampant + pics de glace 0.00-0.75, craquement figé 0.75-0.90,
        # CLIMAX éclatement cristal de glace 0.92, poudreuse 0.92-2.50
        poser(out, vapeur_jet(0.76, 0.58, 1200, 7400, 0.04, 0.28), 0.00)
        poser(out, montee(0.74, 420, 4200, 0.48), 0.02)
        # 5 pics de glace obliques surgissant
        for k, tg in enumerate((0.08, 0.22, 0.36, 0.50, 0.64)):
            poser(out, glace_craque(0.68 + 0.05 * k, 1.15 - 0.06 * k), tg)
            poser(out, cloche_douce(P["notes"][k % len(P["notes"])], 0.35, 0.11, 0.24, 1.5, 0.75), tg + 0.006)
        # Craquement figé 0.75-0.90 (tension glaciaire imminente)
        for k, tf in enumerate((0.76, 0.825, 0.88)):
            poser(out, glace_craque(0.72 + 0.09 * k, 0.88), tf)
        # CLIMAX 0.92 : éclatement cristal de glace massif
        poser(out, boum_grave(1.25, 82, 32, 0.96, 0.34), 0.92)
        poser(out, glace_craque(1.0, 1.35), 0.92)
        poser(out, eclats_glace(1.52, 72, 0.95, 0.22), 0.922)
        poser(out, accord_prisme([P["notes"][0], P["notes"][2], P["notes"][3], P["notes"][5]], 1.35, 0.015, 0.52, 0.52, 0.35), 0.928)
        # Poudreuse boréale 0.96-2.50
        poser(out, souffle(1.48, 1200, 7200, 0.05, 0.52, 0.44), 0.96)

    # Réverbération un peu plus cinématique sur les Finishers
    duree_r, tau_r, mix_r, lo_r, hi_r = P["piece"]
    piece_fin = (min(1.15, duree_r * 1.35), min(0.24, tau_r * 1.35), min(0.24, mix_r * 1.25), lo_r, hi_r)

    return master_epic(
        out, crete=-1.0, rms_cible=-10.8, max_drive=6.2, satur=1.42,
        fade_in=0.002, fade_out=0.075, piece=piece_fin, g_rev=P["seed"] + 699,
        silence_fenetre=silence_fen,
    )


# ============================================================ REGISTRE DES 60 SONS
GENERATEURS = {
    "Sortie": generer_sortie,
    "Inspect": generer_inspect,
    "Recharge": generer_recharge,
    "TirMeca": generer_tir_meca,
    "Kill": generer_kill,
    "Finisher": generer_finisher,
}

SONS = {}
for _skin in SKINS:
    for _role in ROLES:
        _nom = f"E_{_skin}_{_role}"
        SONS[_nom] = (lambda s=_skin, r=_role: GENERATEURS[r](s))


# ============================================================ MESURES, DIAGNOSTICS & SONS.md
def lire_wav(chemin):
    with wave.open(chemin, "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == SR
        brut = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return brut, brut.astype(np.float64) / 32767.0


def mesurer_fichier(chemin, role, skin):
    brut, x = lire_wav(chemin)
    n = len(x)
    dur = n / SR
    cr = crete_db(x)
    rms = rms_db(x)
    r150 = rms_db(x[: min(n, int(0.15 * SR))])

    # RMS actif (fenêtres 50 ms au-dessus de -35 dBFS)
    pas = int(0.05 * SR)
    blocs = [np.mean(x[i:i + pas] ** 2) for i in range(0, max(1, n - pas + 1), pas)]
    actifs = [p for p in blocs if p > 10.0 ** (-35.0 / 10.0)]
    rms_act = 10.0 * math.log10(float(np.mean(actifs)) + 1e-12) if actifs else rms

    # Détection d'écrêtage (échantillons saturés >= 32766)
    clips = int(np.sum(np.abs(brut) >= 32766))

    # Détection clics de bord (début et fin)
    deb_abs = float(np.max(np.abs(x[:4])))
    fin_abs = float(np.max(np.abs(x[-8:])))
    deb_jump = float(np.max(np.abs(np.diff(x[: min(n, int(0.002 * SR))])))) if n > 4 else 0.0
    fin_jump = float(np.max(np.abs(np.diff(x[-min(n, int(0.005 * SR)):])))) if n > 4 else 0.0
    # Un clic réel de bord = amplitude non-nulle au 1er/dernier sample (> -40 dBFS) ou saut brutal en fin de fichier
    clic_deb = (abs(float(x[0])) > 0.005) or (deb_abs > 0.08 and role not in ("TirMeca", "Kill"))
    clic_fin = (abs(float(x[-1])) > 0.005) or (fin_abs > 0.008) or (fin_jump > 0.03)

    # Spectre : % d'énergie au-dessus de 9,5 kHz & centre de gravité
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(n, 1.0 / SR)
    hf95 = 100.0 * float(X[f > 9500.0].sum()) / (float(X.sum()) + 1e-12)
    centre = float((f * X).sum()) / (float(X.sum()) + 1e-12)

    # Contrôle spécifique par rôle (vérification de synchro temporelle)
    note_extra = ""
    if role == "Finisher":
        t_cli = FINISHER_CLIMAX[skin]
        ia = max(0, int((t_cli - 0.015) * SR))
        ib = min(n, int((t_cli + 0.14) * SR))
        cr_cli = crete_db(x[ia:ib])
        note_extra = f"climax@{t_cli:.2f}s ({cr_cli:.1f} dBFS)"
        if skin == "Nova":
            va, vb = int(0.75 * SR), int(0.825 * SR)
            rms_vac = rms_db(x[va:vb])
            note_extra += f" ; vide 0.75-0.825s: {rms_vac:.1f} dBFS"
    elif role == "Recharge":
        ia, ib = int(1.385 * SR), int(1.455 * SR)
        # Vérifie que les 6 cartouches (0.80..1.30) ont bien toutes un pic net > -12 dBFS
        cart_min = min(crete_db(x[int((tc - 0.01) * SR): int((tc + 0.025) * SR)]) for tc in RECH_T["cartouches"])
        note_extra = f"ferm@1.40s ({crete_db(x[ia:ib]):.1f}) ; 6 cart>={cart_min:.1f} dBFS"
    elif role == "Sortie":
        t_pk = float(np.argmax(np.abs(x))) / SR
        note_extra = f"pic@{t_pk:.2f}s"
    elif role == "TirMeca":
        cr0 = crete_db(x[: int(0.015 * SR)])
        cr_idx = crete_db(x[int(0.070 * SR): int(0.105 * SR)])
        note_extra = f"att@0.00s ({cr0:.1f}) ; idx@0.075s ({cr_idx:.1f})"

    alertes = []
    if clips > 0:
        alertes.append(f"CLIP({clips})")
    if clic_deb:
        alertes.append(f"CLIC_DEB({deb_abs:.3f})")
    if clic_fin:
        alertes.append(f"CLIC_FIN({fin_abs:.3f})")
    if rms < -22.0:
        alertes.append(f"TROP_FAIBLE({rms:.1f})")
    if rms > -6.0:
        alertes.append(f"TROP_FORT({rms:.1f})")
    if abs(cr - (-1.0)) > 0.25:
        alertes.append(f"CRETE({cr:.1f})")
    if hf95 > 1.0:
        alertes.append(f"HF>9.5k({hf95:.2f}%)")

    return {
        "dur": dur,
        "crete": cr,
        "rms": rms,
        "r150": r150,
        "rms_act": rms_act,
        "clips": clips,
        "deb_abs": deb_abs,
        "fin_abs": fin_abs,
        "clic_deb": clic_deb,
        "clic_fin": clic_fin,
        "hf95": hf95,
        "centre": centre,
        "extra": note_extra,
        "alertes": alertes,
    }


def ecrire_sons_md(mesures):
    nb_ok = sum(1 for m in mesures.values() if not m["alertes"])
    nb_tot = len(mesures)
    L = [
        "# Rapport Audio — 10 Skins Épiques v2 (60 fichiers WAV)",
        "",
        "> Synthèse physique & modale 100 % NumPy (zéro sample externe), générée par `audio/epic_v2/epic_v2_sons.py`.",
        "> Format : **44,1 kHz / 16-bit PCM mono** · Crête cible **-1,0 dBFS** · Passe-bas doux **~9,2 kHz** · Zéro clic début/fin.",
        "",
        f"## Bilan Contrôle Qualité : **{nb_ok} / {nb_tot} fichiers conformes**",
        "",
        "### Synthèse par rôle",
        "",
        "| Rôle | Nb | Durées | Crête | RMS min..max | RMS 150 ms min..max | >9,5 kHz max | Écrêt. | Clics bord |",
        "|---|---:|---|---:|---:|---:|---:|---:|---|",
    ]
    for role in ROLES:
        ms = [mesures[f"E_{s}_{role}"] for s in SKINS if f"E_{s}_{role}" in mesures]
        if not ms:
            continue
        durs = sorted(set(round(m["dur"], 2) for m in ms))
        dur_txt = f"{durs[0]:.2f} s" if len(durs) == 1 else f"{durs[0]:.2f}–{durs[-1]:.2f} s"
        r_min, r_max = min(m["rms"] for m in ms), max(m["rms"] for m in ms)
        r150_min, r150_max = min(m["r150"] for m in ms), max(m["r150"] for m in ms)
        hf_max = max(m["hf95"] for m in ms)
        clips_tot = sum(m["clips"] for m in ms)
        clics_tot = sum(1 for m in ms if m["clic_deb"] or m["clic_fin"])
        L.append(
            f"| **{role}** | {len(ms)} | {dur_txt} | -1.0 dBFS | {r_min:.1f} à {r_max:.1f} dBFS | "
            f"{r150_min:.1f} à {r150_max:.1f} dBFS | {hf_max:.2f} % | {clips_tot} | "
            f"{'0 (OK)' if clics_tot == 0 else str(clics_tot)} |"
        )
    L += [
        "",
        "### Tableau complet des 60 fichiers",
        "",
        "| Fichier | Durée | Crête | RMS | RMS 150 ms | RMS actif | >9,5 kHz | Centre | Écrêt. | Bords | Contrôle | Statut |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for nom in SONS:
        if nom not in mesures:
            continue
        m = mesures[nom]
        bords = "OK" if (not m["clic_deb"] and not m["clic_fin"]) else ("DEB" if m["clic_deb"] else "") + ("FIN" if m["clic_fin"] else "")
        statut = "OK" if not m["alertes"] else "WARN: " + ", ".join(m["alertes"])
        L.append(
            f"| `{nom}.wav` | {m['dur']:.2f} s | {m['crete']:.1f} | {m['rms']:.1f} | {m['r150']:.1f} | "
            f"{m['rms_act']:.1f} | {m['hf95']:.2f} % | {m['centre']:.0f} Hz | {m['clips']} | {bords} | "
            f"{m['extra'] or '—'} | {statut} |"
        )

    L += ["", "## Détail par skin", ""]
    for skin in SKINS:
        L.append(f"### {skin}")
        for role in ROLES:
            nom = f"E_{skin}_{role}"
            if nom not in mesures:
                continue
            m = mesures[nom]
            extra = f" — {m['extra']}" if m["extra"] else ""
            st = "OK" if not m["alertes"] else "WARN: " + ", ".join(m["alertes"])
            L.append(
                f"- **`{nom}.wav`** ({m['dur']:.2f} s) : crête **{m['crete']:.1f} dBFS**, RMS **{m['rms']:.1f} dBFS**, "
                f"RMS(150 ms) **{m['r150']:.1f} dBFS**, >9,5 kHz {m['hf95']:.2f} %, centre {m['centre']:.0f} Hz{extra} — **{st}**"
            )
        L.append("")

    chemin_md = os.path.join(ICI, "SONS.md")
    with open(chemin_md, "w", encoding="utf-8") as f:
        f.write("\n".join(L).rstrip() + "\n")
    return chemin_md


def main():
    filtres = sys.argv[1:]
    if filtres:
        cibles = [nom for nom in SONS if any(flt.lower() in nom.lower() for flt in filtres)]
    else:
        cibles = list(SONS.keys())

    print(f"Génération de {len(cibles)} fichiers audio dans {ICI} ...")
    for nom in cibles:
        x = SONS[nom]()
        ws.ecrire_wav(os.path.join(ICI, nom + ".wav"), x)

    mesures = {}
    nb_warn = 0
    for skin in SKINS:
        for role in ROLES:
            nom = f"E_{skin}_{role}"
            chemin = os.path.join(ICI, nom + ".wav")
            if not os.path.exists(chemin):
                continue
            m = mesurer_fichier(chemin, role, skin)
            mesures[nom] = m
            if m["alertes"]:
                nb_warn += 1
            st = "OK" if not m["alertes"] else "WARN: " + ",".join(m["alertes"])
            print(
                f"{nom:<24s} {m['dur']:5.2f}s  cr={m['crete']:5.1f}  rms={m['rms']:5.1f}  "
                f"r150={m['r150']:5.1f}  act={m['rms_act']:5.1f}  hf95={m['hf95']:4.2f}%  "
                f"fc={m['centre']:4.0f}Hz  {m['extra']:<26s} [{st}]"
            )

    chemin_md = ecrire_sons_md(mesures)
    print(f"\nTerminé : {len(mesures)} WAV vérifiés, {nb_warn} alerte(s). Rapport écrit : {chemin_md}")


if __name__ == "__main__":
    main()
