# Sons du Sheriff « MOSQUITO » : audio/moustique/moustique_sons.py

Mono 44,1 kHz 16 bits, faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a écoutés.**
Instants en secondes depuis le début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini de deux façons : « à
l'aveugle » (détecteur du Dawnlotus, qui ne connaît pas les instants demandés, mêmes réglages partout, lit ~2 ms trop tôt ; on prend
l'attaque la plus proche) et « dans sa bande » (bs.attaque, ne cherche qu'à ±10-15 ms : écart borné d'avance, à ne pas prendre comme
preuve). Zones : début / maximum / fin de l'énergie (seuil 25 %) à l'intérieur de la fenêtre demandée. « Repère interne » = pas un moment
du contrat. Sonie = pondération K simplifiée (comme les autres skins) ; s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ;
richesse = tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort (sur 16) : elle plafonne ; surface sonore = trames de 50 ms x tiers
d'octave (100 Hz-9 kHz) au-dessus de -50 dBFS, en secondes de spectre plein.

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| durée (s) | 0.7 | 0.8 | 1.0 | 1.3 | 2.2 |
| crête (dBFS) | -3.4 | -2.4 | -1.8 | -1.4 | -1.0 |
| RMS (dBFS) | -16.2 | -15.0 | -13.5 | -13.0 | -12.6 |
| sonie s400 | -13.7 | -12.2 | -10.8 | -10.3 | -8.9 |
| sonie, pointe | -13.7 | -12.2 | -10.8 | -10.3 | -8.9 |
| sonie du fichier | -16.1 | -14.8 | -13.4 | -12.9 | -12.6 |
| énergie totale (dB) | -17.7 | -15.9 | -13.5 | -11.8 | -9.2 |
| richesse (/16) | 15 | 15 | 15 | 15 | 15 |
| surface sonore (s de spectre plein) | 0.36 | 0.50 | 0.57 | 0.90 | 1.67 |
| Reckoning, s400 | -13.3 | -11.8 | -10.4 | -10.2 | -8.7 |

## Pour caler et équilibrer
- **Tir** : lancer la détonation, MQ_Tir_Couche et MQ_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation normalisée : même
  Volume que la détonation. La mécanique : même Volume que les autres *_Tir_Meca.
- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).
- **Finishers, gestes** : même Volume que ceux du Reckoning et du Dawnlotus.

**Contrôle à l'aveugle** : 60 / 60 attaques du contrat à ±10 ms (pire écart 7 ms). Témoin : un instant pris au hasard tomberait à ±10 ms d'une
attaque dans 40 % des cas (sons denses : jusqu'à 56 %).

**Moustique agaçant** (contrat §5 : rien de tenu plus de 0,5 s entre 300 et 800 Hz qui dépasse le reste de 6 dB) : pire cas 0.00 s, pire écart instantané +4.8 dB (MQ_Kill_3). Battement d'ailes le plus long : 0.39 s (MQ_Finisher).

## MQ_Tir_Couche.wav
- durée 0.70 s ; crête -8.2 dBFS ; RMS -25.4 dBFS (150 premières ms -18.9) ; sonie -25.1 (s400 -22.7, pointe -22.7) ; richesse 16 ; centre 770 Hz ; < 200 Hz 23 % ; > 8 kHz 0.02 % ; > 10 kHz 0.000 %
- référence de niveau : 8 dB sous une détonation normalisée : WF / RQ / HQ / DL / RK_Tir_Couche (RMS150 -18,9 / -19,0 / -18,9 / -18,9 / -18,9)
- Se pose SOUS la détonation : le dard (claquement fin + grave court), un éclat de verre très bref, un froissement d'ailes grave qui retombe.
  - le dard frappe (poser la détonation ici) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -8.2 dBFS
  - éclat de verre : demandé 0.02 -> 0.12 s ; dans cette fenêtre (1700-8000 Hz) : début 0.02, max 0.03, fin 0.09 s
  - froissement d'ailes grave qui retombe : demandé 0.05 -> 0.30 s ; dans cette fenêtre (150-1200 Hz) : début 0.05, max 0.13, fin 0.22 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -3.7 dB) ; raie fixe qui dépasse ses voisines : 0.05 s ; battement continu : 0.23 s

## MQ_Tir_Meca.wav
- durée 0.20 s ; crête -1.0 dBFS ; RMS -18.3 dBFS (150 premières ms -17.1) ; sonie -17.8 (s400 -17.8, pointe -17.8) ; richesse 16 ; centre 998 Hz ; < 200 Hz 45 % ; > 8 kHz 0.01 % ; > 10 kHz 0.001 %
- référence de niveau : WF / RQ / HQ / DL / RK_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1 / -17,3 / -17,1)
- Le chien s'abat et le barillet indexe (2,5 ms) : acier noir, rubis, coque laquée ; à 0,120 le chien se réarme.
  - mécanique fine : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.0 dBFS
  - le chien se réarme : **0.118** à l'aveugle (demandé 0.120, écart -2 ms) ; 0.121 dans sa bande ; crête locale -3.4 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -7.7 dB) ; raie fixe qui dépasse ses voisines : 0.05 s ; battement continu : 0.13 s

