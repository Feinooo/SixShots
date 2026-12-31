# Sons du BIG CATCH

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
| `BC_Sortie` | 0.75 s | -1.5 | -22.8 | -22.6 | -16.1 | 0.09 % | 7 % | **0.90** | -17.0 |
| `BC_Sortie_b` | 0.75 s | -1.5 | -22.9 | -22.7 | -16.0 | 0.09 % | 7 % | **0.89** | -17.0 |
| `BC_Swish_1` | 0.35 s | -3.0 | -24.5 | -23.4 | -18.0 | 7.83 % | 2 % | **0.85** | -19.4 |
| `BC_Swish_2` | 0.35 s | -3.0 | -22.4 | -21.7 | -16.2 | 4.75 % | 2 % | **0.69** | -19.4 |
| `BC_Inspect` | 1.80 s | -1.5 | -23.0 | -22.6 | -15.5 | 0.09 % | 10 % | **0.71** | -18.5 |
| `BC_AttenteA` | 1.10 s | -1.5 | -26.9 | -26.3 | -21.2 | 0.19 % | 10 % | **0.41** | -28.9 |
| `BC_AttenteB` | 1.30 s | -1.5 | -20.6 | -19.6 | -14.8 | 0.20 % | 20 % | **0.19** | -29.2 |
| `BC_Finisher` | 1.60 s | -1.2 | -15.5 | -15.4 | -8.4 | 0.03 % | 5 % | **1.10** | -10.0 (400 ms) |

Quand les lancer : tout à 0,000 s du geste (ou du finisher), sauf `BC_Swish_1` à 0,187 s du coup 1 et `BC_Swish_2` à 0,189 s du coup 2.
Sortie : `BC_Sortie` (avec la goutte) une fois sur trois, `BC_Sortie_b` deux fois sur trois. Son de kill : le commun, sans rien de plus.

Acuité (1 = rond, 3 = perçant ; coup du Classic 2,36, sortie du Classic 3,69) : `BC_Sortie` 1.26 ; `BC_Sortie_b` 1.06 ; `BC_Swish_1` 2.46 ; `BC_Swish_2` 2.29 ; `BC_Inspect` 1.24 ; `BC_AttenteA` 1.21 ; `BC_AttenteB` 0.90 ; `BC_Finisher` 0.69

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
| `BC_Swish_1` | -19.4 (-0.7) | -25.4 (-0.7) | -18.4 (+0.4) | 0.036 s |
| `BC_Swish_2` | -19.4 (-0.7) | -25.5 (-0.8) | -17.8 (+1.0) | 0.036 s |

## Le finisher avec le kill commun

Kill commun + `BC_Finisher`, réglage des effets 0,8 : crête de la somme 0.58 dBFS, celle du kill commun seul 0.58 dBFS ; après 0,30 s, crête -1.79 dBFS.
Au moment du kill (0,04 à 0,30 s), le finisher est 98 dB sous le kill commun : il ne le touche pas. Le trou avant le ploc (0,980 à 0,996 s) est 87 dB sous le ploc.
Contre le finisher commun du couteau (réglage à 1) : sonie 400 ms -10.0 contre -9.4, sonie 100 ms -7.6 contre -6.5.

## Le moulinet : les clics suivent l'angle

Une dent tous les 24 degrés, au milieu d'un creux au repos : les petits dépassements d'après l'arrêt ne cliquent pas.

| Fichier | Clés T prises dans | Clics | Du premier au dernier | Cadence (clics/s) | Retrouvés à l'aveugle, à 3 ms près | Pire écart | Au hasard |
|---|---|---|---|---|---|---|---|
| `BC_Sortie` | direction artistique | 19 | 0.012 à 0.390 s | 21 à 50 | 19 sur 19 | 0.5 ms | 28 % |
| `BC_Inspect` | direction artistique | 60 | 0.163 à 1.592 s | 16 à 60 | 60 sur 60 | 0.5 ms | 24 % |
| `BC_AttenteA` | direction artistique | 4 | 0.228 à 0.895 s | 6 à 12 | 4 sur 4 | 0.4 ms | 5 % |
| `BC_AttenteB` | direction artistique | 15 | 0.272 à 1.068 s | 9 à 22 | 15 sur 15 | 0.5 ms | 13 % |
| `BC_Finisher` | direction artistique | 22 | 0.634 à 0.962 s | 36 à 95 | 20 sur 22 | 1.9 ms | 36 % |
| `BC_Sortie_b` | direction artistique | 19 | 0.012 à 0.390 s | 21 à 50 | 19 sur 19 | 0.5 ms | 28 % |

## Instants

Pire écart : attaque 1 ms (BC_Sortie choc), sommet de souffle 12 ms (BC_Finisher souffle_fil). Un instant tiré au hasard tomberait juste (à 5 ms) 17 fois sur 100.

contacts.json n'existe pas encore (ou ne dit rien de ces sons) : instants de la direction artistique.

| Fichier | Instants : demandé -> mesuré (s) |
|---|---|
| `BC_Sortie` | ARRET 0.400 -> **0.400** ; choc 0.490 -> **0.490** ; goutte 0.640 -> **0.640** |
| `BC_Sortie_b` | ARRET 0.400 -> **0.400** ; choc 0.490 -> **0.490** |
| `BC_Swish_1` | sommet 0.040 -> **0.036** |
| `BC_Swish_2` | sommet 0.040 -> **0.036** |
| `BC_Inspect` | ARRET1 0.800 -> **0.800** ; ARRET2 1.600 -> **1.600** ; choc 1.720 -> **1.720** |
| `BC_AttenteA` |  |
| `BC_AttenteB` | ARRET 1.180 -> **1.180** |
| `BC_Finisher` | souffle_fil 0.400 -> **0.388** ; TWANG 0.500 -> **0.500** ; PLOC 1.000 -> **1.000** ; gouttes 1 1.170 -> **1.170** ; gouttes 2 1.290 -> **1.290** ; gouttes 3 1.440 -> **1.440** |
