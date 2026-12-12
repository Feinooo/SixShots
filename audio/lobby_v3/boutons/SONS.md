# Sons des BOUTONS du lobby (LOBBY v3) — synthèse : audio/lobby_v3/boutons_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Mesures faites DANS les .wav :
- **M400** = sonie momentanée maximale (pondération K, 400 ms glissantes, comme les LB_ du lobby : audio/lobby/SONS.md) :
  c'est la cible de niveau ; sonie = même pondération sur tout le fichier ;
- utile = durée jusqu'à -30 dB sous la crête ; départ = instant où l'enveloppe passe 10 % de sa crête (0 = réponse
  immédiate) ; attaque = montée 10 % -> 90 % (sous ~0,5 ms ça « claque », au-dessus de ~3 ms ça devient mou) ;
- centre = centre de gravité du spectre ; 2-5 kHz = la zone où l'oreille est la plus sensible (trop d'énergie là =
  son qui pique et qui fatigue) ; platitude = 0 son pur, 1 bruit (souffle, grésillement) ; richesse = nombre de
  tiers d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort (le « corps ») ; < 150 Hz = ce qu'un téléphone ne rend pas.
- Images (.png) : même échelle de temps pour tous (0,25 s sur toute la largeur ; repères 10 ms gris, 50 ms clairs,
  100 ms rouges) ; haut = enveloppe ; milieu = enveloppe en dB (0 à -60) ; bas = spectrogramme 0-12 kHz (ligne rouge
  9 kHz, orange 5,3 kHz = plafond du survol).

## Niveaux visés (M400)
- survol -26.0 ; onglet -21.5 ; retour -21.0 ; clic -18.0. Repères du lobby : LB_Roulette_Tic -27, LB_Fermer -25, LB_Ouvrir -24, LB_Refus -17, LB_Revele_Standard -15, LB_Achat -12. **Tous les BTN_ se jouent au même Volume que les LB_** (0,6 x volume des effets) : la hiérarchie est dans les fichiers.

## FAMILLE GARDÉE : BulleCristal (F5)

**En 3 phrases (pour le user)** :
1. Une petite bulle fait « plip » quand la souris passe sur un bouton et « bloop » (une note qui monte) quand on
   clique, avec une petite étincelle de la cloche du lobby par-dessus : ça sonne « récompense », sans jamais piquer.
