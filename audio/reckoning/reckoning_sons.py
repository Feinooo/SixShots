# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « RECKONING » (MYTHIC, le Juge du Jugement Dernier) : ses 15 sons, fabriqués ici.
Synthèse numpy faite maison : aucun enregistrement, aucun son repris d'un clip, d'un jeu ou d'un artiste, aucune mélodie
connue, aucun texte. Outils importés tels quels (jamais modifiés) : audio/watergun_sons.py (ws), audio/basique_sons.py (bs)
et les petites fonctions de mesure et de niveau de audio/wyrmfire/wyrmfire_sons.py (wf).

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I audio/reckoning/reckoning_sons.py [noms...] [--couches]

Sortie (ici) : <nom>.wav (44,1 kHz, 16 bits, mono) + <nom>.png (enveloppe + spectrogramme) + SONS.md (instants MESURÉS dans
les .wav, niveaux, références), réécrit à chaque lancement à partir de tous les .wav présents.
--couches : part d'énergie de chaque couche (pour équilibrer).

Direction : docs/reckoning/DIRECTION_ARTISTIQUE.md §6 et §8 ; moments : docs/reckoning/CONTRAT_SONS.md §3 (tables en
MAJUSCULES ci-dessous : changer les deux ensemble).

Les timbres (chacun un petit modèle physique) :
  - MAILLET : bois dur sur socle de pierre. Deux contacts à 1-2 ms, tête de bois (modes 480-4100 Hz, amortis 4-22 ms), socle
    (16 modes serrés 180-2600 Hz : aucun ne ressort, donc ni cloche ni note), masse = bruit grave très court + modes 60-210 Hz
    SANS glissement de hauteur (ce qui ferait une grosse caisse) ; autour, la SALLE immense ;
  - SALLE : réflexions nettes (11 échos de pierre entre 13 et 131 ms) puis queue diffuse dont chaque bande a sa durée (graves
    longs, aigus vite éteints : une queue sombre) ;
  - CUIVRES : chaque instrumentiste est synthétisé seul. Harmoniques dont la coupure suit le SOUFFLE (avec 12 ms de retard : le
    son s'ouvre après l'attaque), note attrapée par-dessous (30-55 cents) puis légèrement dépassée, coup de langue, lèvres qui
    hésitent 40 ms, dérive et micro-instabilité, vibrato tardif, souffle ; pavillon (rayonnement + 2 formants) ; un pupitre =
    plusieurs instrumentistes décalés de 0-16 ms et désaccordés de quelques cents ;
  - CHŒUR : 8 à 16 chanteurs, source glottique (harmoniques) dont chaque harmonique passe dans des formants MOBILES (« o » -> « a ») :
    le vibrato promène les harmoniques dans les formants, ce qu'un orgue ne fait jamais ; vibrato, taille de gorge, départ et
    justesse propres à chacun ; souffle ;
  - BALANCE : chaînes (nuées de maillons, chacun à sa hauteur, 5-20 ms) et plateaux de métal ÉPAIS (10 modes < 65 ms + choc) ;
  - PIERRE qui glisse (accrocs qui font sonner la pierre + grondement), CIRE qui craque (fracture sèche, mate, + fragments),
    LUMIÈRE (souffle accordé : bandes de bruit très étroites sur ré-la-ré, + air), FEUILLES D'OR (froissements qui battent).
Harmonie : ré dorien (ré mi fa sol la si do), qui s'ouvre en ré MAJEUR sur la sentence (tierces pures : fa# à 5/4).
Rien au-dessus de ~9 kHz. Une graine par élément (reproductible).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True          # n'écrit rien dans les __pycache__ des autres dossiers
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.dirname(ICI)
_spec = importlib.util.spec_from_file_location("wyrmfire_sons", os.path.join(AUDIO, "wyrmfire", "wyrmfire_sons.py"))
wf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wf)
bs, ws = wf.bs, wf.ws

SR = ws.SR
T, piste, poser, bande, env, bruit = ws.T, ws.piste, ws.poser, ws.bande, ws.env, ws.bruit
norm, convol, forme_cloche, filtre_mobile = bs.norm, bs.convol, bs.forme_cloche, bs.filtre_mobile
etincelle, mat, resonance = bs.etincelle, bs.mat, bs.resonance
graine, R, N, db, lisse, mod_lente, rms1, profil = wf.graine, wf.R, wf.N, wf.db, wf.lisse, wf.mod_lente, wf.rms1, wf.profil
impulsions, env_bande, decalage, souffle_cale, sonie = wf.impulsions, wf.env_bande, wf.decalage, wf.souffle_cale, wf.sonie
SORTIE = ICI

RE_MAJ = {"F#"}                          # notes jouées en tierce pure au-dessus de ré


def hz(nom):
    """'D4' -> 293,7 Hz. Le fa# est une tierce PURE (5/4 de ré, 14 cents sous le tempérament) : les pupitres accordent ainsi
    leurs accords majeurs, sans battement."""
    if nom[:-1] in RE_MAJ:
        return wf.hz("D" + nom[-1]) * 1.25
    return wf.hz(nom)


# ============================================================ modulations lentes (calculées à 689 Hz, puis interpolées)
HOP = 64


def nctrl(n):
    return n // HOP + 2


def modc(m, hi, lo=0.0):
    """Fluctuation au hasard au taux de contrôle, gardée entre lo et hi Hz, centrée, écart-type 1."""
    M = 2 * m + 64
    X = np.fft.rfft(R().standard_normal(M))
    f = np.fft.rfftfreq(M, HOP / SR)
    X *= (f >= lo) / (1 + (f / hi) ** 6)
    y = np.fft.irfft(X, M)[:m]
    y -= np.mean(y)
    return y / (np.std(y) + 1e-9)


def vers_audio(c, n):
    return np.interp(np.arange(n) / HOP, np.arange(len(c)), c)


def lisse_pas(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


# ============================================================ LA SALLE (tribunal immense, tout en pierre)
_IR = {}


def salle(g=77, duree=1.9, rt=1.5, clarte=1.0, net=0.55):
    """Réponse de la salle : réflexions nettes de la pierre (assombries avec la distance), puis queue diffuse bande par bande
    (graves : rt s ; aigus : 0,2 x rt). Énergie totale 1 : le « mix » se lit comme un rapport réverbéré / direct."""
    cle = (g, duree, rt, clarte, net)
    if cle in _IR:
        return _IR[cle]
    graine(g)
    n = N(duree)
    t = np.arange(n) / SR
    tard = np.zeros(n)
    for lo, hi, k, a in ((60, 180, 1.0, 0.45), (180, 420, 1.0, 0.9), (420, 900, 0.85, 1.0), (900, 1900, 0.62, 0.72 * clarte),
                         (1900, 3800, 0.40, 0.42 * clarte), (3800, 7000, 0.22, 0.2 * clarte)):
        b = rms1(bande(bruit(duree), lo, hi, 0.18))
        tard += a * b * np.exp(-6.91 * t / (rt * k))
    tard *= 1 - np.exp(-np.maximum(t - 0.012, 0) / 0.035)
    tot = np.zeros(n)
    for i, ms in enumerate((13.1, 19.7, 27.3, 34.9, 43.7, 53.9, 66.1, 79.3, 94.7, 111.7, 130.9)):
        ech = bande(bruit(0.006), 180, 5200 * clarte * 0.86 ** i + 700, 0.3) * env(N(0.006), 0.0002, 0.0011)
        poser(tot, ech / np.sqrt(np.sum(ech ** 2)), ms / 1000, 0.74 ** i)
    tot /= np.sqrt(np.sum(tot ** 2))
    tard /= np.sqrt(np.sum(tard ** 2))
    ir = np.sqrt(net) * tot + np.sqrt(1 - net) * tard
    ir *= np.clip((duree - t) / 0.2, 0, 1)
    _IR[cle] = ir / np.sqrt(np.sum(ir ** 2))
    return _IR[cle]


class Mix:
    """Une piste à deux bus : le son direct (x) et l'envoi vers la salle (s). Garde la trace de chaque couche (--couches)."""

    def __init__(self, d, envoi=0.3):
        self.x, self.s, self.envoi, self.couches = piste(d), piste(d), envoi, []

    def __call__(self, src, t0=0.0, gain=1.0, envoi=None, direct=1.0):
        """envoi : niveau envoyé à la salle ; direct : part directe (0,2 = instrument lointain)."""
        y = piste(len(self.x) / SR)
        poser(y, src, t0, gain)
        self.x += direct * y
        self.s += (self.envoi if envoi is None else envoi) * y
        self.couches.append((sys._getframe(1).f_lineno, t0, gain, np.max(np.abs(y)) * max(direct, 1e-3), np.sum(y ** 2),
                             np.sum(y[:N(0.15)] ** 2)))
        return self

    def rapport(self):
        e = sum(c[4] for c in self.couches) + 1e-12
        e150 = sum(c[5] for c in self.couches) + 1e-12
        crete = np.max(np.abs(self.x)) + 1e-12
        return "\n".join("    l.%4d  t=%.3f  gain %.3f  crête %6.1f dB  énergie %5.1f %%  (150 ms : %5.1f %%)"
                         % (l, t0, gn, db(pk / crete), 100 * en / e, 100 * en1 / e150)
                         for l, t0, gn, pk, en, en1 in sorted(self.couches, key=lambda c: -c[4]))


# ============================================================ FRAPPES : modes amortis
def modes(fs, decs, amps, d, desaccord=0.004, att=0.00012):
    """Objet frappé : sinus amortis à phases quelconques, chacun avec un jumeau à peine désaccordé."""
    t = T(d)
    x = np.zeros_like(t)
    for f, dc, a in zip(fs, decs, amps):
        if f > 8200 or a <= 0:
            continue
        x += a * np.sin(2 * np.pi * f * t + R().random() * 6.283) * np.exp(-t / dc)
        f2 = f * (1 + desaccord * R().uniform(0.4, 1.0) * R().choice([-1, 1]))
        x += 0.5 * a * np.sin(2 * np.pi * f2 * t + R().random() * 6.283) * np.exp(-t / (0.85 * dc))
    return norm(x * (1 - np.exp(-t / att)))


BOIS = ([482, 793, 1237, 1713, 2380, 3150, 4120], [0.022, 0.019, 0.014, 0.010, 0.0072, 0.005, 0.0035],
        [0.70, 1.0, 1.05, 0.90, 0.70, 0.48, 0.30])


def socle(d, grave=1.0, dec=1.0, k=16, f_lo=180.0, f_hi=2600.0):
    """Le bloc de pierre : k modes serrés (log), amortis 30 -> 6 ms : une couleur, jamais une note."""
    fs = np.exp(np.linspace(np.log(f_lo), np.log(f_hi), k)) * R().uniform(0.94, 1.06, k) * grave
    decs = 0.030 * (fs / (f_lo * grave)) ** -0.55 * dec * R().uniform(0.8, 1.2, k)
    amps = R().uniform(0.6, 1.0, k) * (fs / (600 * grave)) ** -0.15
    return modes(fs, decs, amps, d)


def masse(d, grave=1.0, dec=1.0):
    """Le poids du coup, SANS glissement de hauteur (sinon : grosse caisse) : bruit 45-260 Hz + 5 modes sourds."""
    n = N(d)
    x = norm(bande(bruit(d), 48 * grave, 260 * grave, 0.3) * env(n, 0.0008, 0.026 * dec))
    m = modes([64 * grave, 87 * grave, 118 * grave, 163 * grave, 214 * grave],
              [0.055 * dec, 0.048 * dec, 0.040 * dec, 0.030 * dec, 0.024 * dec], [0.7, 0.9, 1.0, 0.85, 0.6], d, att=0.0008)
    return norm(0.75 * x + m)


def contact(f=1300.0):
    """La force du choc lui-même : une seule poussée très brève (0,4 ms), toujours dans le même sens. C'est elle qui rend la
    première milliseconde franche, quelles que soient les phases des modes."""
    t = T(0.004)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.00042))


def maillet(g, grave=1.0, d=0.45, poids=0.40, pierre=0.8, eclat=0.9, dec=1.0):
    """LE coup de maillet : bois dur sur pierre, sec (« TOK »). grave < 1 : plus gros. La salle fait le reste."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(700, 8000, 0.00035), 0, 0.85 * eclat)
    poser(out, contact(1300 * grave ** 0.3), 0, 1.5 * eclat)
    poser(out, etincelle(900, 6500, 0.0003), R().uniform(0.0012, 0.0021), 0.45 * eclat)       # la tête bascule : 2e contact
    fs, decs, amps = BOIS
    poser(out, modes([f * grave * R().uniform(0.985, 1.015) for f in fs], [x * dec for x in decs], amps, min(d, 0.2)), 0, 1.0)
    poser(out, socle(min(d, 0.25), grave, dec), 0.0004, pierre)
    poser(out, mat(260 * grave, 2300, 0.0055 * dec, 0.05), 0, 0.55)
    poser(out, masse(min(d, 0.35), grave, dec), 0, poids)
    return norm(out)


def maillet_colossal(g, d=0.9, eclat=1.0, poids=1.0):
    """Le maillet du Juge : trois couches de tailles différentes frappées ENSEMBLE (bois net, tête énorme, socle qui encaisse),
    un craquement de pierre, l'air chassé."""
    graine(g)
    out = piste(d)
    poser(out, maillet(g + 1, 0.95, 0.4, poids=0.10, pierre=0.8, eclat=1.0, dec=1.1), 0, 1.0 * eclat)
    poser(out, maillet(g + 2, 0.66, 0.5, poids=0.28, pierre=1.0, eclat=0.7, dec=1.5), 0.0003, 0.95)
    poser(out, maillet(g + 3, 0.45, 0.6, poids=0.75, pierre=1.0, eclat=0.3, dec=2.0), 0.0006, 0.50 * poids)
    graine(g + 4)
    n = N(d)
    poser(out, norm(bande(bruit(d), 220, 1900, 0.4) * env(n, 0.0015, 0.045)), 0, 0.36)          # l'air chassé
    poser(out, wf.craquement(g + 5, n_frac=5, etale=0.05, grave=0.75, masse=0.2, d=0.25), 0.001, 0.35 * eclat)
    return norm(out)


