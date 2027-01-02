# Sons d'ANDROMEDA recalés (couteau KA_, Sheriff SA_) : `audio/skins_v3/andromeda/andromeda_sons.py`

Mono, 44,1 kHz, 16 bits, 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré, par le script, dans les .wav finis.

- **Sonie** : pondération K de la norme BS.1770, sans porte. m100, m400 = la plus forte fenêtre de 100 ou 400 ms.
- **Mesuré** : attaque trouvée par un détecteur qui ne connaît pas les instants demandés (mêmes réglages partout), la plus proche ; pour un souffle, le sommet de son enveloppe.
- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS. **Raie** : la plus longue durée où une seule note domine tout le reste de 10 dB (le test
  « casserole »). **Acuité** : 1 rond, 2 clair, 3 perçant.
- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.

**Moments** : 58 attaques sur 58 à ±10 ms, pire écart 1 ms (SA_Inspect, griffe) ; 13 sommets de souffle sur 13 à ±20 ms. Un instant tiré au hasard tomberait juste dans 14 % des cas.

## Niveaux

| Fichier | Durée | Crête | Sonie | m100 | m400 | Centre | < 200 Hz | 2,5-5 kHz | > 8 kHz | Pas | Raie | Acuité | Volume conseillé |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KA_Sortie` | 0.68 s | -1.5 | -20.0 | -13.3 | -18.0 | 889 Hz | 31 % | 4 % | 0.0 % | 0.06 s | 0.00 s | 0.85 | **0.66** |
| `KA_Inspect` | 3.30 s | -1.5 | -25.1 | -13.3 | -18.1 | 987 Hz | 19 % | 6 % | 0.0 % | 0.06 s | 0.04 s | 0.85 | **0.55** |
| `KA_Attente_A` | 1.30 s | -1.5 | -23.6 | -14.6 | -19.3 | 950 Hz | 20 % | 6 % | 0.0 % | 0.07 s | 0.09 s | 0.84 | **0.23** |
| `KA_Attente_B` | 1.50 s | -1.5 | -23.3 | -14.7 | -20.4 | 1010 Hz | 25 % | 9 % | 0.0 % | 0.06 s | 0.14 s | 0.84 | **0.23** |
| `KA_Tour` | 0.50 s | -1.5 | -18.5 | -14.9 | -17.5 | 1130 Hz | 14 % | 9 % | 0.0 % | 0.06 s | 0.00 s | 0.86 | **0.50** |
| `SA_Sortie` | 0.66 s | -1.0 | -19.0 | -14.5 | -16.9 | 1073 Hz | 20 % | 9 % | 0.0 % | 0.06 s | 0.00 s | 0.82 | **1.00** |
| `SA_Inspect` | 3.00 s | -2.2 | -23.0 | -14.8 | -18.3 | 1143 Hz | 16 % | 9 % | 0.0 % | 0.06 s | 0.06 s | 1.43 | **1.10** |
| `SA_Attente_A` | 1.30 s | -2.7 | -21.2 | -14.6 | -16.6 | 1237 Hz | 14 % | 13 % | 0.0 % | 0.06 s | 0.00 s | 1.18 | **0.55** |
| `SA_Attente_B` | 1.20 s | -2.0 | -20.2 | -14.0 | -18.4 | 1316 Hz | 22 % | 14 % | 0.0 % | 0.06 s | 0.06 s | 1.33 | **0.65** |
| `KA_Swish_1` | 0.32 s | -3.0 | -21.9 | -16.9 | -22.9 | 1150 Hz | 0 % | 2 % | 1.7 % | 0.00 s | 0.00 s | 1.90 | **0.75** |
| `KA_Swish_2` | 0.32 s | -3.0 | -23.9 | -19.0 | -24.9 | 983 Hz | 0 % | 1 % | 1.1 % | 0.00 s | 0.00 s | 1.83 | **0.96** |
| `SA_Recharge` | 2.00 s | -2.9 | -22.9 | -14.7 | -18.4 | 969 Hz | 23 % | 7 % | 0.0 % | 0.05 s | 0.07 s | 0.84 | **1.00** |

## Ce qu'il faut brancher

| Fichier | Rôle | Durée | Volume (réglage 0,8 du jeu compté à part) | Lancement |
|---|---|---|---|---|
| `KA_Sortie.wav` | Un tour vif autour du doigt, l'anneau chante, il se cale, une étoile. | 0.68 s | **0.66** | 0,000 s du geste |
| `KA_Inspect.wav` | La main monte, un tour, l'anneau s'arrête net, quatre étoiles le long de la galaxie, un second tour, CALE, une dernière étoile. | 3.30 s | **0.55** | 0,000 s du geste |
| `KA_Attente_A.wav` | Un vrai tour autour du doigt, CALE, deux étoiles. | 1.30 s | **0.23** | 0,000 s du geste |
| `KA_Attente_B.wav` | Un roulé du poignet, l'anneau se cale, trois étoiles sur la lame, retour, CALE. | 1.50 s | **0.23** | 0,000 s du geste |
| `KA_Tour.wav` | Après la coupe : il finit son tour et se cale. | 0.50 s | **0.50** | 0.285 s de `coupeAndromeda` |
| `SA_Sortie.wav` | Le revolver tourne autour de son anneau, la griffe claque ouverte, CALE, elle se replie, le chien. | 0.66 s | **1.00** | 0,000 s du geste |
| `SA_Inspect.wav` | On lève, un tour autour de l'anneau, la griffe claque, une étoile, six chambres (mi b fa sol la si b ré), elle se replie, un second tour, CALE. | 3.00 s | **1.10** | 0,000 s du geste |
| `SA_Attente_A.wav` | Un tour autour de l'anneau, la griffe claque en passant et se replie. | 1.30 s | **0.55** | 0,000 s du geste |
| `SA_Attente_B.wav` | La griffe claque, une étoile, elle se replie, CALE. | 1.20 s | **0.65** | 0,000 s du geste |
| `KA_Swish_1.wav` | Premier coup : le même, plus court. | 0.32 s | **0.75** | 0.045 s de `coupAndromeda1` ; 0.130 s de `coupeAndromeda` |
| `KA_Swish_2.wav` | Deuxième coup, un peu plus grave, plus court. | 0.32 s | **0.96** | 0.100 s de `coupAndromeda2` |
| `SA_Recharge.wav` | Loquet, six douilles, six planètes (mi b fa sol la si b ré), FERMÉ, la griffe se replie, le chien. | 2.00 s | **1.00** | 0,000 s du geste |

## Plus sec que la v2

Traîne : le temps pendant lequel le son reste à moins de 35 dB de son sommet après le dernier moment du geste.

| Fichier | Durée v2 | Durée v3 | Traîne v2 | Traîne v3 |
|---|---|---|---|---|
| `KA_Sortie` | 0.85 s | 0.68 s | 0.19 s | **0.09 s** |
| `KA_Inspect` | 6.45 s | 3.30 s | 0.33 s | **0.08 s** |
| `KA_Attente_A` | 2.30 s | 1.30 s | 0.63 s | **0.12 s** |
| `KA_Attente_B` | 3.00 s | 1.50 s | 0.24 s | **0.16 s** |
| `KA_Tour` | 0.65 s | 0.50 s | 0.26 s | **0.13 s** |
| `SA_Sortie` | 0.85 s | 0.66 s | 0.20 s | **0.08 s** |
| `SA_Inspect` | 4.80 s | 3.00 s | 0.50 s | **0.15 s** |
| `SA_Attente_A` | 2.40 s | 1.30 s | 0.40 s | **0.10 s** |
| `SA_Attente_B` | 2.00 s | 1.20 s | 0.54 s | **0.16 s** |
| `KA_Swish_1` | 0.46 s | 0.32 s | 0.26 s | **0.15 s** |
| `KA_Swish_2` | 0.46 s | 0.32 s | 0.26 s | **0.15 s** |
| `SA_Recharge` | 2.00 s | 2.00 s | 0.15 s | **0.09 s** |

## Pour brancher

- **Un fichier par geste, lancé à 0,000 s du geste**, sauf les souffles et `KA_Tour` (tableau du haut). Les noms sont ceux de la v2 : mêmes clés dans les modules, nouveaux identifiants ET nouveaux volumes.
- **Tout le reste d'ANDROMEDA ne change pas** : tir, mécanique, clic à vide, kills, finishers, sons isolés gardent leurs identifiants.
- **`SA_Recharge`** : facultatif mais conseillé. Mêmes instants qu'en v2 ; en plus, la griffe s'entend claquer à 1,499 s, au moment où on la voit.

## Moments

### KA_Sortie

Un tour vif autour du doigt, l'anneau chante, il se cale, une étoile.

- air (souffle, sommet) : 0.030 -> **0.033** s
- tour : 0.03 à 0.36 s -> 0.02 à 0.37, sommet 0.31
- CALE : 0.500 -> **0.500** s (+0 ms)
- etoile : 0.560 -> **0.560** s (+0 ms)

### KA_Inspect

La main monte, un tour, l'anneau s'arrête net, quatre étoiles le long de la galaxie, un second tour, CALE, une dernière étoile.

- air1 (souffle, sommet) : 0.070 -> **0.062** s
- air2 (souffle, sommet) : 0.245 -> **0.236** s
- tour1 : 0.29 à 0.62 s -> 0.24 à 0.67, sommet 0.67
- cale : 0.665 -> **0.665** s (-0 ms)
- pose : 0.863 -> **0.863** s (+0 ms)
- etoile1 : 1.100 -> **1.100** s (+0 ms)
- etoile2 : 1.320 -> **1.320** s (+0 ms)
- etoile3 : 1.540 -> **1.540** s (-0 ms)
- etoile4 : 1.760 -> **1.760** s (+0 ms)
- air3 (souffle, sommet) : 2.450 -> **2.444** s
- tour2 : 2.61 à 2.92 s -> 2.66 à 2.92, sommet 2.89
- CALE : 3.057 -> **3.057** s (+0 ms)
- etoile5 : 3.170 -> **3.170** s (+0 ms)

### KA_Attente_A

Un vrai tour autour du doigt, CALE, deux étoiles.

- air (souffle, sommet) : 0.080 -> **0.075** s
- tour : 0.28 à 0.59 s -> 0.33 à 0.59, sommet 0.54
- CALE : 0.727 -> **0.727** s (+0 ms)
- etoile1 : 0.980 -> **0.980** s (-0 ms)
- etoile2 : 1.050 -> **1.050** s (-0 ms)

### KA_Attente_B

Un roulé du poignet, l'anneau se cale, trois étoiles sur la lame, retour, CALE.

- air1 (souffle, sommet) : 0.220 -> **0.220** s
- cale : 0.330 -> **0.330** s (+0 ms)
- etoile1 : 0.460 -> **0.460** s (+0 ms)
- etoile2 : 0.540 -> **0.540** s (+0 ms)
- etoile3 : 0.620 -> **0.620** s (+0 ms)
- air2 (souffle, sommet) : 0.910 -> **0.899** s
- CALE : 1.020 -> **1.020** s (-0 ms)

### KA_Tour

Après la coupe : il finit son tour et se cale.

- tour : 0.05 à 0.29 s -> 0.08 à 0.29, sommet 0.25
- cale : 0.350 -> **0.350** s (+0 ms)

### SA_Sortie

Le revolver tourne autour de son anneau, la griffe claque ouverte, CALE, elle se replie, le chien.

- tour : 0.04 à 0.36 s -> 0.15 à 0.41, sommet 0.23
- GRIFFE : 0.220 -> **0.220** s (+0 ms)
- CALE : 0.400 -> **0.400** s (-0 ms)
- griffe : 0.470 -> **0.470** s (-0 ms)
- chien : 0.540 -> **0.540** s (-0 ms)

### SA_Inspect

On lève, un tour autour de l'anneau, la griffe claque, une étoile, six chambres (mi b fa sol la si b ré), elle se replie, un second tour, CALE.

- air1 (souffle, sommet) : 0.120 -> **0.112** s
- tour1 : 0.26 à 0.58 s -> 0.39 à 0.63, sommet 0.63
- cale : 0.620 -> **0.620** s (-0 ms)
- GRIFFE : 0.940 -> **0.940** s (+0 ms)
- etoile : 1.140 -> **1.140** s (+0 ms)
- crans 1 : 1.400 -> **1.400** s (-0 ms)
- crans 2 : 1.450 -> **1.450** s (-0 ms)
- crans 3 : 1.510 -> **1.510** s (+0 ms)
- crans 4 : 1.580 -> **1.580** s (+0 ms)
- crans 5 : 1.670 -> **1.670** s (-0 ms)
- crans 6 : 1.790 -> **1.790** s (-0 ms)
- griffe : 2.020 -> **2.019** s (-1 ms)
- air2 (souffle, sommet) : 2.120 -> **2.114** s
- tour2 : 2.24 à 2.56 s -> 2.30 à 2.56, sommet 2.53
- CALE : 2.700 -> **2.700** s (+0 ms)

### SA_Attente_A

Un tour autour de l'anneau, la griffe claque en passant et se replie.

- air (souffle, sommet) : 0.140 -> **0.134** s
- tour : 0.24 à 0.58 s -> 0.35 à 0.63, sommet 0.41
- GRIFFE : 0.400 -> **0.400** s (+0 ms)
- cale1 : 0.620 -> **0.620** s (+0 ms)
- griffe : 0.740 -> **0.740** s (-0 ms)
- cale2 : 0.960 -> **0.960** s (+0 ms)

### SA_Attente_B

La griffe claque, une étoile, elle se replie, CALE.

- air (souffle, sommet) : 0.160 -> **0.149** s
- GRIFFE : 0.360 -> **0.359** s (-1 ms)
- etoile : 0.520 -> **0.520** s (+0 ms)
- griffe : 0.840 -> **0.840** s (-0 ms)
- CALE : 1.000 -> **1.000** s (-0 ms)

### KA_Swish_1

Premier coup : le même, plus court.

- sommet (souffle, sommet) : 0.045 -> **0.044** s

### KA_Swish_2

Deuxième coup, un peu plus grave, plus court.

- sommet (souffle, sommet) : 0.045 -> **0.046** s

### SA_Recharge

Loquet, six douilles, six planètes (mi b fa sol la si b ré), FERMÉ, la griffe se replie, le chien.

- loquet : 0.100 -> **0.100** s (+0 ms)
- douilles 1 : 0.360 -> **0.360** s (-0 ms)
- douilles 2 : 0.402 -> **0.402** s (-0 ms)
- douilles 3 : 0.449 -> **0.449** s (-0 ms)
- douilles 4 : 0.497 -> **0.497** s (-0 ms)
- douilles 5 : 0.551 -> **0.550** s (-1 ms)
- douilles 6 : 0.600 -> **0.600** s (+0 ms)
- planetes 1 : 0.800 -> **0.800** s (+0 ms)
- planetes 2 : 0.900 -> **0.900** s (-0 ms)
- planetes 3 : 1.000 -> **1.000** s (-0 ms)
- planetes 4 : 1.100 -> **1.100** s (-0 ms)
- planetes 5 : 1.200 -> **1.200** s (+0 ms)
- planetes 6 : 1.300 -> **1.300** s (-0 ms)
- FERME : 1.360 -> **1.360** s (-0 ms)
- chien : 1.800 -> **1.800** s (-0 ms)
- griffe : 1.499 -> **1.499** s (-0 ms)
