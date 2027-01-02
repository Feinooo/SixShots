# Sons d'ANDROMEDA (couteau KA_, Sheriff SA_) : `audio/skins_v2/andromeda/andromeda_sons.py`

Mono, 44,1 kHz, 16 bits, 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré, par le script, dans les .wav finis.

- **Sonie** : pondération K de la norme BS.1770, sans porte. m100, m400 = la plus forte fenêtre de 100 ou 400 ms.
- **Mesuré** : attaque trouvée par un détecteur qui ne connaît pas les instants demandés (mêmes réglages partout), la plus proche ; pour un souffle, le sommet de son enveloppe.
- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS. **Raie** : la plus longue durée où une seule note domine tout le reste de 10 dB (le test
  « casserole »). **Acuité** : 1 rond, 2 clair, 3 perçant.
- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.

**Moments** : 148 attaques sur 150 à ±10 ms, pire écart 3 ms (SA_Attente_A, passes 2) ; 11 sommets de souffle sur 14 à ±20 ms. Un instant tiré au hasard tomberait juste dans 9 % des cas.
- Pas retrouvé seul : `KA_Kill_4`, constellation 2 à 0.480 s.
- Pas retrouvé seul : `SA_Kill_5`, notes 1 à 0.060 s.

## Niveaux