# ============================================================ LES CUIVRES
CUIVRES = {   # rad : rayonnement du pavillon ; fc : coupure au repos / à pleine force ; pente ; formants (f, largeur, gain)
    "trompette": dict(rad=780.0, fc0=650.0, fc1=2550.0, p=3.3, form=((1250.0, 420.0, 0.55), (2350.0, 700.0, 0.35)), scoop=42.0),
    "cor":       dict(rad=260.0, fc0=300.0, fc1=1000.0, p=3.0, form=((430.0, 200.0, 0.45), (900.0, 350.0, 0.30)), scoop=52.0),
    "trombone":  dict(rad=330.0, fc0=340.0, fc1=1550.0, p=3.0, form=((600.0, 260.0, 0.50), (1450.0, 500.0, 0.35)), scoop=48.0),
}


def instrumentiste(g, f, d, genre="trompette", att=0.035, rel=0.10, force=1.0, forme=None, vib=1.0, langue=1.0):
    """UN cuivre. Le souffle A(t) commande tout : le niveau ET la coupure des harmoniques (retard 12 ms, puissance 1,5) ; note
    attrapée par-dessous, dépassée d'un rien, puis tenue (dérive + micro-instabilité) ; vibrato qui n'arrive qu'après 0,3 s."""
    graine(g)
    C = CUIVRES[genre]
    n = N(d)
    m = nctrl(n)
    tc = np.arange(m) * HOP / SR
    A = 1 - np.exp(-2.2 * (tc / att) ** 1.7)
    A = A * (1 + 0.20 * np.exp(-0.5 * ((tc - 1.5 * att) / (0.6 * att)) ** 2))                  # l'attaque pousse un peu
    if d > 0.3:                                                              # note tenue : elle attaque, recule, puis regonfle
        A = A * (1 - R().uniform(0.16, 0.30) * lisse_pas((tc - 1.6 * att) / 0.07) * (1 - lisse_pas((tc - 0.17) / R().uniform(0.22, 0.38))))
    if forme is not None:
        A = A * forme(tc)
    A = A * np.sin(0.5 * np.pi * np.clip((d - tc) / rel, 0, 1)) ** 1.6
    A = A * np.exp(0.065 * modc(m, 7.0, 0.5)) * (1 + 0.16 * modc(m, 95.0, 30.0) * np.exp(-tc / 0.035))   # les lèvres hésitent
    r = int(round(0.012 * SR / HOP))
    b = np.convolve(np.concatenate([np.zeros(2 * r), A]), np.exp(-np.arange(3 * r) / r) / np.sum(np.exp(-np.arange(3 * r) / r)),
                    mode="full")[2 * r:2 * r + m]
    pavillon = R().uniform(0.90, 1.12)
    fc = (C["fc0"] + (C["fc1"] * force - C["fc0"]) * np.clip(b, 0, 1.35) ** 1.5) * pavillon * np.exp(0.06 * modc(m, 5.0, 0.4))
    taux = R().uniform(4.9, 5.7)
    prof = R().uniform(7.0, 13.0) * vib * lisse_pas((tc - R().uniform(0.26, 0.40)) / 0.35)
    ph_v = 2 * np.pi * np.cumsum(taux * (1 + 0.05 * modc(m, 1.5))) * HOP / SR + R().random() * 6.283
    cents = (-C["scoop"] * R().uniform(0.75, 1.25) * np.exp(-tc / R().uniform(0.014, 0.024))
             + R().uniform(4, 11) * np.exp(-0.5 * ((tc - 0.065) / 0.025) ** 2)
             + 2.6 * modc(m, 2.5, 0.2) + 1.8 * modc(m, 38.0, 9.0) * (1 + 2.5 * np.exp(-tc / 0.03)) + prof * np.sin(ph_v)
             - R().uniform(6, 16) * lisse_pas(1 - (d - tc) / (0.7 * rel)))                      # le souffle lâche : la note baisse un peu
    fi = f * 2 ** (cents / 1200)
    z = np.exp(2j * np.pi * np.cumsum(vers_audio(fi, n)) / SR)
    zk = np.ones(n, complex)
    x = np.zeros(n)
    A2 = A * (1 + 0.035 * (prof / 10) * np.sin(ph_v + 0.6))
    for k in range(1, int(7600 / f) + 1):
        zk = zk * z
        fk = k * fi
        a = (fk / C["rad"]) / np.sqrt(1 + (fk / C["rad"]) ** 2) / (1 + (fk / fc) ** C["p"])
        for F, B, gn in C["form"]:
            a = a * (1 + gn * np.exp(-0.5 * ((fk - F * pavillon) / B) ** 2))
        a = a * A2 * np.exp(0.09 * modc(m, 9.0, 1.0))
        th = R().normal(0, 0.30)
        x += vers_audio(a, n) * (zk.imag * np.cos(th) + zk.real * np.sin(th))
    ref = np.sqrt(np.mean(x ** 2)) + 1e-9
    Aa = vers_audio(A, n)
    t = np.arange(n) / SR
    sf = rms1(bande(bruit(d), 700, 5200, 0.4)) * Aa * (0.65 + 0.35 * np.clip(z.imag, 0, 1))     # souffle pulsé par les lèvres
    lg = norm(bande(bruit(d), 900, 4800, 0.4) * np.exp(-t / 0.007) * (1 - np.exp(-t / 0.0008)))  # coup de langue
    x = x + 0.028 * ref * sf + 0.24 * ref * langue * lg
    return x / ref


def pupitre(g, notes, d, genre="trompette", n_par=2, att=0.035, rel=0.10, force=1.0, forme=None, etale=0.014, cents=5.0,
            vib=1.0, langue=1.0):
    """Un pupitre : n_par instrumentistes par note, chacun avec son départ (0-etale s), sa justesse et son souffle."""
    out = piste(d)
    k = 0
    for i, nt in enumerate(notes):
        f0 = hz(nt) if isinstance(nt, str) else nt
        ecarts = np.linspace(-1, 1, n_par) if n_par > 1 else np.zeros(1)                       # justesse moyenne exacte
        for j in range(n_par):
            graine(g + 500 + k)
            dt = 0.0 if k == 0 else float(R().uniform(0.0, etale))
            c = cents * (ecarts[j] + R().uniform(-0.25, 0.25))
            at = att * R().uniform(0.85, 1.2)
            fin = float(R().uniform(0.0, 0.10)) * d if d > 0.5 and k else 0.0                  # ils ne s'arrêtent pas ensemble
            y = instrumentiste(g + k, f0 * 2 ** (c / 1200), d - dt - fin, genre, at, rel * R().uniform(0.9, 1.2), force * R().uniform(0.9, 1.08),
                               forme, vib, langue)
            poser(out, y, dt, R().uniform(0.85, 1.1))
            k += 1
    return norm(out)


# ============================================================ LE CHŒUR
VOYELLES = {   # (formant Hz, largeur, gain)
    "ou": ((320, 65, 1.0), (690, 90, 0.26), (2450, 150, 0.035), (3000, 180, 0.028), (3700, 260, 0.010)),
    "o":  ((410, 70, 1.0), (800, 90, 0.55), (2600, 150, 0.085), (3050, 180, 0.075), (3750, 260, 0.025)),
    "a":  ((710, 95, 1.0), (1160, 115, 0.72), (2680, 160, 0.22), (3120, 190, 0.20), (3850, 280, 0.070)),
}


def chanteur(g, f, d, voy=("o", "a"), ouvre=(0.0, 0.5), att=0.10, rel=0.25, forme=None, vib=1.0, souffle=0.05):
    """UN chanteur : harmoniques d'une source glottique, dont l'amplitude est lue à chaque instant sur la courbe des formants
    (qui bougent d'une voyelle à l'autre) ; vibrato, dérive, taille de gorge et bouche propres à lui."""
    graine(g)
    n = N(d)
    m = nctrl(n)
    tc = np.arange(m) * HOP / SR
    femme = f > 240
    taille = R().uniform(0.95, 1.05) * (1.15 if femme else 1.0)
    A = lisse_pas(tc / att) ** 0.9
    if forme is not None:
        A = A * forme(tc)
    A = A * np.sin(0.5 * np.pi * np.clip((d - tc) / rel, 0, 1)) ** 1.5 * np.exp(0.10 * modc(m, 4.0, 0.3))
    taux = R().uniform(4.6, 6.1)
    prof = vib * R().uniform(18.0, 38.0) * (0.35 + 0.65 * lisse_pas((tc - R().uniform(0.05, 0.2)) / 0.3)) * np.exp(0.18 * modc(m, 1.5))
    ph_v = 2 * np.pi * np.cumsum(taux * (1 + 0.07 * modc(m, 1.2))) * HOP / SR + R().random() * 6.283
    cents = (-R().uniform(25, 70) * np.exp(-tc / 0.045) + 5.0 * modc(m, 2.0, 0.2) + 3.0 * modc(m, 30.0, 8.0) + prof * np.sin(ph_v))
    fi = f * 2 ** (cents / 1200)
    a0, a1 = ouvre
    u = lisse_pas((tc - a0 - R().uniform(-0.04, 0.06)) / max(a1 - a0, 0.02)) * R().uniform(0.88, 1.0) + 0.05 * modc(m, 3.0)
    u = np.clip(u, 0, 1)
    V0, V1 = VOYELLES[voy[0]], VOYELLES[voy[1]]
    forms = [((1 - u) * p[0] + u * q[0], (1 - u) * p[1] + u * q[1], np.exp((1 - u) * np.log(p[2]) + u * np.log(q[2])))
             for p, q in zip(V0, V1)]

    def conduit(fk):
        h = 0.004
        for F, B, gn in forms:
            Ft = F * taille
            if femme and F is forms[0][0]:
                Ft = np.maximum(Ft, 1.03 * fi)                                                 # les voix aiguës ouvrent la bouche
            h = h + gn / np.sqrt(1 + ((fk - Ft) / (0.5 * B * taille)) ** 2)
        return h
    z = np.exp(2j * np.pi * np.cumsum(vers_audio(fi, n)) / SR)
    zk = np.ones(n, complex)
    x = np.zeros(n)
    pente = R().uniform(0.95, 1.15)
    for k in range(1, int(5200 / f) + 1):
        zk = zk * z
        a = k ** -pente * conduit(k * fi) * A * np.where(k > 6, np.clip(A, 0, 1) ** 0.4, 1.0)
        th = R().normal(0, 0.5)
        x += vers_audio(a, n) * (zk.imag * np.cos(th) + zk.real * np.sin(th))
    ref = np.sqrt(np.mean(x ** 2)) + 1e-9
    if souffle:
        F1, F2 = np.mean(forms[0][0]) * taille, np.mean(forms[1][0]) * taille
        s = (rms1(bande(bruit(d), F1 * 0.8, F1 * 1.25, 0.12)) + 0.8 * rms1(bande(bruit(d), F2 * 0.85, F2 * 1.2, 0.12))
             + 0.5 * rms1(bande(bruit(d), 2300, 4200, 0.2)))
        x = x + souffle * ref * s * vers_audio(A, n)
    return x / ref


def choeur(g, notes, d, n_par=3, voy=("o", "a"), ouvre=(0.0, 0.5), att=0.10, rel=0.25, forme=None, etale=0.05, cents=9.0,
           vib=1.0, souffle=0.05, poids=None):
    """Le chœur : n_par chanteurs par note, chacun avec son départ, sa justesse, son vibrato, sa gorge."""
    out = piste(d)
    k = 0
    for i, nt in enumerate(notes):
        f0 = hz(nt)
        ecarts = np.linspace(-1, 1, n_par) if n_par > 1 else np.zeros(1)
        for j in range(n_par):
            graine(g + 500 + k)
            dt = 0.0 if k == 0 else float(R().uniform(0, etale))
            c = cents * (ecarts[j] + R().uniform(-0.3, 0.3))
            y = chanteur(g + k, f0 * 2 ** (c / 1200), d - dt, voy, ouvre, att * R().uniform(0.8, 1.3), rel, forme, vib, souffle)
            poser(out, y, dt, R().uniform(0.8, 1.15) * (1.0 if poids is None else poids[i]))
            k += 1
    return norm(out)


def souffle_foule(g, d, prof, voy="a"):
    """Une salle qui retient son souffle : bruit dans les formants d'une voyelle, sans voix."""
    graine(g)
    x = np.zeros(N(d))
    for F, B, gn in VOYELLES[voy]:
        for s in (0.96, 1.12):
            x += gn ** 0.6 * rms1(bande(bruit(d), F * s * 0.86, F * s * 1.16, 0.12))
    return norm(x * np.exp(0.15 * mod_lente(d, 8.0)) * prof)


# ============================================================ LA BALANCE (chaînes fines, plateaux de métal épais)
def maillon(clair=1.0):
    """Un maillon qui en touche un autre : 3 modes à une hauteur au hasard, 5-18 ms."""
    d = 0.07
    f = R().uniform(2050, 4300) * clair
    dc = R().uniform(0.006, 0.017)
    x = modes([f, f * R().uniform(1.38, 1.62), f * R().uniform(1.95, 2.35)], [dc, dc * 0.7, dc * 0.45], [1.0, 0.7, 0.35], d, 0.008)
    poser(x, etincelle(2200, 8000, 0.0003), 0, 0.5)
    poser(x, mat(700, 2600, 0.002, 0.02), 0, 0.22)
    return norm(x)


