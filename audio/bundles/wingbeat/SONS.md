# Sons du Sheriff « WINGBEAT » : audio/bundles/wingbeat/wingbeat_sons.py

Mono, 44,1 kHz, 16 bits. Faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a encore écoutés** : tout est mesuré.
Écrit par le script, à partir des .wav finis.

- **Mesuré** : attaque dans sa bande (cherchée à ±10 ms de l'instant demandé) ou, pour un battement doux, sommet de son enveloppe (à ±30 ms).
- **À l'aveugle** : l'attaque la plus proche trouvée par un détecteur qui ne connaît pas les instants demandés (le même que pour le Pirate et le Mosquito ; il lit 2 ms trop tôt).
- **Sonie** : pondération K simplifiée, la même que les autres Sheriffs. s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ; s100 = les 100 ms les plus fortes.
- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS (et -30 dBFS). Le contrat demande moins de 0,6 s hors du finisher.
- **Images** : traits verts = instants demandés ; repère rouge à droite = 2,5 à 5 kHz, la zone qui fatigue l'oreille.

**Moments** : 62 attaques sur 62 à ±10 ms à l'aveugle (pire écart 3 ms : SW_Attente_Visite, il se pose), pire écart dans sa bande 8 ms ; 17 battements doux sur 17 à ±10 ms (pire 7 ms : SW_Sortie, petit battement 2).
Un instant tiré au hasard tomberait à ±10 ms d'une attaque dans 30 % des cas.

## Niveaux, rôle par rôle

| Fichier | Durée | Crête | RMS | Sonie | s400 | Pointe | s100 | Centre | 2,5-5 kHz | > 8 kHz | Pas -24 / -30 | Pirate (sonie, pointe) | Mosquito (sonie, pointe) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SW_Tir_Couche` | 0.60 s | -8.4 | -25.8 | **-25.1** | -23.4 | -23.4 | -17.9 | 1040 Hz | 10 % | 0.01 % | 0.04 / 0.06 s | -25.4 / -23.0 | -25.1 / -22.7 |
| `SW_Tir_Meca` | 0.20 s | -1.0 | -18.3 | **-17.6** | -17.6 | -17.6 | -17.4 | 1050 Hz | 14 % | 0.01 % | 0.06 / 0.06 s | -18.0 / -18.0 | -17.8 / -17.8 |
| `SW_Vide` | 0.32 s | -1.8 | -23.5 | **-22.4** | -22.4 | -22.4 | -17.5 | 1327 Hz | 17 % | 0.01 % | 0.03 / 0.04 s | -22.8 / -22.8 | -22.6 / -22.6 |
| `SW_Sortie` | 0.85 s | -1.0 | -21.1 | **-20.4** | -24.2 | -17.4 | -13.0 | 1052 Hz | 12 % | 0.01 % | 0.07 / 0.09 s | -19.8 / -17.3 | -19.8 / -16.9 |
| `SW_Recharge` | 2.00 s | -1.8 | -23.2 | **-22.7** | -26.7 | -17.5 | -14.0 | 874 Hz | 5 % | 0.00 % | 0.07 / 0.09 s | -22.7 / -18.7 | -22.7 / -18.5 |
| `SW_Inspect` | 4.60 s | -1.0 | -22.9 | **-22.5** | -29.1 | -16.3 | -12.2 | 871 Hz | 6 % | 0.00 % | 0.08 / 0.16 s | -18.9 / -16.1 | -18.9 / -13.1 |
| `SW_Attente_Visite` | 2.40 s | -6.9 | -22.5 | **-22.0** | -34.0 | -16.5 | -12.7 | 908 Hz | 5 % | 0.00 % | 0.14 / 0.16 s | -20.8 / -17.1 | -20.8 / -16.0 |
| `SW_Attente_Soleil` | 2.20 s | -2.0 | -23.2 | **-22.0** | -26.7 | -18.3 | -16.2 | 1443 Hz | 17 % | 0.00 % | 0.06 / 0.23 s | -20.8 / -15.5 | -20.8 / -17.0 |
| `SW_Kill_1` | 0.60 s | -1.8 | -15.1 | **-14.6** | -12.9 | -12.9 | -9.1 | 874 Hz | 3 % | 0.01 % | 0.04 / 0.10 s | -14.2 / -11.8 | -16.1 / -13.7 |
| `SW_Kill_2` | 0.70 s | -1.6 | -14.5 | **-14.0** | -11.6 | -11.6 | -9.2 | 923 Hz | 4 % | 0.01 % | 0.05 / 0.11 s | -13.9 / -11.0 | -14.8 / -12.2 |
| `SW_Kill_3` | 0.80 s | -1.4 | -14.2 | **-13.6** | -10.8 | -10.8 | -8.9 | 958 Hz | 4 % | 0.00 % | 0.05 / 0.12 s | -14.0 / -10.2 | -13.4 / -10.8 |
| `SW_Kill_4` | 1.00 s | -1.2 | -14.5 | **-13.6** | -10.0 | -10.0 | -8.6 | 1127 Hz | 5 % | 0.01 % | 0.05 / 0.11 s | -14.2 / -9.4 | -12.9 / -10.3 |
| `SW_Kill_5` | 1.60 s | -1.0 | -13.4 | **-12.5** | -9.5 | -8.6 | -7.2 | 1156 Hz | 5 % | 0.00 % | 0.10 / 0.36 s | -12.9 / -8.4 | -12.6 / -8.9 |
| `SW_Finisher` | 2.80 s | -1.0 | -18.3 | **-17.8** | -21.6 | -12.7 | -9.5 | 899 Hz | 7 % | 0.01 % | 0.18 / 0.27 s | -17.8 / -12.6 | -17.8 / -11.5 |

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| durée (s) | 0.6 | 0.7 | 0.8 | 1.0 | 1.6 |
| crête (dBFS) | -1.8 | -1.6 | -1.4 | -1.2 | -1.0 |
| RMS (dBFS) | -15.1 | -14.5 | -14.2 | -14.5 | -13.4 |
| sonie s400 | -12.9 | -11.6 | -10.8 | -10.0 | -9.5 |
| sonie, pointe | -12.9 | -11.6 | -10.8 | -10.0 | -8.6 |
| énergie totale (dB) | -17.3 | -16.1 | -15.2 | -14.5 | -11.3 |
| surface sonore (s de spectre plein) | 0.18 | 0.25 | 0.35 | 0.44 | 0.89 |
| centre du spectre (Hz) | 874 | 923 | 958 | 1127 | 1156 |
| acuité (1 rond, 2 clair, 3 perçant) | 1.26 | 1.27 | 1.39 | 1.40 | 1.27 |
| Pirate, s400 | -11.8 | -11.0 | -10.2 | -9.4 | -9.3 |
| Mosquito, s400 | -13.7 | -12.2 | -10.8 | -10.3 | -8.9 |

## Les vrais silences

- `SW_Finisher`, 0.655 à 0.797 s : plus fort échantillon 0
- `SW_Finisher`, 1.005 à 1.047 s : plus fort échantillon 0
- `SW_Inspect`, 1.140 à 1.186 s : plus fort échantillon 0
- `SW_Inspect`, 1.465 à 1.543 s : plus fort échantillon 0
- finisher, juste avant le silence (0,62 à 0,65 s) : crête -26 dBFS ; entre les deux « toc » (0,88 à 0,915 s) : -32 dBFS

## Pour caler

- **Tir** : détonation, `SW_Tir_Couche` et `SW_Tir_Meca` au même instant, mêmes volumes que ceux du Pirate (la couche est déjà 8 dB sous une détonation normalisée).
- **Kills** : un seul volume pour les cinq, la montée est dans les fichiers. 6 et plus : le 5, un peu plus aigu (1,03 puis 1,06).
- **Kill 5 et finisher ensemble** : l'accord du kill 5 remplirait le silence de METAMORPHOSIS et couvrirait « toc toc ». Couper la piste du kill à 0,60 s en 0,08 s (`B.couper`) quand le
  finisher joue ; rangs 1 à 3 : rien à faire ; rang 4 : à 0,62 s, pour un silence parfait.
- **Le reste** : mêmes volumes que le Pirate et le Mosquito.

## Moments

### SW_Tir_Couche

Sous la détonation : un battement d'ailes sec et soyeux sur un petit coup de bois grave ; l'aile revient, à peine.

Niveau de référence : 8 dB sous une détonation normalisée, comme PI et MQ (crête -8,0 / -8,2 ; s100 -18,0 / -17,8 : à RMS égal il sonnerait plus fort qu'eux, il est plus clair).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE BATTEMENT (poser la détonation ici) | 0.000 | **0.000** | +0 ms | 0.000 | -8.4 dBFS |
| claquement soyeux (zone, 1500-5000 Hz) | 0.00 à 0.12 | 0.00 à 0.05, sommet 0.01 | | | |
| l'aile revient (zone, 1500-5000 Hz) | 0.07 à 0.24 | 0.07 à 0.18, sommet 0.12 | | | |
| queue grave (zone, 60-400 Hz) | 0.05 à 0.45 | 0.05 à 0.17, sommet 0.05 | | | |

### SW_Tir_Meca

Le chien s'abat, le barillet d'émail indexe 3 ms après ; le chien se réarme.

Niveau de référence : PI / MQ_Tir_Meca : RMS150 -17,1.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| le chien s'abat | 0.000 | **0.000** | +0 ms | 0.000 | -1.0 dBFS |
| le chien se réarme | 0.120 | **0.121** | +1 ms | 0.118 | -2.0 dBFS |

### SW_Vide

Un clic sec, et les ailes qui sursautent pour rien.

Niveau de référence : PI / MQ_Vide : RMS150 -20,2.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| clic sec | 0.000 | **0.000** | +0 ms | 0.000 | -1.8 dBFS |
| les ailes sursautent pour rien (sommet) | 0.060 | **0.064** | +4 ms | 0.057 | -12.2 dBFS |
| et retombent (sommet) | 0.108 | **0.113** | +5 ms | 0.107 | -17.6 dBFS |

### SW_Sortie

Deux petits battements, l'air aspiré, LE CLAC (celui du couteau, une taille au-dessus), la soie qui revient, le chien.

Niveau de référence : PI / MQ_Sortie : sonie -19,8.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| petit battement 1 (sommet) | 0.160 | **0.167** | +7 ms | 0.153 | -12.7 dBFS |
| petit battement 2 (sommet) | 0.280 | **0.287** | +7 ms | 0.272 | -10.0 dBFS |
| CLAC, calée en main | 0.400 | **0.400** | -0 ms | 0.398 | -1.0 dBFS |
| chien armé | 0.588 | **0.588** | -0 ms | 0.586 | -4.2 dBFS |
| les ailes reviennent (zone, 1500-5000 Hz) | 0.47 à 0.58 | 0.47 à 0.58, sommet 0.58 | | | |

### SW_Recharge

Loquet, soie, six douilles légères, six chambres = six notes (ré mi fa dièse la si ré), CLAC d'émail et d'acier, battement lent, chien.

Niveau de référence : PI / MQ_Recharge : sonie -22,7.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| loquet, le barillet bascule | 0.100 | **0.100** | -0 ms | 0.098 | -5.8 dBFS |
| douille 1 | 0.360 | **0.362** | +2 ms | 0.358 | -14.2 dBFS |
| douille 2 | 0.402 | **0.402** | -0 ms | 0.400 | -13.2 dBFS |
| douille 3 | 0.449 | **0.450** | +1 ms | 0.446 | -15.3 dBFS |
| douille 4 | 0.497 | **0.497** | -0 ms | 0.494 | -14.4 dBFS |
| douille 5 | 0.551 | **0.551** | -0 ms | 0.549 | -13.7 dBFS |
| douille 6 | 0.600 | **0.602** | +2 ms | 0.597 | -17.3 dBFS |
| cartouche 1 (D5) | 0.800 | **0.802** | +2 ms | 0.797 | -10.4 dBFS |
| cartouche 2 (E5) | 0.900 | **0.904** | +4 ms | 0.898 | -9.9 dBFS |
| cartouche 3 (F#5) | 1.000 | **1.001** | +1 ms | 0.998 | -7.2 dBFS |
| cartouche 4 (A5) | 1.100 | **1.101** | +1 ms | 1.098 | -8.7 dBFS |
| cartouche 5 (B5) | 1.200 | **1.203** | +3 ms | 1.198 | -9.6 dBFS |
| cartouche 6 (D6) | 1.300 | **1.300** | -0 ms | 1.298 | -9.1 dBFS |
| CLAC du barillet | 1.360 | **1.360** | -0 ms | 1.358 | -1.8 dBFS |
| battement lent (sommet) | 1.500 | **1.495** | -5 ms | 1.496 | -16.4 dBFS |
| chien armé | 1.800 | **1.800** | -0 ms | 1.799 | -5.2 dBFS |
| les ailes se lèvent (zone, 1500-5000 Hz) | 0.12 à 0.33 | 0.12 à 0.27, sommet 0.21 | | | |

### SW_Inspect

La soie monte, clac feutré, deux frémissements dans le silence, LE CLAC et son accord de verre, deux battements lents, le tour, la paume, six crans (les notes de la recharge, tout bas), clac feutré, calée.

Niveau de référence : PI / MQ_Inspect : s100 -14,3 / -11,9 (le CLAC) ; la sonie du fichier est plus basse qu'eux (-18,9) exprès : ici il y a de vrais silences.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| on lève l'arme | 0.200 | **0.200** | -0 ms | 0.198 | -9.6 dBFS |
| clac feutré : fermées | 1.050 | **1.052** | +2 ms | 1.049 | -3.6 dBFS |
| frémissement 1 (sommet) | 1.200 | **1.204** | +4 ms | 1.197 | -13.2 dBFS |
| frémissement 2 (sommet) | 1.380 | **1.385** | +5 ms | 1.377 | -11.8 dBFS |
| CLAC CLAIR : le monarque entier | 1.600 | **1.602** | +2 ms | 1.599 | -1.1 dBFS |
| battement lent 1 (sommet) | 1.950 | **1.949** | -1 ms | 1.948 | -9.4 dBFS |
| battement lent 2 (sommet) | 2.350 | **2.346** | -4 ms | 2.350 | -12.8 dBFS |
| paume | 3.200 | **3.204** | +4 ms | 3.198 | -7.3 dBFS |
| cran 1 | 3.450 | **3.451** | +1 ms | 3.447 | -11.6 dBFS |
| cran 2 | 3.498 | **3.498** | -0 ms | 3.497 | -7.8 dBFS |
| cran 3 | 3.553 | **3.553** | -0 ms | 3.550 | -7.1 dBFS |
| cran 4 | 3.619 | **3.619** | -0 ms | 3.617 | -6.3 dBFS |
| cran 5 | 3.700 | **3.700** | -0 ms | 3.699 | -4.9 dBFS |
| cran 6 | 3.800 | **3.800** | -0 ms | 3.799 | -5.4 dBFS |
| clac feutré : plaquées | 4.000 | **4.003** | +3 ms | 3.997 | -2.2 dBFS |
| calée | 4.300 | **4.300** | -0 ms | 4.298 | -4.7 dBFS |
| les ailes montent (soie) (zone, 1200-5500 Hz) | 0.55 à 1.05 | 0.63 à 1.05, sommet 1.05 | | | |
| souffle du tour (zone, 200-1200 Hz) | 2.60 à 3.20 | 2.71 à 3.20, sommet 2.89 | | | |

### SW_Attente_Visite

Un petit monarque approche, se pose sur le guidon, l'arme lui répond plus grave, il bat une fois, il s'en va.

Niveau de référence : PI / MQ_Attente_* : sonie -20,8 (ici 1,2 dB dessous : un petit papillon).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| il approche 1 (sommet) | 0.360 | **0.365** | +5 ms | 0.356 | -11.0 dBFS |
| il approche 2 (sommet) | 0.600 | **0.605** | +5 ms | 0.596 | -7.7 dBFS |
| il approche 3 (sommet) | 0.800 | **0.805** | +5 ms | 0.796 | -6.9 dBFS |
| il se pose | 0.950 | **0.952** | +2 ms | 0.947 | -7.1 dBFS |
| l'arme répond (sommet) | 1.200 | **1.202** | +2 ms | 1.186 | -7.1 dBFS |
| il bat une fois (sommet) | 1.450 | **1.454** | +4 ms | 1.445 | -7.0 dBFS |
| il s'en va 1 (sommet) | 1.720 | **1.724** | +4 ms | 1.716 | -7.1 dBFS |
| il s'en va 2 (sommet) | 1.830 | **1.835** | +5 ms | 1.828 | -8.5 dBFS |
| il s'en va 3 (sommet) | 1.950 | **1.954** | +4 ms | 1.947 | -12.9 dBFS |

### SW_Attente_Soleil

Les ailes s'ouvrent lentement, la lumière (trois verres sans attaque), elles se referment, tic.

Niveau de référence : PI / MQ_Attente_* : sonie -20,8 (ici 1,2 dB dessous : de la soie).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| tic | 1.900 | **1.903** | +3 ms | 1.898 | -2.0 dBFS |
| soie lente (zone, 1200-5000 Hz) | 0.20 à 0.90 | 0.33 à 0.80, sommet 0.46 | | | |
| elle se referme (zone, 1200-5000 Hz) | 1.50 à 1.90 | 1.55 à 1.90, sommet 1.66 | | | |
| la lumière (zone, 1000-6000 Hz) | 0.92 à 1.45 | 0.93 à 1.41, sommet 1.12 | | | |

### SW_Kill_1

Le coup et une note (ré).

Niveau de référence : entre MQ (-13,7) et PI (-11,8), sonie des 400 premières ms.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE KILL + note 1 (D5) | 0.000 | **0.000** | +0 ms | 0.000 | -1.8 dBFS |

### SW_Kill_2

Le coup et deux notes (ré mi).

Niveau de référence : entre MQ (-12,2) et PI (-11,0).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE KILL + note 1 (D5) | 0.000 | **0.000** | +0 ms | 0.000 | -1.6 dBFS |
| note 2 (E5) | 0.090 | **0.098** | +8 ms | 0.088 | -1.9 dBFS |

### SW_Kill_3

Le coup et trois notes (ré mi fa dièse), des écailles.

Niveau de référence : entre MQ (-10,8) et PI (-10,2).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE KILL + note 1 (D5) | 0.000 | **0.000** | +0 ms | 0.000 | -1.5 dBFS |
| note 2 (E5) | 0.085 | **0.086** | +1 ms | 0.085 | -1.4 dBFS |
| note 3 (F#5) | 0.170 | **0.172** | +2 ms | 0.168 | -1.4 dBFS |

### SW_Kill_4

Le coup et quatre notes (ré mi fa dièse la), plus d'écailles.

Niveau de référence : entre MQ (-10,3) et PI (-9,4).

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE KILL + note 1 (D5) | 0.000 | **0.000** | +0 ms | 0.000 | -1.2 dBFS |
| note 2 (E5) | 0.080 | **0.084** | +4 ms | 0.079 | -1.4 dBFS |
| note 3 (F#5) | 0.160 | **0.163** | +3 ms | 0.159 | -1.3 dBFS |
| note 4 (A5) | 0.245 | **0.247** | +2 ms | 0.243 | -1.2 dBFS |

### SW_Kill_5

Les cinq notes d'un trait, l'air aspiré, LE GRAND FLAP, l'accord de ré qui s'ouvre du grave à l'aigu, une pluie d'écailles.

Niveau de référence : entre MQ (-8,9) et PI (-8,4), les 400 ms les plus fortes.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| LE KILL + note 1 (D5) | 0.000 | **0.000** | +0 ms | 0.000 | -1.2 dBFS |
| note 2 (E5) | 0.070 | **0.074** | +4 ms | 0.069 | -2.3 dBFS |
| note 3 (F#5) | 0.140 | **0.142** | +2 ms | 0.139 | -1.2 dBFS |
| note 4 (A5) | 0.210 | **0.212** | +2 ms | 0.208 | -1.0 dBFS |
| note 5 (B5) | 0.285 | **0.287** | +2 ms | 0.284 | -1.1 dBFS |
| GRAND FLAP, l'accord s'ouvre | 0.385 | **0.387** | +2 ms | 0.382 | -1.1 dBFS |

### SW_Finisher

METAMORPHOSIS : le fil de soie, trois coques de plus en plus graves, un vrai silence, toc toc, la coque se fend, FLAP, deux battements de débutant, le battement énorme, le ciel, les écailles.

Niveau de référence : PI / MQ_Finisher : sonie -17,8.

| Moment | Demandé | Mesuré | Écart | À l'aveugle | Crête locale |
|---|---|---|---|---|---|
| coque 1 : CLAC | 0.300 | **0.300** | -0 ms | 0.298 | -3.6 dBFS |
| coque 2 : CLAC | 0.420 | **0.420** | -0 ms | 0.417 | -1.4 dBFS |
| coque 3 : CLAC | 0.540 | **0.542** | +2 ms | 0.538 | -1.1 dBFS |
| toc | 0.800 | **0.800** | +0 ms | 0.797 | -5.5 dBFS |
| toc | 0.920 | **0.920** | -0 ms | 0.918 | -4.7 dBFS |
| LA COQUE SE FEND | 1.050 | **1.050** | -0 ms | 1.047 | -2.1 dBFS |
| FLAP : les ailes | 1.380 | **1.381** | +1 ms | 1.378 | -1.1 dBFS |
| battement maladroit 1 | 1.800 | **1.801** | +1 ms | 1.799 | -5.5 dBFS |
| battement maladroit 2 | 1.970 | **1.971** | +1 ms | 1.969 | -6.4 dBFS |
| LE BATTEMENT ÉNORME | 2.120 | **2.121** | +1 ms | 2.118 | -1.0 dBFS |
| éclat, écailles | 2.400 | **2.403** | +3 ms | 2.400 | -5.0 dBFS |
| le fil de soie s'enroule (zone, 900-5500 Hz) | 0.08 à 0.50 | 0.19 à 0.48, sommet 0.43 | | | |
| éclats, poussière de jade (zone, 900-6500 Hz) | 1.10 à 1.55 | 1.10 à 1.45, sommet 1.39 | | | |
| elle file vers le ciel (zone, 500-4500 Hz) | 2.15 à 2.40 | 2.15 à 2.40, sommet 2.18 | | | |