## MQ_Vide.wav
- durée 0.32 s ; crête -3.5 dBFS ; RMS -23.5 dBFS (150 premières ms -20.2) ; sonie -22.6 (s400 -22.6, pointe -22.6) ; richesse 14 ; centre 1255 Hz ; < 200 Hz 0 % ; > 8 kHz 0.04 % ; > 10 kHz 0.001 %
- référence de niveau : WF / RQ / DL / RK_Vide (RMS150 -20,2)
- Clic sec et creux (la chambre vide répond), puis une ampoule vide tinte à peine.
  - clic sec et creux : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -3.5 dBFS
  - le verre vide tinte à peine : **0.057** à l'aveugle (demandé 0.060, écart -3 ms) ; 0.060 dans sa bande ; crête locale -13.9 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +3.3 dB) ; raie fixe qui dépasse ses voisines : 0.06 s ; battement continu : 0.08 s

## MQ_Sortie.wav
- durée 0.85 s ; crête -3.0 dBFS ; RMS -20.2 dBFS (150 premières ms -27.5) ; sonie -19.8 (s400 -24.0, pointe -16.9) ; richesse 15 ; centre 841 Hz ; < 200 Hz 18 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / DL / RK_Sortie (sonie -19,9 / -19,8 / -19,8 / -19,8)
- Deux vagues d'air et de soie (courbe en S), choc plein en main, les ailes s'ouvrent et se ferment d'un seul souffle, chien armé, deux ampoules répondent tout bas.
  - glissement souple (air et soie) : demandé 0.00 -> 0.34 s ; dans cette fenêtre (250-3000 Hz) : début 0.08, max 0.28, fin 0.33 s
  - calée en main : **0.398** à l'aveugle (demandé 0.400, écart -2 ms) ; 0.400 dans sa bande ; crête locale -3.0 dBFS
  - les ailes s'ouvrent : **0.398** à l'aveugle (demandé 0.420, écart -22 ms) ; 0.410 dans sa bande [repère interne] ; crête locale -6.7 dBFS
  - ailes : un seul souffle : demandé 0.42 -> 0.66 s ; dans cette fenêtre (200-1500 Hz) : début 0.42, max 0.51, fin 0.65 s
  - chien armé : **0.499** à l'aveugle (demandé 0.500, écart -1 ms) ; 0.500 dans sa bande ; crête locale -3.3 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -4.7 dB) ; raie fixe qui dépasse ses voisines : 0.08 s ; battement continu : 0.14 s