| Fichier | Durée | Crête | Sonie | m100 | m400 | Centre | < 200 Hz | 2,5-5 kHz | > 8 kHz | Pas | Raie | Acuité | Volume conseillé |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KA_Sortie` | 0.85 s | -1.5 | -20.0 | -12.5 | -17.3 | 768 Hz | 32 % | 3 % | 0.0 % | 0.07 s | 0.00 s | 0.83 | **0.60** |
| `KA_Inspect` | 6.45 s | -1.5 | -26.5 | -14.4 | -19.3 | 931 Hz | 20 % | 3 % | 0.0 % | 0.06 s | 0.18 s | 0.79 | **0.62** |
| `KA_Attente_A` | 2.30 s | -1.5 | -16.4 | -8.3 | -12.9 | 1371 Hz | 0 % | 1 % | 0.0 % | 0.00 s | 0.29 s | 1.65 | **0.11** |
| `KA_Attente_B` | 3.00 s | -1.5 | -19.7 | -12.1 | -13.2 | 1114 Hz | 0 % | 2 % | 0.0 % | 0.00 s | 0.04 s | 1.25 | **0.17** |
| `KA_Swish_1` | 0.46 s | -3.0 | -23.4 | -17.0 | -22.8 | 1146 Hz | 0 % | 1 % | 1.8 % | 0.00 s | 0.00 s | 1.95 | **0.76** |
| `KA_Swish_2` | 0.46 s | -3.0 | -23.9 | -17.5 | -23.3 | 966 Hz | 0 % | 1 % | 1.0 % | 0.00 s | 0.00 s | 1.84 | **0.81** |
| `KA_Tour` | 0.65 s | -1.5 | -17.8 | -13.7 | -16.2 | 964 Hz | 15 % | 3 % | 0.0 % | 0.07 s | 0.04 s | 0.87 | **0.43** |
| `KA_Cale` | 0.40 s | -1.5 | -17.3 | -12.4 | -17.3 | 792 Hz | 35 % | 3 % | 0.0 % | 0.04 s | 0.00 s | 0.86 | **0.47** |
| `KA_Etoile` | 0.50 s | -1.5 | -16.5 | -10.5 | -15.6 | 2059 Hz | 0 % | 14 % | 0.1 % | 0.00 s | 0.14 s | 1.98 | **0.15** |
| `KA_Kill_1` | 0.75 s | -5.2 | -19.9 | -15.5 | -17.6 | 713 Hz | 0 % | 0 % | 0.0 % | 0.04 s | 0.00 s | 0.99 | **0.85** |
| `KA_Kill_2` | 0.85 s | -6.5 | -19.2 | -15.2 | -16.6 | 882 Hz | 0 % | 1 % | 0.0 % | 0.05 s | 0.03 s | 1.13 | **0.85** |
| `KA_Kill_3` | 0.95 s | -5.2 | -18.5 | -12.8 | -15.6 | 1099 Hz | 0 % | 2 % | 0.0 % | 0.09 s | 0.05 s | 1.21 | **0.85** |
| `KA_Kill_4` | 1.10 s | -5.6 | -18.1 | -13.2 | -14.8 | 1165 Hz | 0 % | 3 % | 0.0 % | 0.09 s | 0.00 s | 1.23 | **0.85** |
| `KA_Kill_5` | 1.35 s | -5.0 | -18.8 | -11.9 | -14.1 | 1089 Hz | 0 % | 2 % | 0.0 % | 0.11 s | 0.00 s | 1.60 | **0.85** |
| `KA_Finisher` | 1.70 s | -1.0 | -17.3 | -9.9 | -13.1 | 529 Hz | 50 % | 3 % | 0.0 % | 0.10 s | 0.07 s | 1.08 | **1.40** |
| `KA_Finisher_Special` | 3.80 s | -3.1 | -19.0 | -11.3 | -13.4 | 825 Hz | 27 % | 2 % | 0.0 % | 0.08 s | 0.00 s | 0.83 | **1.48** |
| `SA_Tir` | 1.00 s | -1.0 | -17.4 | -8.1 | -13.4 | 1522 Hz | 29 % | 20 % | 0.1 % | 0.07 s | 0.00 s | 1.41 | voir plus bas |
| `SA_Tir_Meca` | 0.20 s | -1.9 | -17.6 | -16.7 | -20.7 | 975 Hz | 30 % | 10 % | 0.0 % | 0.05 s | 0.00 s | 0.86 | voir plus bas |
| `SA_Vide` | 0.32 s | -4.1 | -22.8 | -18.1 | -23.8 | 1452 Hz | 6 % | 20 % | 0.1 % | 0.00 s | 0.04 s | 0.92 | voir plus bas |
| `SA_Sortie` | 0.85 s | -1.0 | -20.1 | -13.7 | -17.2 | 807 Hz | 35 % | 5 % | 0.0 % | 0.06 s | 0.00 s | 0.81 | voir plus bas |
| `SA_Recharge` | 2.00 s | -2.6 | -22.9 | -14.2 | -18.1 | 801 Hz | 29 % | 4 % | 0.0 % | 0.06 s | 0.07 s | 0.81 | voir plus bas |
| `SA_Inspect` | 4.80 s | -1.9 | -24.1 | -14.8 | -19.3 | 936 Hz | 16 % | 3 % | 0.0 % | 0.06 s | 0.08 s | 0.74 | voir plus bas |
| `SA_Attente_A` | 2.40 s | -6.2 | -20.0 | -13.3 | -16.6 | 1059 Hz | 0 % | 1 % | 0.0 % | 0.00 s | 0.05 s | 1.53 | voir plus bas |
| `SA_Attente_B` | 2.00 s | -4.0 | -21.3 | -14.7 | -16.6 | 1034 Hz | 0 % | 1 % | 0.0 % | 0.00 s | 0.01 s | 1.04 | voir plus bas |
| `SA_Kill_1` | 0.80 s | -2.0 | -16.4 | -10.4 | -13.7 | 596 Hz | 22 % | 1 % | 0.0 % | 0.07 s | 0.12 s | 0.92 | voir plus bas |
| `SA_Kill_2` | 0.90 s | -1.4 | -15.4 | -10.1 | -12.1 | 721 Hz | 22 % | 1 % | 0.0 % | 0.08 s | 0.15 s | 0.94 | voir plus bas |
| `SA_Kill_3` | 1.10 s | -1.0 | -14.9 | -9.8 | -10.9 | 944 Hz | 20 % | 2 % | 0.0 % | 0.10 s | 0.03 s | 0.91 | voir plus bas |
| `SA_Kill_4` | 1.40 s | -1.0 | -14.4 | -8.1 | -9.6 | 955 Hz | 15 % | 3 % | 0.0 % | 0.12 s | 0.00 s | 1.19 | voir plus bas |
| `SA_Kill_5` | 2.20 s | -1.0 | -13.4 | -7.4 | -8.7 | 1008 Hz | 22 % | 4 % | 0.0 % | 0.16 s | 0.00 s | 1.05 | voir plus bas |
| `SA_Finisher` | 2.10 s | -4.2 | -15.8 | -10.8 | -12.9 | 1379 Hz | 7 % | 6 % | 0.0 % | 0.06 s | 0.16 s | 1.54 | voir plus bas |
| `SA_Finisher_Special` | 4.10 s | -3.1 | -18.4 | -10.1 | -11.6 | 912 Hz | 31 % | 3 % | 0.0 % | 0.19 s | 0.10 s | 1.13 | voir plus bas |

## Couteau : la signature par-dessus le son de kill commun (volume 0.85 pour les cinq, réglage 0,8)

| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | La dernière note ressort de |
|---|---|---|---|---|---|
| 1 | -12.0 | -20.9 | -8.9 dB | 0.6 | 41 dB |
| 2 | -12.0 | -19.9 | -7.9 dB | 0.6 | 39 dB |
| 3 | -12.0 | -18.9 | -6.9 dB | 0.6 | 5 dB |
| 4 | -12.0 | -18.1 | -6.1 dB | 0.6 | 7 dB |
| 5 | -12.0 | -17.4 | -5.4 dB | 0.6 | 15 dB |

## Sheriff : la série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| sonie des 400 premières ms | -13.7 | -12.1 | -10.9 | -9.6 | -8.8 |
| 400 ms les plus fortes | -13.7 | -12.1 | -10.9 | -9.6 | -8.7 |
| énergie totale | -17.3 | -15.8 | -14.5 | -13.0 | -10.0 |
| centre du spectre (Hz) | 596 | 721 | 944 | 955 | 1008 |

## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher. Les finishers du jeu laissent 0,5 s de plus que l'image : `SA_Finisher` dure 2,10 s pour 1,80 s d'image,
  `SA_Finisher_Special` 4,10 s pour 3,80 s, `KA_Finisher_Special` 3,80 s pour 3,60 s (la dernière étoile a le temps de s'éteindre).
- **Tir.** `SA_Tir` est complet à lui seul, au même volume que les tirs des autres skins. Par-dessous, les deux couches du pilote, en sonie des 300 premières ms :
  **.357 grave 7 dB sous lui, laser grave 14 dB sous lui**. C'est 2 dB de moins que prévu : les trois ont leur énergie sous 180 Hz et elle s'additionne. Essai fait avec des couches
  FABRIQUÉES aux chiffres du pilote, pas avec les vrais fichiers : à -5 et -12 dB la crête monte de 6,7 dB ; à -7 et -14, de 5,6 dB. Les trois étincelles ressortent toujours (6 fois sur 6).
  Baisser les trois du même nombre de dB, ou le tir paraîtra plus fort que ceux des autres skins.
- **Couteau.** `Volume` = volume conseillé du tableau (le réglage général 0,8 du jeu est déjà compté). Les cinq kills ont le même `Volume` : la montée est dans les fichiers.
- **Coups dans l'air** : le souffle est au plus fort à 0,045 s du fichier. Lancer `KA_Swish_1` à **0,070 s** du coup 1 (lame au centre à 0,115 s), `KA_Swish_2` à **0,080 s** du coup 2 (lame au
  centre à 0,125 s). Coup qui tue : `KA_Swish_1` à 0,155 s, puis `KA_Tour` à 0,38 s (le tour finit à 0,70 s, il se cale à 0,76 s).
- **Isolés** (`KA_Tour`, `KA_Cale`, `KA_Etoile`) : pour un geste qui s'interrompt, la boutique, une caisse. Ils sont déjà DANS la sortie, l'inspection et les attentes : ne pas les ajouter.
- **SA_Inspect, SA_Attente_A, SA_Attente_B** : les instants sont une proposition (contacts.json) ; les gestes du Sheriff s'y calent, ou on change `INSTANTS` et on relance.

## Moments

### KA_Sortie

L'anneau chante pendant le tour, l'arme se cale (laque, or, grave, verre), une étoile.

- air (souffle, sommet) : 0.050 -> **0.050** s
- tour : 0.10 à 0.39 s -> 0.05 à 0.44, sommet 0.34
- CALE : 0.510 -> **0.510** s (+0 ms)
- etoile : 0.620 -> **0.620** s (+0 ms)

### KA_Inspect

La main monte, un tour, il se cale, les étoiles s'allument une à une, un second tour, CALE, une étoile.

- air1 (souffle, sommet) : 0.243 -> **0.239** s
- air2 (souffle, sommet) : 0.760 -> **0.732** s
- tour1 : 0.90 à 1.85 s -> 1.10 à 1.86, sommet 1.60
- cale : 1.984 -> **1.984** s (-0 ms)
- pose : 2.450 -> **2.450** s (+0 ms)
- etoile1 : 2.550 -> **2.550** s (+0 ms)
- etoile2 : 2.850 -> **2.850** s (+0 ms)
- etoile3 : 3.150 -> **3.150** s (-0 ms)
- etoile4 : 3.450 -> **3.450** s (+0 ms)
- air3 (souffle, sommet) : 4.096 -> **4.077** s
- tour2 : 4.56 à 5.44 s -> 4.74 à 5.46, sommet 5.24
- CALE : 5.848 -> **5.848** s (+0 ms)
- etoile5 : 6.050 -> **6.050** s (+0 ms)

### KA_Attente_A

La planète fait le tour de l'anneau : trois passages.

- planete1 : 0.550 -> **0.552** s (+2 ms)
- planete2 : 0.950 -> **0.950** s (+0 ms)
- planete3 : 1.500 -> **1.498** s (-2 ms)

### KA_Attente_B

Un demi-tour lent, l'or se pose, quatre étoiles s'allument.

- air (souffle, sommet) : 0.400 -> **0.386** s
- tour : 1.06 à 1.95 s -> 1.24 à 1.87, sommet 1.42
- or : 2.357 -> **2.357** s (-0 ms)
- etoile1 : 2.420 -> **2.420** s (+0 ms)
- etoile2 : 2.530 -> **2.530** s (-0 ms)
- etoile3 : 2.640 -> **2.640** s (-0 ms)
- etoile4 : 2.750 -> **2.750** s (+0 ms)

### KA_Swish_1

Premier coup : l'air du Classic, un souffle plus large, un fil de verre qui descend.

- sommet (souffle, sommet) : 0.045 -> **0.044** s

### KA_Swish_2

Deuxième coup, un peu plus grave.

- sommet (souffle, sommet) : 0.045 -> **0.046** s

### KA_Tour

Isolé : un tour complet autour de l'anneau, et il se cale.

- tour : 0.02 à 0.32 s -> 0.06 à 0.37, sommet 0.28
- cale : 0.380 -> **0.380** s (+0 ms)

### KA_Cale

Isolé : l'arme se cale.

- CALE : 0.000 -> **0.000** s (+0 ms)

### KA_Etoile

Isolé : une étoile.

- etoile : 0.000 -> **0.000** s (+0 ms)

### KA_Kill_1

Le noyau s'allume (mi b).

- notes : 0.110 -> **0.110** s (-0 ms)

### KA_Kill_2

Un bras (mi b, si b).

- notes 1 : 0.110 -> **0.110** s (-0 ms)
- notes 2 : 0.185 -> **0.185** s (+0 ms)

### KA_Kill_3

Les deux bras (mi b, si b, fa).

- notes 1 : 0.110 -> **0.110** s (-1 ms)
- notes 2 : 0.180 -> **0.180** s (-0 ms)
- notes 3 : 0.250 -> **0.250** s (+0 ms)

### KA_Kill_4

Quatre notes, et la constellation du manche (la, ré, si b, fa).

- notes 1 : 0.110 -> **0.110** s (-0 ms)
- notes 2 : 0.175 -> **0.175** s (-0 ms)
- notes 3 : 0.240 -> **0.239** s (-1 ms)
- notes 4 : 0.305 -> **0.305** s (-0 ms)
- constellation 1 : 0.435 -> **0.434** s (-1 ms)
- constellation 2 : 0.480 -> pas retrouvé seul
- constellation 3 : 0.525 -> **0.525** s (-0 ms)
- constellation 4 : 0.570 -> **0.570** s (-0 ms)

### KA_Kill_5

Cinq quintes empilées, et tout tourne.

- notes 1 : 0.110 -> **0.110** s (-0 ms)
- notes 2 : 0.170 -> **0.170** s (+0 ms)
- notes 3 : 0.230 -> **0.230** s (-0 ms)
- notes 4 : 0.290 -> **0.290** s (-0 ms)
- notes 5 : 0.350 -> **0.350** s (-0 ms)
- tourne : 0.40 à 1.15 s -> 0.35 à 0.71, sommet 0.36

### KA_Finisher

EVENT HORIZON : un point noir, une spirale qui accélère et descend, « gloup », presque rien, l'anneau de lumière qui file, une petite étoile.

- point : 0.000 -> **0.000** s (+0 ms)
- spirale : 0.10 à 0.69 s -> 0.34 à 0.73, sommet 0.71
- AVALEE : 0.700 -> **0.700** s (+0 ms)
- rot (souffle, sommet) : 0.835 -> **0.836** s
- ANNEAU : 0.950 -> **0.950** s (-0 ms)
- etoile : 1.220 -> **1.220** s (-0 ms)

### KA_Finisher_Special

MILKY WAY : elle se lève, devient poussière d'étoiles des pieds à la tête, la galaxie tourne, le noyau bat, tout se replie en un trait qui monte, une étoile.

- germe : 0.040 -> **0.040** s (+0 ms)
- leve (souffle, sommet) : 0.350 -> **0.343** s
- poussiere : 0.55 à 1.45 s -> 0.50 à 1.50, sommet 1.06
- galaxie : 1.15 à 2.58 s -> 1.10 à 2.63, sommet 2.61
- NOYAU 1 : 2.600 -> **2.600** s (-0 ms)
- NOYAU 2 : 2.760 -> **2.760** s (-0 ms)
- REPLI : 2.900 -> **2.900** s (+0 ms)
- trait : 3.02 à 3.31 s -> 2.97 à 3.36, sommet 3.33
- etoile : 3.320 -> **3.320** s (-0 ms)

### SA_Tir

Le tir complet : le grand grave qui plonge, le verre qui tombe, le ciel, trois étincelles.

- COUP : 0.000 -> **0.000** s (+0 ms)
- etincelles 1 : 0.290 -> **0.291** s (+1 ms)
- etincelles 2 : 0.358 -> **0.358** s (-0 ms)
- etincelles 3 : 0.430 -> **0.430** s (+1 ms)

### SA_Tir_Meca

Le chien s'abat, le barillet indexe ; le chien se réarme.

- chien : 0.000 -> **0.000** s (+0 ms)
- arme : 0.120 -> **0.120** s (-0 ms)

### SA_Vide

Un clic sec, deux gouttes de verre éteintes.

- clic : 0.000 -> **0.000** s (+0 ms)
- verre : posé à 0.055 s (sous plus fort que lui)

### SA_Sortie

Les deux anneaux tournent, CALE, la planète répond, le chien.

- anneaux : 0.08 à 0.38 s -> 0.16 à 0.43, sommet 0.41
- CALE : 0.400 -> **0.400** s (+0 ms)
- chien : 0.588 -> **0.588** s (-0 ms)

### SA_Recharge

Loquet, six douilles en poussière d'étoiles, six planètes (mi b fa sol la si b ré), FERMÉ, le ciel respire, le chien.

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
- planetes 4 : 1.100 -> **1.100** s (+0 ms)
- planetes 5 : 1.200 -> **1.200** s (+0 ms)
- planetes 6 : 1.300 -> **1.300** s (-0 ms)
- FERME : 1.360 -> **1.360** s (-0 ms)
- ciel (souffle, sommet) : 1.520 -> **1.499** s
- chien : 1.800 -> **1.800** s (-0 ms)

### SA_Inspect

On lève, le gyroscope tourne, il se cale, quatre étoiles, la galaxie, les six planètes, le tour, la paume, CALE.

- leve : 0.200 -> **0.200** s (-1 ms)
- anneaux : 0.50 à 1.30 s -> 0.73 à 1.35, sommet 1.33
- cale1 : 1.320 -> **1.320** s (-0 ms)
- etoiles 1 : 1.600 -> **1.600** s (+0 ms)
- etoiles 2 : 1.780 -> **1.780** s (+0 ms)
- etoiles 3 : 1.940 -> **1.940** s (-0 ms)
- etoiles 4 : 2.080 -> **2.080** s (+0 ms)
- galaxie (souffle, sommet) : 2.350 -> **2.340** s
- planetes 1 : 2.750 -> **2.750** s (+0 ms)
- planetes 2 : 2.820 -> **2.820** s (-0 ms)
- planetes 3 : 2.900 -> **2.900** s (+0 ms)
- planetes 4 : 2.990 -> **2.990** s (+0 ms)
- planetes 5 : 3.100 -> **3.100** s (-0 ms)
- planetes 6 : 3.240 -> **3.240** s (+0 ms)
- tour (souffle, sommet) : 3.700 -> **3.692** s
- paume : 3.950 -> **3.950** s (+0 ms)
- CALE : 4.250 -> **4.250** s (-0 ms)

### SA_Attente_A

La planète fait trois tours, l'anneau la retient.

- passes 1 : 0.450 -> **0.453** s (+3 ms)
- passes 2 : 1.000 -> **1.003** s (+3 ms)
- passes 3 : 1.500 -> **1.503** s (+3 ms)
- cale : 1.950 -> **1.950** s (-0 ms)

### SA_Attente_B

Le gyroscope au ralenti.

- anneaux : 0.30 à 1.35 s -> 0.56 à 1.40, sommet 1.39
- or1 : 0.700 -> **0.700** s (-0 ms)
- or2 : 1.380 -> **1.380** s (-0 ms)

### SA_Kill_1

Un coup sourd, le noyau (mi b).

- KILL : 0.000 -> **0.000** s (+0 ms)

### SA_Kill_2

Un bras.

- KILL : 0.000 -> **0.000** s (+0 ms)
- note : 0.075 -> **0.075** s (-0 ms)

### SA_Kill_3

Les deux bras.

- KILL : 0.000 -> **0.000** s (+0 ms)
- notes 1 : 0.070 -> **0.070** s (-0 ms)
- notes 2 : 0.140 -> **0.140** s (-0 ms)

### SA_Kill_4

Quatre notes et la constellation.

- KILL : 0.000 -> **0.000** s (+0 ms)
- notes 1 : 0.065 -> **0.064** s (-1 ms)
- notes 2 : 0.130 -> **0.130** s (-1 ms)
- notes 3 : 0.195 -> **0.195** s (+0 ms)
- constellation 1 : 0.300 -> **0.300** s (-0 ms)
- constellation 2 : 0.350 -> **0.349** s (-1 ms)
- constellation 3 : 0.400 -> **0.400** s (+0 ms)
- constellation 4 : 0.450 -> **0.450** s (+0 ms)

### SA_Kill_5

Cinq notes d'un trait, et la galaxie entière s'ouvre et tourne.

- KILL : 0.000 -> **0.000** s (+0 ms)
- notes 1 : 0.060 -> pas retrouvé seul
- notes 2 : 0.120 -> **0.120** s (-0 ms)
- notes 3 : 0.180 -> **0.179** s (-1 ms)
- notes 4 : 0.240 -> **0.240** s (+0 ms)
- GALAXIE : 0.330 -> **0.330** s (-0 ms)
- tourne : 0.45 à 1.60 s -> 0.40 à 1.30, sommet 0.57

### SA_Finisher

CONSTELLATION : neuf étoiles reliées par des traits d'or, le corps s'efface, elle salue deux fois, elle file, une étoile de plus.

- etoiles 1 : 0.020 -> **0.020** s (-0 ms)
- etoiles 2 : 0.080 -> **0.080** s (-0 ms)
- etoiles 3 : 0.140 -> **0.140** s (+0 ms)
- etoiles 4 : 0.190 -> **0.190** s (-0 ms)
- etoiles 5 : 0.240 -> **0.239** s (-1 ms)
- etoiles 6 : 0.285 -> **0.284** s (-1 ms)
- etoiles 7 : 0.330 -> **0.330** s (-0 ms)
- etoiles 8 : 0.370 -> **0.370** s (+0 ms)
- etoiles 9 : 0.410 -> **0.409** s (-1 ms)
- efface : posé à 0.530 s (sous plus fort que lui)
- visage : 0.660 -> **0.660** s (+0 ms)
- salut 1 : 0.830 -> **0.830** s (+0 ms)
- salut 2 : 1.030 -> **1.030** s (+0 ms)
- monte : 1.27 à 1.65 s -> 1.42 à 1.70, sommet 1.68
- ETOILE : 1.670 -> **1.670** s (+0 ms)

### SA_Finisher_Special

NEW PLANET : en boule dans la lave, la croûte craque, les océans, les nuages, l'anneau d'or (ding), la lune, elle s'éloigne et devient une étoile.

- COUP : 0.000 -> **0.000** s (+0 ms)
- plaques 1 : 0.200 -> **0.200** s (-0 ms)
- plaques 2 : 0.274 -> **0.274** s (-0 ms)
- plaques 3 : 0.324 -> **0.324** s (-0 ms)
- plaques 4 : 0.368 -> **0.367** s (-1 ms)
- plaques 5 : 0.408 -> **0.408** s (-0 ms)
- plaques 6 : 0.446 -> **0.446** s (-0 ms)
- plaques 7 : 0.483 -> **0.483** s (+0 ms)
- BOULE : 0.500 -> **0.500** s (-0 ms)
- croute 1 : 0.860 -> **0.860** s (-0 ms)
- croute 2 : 0.980 -> **0.980** s (-0 ms)
- croute 3 : 1.100 -> **1.100** s (-0 ms)
- roche 1 : 1.170 -> **1.170** s (-0 ms)
- roche 2 : 1.250 -> **1.250** s (-0 ms)
- roche 3 : 1.340 -> **1.340** s (-0 ms)
- oceans (souffle, sommet) : 1.490 -> **1.484** s
- pousses 1 : 1.660 -> **1.659** s (-0 ms)
- pousses 2 : 1.750 -> **1.750** s (+0 ms)
- pousses 3 : 1.840 -> **1.840** s (+0 ms)
- nuages (souffle, sommet) : 2.020 -> **2.065** s
- pop : 2.065 -> **2.065** s (+0 ms)
- DING : 2.300 -> **2.300** s (-0 ms)
- lune : 2.460 -> **2.463** s (+3 ms)
- salut 1 : 2.720 -> **2.720** s (-0 ms)
- salut 2 : 3.000 -> **3.000** s (-0 ms)
- loin : 2.95 à 3.56 s -> 2.90 à 3.61, sommet 3.59
- ETOILE : 3.580 -> **3.580** s (-0 ms)
