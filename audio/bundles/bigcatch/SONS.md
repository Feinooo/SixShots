# Sons du Sheriff BIG CATCH

Mono, 44,1 kHz, 16 bits. 100 % synthèse numpy, aucun enregistrement, aucune mélodie connue. **Personne n'a encore écouté** : tout ce qui suit est mesuré dans les .wav.
Écrit par `sheriff_bigcatch_sons.py` à chaque lancement.

- **Sonie** : pondération K (BS.1770), sans porte. « 100 ms », « 400 ms » = la plus forte fenêtre ; « s400 » = les 400 premières ms (la mesure des kills).
- **Instants** : détecteur à l'aveugle (il ne connaît pas la table), l'attaque trouvée la plus proche. Un souffle n'a pas d'attaque : c'est son sommet, cherché à 45 ms.
- **Pas masqués** : plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS (limite du contrat : 0,6 s). **Images** : trait vert = instant demandé.

## Brancher

- **Tir** : détonation, `SB_Tir_Couche` et `SB_Tir_Meca` au même instant. La couche est déjà 8 dB sous une détonation normalisée : même Volume que la détonation. Une vitesse au hasard entre
  0,97 et 1,03 à chaque tir suffit pour que le pop ne lasse pas (au-delà il perd son timbre).
- **Kills** : la montée est dans les fichiers, même Volume pour les cinq. Au-delà de 5 : rejouer le 5 à 1,03 puis 1,06.
- **Tout le reste** : mêmes Volumes que le Pirate. Tous les fichiers partent à 0,000 s du geste.

## Pour les gestes : les pièces qui tournent

Un clic part quand l'angle passe une dent ; « vif » = 1 - (1 - u)², « lent » = u² (courbes du couteau).

- `SB_Recharge`, le barillet après la fermeture : 1,45 à 1,70 s, 120 degrés (deux crans), courbe « vif », une dent tous les 10 degrés ; passage du premier cran (60 degrés) à 1,523 s.
- `SB_Inspect`, le tour par l'anneau : 2,45 s à 0 degré (« lent »), 2,62 s à 50 (linéaire), 3,10 s à 360, arrêt net ; une dent tous les 24 degrés, comme le couteau.
- `SB_Inspect`, le moulinet : 3,25 à 3,75 s, 300 degrés, courbe « vif », une dent tous les 15 degrés.

## Niveaux, face aux sons du même rôle