## MQ_Recharge.wav
- durée 2.00 s ; crête -3.2 dBFS ; RMS -23.4 dBFS (150 premières ms -27.2) ; sonie -22.7 (s400 -27.3, pointe -18.5) ; richesse 16 ; centre 1111 Hz ; < 200 Hz 28 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / DL / RK_Recharge (sonie -22,8 / -22,6 / -22,7 / -22,6)
- Loquet fin, les douilles s'évaporent (brume + six verres qui descendent), six perles de sérum qui montent et six ampoules (ré b mi b fa sol b la b si b), CLAC, frisson d'ailes, chien armé, un battement de cœur.
  - loquet fin, le barillet bascule : **0.098** à l'aveugle (demandé 0.100, écart -2 ms) ; 0.100 dans sa bande ; crête locale -7.4 dBFS
  - les douilles s'évaporent : **0.359** à l'aveugle (demandé 0.360, écart -1 ms) ; 0.363 dans sa bande ; crête locale -12.7 dBFS
  - brume et verre fin : demandé 0.36 -> 0.60 s ; dans cette fenêtre (700-6000 Hz) : début 0.36, max 0.37, fin 0.51 s
  - ampoule 1 (Db6) : **0.799** à l'aveugle (demandé 0.800, écart -1 ms) ; 0.801 dans sa bande ; crête locale -9.4 dBFS
  - ampoule 2 (Eb6) : **0.898** à l'aveugle (demandé 0.900, écart -2 ms) ; 0.902 dans sa bande ; crête locale -7.3 dBFS
  - ampoule 3 (F6) : **0.998** à l'aveugle (demandé 1.000, écart -2 ms) ; 1.001 dans sa bande ; crête locale -8.1 dBFS
  - ampoule 4 (Gb6) : **1.098** à l'aveugle (demandé 1.100, écart -2 ms) ; 1.100 dans sa bande ; crête locale -8.0 dBFS
  - ampoule 5 (Ab6) : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.200 dans sa bande ; crête locale -7.3 dBFS
  - ampoule 6 (Bb6) : **1.298** à l'aveugle (demandé 1.300, écart -2 ms) ; 1.300 dans sa bande ; crête locale -7.2 dBFS
  - CLAC du barillet : **1.358** à l'aveugle (demandé 1.360, écart -2 ms) ; 1.360 dans sa bande ; crête locale -3.2 dBFS
  - frisson d'ailes : **1.501** à l'aveugle (demandé 1.500, écart +1 ms) ; 1.503 dans sa bande ; crête locale -12.8 dBFS
  - frisson d'ailes : demandé 1.50 -> 1.72 s ; dans cette fenêtre (200-1500 Hz) : début 1.51, max 1.55, fin 1.65 s
  - chien armé : **1.797** à l'aveugle (demandé 1.800, écart -3 ms) ; 1.800 dans sa bande ; crête locale -7.4 dBFS
  - un battement de cœur : prêt : **1.879** à l'aveugle (demandé 1.880, écart -1 ms) ; 1.887 dans sa bande ; crête locale -8.3 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -0.8 dB) ; raie fixe qui dépasse ses voisines : 0.14 s ; battement continu : 0.24 s