def chaine(g, d, densite, clair=1.0, vif=1.2):
    """Chaîne qui bouge : maillons au hasard (Poisson, densité par échantillon ou nombre), forces très inégales."""
    graine(g)
    n = N(d)
    lam = np.full(n, float(densite)) if np.ndim(densite) == 0 else np.asarray(densite, float)[:n]
    bank = [maillon(clair) for _ in range(12)]
    out = piste(d)
    tot = lam.sum()
    k = int(R().poisson(tot / SR)) if tot > 0 else 0
    if k:
        for i in R().choice(n, k, p=lam / tot):
            poser(out, bank[int(R().integers(12))], i / SR, min(R().exponential(1.0) ** vif, 2.6) * (lam[i] / lam.max()) ** 0.4)
    fr = norm(bande(bruit(d), 2400, 6000, 0.3)) * lam / (lam.max() + 1e-9)
    return norm(norm(out) + 0.05 * fr)


def tinte(g, n=7, etale=0.07, clair=1.0, d=0.25):
    """Un tintement de chaîne : un premier maillon net (à 0), puis quelques autres qui suivent et faiblissent."""
    graine(g)
    out = piste(d)
    poser(out, maillon(clair), 0, 1.0)
    poser(out, maillon(clair * 0.86), 0.0009, 0.7)
    for i in range(n - 1):
        t = 0.004 + etale * ((i + 1) / n) ** 1.3 * R().uniform(0.8, 1.2)
        poser(out, maillon(clair * R().uniform(0.85, 1.15)), t, R().uniform(0.3, 0.75) * (1 - 0.65 * i / n))
    return norm(out)


PLATEAU = ([412, 628, 907, 1189, 1563, 1987, 2541, 3192, 3983, 4900],
           [0.040, 0.046, 0.042, 0.036, 0.030, 0.024, 0.019, 0.014, 0.010, 0.007],
           [0.60, 0.85, 1.0, 0.95, 0.85, 0.70, 0.52, 0.38, 0.25, 0.15])


def plateau(g, grave=1.0, dec=1.0, d=0.30, rebonds=2, poids=0.5, choc=0.7):
    """Un plateau de métal ÉPAIS qui bute : « clonk » mat (10 modes inharmoniques très amortis + choc), puis il se pose en un ou
    deux petits rebonds. Pas de partiel long : pas une cloche."""
    graine(g)
    out = piste(d)
    fs, decs, amps = PLATEAU
    t, a, dt = 0.0, 1.0, R().uniform(0.040, 0.055)
    for i in range(rebonds + 1):
        L = min(0.25, d - t)
        if L < 0.02:
            break
        poser(out, modes([f * grave * R().uniform(0.98, 1.02) for f in fs], [x * dec * (0.7 if i else 1.0) for x in decs], amps, L), t, a)
        poser(out, etincelle(1100, 7500, 0.0004), t, 0.6 * a)
        poser(out, mat(220 * grave, 1900, 0.007, min(L, 0.05)), t, choc * a)
        if poids and i == 0:
            poser(out, masse(min(L, 0.2), 1.1 * grave ** 0.5, 0.7), t, poids)
        t += dt
        dt *= 0.62
        a *= R().uniform(0.28, 0.42)
    return norm(out)


# ============================================================ PIERRE, CIRE, POUSSIÈRE, TERRE
def glisse_pierre(g, d, prof=None, grave=1.0, accroc=26.0, densite=900.0, sourd=0.5):
    """Pierre qui glisse sur la pierre : grains qui font sonner le bloc (modes courts), frottement, à-coups (stick-slip), et le
    grondement de la masse. Le premier accroc est net (elle se décolle)."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, 0.4, 1.6) if prof is None else np.asarray(prof)[:n]
    acc = np.exp(0.55 * mod_lente(d, accroc * 1.4, accroc * 0.5))
    fs = np.exp(np.linspace(np.log(240), np.log(3200), 18)) * R().uniform(0.95, 1.05, 18) * grave
    ir = modes(fs, 0.0050 * (fs / 600) ** -0.6, R().uniform(0.7, 1.0, 18), 0.05)
    x = convol(impulsions(densite * p * acc / (np.mean(acc) + 1e-9), 1.2), ir)[:n]
    fr = bande(bruit(d), 180 * grave, 2200 * grave, 0.45) * p * acc
    gr = bande(bruit(d), 45, 210 * grave, 0.35) * p
    x = norm(x) + 0.55 * norm(fr) + sourd * norm(gr)
    dec = piste(d)
    poser(dec, socle(min(d, 0.06), 1.15 * grave, 0.5, 10), 0, 1.0)
    poser(dec, mat(300 * grave, 2400, 0.003, min(d, 0.03)), 0, 0.7)
    return norm(norm(x) + 0.55 * norm(dec))


def tac_pierre(g, grave=1.0, poids=0.35, d=0.16):
    """Deux pierres qui se referment : « tac » sec et mat."""
    graine(g)
    out = piste(d)
    poser(out, etincelle(900, 7000, 0.0003), 0, 0.7)
    poser(out, socle(d, 1.35 * grave, 0.62, 14), 0, 1.0)
    poser(out, mat(350 * grave, 2600, 0.004), 0, 0.6)
    poser(out, masse(min(d, 0.12), 1.4 * grave, 0.5), 0, poids)
    return norm(out)


def cire(g, force=1.0, d=0.22, frag=12, etale=0.05, grave=1.0, vif=0.0):
    """Un sceau de cire qui se brise : fracture sèche en 3 temps (4 ms), corps friable et MAT (cassant, aucun tintement : ni
    verre ni glace), fragments qui sautent."""
    graine(g)
    out = piste(d)
    for dt, a in ((0.0, 1.0), (R().uniform(0.0009, 0.0016), 0.75), (R().uniform(0.0025, 0.0042), 0.55)):
        poser(out, etincelle(900 * grave, 7000, 0.00035), dt, a)
        fs = np.array([760, 1130, 1690, 2360, 3180, 4150]) * grave * R().uniform(0.92, 1.08, 6)
        poser(out, modes(fs, [0.0055, 0.0046, 0.0036, 0.0028, 0.002, 0.0015], [0.8, 1.0, 0.9, 0.7, 0.5, 0.3], 0.04), dt, 0.8 * a)
    poser(out, mat(420 * grave, 2600, 0.0042), 0, 0.6 * force)
    if vif:                                                                  # au milieu des cuivres : la cassure passe au-dessus d'eux
        poser(out, etincelle(3200, 8000, 0.0009, 0.012), 0, 1.1 * vif)
        poser(out, etincelle(3200, 8000, 0.0006, 0.008), R().uniform(0.0045, 0.0065), 0.7 * vif)
    for i in range(frag):
        t = 0.007 + min(R().exponential(etale * 0.6), d - 0.03)
        a = R().uniform(0.12, 0.42) * np.exp(-t / (etale * 1.6))
        f = R().uniform(1500, 4200)
        poser(out, etincelle(1500, 6500, 0.0003), t, a)
        poser(out, modes([f, f * 1.47], [0.003, 0.002], [1.0, 0.6], 0.02), t, 0.8 * a)
    return norm(out)


def cachet(g, f, assurance=1.0, d=0.10):
    """Un sceau apposé : le cachet frappe la cire sur le marbre (clic net + « toc » plein à peine accordé sur f), puis la cire
    chaude souffle doucement. assurance : 0,7 -> 1,1 (de plus en plus sûr)."""
    graine(g)
    out = piste(d)
    poser(out, contact(1500), 0, 1.0)
    poser(out, etincelle(1300, 7500, 0.0004), 0, 0.60)
    poser(out, modes([f, 2.13 * f, 3.41 * f, 5.27 * f], [0.020, 0.014, 0.009, 0.005], [1.0, 0.75, 0.5, 0.3], 0.09), 0, 0.75)
    poser(out, mat(300, 2300, 0.0045), 0, 0.75 * assurance)
    poser(out, masse(0.09, 1.7, 0.42), 0, 0.40 * assurance)
    n = N(d)
    t = np.arange(n) / SR
    s = bande(bruit(d), 900, 4200, 0.35) * np.clip((t - 0.006) / 0.018, 0, 1) * np.exp(-np.maximum(t - 0.024, 0) / 0.022)
    poser(out, norm(s), 0, 0.16 * assurance)
    out = out * np.clip((d - t) / 0.01, 0, 1)
    return 0.16 * out / np.sqrt(np.mean(out ** 2))                            # même énergie pour tous : le gain fait la montée


def poussiere(g, d=0.30):
    """Les douilles tombent en poussière de marbre : un petit effritement (à 0), puis le sable qui coule et s'éteint."""
    graine(g)
    n = N(d)
    t = np.arange(n) / SR
    lam = 3800 * np.exp(-t / 0.085) * np.clip((d - t) / 0.05, 0, 1)
    x = bande(impulsions(lam, 1.3), 1300, 7000, 0.3)
    s = bande(bruit(d), 900, 5200, 0.4) * np.exp(-t / 0.075) * np.clip(t / 0.004, 0, 1) * np.exp(0.3 * mod_lente(d, 25, 4))
    out = norm(x) + 0.5 * norm(s)
    for i in range(6):                                                       # les 6 étuis cèdent l'un après l'autre
        poser(out, cire(g + 10 + i, 0.8, 0.10, 4, 0.02, 0.8), 0.0 if i == 0 else 0.012 * i + R().uniform(0, 0.006), 0.75 * 0.8 ** i)
    return norm(out * np.clip((d - t) / 0.03, 0, 1))


def terre(g, d, prof, trem=8.5, medium=0.5):
    """La terre qui tremble : bruit 27-95 Hz secoué irrégulièrement (6-11 Hz) + médium-grave 95-280 Hz (petits haut-parleurs)."""
    graine(g)
    s = np.exp(0.40 * mod_lente(d, trem * 1.3, trem * 0.6))
    x = norm(bande(bruit(d), 27, 95, 0.3) * s) + medium * norm(bande(bruit(d), 95, 280, 0.35) * s)
    return norm(x * np.asarray(prof)[:N(d)])


def colosse(g, d, prof):
    """Le Juge se dresse : un bloc colossal qui glisse, la roche qui craque, la terre dessous."""
    out = 0.9 * glisse_pierre(g, d, prof, grave=0.55, accroc=15.0, densite=650.0, sourd=0.8)
    out += 0.6 * terre(g + 1, d, prof)
    graine(g + 2)
    n_c = int(6 * d) + 2
    for i in range(n_c):
        t = d * (0.05 + 0.85 * i / n_c) + R().uniform(0, 0.05)
        a = np.interp(t / d, np.linspace(0, 1, len(prof)), prof)
        poser(out, wf.craquement(g + 20 + 3 * i, 5, 0.05, grave=R().uniform(0.5, 0.75), d=0.25, masse=0.6), t, 0.5 * a)
    return norm(out[:N(d)])


# ============================================================ LUMIÈRE ET OR
def souffle_accorde(d, f, largeur, glisse=None):
    """Bande de bruit très étroite autour de f : un souffle qui a une hauteur sans être une note jouée."""
    n = N(d)
    m = nctrl(n)
    re, im = modc(m, largeur), modc(m, largeur)
    fi = np.full(n, float(f)) if glisse is None else f * glisse
    ph = 2 * np.pi * np.cumsum(fi) / SR + R().random() * 6.283
    return vers_audio(re, n) * np.cos(ph) - vers_audio(im, n) * np.sin(ph)


def lumiere(g, d, prof, notes=("D5", "A5", "D6", "A6", "D7"), monte=0.0, air=0.55, clair=1.0):
    """La lumière du jugement : souffle clair et tendu (bandes étroites sur ré et la, + air 1,8-7 kHz). monte : l'ensemble glisse
    vers le haut de tant de demi-tons jusqu'à la note juste."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    gl = 2 ** (-monte * (1 - u) ** 1.3 / 12)
    x = np.zeros(n)
    for i, nt in enumerate(notes):
        f = hz(nt)
        x += 0.80 ** i * souffle_accorde(d, f, 12 + 0.028 * f, gl) * (1 if i < 2 else u ** 0.5)
    a = bande(bruit(d), 1800, 7000 * clair, 0.35) * np.exp(0.2 * mod_lente(d, 12, 2))
    return norm((rms1(x) + air * rms1(a)) * np.asarray(prof)[:n])


def eclat(g, d=0.22, dec=0.045):
    """Éclat de lumière : la même matière, d'un coup."""
    n = N(d)
    t = np.arange(n) / SR
    p = (1 - np.exp(-t / 0.0004)) * np.exp(-t / dec) * np.clip((d - t) / 0.03, 0, 1)
    return lumiere(g, d, p, ("D6", "A6", "D7"), air=2.2)


def feuilles_or(g, d, prof, n=60):
    """Feuilles d'or qui montent : petits froissements métalliques très fins, chacun bat de l'aile (14-28 Hz) et s'éloigne ; de plus
    en plus clairs. Aucun tintement."""
    graine(g)
    out = piste(d)
    p = np.asarray(prof)
    for _ in range(n):
        L = R().uniform(0.07, 0.20)
        t = R().uniform(0, max(d - L, 0.01))
        u = t / d
        c = R().uniform(2100, 3600) * (1 + 0.65 * u)
        m = N(L)
        tt = np.arange(m) / SR
        bat = np.abs(np.sin(np.pi * R().uniform(14, 28) * tt + R().random() * 3.14)) ** 2.5
        y = norm(bande(bruit(L), c * 0.75, c * 1.45, 0.2)) * bat * forme_cloche(m, 0.3, 2.0)
        poser(out, y, t, R().uniform(0.3, 1.0) * p[min(int(u * len(p)), len(p) - 1)])
    return norm(out)