2. Quand on passe sur plusieurs boutons à la suite, les « plip » montent comme un xylophone (ré mi fa# la si) puis
   redescendent ; après 0,6 s sans survol ils repartent du début : on a envie de jouer avec.
3. Les 3 clics sont presque pareils (seule l'étincelle change de note) et le survol est 8 dB plus doux que le clic :
   on peut l'entendre 200 fois sans se lasser.

**Pourquoi pas les autres (mesures des essais, même sonie M400 pour tous)** :
- F2 Cristal : son clic met 91 % de son énergie entre 2 et 5 kHz (là où l'oreille est la plus sensible : ça pique
  et ça fatigue) et son survol attaque en 0,4 ms (un « tic » sec). Écarté.
- F3 Bois : très doux (attaque 2,4 ms) mais pauvre (richesse 3-4), rien ne monte, et la note principale du clic
  n'arrive qu'à 28 ms (petite note avant) : gentil, pas « dopamine ».
- F4 Gomme : bons chiffres, mais c'est un « boup » de synthé avec un petit poids grave : loin des cloches du lobby
  (les LB_ sont tous en cloches de cristal en ré majeur), et le grave ne passe pas sur un téléphone.
- F1 Bulle : la plus douce (2-5 kHz <= 1,5 %, centre ~1 000 Hz) mais un peu terne : un « plip » d'eau sans éclat.
- **F5 BulleCristal** garde la douceur de la bulle (survol : 3 % entre 2 et 5 kHz, platitude 0 = aucun souffle,
  attaque 0,8 ms = net mais rond, durée utile 55-62 ms) et ajoute l'éclat de la cloche du lobby (clic : 12,5 % entre
  2 et 5 kHz pour l'étincelle ré, 2 % pour la et fa#), la note qui MONTE (le sentiment de « gagné ») et le même
  timbre que les LB_ : les boutons font partie de la même famille que les caisses et les récompenses.
- Si le user préfère une autre famille : relancer le script avec `--famille Bulle` (ou Cristal, Bois, Gomme) puis
  renvoyer les BTN_*.wav ; le module ne change pas.

## Fichiers à envoyer (audio/lobby_v3/boutons/)

- **BTN_Survol_1.wav** (Survol, variante 1) : 0.095 s (utile 0.062) | crête -6.9 | RMS -20.7 | **M400 -26.0** | sonie -19.8 | centre 1130 Hz | 2-5 kHz 3.0 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 5 | départ 0.20 ms | attaque 0.84 ms
- **BTN_Survol_2.wav** (Survol, variante 2) : 0.095 s (utile 0.055) | crête -6.7 | RMS -20.7 | **M400 -26.0** | sonie -19.8 | centre 1135 Hz | 2-5 kHz 3.2 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 5 | départ 0.20 ms | attaque 0.84 ms
- **BTN_Clic_1.wav** (Clic, étincelle D7) : 0.240 s (utile 0.179) | crête -3.8 | RMS -16.9 | **M400 -18.0** | sonie -15.8 | centre 1242 Hz | 2-5 kHz 12.5 % | > 5,3 kHz 0.08 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.001 | richesse 7 | départ 0.57 ms | attaque 1.27 ms
- **BTN_Clic_2.wav** (Clic, étincelle A6) : 0.240 s (utile 0.160) | crête -3.5 | RMS -16.8 | **M400 -18.0** | sonie -15.8 | centre 1161 Hz | 2-5 kHz 1.9 % | > 5,3 kHz 0.13 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.001 | richesse 7 | départ 0.57 ms | attaque 1.27 ms
- **BTN_Clic_3.wav** (Clic, étincelle F#6) : 0.240 s (utile 0.205) | crête -3.8 | RMS -16.8 | **M400 -18.0** | sonie -15.8 | centre 1140 Hz | 2-5 kHz 1.9 % | > 5,3 kHz 0.01 % | > 8 kHz 0.001 % | < 150 Hz 0.00 % | platitude 0.001 | richesse 8 | départ 0.57 ms | attaque 1.29 ms
- **BTN_Onglet_1.wav** (Onglet) : 0.150 s (utile 0.123) | crête -6.1 | RMS -17.7 | **M400 -21.5** | sonie -17.2 | centre 858 Hz | 2-5 kHz 0.2 % | > 5,3 kHz 0.04 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 6 | départ 0.39 ms | attaque 1.47 ms
- **BTN_Retour_1.wav** (Retour) : 0.200 s (utile 0.169) | crête -6.4 | RMS -18.7 | **M400 -21.0** | sonie -18.0 | centre 990 Hz | 2-5 kHz 1.4 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 7 | départ 0.66 ms | attaque 1.02 ms

## Glissando du survol (PlaybackSpeed en jeu, BTN_Survol_1)

Pas (demi-tons) | vitesse | M400 | durée | > 9 kHz | correction de volume pour garder la même sonie
---|---|---|---|---|---
0 | 1.0000 | -26.0 | 0.095 s | 0.000 % | +0.0 dB (x 1.000)
2 | 1.1225 | -26.3 | 0.085 s | 0.000 % | +0.3 dB (x 1.035)
4 | 1.2599 | -26.6 | 0.075 s | 0.000 % | +0.6 dB (x 1.069)
7 | 1.4983 | -27.0 | 0.063 s | 0.000 % | +1.0 dB (x 1.122)
9 | 1.6818 | -27.3 | 0.056 s | 0.000 % | +1.3 dB (x 1.160)

## Rafales (plusieurs sons de suite, comme en jeu)

- 8 survols en 0,7 s (balayage de la barre du bas, glissando aller-retour, volume corrigé) : crête -5.7 dBFS ; M400 -19.7
- 8 survols au plus serré (un toutes les 45 ms, anti-rafale), SANS adoucir : crête -5.7 dBFS ; M400 -17.0
- 8 survols au plus serré, AVEC le jeu (x 0.75 quand le survol d'avant a moins de 90 ms) : crête -6.9 dBFS ; M400 -19.1
- 5 clics à 0,15 s (les 3 variantes) : crête -3.2 dBFS ; M400 -13.2
- survol puis clic 0,25 s après (le geste normal) : crête -3.8 dBFS ; M400 -17.4

## Les 5 familles essayées (audio/lobby_v3/boutons/essais/, variante 1 ; planche_familles.png = une ligne
par famille F1..F5, colonnes survol / clic / onglet / retour)

### F1 Bulle : bulle d'eau stylisée : « plip » au survol, « bloop » qui monte + 2e petite bulle au clic
- Survol : 0.095 s (utile 0.056) | crête -7.3 | RMS -20.7 | **M400 -26.0** | sonie -19.8 | centre 1103 Hz | 2-5 kHz 0.6 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 5 | départ 0.20 ms | attaque 0.79 ms
- Clic : 0.240 s (utile 0.173) | crête -4.3 | RMS -16.5 | **M400 -18.0** | sonie -15.8 | centre 1009 Hz | 2-5 kHz 1.1 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.01 % | platitude 0.000 | richesse 9 | départ 0.39 ms | attaque 2.77 ms
- Onglet : 0.150 s (utile 0.125) | crête -5.9 | RMS -17.7 | **M400 -21.5** | sonie -17.2 | centre 821 Hz | 2-5 kHz 0.1 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 6 | départ 0.41 ms | attaque 1.45 ms
- Retour : 0.200 s (utile 0.147) | crête -6.0 | RMS -18.7 | **M400 -21.0** | sonie -18.0 | centre 992 Hz | 2-5 kHz 1.5 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 7 | départ 0.45 ms | attaque 1.20 ms

### F2 Cristal : petite cloche de verre : « tic » cristallin au survol, « pi-ling » à deux notes au clic
- Survol : 0.095 s (utile 0.064) | crête -8.4 | RMS -20.9 | **M400 -26.0** | sonie -19.8 | centre 1186 Hz | 2-5 kHz 0.7 % | > 5,3 kHz 0.00 % | > 8 kHz 0.001 % | < 150 Hz 0.03 % | platitude 0.001 | richesse 4 | départ 0.00 ms | attaque 0.39 ms
- Clic : 0.240 s (utile 0.214) | crête -5.3 | RMS -18.1 | **M400 -18.0** | sonie -15.8 | centre 2347 Hz | 2-5 kHz 91.5 % | > 5,3 kHz 0.94 % | > 8 kHz 0.002 % | < 150 Hz 0.00 % | platitude 0.004 | richesse 5 | départ 0.02 ms | attaque 28.23 ms
- Onglet : 0.150 s (utile 0.124) | crête -2.0 | RMS -18.9 | **M400 -21.6** | sonie -17.3 | centre 1682 Hz | 2-5 kHz 8.0 % | > 5,3 kHz 0.18 % | > 8 kHz 0.054 % | < 150 Hz 0.03 % | platitude 0.014 | richesse 7 | départ 0.00 ms | attaque 0.32 ms
- Retour : 0.220 s (utile 0.200) | crête -8.1 | RMS -19.7 | **M400 -21.0** | sonie -18.4 | centre 1346 Hz | 2-5 kHz 1.1 % | > 5,3 kHz 0.26 % | > 8 kHz 0.001 % | < 150 Hz 0.01 % | platitude 0.003 | richesse 4 | départ 0.00 ms | attaque 0.45 ms

### F3 Bois : marimba feutré : « tok » au survol, « pl-ong » + lame de boîte à musique au clic
- Survol : 0.095 s (utile 0.073) | crête -8.6 | RMS -20.8 | **M400 -26.0** | sonie -19.8 | centre 1198 Hz | 2-5 kHz 0.7 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 3 | départ 0.14 ms | attaque 2.36 ms
- Clic : 0.240 s (utile 0.220) | crête -4.0 | RMS -16.9 | **M400 -18.0** | sonie -15.8 | centre 1226 Hz | 2-5 kHz 4.8 % | > 5,3 kHz 0.00 % | > 8 kHz 0.001 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 4 | départ 0.57 ms | attaque 28.75 ms
- Onglet : 0.150 s (utile 0.131) | crête -6.3 | RMS -17.6 | **M400 -21.5** | sonie -17.3 | centre 774 Hz | 2-5 kHz 1.6 % | > 5,3 kHz 0.01 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 3 | départ 0.16 ms | attaque 2.83 ms
- Retour : 0.220 s (utile 0.200) | crête -6.9 | RMS -18.7 | **M400 -21.0** | sonie -18.4 | centre 749 Hz | 2-5 kHz 1.9 % | > 5,3 kHz 0.01 % | > 8 kHz 0.002 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 5 | départ 0.11 ms | attaque 3.49 ms

### F4 Gomme : synthé doux : « pop » feutré au survol, « boup » FM qui s'arrondit + petit poids grave au clic
- Survol : 0.085 s (utile 0.050) | crête -4.9 | RMS -20.1 | **M400 -26.0** | sonie -19.3 | centre 1061 Hz | 2-5 kHz 2.0 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.02 % | platitude 0.000 | richesse 8 | départ 0.16 ms | attaque 0.79 ms
- Clic : 0.220 s (utile 0.185) | crête -3.0 | RMS -16.4 | **M400 -18.0** | sonie -15.4 | centre 1142 Hz | 2-5 kHz 3.2 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.71 % | platitude 0.000 | richesse 6 | départ 0.77 ms | attaque 0.84 ms
- Onglet : 0.140 s (utile 0.114) | crête -5.9 | RMS -18.0 | **M400 -21.5** | sonie -16.9 | centre 1160 Hz | 2-5 kHz 3.1 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 4 | départ 0.66 ms | attaque 1.43 ms
- Retour : 0.200 s (utile 0.172) | crête -5.9 | RMS -18.8 | **M400 -21.0** | sonie -18.0 | centre 1046 Hz | 2-5 kHz 4.7 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.38 % | platitude 0.000 | richesse 5 | départ 0.50 ms | attaque 1.18 ms

### F5 BulleCristal : la bulle (le « bloop » rond qui monte) + l'étincelle de la cloche du lobby
- Survol : 0.095 s (utile 0.062) | crête -6.9 | RMS -20.7 | **M400 -26.0** | sonie -19.8 | centre 1130 Hz | 2-5 kHz 3.0 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 5 | départ 0.20 ms | attaque 0.84 ms
- Clic : 0.240 s (utile 0.179) | crête -3.8 | RMS -16.9 | **M400 -18.0** | sonie -15.8 | centre 1242 Hz | 2-5 kHz 12.5 % | > 5,3 kHz 0.08 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.001 | richesse 7 | départ 0.57 ms | attaque 1.27 ms
- Onglet : 0.150 s (utile 0.123) | crête -6.1 | RMS -17.7 | **M400 -21.5** | sonie -17.2 | centre 858 Hz | 2-5 kHz 0.2 % | > 5,3 kHz 0.04 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 6 | départ 0.39 ms | attaque 1.47 ms
- Retour : 0.200 s (utile 0.169) | crête -6.4 | RMS -18.7 | **M400 -21.0** | sonie -18.0 | centre 990 Hz | 2-5 kHz 1.4 % | > 5,3 kHz 0.00 % | > 8 kHz 0.000 % | < 150 Hz 0.00 % | platitude 0.000 | richesse 7 | départ 0.66 ms | attaque 1.02 ms
