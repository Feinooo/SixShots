# Sons du WINGBEAT (id interne : Monarch)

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
| `MN_Sortie` | 0.75 s | -1.5 | -25.6 | -24.2 | -16.1 | 0.21 % | 21 % | **0.91** | -17.0 |
| `MN_Swish_1` | 0.40 s | -3.0 | -23.1 | -22.8 | -16.8 | 4.66 % | 2 % | **0.72** | -19.6 |
| `MN_Swish_2` | 0.40 s | -3.0 | -24.5 | -24.2 | -18.2 | 4.66 % | 2 % | **0.85** | -19.6 |
| `MN_Retour_1` | 0.15 s | -1.5 | -21.0 | -20.2 | -18.4 | 0.07 % | 10 % | **0.47** | -25.0 |
| `MN_Retour_2` | 0.15 s | -1.5 | -21.2 | -20.4 | -18.6 | 0.08 % | 12 % | **0.48** | -25.0 |
| `MN_InspectA` | 2.10 s | -1.5 | -27.3 | -26.5 | -16.5 | 0.12 % | 11 % | **0.80** | -18.5 |
| `MN_InspectB` | 2.38 s | -1.5 | -26.0 | -25.2 | -16.7 | 0.12 % | 11 % | **0.81** | -18.5 |
| `MN_AttenteA` | 0.95 s | -1.5 | -25.5 | -24.2 | -17.2 | 0.07 % | 9 % | **0.26** | -28.9 |
| `MN_AttenteB` | 1.15 s | -1.5 | -24.9 | -24.1 | -16.4 | 0.09 % | 11 % | **0.23** | -29.1 |
| `MN_Kill_1` | 0.60 s | -4.9 | -19.0 | -19.3 | -13.1 | 0.00 % | 0 % | **0.85** | -19.0 (400 ms) |
| `MN_Kill_2` | 0.68 s | -3.0 | -18.6 | -18.9 | -12.8 | 0.00 % | 1 % | **0.85** | -18.1 (400 ms) |
| `MN_Kill_3` | 0.75 s | -2.8 | -18.3 | -18.5 | -11.9 | 0.00 % | 1 % | **0.85** | -17.3 (400 ms) |
| `MN_Kill_4` | 0.82 s | -2.4 | -18.0 | -18.2 | -11.8 | 0.01 % | 1 % | **0.85** | -16.6 (400 ms) |
| `MN_Kill_5` | 0.90 s | -2.5 | -17.6 | -17.7 | -10.9 | 0.00 % | 2 % | **0.85** | -16.0 (400 ms) |
| `MN_Finisher` | 2.60 s | -1.0 | -20.2 | -20.7 | -11.1 | 0.00 % | 0 % | **1.35** | -10.4 (400 ms) |

