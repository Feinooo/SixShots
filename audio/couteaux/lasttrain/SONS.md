# Sons du LAST TRAIN

Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout ce qui suit est mesuré.
Écrit par le script à chaque lancement, à partir des .wav.

- **Sonie** : pondération K de la norme BS.1770, sans porte. « 100 ms » = la plus forte fenêtre de 100 ms : ce qu'on ressent d'un son bref.
- **Volume conseillé** : la valeur `volume` de la table SONS (le réglage des effets du joueur, 0,8 au départ, s'y multiplie comme partout).
- **Instants** : les attaques sont cherchées par un détecteur qui ne connaît PAS les instants demandés (mêmes réglages pour tous les
  fichiers). Un souffle, une aile ou un tintement n'ont pas d'attaque nette : c'est le sommet de l'enveloppe (ou l'entrée dans sa bande),
  cherché à 30 ou 50 ms autour de l'instant demandé, donc une mesure moins indépendante. En secondes depuis le début du fichier.
- **Images** : trait vert = instant demandé ; repère rouge à droite = 2,5 à 5 kHz, la zone qui fatigue l'oreille.

## Niveaux

| Fichier | Durée | Crête | RMS | Sonie (fichier) | Sonie (100 ms) | > 8 kHz | 2,5-5 kHz | Volume conseillé | Sonie en jeu |
|---|---|---|---|---|---|---|---|---|---|
| `LT_Sortie` | 0.80 s | -1.5 | -20.5 | -21.2 | -12.4 | 0.01 % | 1 % | **0.59** | -17.0 |
| `LT_Swish_1` | 0.45 s | -3.0 | -23.2 | -23.0 | -16.6 | 3.63 % | 2 % | **0.70** | -19.7 |
| `LT_Swish_2` | 0.45 s | -3.0 | -21.6 | -21.4 | -15.0 | 3.82 % | 3 % | **0.59** | -19.6 |
| `LT_Tchouf_1` | 0.18 s | -2.8 | -16.4 | -16.5 | -14.0 | 0.01 % | 2 % | **0.28** | -25.1 |
| `LT_Tchouf_2` | 0.18 s | -3.7 | -16.0 | -16.5 | -14.0 | 0.00 % | 1 % | **0.28** | -25.1 |
| `LT_Tchouf_3` | 0.18 s | -3.8 | -16.3 | -16.5 | -14.0 | 0.01 % | 3 % | **0.28** | -25.1 |
| `LT_Inspect` | 2.30 s | -1.5 | -22.2 | -22.7 | -12.6 | 0.00 % | 1 % | **0.51** | -18.4 |
| `LT_Kill_1` | 0.50 s | -3.7 | -17.7 | -18.2 | -11.2 | 0.00 % | 1 % | **0.85** | -18.6 (400 ms) |
| `LT_Kill_2` | 0.55 s | -2.7 | -17.3 | -17.8 | -12.6 | 0.00 % | 1 % | **0.85** | -17.8 (400 ms) |
| `LT_Kill_3` | 0.62 s | -3.4 | -17.3 | -17.6 | -13.2 | 0.00 % | 1 % | **0.85** | -17.1 (400 ms) |
| `LT_Kill_4` | 0.70 s | -4.5 | -17.3 | -17.5 | -13.0 | 0.00 % | 2 % | **0.85** | -16.5 (400 ms) |
| `LT_Kill_5` | 1.00 s | -4.1 | -17.6 | -17.9 | -11.6 | 0.01 % | 2 % | **0.85** | -16.1 (400 ms) |
| `LT_AllAboard` | 2.00 s | -1.2 | -17.3 | -17.6 | -9.8 | 0.00 % | 1 % | **1.19** | -9.9 (400 ms) |
| `LT_EndOfLine` | 3.20 s | -1.2 | -17.1 | -17.7 | -10.6 | 0.00 % | 0 % | **1.22** | -9.9 (400 ms) |

Quand les lancer : tout à 0,000 s du geste (ou du finisher), sauf `LT_Swish_1` à 0,187 s du coup 1, `LT_Swish_2` à 0,189 s du coup 2, et `LT_Tchouf_1` à `_3` (au hasard) à l'instant où la bouffée sort : 0,560 s au retour du coup 2, 0,400 s dans l'attente B. `LT_Kill_1` à `_5` en même temps que le kill commun, rang = kills de la série (5 et plus : le 5).
`LT_Tchouf` dans une attente : volume x 0,6.

Acuité (1 = rond, 3 = perçant ; coup du Classic 2,36, sortie du Classic 3,69) : `LT_Sortie` 0.88 ; `LT_Swish_1` 2.15 ; `LT_Swish_2` 2.16 ; `LT_Tchouf_1` 0.84 ; `LT_Tchouf_2` 0.77 ; `LT_Tchouf_3` 0.88 ; `LT_Inspect` 0.72 ; `LT_Kill_1` 0.91 ; `LT_Kill_2` 0.93 ; `LT_Kill_3` 1.05 ; `LT_Kill_4` 1.04 ; `LT_Kill_5` 1.17 ; `LT_AllAboard` 0.92 ; `LT_EndOfLine` 0.87

## Référence : le Classic

| Référence, telle qu'entendue en jeu | Crête | Sonie 100 ms | Sonie 400 ms | 200 Hz-6 kHz (50 ms) |
|---|---|---|---|---|
| coup dans l'air (coupSwish x0,45, vitesse 0,8) | -8.3 | -18.7 | -24.7 | -18.8 |
| sortie complète (6 sons mélangés) | -4.2 | -17.6 | -22.0 | -21.4 |
| kill commun (kill_couteau x1,5) | 2.5 | -5.7 | -10.1 | -10.1 |
| finisher commun (finisher_couteau x1,4) | 1.9 | -6.5 | -9.4 | -10.7 |
| Hollyquill : HQK_Sortie x1 | -4.8 | -15.1 | -17.2 | -17.5 |
| Hollyquill : HQK_Swish_1 x1 | -3.0 | -14.5 | -20.2 | -13.4 |

## Équité des coups dans l'air

| Coup dans l'air | Sonie 100 ms | Sonie 400 ms | 200 Hz-6 kHz | Sommet |
|---|---|---|---|---|
| Classic | -18.7 | -24.7 | -18.8 | 0,070 s |
| `LT_Swish_1` | -19.7 (-1.0) | -25.6 (-0.9) | -18.0 (+0.8) | 0.038 s |
| `LT_Swish_2` | -19.6 (-0.9) | -25.5 (-0.8) | -18.0 (+0.8) | 0.040 s |

Centre du spectre : `LT_Swish_1` 1367 Hz, `LT_Swish_2` 1377 Hz (corps, sous 3 kHz : 492 et 517 Hz). Classic : 3316 Hz (corps 814 Hz) : les nôtres sont plus graves, pas plus forts.

## La vapeur ne couvre pas les pas

Bouffées des `LT_Kill`, une par une : de 0.084 à 0.143 s (30 dB sous leur sommet).

| Fichier | Bouffée (20 dB sous le sommet) | Bouffée (30 dB) | Plus longue présence d'affilée au-dessus de -40 dBFS, 150 Hz à 2 kHz |
|---|---|---|---|
| `LT_Tchouf_1` | 0.069 s | 0.129 s | 0.069 s |
| `LT_Tchouf_2` | 0.068 s | 0.113 s | 0.069 s |
| `LT_Tchouf_3` | 0.089 s | 0.122 s | 0.080 s |
| `LT_Inspect` |  |  | 0.178 s |
| `LT_Sortie` |  |  | 0.156 s |

## Kill et finishers : la somme des fichiers

| Mélange réel (réglage 0,8) | Crête du kill seul | Crête de la somme | Sonie kill (400 ms) | Sonie signature | Écart | La dernière bouffée ressort de (250 Hz à 1,2 kHz) | Le kill garde (choc / anneau) |
|---|---|---|---|---|---|---|---|
| kill commun + `LT_Kill_1` | 0.58 | 0.58 | -12.0 | -20.5 | -8.5 dB | 21 dB | 70 / 28 dB |
| kill commun + `LT_Kill_2` | 0.58 | 0.58 | -12.0 | -19.7 | -7.7 dB | 28 dB | 90 / 25 dB |
| kill commun + `LT_Kill_3` | 0.58 | 0.58 | -12.0 | -19.0 | -7.0 dB | 31 dB | 70 / 24 dB |
| kill commun + `LT_Kill_4` | 0.58 | 0.58 | -12.0 | -18.4 | -6.4 dB | 33 dB | 72 / 22 dB |
| kill commun + `LT_Kill_5` | 0.58 | 0.58 | -12.0 | -18.0 | -6.0 dB | 35 dB | 75 / 21 dB |

Le sifflet de `LT_Kill_5` (0,55 à 0,75 s, bande 560 à 780 Hz) : 65 dB au-dessus du kill commun, 11 dB sous la dernière bouffée.
Kill commun + `LT_Kill_4` + `LT_AllAboard` (réglage 0,8) : crête 0.58 dBFS (kill commun seul : 0.58) ; après 0,30 s, 0.05 dBFS. Contre le finisher commun (réglage à 1) : sonie 400 ms -9.9 contre -9.4, sonie 100 ms -8.2 contre -6.5.
Kill commun + `LT_Kill_5` + `LT_EndOfLine` (réglage 0,8) : crête 0.58 dBFS (kill commun seul : 0.58) ; après 0,30 s, -1.41 dBFS. Contre le finisher commun (réglage à 1) : sonie 400 ms -9.9 contre -9.4, sonie 100 ms -8.9 contre -6.5.

## Instants

Pire écart : attaque 4 ms (LT_Sortie cuir), sommet de souffle 2 ms (LT_Swish_1 sommet). Un instant tiré au hasard tomberait juste (à 5 ms) 5 fois sur 100.

contacts.json n'existe pas encore (ou ne dit rien de ces sons) : instants de la direction artistique.
`LT_Kill_5` : sifflet lancé à 0.470 s (la vapeur d'abord), la note est là (6 dB sous son plein) à 0.638 s.
`LT_EndOfLine` : sifflet lancé à 0.700 s (la vapeur d'abord), la note est là (6 dB sous son plein) à 0.743 s.
Non mesurés à part : la bouffée de `LT_Sortie` (0,380 s, 20 ms après le choc qui la couvre), les rails et le passage du train (ils gonflent, ils n'attaquent pas), et quatre traverses couvertes : celle de 0,475 s (la lame passe) et les trois d'après 0,70 s (le sifflet).

| Fichier | Instants : demandé -> mesuré (s) |
|---|---|
| `LT_Sortie` | cuir 0.040 -> **0.044** ; grince 0.200 -> **0.200** ; CHOC 0.360 -> **0.359** ; cliquet 0.620 -> **0.620** |
| `LT_Swish_1` | sommet 0.040 -> **0.038** |
| `LT_Swish_2` | sommet 0.040 -> **0.040** |
| `LT_Tchouf_1` | tchouf 0.000 -> **0.001** |
| `LT_Tchouf_2` | tchouf 0.000 -> **0.001** |
| `LT_Tchouf_3` | tchouf 0.000 -> **0.001** |
| `LT_Inspect` | tchouf 1 0.500 -> **0.501** ; tchouf 2 0.780 -> **0.781** ; tchouf 3 1.000 -> **1.002** ; tchouf 4 1.160 -> **1.162** ; frein 1.300 -> **1.301** ; tintement 1.650 -> **1.650** ; CHOC 2.050 -> **2.049** |
| `LT_Kill_1` | tchouf 1 0.130 -> **0.131** |
| `LT_Kill_2` | tchouf 1 0.130 -> **0.131** ; tchouf 2 0.235 -> **0.236** |
| `LT_Kill_3` | tchouf 1 0.130 -> **0.131** ; tchouf 2 0.230 -> **0.231** ; tchouf 3 0.320 -> **0.321** |
| `LT_Kill_4` | tchouf 1 0.130 -> **0.131** ; tchouf 2 0.225 -> **0.225** ; tchouf 3 0.310 -> **0.311** ; tchouf 4 0.385 -> **0.386** |
| `LT_Kill_5` | tchouf 1 0.130 -> **0.131** ; tchouf 2 0.225 -> **0.226** ; tchouf 3 0.310 -> **0.311** ; tchouf 4 0.385 -> **0.386** |
| `LT_AllAboard` | vapeur 0.360 -> **0.361** ; tchouf 1 0.420 -> **0.420** ; tchouf 2 0.520 -> **0.520** ; tchouf 3 0.720 -> **0.721** ; tchouf 4 0.800 -> **0.801** ; CLOCHE 0.620 -> **0.620** ; porte 0.850 -> **0.851** ; bouffees 1 1.030 -> **1.033** ; bouffees 2 1.180 -> **1.182** ; bouffees 3 1.350 -> **1.352** ; bouffees 4 1.540 -> **1.542** ; bouffees 5 1.750 -> **1.752** |
| `LT_EndOfLine` | traverses 1 0.340 -> **0.340** ; traverses 2 0.410 -> **0.410** ; traverses 3 0.535 -> **0.535** ; traverses 4 0.590 -> **0.590** ; traverses 5 0.640 -> **0.640** ; traverses 6 0.685 -> **0.685** ; ding 1 1.000 -> **1.000** ; ding 2 1.120 -> **1.121** ; porte 1.680 -> **1.681** ; loin 1.900 -> **1.903** |