## MQ_Inspect.wav
- durée 4.40 s ; crête -3.5 dBFS ; RMS -19.8 dBFS (150 premières ms -26.7) ; sonie -18.9 (s400 -24.6, pointe -13.1) ; richesse 15 ; centre 1127 Hz ; < 200 Hz 8 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / WG / DL / RK_Inspect (sonie -18,9 / -19,0 / -18,8 / -19,0)
- Soie et métal, six crans qui ralentissent (chaque ampoule a la même note qu'à la recharge), grand déploiement des ailes + accord de verre si b ré b fa, trois insectes, les ailes se recouchent, la gorgée remonte le canon, tour du doigt, paume, dernier frisson, calée.
  - on lève l'arme (soie, métal) : demandé 0.00 -> 0.40 s ; dans cette fenêtre (250-3000 Hz) : début 0.05, max 0.17, fin 0.35 s
  - cran 1 + ampoule Db6 : **0.448** à l'aveugle (demandé 0.450, écart -2 ms) ; 0.450 dans sa bande ; crête locale -5.8 dBFS
  - cran 2 + ampoule Eb6 : **0.519** à l'aveugle (demandé 0.520, écart -1 ms) ; 0.522 dans sa bande [repère interne] ; crête locale -7.9 dBFS
  - cran 3 + ampoule F6 : **0.607** à l'aveugle (demandé 0.610, écart -3 ms) ; 0.610 dans sa bande [repère interne] ; crête locale -7.5 dBFS
  - cran 4 + ampoule Gb6 : **0.723** à l'aveugle (demandé 0.725, écart -2 ms) ; 0.725 dans sa bande [repère interne] ; crête locale -6.9 dBFS
  - cran 5 + ampoule Ab6 : **0.869** à l'aveugle (demandé 0.870, écart -1 ms) ; 0.870 dans sa bande [repère interne] ; crête locale -6.9 dBFS
  - cran 6 + ampoule Bb6 : **1.049** à l'aveugle (demandé 1.050, écart -1 ms) ; 1.050 dans sa bande ; crête locale -4.8 dBFS
  - LES AILES SE DÉPLOIENT : **1.199** à l'aveugle (demandé 1.200, écart -1 ms) ; 1.201 dans sa bande ; crête locale -10.2 dBFS
  - grand souffle soyeux : demandé 1.20 -> 1.50 s ; dans cette fenêtre (250-3000 Hz) : début 1.24, max 1.37, fin 1.50 s
  - petits passages d'insectes : demandé 1.30 -> 3.40 s ; dans cette fenêtre (600-4000 Hz) : début 1.30, max 1.37, fin 3.40 s
  - elles se recouchent : **2.046** à l'aveugle (demandé 2.050, écart -4 ms) ; 2.061 dans sa bande ; crête locale -8.0 dBFS
  - la gorgée remonte le canon : **2.201** à l'aveugle (demandé 2.200, écart +1 ms) ; 2.200 dans sa bande ; crête locale -10.0 dBFS
  - la gorgée remonte le canon : demandé 2.20 -> 2.80 s ; dans cette fenêtre (200-3000 Hz) : début 2.20, max 2.70, fin 2.80 s
  - elle arrive (verre) : **2.799** à l'aveugle (demandé 2.800, écart -1 ms) ; 2.800 dans sa bande ; crête locale -8.1 dBFS
  - un tour autour du doigt (souffle rond) : demandé 3.05 -> 3.55 s ; dans cette fenêtre (200-2500 Hz) : début 3.13, max 3.33, fin 3.55 s
  - cran de métal au milieu : **3.299** à l'aveugle (demandé 3.300, écart -1 ms) ; 3.300 dans sa bande ; crête locale -5.9 dBFS
  - l'arme revient dans la paume : **3.549** à l'aveugle (demandé 3.550, écart -1 ms) ; 3.554 dans sa bande ; crête locale -7.3 dBFS
  - dernier frisson : **3.743** à l'aveugle (demandé 3.750, écart -7 ms) ; 3.759 dans sa bande ; crête locale -10.4 dBFS
  - dernier frisson : demandé 3.75 -> 3.95 s ; dans cette fenêtre (200-1500 Hz) : début 3.75, max 3.81, fin 3.89 s
  - calée : **4.048** à l'aveugle (demandé 4.050, écart -2 ms) ; 4.050 dans sa bande ; crête locale -4.1 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +2.5 dB) ; raie fixe qui dépasse ses voisines : 0.15 s ; battement continu : 0.30 s

## MQ_Attente_Toilette.wav
- durée 2.30 s ; crête -4.1 dBFS ; RMS -21.4 dBFS (150 premières ms -37.6) ; sonie -20.8 (s400 -25.8, pointe -17.0) ; richesse 15 ; centre 1005 Hz ; < 200 Hz 16 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : DL_Attente_Libellule / RQ_Attente_Lame / RK_Attente_Balance (sonie -20,8 / -20,7 / -20,4)
- Pattes qui se frottent (six allers et retours de grains secs), deux frissons d'ailes, calée.
  - les pattes se frottent : **0.352** à l'aveugle (demandé 0.350, écart +2 ms) ; 0.356 dans sa bande ; crête locale -5.0 dBFS
  - chitine, petits grains secs : demandé 0.35 -> 0.90 s ; dans cette fenêtre (900-6000 Hz) : début 0.35, max 0.70, fin 0.83 s
  - frisson d'ailes 1 : **1.099** à l'aveugle (demandé 1.100, écart -1 ms) ; 1.101 dans sa bande ; crête locale -10.5 dBFS
  - frisson d'ailes 1 : demandé 1.10 -> 1.30 s ; dans cette fenêtre (200-1500 Hz) : début 1.11, max 1.16, fin 1.24 s
  - frisson d'ailes 2 : **1.549** à l'aveugle (demandé 1.550, écart -1 ms) ; 1.558 dans sa bande ; crête locale -6.1 dBFS
  - frisson d'ailes 2 : demandé 1.55 -> 1.80 s ; dans cette fenêtre (200-1500 Hz) : début 1.55, max 1.60, fin 1.73 s
  - calée : **1.998** à l'aveugle (demandé 2.000, écart -2 ms) ; 2.001 dans sa bande ; crête locale -4.6 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -3.0 dB) ; raie fixe qui dépasse ses voisines : 0.05 s ; battement continu : 0.28 s

## MQ_Attente_Visiteuse.wav
- durée 2.60 s ; crête -4.4 dBFS ; RMS -21.4 dBFS (150 premières ms -82.7) ; sonie -20.8 (s400 -33.7, pointe -16.0) ; richesse 16 ; centre 957 Hz ; < 200 Hz 17 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : DL_Attente_Libellule / RQ_Attente_Lame / RK_Attente_Balance (sonie -20,8 / -20,7 / -20,4)
- Un insecte approche en trois élans, se pose (tac de verre), bat des ailes, l'arme répond plus grave, il se dissout en étincelle.
  - un insecte approche, de loin à près : demandé 0.20 -> 0.85 s ; dans cette fenêtre (400-4000 Hz) : début 0.31, max 0.77, fin 0.83 s
  - il se pose (tac de verre) : **0.898** à l'aveugle (demandé 0.900, écart -2 ms) ; 0.900 dans sa bande ; crête locale -6.0 dBFS
  - il bat des ailes : **1.201** à l'aveugle (demandé 1.200, écart +1 ms) ; 1.205 dans sa bande ; crête locale -12.4 dBFS
  - il bat des ailes : demandé 1.20 -> 1.40 s ; dans cette fenêtre (500-4000 Hz) : début 1.20, max 1.25, fin 1.36 s
  - l'arme répond, plus grave : **1.451** à l'aveugle (demandé 1.450, écart +1 ms) ; 1.452 dans sa bande ; crête locale -7.5 dBFS
  - l'arme répond : demandé 1.45 -> 1.70 s ; dans cette fenêtre (150-1200 Hz) : début 1.45, max 1.51, fin 1.65 s
  - il se dissout en étincelle : **1.996** à l'aveugle (demandé 2.000, écart -4 ms) ; 2.006 dans sa bande ; crête locale -8.0 dBFS
  - étincelle : demandé 2.00 -> 2.35 s ; dans cette fenêtre (400-6000 Hz) : début 2.00, max 2.21, fin 2.33 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -2.6 dB) ; raie fixe qui dépasse ses voisines : 0.08 s ; battement continu : 0.30 s