def chute(g, d, f_a=2600.0, f_b=260.0, courbe=2.2):
    """Quelque chose d'immense tombe du ciel : souffle dont la bande DESCEND pendant que le niveau monte jusqu'à l'impact."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    x = filtre_mobile(bruit(d), lambda tt: 0.45 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1),
                      lambda tt: 1.6 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), 0.3)
    return norm(rms1(x) * (0.08 + 0.92 * u ** courbe) * np.clip((1 - u) * d / 0.004, 0, 1) * np.clip(u * d / 0.02, 0, 1))


def montee(g, d, f_a=240.0, f_b=2600.0, courbe=1.6, fin=0.03):
    """Le maillet se lève : souffle dont la bande monte, tendu."""
    graine(g)
    n = N(d)
    u = np.linspace(0, 1, n)
    x = filtre_mobile(bruit(d), lambda tt: 0.6 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1),
                      lambda tt: 1.7 * f_a * (f_b / f_a) ** min(max(tt / d, 0), 1), 0.3)
    return norm(rms1(x) * u ** courbe * np.clip((1 - u) * d / fin, 0, 1))


# ============================================================ L'ARME (gestes, mécanique)
def etoffe(g, d, pic=0.45, lourd=1.0):
    """Étoffe lourde (la robe du Juge) : souffle bas-médium qui claque mollement + frottement."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, pic, 2.2)
    plis = 0.45 + 0.55 * np.abs(np.sin(np.pi * np.cumsum(9 * np.exp(0.4 * mod_lente(d, 5.0))) / SR)) ** 1.5
    x = norm(bande(bruit(d), 130, 1500 / lourd, 0.45) * p * plis)
    return norm(x + 0.35 * bs.frottement(d, 700, 600, 3000, g + 1) * p)


LAME = ([1870, 2630, 3480, 4590, 5830], [0.020, 0.018, 0.014, 0.010, 0.007], [0.7, 1.0, 0.85, 0.55, 0.3])


def lame(g, d, pic=0.75):
    """La lame de glaive glisse : métal contre métal, fin (accrocs serrés qui font sonner la lame)."""
    graine(g)
    n = N(d)
    p = forme_cloche(n, pic, 3.0)
    x = convol(impulsions(2600 * p, 1.1), modes(*LAME, 0.08))[:n]
    return norm(norm(x) + 0.5 * norm(bande(bruit(d), 1800, 6000, 0.3) * p))


OR_EPAIS = ([1180, 1764, 2433, 3270, 4390], [0.024, 0.020, 0.015, 0.011, 0.007], [0.8, 1.0, 0.8, 0.5, 0.3])
ARME_C = 0.022                          # dans maillet_arme, le clic principal arrive 22 ms après le début


def maillet_arme(g, poids=0.4):
    """Le maillet s'arme : un cran (petit), le bois tourne, puis le « tok-clic » principal à ARME_C (bois + métal épais)."""
    graine(g)
    d = 0.16
    out = piste(d)
    poser(out, etincelle(2000, 7500, 0.0003), 0, 0.22)
    poser(out, modes([2650, 3790], [0.004, 0.003], [1.0, 0.7], 0.03), 0, 0.20)
    poser(out, norm(bande(bruit(0.02), 700, 3200, 0.3) * np.linspace(0.2, 1, N(0.02))), 0.001, 0.05)
    c = ARME_C
    poser(out, etincelle(1300, 8000, 0.0004), c, 0.85)
    fs, decs, amps = BOIS
    poser(out, modes([f * 1.35 for f in fs], [x * 0.6 for x in decs], amps, 0.08), c, 0.75)
    poser(out, modes(*OR_EPAIS, 0.10), c + 0.0004, 0.55)
    poser(out, mat(350, 2200, 0.004), c, 0.45)
    poser(out, masse(0.10, 1.8, 0.4), c, poids)
    return norm(out)


def meca(g):
    """Au tir : le maillet s'abat dans l'arme et le barillet de marbre indexe (2,5 ms après) : pierre et or épais, lourd, précis."""
    graine(g)
    d = 0.118
    out = piste(d)
    poser(out, etincelle(1100, 8500, 0.0005), 0, 1.0)
    poser(out, modes([f * 1.1 for f in BOIS[0]], [x * 0.5 for x in BOIS[1]], BOIS[2], 0.08), 0, 0.55)
    poser(out, socle(0.1, 1.4, 0.55, 14), 0.0003, 0.80)
    poser(out, modes(*OR_EPAIS, 0.1), 0.0004, 0.50)
    poser(out, mat(240, 1800, 0.006), 0, 0.65)
    poser(out, masse(0.1, 1.35, 0.6), 0, 0.50)
    poser(out, etincelle(2000, 8000, 0.0003), 0.0025, 0.40)
    poser(out, modes([2310, 3180, 4240], [0.008, 0.006, 0.004], [1.0, 0.7, 0.4], 0.04), 0.0027, 0.28)
    return norm(out * np.clip((d - T(d)) / 0.02, 0, 1))


def cale(g, d=0.25):
    """Calée en main : choc plein (paume et cuir), le marbre qui encaisse, la balance frémit à peine."""
    graine(g)
    out = piste(d)
    poser(out, mat(220, 2600, 0.0045, 0.05, 0.0003), 0, 0.95)
    poser(out, mat(90, 700, 0.016, 0.1, 0.0008), 0, 0.75)
    poser(out, socle(0.15, 0.95, 0.7), 0.0004, 0.80)
    poser(out, masse(0.2, 1.1, 0.8), 0, 0.60)
    poser(out, etincelle(1000, 6500, 0.0004), 0, 0.45)
    return norm(out)


def loquet(g, hauteur=1.0):
    """Petit loquet de pierre et d'or."""
    graine(g)
    d = 0.12
    out = piste(d)
    poser(out, tac_pierre(g + 1, 1.5 * hauteur, 0.2, 0.1), 0, 1.0)
    poser(out, modes([f * 1.15 * hauteur for f in OR_EPAIS[0]], [x * 0.6 for x in OR_EPAIS[1]], OR_EPAIS[2], 0.08), 0.0003, 0.55)
    return norm(out)


def clac(g):
    """Le barillet se referme : CLAC lourd : marbre contre marbre, bagues d'or, verrou 4 ms après."""
    graine(g)
    d = 0.35
    out = piste(d)
    poser(out, etincelle(900, 8500, 0.0007), 0, 1.0)
    poser(out, socle(0.3, 0.85, 1.05), 0.0003, 1.0)
    poser(out, modes(*OR_EPAIS, 0.15), 0.0006, 0.45)
    poser(out, mat(200, 1900, 0.008), 0, 0.70)
    poser(out, masse(0.3, 0.95, 1.0), 0, 0.75)
    poser(out, etincelle(1800, 8000, 0.0004), 0.004, 0.60)
    poser(out, modes([2050, 2960, 4080], [0.010, 0.007, 0.005], [1.0, 0.75, 0.45], 0.06), 0.0042, 0.45)
    return norm(out)


def accord(g, d, ampleur=1.0, att=0.028, rel=0.45, tenue=0.8, chute_=0.45, aigu=True, force=1.0):
    """LA SENTENCE en ré majeur : trombones (ré la ré), cors (ré fa# la), trompettes (la ré, puis fa# et la qui s'ouvrent).
    Rend (cuivres graves, trompettes) séparément, pour les équilibrer."""
    def forme(tc):
        return (0.80 + 0.20 * lisse_pas(tc / 0.30)) * np.exp(-np.maximum(tc - tenue, 0) / chute_)
    bas = piste(d)
    poser(bas, pupitre(g, ("D2", "D3", "A3"), d, "trombone", 2, att, rel, force, forme, 0.010, 5.0), 0, 1.0)
    poser(bas, pupitre(g + 40, ("D4", "F#4", "A4"), d, "cor", 2, att * 1.25, rel, force, forme, 0.014, 6.0), 0, 0.80)
    haut = piste(d)
    poser(haut, pupitre(g + 80, ("A4", "D5"), d, "trompette", 2, att, rel, force, forme, 0.010, 5.0), 0, 1.0)
    if aigu:
        poser(haut, pupitre(g + 120, ("F#5",), d - 0.16, "trompette", 2, 0.05, rel, 0.9 * force, forme, 0.014, 5.0), 0.16, 0.62)
    return norm(bas), norm(haut)


# ============================================================ LES SONS
# ---------------- TIR : la couche (sous la détonation) et la mécanique
TIR = {"coup": 0.000, "sceau": 0.030, "arme": 0.120}


def tir_couche():
    d = 0.95
    out = Mix(d, 0.30)
    out(maillet_colossal(1001, 0.6, eclat=1.15, poids=0.8), TIR["coup"], 1.0)                 # maillet colossal et sec
    out(eclat(1010, 0.20, 0.040), TIR["coup"], 0.30, 0.25)                                    # éclat de lumière
    pointe = pupitre(1020, ("D4", "A4", "D5"), 0.17, "trompette", 2, 0.009, 0.09, 1.05,
                     lambda tc: np.exp(-np.maximum(tc - 0.03, 0) / 0.05), 0.003, 6.0, 0.0, 0.8)
    out(pointe, TIR["coup"], 0.36, 0.50)                                                        # pointe de cuivre
    out(cire(1040, 1.0, 0.20, 10, 0.05), TIR["sceau"], 0.62, 0.35)                            # le sceau de cire craque
    return out


def tir_meca():
    d = 0.20
    out = Mix(d, 0.25)
    out(meca(1101), TIR["coup"], 1.0)
    out(maillet_arme(1110), TIR["arme"] - ARME_C, 0.62)
    return out


VIDE = {"coup": 0.000, "chaine": 0.080}


def vide():
    d = 0.35
    out = Mix(d, 0.22)
    c = maillet(1201, 1.12, 0.2, poids=0.16, pierre=0.35, eclat=0.8, dec=0.9)
    out(norm(bande(c, 0, 3600, 0.45)), VIDE["coup"], 1.0)                                      # bois sec, étouffé
    out(tinte(1210, 6, 0.09), VIDE["chaine"], 0.30)                                            # petite chaîne
    return out


# ---------------- SORTIE
SORTIE_T = {"monte": (0.00, 0.28), "plateaux": (0.30, 0.36), "cale": 0.40, "arme": 0.50, "oeil": (0.54, 0.70), "trompette": 0.62}


def sortie():
    d = 0.85
    out = Mix(d, 0.30)
    S = SORTIE_T
    a, b = S["monte"]
    out(etoffe(1301, b - a + 0.03, 0.42), a, 0.27)
    out(souffle_cale(b - a + 0.03, 260, 950, 480, 0.62, g=1303), a, 0.19)
    out(lame(1305, b - a, 0.72), a, 0.21)
    for i, t in enumerate(S["plateaux"]):                                                      # les plateaux tombent
        out(plateau(1310 + 5 * i, 1.0 + 0.13 * i, 0.9, 0.22, 1, 0.35), t, 0.52 + 0.06 * i)
        out(tinte(1312 + 5 * i, 7, 0.06), t, 0.26)
    out(cale(1330), S["cale"], 1.0)
    out(maillet_arme(1335), S["arme"] - ARME_C, 0.72)
    a, b = S["oeil"]
    L = b - a
    out(glisse_pierre(1340, L, profil(L, lambda u: np.clip(u / 0.03, 0, 1) * (1 - 0.75 * u)), 1.1, 30.0), a, 0.50)
    L2 = d - a
    out(lumiere(1342, L2, profil(L2, lambda u: lisse_pas(u * L2 / 0.14) * np.exp(-np.maximum(u * L2 - 0.15, 0) / 0.07)
                                 * np.clip((1 - u) / 0.15, 0, 1)), monte=5.0), a, 0.22, 0.5)
    ta = pupitre(1350, ("A4", "D5"), 0.16, "trompette", 2, 0.012, 0.10, 0.75, None, 0.004, 6.0, 0.0, 0.9)
    out(ta, S["trompette"] + decalage(ta, (380, 2500), 0.012, 0.015) - 0.004, 0.26, 1.1, 0.5)          # trompette lointaine
    return out


# ---------------- RECHARGE
RECH = {"loquet": 0.10, "poussiere": (0.36, 0.65), "sceaux": (0.80, 0.90, 1.00, 1.10, 1.20, 1.30), "ferme": 1.36,
        "aplomb": (1.50, 1.72), "arme": 1.80, "pret": 1.88}
NOTES_SCEAUX = ("D4", "E4", "F4", "G4", "A4", "B4")                                            # ré dorien


def recharge():
    d = 2.00
    out = Mix(d, 0.22)
    Q = RECH
    out(etoffe(1401, 0.16, 0.4), 0.0, 0.10)
    out(loquet(1403), Q["loquet"], 0.62)
    out(glisse_pierre(1405, 0.13, profil(0.13, lambda u: (1 - u) ** 0.7), 1.25, 34.0), Q["loquet"] + 0.012, 0.20)   # il bascule
    out(tac_pierre(1406, 1.3), 0.245, 0.20)                                                    # ... et bute
    a, b = Q["poussiere"]
    out(poussiere(1410, b - a), a, 0.50)
    for i, (t, nt) in enumerate(zip(Q["sceaux"], NOTES_SCEAUX)):
        out(cachet(1430 + i, hz(nt), 0.70 + 0.08 * i), t, 0.50 + 0.045 * i)
    out(clac(1450), Q["ferme"], 1.0)
    a, b = Q["aplomb"]
    L = b - a + 0.04
    out(chaine(1455, L, 95 * profil(L, lambda u: np.exp(-u / 0.5))), a, 0.26)
    out(tinte(1456, 7, 0.06), a, 0.26)
    out(plateau(1457, 1.25, 0.6, 0.12, 0, 0.0), b - 0.02, 0.13)
    out(maillet_arme(1460), Q["arme"] - ARME_C, 0.58)
    L = d - Q["pret"]
    p = lumiere(1465, L, profil(L, lambda u: np.clip(u / 0.10, 0, 1) * np.exp(-np.maximum(u - 0.10, 0) / 0.40)
                                * np.clip((1 - u) / 0.25, 0, 1)), ("D5", "A5", "D6", "A6"))
    out(p, Q["pret"], 0.34, 0.5)
    return out


