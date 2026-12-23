# Sons du Sheriff « CURSED TREASURE » (Pirate) : audio/pirate/pirate_sons.py

Mono 44,1 kHz 16 bits, faits maison (synthèse numpy), aucun enregistrement, aucune mélodie connue. **Personne ne les a écoutés.**
Instants en secondes depuis le début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini de deux façons : « à
l'aveugle » (détecteur du Dawnlotus, qui ne connaît pas les instants demandés, mêmes réglages partout ; on prend l'attaque la plus
proche) et « dans sa bande » (bs.attaque, ne cherche qu'à ±10-15 ms : écart borné d'avance, à ne pas prendre comme preuve). Zones :
début / maximum / fin de l'énergie (seuil 25 %) à l'intérieur de la fenêtre demandée. « Repère interne » = pas un moment du contrat.
Sonie = pondération K simplifiée (comme les autres skins) ; s400 = 400 premières ms ; pointe = les 400 ms les plus fortes ; richesse =
tiers d'octave (200 Hz-9 kHz) à moins de 24 dB du plus fort (sur 16) ; surface sonore = trames de 50 ms x tiers d'octave (100 Hz-9 kHz)
au-dessus de -50 dBFS, en secondes de spectre plein ; pas masqués = plus longue durée où la bande des pas (100-500 Hz) dépasse -24 dBFS.

## La série de kills monte

| | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| durée (s) | 0.7 | 0.8 | 1.0 | 1.3 | 2.2 |
| crête (dBFS) | -1.0 | -1.0 | -1.0 | -1.0 | -1.0 |
| RMS (dBFS) | -15.0 | -14.9 | -15.2 | -15.5 | -13.9 |
| sonie s400 | -11.8 | -11.0 | -10.2 | -9.4 | -9.3 |
| sonie, pointe | -11.8 | -11.0 | -10.2 | -9.4 | -8.4 |
| sonie du fichier | -14.2 | -13.9 | -14.0 | -14.2 | -12.9 |
| énergie totale (dB) | -16.6 | -15.9 | -15.2 | -14.3 | -10.5 |
| richesse (/16) | 14 | 15 | 16 | 15 | 16 |
| surface sonore (s de spectre plein) | 0.22 | 0.25 | 0.37 | 0.44 | 1.22 |
| Mosquito, s400 | -13.7 | -12.2 | -10.8 | -10.3 | -8.9 |
| Reckoning, s400 | -13.3 | -11.8 | -10.4 | -10.2 | -8.7 |
| Dawnlotus, s400 | -13.6 | -11.4 | -10.0 | -8.7 | -7.8 |

## Pour caler et équilibrer
- **Tir** : lancer la détonation, PI_Tir_Couche et PI_Tir_Meca au même instant. La couche est déjà ≈ 8 dB sous une détonation normalisée : même
  Volume que la détonation. La mécanique : même Volume que les autres *_Tir_Meca.
- **Kills** : la montée est DANS les fichiers, même Volume pour les 5. 6 et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06).
- **Finisher, gestes** : même Volume que ceux du Mosquito, du Reckoning et du Dawnlotus.