## MQ_Kill_1.wav
- durée 0.70 s ; crête -3.4 dBFS ; RMS -16.2 dBFS (150 premières ms -10.7) ; sonie -16.1 (s400 -13.7, pointe -13.7) ; richesse 15 ; centre 630 Hz ; < 200 Hz 15 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Kill_1 (s400 -13,3), un poil dessous ; DL -13,6
- Le dard + une gorgée brève (si b -> fa).
  - LE KILL (dard) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -3.4 dBFS
  - gorgée qui monte : demandé 0.05 -> 0.27 s ; dans cette fenêtre (180-1500 Hz) : début 0.05, max 0.05, fin 0.27 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +0.1 dB) ; raie fixe qui dépasse ses voisines : 0.22 s ; battement continu : 0.03 s

## MQ_Kill_2.wav
- durée 0.80 s ; crête -2.4 dBFS ; RMS -15.0 dBFS (150 premières ms -10.9) ; sonie -14.8 (s400 -12.2, pointe -12.2) ; richesse 15 ; centre 695 Hz ; < 200 Hz 18 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Kill_2 (s400 -11,8), un poil dessous ; DL -11,4
- Le dard + une gorgée plus longue (la b -> la b, deux octaves) + un frisson d'ailes.
  - LE KILL (dard) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -2.4 dBFS
  - gorgée qui monte : demandé 0.05 -> 0.40 s ; dans cette fenêtre (180-1500 Hz) : début 0.05, max 0.38, fin 0.40 s
  - frisson d'ailes : demandé 0.30 -> 0.56 s ; dans cette fenêtre (200-1500 Hz) : début 0.30, max 0.38, fin 0.48 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +1.5 dB) ; raie fixe qui dépasse ses voisines : 0.28 s ; battement continu : 0.06 s