# ---------------- INSPECTION
INSP = {"leve": (0.00, 0.45), "tinte": (0.55, 0.74, 0.98, 1.28), "oeil": (1.40, 1.70), "tourne": (2.05, 2.40),
        "lame": (2.50, 2.90), "coups": (3.20, 3.38), "ferme": (3.60, 3.80), "cale": 3.95}


def inspect():
    d = 4.20
    out = Mix(d, 0.38)
    I = INSP
    a, b = I["leve"]
    out(etoffe(1501, b - a, 0.40), a, 0.34)
    out(chaine(1503, b - a, 60 * profil(b - a, lambda u: forme_cloche(len(u), 0.5, 2.0))), a, 0.22)
    for i, t in enumerate(I["tinte"]):                                                         # la balance oscille
        out(tinte(1510 + 4 * i, 8 - i, 0.09), t, 0.56 * 0.86 ** i)
        out(plateau(1512 + 4 * i, 1.15 + 0.05 * (i % 2), 0.7, 0.16, 0, 0.0, 0.4), t + 0.004, 0.22 * 0.80 ** i)
    a, b = I["oeil"]
    out(glisse_pierre(1530, b - a, profil(b - a, lambda u: np.clip(u / 0.03, 0, 1) * (1 - u) ** 0.6), 0.85, 22.0), a, 0.48)
    L = 0.95                                                                                   # accord de chœur doux qui s'ouvre
    out(choeur(1540, ("D3", "A3", "D4", "E4", "A4"), L, 2, ("ou", "a"), (0.02, 0.45), 0.20, 0.45, None, 0.06), a + 0.02, 0.33, 0.6)
    out(lumiere(1560, L, profil(L, lambda u: lisse_pas(u / 0.35) * (1 - u) ** 0.9), monte=2.0), a, 0.13, 0.6)
    a, b = I["tourne"]
    out(souffle_cale(b - a, 260, 1000, 520, 0.5, g=1570), a, 0.34)
    out(etoffe(1572, b - a, 0.5), a, 0.24)
    out(chaine(1574, b - a, 45 * profil(b - a, lambda u: forme_cloche(len(u), 0.6, 2.0))), a, 0.16)
    a, b = I["lame"]                                                                           # la lumière court le long de la lame
    L = b - a + 0.12
    m = b - a
    out(lumiere(1580, L, profil(L, lambda u: np.clip(u * L / m, 0, 1) ** 1.4 * np.clip((1 - u) * L / 0.12, 0, 1) ** 1.2),
                monte=12.0, air=0.8), a, 0.30, 0.5)
    out(lame(1582, m, 0.8), a, 0.10)
    out(pupitre(1584, ("D4", "A4", "D5"), 0.62, "trompette", 2, 0.12, 0.30, 0.55, None, 0.03, 5.0, 0.6, 0.15), a, 0.20, 0.8, 0.7)
    for i, t in enumerate(I["coups"]):                                                         # deux petits coups de maillet
        out(maillet(1590 + 5 * i, 1.0 - 0.05 * i, 0.35), t, 0.92 + 0.08 * i, 0.60)
    a, b = I["ferme"]
    out(glisse_pierre(1610, b - a, profil(b - a, lambda u: np.clip(u / 0.05, 0, 1) * (0.5 + 0.5 * u) * np.clip((0.90 - u) / 0.06, 0, 1)),
                      0.95, 24.0), a, 0.42)
    out(tac_pierre(1612, 1.0), b, 0.50)
    out(cale(1620), I["cale"], 0.90)
    out(tinte(1622, 5, 0.07), I["cale"] + 0.004, 0.16)
    return out


# ---------------- ATTENTE « la balance »
BAL = {"penche": 0.30, "bute": 0.85, "repart": 1.30, "aplomb": 1.75}


def attente_balance():
    d = 2.20
    out = Mix(d, 0.32)
    B = BAL
    out(etoffe(1701, 0.40, 0.5), 0.08, 0.26)
    out(tinte(1703, 9, 0.12), B["penche"], 0.60)
    L = B["bute"] - B["penche"]
    out(chaine(1705, L, 55 * profil(L, lambda u: 0.35 + 0.65 * u)), B["penche"], 0.32)         # elle penche
    out(plateau(1710, 0.82, 1.1, 0.32, 2, 0.55), B["bute"], 1.0)                               # le plateau bute
    out(tinte(1712, 8, 0.09), B["bute"] + 0.003, 0.34)
    out(tinte(1715, 9, 0.12, 0.92), B["repart"], 0.60)                                         # elle repart
    L = B["aplomb"] - B["repart"]
    out(chaine(1717, L, 50 * profil(L, lambda u: 1 - 0.6 * u)), B["repart"], 0.30)
    out(etoffe(1719, 0.35, 0.5), B["repart"] - 0.04, 0.20)
    out(plateau(1720, 1.05, 0.8, 0.22, 1, 0.3), B["aplomb"], 0.58)                             # aplomb
    out(tinte(1722, 6, 0.10), B["aplomb"] + 0.003, 0.30)
    return out


# ---------------- ATTENTE « l'œil »
OEIL = {"ouvre": 0.25, "regards": (0.60, 1.05, 1.50), "choeur": (1.50, 1.95), "ferme": 2.05}


def attente_oeil():
    d = 2.40
    out = Mix(d, 0.42)
    O = OEIL
    out(glisse_pierre(1801, 0.26, profil(0.26, lambda u: np.clip(u / 0.03, 0, 1) * (1 - u) ** 0.7), 0.85, 20.0), O["ouvre"], 0.72)
    out(lumiere(1803, 0.42, profil(0.42, lambda u: lisse_pas(u / 0.4) * (1 - u)), monte=3.0), O["ouvre"], 0.14, 0.6)
    for i, t in enumerate(O["regards"]):
        out(glisse_pierre(1810 + 4 * i, 0.10, profil(0.10, lambda u: np.clip(u / 0.03, 0, 1) * (1 - u) ** 0.8), (1.0, 1.12, 0.9)[i], 38.0),
            t, (0.70, 0.66, 0.74)[i], 0.12)
    a, b = O["choeur"]                                                                         # inquiétant et beau : ré la mi fa
    L = b - a + 0.10
    m = b - a
    c = choeur(1830, ("D3", "A3", "E4", "F4", "A4"), L, 2, ("ou", "o"), (0.05, 0.40), 0.12, 0.24,
               lambda tc: 0.55 + 0.45 * np.sin(0.5 * np.pi * np.clip(tc / (0.5 * m), 0, 1)), 0.05, 9.0, 1.0, 0.16)
    out(c, a, 0.40, 0.35)
    out(tac_pierre(1850, 0.9, 0.5), O["ferme"], 0.95)
    return out


# ---------------- SÉRIE DE KILLS : un procès
KILL = {1: {"d": 0.80}, 2: {"d": 0.90, "coup2": 0.140, "tinte": 0.200},
        3: {"d": 1.20, "plateau": 0.160, "notes": (0.260, 0.480)},
        4: {"d": 1.50, "sceaux": (0.100, 0.230, 0.345, 0.450, 0.540, 0.620), "notes": (0.120, 0.360, 0.620), "choeur": 0.08},
        5: {"d": 2.40, "accord": 0.120, "sommet": 0.550}}


def place_aux_sceaux(d, instants, creux=0.62, dec=0.035):
    """La musique s'efface un instant (3 ms avant, puis revient en 35 ms) à chaque sceau qui se brise : on les compte."""
    t = np.arange(N(d)) / SR
    g = np.ones(N(d))
    for ts in instants:
        g *= 1 - creux * np.where(t < ts, np.clip((t - ts + 0.003) / 0.003, 0, 1), np.exp(-(t - ts) / dec))
    return g


def tenu(chute_, tenue=0.2):
    return lambda tc: np.exp(-np.maximum(tc - tenue, 0) / chute_)


def kill1():
    """Silence dans la salle : UN coup de maillet, la salle répond, puis elle retient son souffle."""
    out = Mix(KILL[1]["d"], 0.34)
    out(maillet(2101, 0.86, 0.5, poids=0.28, pierre=0.95, eclat=1.0, dec=1.7), 0, 1.0)
    out(maillet(2102, 0.58, 0.5, poids=0.45, pierre=1.0, eclat=0.3, dec=1.9), 0.0005, 0.50)
    L = 0.42
    out(souffle_foule(2110, L, profil(L, lambda u: forme_cloche(len(u), 0.45, 2.5))), 0.12, 0.035, 0.3)
    return out


def kill2():
    """L'accusation : deux coups, la balance tinte."""
    K = KILL[2]
    out = Mix(K["d"], 0.32)
    out(maillet(2201, 0.92, 0.5, poids=0.28, pierre=0.95, dec=1.5), 0, 0.95)
    out(maillet(2203, 0.78, 0.5, poids=0.32, pierre=1.0, dec=1.7), K["coup2"], 1.0)
    out(maillet(2204, 0.54, 0.5, poids=0.5, pierre=1.0, eclat=0.3, dec=1.7), K["coup2"] + 0.0005, 0.42)
    out(tinte(2210, 10, 0.16, 1.0, 0.35), K["tinte"], 0.42, 0.45)
    out(plateau(2215, 1.05, 1.0, 0.25, 1, 0.0), K["tinte"] + 0.002, 0.34, 0.4)
    L = K["d"] - K["tinte"] - 0.08
    out(chaine(2217, L, 70 * profil(L, lambda u: np.exp(-u / 0.35))), K["tinte"] + 0.06, 0.24, 0.4)
    return out


def kill3():
    """La balance penche : maillet, plateau qui tombe, premières trompettes (ré-la, puis mi-si : une question)."""
    K = KILL[3]
    out = Mix(K["d"], 0.36)
    out(maillet(2301, 0.82, 0.5, poids=0.34, pierre=1.0, dec=1.7), 0, 1.0)
    out(maillet(2302, 0.52, 0.5, poids=0.55, pierre=1.0, eclat=0.3, dec=1.8), 0.0005, 0.48)
    out(plateau(2310, 0.68, 1.35, 0.40, 2, 0.8, 0.9), K["plateau"], 0.92, 0.32)
    out(tinte(2312, 9, 0.10), K["plateau"] + 0.003, 0.30, 0.4)
    t1, t2 = K["notes"]
    p1 = pupitre(2320, ("D4", "A4"), t2 - t1 + 0.05, "trompette", 2, 0.028, 0.09, 0.95, None, 0.010, 5.0)
    p2 = pupitre(2330, ("E4", "B4"), K["d"] - t2, "trompette", 3, 0.030, 0.34, 1.0, tenu(0.30, 0.24), 0.012, 6.0)
    out(p1, t1, 0.38, 0.60)
    out(p2, t2, 0.44, 0.60)
    out(pupitre(2340, ("E3", "B3"), K["d"] - t2, "cor", 2, 0.045, 0.36, 0.9, tenu(0.35, 0.22)), t2, 0.19, 0.60)
    return out


def dense(x, k):
    """Un coup plus plein pour la même crête (saturation douce de l'élément seul, pas du mélange)."""
    return norm(np.tanh(k * x / (np.max(np.abs(x)) + 1e-12)))


def kill4():
    """Les sceaux se brisent : six craquements qui accélèrent ET se comptent, trompettes (ré, fa, sol : trois marches), chœur qui enfle."""
    K = KILL[4]
    d = K["d"]
    out = Mix(d, 0.34)
    out(dense(1.45 * maillet(2401, 0.78, 0.5, poids=0.38, pierre=1.0, dec=1.8) + 0.75 * maillet(2402, 0.50, 0.5, poids=0.60, pierre=1.0, eclat=0.3, dec=1.9), 2.2), 0, 1.70)
    for i, t in enumerate(K["sceaux"]):
        out(dense(cire(2410 + 3 * i, 1.0, 0.09, 4, 0.02, 1.0 - 0.03 * i, 1.0), 2.5), t, (1.20, 1.25, 1.30, 1.35, 1.70, 1.50)[i], 0.10)     # peu de fragments : un sceau = UN coup
        out(tac_pierre(2430 + 3 * i, 0.85, 0.6), t, 0.34 + 0.03 * i, 0.12)
    t1, t2, t3 = K["notes"]
    place = place_aux_sceaux(d, K["sceaux"], 0.88, 0.026)

    def musique(src, t, gain, envoi):
        out(src * place[N(t):N(t) + len(src)], t, gain, envoi)
    musique(pupitre(2450, ("D4", "A4"), t2 - t1 + 0.05, "trompette", 2, 0.028, 0.09, 0.66, None, 0.010), t1, 0.36, 0.15)
    musique(pupitre(2460, ("F4", "C5"), t3 - t2 + 0.05, "trompette", 2, 0.028, 0.09, 0.68, None, 0.010), t2, 0.36, 0.15)
    musique(pupitre(2470, ("G4", "B4", "D5"), d - t3, "trompette", 2, 0.030, 0.42, 1.08, tenu(0.34, 0.26), 0.010), t3, 0.98, 0.50)
    musique(pupitre(2480, ("G2", "D3", "G3"), d - t3, "trombone", 2, 0.035, 0.42, 1.0, tenu(0.34, 0.26)), t3, 0.70, 0.50)
    a = K["choeur"]
    L = d - a
    musique(choeur(2500, ("D3", "A3", "D4", "G4"), L, 3, ("ou", "a"), (0.55, 0.85), 0.06, 0.45,
                   lambda tc: (0.55 + 0.45 * lisse_pas(tc / 0.62)) * np.exp(-np.maximum(tc - 0.72, 0) / 0.32), 0.05), a, 0.95, 0.35)
    musique(pupitre(2540, ("D2", "D3", "A3"), t3 - a + 0.06, "trombone", 2, 0.040, 0.12, 0.62, lambda tc: 0.7 + 0.3 * lisse_pas(tc / 0.5)), a, 0.62, 0.30)  # le poids, sous les sceaux
    out(terre(2520, 0.75, profil(0.75, lambda u: u ** 1.3 * np.clip((1 - u) / 0.1, 0, 1))), 0.05, 0.22, 0.2)
    return out