Quand les lancer : `MN_Sortie` à 0,000 s de la sortie ; `MN_InspectA` à 0,000 s de l'inspection A ; `MN_InspectB` à 0,000 s de l'inspection B ; `MN_AttenteA` à 0,000 s de l'attente A ; `MN_AttenteB` à 0,000 s de l'attente B ; `MN_Swish_1` à 0,187 s du coup 1 ; `MN_Swish_2` à 0,189 s du coup 2 ; `MN_Retour_1` à 0,670 s du coup 1 ; `MN_Retour_2` à 0,660 s du coup 2 ; `MN_Finisher` à 0,000 s du finisher (l'instant du kill) ; `MN_Kill_1` à `_5` en même temps que le kill commun, rang = kills de la série (5 et plus : le 5).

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
| `MN_Swish_1` | -19.6 (-0.9) | -25.6 (-0.9) | -17.8 (+1.0) | 0.036 s |
| `MN_Swish_2` | -19.6 (-0.9) | -25.6 (-0.9) | -17.8 (+1.0) | 0.042 s |

## Kill : la somme des deux fichiers

| Mélange réel | Crête du kill seul | Crête de la somme | Sonie kill (400 ms) | Sonie signature | Écart | La note ressort de | Le kill garde (choc / anneau) |
|---|---|---|---|---|---|---|---|
| kill commun + `MN_Kill_1` | 0.58 | 0.58 | -12.0 | -20.9 | -8.9 dB | 48 dB | 76 / 32 dB |
| kill commun + `MN_Kill_2` | 0.58 | 0.58 | -12.0 | -20.0 | -8.0 dB | 52 dB | 82 / 20 dB |
| kill commun + `MN_Kill_3` | 0.58 | 0.58 | -12.0 | -19.2 | -7.2 dB | 52 dB | 80 / 25 dB |
| kill commun + `MN_Kill_4` | 0.58 | 0.58 | -12.0 | -18.5 | -6.5 dB | 56 dB | 78 / 21 dB |
| kill commun + `MN_Kill_5` | 0.58 | 0.58 | -12.0 | -17.9 | -5.9 dB | 46 dB | 79 / 18 dB |

Tout ensemble (kill commun + `MN_Kill_5` + `MN_Finisher`, réglage 0,8) : crête 0.58 dBFS, soit celle du kill commun seul ; au flap -0.33 dBFS ; dans le silence (1.00 à 1.50 s) le plus fort échantillon vaut 0.

## Instants

Pire écart : attaque 2 ms (MN_InspectA pose), sommet de souffle 12 ms (MN_Finisher lame). Un instant tiré au hasard tomberait juste (à 5 ms) 4 fois sur 100.

contacts.json : 30 contacts sur 30 à 5 ms près.

| Fichier | Instants : demandé -> mesuré (s) |
|---|---|
| `MN_Sortie` | depart 0.020 -> **0.026** ; aile1 0.240 -> **0.233** ; aile2 0.335 -> **0.332** ; tic 0.400 -> **0.400** ; avant_CLAC 0.555 -> **0.554** ; CLAC 0.570 -> **0.570** ; paume 0.630 -> **0.630** |
| `MN_Swish_1` | sommet 0.040 -> **0.036** |
| `MN_Swish_2` | sommet 0.040 -> **0.042** |
| `MN_Retour_1` | tic 0.000 -> **0.000** |
| `MN_Retour_2` | tic 0.000 -> **0.000** |
| `MN_InspectA` | tic 0.300 -> **0.300** ; aile 0.610 -> **0.608** ; avant_ferme 0.885 -> **0.885** ; ferme 0.900 -> **0.900** ; souffle 1.060 -> **1.052** ; pose 1.220 -> **1.222** ; avant_CLAC 1.555 -> **1.555** ; CLAC 1.580 -> **1.580** ; tinte 1.720 -> **1.720** ; paume 1.950 -> **1.951** |
| `MN_InspectB` | tic 0.260 -> **0.260** ; ferme1 0.420 -> **0.420** ; fremit1 0.650 -> **0.649** ; touche1 0.690 -> **0.690** ; fremit2 0.760 -> **0.759** ; touche2 0.800 -> **0.800** ; aile 1.050 -> **1.048** ; avant_clac 1.305 -> **1.305** ; clac 1.320 -> **1.320** ; tic2 1.480 -> **1.480** ; ferme2 1.640 -> **1.640** ; CLAC 1.860 -> **1.859** ; paume 2.230 -> **2.231** |
| `MN_AttenteA` | tic1 0.460 -> **0.460** ; tic2 0.860 -> **0.860** |
| `MN_AttenteB` | tic1 0.420 -> **0.420** ; tic2 1.080 -> **1.080** |
| `MN_Kill_1` | notes 1 0.110 -> **0.111** |
| `MN_Kill_2` | notes 1 0.110 -> **0.111** ; notes 2 0.190 -> **0.191** |
| `MN_Kill_3` | notes 1 0.110 -> **0.111** ; notes 2 0.185 -> **0.185** ; notes 3 0.260 -> **0.261** |
| `MN_Kill_4` | notes 1 0.110 -> **0.111** ; notes 2 0.180 -> **0.180** ; notes 3 0.250 -> **0.251** ; notes 4 0.325 -> **0.326** |
| `MN_Kill_5` | notes 1 0.110 -> **0.111** ; notes 2 0.175 -> **0.175** ; notes 3 0.240 -> **0.240** ; notes 4 0.305 -> **0.305** ; notes 5 0.380 -> **0.381** |
| `MN_Finisher` | lame 0.500 -> **0.512** ; cloche 0.500 -> **0.501** ; ailes 1 0.550 -> **0.547** ; ailes 2 0.700 -> **0.698** ; ailes 3 0.850 -> **0.848** ; pose 0.950 -> **0.950** ; FLAP 1.500 -> **1.501** |