## MQ_Kill_3.wav
- durée 1.00 s ; crête -1.8 dBFS ; RMS -13.5 dBFS (150 premières ms -9.0) ; sonie -13.4 (s400 -10.8, pointe -10.8) ; richesse 15 ; centre 639 Hz ; < 200 Hz 39 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Kill_3 (s400 -10,4), un poil dessous ; DL -10,0
- Le dard, deux tintements (ré b, fa), la gorgée (si b -> si b), le premier battement de cœur.
  - LE KILL (dard) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.8 dBFS
  - tintement 1 (Db6) : **0.088** à l'aveugle (demandé 0.090, écart -2 ms) ; 0.090 dans sa bande [repère interne] ; crête locale -2.8 dBFS
  - tintement 2 (F6) : **0.178** à l'aveugle (demandé 0.180, écart -2 ms) ; 0.180 dans sa bande [repère interne] ; crête locale -2.8 dBFS
  - gorgée qui monte : demandé 0.09 -> 0.42 s ; dans cette fenêtre (180-1500 Hz) : début 0.09, max 0.36, fin 0.42 s
  - cœur 1 : **0.599** à l'aveugle (demandé 0.600, écart -1 ms) ; 0.606 dans sa bande [repère interne] ; crête locale -2.8 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +4.8 dB) ; raie fixe qui dépasse ses voisines : 0.10 s ; battement continu : 0.11 s

## MQ_Kill_4.wav
- durée 1.30 s ; crête -1.4 dBFS ; RMS -13.0 dBFS (150 premières ms -9.7) ; sonie -12.9 (s400 -10.3, pointe -10.3) ; richesse 15 ; centre 658 Hz ; < 200 Hz 35 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Kill_4 (s400 -10,2), un poil dessous ; DL -8,7
- Le dard, trois tintements qui montent (ré b, fa, la b), la gorgée, un frisson large (les ailes à la quinte), deux battements de cœur reliés par un fil de verre tendu (la b, ré b).
  - LE KILL (dard) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.4 dBFS
  - tintement 1 (Db6) : **0.078** à l'aveugle (demandé 0.080, écart -2 ms) ; 0.080 dans sa bande [repère interne] ; crête locale -2.8 dBFS
  - tintement 2 (F6) : **0.157** à l'aveugle (demandé 0.160, écart -3 ms) ; 0.161 dans sa bande [repère interne] ; crête locale -4.1 dBFS
  - tintement 3 (Ab6) : **0.237** à l'aveugle (demandé 0.240, écart -3 ms) ; 0.240 dans sa bande [repère interne] ; crête locale -3.0 dBFS
  - gorgée qui monte : demandé 0.06 -> 0.40 s ; dans cette fenêtre (180-1500 Hz) : début 0.06, max 0.38, fin 0.40 s
  - frisson d'ailes : demandé 0.28 -> 0.74 s ; dans cette fenêtre (200-1500 Hz) : début 0.28, max 0.38, fin 0.74 s
  - cœur 1 : **0.512** à l'aveugle (demandé 0.500, écart +12 ms) ; 0.498 dans sa bande [repère interne] ; crête locale -2.3 dBFS
  - cœur 2 : **0.800** à l'aveugle (demandé 0.800, écart +0 ms) ; 0.807 dans sa bande [repère interne] ; crête locale -2.4 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart -2.5 dB) ; raie fixe qui dépasse ses voisines : 0.06 s ; battement continu : 0.16 s