def kill5():
    """LA SENTENCE, en trois temps : LE coup, un presque vide (poussière, salle), puis l'accord de ré majeur s'ouvre jusqu'à son sommet
    (0,55 : la terre répond, second appui plus grave et plus large) et retombe dans la salle."""
    K = KILL[5]
    d, a, h = K["d"], K["accord"], K["sommet"]
    out = Mix(d, 0.42)
    c = 1.0 * maillet_colossal(2601, 0.30)                                                      # LE coup : dense pendant 50 ms, puis plus rien
    c += 0.75 * masse(0.30, 0.95, 1.5) + 0.55 * maillet(2606, 0.55, 0.30, poids=0.3, pierre=1.0, eclat=0.0, dec=2.6)
    tc = np.arange(len(c)) / SR
    c = np.tanh(3.0 * c / np.max(np.abs(c))) * np.exp(-np.maximum(tc - 0.052, 0) / 0.007)       # la densité est dans le coup lui-même
    out(norm(c), 0, 2.65, 0.10)
    out(eclat(2760, 0.12, 0.018), 0, 0.30, 0.2)
    out(poussiere(2762, 0.30) , 0.020, 0.10, 0.5)                                               # la poussière

    def ouvre(tc, t0=0.0, bas=0.80):                                                                      # le souffle s'ouvre jusqu'au sommet, puis retombe
        t = tc + t0
        q = np.maximum(t - (h - a) - 0.06, 0)
        return (bas + (1 - bas) * np.clip(t / (h - a), 0, 1)) * (0.52 * np.exp(-q / 0.22) + 0.48 * np.exp(-q / 1.00))  # quitte vite le sommet, puis s'attarde
    L = d - a
    out(pupitre(2620, ("D2", "D3", "A3"), L, "trombone", 2, 0.036, 0.8, 1.05, ouvre, 0.010, 5.0), a, 0.80)
    out(pupitre(2660, ("D4", "F#4", "A4"), L, "cor", 2, 0.038, 0.8, 1.05, ouvre, 0.012, 6.0), a, 1.10)
    out(pupitre(2700, ("A4", "D5"), L, "trompette", 2, 0.038, 0.8, 1.15, lambda tc: ouvre(tc, 0, 0.62), 0.010, 5.0), a, 1.60)      # sombres, puis claires
    out(pupitre(2720, ("F#5", "A5"), L - 0.20, "trompette", 2, 0.070, 0.8, 0.95, lambda tc: ouvre(tc, 0.20), 0.016, 5.0), a + 0.20, 0.62)  # l'accord s'élargit
    out(choeur(2800, ("D2", "A2", "D3", "A3", "D4", "F#4", "A4", "D5"), L, 2, ("o", "a"), (0.0, 0.25), 0.060, 0.9,
               ouvre, 0.05, poids=(0.7, 0.8, 1, 1, 1, 0.9, 1, 1)), a, 1.15, 0.45)
    out(masse(0.6, 0.55, 3.2), h, 0.62, 0.40)                                                   # second appui : plus grave, plus large, sans claquer
    out(maillet(2830, 0.42, 0.6, poids=0.8, pierre=1.0, eclat=0.12, dec=2.4), h, 0.55, 0.5)
    out(terre(2750, 1.55, profil(1.55, lambda u: np.clip(u / 0.02, 0, 1) * np.exp(-u / 0.40) * np.clip((1 - u) / 0.1, 0, 1))), h, 0.68, 0.2)
    L = d - h
    out(lumiere(2765, L, profil(L, lambda u: lisse_pas(u / 0.10) * np.exp(-u / 0.45) * np.clip((1 - u) / 0.2, 0, 1)), air=0.8), h, 0.18)
    out(feuilles_or(2770, 1.6, profil(1.6, lambda u: lisse_pas(u / 0.15) * (1 - u) ** 0.8), 70), h, 0.10)
    return out


# ---------------- FINISHER « THE WEIGHING »
FIN = {"coup": 0.00, "sort": (0.15, 0.60), "penche": (0.75, 1.00), "tombe": 1.25, "oeil": (1.30, 1.55), "chute": (1.55, 1.75),
       "sentence": 1.75}


def finisher():
    d = 3.00
    out = Mix(d, 0.50)
    F = FIN
    out(maillet(3001, 0.88, 0.4, poids=0.35, pierre=0.95), F["coup"], 1.35, 0.40)                 # coup sec
    out(eclat(3003, 0.5, 0.13), F["coup"], 0.34, 0.6)                                          # souffle de lumière
    a, b = F["sort"]                                                                            # la balance sort du sol
    L = b - a
    pr = profil(L, lambda u: np.clip(u / 0.04, 0, 1) * (0.55 + 0.45 * u) * np.clip((1 - u) / 0.08, 0, 1))
    out(glisse_pierre(3010, L, pr, 0.62, 17.0, 700.0, 0.8), a, 0.62)
    out(terre(3012, L, pr), a, 0.30, 0.3)
    out(chaine(3014, L, 85 * pr), a, 0.24)
    out(tac_pierre(3016, 0.6, 0.8, 0.25), b, 0.42)
    L = F["sentence"] - a                                                                      # nappe : ré grave qui enfle
    out(choeur(3020, ("D3", "A3", "D4"), L, 3, ("ou", "o"), (0.2, L), 0.25, 0.10,
               lambda tc: 0.25 + 0.75 * lisse_pas(tc / L) ** 1.2), a, 0.24, 0.5)
    for i, t in enumerate(F["penche"]):                                                        # elle hésite
        out(plateau(3040 + 6 * i, 0.72 - 0.05 * i, 1.0, 0.25, 0, 0.3, 0.6), t, 0.62)
        out(tinte(3042 + 6 * i, 10, 0.14, 0.85, 0.3), t + 0.002, 0.50)
        out(chaine(3044 + 6 * i, 0.22, 60 * profil(0.22, lambda u: np.exp(-u / 0.4))), t + 0.03, 0.22)
    out(plateau(3060, 0.50, 1.6, 0.50, 2, 1.0, 1.0), F["tombe"], 1.90, 0.36)                    # LE PLATEAU TOMBE
    out(masse(0.4, 0.75, 1.6), F["tombe"], 1.00, 0.3)
    out(tinte(3062, 12, 0.14, 0.85, 0.3), F["tombe"] + 0.004, 0.55)
    a, b = F["oeil"]                                                                            # l'œil s'ouvre
    L = b - a
    out(glisse_pierre(3070, L, profil(L, lambda u: np.clip(u / 0.04, 0, 1) * (1 - 0.6 * u)), 0.75, 20.0), a, 0.38)
    out(lumiere(3072, L + 0.18, profil(L + 0.18, lambda u: u ** 1.2 * np.clip((1 - u) / 0.05, 0, 1)), monte=7.0), a, 0.28, 0.4)
    a, b = F["chute"]
    out(chute(3080, b - a), a, 0.55, 0.3)                                                      # le maillet tombe du ciel
    sentence(out, 3100, F["sentence"], d, 1.08)
    return out


def sentence(out, g, t, d, ampleur=1.0, grand=False):
    """La sentence des finishers : maillet colossal + ré majeur (cuivres, chœur) + feuilles d'or qui montent."""
    L = d - t
    out(maillet_colossal(g, 0.9, poids=1.2 + 0.4 * grand), t, 2.90 * ampleur, 0.36)
    ch = 0.22 if grand else 0.28
    bas, haut = accord(g + 20, L, rel=0.55 * L, tenue=0.33 * L, chute_=ch * L)
    duck = np.interp(np.arange(N(L)) / SR, [0, 0.03, 0.10], [0.70, 0.75, 1.0])
    out(bas * duck, t, 0.48 * ampleur)
    out(haut * duck, t, 0.54 * ampleur)
    out(choeur(g + 200, ("D2", "A2", "D3", "A3", "D4", "F#4", "A4", "D5") if grand else ("D3", "A3", "D4", "F#4", "A4", "D5"), L, 2,
               ("o", "a"), (0.0, 0.35), 0.05, 0.55 * L,
               lambda tc: (0.88 + 0.12 * lisse_pas(tc / 0.40)) * np.exp(-np.maximum(tc - 0.38 * L, 0) / ((ch + 0.04) * L)), 0.04) * duck,
        t, 0.52 * ampleur, 0.55)
    Lt = min(1.4, L)
    out(terre(g + 260, Lt, profil(Lt, lambda u: np.clip(u / 0.02, 0, 1) * np.exp(-u / 0.30) * np.clip((1 - u) / 0.1, 0, 1))), t,
        (0.95 if grand else 0.60) * ampleur, 0.2)
    out(eclat(g + 270, 0.5, 0.12), t, 0.30 * ampleur, 0.4)
    out(feuilles_or(g + 280, L - 0.08, profil(L - 0.08, lambda u: lisse_pas(u / 0.15) * (1 - u) ** 0.6), 90), t + 0.06, 0.13 * ampleur)
    out(lumiere(g + 290, L - 0.05, profil(L - 0.05, lambda u: lisse_pas(u / 0.2) * (1 - u) ** 1.1), ("D5", "A5", "D6", "F#6", "A6"),
                monte=0.0, air=0.8), t + 0.05, 0.17 * ampleur)


# ---------------- FINISHER SPÉCIAL « DAY OF RECKONING »
FIN_S = {"ciel": 0.00, "juge": (0.30, 1.10), "sceaux": (0.60, 0.80, 1.00, 1.18, 1.34, 1.48), "leve": (1.60, 2.05),
         "silence": (2.10, 2.25), "sentence": 2.25, "oeil": (3.50, 3.80)}


def finisher_special():
    d = 4.20
    out = Mix(d, 0.50)
    F = FIN_S
    out(terre(3301, 1.25, profil(1.25, lambda u: np.clip(u / 0.012, 0, 1) * np.exp(-u / 0.55) * np.clip((1 - u) / 0.15, 0, 1))),
        F["ciel"], 0.60, 0.4)                                                                   # grondement
    out(masse(0.5, 0.62, 2.2), F["ciel"], 1.00, 0.5)
    out(eclat(3303, 0.7, 0.20), F["ciel"], 0.26, 0.6)                                          # souffle : le ciel s'ouvre
    a, b = F["juge"]                                                                            # le Juge se dresse
    L = b - a
    pr = profil(L, lambda u: np.clip(u / 0.03, 0, 1) * (0.55 + 0.45 * u) * np.clip((1 - u) / 0.12, 0, 1))
    out(colosse(3310, L, pr), a, 0.62)
    out(tac_pierre(3350, 0.5, 1.0, 0.3), b, 0.45)
    L = F["leve"][1] + 0.05 - a                                                                 # chœur grave
    out(choeur(3360, ("D2", "A2", "D3", "A3"), L, 3, ("ou", "a"), (0.3, L), 0.30, 0.04,
               lambda tc: 0.35 + 0.65 * lisse_pas(tc / L) ** 1.1), a, 0.55, 0.5)
    notes = ("D4", "E4", "F4", "G4", "A4", "B4")
    for i, t in enumerate(F["sceaux"]):                                                        # six sceaux, une trompette chacun
        out(cire(3400 + 3 * i, 1.0, 0.2, 12, 0.05, 0.9, 1.0), t, 0.78 + 0.05 * i, 0.4)
        out(tac_pierre(3420 + 3 * i, 0.7, 0.7), t, 0.26, 0.4)
        suiv = F["sceaux"][i + 1] if i < 5 else F["leve"][1]
        out(pupitre(3440 + 10 * i, (notes[i],), suiv - t + 0.10, "trompette", 2, 0.022, 0.12, 0.95 + 0.03 * i, tenu(0.5, 0.15), 0.006)
            * place_aux_sceaux(suiv - t + 0.10, (0.0, suiv - t) if i < 5 else (0.0,), 0.55), t, 0.36 + 0.04 * i, 0.6)
    a, b = F["leve"]                                                                            # il lève le maillet
    L = b - a + 0.05
    out(montee(3500, L, 200.0, 2400.0, 1.5), a, 0.46, 0.2)
    out(lumiere(3502, L, profil(L, lambda u: u ** 1.5), monte=9.0), a, 0.30, 0.2)
    out(pupitre(3510, ("A3", "E4", "A4"), L, "trompette", 2, 0.18, 0.02, 1.0, lambda tc: 0.3 + 0.7 * (tc / L) ** 1.5, 0.02), a, 0.34, 0.2)
    # le vrai silence : tout ce qui précède (salle comprise) est coupé (voir COUPES)
    av = 0.60                                                                                   # l'avant recule : la sentence écrase tout
    out.coupe = (F["silence"][0], F["silence"][1], av * out.x, av * out.s)
    out.x[:], out.s[:] = 0, 0
    sentence(out, 3600, F["sentence"], d, 1.15, True)
    a, b = F["oeil"]
    out(glisse_pierre(3980, b - a, profil(b - a, lambda u: np.clip(u / 0.05, 0, 1) * (0.5 + 0.5 * u) * np.clip((1 - u) / 0.06, 0, 1)),
                      0.7, 19.0), a, 0.36, 0.3)
    out(tac_pierre(3983, 0.85, 0.4, 0.12), a, 0.26, 0.3)                                       # la paupière se décolle
    out(tac_pierre(3985, 0.7, 0.7, 0.25), b, 0.32, 0.6)
    return out