**Contrôle à l'aveugle** : 58 / 58 attaques du contrat à ±10 ms (pire écart 4 ms). Témoin : un instant pris au hasard tomberait à ±10 ms d'une
attaque dans 34 % des cas (sons denses : jusqu'à 56 %).

**Les pas restent audibles** (contrat §1 : aucune couche tenue plus de 0,6 s entre 100 et 500 Hz à fort niveau, hors finisher) : pire cas 0.33 s (PI_Attente_Navire).

## PI_Tir_Couche.wav
- durée 0.70 s ; crête -8.0 dBFS ; RMS -25.4 dBFS (150 premières ms -18.9) ; sonie -25.4 (s400 -23.0, pointe -23.0) ; richesse 15 ; centre 599 Hz ; < 200 Hz 29 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : 8 dB sous une détonation normalisée : MQ / RK / DL_Tir_Couche (RMS150 -18,9 tous les trois)
- Se pose SOUS la détonation : silex qui claque, toux de petit canon, courte queue de fonte et de bois.
  - silex + petit canon (poser la détonation ici) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -8.0 dBFS
  - queue de fonte et de bois : demandé 0.03 -> 0.35 s ; dans cette fenêtre (200-2000 Hz) : début 0.03, max 0.05, fin 0.20 s
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.05 s au plus ; maximum de la bande -21 dBFS

## PI_Tir_Meca.wav
- durée 0.20 s ; crête -3.0 dBFS ; RMS -18.2 dBFS (150 premières ms -17.1) ; sonie -18.0 (s400 -18.0, pointe -18.0) ; richesse 15 ; centre 655 Hz ; < 200 Hz 43 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ / RK / DL_Tir_Meca (RMS150 -17,1 / -17,1 / -17,3)
- Le grand ressort lâche, le chien s'abat, le barillet indexe (3 ms) ; le chien se réarme en deux temps (demi-armé 0,094, plein armé 0,120).
  - mécanique lourde : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -3.0 dBFS
  - demi-armé (premier temps) : **0.091** à l'aveugle (demandé 0.094, écart -3 ms) ; 0.094 dans sa bande [repère interne] ; crête locale -12.5 dBFS
  - le chien se réarme (plein armé) : **0.118** à l'aveugle (demandé 0.120, écart -2 ms) ; 0.121 dans sa bande ; crête locale -4.7 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.06 s au plus ; maximum de la bande -17 dBFS

## PI_Vide.wav
- durée 0.32 s ; crête -2.3 dBFS ; RMS -23.5 dBFS (150 premières ms -20.2) ; sonie -22.8 (s400 -22.8, pointe -22.8) ; richesse 15 ; centre 1071 Hz ; < 200 Hz 3 % ; > 8 kHz 0.02 % ; > 10 kHz 0.002 %
- référence de niveau : MQ / RK / DL_Vide (RMS150 -20,2 tous les trois)
- La platine claque dans la chambre vide, une étincelle maigre qui ne prend pas.
  - le silex tombe à sec : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -2.3 dBFS
  - étincelle maigre : **0.047** à l'aveugle (demandé 0.050, écart -3 ms) ; 0.050 dans sa bande ; crête locale -11.9 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.03 s au plus ; maximum de la bande -22 dBFS

## PI_Sortie.wav
- durée 0.85 s ; crête -2.8 dBFS ; RMS -20.0 dBFS (150 premières ms -26.7) ; sonie -19.8 (s400 -20.6, pointe -17.3) ; richesse 15 ; centre 647 Hz ; < 200 Hz 36 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ / RK / DL_Sortie (sonie -19,8 tous les trois)
- Cuir qui plie, métal qui glisse, souffle ; choc plein bois + fonte ; le silex prend, l'énergie file ; chien armé en deux temps.
  - cuir et métal qui montent : demandé 0.00 -> 0.34 s ; dans cette fenêtre (250-3000 Hz) : début 0.09, max 0.24, fin 0.34 s
  - calée en main (bois + fonte) : **0.398** à l'aveugle (demandé 0.400, écart -2 ms) ; 0.400 dans sa bande ; crête locale -2.8 dBFS
  - le silex prend : **0.439** à l'aveugle (demandé 0.440, écart -1 ms) ; 0.440 dans sa bande ; crête locale -8.7 dBFS
  - l'énergie file : demandé 0.44 -> 0.70 s ; dans cette fenêtre (900-3200 Hz) : début 0.44, max 0.51, fin 0.69 s
  - chien armé : **0.499** à l'aveugle (demandé 0.500, écart -1 ms) ; 0.500 dans sa bande ; crête locale -3.8 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.09 s au plus ; maximum de la bande -16 dBFS

## PI_Recharge.wav
- durée 2.00 s ; crête -4.5 dBFS ; RMS -23.4 dBFS (150 premières ms -25.5) ; sonie -22.7 (s400 -26.7, pointe -18.7) ; richesse 15 ; centre 976 Hz ; < 200 Hz 26 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ / RK / DL_Recharge (sonie -22,7 / -22,6 / -22,7)
- Loquet, le barillet bute ; six douilles noircies qui se défont en poussière ; six doublons (la si do ré mi fa) ; CLAC ; le silex se ranime ; chien armé ; choc sourd de coque.
  - loquet, le barillet bascule : **0.098** à l'aveugle (demandé 0.100, écart -2 ms) ; 0.100 dans sa bande ; crête locale -7.2 dBFS
  - les douilles noircies tombent : **0.356** à l'aveugle (demandé 0.360, écart -4 ms) ; 0.360 dans sa bande ; crête locale -9.0 dBFS
  - six douilles, poussière : demandé 0.36 -> 0.60 s ; dans cette fenêtre (600-6000 Hz) : début 0.36, max 0.41, fin 0.59 s
  - pièce 1 (A5) : **0.797** à l'aveugle (demandé 0.800, écart -3 ms) ; 0.803 dans sa bande ; crête locale -10.6 dBFS
  - pièce 2 (B5) : **0.899** à l'aveugle (demandé 0.900, écart -1 ms) ; 0.908 dans sa bande ; crête locale -8.0 dBFS
  - pièce 3 (C6) : **0.998** à l'aveugle (demandé 1.000, écart -2 ms) ; 1.003 dans sa bande ; crête locale -5.8 dBFS
  - pièce 4 (D6) : **1.098** à l'aveugle (demandé 1.100, écart -2 ms) ; 1.100 dans sa bande ; crête locale -6.1 dBFS
  - pièce 5 (E6) : **1.199** à l'aveugle (demandé 1.200, écart -1 ms) ; 1.200 dans sa bande ; crête locale -7.7 dBFS
  - pièce 6 (F6) : **1.298** à l'aveugle (demandé 1.300, écart -2 ms) ; 1.301 dans sa bande ; crête locale -6.5 dBFS
  - CLAC du barillet : **1.358** à l'aveugle (demandé 1.360, écart -2 ms) ; 1.360 dans sa bande ; crête locale -4.5 dBFS
  - le silex se ranime : **1.497** à l'aveugle (demandé 1.500, écart -3 ms) ; 1.500 dans sa bande ; crête locale -14.2 dBFS
  - braise : demandé 1.50 -> 1.72 s ; dans cette fenêtre (900-6000 Hz) : début 1.50, max 1.64, fin 1.72 s
  - chien armé : **1.797** à l'aveugle (demandé 1.800, écart -3 ms) ; 1.800 dans sa bande ; crête locale -6.6 dBFS
  - choc sourd de coque : prêt : **1.877** à l'aveugle (demandé 1.880, écart -3 ms) ; 1.880 dans sa bande ; crête locale -8.1 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.08 s au plus ; maximum de la bande -17 dBFS

## PI_Inspect.wav
- durée 4.60 s ; crête -2.0 dBFS ; RMS -19.3 dBFS (150 premières ms -23.9) ; sonie -18.9 (s400 -20.5, pointe -16.1) ; richesse 14 ; centre 787 Hz ; < 200 Hz 27 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ / RK / DL / WG_Inspect (sonie -18,9 / -19,0 / -18,8 / -19,0)
- Six crans qui ralentissent (chaque doublon a la note qu'il a à la recharge), cinq sabords en cascade, l'énergie remonte, une pièce saute, tourne, retombe en poussière, tour du doigt, souffle, les cinq volets claquent, calée.
  - on lève l'arme : demandé 0.00 -> 0.40 s ; dans cette fenêtre (250-3000 Hz) : début 0.07, max 0.20, fin 0.40 s
  - cran 1 + doublon A5 : **0.448** à l'aveugle (demandé 0.450, écart -2 ms) ; 0.450 dans sa bande ; crête locale -4.2 dBFS
  - cran 2 + doublon B5 : **0.517** à l'aveugle (demandé 0.520, écart -3 ms) ; 0.520 dans sa bande [repère interne] ; crête locale -5.3 dBFS
  - cran 3 + doublon C6 : **0.607** à l'aveugle (demandé 0.610, écart -3 ms) ; 0.611 dans sa bande [repère interne] ; crête locale -4.6 dBFS
  - cran 4 + doublon D6 : **0.723** à l'aveugle (demandé 0.725, écart -2 ms) ; 0.725 dans sa bande [repère interne] ; crête locale -3.8 dBFS
  - cran 5 + doublon E6 : **0.869** à l'aveugle (demandé 0.870, écart -1 ms) ; 0.871 dans sa bande [repère interne] ; crête locale -3.1 dBFS
  - cran 6 + doublon F6 : **1.049** à l'aveugle (demandé 1.050, écart -1 ms) ; 1.054 dans sa bande ; crête locale -3.8 dBFS
  - sabord 1 : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.200 dans sa bande ; crête locale -5.3 dBFS
  - sabord 2 : **1.297** à l'aveugle (demandé 1.300, écart -3 ms) ; 1.300 dans sa bande ; crête locale -4.7 dBFS
  - sabord 3 : **1.398** à l'aveugle (demandé 1.400, écart -2 ms) ; 1.400 dans sa bande ; crête locale -3.4 dBFS
  - sabord 4 : **1.498** à l'aveugle (demandé 1.500, écart -2 ms) ; 1.500 dans sa bande ; crête locale -4.4 dBFS
  - sabord 5 : **1.597** à l'aveugle (demandé 1.600, écart -3 ms) ; 1.600 dans sa bande ; crête locale -2.7 dBFS
  - l'énergie remonte : demandé 1.20 -> 1.75 s ; dans cette fenêtre (900-3200 Hz) : début 1.20, max 1.60, fin 1.69 s
  - UNE PIÈCE SAUTE : **1.948** à l'aveugle (demandé 1.950, écart -2 ms) ; 1.950 dans sa bande ; crête locale -3.2 dBFS
  - elle tourne en l'air : demandé 1.95 -> 2.60 s ; dans cette fenêtre (900-4500 Hz) : début 1.95, max 1.96, fin 2.48 s
  - elle touche le canon, poussière : **2.648** à l'aveugle (demandé 2.650, écart -2 ms) ; 2.650 dans sa bande ; crête locale -2.0 dBFS
  - un tour autour du doigt (souffle rond) : demandé 3.00 -> 3.55 s ; dans cette fenêtre (150-1500 Hz) : début 3.11, max 3.27, fin 3.55 s
  - cran au milieu : **3.273** à l'aveugle (demandé 3.275, écart -2 ms) ; 3.275 dans sa bande ; crête locale -5.2 dBFS
  - retour dans la paume : **3.549** à l'aveugle (demandé 3.550, écart -1 ms) ; 3.550 dans sa bande ; crête locale -4.8 dBFS
  - souffle de la malédiction : demandé 3.70 -> 4.05 s ; dans cette fenêtre (50-900 Hz) : début 3.76, max 4.05, fin 4.05 s
  - les cinq volets claquent ensemble : **4.048** à l'aveugle (demandé 4.050, écart -2 ms) ; 4.050 dans sa bande ; crête locale -2.0 dBFS
  - calée : **4.249** à l'aveugle (demandé 4.250, écart -1 ms) ; 4.250 dans sa bande ; crête locale -3.5 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.29 s au plus ; maximum de la bande -14 dBFS

## PI_Attente_Piece.wav
- durée 2.40 s ; crête -3.7 dBFS ; RMS -21.7 dBFS (150 premières ms -31.2) ; sonie -20.8 (s400 -20.8, pointe -17.1) ; richesse 14 ; centre 1118 Hz ; < 200 Hz 11 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ_Attente_* / DL_Attente_Libellule (sonie -20,8), RK_Attente_Balance (-20,4)
- Une pièce roule sur la fonte gravée, de près à loin, hésite, bascule, poussière, calée.
  - la pièce se pose et roule : **0.298** à l'aveugle (demandé 0.300, écart -2 ms) ; 0.300 dans sa bande ; crête locale -3.7 dBFS
  - elle roule, de près à loin : demandé 0.30 -> 1.50 s ; dans cette fenêtre (400-5000 Hz) : début 0.30, max 0.31, fin 1.38 s
  - elle hésite et bascule : **1.548** à l'aveugle (demandé 1.550, écart -2 ms) ; 1.557 dans sa bande ; crête locale -10.2 dBFS
  - poussière : **1.700** à l'aveugle (demandé 1.700, écart +0 ms) ; 1.703 dans sa bande ; crête locale -10.2 dBFS
  - calée : **2.048** à l'aveugle (demandé 2.050, écart -2 ms) ; 2.050 dans sa bande ; crête locale -5.5 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.10 s au plus ; maximum de la bande -17 dBFS

## PI_Attente_Navire.wav
- durée 2.60 s ; crête -4.6 dBFS ; RMS -20.5 dBFS (150 premières ms -180.0) ; sonie -20.8 (s400 -119.8, pointe -15.5) ; richesse 14 ; centre 378 Hz ; < 200 Hz 27 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ_Attente_* / DL_Attente_Libellule (sonie -20,8), RK_Attente_Balance (-20,4)
- Trois grincements de coque, deux volets qui battent, le silex crépite deux fois, l'énergie passe, calée.
  - la coque craque : **0.401** à l'aveugle (demandé 0.400, écart +1 ms) ; 0.403 dans sa bande ; crête locale -21.6 dBFS
  - grincement 1 : demandé 0.40 -> 0.66 s ; dans cette fenêtre (80-1500 Hz) : début 0.47, max 0.61, fin 0.66 s
  - grincement 2 : demandé 0.80 -> 0.99 s ; dans cette fenêtre (80-1500 Hz) : début 0.80, max 0.93, fin 0.99 s
  - grincement 3 : demandé 1.14 -> 1.50 s ; dans cette fenêtre (80-1500 Hz) : début 1.15, max 1.42, fin 1.50 s
  - volet 1 : **0.699** à l'aveugle (demandé 0.700, écart -1 ms) ; 0.700 dans sa bande ; crête locale -7.3 dBFS
  - volet 2 : **1.047** à l'aveugle (demandé 1.050, écart -3 ms) ; 1.050 dans sa bande ; crête locale -7.5 dBFS
  - le silex crépite 1 : **1.298** à l'aveugle (demandé 1.300, écart -2 ms) ; 1.302 dans sa bande ; crête locale -5.6 dBFS
  - le silex crépite 2 : **1.448** à l'aveugle (demandé 1.450, écart -2 ms) ; 1.450 dans sa bande ; crête locale -5.1 dBFS
  - l'énergie passe : demandé 1.50 -> 2.00 s ; dans cette fenêtre (900-3200 Hz) : début 1.62, max 1.78, fin 1.95 s
  - calée : **2.298** à l'aveugle (demandé 2.300, écart -2 ms) ; 2.300 dans sa bande ; crête locale -6.9 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.33 s au plus ; maximum de la bande -13 dBFS

## PI_Kill_1.wav
- durée 0.70 s ; crête -1.0 dBFS ; RMS -15.0 dBFS (150 premières ms -9.5) ; sonie -14.2 (s400 -11.8, pointe -11.8) ; richesse 14 ; centre 1087 Hz ; < 200 Hz 17 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat
- Un coup de canon sec et deux pièces claires qui tintent (la, ré).
  - LE KILL (le coup) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.0 dBFS
  - tinte 1 (A5) : **0.028** à l'aveugle (demandé 0.030, écart -2 ms) ; 0.030 dans sa bande [repère interne] ; crête locale -1.3 dBFS
  - tinte 2 (D6) : **0.094** à l'aveugle (demandé 0.095, écart -1 ms) ; 0.095 dans sa bande [repère interne] ; crête locale -1.9 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.08 s au plus ; maximum de la bande -13 dBFS

## PI_Kill_2.wav
- durée 0.80 s ; crête -1.0 dBFS ; RMS -14.9 dBFS (150 premières ms -8.7) ; sonie -13.9 (s400 -11.0, pointe -11.0) ; richesse 15 ; centre 1199 Hz ; < 200 Hz 18 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat
- Le même coup, un cran plus haut (fa, do).
  - LE KILL (le coup) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.0 dBFS
  - tinte 1 (C6) : **0.030** à l'aveugle (demandé 0.030, écart -0 ms) ; 0.030 dans sa bande [repère interne] ; crête locale -1.0 dBFS
  - tinte 2 (F6) : **0.094** à l'aveugle (demandé 0.095, écart -1 ms) ; 0.095 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.07 s au plus ; maximum de la bande -13 dBFS

## PI_Kill_3.wav
- durée 1.00 s ; crête -1.0 dBFS ; RMS -15.2 dBFS (150 premières ms -9.1) ; sonie -14.0 (s400 -10.2, pointe -10.2) ; richesse 16 ; centre 1394 Hz ; < 200 Hz 16 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat
- Encore plus haut, trois tintes (ré, fa, la) et quelques pièces derrière.
  - LE KILL (le coup) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.0 dBFS
  - tinte 1 (D6) : **0.030** à l'aveugle (demandé 0.030, écart -0 ms) ; 0.032 dans sa bande [repère interne] ; crête locale -1.2 dBFS
  - tinte 2 (F6) : **0.088** à l'aveugle (demandé 0.090, écart -2 ms) ; 0.090 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - tinte 3 (A6) : **0.149** à l'aveugle (demandé 0.150, écart -1 ms) ; 0.152 dans sa bande [repère interne] ; crête locale -1.4 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.06 s au plus ; maximum de la bande -13 dBFS

## PI_Kill_4.wav
- durée 1.30 s ; crête -1.0 dBFS ; RMS -15.5 dBFS (150 premières ms -8.8) ; sonie -14.2 (s400 -9.4, pointe -9.4) ; richesse 15 ; centre 1522 Hz ; < 200 Hz 14 % ; > 8 kHz 0.02 % ; > 10 kHz 0.000 %
- référence de niveau : V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat
- Le plus haut, quatre tintes (fa, do, fa, do), une poignée de pièces : on sent que le 5e arrive.
  - LE KILL (le coup) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.0 dBFS
  - tinte 1 (F6) : **0.028** à l'aveugle (demandé 0.030, écart -2 ms) ; 0.030 dans sa bande [repère interne] ; crête locale -1.2 dBFS
  - tinte 2 (C6) : **0.083** à l'aveugle (demandé 0.085, écart -2 ms) ; 0.086 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - tinte 3 (F6) : **0.139** à l'aveugle (demandé 0.140, écart -1 ms) ; 0.143 dans sa bande [repère interne] ; crête locale -1.2 dBFS
  - tinte 4 (C7) : **0.194** à l'aveugle (demandé 0.195, écart -1 ms) ; 0.195 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.06 s au plus ; maximum de la bande -13 dBFS

## PI_Kill_5.wav
- durée 2.20 s ; crête -1.0 dBFS ; RMS -13.9 dBFS (150 premières ms -11.8) ; sonie -12.9 (s400 -9.3, pointe -8.4) ; richesse 16 ; centre 1229 Hz ; < 200 Hz 16 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : V2 : entre le Reckoning et le Water Gun (s400 -9,9), pour qu'on l'entende dans le combat
- LE TRÉSOR : deux canons, les notes de la série d'un trait (la do ré fa la), le coup final et l'accord ré - la qui tient, des pièces qui retombent.
  - BORDÉE, premier canon : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -1.1 dBFS
  - deuxième canon : **0.128** à l'aveugle (demandé 0.130, écart -2 ms) ; 0.130 dans sa bande ; crête locale -1.0 dBFS
  - tinte 1 (A5) : **0.128** à l'aveugle (demandé 0.150, écart -22 ms) ; 0.140 dans sa bande [repère interne] ; crête locale -1.6 dBFS
  - tinte 2 (C6) : **0.213** à l'aveugle (demandé 0.215, écart -2 ms) ; 0.223 dans sa bande [repère interne] ; crête locale -1.9 dBFS
  - tinte 3 (D6) : **0.279** à l'aveugle (demandé 0.280, écart -1 ms) ; 0.281 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - tinte 4 (F6) : **0.343** à l'aveugle (demandé 0.345, écart -2 ms) ; 0.345 dans sa bande [repère interne] ; crête locale -1.2 dBFS
  - tinte 5 (A6) : **0.409** à l'aveugle (demandé 0.410, écart -1 ms) ; 0.410 dans sa bande [repère interne] ; crête locale -1.1 dBFS
  - L'ACCORD DU TRÉSOR : **0.499** à l'aveugle (demandé 0.500, écart -1 ms) ; 0.502 dans sa bande ; crête locale -1.1 dBFS
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.30 s au plus ; maximum de la bande -14 dBFS

## PI_Finisher.wav
- durée 3.00 s ; crête -1.4 dBFS ; RMS -18.0 dBFS (150 premières ms -16.5) ; sonie -17.8 (s400 -19.5, pointe -12.6) ; richesse 15 ; centre 680 Hz ; < 200 Hz 38 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : MQ / RK / DL / WG_Finisher (sonie -17,8 / -17,5 / -17,5 / -17,4) : un poil sous le Reckoning
- THE CAPTAIN'S DUE : doublon, l'or gagne le corps, la rose des vents, le coffre s'ouvre, le poing se ferme, la statue éclate en pièces, presque le silence, LE COUVERCLE (ré - la), la serrure, poussière d'or.
  - le doublon claque et tinte : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 dans sa bande ; crête locale -5.3 dBFS
  - l'or gagne le corps : demandé 0.08 -> 0.75 s ; dans cette fenêtre (400-5000 Hz) : début 0.08, max 0.65, fin 0.75 s
  - aiguille, cran 1 : **0.397** à l'aveugle (demandé 0.400, écart -3 ms) ; 0.401 dans sa bande ; crête locale -11.8 dBFS
  - aiguille, cran 2 : **0.443** à l'aveugle (demandé 0.426, écart +17 ms) ; 0.426 dans sa bande [repère interne] ; crête locale -11.4 dBFS
  - aiguille, cran 3 : **0.443** à l'aveugle (demandé 0.453, écart -10 ms) ; 0.454 dans sa bande [repère interne] ; crête locale -11.7 dBFS
  - aiguille, cran 4 : **0.481** à l'aveugle (demandé 0.482, écart -1 ms) ; 0.482 dans sa bande [repère interne] ; crête locale -12.6 dBFS
  - aiguille, cran 5 : **0.510** à l'aveugle (demandé 0.514, écart -4 ms) ; 0.514 dans sa bande [repère interne] ; crête locale -12.9 dBFS
  - aiguille, cran 6 : **0.546** à l'aveugle (demandé 0.550, écart -4 ms) ; 0.548 dans sa bande [repère interne] ; crête locale -11.6 dBFS
  - aiguille, cran 7 : **0.588** à l'aveugle (demandé 0.591, écart -3 ms) ; 0.591 dans sa bande [repère interne] ; crête locale -10.7 dBFS
  - aiguille, cran 8 : **0.636** à l'aveugle (demandé 0.639, écart -3 ms) ; 0.641 dans sa bande [repère interne] ; crête locale -8.5 dBFS
  - aiguille, cran 9 : **0.696** à l'aveugle (demandé 0.697, écart -1 ms) ; 0.697 dans sa bande [repère interne] ; crête locale -11.9 dBFS
  - aiguille, cran 10 : **0.766** à l'aveugle (demandé 0.768, écart -2 ms) ; 0.768 dans sa bande [repère interne] ; crête locale -12.7 dBFS
  - aiguille, cran 11 : **0.847** à l'aveugle (demandé 0.850, écart -3 ms) ; 0.850 dans sa bande ; crête locale -7.3 dBFS
  - le coffre s'ouvre (serrure) : **0.696** à l'aveugle (demandé 0.700, écart -4 ms) ; 0.706 dans sa bande ; crête locale -11.9 dBFS
  - bois et ferrures : demandé 0.70 -> 1.10 s ; dans cette fenêtre (80-1500 Hz) : début 0.70, max 0.97, fin 1.10 s
  - le couvercle bute, ouvert : **1.099** à l'aveugle (demandé 1.100, écart -1 ms) ; 1.100 dans sa bande ; crête locale -8.0 dBFS
  - le poing se ferme : demandé 1.30 -> 1.58 s ; dans cette fenêtre (80-4000 Hz) : début 1.36, max 1.56, fin 1.58 s
  - fissure 1 : **1.358** à l'aveugle (demandé 1.360, écart -2 ms) ; 1.362 dans sa bande [repère interne] ; crête locale -13.3 dBFS
  - fissure 2 : **1.429** à l'aveugle (demandé 1.430, écart -1 ms) ; 1.430 dans sa bande [repère interne] ; crête locale -15.0 dBFS
  - fissure 3 : **1.484** à l'aveugle (demandé 1.485, écart -1 ms) ; 1.488 dans sa bande [repère interne] ; crête locale -11.6 dBFS
  - fissure 4 : **1.526** à l'aveugle (demandé 1.528, écart -2 ms) ; 1.528 dans sa bande [repère interne] ; crête locale -10.7 dBFS
  - fissure 5 : **1.558** à l'aveugle (demandé 1.560, écart -2 ms) ; 1.562 dans sa bande [repère interne] ; crête locale -7.1 dBFS
  - ELLE ÉCLATE EN PIÈCES : **1.597** à l'aveugle (demandé 1.600, écart -3 ms) ; 1.600 dans sa bande ; crête locale -1.7 dBFS
  - pluie de pièces dans le coffre : demandé 1.60 -> 2.10 s ; dans cette fenêtre (900-6000 Hz) : début 1.60, max 1.61, fin 2.04 s
  - LE COUVERCLE CLAQUE : **2.198** à l'aveugle (demandé 2.200, écart -2 ms) ; 2.200 dans sa bande ; crête locale -1.4 dBFS
  - serrure : **2.279** à l'aveugle (demandé 2.280, écart -1 ms) ; 2.286 dans sa bande ; crête locale -2.9 dBFS
  - poussière d'or qui s'éteint : demandé 2.30 -> 3.00 s ; dans cette fenêtre (1000-6500 Hz) : début 2.30, max 2.33, fin 2.70 s
  - pas masqués (100-500 Hz au-dessus de -24 dBFS) : 0.32 s au plus ; maximum de la bande -13 dBFS
  - presque le silence 2.12 -> 2.19 s : crête **-70.3 dBFS**, RMS -81.4 dBFS