## MQ_Kill_5.wav
- durée 2.20 s ; crête -1.0 dBFS ; RMS -12.6 dBFS (150 premières ms -9.2) ; sonie -12.6 (s400 -8.9, pointe -8.9) ; richesse 15 ; centre 595 Hz ; < 200 Hz 29 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Kill_5 (s400 -8,7), un poil dessous ; DL -7,8
- GORGÉE PLEINE : dard énorme, montée de sérum, ailes qui s'ouvrent en grand (0,18), cœur puissant (0,45 et 0,62), accord si b - fa (grave, verre, ailes).
  - LE KILL (dard) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.6 dBFS
  - montée de sérum : demandé 0.02 -> 0.18 s ; dans cette fenêtre (180-1500 Hz) : début 0.02, max 0.02, fin 0.18 s
  - LES AILES S'OUVRENT EN GRAND : **0.184** à l'aveugle (demandé 0.180, écart +4 ms) ; 0.188 dans sa bande ; crête locale -2.2 dBFS
  - cœur 1 : **0.451** à l'aveugle (demandé 0.450, écart +1 ms) ; 0.450 dans sa bande ; crête locale -3.7 dBFS
  - cœur 2 : **0.619** à l'aveugle (demandé 0.620, écart -1 ms) ; 0.619 dans sa bande ; crête locale -3.8 dBFS
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +0.4 dB) ; raie fixe qui dépasse ses voisines : 0.12 s ; battement continu : 0.06 s

## MQ_Finisher.wav
- durée 2.60 s ; crête -1.0 dBFS ; RMS -17.9 dBFS (150 premières ms -22.3) ; sonie -17.8 (s400 -24.0, pointe -11.5) ; richesse 16 ; centre 668 Hz ; < 200 Hz 37 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Finisher (sonie -17,5), un poil dessous ; DL -17,5
- LAST BITE : piqûre + souffle coupé, l'essaim en spirale et douze tacs de plus en plus serrés, ils boivent (sérum, deux battements de cœur), aspiration, ÉCLATEMENT sur si b - fa, la nuée s'éloigne.
  - piqûre : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -6.0 dBFS
  - l'essaim arrive en spirale : demandé 0.10 -> 0.90 s ; dans cette fenêtre (400-4000 Hz) : début 0.10, max 0.66, fin 0.90 s
  - tac 1 : **0.179** à l'aveugle (demandé 0.180, écart -1 ms) ; 0.180 dans sa bande [repère interne] ; crête locale -9.7 dBFS
  - tac 2 : **0.335** à l'aveugle (demandé 0.338, écart -3 ms) ; 0.338 dans sa bande [repère interne] ; crête locale -7.1 dBFS
  - tac 3 : **0.420** à l'aveugle (demandé 0.423, écart -3 ms) ; 0.423 dans sa bande [repère interne] ; crête locale -10.8 dBFS
  - tac 4 : **0.509** à l'aveugle (demandé 0.493, écart +16 ms) ; 0.493 dans sa bande [repère interne] ; crête locale -10.9 dBFS
  - tac 5 : **0.552** à l'aveugle (demandé 0.554, écart -2 ms) ; 0.554 dans sa bande [repère interne] ; crête locale -10.8 dBFS
  - tac 6 : **0.607** à l'aveugle (demandé 0.609, écart -2 ms) ; 0.610 dans sa bande [repère interne] ; crête locale -9.5 dBFS
  - tac 7 : **0.660** à l'aveugle (demandé 0.661, écart -1 ms) ; 0.656 dans sa bande [repère interne] ; crête locale -9.4 dBFS
  - tac 8 : **0.706** à l'aveugle (demandé 0.709, écart -3 ms) ; 0.710 dans sa bande [repère interne] ; crête locale -11.7 dBFS
  - tac 9 : **0.752** à l'aveugle (demandé 0.755, écart -3 ms) ; 0.756 dans sa bande [repère interne] ; crête locale -10.2 dBFS
  - tac 10 : **0.796** à l'aveugle (demandé 0.798, écart -2 ms) ; 0.798 dans sa bande [repère interne] ; crête locale -6.4 dBFS
  - tac 11 : **0.838** à l'aveugle (demandé 0.840, écart -2 ms) ; 0.840 dans sa bande [repère interne] ; crête locale -9.1 dBFS
  - tac 12 : **0.877** à l'aveugle (demandé 0.880, écart -3 ms) ; 0.880 dans sa bande [repère interne] ; crête locale -8.4 dBFS
  - ils boivent (sérum qui monte) : demandé 0.90 -> 1.55 s ; dans cette fenêtre (120-1500 Hz) : début 1.06, max 1.48, fin 1.55 s
  - cœur 1 : **1.149** à l'aveugle (demandé 1.150, écart -1 ms) ; 1.156 dans sa bande ; crête locale -7.8 dBFS
  - cœur 2 : **1.401** à l'aveugle (demandé 1.400, écart +1 ms) ; 1.411 dans sa bande ; crête locale -4.0 dBFS
  - aspiration : demandé 1.55 -> 1.65 s ; dans cette fenêtre (300-4000 Hz) : début 1.55, max 1.65, fin 1.65 s
  - ÉCLATEMENT : **1.648** à l'aveugle (demandé 1.650, écart -2 ms) ; 1.650 dans sa bande ; crête locale -1.3 dBFS
  - la nuée s'éloigne : demandé 1.65 -> 2.60 s ; dans cette fenêtre (400-4000 Hz) : début 1.65, max 1.73, fin 2.13 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +1.9 dB) ; raie fixe qui dépasse ses voisines : 0.22 s ; battement continu : 0.39 s