# ============================================================ NIVEAUX ET MASTERING
# cible : ("r150", dB) RMS des 150 premières ms ; ("sonie", dB) sonie du fichier ; ("s400", dB) sonie des 400 premières ms
ARME = dict(mix=0.55, ir=(77, 0.7, 0.45, 1.0, 0.6))           # l'arme en main : la salle est là, mais loin derrière
COUR = dict(mix=1.0, ir=(77, 1.9, 1.5, 1.0, 0.45))             # le tribunal : la salle répond

NIVEAUX = {
    "RK_Tir_Couche": dict(COUR, ir=(77, 1.0, 1.0, 0.8, 0.5), crete=-8.0, cible=("r150", -18.9), queue=0.16, drive_max=3.0,
                          ref="8 dB sous une détonation normalisée, comme WF / RQ / HQ_Tir_Couche (RMS150 -18,9 / -19,0 / -18,9)"),
    "RK_Tir_Meca": dict(ARME, crete=-1.0, cible=("r150", -17.1), queue=0.02, drive_max=3.0,
                        ref="WF / RQ / HQ_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1)"),
    "RK_Vide": dict(ARME, crete=-1.0, cible=("r150", -20.2), queue=0.05, drive_max=3.0,
                    ref="WF / RQ / HQ_Vide (RMS150 -20,2 / -20,2 / -19,7)"),
    "RK_Sortie": dict(ARME, crete=-1.0, cible=("sonie", -19.8), queue=0.06, drive_max=4.0,
                      ref="WF / RQ / HQ_Sortie (sonie -19,9 / -19,8 / -19,6)"),
    "RK_Recharge": dict(ARME, crete=-1.0, cible=("sonie", -22.6), queue=0.05, drive_max=4.0,
                        ref="WF / RQ / HQ_Recharge (sonie -22,8 / -22,6 / -22,5)"),
    "RK_Inspect": dict(ARME, ir=(77, 1.4, 1.1, 1.0, 0.5), mix=0.8, crete=-1.5, cible=("sonie", -19.0), queue=0.10, drive_max=5.0,
                       ref="WF / WG / HQ_Inspect (sonie -18,9 / -19,0 / -18,7)"),
    "RK_Attente_Balance": dict(ARME, crete=-2.0, cible=("sonie", -20.4), queue=0.10, drive_max=4.0,
                               ref="WF_Attente_Croc et RQ_Attente_Lame (sonie -20,5 / -20,7)"),
    "RK_Attente_Oeil": dict(ARME, ir=(77, 1.4, 1.1, 1.0, 0.5), mix=0.8, crete=-2.0, cible=("sonie", -19.8), queue=0.10, drive_max=4.0,
                            ref="WF_Attente_Fume et RQ_Attente_Appel (sonie -19,5 / -19,6)"),
    "RK_Kill_1": dict(COUR, crete=-1.0, cible=("s400", -13.3), queue=0.16, satur=1.9, drive_max=4.5,
                      ref="s400 : WF -11,2 ; RQ -11,7 ; HQ -13,5"),
    "RK_Kill_2": dict(COUR, crete=-1.0, cible=("s400", -11.8), queue=0.16, satur=1.6, drive_max=4.0,
                      ref="s400 : WF -10,1 ; RQ -10,1 ; HQ -11,3"),
    "RK_Kill_3": dict(COUR, crete=-1.0, cible=("s400", -10.4), queue=0.20, satur=1.2, drive_max=5.0,
                      ref="s400 : WF -9,4 ; RQ -9,4 ; HQ -9,1"),
    "RK_Kill_4": dict(COUR, crete=-1.0, cible=("s400", -10.2), queue=0.24, satur=1.2, drive_max=5.0,
                      ref="s400 : WF -8,7 ; RQ -8,6 ; HQ -7,4"),
    "RK_Kill_5": dict(COUR, crete=-1.0, cible=("s400", -8.6), queue=0.30, satur=1.2, drive_max=3.0,
                      ref="s400 : WF -7,6 ; RQ -7,5 ; HQ -6,4"),
    "RK_Finisher": dict(COUR, crete=-1.0, cible=("sonie", -17.5), queue=0.40, satur=1.2, drive_max=5.0,
                        ref="WF / WG / HQ_Finisher (sonie -17,7 / -17,4 / -17,0)"),
    "RK_Finisher_Special": dict(COUR, crete=-1.0, cible=("sonie", -16.6), queue=0.40, satur=1.3, drive_max=5.0,
                                ref="WF / HQ_Finisher_Special (sonie -16,5 / -16,2)"),
}
DRIVE = {}


def dans_la_salle(x, s, mix, ir):
    return x + mix * convol(s, salle(*ir))[:len(x)]


def finaliser(m, nom, crete=-1.0, cible=None, mix=0.5, ir=None, queue=0.05, satur=1.0, drive_max=4.0, hp=32.0, ref=""):
    """Salle, passe-haut 32 Hz, retrait des aigus > 9 kHz, limiteur à anticipation (seulement si besoin, plafonné), mastering de
    bs (saturation douce, crête, 0,2 ms de montée, fondu de fin) ; au-dessus de la cible, on baisse le tout."""
    out = dans_la_salle(m.x, m.s, mix, ir)
    coupe = getattr(m, "coupe", None)
    t = np.arange(len(out)) / SR
    if coupe:                                                                                   # le vrai silence du Spécial
        t0, t1, xa, sa = coupe
        out += dans_la_salle(xa, sa, mix, ir) * np.clip((t0 - 0.002 - t) / 0.035, 0, 1) ** 1.5
    x = bande(out - np.mean(out), hp, SR / 2, 0.25)
    x = norm(bs.adoucir(x))

    def essai(gdb):
        y = bs.master(bs.limiteur(x * 10 ** (gdb / 20)) if gdb > 0 else x, crete, satur, queue)
        if coupe:                                                                               # et rien ne fuit avant le coup
            y = y * np.where((t >= t0 + 0.001) & (t < t1 - 0.0004), 0.0, 1.0)
        return y
    y, gdb = essai(0.0), 0.0
    niv = wf.niveau
    if cible and niv(y, cible[0]) < cible[1]:
        lo, hi = 0.0, drive_max
        if niv(essai(hi), cible[0]) >= cible[1]:
            for _ in range(8):
                mi = 0.5 * (lo + hi)
                lo, hi = (mi, hi) if niv(essai(mi), cible[0]) < cible[1] else (lo, mi)
        gdb = hi
        y = essai(gdb)
    elif cible and niv(y, cible[0]) > cible[1]:
        y = y * 10 ** ((cible[1] - niv(y, cible[0])) / 20)
    DRIVE[nom] = gdb
    return y


SONS = {"RK_Tir_Couche": tir_couche, "RK_Tir_Meca": tir_meca, "RK_Vide": vide, "RK_Sortie": sortie, "RK_Recharge": recharge,
        "RK_Inspect": inspect, "RK_Attente_Balance": attente_balance, "RK_Attente_Oeil": attente_oeil, "RK_Kill_1": kill1,
        "RK_Kill_2": kill2, "RK_Kill_3": kill3, "RK_Kill_4": kill4, "RK_Kill_5": kill5, "RK_Finisher": finisher,
        "RK_Finisher_Special": finisher_special}
DUREES = {"RK_Tir_Couche": 0.95, "RK_Tir_Meca": 0.20, "RK_Vide": 0.35, "RK_Sortie": 0.85, "RK_Recharge": 2.00, "RK_Inspect": 4.20,
          "RK_Attente_Balance": 2.20, "RK_Attente_Oeil": 2.40, "RK_Kill_1": 0.80, "RK_Kill_2": 0.90, "RK_Kill_3": 1.20,
          "RK_Kill_4": 1.50, "RK_Kill_5": 2.40, "RK_Finisher": 3.00, "RK_Finisher_Special": 4.20}


# ============================================================ MESURES (dans les .wav finis)
# ("A", libellé, instant, bande, contrat?, avant, après, première) : attaque (bs.attaque : passage à 30 % de la montée)
# ("M", libellé, instant, bande, contrat?, demi-fenêtre) : maximum d'un souffle
# ("Z", libellé, début, fin, bande) : zone continue (début / max / fin, seuil 25 %)
A, M, Z = wf.A, wf.M, wf.Z
HAUT = (1500, None)


def evenements():
    E = {}
    E["RK_Tir_Couche"] = [A("maillet colossal (poser la détonation ici)", 0.0, None),
                          A("le sceau de cire craque", TIR["sceau"], (2500, None), True, 0.010, 0.010),
                          Z("queue de salle sombre", 0.05, 0.95, (80, 900), 0.0)]
    E["RK_Tir_Meca"] = [A("mécanique lourde (pierre et métal)", 0.0, HAUT), A("le maillet se réarme", TIR["arme"], HAUT, True, 0.010, 0.010)]
    E["RK_Vide"] = [A("le maillet frappe à vide", 0.0, None), A("petite chaîne", VIDE["chaine"], (2000, None), True, 0.010, 0.010)]
    S = SORTIE_T
    E["RK_Sortie"] = [Z("l'arme monte (étoffe + lame)", *S["monte"], (150, 5000), 0.0),
                      A("plateau 1 au bout de sa chaîne", S["plateaux"][0], HAUT), A("plateau 2", S["plateaux"][1], HAUT, True, 0.010, 0.010),
                      A("calée en main (choc plein, pierre)", S["cale"], (120, 1500), True, 0.010, 0.010),
                      A("maillet armé", S["arme"], HAUT, True, 0.010, 0.010),
                      A("l'œil s'ouvre : la pierre se décolle", S["oeil"][0], (300, 3000), True, 0.008, 0.010),
                      Z("l'œil s'ouvre (pierre + lumière)", *S["oeil"], (900, 7000), 0.0),
                      A("trompette lointaine (dans le mélange, la mesure hésite avec les grains de pierre ; trompette isolée : 30 % de sa montée à 0,619, 50 % à 0,623)", S["trompette"], (380, 2500), True, 0.010, 0.015)]
    Q = RECH
    ev = [A("loquet de pierre", Q["loquet"], HAUT), A("les douilles tombent en poussière", Q["poussiere"][0], HAUT),
          Z("poussière de marbre", *Q["poussiere"], (1500, 7000), 0.0)]
    ev += [A("sceau %d apposé" % (i + 1), t, HAUT, True, 0.010, 0.010) for i, t in enumerate(Q["sceaux"])]
    ev += [A("CLAC du barillet", Q["ferme"], HAUT), A("la balance se remet d'aplomb (chaînes)", Q["aplomb"][0], (2000, None), True, 0.010, 0.010),
           Z("chaînes", *Q["aplomb"], (2000, None), 0.0), A("maillet armé", Q["arme"], HAUT, True, 0.010, 0.010),
           A("souffle de lumière « prêt »", Q["pret"], (550, 7000), True, 0.010, 0.014)]
    E["RK_Recharge"] = ev
    I = INSP
    ev = [Z("on lève l'arme (étoffe, chaînes)", *I["leve"], (150, 5000), 0.0)]
    ev += [A("tintement de chaîne %d" % (i + 1), t, (2000, None), True, 0.010, 0.010) for i, t in enumerate(I["tinte"])]
    ev += [A("l'œil s'ouvre (pierre)", I["oeil"][0], (300, 3000), True, 0.010, 0.010), Z("pierre", *I["oeil"], (900, 3000), 0.0),
           Z("accord de chœur qui s'ouvre", I["oeil"][0], 2.35, (200, 800), 0.0), Z("on tourne l'arme", *I["tourne"], (200, 3000), 0.0),
           Z("la lumière court le long de la lame", *I["lame"], (2500, 7000), 0.0),
           A("petit coup de maillet 1", I["coups"][0], None), A("petit coup de maillet 2", I["coups"][1], None),
           A("l'œil se ferme (la pierre glisse)", I["ferme"][0], (300, 3000), True, 0.010, 0.012), A("l'œil est clos (tac)", I["ferme"][1], HAUT, True, 0.010, 0.010),
           A("calée en main", I["cale"], None)]
    E["RK_Inspect"] = ev
    B = BAL
    E["RK_Attente_Balance"] = [A("la balance penche (chaînes)", B["penche"], (2000, None)), A("le plateau bute", B["bute"], None),
                               A("elle repart de l'autre côté", B["repart"], (2000, None)), A("aplomb", B["aplomb"], (400, None))]
    O = OEIL
    ev = [A("l'œil s'entrouvre (pierre)", O["ouvre"], (300, None))]
    ev += [A("regard %d (%s)" % (i + 1, q), t, (900, None), True, 0.010, 0.012) for i, (t, q) in enumerate(zip(O["regards"], ("gauche", "droite", "vers nous")))]
    ev += [Z("souffle de chœur", *O["choeur"], (200, 800), 0.0), A("il se referme (tac)", O["ferme"], (900, None))]
    E["RK_Attente_Oeil"] = ev
    E["RK_Kill_1"] = [A("LE coup de maillet", 0.0, None)]
    E["RK_Kill_2"] = [A("coup 1", 0.0, None), A("coup 2", KILL[2]["coup2"], None), A("la balance tinte", KILL[2]["tinte"], (2500, None), False, 0.010, 0.010)]
    E["RK_Kill_3"] = [A("maillet", 0.0, None), A("le plateau tombe", KILL[3]["plateau"], HAUT)]
    E["RK_Kill_3"] += [A("trompettes, note %d" % (i + 1), t, b, False, 0.012, 0.035, False) for i, (t, b) in enumerate(zip(KILL[3]["notes"], ((420, 460), (475, 515))))]
    E["RK_Kill_4"] = [A("maillet", 0.0, None)] + [A("sceau %d" % (i + 1), t, (2200, None), True, 0.010, 0.010, False) for i, t in enumerate(KILL[4]["sceaux"])]
    E["RK_Kill_4"] += [A("trompettes, note %d" % (i + 1), t, b, False, 0.012, 0.035, False)
                       for i, (t, b) in enumerate(zip(KILL[4]["notes"], ((420, 460), (505, 545), (570, 605))))]
    E["RK_Kill_4"] += [Z("chœur qui enfle", 0.08, 1.50, (200, 420), 0.0)]
    E["RK_Kill_5"] = [A("LA SENTENCE : le coup", 0.0, None), Z("presque un vide (poussière, salle)", 0.065, 0.125, None, 0.0),
                      Z("l'accord s'ouvre jusqu'à son sommet, puis retombe", KILL[5]["accord"], 2.40, (200, 6000), 0.0)]
    F = FIN
    E["RK_Finisher"] = [A("coup sec", F["coup"], None), A("la balance sort du sol (pierre)", F["sort"][0], (300, 3000), True, 0.010, 0.012, False),
                        Z("pierre + chaînes", *F["sort"], (300, 5000), 0.0), A("elle penche (1)", F["penche"][0], HAUT),
                        A("elle penche (2)", F["penche"][1], HAUT), A("LE PLATEAU TOMBE", F["tombe"], None),
                        A("l'œil s'ouvre (pierre)", F["oeil"][0], (900, 4000), True, 0.010, 0.012, False),
                        Z("le maillet tombe (souffle descendant)", *F["chute"], (300, 4000), 0.0), A("SENTENCE", F["sentence"], None),
                        Z("feuilles d'or, queue", 1.80, 3.00, (2500, 8000), 0.0)]
    F = FIN_S
    ev = [A("grondement, le ciel s'ouvre", F["ciel"], None), A("le Juge se dresse (pierre)", F["juge"][0], (300, 3000), True, 0.010, 0.012),
          Z("pierre colossale", *F["juge"], (100, 900), 0.0)]
    ev += [A("sceau %d" % (i + 1), t, (2200, None), True, 0.010, 0.010, False) for i, t in enumerate(F["sceaux"])]
    ev += [Z("il lève le maillet (souffle qui monte)", *F["leve"], (300, 4000), 0.0), A("SENTENCE", F["sentence"], None),
           Z("queue lumineuse", 2.30, 4.20, (600, 8000), 0.0), A("l'œil de pierre se ferme (glisse)", F["oeil"][0], (900, 3500), True, 0.010, 0.012, False),
           A("l'œil est clos (tac)", F["oeil"][1], HAUT, True, 0.010, 0.010)]
    E["RK_Finisher_Special"] = ev
    return E