| Fichier | Durée | Crête | RMS | RMS 150 ms | Sonie | 100 ms | 400 ms | Pirate (100 / 400 ms) | Mosquito (100 / 400 ms) | Centre | 2,5-5 kHz | > 8 kHz | Pas masqués |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `SB_Tir_Couche` | 0.60 s | -8.0 | -24.9 | -18.9 | -25.4 | -17.8 | -23.7 | -18.0 / -23.5 | -17.8 / -23.0 | 500 Hz | 1 % | 0.01 % | 0.06 s |
| `SB_Tir_Meca` | 0.20 s | -1.0 | -18.3 | -17.1 | -17.8 | -16.6 | -20.8 | -16.7 / -21.4 | -16.3 / -20.9 | 1042 Hz | 8 % | 0.03 % | 0.04 s |
| `SB_Vide` | 0.32 s | -2.3 | -23.5 | -20.2 | -22.5 | -17.9 | -23.5 | -18.1 / -23.9 | -18.1 / -23.9 | 1263 Hz | 5 % | 0.03 % | 0.03 s |
| `SB_Sortie` | 0.85 s | -2.5 | -21.3 | -23.9 | -21.2 | -14.6 | -18.8 | -15.9 / -17.7 | -14.0 / -17.3 | 830 Hz | 2 % | 0.01 % | 0.08 s |
| `SB_Recharge` | 2.00 s | -3.0 | -23.4 | -25.6 | -22.7 | -15.6 | -18.7 | -16.2 / -18.9 | -15.4 / -18.6 | 1217 Hz | 15 % | 0.03 % | 0.06 s |
| `SB_Inspect` | 4.40 s | -2.0 | -22.1 | -27.6 | -22.1 | -13.7 | -17.4 | -14.3 / -16.5 | -11.9 / -13.5 | 837 Hz | 5 % | 0.03 % | 0.08 s |
| `SB_Attente_Bulle` | 2.00 s | -3.5 | -25.8 | silence | -26.2 | -14.5 | -20.2 | -15.0 / -17.4 | -12.1 / -16.5 | 697 Hz | 0 % | 0.00 % | 0.04 s |
| `SB_Attente_Sursaut` | 1.60 s | -3.5 | -22.5 | silence | -22.9 | -14.0 | -17.0 | -13.4 / -15.8 | -12.3 / -17.5 | 597 Hz | 1 % | 0.01 % | 0.07 s |
| `SB_Kill_1` | 0.50 s | -1.0 | -14.5 | -9.3 | -14.6 | -8.3 | -13.6 | -8.8 / -12.3 | -10.0 / -14.1 | 766 Hz | 4 % | 0.02 % | 0.12 s |
| `SB_Kill_2` | 0.50 s | -1.0 | -13.6 | -9.6 | -13.5 | -8.3 | -12.5 | -8.2 / -11.4 | -10.4 / -12.6 | 929 Hz | 7 % | 0.06 % | 0.11 s |
| `SB_Kill_3` | 0.60 s | -1.0 | -13.4 | -9.3 | -13.0 | -7.8 | -11.3 | -8.3 / -10.4 | -8.5 / -11.3 | 1020 Hz | 8 % | 0.09 % | 0.11 s |
| `SB_Kill_4` | 0.70 s | -1.0 | -13.3 | -8.9 | -12.8 | -7.9 | -10.4 | -8.2 / -9.6 | -9.0 / -10.7 | 1114 Hz | 8 % | 0.12 % | 0.11 s |
| `SB_Kill_5` | 1.10 s | -1.0 | -12.9 | -8.3 | -12.6 | -7.6 | -9.5 | -7.3 / -8.6 | -7.8 / -9.5 | 950 Hz | 6 % | 0.09 % | 0.13 s |
| `SB_Finisher` | 2.00 s | -1.1 | -16.4 | -19.7 | -17.0 | -10.2 | -12.9 | -9.1 / -13.4 | -8.5 / -12.0 | 478 Hz | 1 % | 0.01 % | 0.19 s |

Nos gestes sont faits de chocs brefs séparés par du silence : à sonie de pointe (100 ms) égale, la sonie moyenne du fichier est plus basse que celle du Pirate. C'est voulu.

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Durée (s) | 0.5 | 0.5 | 0.6 | 0.7 | 1.1 |
| Crête | -1.0 | -1.0 | -1.0 | -1.0 | -1.0 |
| Sonie s400 | -13.6 | -12.5 | -11.3 | -10.4 | -9.5 |
| Sonie 400 ms, pointe | -13.6 | -12.5 | -11.3 | -10.4 | -9.5 |
| Énergie totale (dB) | -16.9 | -15.8 | -14.6 | -13.7 | -11.5 |
| Centre (Hz) | 766 | 929 | 1020 | 1114 | 950 |
| Part au-dessus de 2 kHz | 7 % | 10 % | 12 % | 12 % | 9 % |
| Pirate, s400 | -12.3 | -11.4 | -10.4 | -9.6 | -9.8 |
| Mosquito, s400 | -14.1 | -12.6 | -11.3 | -10.7 | -9.5 |
| Reckoning, s400 | -13.7 | -12.1 | -10.9 | -10.8 | -9.2 |
| Water Gun, s400 | -10.4 | -10.3 | -10.4 | -9.7 | -10.0 |

## Instants