## MQ_Finisher_Special.wav
- durée 3.80 s ; crête -1.0 dBFS ; RMS -16.7 dBFS (150 premières ms -28.9) ; sonie -16.9 (s400 -20.8, pointe -10.3) ; richesse 15 ; centre 528 Hz ; < 200 Hz 41 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : RK_Finisher_Special (sonie -16,6), un poil dessous ; DL -16,5
- THE QUEEN : l'essaim se rassemble, six pattes se posent, l'aiguille de lumière, trois gorgées de plus en plus profondes sur trois battements de cœur, VRAI SILENCE, un battement d'ailes gigantesque sur si b - fa, la nuée monte et s'éteint.
  - l'essaim se rassemble (grave + soie) : demandé 0.00 -> 0.55 s ; dans cette fenêtre (tout le spectre) : début 0.16, max 0.49, fin 0.55 s
  - patte 1 : **0.599** à l'aveugle (demandé 0.600, écart -1 ms) ; 0.600 dans sa bande ; crête locale -8.6 dBFS
  - patte 2 : **0.699** à l'aveugle (demandé 0.700, écart -1 ms) ; 0.700 dans sa bande ; crête locale -8.2 dBFS
  - patte 3 : **0.799** à l'aveugle (demandé 0.800, écart -1 ms) ; 0.801 dans sa bande ; crête locale -7.5 dBFS
  - patte 4 : **0.899** à l'aveugle (demandé 0.900, écart -1 ms) ; 0.901 dans sa bande ; crête locale -7.5 dBFS
  - patte 5 : **0.998** à l'aveugle (demandé 1.000, écart -2 ms) ; 1.001 dans sa bande ; crête locale -7.4 dBFS
  - patte 6 : **1.099** à l'aveugle (demandé 1.100, écart -1 ms) ; 1.100 dans sa bande ; crête locale -6.9 dBFS
  - l'aiguille de lumière : **1.249** à l'aveugle (demandé 1.250, écart -1 ms) ; 1.252 dans sa bande ; crête locale -8.0 dBFS
  - gorgée 1 + cœur : **1.403** à l'aveugle (demandé 1.400, écart +3 ms) ; 1.412 dans sa bande ; crête locale -7.2 dBFS
  - gorgée 2 + cœur : **1.749** à l'aveugle (demandé 1.750, écart -1 ms) ; 1.752 dans sa bande ; crête locale -6.2 dBFS
  - gorgée 3 + cœur : **2.096** à l'aveugle (demandé 2.100, écart -4 ms) ; 2.110 dans sa bande ; crête locale -5.0 dBFS
  - UN BATTEMENT D'AILES, éclatement : **2.548** à l'aveugle (demandé 2.550, écart -2 ms) ; 2.550 dans sa bande ; crête locale -2.4 dBFS
  - la nuée monte et s'éteint : demandé 2.60 -> 3.80 s ; dans cette fenêtre (400-4000 Hz) : début 2.60, max 2.62, fin 3.16 s
  - moustique agaçant : raie 300-800 Hz au-dessus de tout le reste de 6 dB pendant 0.00 s au plus (pire écart +4.0 dB) ; raie fixe qui dépasse ses voisines : 0.11 s ; battement continu : 0.21 s
  - vrai silence 2.40 -> 2.55 s : crête **< -96 dBFS** (demandé ≤ -45 dBFS)
