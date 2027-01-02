# Sons de SWITCHBACK (couteau KS_, Sheriff SS_) : `audio/skins_v2/switchback/switchback_sons.py`

Mono, 44,1 kHz, 16 bits, 100 % synthèse numpy, aucun enregistrement. **Personne n'a encore écouté** : tout est mesuré, par le script, dans les .wav finis.

- **Sonie** : pondération K de la norme BS.1770, sans porte. m100, m400 = la plus forte fenêtre de 100 ou 400 ms.
- **Mesuré** : attaque trouvée par un détecteur qui ne connaît pas les instants demandés (mêmes réglages partout), la plus proche ; pour un souffle, le sommet de son enveloppe.
- **Pas** : la plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS. **Raie** : la plus longue durée où une seule note domine tout le reste de 10 dB (le test
  « casserole »). **Acuité** : 1 rond, 2 clair, 3 perçant.
- **Images** : traits verts = instants demandés ; repère rouge = 2,5 à 5 kHz, la zone qui fatigue.

**Moments** : 114 attaques sur 114 à ±10 ms, pire écart 2 ms (KS_Inspect, lumiere) ; 20 sommets de souffle sur 21 à ±20 ms. Un instant tiré au hasard tomberait juste dans 11 % des cas.

## Niveaux

| Fichier | Durée | Crête | Sonie | m100 | m400 | Centre | < 200 Hz | 2,5-5 kHz | > 8 kHz | Pas | Raie | Acuité | Volume conseillé |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KS_Sortie` | 0.85 s | -1.5 | -24.0 | -16.0 | -21.0 | 1599 Hz | 11 % | 19 % | 0.2 % | 0.05 s | 0.00 s | 1.15 | **0.89** |
| `KS_Inspect` | 3.90 s | -1.5 | -26.4 | -15.6 | -19.8 | 1382 Hz | 8 % | 13 % | 0.1 % | 0.05 s | 0.06 s | 1.52 | **0.71** |
| `KS_Attente_A` | 1.00 s | -1.5 | -22.3 | -16.4 | -19.1 | 1859 Hz | 2 % | 23 % | 0.1 % | 0.04 s | 0.00 s | 1.74 | **0.26** |
| `KS_Attente_B` | 1.20 s | -1.5 | -22.4 | -15.2 | -18.4 | 1682 Hz | 5 % | 19 % | 0.1 % | 0.05 s | 0.00 s | 1.30 | **0.23** |
| `KS_Swish_1` | 0.40 s | -3.0 | -22.7 | -16.8 | -22.7 | 1385 Hz | 0 % | 4 % | 2.4 % | 0.00 s | 0.00 s | 2.01 | **0.74** |
| `KS_Swish_2` | 0.40 s | -3.0 | -23.2 | -17.2 | -23.2 | 1263 Hz | 0 % | 5 % | 1.3 % | 0.00 s | 0.00 s | 1.91 | **0.78** |
| `KS_Clac` | 0.25 s | -1.5 | -21.2 | -17.2 | -23.2 | 1481 Hz | 15 % | 21 % | 0.5 % | 0.03 s | 0.00 s | 1.15 | **0.81** |
| `KS_Ferme` | 0.20 s | -1.5 | -19.6 | -16.6 | -22.6 | 996 Hz | 20 % | 10 % | 0.1 % | 0.04 s | 0.00 s | 1.49 | **0.60** |
| `KS_Flip` | 0.40 s | -1.5 | -20.6 | -16.7 | -20.6 | 1744 Hz | 6 % | 20 % | 0.2 % | 0.05 s | 0.00 s | 1.28 | **0.61** |
| `KS_Tic` | 0.12 s | -1.5 | -20.4 | -19.6 | -25.6 | 2070 Hz | 5 % | 39 % | 0.2 % | 0.00 s | 0.00 s | 1.17 | **0.42** |
| `KS_Kill_1` | 0.60 s | -2.0 | -19.3 | -12.0 | -17.6 | 1032 Hz | 0 % | 2 % | 0.0 % | 0.00 s | 0.12 s | 1.28 | **0.85** |
| `KS_Kill_2` | 0.68 s | -3.1 | -19.0 | -11.9 | -16.7 | 1107 Hz | 0 % | 2 % | 0.0 % | 0.00 s | 0.15 s | 1.34 | **0.85** |
| `KS_Kill_3` | 0.75 s | -2.5 | -18.6 | -11.4 | -15.9 | 1156 Hz | 0 % | 3 % | 0.0 % | 0.00 s | 0.00 s | 1.30 | **0.85** |
| `KS_Kill_4` | 0.85 s | -4.8 | -18.4 | -11.4 | -15.2 | 1242 Hz | 0 % | 5 % | 0.0 % | 0.00 s | 0.09 s | 1.36 | **0.85** |
| `KS_Kill_5` | 1.00 s | -4.7 | -18.5 | -11.5 | -14.6 | 1349 Hz | 0 % | 6 % | 0.0 % | 0.00 s | 0.00 s | 1.36 | **0.85** |
| `KS_Finisher` | 1.55 s | -1.0 | -17.0 | -11.5 | -14.0 | 667 Hz | 41 % | 3 % | 0.0 % | 0.11 s | 0.00 s | 0.77 | **1.51** |
| `SS_Tir` | 0.62 s | -1.0 | -15.4 | -8.1 | -13.5 | 1805 Hz | 27 % | 18 % | 0.5 % | 0.05 s | 0.00 s | 1.56 | voir plus bas |
| `SS_Tir_Meca` | 0.20 s | -3.0 | -18.7 | -16.7 | -21.7 | 1714 Hz | 6 % | 20 % | 0.2 % | 0.05 s | 0.00 s | 1.23 | voir plus bas |
| `SS_Vide` | 0.32 s | -1.5 | -23.1 | -18.1 | -24.1 | 1518 Hz | 7 % | 31 % | 0.1 % | 0.03 s | 0.00 s | 1.01 | voir plus bas |
| `SS_Sortie` | 0.85 s | -1.0 | -20.1 | -14.6 | -17.1 | 1415 Hz | 9 % | 17 % | 0.0 % | 0.06 s | 0.00 s | 1.06 | voir plus bas |
| `SS_Recharge` | 2.00 s | -1.0 | -23.0 | -15.6 | -18.7 | 1217 Hz | 11 % | 12 % | 0.0 % | 0.06 s | 0.07 s | 1.01 | voir plus bas |
| `SS_Inspect` | 4.40 s | -1.5 | -21.6 | -14.8 | -17.6 | 1251 Hz | 7 % | 12 % | 0.0 % | 0.10 s | 0.07 s | 1.12 | voir plus bas |
| `SS_Attente_A` | 1.80 s | -2.0 | -22.8 | -14.3 | -17.0 | 1421 Hz | 2 % | 11 % | 0.0 % | 0.05 s | 0.00 s | 1.23 | voir plus bas |
| `SS_Attente_B` | 1.70 s | -2.0 | -20.8 | -13.4 | -17.0 | 1257 Hz | 1 % | 12 % | 0.0 % | 0.05 s | 0.03 s | 1.11 | voir plus bas |
| `SS_Kill_1` | 0.60 s | -1.0 | -15.6 | -9.1 | -13.9 | 718 Hz | 23 % | 2 % | 0.0 % | 0.06 s | 0.27 s | 1.00 | voir plus bas |
| `SS_Kill_2` | 0.70 s | -1.0 | -15.2 | -7.9 | -12.8 | 886 Hz | 20 % | 4 % | 0.0 % | 0.07 s | 0.00 s | 1.16 | voir plus bas |
| `SS_Kill_3` | 0.80 s | -1.0 | -14.1 | -7.6 | -11.2 | 922 Hz | 16 % | 3 % | 0.0 % | 0.09 s | 0.00 s | 1.12 | voir plus bas |
| `SS_Kill_4` | 1.00 s | -1.0 | -14.1 | -7.1 | -10.2 | 941 Hz | 17 % | 4 % | 0.0 % | 0.10 s | 0.00 s | 1.33 | voir plus bas |
| `SS_Kill_5` | 1.40 s | -1.0 | -13.6 | -8.2 | -9.2 | 960 Hz | 16 % | 3 % | 0.0 % | 0.10 s | 0.00 s | 1.05 | voir plus bas |
| `SS_Finisher` | 1.75 s | -1.0 | -15.7 | -10.3 | -13.2 | 1505 Hz | 19 % | 22 % | 0.0 % | 0.22 s | 0.01 s | 1.32 | voir plus bas |

## Couteau : la signature par-dessus le son de kill commun (volume 0.85 pour les cinq, réglage 0,8)

| Rang | Sonie du kill commun (400 ms) | Sonie de la signature | Écart | Crête de la somme | La dernière note ressort de |
|---|---|---|---|---|---|
| 1 | -12.0 | -20.9 | -8.9 dB | 1.1 | 41 dB |
| 2 | -12.0 | -20.0 | -8.0 dB | 0.6 | 26 dB |
| 3 | -12.0 | -19.2 | -7.2 dB | 0.6 | 14 dB |
| 4 | -12.0 | -18.5 | -6.5 dB | 0.6 | 10 dB |
| 5 | -12.0 | -17.9 | -5.9 dB | 0.6 | 29 dB |

## Sheriff : la série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| sonie des 400 premières ms | -13.9 | -12.8 | -11.2 | -10.2 | -9.2 |
| 400 ms les plus fortes | -13.9 | -12.8 | -11.2 | -10.2 | -9.2 |
| énergie totale | -17.8 | -16.7 | -15.1 | -14.1 | -12.2 |
| centre du spectre (Hz) | 718 | 886 | 922 | 941 | 960 |

## Pour brancher

- **Un fichier par geste, lancé à 0,000 s** du geste, du kill ou du finisher. Les finishers du jeu laissent 0,5 s de plus que l'image : `SS_Finisher` dure 1,75 s pour 1,60 s d'image.
- **Tir.** `SS_Tir` est complet à lui seul, au même volume que les tirs des autres skins. Par-dessous, la vraie détonation (pistolet sec et clair) :
  **6 dB sous lui en sonie des 300 premières ms** (entre -5 et -7). Essai fait avec une détonation FABRIQUÉE aux chiffres du pilote, pas avec le vrai fichier : à -5 dB le second clac
  (0,095 s) ressort 6 fois sur 6 et le premier (0,045 s) 4 fois sur 6 ; à -3 dB, 3 fois sur 6. Ensemble ils font +1,5 dB de sonie et dépassent 0 dB de crête (+2) :
  baisser les deux du même nombre de dB, ou le tir paraîtra plus fort que ceux des autres skins.
- **Couteau.** `Volume` = volume conseillé du tableau (le réglage général 0,8 du jeu est déjà compté). Les cinq kills ont le même `Volume` : la montée est dans les fichiers.
- **Coups dans l'air** : le souffle est au plus fort à 0,045 s du fichier. La lame passe au centre de l'écran à 0,110 s (coup 1) et 0,105 s (coup 2) : lancer `KS_Swish_1` à **0,065 s** du
  coup et `KS_Swish_2` à **0,060 s**.
- **Clacs isolés** (`KS_Clac`, `KS_Ferme`, `KS_Flip`, `KS_Tic`) : pour un geste qui s'interrompt, la boutique, une caisse. Ils sont déjà DANS la sortie, l'inspection et les attentes : ne pas les ajouter.
- **SS_Inspect, SS_Attente_A, SS_Attente_B** : les instants sont une proposition (contacts.json) ; les gestes du Sheriff s'y calent, ou on change `INSTANTS` et on relance.

## Moments

### KS_Sortie

Le verrou saute, un manche passe par le haut (arc d'argent), tic, la lame sort, CLAC, la paume.

- verrou : 0.080 -> **0.080** s (-0 ms)
- arc1 : posé à 0.170 s (sous plus fort que lui)
- tic : 0.217 -> **0.217** s (+0 ms)
- arc2 : posé à 0.300 s (sous plus fort que lui)
- CLAC : 0.352 -> **0.352** s (-0 ms)
- paume : 0.585 -> **0.585** s (+0 ms)

### KS_Inspect

L'inspection : deux flips, il s'ouvre en V, une lumière court sur l'acier, il se referme, repart, CLAC.

- tic1 : 0.100 -> **0.100** s (-0 ms)
- arc1 : posé à 0.200 s (sous plus fort que lui)
- arc2 : posé à 0.260 s (sous plus fort que lui)
- ferme1 : 0.305 -> **0.305** s (-0 ms)
- arc3 : posé à 0.380 s (sous plus fort que lui)
- arc4 : posé à 0.470 s (sous plus fort que lui)
- arc5 : posé à 0.500 s (sous plus fort que lui)
- clac : 0.600 -> **0.600** s (-0 ms)
- pose : 0.800 -> **0.800** s (+0 ms)
- lumiere : 1.700 -> **1.702** s (+2 ms)
- tic2 : 2.820 -> **2.820** s (-0 ms)
- arc6 : posé à 2.920 s (sous plus fort que lui)
- arc7 : posé à 3.030 s (sous plus fort que lui)
- ferme2 : 3.115 -> **3.115** s (-0 ms)
- arc8 : posé à 3.210 s (sous plus fort que lui)
- arc9 : posé à 3.255 s (sous plus fort que lui)
- CLAC : 3.285 -> **3.285** s (+0 ms)
- paume : 3.820 -> **3.820** s (+0 ms)

### KS_Attente_A

Une petite figure : tic, l'air, clac fermé.

- tic : 0.200 -> **0.200** s (-0 ms)
- arc (souffle, sommet) : 0.477 -> **0.459** s
- clac : 0.620 -> **0.620** s (-0 ms)

### KS_Attente_B

Tic, tac, un tour, clac.

- tic1 : 0.180 -> **0.180** s (-0 ms)
- tic2 : 0.420 -> **0.419** s (-1 ms)
- arc (souffle, sommet) : 0.717 -> **0.708** s
- clac : 0.860 -> **0.860** s (+0 ms)

### KS_Swish_1

Premier coup : l'air du Classic, puis le souffle court de la lame.

- sommet (souffle, sommet) : 0.045 -> **0.044** s

### KS_Swish_2

Deuxième coup, un peu plus grave.

- sommet (souffle, sommet) : 0.045 -> **0.046** s

### KS_Clac

Isolé : le grand clac d'ouverture.

- CLAC : 0.000 -> **0.000** s (+0 ms)

### KS_Ferme

Isolé : les deux manches se rejoignent, le verrou tombe.

- ferme : 0.000 -> **0.000** s (+0 ms)
- verrou : posé à 0.021 s (sous plus fort que lui)

### KS_Flip

Isolé : un tour complet d'un manche.

- tic1 : 0.000 -> **0.000** s (+0 ms)
- arc (souffle, sommet) : 0.110 -> **0.106** s
- tic2 : 0.165 -> **0.165** s (-1 ms)
- clac : 0.240 -> **0.240** s (-0 ms)

### KS_Tic

Isolé : le petit tic.

- tic : 0.000 -> **0.000** s (+0 ms)

### KS_Kill_1

Un trait (sol).

- traits : 0.110 -> **0.110** s (+0 ms)

### KS_Kill_2

Deux traits.

- traits 1 : 0.110 -> **0.110** s (+0 ms)
- traits 2 : 0.160 -> **0.160** s (-0 ms)

### KS_Kill_3

Trois traits.

- traits 1 : 0.110 -> **0.110** s (-0 ms)
- traits 2 : 0.155 -> **0.154** s (-1 ms)
- traits 3 : 0.200 -> **0.200** s (-0 ms)

### KS_Kill_4

Cinq traits.

- traits 1 : 0.110 -> **0.110** s (-0 ms)
- traits 2 : 0.148 -> **0.148** s (-0 ms)
- traits 3 : 0.186 -> **0.185** s (-1 ms)
- traits 4 : 0.224 -> **0.224** s (-0 ms)
- traits 5 : 0.262 -> **0.262** s (+0 ms)

### KS_Kill_5

L'éventail complet, sept traits, et il claque.

- traits 1 : 0.110 -> **0.110** s (-0 ms)
- traits 2 : 0.142 -> **0.141** s (-1 ms)
- traits 3 : 0.174 -> **0.174** s (-0 ms)
- traits 4 : 0.206 -> **0.206** s (-0 ms)
- traits 5 : 0.238 -> **0.237** s (-1 ms)
- traits 6 : 0.270 -> **0.270** s (-1 ms)
- traits 7 : 0.302 -> **0.301** s (-1 ms)
- clac : 0.385 -> **0.385** s (+0 ms)

### KS_Finisher

FOLDED : le couteau géant jaillit ouvert, clac à gauche, CLAC à droite, deux tours, il se rouvre : personne ; il se referme à la volée et s'en va.

- jaillit (souffle, sommet) : 0.045 -> **0.041** s
- tic : 0.112 -> **0.112** s (-1 ms)
- reflet : 0.170 -> **0.170** s (+0 ms)
- gauche : posé à 0.235 s (sous plus fort que lui)
- clac : 0.280 -> **0.280** s (+0 ms)
- droite : posé à 0.378 s (sous plus fort que lui)
- CLAC : 0.420 -> **0.420** s (-0 ms)
- tours 1 (souffle, sommet) : 0.600 -> **0.593** s
- tours 2 (souffle, sommet) : 0.690 -> **0.684** s
- tours 3 (souffle, sommet) : 0.790 -> **0.792** s
- OUVRE : 0.950 -> **0.950** s (-0 ms)
- referme : 1.280 -> **1.280** s (-0 ms)
- part (souffle, sommet) : 1.410 -> **1.404** s

### SS_Tir

Le tir complet : détonation sèche et claire, la lame-canon vibre, clac, clac.

- COUP : 0.000 -> **0.000** s (+0 ms)
- clac1 : 0.045 -> **0.045** s (-0 ms)
- clac2 : 0.095 -> **0.095** s (-0 ms)

### SS_Tir_Meca

Le chien s'abat, le barillet indexe ; le chien se réarme.

- chien : 0.000 -> **0.000** s (+0 ms)
- arme : 0.120 -> **0.120** s (-0 ms)

### SS_Vide

Un clic sec, un bras qui frémit pour rien.

- clic : 0.000 -> **0.000** s (+0 ms)
- frisson : 0.062 -> **0.062** s (-0 ms)

### SS_Sortie

Les bras font un tour complet, CLAC, calée, le chien.

- tic : 0.080 -> **0.080** s (-1 ms)
- arc (souffle, sommet) : 0.280 -> **0.271** s
- CLAC : 0.400 -> **0.400** s (+0 ms)
- chien : 0.588 -> **0.588** s (-0 ms)

### SS_Recharge

Loquet, six douilles, six cartouches (do fa sol do ré fa, en acier), FERMÉ, le flip des bras, clac, le chien.

- loquet : 0.100 -> **0.100** s (-0 ms)
- douilles 1 : 0.360 -> **0.360** s (-0 ms)
- douilles 2 : 0.402 -> **0.402** s (-0 ms)
- douilles 3 : 0.449 -> **0.449** s (+0 ms)
- douilles 4 : 0.497 -> **0.496** s (-1 ms)
- douilles 5 : 0.551 -> **0.551** s (-0 ms)
- douilles 6 : 0.600 -> **0.600** s (-0 ms)
- cartouches 1 : 0.800 -> **0.800** s (-0 ms)
- cartouches 2 : 0.900 -> **0.900** s (-0 ms)
- cartouches 3 : 1.000 -> **1.000** s (-0 ms)
- cartouches 4 : 1.100 -> **1.100** s (-0 ms)
- cartouches 5 : 1.200 -> **1.200** s (-0 ms)
- cartouches 6 : 1.300 -> **1.300** s (-0 ms)
- FERME : 1.360 -> **1.360** s (+0 ms)
- arc (souffle, sommet) : 1.470 -> **1.464** s
- clac : 1.560 -> **1.560** s (-0 ms)
- chien : 1.800 -> **1.800** s (-0 ms)

### SS_Inspect

On lève, chaque bras fait son flip, une lumière sur le canon, le tour, la paume, six crans, les deux bras ensemble, CLAC, calée.

- leve : 0.200 -> **0.200** s (-0 ms)
- verrou : 0.500 -> **0.500** s (+0 ms)
- arc1 (souffle, sommet) : 0.660 -> **0.656** s
- clac1 : 0.780 -> **0.780** s (+0 ms)
- arc2 (souffle, sommet) : 0.940 -> **0.934** s
- clac2 : 1.060 -> **1.060** s (-0 ms)
- lumiere : 1.500 -> **1.502** s (+2 ms)
- tour (souffle, sommet) : 2.280 -> **2.259** s
- paume : 2.550 -> **2.550** s (+0 ms)
- crans 1 : 2.850 -> **2.850** s (-0 ms)
- crans 2 : 2.905 -> **2.905** s (-0 ms)
- crans 3 : 2.970 -> **2.970** s (-0 ms)
- crans 4 : 3.050 -> **3.050** s (-0 ms)
- crans 5 : 3.150 -> **3.150** s (-0 ms)
- crans 6 : 3.280 -> **3.280** s (-0 ms)
- arc3 (souffle, sommet) : 3.600 -> **3.600** s
- CLAC : 3.740 -> **3.740** s (+0 ms)
- calee : 4.050 -> **4.050** s (-0 ms)

### SS_Attente_A

Un bras fait un tour tout seul, puis se recale.

- tic : 0.350 -> **0.350** s (-0 ms)
- arc (souffle, sommet) : 0.660 -> **0.643** s
- clac : 0.860 -> **0.860** s (+0 ms)
- tic2 : 1.350 -> **1.350** s (-0 ms)

### SS_Attente_B

Les deux bras battent la mesure comme une montre ; la lame chante.

- tics 1 : 0.350 -> **0.350** s (+0 ms)
- tics 2 : 0.520 -> **0.520** s (-0 ms)
- tics 3 : 0.690 -> **0.690** s (+0 ms)
- tics 4 : 0.860 -> **0.860** s (-0 ms)
- chante : 1.050 -> **1.050** s (+0 ms)

### SS_Kill_1

Un coup d'acier et un trait.

- KILL : 0.000 -> **0.000** s (+0 ms)

### SS_Kill_2

Deux traits.

- KILL : 0.000 -> **0.000** s (+0 ms)
- trait : posé à 0.030 s (sous plus fort que lui)

### SS_Kill_3

Trois traits.

- KILL : 0.000 -> **0.000** s (+0 ms)
- traits 1 : posé à 0.028 s (sous plus fort que lui)
- traits 2 : posé à 0.056 s (sous plus fort que lui)

### SS_Kill_4

Cinq traits.

- KILL : 0.000 -> **0.000** s (+0 ms)
- traits 1 : posé à 0.026 s (sous plus fort que lui)
- traits 2 : posé à 0.052 s (sous plus fort que lui)
- traits 3 : posé à 0.078 s (sous plus fort que lui)
- traits 4 : posé à 0.104 s (sous plus fort que lui)

### SS_Kill_5

Sept traits d'un geste, l'éventail se referme, l'accord d'acier.

- KILL : 0.000 -> **0.000** s (+0 ms)
- traits 1 : posé à 0.024 s (sous plus fort que lui)
- traits 2 : posé à 0.048 s (sous plus fort que lui)
- traits 3 : posé à 0.072 s (sous plus fort que lui)
- traits 4 : posé à 0.096 s (sous plus fort que lui)
- traits 5 : posé à 0.120 s (sous plus fort que lui)
- traits 6 : posé à 0.144 s (sous plus fort que lui)
- CLAC : 0.215 -> **0.215** s (-0 ms)

### SS_Finisher

FANNED OUT : le fil d'argent, neuf lames de plus en plus aiguës, l'éventail claque d'un coup, il tourne comme une pièce, un trait de lumière.

- fil : 0.000 -> **0.000** s (+0 ms)
- lames 1 : 0.100 -> **0.100** s (-1 ms)
- lames 2 : 0.156 -> **0.156** s (-0 ms)
- lames 3 : 0.213 -> **0.213** s (-0 ms)
- lames 4 : 0.269 -> **0.269** s (-0 ms)
- lames 5 : 0.325 -> **0.325** s (-0 ms)
- lames 6 : 0.381 -> **0.381** s (-1 ms)
- lames 7 : 0.438 -> **0.438** s (-0 ms)
- lames 8 : 0.494 -> **0.494** s (-0 ms)
- lames 9 : 0.550 -> **0.550** s (-0 ms)
- CLAC : 0.620 -> **0.620** s (-0 ms)
- piece 1 (souffle, sommet) : 0.950 -> **0.948** s
- piece 2 (souffle, sommet) : 1.070 -> **1.071** s
- piece 3 (souffle, sommet) : 1.180 -> **1.182** s
- piece 4 (souffle, sommet) : 1.335 -> **1.332** s
- trait : 1.38 à 1.58 s -> 1.33 à 1.63, sommet 1.51