71 attaques sur 71 à ±10 ms de l'instant demandé (celui du contrat, ou le nôtre quand le contrat donne une fenêtre : cercles, gouttes, crans des kills, secousses), pire écart 3.7 ms (SB_Inspect moulinet). Un instant pris au hasard tomberait juste 15 fois sur 100.

### `SB_Tir_Couche`

Se pose SOUS la détonation : le pop qui monte, puis la mâchoire de bois verni qui se referme sur le canon.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| pop | 0.000 | **0.000** | -18.9 |
| machoire | 0.090 | **0.090** | -23.7 |

### `SB_Tir_Meca`

Le chien tombe, le moulinet avance d'une dent ; le chien se réarme.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| chien abattu | 0.000 | **0.000** | -16.6 |
| chien arme | 0.120 | **0.120** | -19.5 |

### `SB_Vide`

Un clic sec, et un pop raté : le même, à l'envers, qui descend.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| clic | 0.000 | **0.000** | -18.3 |
| pop rate | 0.080 | **0.080** | -24.9 |

### `SB_Sortie`

Trois frétillements ; CLAC (l'arrêt du couteau, la mâchoire, un petit pop, la paume) ; les nageoires s'ouvrent en éventail ; chien armé.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| fretille 1 (sommet de souffle) | 0.080 | **0.081** | -22.3 |
| fretille 2 (sommet de souffle) | 0.190 | **0.192** | -22.7 |
| fretille 3 (sommet de souffle) | 0.300 | **0.300** | -24.0 |
| CLAC | 0.400 | **0.400** | -15.9 |
| nageoires | 0.460 | **0.460** | -20.3 |
| chien arme | 0.588 | **0.588** | -18.8 |

### `SB_Recharge`

Loquet, le barillet bascule ; six douilles mates ; six crans de moulinet accordés (fa sol la do ré fa) ; tout se referme ; le moulinet file et ralentit ; chien armé.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| loquet | 0.100 | **0.100** | -23.2 |
| douilles 1 | 0.360 | **0.360** | -25.0 |
| douilles 2 | 0.408 | **0.408** | -26.3 |
| douilles 3 | 0.456 | **0.456** | -25.7 |
| douilles 4 | 0.504 | **0.504** | -27.0 |
| douilles 5 | 0.552 | **0.552** | -26.0 |
| douilles 6 | 0.600 | **0.600** | -26.2 |
| cartouches 1 | 0.800 | **0.800** | -21.6 |
| cartouches 2 | 0.900 | **0.900** | -21.2 |
| cartouches 3 | 1.000 | **1.000** | -20.8 |
| cartouches 4 | 1.100 | **1.100** | -20.6 |
| cartouches 5 | 1.200 | **1.200** | -20.6 |
| cartouches 6 | 1.300 | **1.300** | -20.2 |
| FERME | 1.360 | **1.360** | -17.4 |
| moulinet | 1.450 | **1.447** | -23.9 |
| cran1 (repère interne) | 1.523 | **1.523** | -24.4 |
| cran2 | 1.700 | **1.700** | -23.7 |
| chien arme | 1.800 | **1.800** | -22.1 |

### `SB_Inspect`

On lève ; il nage trois fois ; clac, clac ; un tour par l'anneau (15 dents, comme le couteau) ; arrêt net ; moulinet qui ralentit ; calée.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| leve (sommet de souffle) | 0.200 | **0.205** | -21.5 |
| nage 1 (sommet de souffle) | 0.620 | **0.623** | -21.1 |
| nage 2 (sommet de souffle) | 1.030 | **1.031** | -20.3 |
| nage 3 (sommet de souffle) | 1.440 | **1.440** | -20.4 |
| CLAC1 | 2.050 | **2.050** | -15.5 |
| CLAC2 | 2.250 | **2.250** | -13.7 |
| tour (sommet de souffle) | 2.800 | **2.819** | -21.0 |
| ARRET | 3.100 | **3.100** | -14.6 |
| moulinet | 3.250 | **3.246** | -16.7 |
| dernier cran | 3.750 | **3.750** | -18.2 |
| calee | 4.050 | **4.050** | -15.5 |

### `SB_Attente_Bulle`

La gueule s'ouvre, rien, PLOC ; deux coups de nageoire.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| gueule | 0.300 | **0.300** | -21.4 |
| PLOC | 0.950 | **0.950** | -14.5 |
| nageoires 1 (sommet de souffle) | 1.220 | **1.222** | -25.2 |
| nageoires 2 (sommet de souffle) | 1.380 | **1.381** | -27.2 |

### `SB_Attente_Sursaut`

Rien, trois secousses de bois sec qui s'amortissent, le calme, et une dent du moulinet qui saute après coup.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| secousses 1 | 0.600 | **0.600** | -14.1 |
| secousses 2 | 0.700 | **0.700** | -16.0 |
| secousses 3 | 0.800 | **0.800** | -18.2 |
| dent (repère interne) | 1.120 | **1.120** | -26.3 |

### `SB_Kill_1`

Le pop mord l'acier, un cran (la).

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| KILL | 0.000 | **0.000** | -9.5 |
| crans | 0.090 | **0.090** | -12.1 |

### `SB_Kill_2`

Deux crans (la do).

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| KILL | 0.000 | **0.000** | -9.8 |
| crans 1 | 0.085 | **0.085** | -12.4 |
| crans 2 | 0.160 | **0.160** | -11.9 |

### `SB_Kill_3`

Trois crans (la do ré).

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| KILL | 0.000 | **0.000** | -9.4 |
| crans 1 | 0.080 | **0.080** | -12.4 |
| crans 2 | 0.150 | **0.150** | -12.1 |
| crans 3 | 0.220 | **0.220** | -12.0 |

### `SB_Kill_4`

Quatre crans (la do ré fa).

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| KILL | 0.000 | **0.000** | -9.5 |
| crans 1 | 0.080 | **0.080** | -12.4 |
| crans 2 | 0.145 | **0.145** | -12.0 |
| crans 3 | 0.210 | **0.210** | -11.6 |
| crans 4 | 0.275 | **0.275** | -11.9 |

### `SB_Kill_5`

Cinq crans (la do ré fa sol), puis un ploc plein et deux gouttes.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| KILL | 0.000 | **-0.000** | -9.1 |
| crans 1 | 0.080 | **0.080** | -12.1 |
| crans 2 | 0.140 | **0.140** | -12.1 |
| crans 3 | 0.200 | **0.200** | -12.1 |
| crans 4 | 0.260 | **0.260** | -11.8 |
| crans 5 | 0.320 | **0.320** | -11.4 |
| PLOC | 0.420 | **0.420** | -8.6 |

### `SB_Finisher`

GULP : trois ronds d'eau ; il jaillit, le moulinet s'emballe, un souffle retenu ; CLAC de bois géant ; deux petits coups du dedans ; PLOC, trois gouttes ; une bulle remonte ; un rot minuscule.

| Moment | Demandé | Mesuré | Sonie (100 ms) |
|---|---|---|---|
| cercles 1 | 0.000 | **0.001** | -21.5 |
| cercles 2 | 0.130 | **0.127** | -19.8 |
| cercles 3 | 0.270 | **0.274** | -17.9 |
| JAILLIT | 0.450 | **0.450** | -12.1 |
| CLAC | 0.700 | **0.700** | -10.2 |
| dedans 1 | 0.820 | **0.820** | -16.9 |
| dedans 2 | 0.950 | **0.950** | -17.3 |
| PLOC | 1.100 | **1.100** | -10.5 |
| gouttes 1 | 1.200 | **1.200** | -20.3 |
| gouttes 2 | 1.290 | **1.290** | -23.5 |
| gouttes 3 | 1.400 | **1.400** | -26.6 |
| bulle | 1.500 | **1.500** | -23.0 |
| ROT | 1.700 | **1.700** | -16.8 |
