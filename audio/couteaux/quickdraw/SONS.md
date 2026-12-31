# Sons du QUICKDRAW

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
| `QD_Sort_1` | 0.22 s | -1.2 | -19.4 | -18.0 | -14.6 | 0.12 % | 20 % | **0.76** | -17.0 |
| `QD_Sort_2` | 0.22 s | -1.0 | -19.2 | -18.0 | -14.6 | 0.14 % | 18 % | **0.76** | -17.0 |
| `QD_Sort_3` | 0.22 s | -1.6 | -19.5 | -18.0 | -14.6 | 0.12 % | 21 % | **0.76** | -17.0 |
| `QD_Rentre_1` | 0.20 s | -1.3 | -17.9 | -18.0 | -15.0 | 0.02 % | 2 % | **0.67** | -18.5 |
| `QD_Rentre_2` | 0.20 s | -1.8 | -17.9 | -18.0 | -15.0 | 0.01 % | 1 % | **0.67** | -18.5 |
| `QD_Rentre_3` | 0.20 s | -1.8 | -18.0 | -18.0 | -15.0 | 0.02 % | 2 % | **0.67** | -18.5 |
| `QD_Swish_1` | 0.35 s | -3.0 | -22.5 | -21.9 | -16.5 | 6.72 % | 2 % | **0.70** | -19.6 |
| `QD_Swish_2` | 0.35 s | -3.0 | -22.0 | -21.6 | -16.2 | 4.16 % | 1 % | **0.68** | -19.6 |
| `QD_Roule` | 0.30 s | -3.0 | -20.5 | -18.5 | -14.3 | 0.03 % | 26 % | **0.15** | -30.8 |

Quand les lancer : `QD_Sort` 0,055 s avant que la lame se verrouille à l'écran ; `QD_Rentre` 0,060 s avant la butée. Sortie : `QD_Sort` à 0,105 s. Coup 1 : `QD_Swish_1` à 0,187 s, `QD_Sort` à 0,585 s. Coup 2 : `QD_Swish_2` à 0,189 s. `QD_Roule` 0,12 s avant le milieu du roulé.
Dans les attentes, multiplier le volume par 0,35 ; dans l'inspection, par 0,85 (on l'entend en boucle).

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
| `QD_Swish_1` | -19.6 (-0.9) | -25.6 (-0.9) | -18.1 (+0.7) | 0.036 s |
| `QD_Swish_2` | -19.6 (-0.9) | -25.6 (-0.9) | -17.8 (+1.0) | 0.035 s |

## Instants

Pire écart : attaque 3 ms (QD_Sort_2 ressort), sommet de souffle 6 ms (QD_Roule sommet). Un instant tiré au hasard tomberait juste (à 5 ms) 9 fois sur 100.

| Fichier | Instants : demandé -> mesuré (s) |
|---|---|
| `QD_Sort_1` | poussoir 0.000 -> **0.000** ; ressort 0.025 -> **0.027** ; VERROU 0.055 -> **0.055** |
| `QD_Sort_2` | poussoir 0.000 -> **0.000** ; ressort 0.025 -> **0.028** ; VERROU 0.055 -> **0.055** |
| `QD_Sort_3` | poussoir 0.000 -> **0.000** ; ressort 0.025 -> **0.027** ; VERROU 0.055 -> **0.055** |
| `QD_Rentre_1` | poussoir 0.000 -> **0.000** ; ressort 0.030 -> **0.031** ; BUTEE 0.060 -> **0.060** |
| `QD_Rentre_2` | poussoir 0.000 -> **0.000** ; ressort 0.030 -> **0.031** ; BUTEE 0.060 -> **0.060** |
| `QD_Rentre_3` | poussoir 0.000 -> **0.000** ; ressort 0.030 -> **0.032** ; BUTEE 0.060 -> **0.060** |
| `QD_Swish_1` | sommet 0.040 -> **0.036** |
| `QD_Swish_2` | sommet 0.040 -> **0.035** |
| `QD_Roule` | sommet 0.120 -> **0.114** |