DESCRIPTIONS = {
    "RK_Tir_Couche": "Se pose SOUS la détonation : maillet colossal et sec, éclat de lumière, pointe de cuivre très brève (ré la ré), un sceau de "
                     "cire craque à 0,030, queue de salle sombre.",
    "RK_Tir_Meca": "Le maillet s'abat dans l'arme, le barillet de marbre indexe ; le maillet se réarme à 0,120. Aucune détonation.",
    "RK_Vide": "Le maillet frappe à vide (bois sec, étouffé), petite chaîne.",
    "RK_Sortie": "Étoffe lourde et lame qui glisse, les deux plateaux tombent au bout de leurs chaînes, calée, maillet armé, l'œil s'ouvre, une "
                 "trompette lointaine.",
    "RK_Recharge": "Loquet de pierre, douilles en poussière de marbre, six sceaux apposés (ré mi fa sol la si, de plus en plus sûrs), CLAC, "
                   "chaînes, maillet armé, souffle de lumière.",
    "RK_Inspect": "Étoffe et chaînes, la balance oscille (4 tintements qui ralentissent), l'œil s'ouvre (pierre + chœur ré-la-mi), on tourne, la "
                  "lumière court le long de la lame (trompettes très douces), deux petits coups de maillet, l'œil se ferme, calée.",
    "RK_Attente_Balance": "Chaînes, le plateau bute (métal mat), elle repart, elle retrouve son aplomb.",
    "RK_Attente_Oeil": "Pierre qui s'entrouvre, trois regards (glissements très courts), souffle de chœur (ré la mi fa), tac.",
    "RK_Kill_1": "Silence dans la salle : un coup de maillet, la salle répond puis retient son souffle.",
    "RK_Kill_2": "L'accusation : deux coups (le second plus gros), la balance tinte.",
    "RK_Kill_3": "La balance penche : maillet, plateau qui tombe, premières trompettes (ré-la puis mi-si, une marche plus haut : une question).",
    "RK_Kill_4": "Les sceaux se brisent : maillet, six craquements qui accélèrent, trois marches de trompettes (ré, fa, sol majeur), chœur qui enfle.",
    "RK_Kill_5": "LA SENTENCE en trois temps : LE coup (maillet colossal, 50 ms), presque un vide, puis cuivres et chœur s'ouvrent en ré majeur "
                 "de 0,12 à 0,55 (la terre répond au sommet) et retombent dans la salle ; feuilles d'or.",
    "RK_Finisher": "THE WEIGHING : coup sec, la balance sort du sol, elle hésite deux fois, le plateau tombe, l'œil s'ouvre, le maillet tombe du "
                   "ciel, SENTENCE en ré majeur, feuilles d'or.",
    "RK_Finisher_Special": "DAY OF RECKONING : grondement, le Juge se dresse (pierre, chœur grave), six sceaux et six trompettes (ré mi fa sol la "
                           "si), il lève le maillet, VRAI SILENCE, SENTENCE, queue lumineuse, l'œil se ferme.",
}


def glissante(x, fen=0.4):
    """Sonie maximale sur une fenêtre glissante de 400 ms (là où le son frappe le plus)."""
    k = N(fen)
    if len(x) <= k:
        return sonie(x)
    return max(sonie(x[i:i + k]) for i in range(0, len(x) - k + 1, N(0.05)))


def mesurer(nom, x):
    P = N(0.010)
    xp = np.concatenate([np.zeros(P), x])
    cache, lignes, ecarts = {}, [], []
    for ev in evenements().get(nom, []):
        if ev[0] == "A":
            _, lib, t, b, contrat, avant, apres, premiere = ev
            if b not in cache:
                cache[b] = env_bande(xp, b)
            tm, cr = bs.attaque(xp, cache[b], t + P / SR, avant, apres, premiere)
            tm = max(tm - P / SR, 0.0)
            if contrat:
                ecarts.append((nom, lib, t, tm))
            lignes.append("  - %s : **%.3f** (demandé %.3f, écart %+.0f ms)%s, crête locale %.1f dBFS"
                          % (lib, tm, t, (tm - t) * 1000, "" if contrat else " [repère interne]", cr))
        else:
            _, lib, t0, t1, b, marge = ev
            e = lisse(env_bande(x, b), 0.02)
            i0, i1 = max(N(t0 - marge), 0), min(N(t1 + marge), len(e) - 1)
            seg = e[i0:i1]
            k = np.nonzero(seg > 0.25 * seg.max())[0]
            apres_ = e[min(N(t1 + 0.10), len(e) - 1)] if t1 + 0.10 < len(x) / SR else None
            suite = "" if apres_ is None else " ; 0,10 s après la fin demandée : %+.0f dB (tout ce qui sonne)" % max(20 * np.log10(apres_ / seg.max() + 1e-6), -99)
            lignes.append("  - %s : demandé %.2f -> %.2f s ; dans cette fenêtre (bande %s) : début %.2f, max %.2f, fin %.2f s%s"
                          % (lib, t0, t1, "%s-%s Hz" % (b[0] or 0, b[1] or "") if b else "pleine", (i0 + k[0]) / SR,
                             (i0 + int(np.argmax(seg))) / SR, (i0 + k[-1]) / SR, suite))
    return lignes, ecarts


def ecrire_sons_md():
    L = ["# Sons du Sheriff « RECKONING » (le Juge du Jugement Dernier) : audio/reckoning/reckoning_sons.py", "",
         "Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du fichier, MESURÉS dans",
         "le .wav fini : attaque = passage à 30 % de la montée de l'enveloppe dans la bande choisie (bs.attaque, comme les autres skins) ; zones =",
         "début / maximum / fin de l'énergie (seuil 25 %) À L'INTÉRIEUR de la fenêtre demandée, donc « fin » ne dépasse jamais cette fenêtre. « Repère interne » = pas un moment du contrat. Sonie = pondération K simplifiée",
         "(la même que pour Wyrmfire) ; s400 = sonie des 400 premières ms ; pointe = sonie des 400 ms les plus fortes ; richesse = nombre de",
         "tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort.", ""]
    ks = [os.path.join(SORTIE, "RK_Kill_%d.wav" % k) for k in range(1, 6)]
    if all(os.path.exists(p) for p in ks):
        xs = [bs.lire_wav(p) for p in ks]
        L += ["## La série de kills monte", "", "| | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
        for lib, fn in (("durée (s)", lambda x: "%.1f" % (len(x) / SR)), ("crête (dBFS)", lambda x: "%.1f" % ws.stats(x)[0]),
                        ("RMS (dBFS)", lambda x: "%.1f" % ws.stats(x)[1]), ("sonie s400", lambda x: "%.1f" % sonie(x[:N(0.4)])),
                        ("sonie, pointe", lambda x: "%.1f" % glissante(x)), ("sonie du fichier", lambda x: "%.1f" % sonie(x)),
                        ("richesse (/16)", lambda x: "%d" % wf.richesse(x)),
                        ("énergie totale (dB)", lambda x: "%.1f" % (10 * np.log10(np.sum(x ** 2) / SR)))):
            L.append("| %s | %s |" % (lib, " | ".join(fn(x) for x in xs)))
        L.append("")
        y = bande(xs[3], 1000, 6000, 0.15)
        ec = [10 * np.log10(np.mean(y[N(ts):N(ts) + N(0.010)] ** 2) / np.mean(y[N(ts - 0.013):N(ts - 0.003)] ** 2)) for ts in KILL[4]["sceaux"]]
        L += ["Kill 4, émergence de chaque sceau (1-6 kHz, ses 10 premières ms face aux 10 ms d'avant) : " + " / ".join("%+.0f" % v for v in ec) + " dB.",
              "Kill 5 : crête / RMS sur 0-0,6 s = %.1f dB (HQ_Kill_5 : 7,3)." % (db(np.max(np.abs(xs[4][:N(0.6)]))) - ws.stats(xs[4][:N(0.6)])[1]), ""]
    L += ["## Pour caler et équilibrer",
          "- **Tir** : lancer la détonation, RK_Tir_Couche et RK_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation",
          "  normalisée : même Volume que la détonation. La mécanique : même Volume que WF_Tir_Meca.",
          "- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).",
          "- **Finishers** : même Volume que ceux du Wyrmfire et du Hollyquill.", ""]
    ecarts = []
    for nom in SONS:
        p = os.path.join(SORTIE, nom + ".wav")
        if not os.path.exists(p):
            continue
        x = bs.lire_wav(p)
        c, r, r150 = ws.stats(x)
        h8, h10, centre, bas = wf.diagnostic(x)
        L += ["## %s.wav" % nom,
              "- durée %.2f s ; crête %.1f dBFS ; RMS %.1f dBFS (150 premières ms %.1f) ; sonie %.1f (s400 %.1f, pointe %.1f) ; richesse %d ; "
              "centre %d Hz ; < 200 Hz %.0f %% ; > 8 kHz %.2f %% ; > 10 kHz %.3f %%"
              % (len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), glissante(x), wf.richesse(x), centre, bas, h8, h10),
              "- référence de niveau : " + NIVEAUX[nom]["ref"], "- " + DESCRIPTIONS[nom]]
        li, ec = mesurer(nom, x)
        L += li + [""]
        ecarts += ec
        if nom == "RK_Finisher_Special":
            a, b = FIN_S["silence"]
            v = db(np.max(np.abs(x[N(a + 0.002):N(b - 0.002)])))
            L.insert(-1, "  - vrai silence %.2f -> %.2f s : crête **%s** (demandé ≤ -45 dBFS)" % (a, b, "< -96 dBFS" if v < -96 else "%.1f dBFS" % v))
    open(os.path.join(SORTIE, "SONS.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
    return ecarts


if __name__ == "__main__":
    noms = [a for a in sys.argv[1:] if a in SONS] or list(SONS)
    for nom in noms:
        m = SONS[nom]()
        x = finaliser(m, nom, **NIVEAUX[nom])
        assert len(x) == N(DUREES[nom]), (nom, len(x) / SR)
        ws.ecrire_wav(os.path.join(SORTIE, nom + ".wav"), x)
        ws.image(x, os.path.join(SORTIE, nom + ".png"))
        c, r, r150 = ws.stats(x)
        h8, h10, centre, bas = wf.diagnostic(x)
        print("%-20s %.2fs crête %5.1f RMS %5.1f R150 %5.1f sonie %5.1f S400 %5.1f pointe %5.1f rich %2d centre %4d <200 %2.0f%% >8k %.2f%% lim %.1f"
              % (nom, len(x) / SR, c, r, r150, sonie(x), sonie(x[:N(0.4)]), glissante(x), wf.richesse(x), centre, bas, h8, DRIVE[nom]), flush=True)
        if "--couches" in sys.argv:
            print(m.rapport())
    for nom, lib, t, tm in ecrire_sons_md():
        if abs(tm - t) > 0.010:
            print("  /!\\ %s : %s mesuré à %.3f s (demandé %.3f s)" % (nom, lib, tm, t))
    print("SONS.md écrit.")
