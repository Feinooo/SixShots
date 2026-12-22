# Sons du Sheriff « DAWNLOTUS » (jardin de lotus à l'aube) — synthèse : audio/dawnlotus/dawnlotus_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement, aucune mélodie connue. Instants en secondes depuis le
début du fichier (= début de l'action en jeu), MESURÉS dans le .wav fini, de deux façons : « à l'aveugle » (détecteur
d'attaques qui ne connaît pas les instants demandés, mêmes réglages partout, lit ~2 ms trop tôt ; on prend l'attaque la
plus proche) et « près de l'instant demandé » (bs.attaque, cherche seulement à ±15 ms : écart borné d'avance, à ne pas
prendre comme preuve). Zones = début / maximum / fin de l'énergie (seuil 25 %), indicatives. « Repère
interne » = pas un moment du contrat. Sonie = pondération K simplifiée (celle de Wyrmfire) ; richesse = nombre de tiers
d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort. PNG : enveloppe + spectrogramme log 60 Hz-12 kHz, traits dorés = moments.

## Pour caler et équilibrer
- **Tir** : lancer la détonation licenciée, DL_Tir_Couche et DL_Tir_Meca au même instant (attaques à 0,000). DL_Tir_Couche est
  déjà ≈ 8 dB sous une détonation normalisée : même Volume que la détonation. DL_Tir_Meca : même Volume que Basique / WF_Tir_Meca.
- **Série de kills** : la montée est DANS les fichiers (sonie des 400 premières ms -13.6 -> -11.4 -> -10.0 -> -8.7 -> -7.8 ; sonie du fichier entier -16.4 -> -14.5 -> -13.9 -> -11.0 -> -11.2 ; RMS -16.2 -> -14.4 -> -14.2 -> -11.7 -> -11.8 ; richesse 12 -> 14 -> 15 -> 15 -> 15) : même Volume pour
  les 5. 6e et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06 / 1,09…).
- **Finishers** : même Volume que ceux du Hollyquill / Wyrmfire ; le Spécial est déjà 1 dB au-dessus du normal.
- **Gestes** : même Volume que les sons équivalents des autres skins. Animation accélérée : PlaybackSpeed dans le même rapport.

**Contrôle des instants à l'aveugle** : 62 / 62 attaques du contrat à ±10 ms (pire écart 4 ms). Témoin : un instant pris
au hasard tomberait à ±10 ms d'une attaque dans 36 % des cas (sons denses : jusqu'à 56 %).

## DL_Tir_Couche.wav
- durée 0.90 s ; crête -8.0 dBFS ; RMS -25.9 dBFS (150 premières ms -18.9) ; sonie -25.2 (400 premières ms -21.8) ; richesse 16 ; centre 1105 Hz ; < 200 Hz 28 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : -8 dB sous une détonation normalisée : WF / HQ / RQ_Tir_Couche (RMS150 -18,9 / -18,9 / -19,0)
- Couche du tir, SOUS la détonation licenciée : « fwip » de pétales projetés (attaque immédiate), goutte grave percutante (la bulle monte de 133 à 208 Hz), corde pincée la4 + la3 étouffée à 130 / 110 ms, queue d'eau légère.
  - fwip + goutte grave + corde (poser la détonation ici) : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -8.0 dBFS
  - queue d'eau légère : demandé 0.08 -> 0.85 s ; mesuré (bande 500-3500 Hz) : début 0.08, max 0.22, fin 0.67 s

## DL_Tir_Meca.wav
- durée 0.20 s ; crête -1.0 dBFS ; RMS -18.5 dBFS (150 premières ms -17.3) ; sonie -18.3 (400 premières ms -18.3) ; richesse 15 ; centre 711 Hz ; < 200 Hz 34 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ / Basique_Tir_Meca (RMS150 -17,1 / -17,2 / -17,1 / -17,1)
- Le chien s'abat et le barillet indexe (3 ms) : acier sec, laque qui amortit, or rose à peine ; à 0,120 le bouton de la bouche se referme (« tup » doux).
  - chien + index du barillet : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -1.0 dBFS
  - le bouton de la bouche se referme (« tup ») : **0.118** à l'aveugle (demandé 0.120, écart -2 ms) ; 0.120 près de l'instant demandé — crête locale -4.4 dBFS

## DL_Vide.wav
- durée 0.35 s ; crête -6.5 dBFS ; RMS -23.6 dBFS (150 premières ms -20.2) ; sonie -23.7 (400 premières ms -23.7) ; richesse 14 ; centre 573 Hz ; < 200 Hz 1 % ; > 8 kHz 0.03 % ; > 10 kHz 0.001 %
- référence de niveau : WF / RQ / Basique_Vide (RMS150 -20,2 tous les trois ; HQ_Vide -19,7)
- Clic sec et creux, puis une seule goutte étouffée dont la hauteur RETOMBE (triste).
  - clic sec : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -6.5 dBFS
  - une goutte triste, étouffée : **0.060** à l'aveugle (demandé 0.060, écart +0 ms) ; 0.062 près de l'instant demandé — crête locale -10.7 dBFS

## DL_Sortie.wav
- durée 0.85 s ; crête -5.9 dBFS ; RMS -20.6 dBFS (150 premières ms -31.7) ; sonie -19.8 (400 premières ms -22.4) ; richesse 15 ; centre 1102 Hz ; < 200 Hz 11 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Sortie (sonie -19,9 / -19,8 / -19,6)
- L'arme sort de l'eau (remous qui monte et s'éclaircit), froissement, clac doux et plein en main, lotus qui s'ouvre (cithare la4 ré5 fa#5 + pétales), chien armé, petite goutte.
  - l'arme sort de l'eau (remous qui monte) : demandé 0.00 -> 0.28 s ; mesuré (bande 150-1500 Hz) : début 0.09, max 0.26, fin 0.32 s
  - froissement : **0.340** à l'aveugle (demandé 0.340, écart +0 ms) ; 0.341 près de l'instant demandé — crête locale -10.3 dBFS
  - calée en main (clac doux et plein) : **0.398** à l'aveugle (demandé 0.400, écart -2 ms) ; 0.400 près de l'instant demandé — crête locale -5.9 dBFS
  - chien armé (clic) : **0.499** à l'aveugle (demandé 0.500, écart -1 ms) ; 0.500 près de l'instant demandé — crête locale -6.7 dBFS
  - lotus, note 1 (A4) : **0.458** à l'aveugle (demandé 0.460, écart -2 ms) ; 0.460 près de l'instant demandé — crête locale -9.6 dBFS
  - lotus, note 2 (D5) : **0.538** à l'aveugle (demandé 0.540, écart -2 ms) ; 0.541 près de l'instant demandé — crête locale -8.5 dBFS
  - lotus, note 3 (F#5) : **0.619** à l'aveugle (demandé 0.620, écart -1 ms) ; 0.630 près de l'instant demandé — crête locale -7.7 dBFS
  - queue de goutte : **0.718** à l'aveugle (demandé 0.720, écart -2 ms) ; 0.720 près de l'instant demandé [repère interne] — crête locale -10.4 dBFS

## DL_Recharge.wav
- durée 2.00 s ; crête -3.6 dBFS ; RMS -23.4 dBFS (150 premières ms -31.0) ; sonie -22.7 (400 premières ms -28.5) ; richesse 16 ; centre 1055 Hz ; < 200 Hz 7 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ / HQ_Recharge (sonie -22,8 / -22,6 / -22,5)
- Loquet et barillet qui bascule ; les graines tirées s'envolent en pétales ; six graines (clic net + goutte la4 si4 ré5 mi5 fa#5 la5) ; CLAC plein + bol très léger ; le lotus se referme puis se rouvre ; chien armé ; goutte « prêt » (ré5).
  - loquet, le barillet bascule : **0.098** à l'aveugle (demandé 0.100, écart -2 ms) ; 0.100 près de l'instant demandé — crête locale -11.6 dBFS
  - les graines tirées s'envolent (souffle + pétales) : **0.358** à l'aveugle (demandé 0.360, écart -2 ms) ; 0.360 près de l'instant demandé — crête locale -15.1 dBFS
  - pétales qui s'envolent : demandé 0.36 -> 0.70 s ; mesuré (bande 1500-6000 Hz) : début 0.36, max 0.41, fin 0.64 s
  - graine 1 (goutte A4 + clic) : **0.797** à l'aveugle (demandé 0.800, écart -3 ms) ; 0.800 près de l'instant demandé — crête locale -7.4 dBFS
  - graine 2 (goutte B4 + clic) : **0.898** à l'aveugle (demandé 0.900, écart -2 ms) ; 0.900 près de l'instant demandé — crête locale -6.9 dBFS
  - graine 3 (goutte D5 + clic) : **0.998** à l'aveugle (demandé 1.000, écart -2 ms) ; 1.000 près de l'instant demandé — crête locale -6.1 dBFS
  - graine 4 (goutte E5 + clic) : **1.098** à l'aveugle (demandé 1.100, écart -2 ms) ; 1.100 près de l'instant demandé — crête locale -5.7 dBFS
  - graine 5 (goutte F#5 + clic) : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.200 près de l'instant demandé — crête locale -6.8 dBFS
  - graine 6 (goutte A5 + clic) : **1.298** à l'aveugle (demandé 1.300, écart -2 ms) ; 1.300 près de l'instant demandé — crête locale -5.0 dBFS
  - le barillet se referme (CLAC) : **1.358** à l'aveugle (demandé 1.360, écart -2 ms) ; 1.360 près de l'instant demandé — crête locale -3.6 dBFS
  - le lotus se referme (pétales) : **1.500** à l'aveugle (demandé 1.500, écart -0 ms) ; 1.502 près de l'instant demandé — crête locale -13.6 dBFS
  - lotus : se referme puis se rouvre : demandé 1.50 -> 1.72 s ; mesuré (bande 1500-6000 Hz) : début 1.50, max 1.65, fin 1.72 s
  - chien armé (clic) : **1.799** à l'aveugle (demandé 1.800, écart -1 ms) ; 1.801 près de l'instant demandé — crête locale -9.8 dBFS
  - goutte « prêt » : **1.879** à l'aveugle (demandé 1.880, écart -1 ms) ; 1.881 près de l'instant demandé — crête locale -14.6 dBFS

## DL_Inspect.wav
- durée 4.20 s ; crête -3.9 dBFS ; RMS -19.0 dBFS (150 premières ms -19.0) ; sonie -18.8 (400 premières ms -18.9) ; richesse 15 ; centre 698 Hz ; < 200 Hz 7 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / WG / HQ_Inspect (sonie -18,9 / -19,0 / -18,7 ; RQ -18,1)
- Petite musique originale : cithare ré4 la4 / ré3 fa#4 mi4 si3 ré4 la4 fa#4 / ré4, flûte la4 si4 ré5 la4 fa#4 à partir de 2,2. Étoffe, six pétales (un froissement + une goutte accordée), grosse goutte + bol, deuxième goutte, souffle, bouche qui s'ouvre, vent et pétales, lotus qui se replie, clac doux.
  - on lève l'arme (étoffe) : demandé 0.00 -> 0.45 s ; mesuré (bande 1000-5000 Hz) : début 0.03, max 0.29, fin 0.45 s
  - pétale 1 + note A4 : **0.499** à l'aveugle (demandé 0.500, écart -1 ms) ; 0.511 près de l'instant demandé — crête locale -7.8 dBFS
  - pétale 2 + note B4 : **0.619** à l'aveugle (demandé 0.620, écart -1 ms) ; 0.627 près de l'instant demandé — crête locale -9.6 dBFS
  - pétale 3 + note D5 : **0.739** à l'aveugle (demandé 0.740, écart -1 ms) ; 0.744 près de l'instant demandé — crête locale -10.9 dBFS
  - pétale 4 + note E5 : **0.860** à l'aveugle (demandé 0.860, écart -0 ms) ; 0.868 près de l'instant demandé — crête locale -10.8 dBFS
  - pétale 5 + note F#5 : **0.979** à l'aveugle (demandé 0.980, écart -1 ms) ; 0.988 près de l'instant demandé — crête locale -8.8 dBFS
  - pétale 6 + note A5 : **1.098** à l'aveugle (demandé 1.100, écart -2 ms) ; 1.114 près de l'instant demandé — crête locale -9.2 dBFS
  - grosse goutte, première onde (bol) : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.204 près de l'instant demandé — crête locale -3.9 dBFS
  - deuxième goutte, plus petite : **1.748** à l'aveugle (demandé 1.750, écart -2 ms) ; 1.750 près de l'instant demandé — crête locale -8.0 dBFS
  - on tourne l'arme (souffle) : demandé 2.15 -> 2.45 s ; mesuré (bande 300-2500 Hz) : début 2.15, max 2.42, fin 2.45 s
  - la bouche s'ouvre : **2.600** à l'aveugle (demandé 2.600, écart -0 ms) ; 2.606 près de l'instant demandé — crête locale -9.1 dBFS
  - un souffle emporte des pétales (vent + pétales) : demandé 2.75 -> 3.20 s ; mesuré (bande 1300-5000 Hz) : début 2.78, max 3.09, fin 3.25 s
  - le lotus se replie : demandé 3.45 -> 3.70 s ; mesuré (bande 1500-6000 Hz) : début 3.45, max 3.53, fin 3.73 s
  - calée en main (clac doux) : **3.848** à l'aveugle (demandé 3.850, écart -2 ms) ; 3.851 près de l'instant demandé — crête locale -7.4 dBFS
  - cithare 1 (D4) : **0.037** à l'aveugle (demandé 0.040, écart -3 ms) ; 0.040 près de l'instant demandé [repère interne] — crête locale -9.4 dBFS
  - cithare 2 (A4) : **0.268** à l'aveugle (demandé 0.270, écart -2 ms) ; 0.283 près de l'instant demandé [repère interne] — crête locale -10.9 dBFS
  - cithare 3 (D3) : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.200 près de l'instant demandé [repère interne] — crête locale -3.9 dBFS
  - cithare 4 (F#4) : **1.478** à l'aveugle (demandé 1.480, écart -2 ms) ; 1.480 près de l'instant demandé [repère interne] — crête locale -6.6 dBFS
  - cithare 5 (E4) : **1.748** à l'aveugle (demandé 1.750, écart -2 ms) ; 1.750 près de l'instant demandé [repère interne] — crête locale -8.0 dBFS
  - cithare 6 (B3) : **2.048** à l'aveugle (demandé 2.050, écart -2 ms) ; 2.050 près de l'instant demandé [repère interne] — crête locale -6.7 dBFS
  - cithare 7 (D4) : **2.375** à l'aveugle (demandé 2.380, écart -5 ms) ; 2.380 près de l'instant demandé [repère interne] — crête locale -8.0 dBFS
  - cithare 8 (A4) : **2.800** à l'aveugle (demandé 2.800, écart +0 ms) ; 2.804 près de l'instant demandé [repère interne] — crête locale -5.9 dBFS
  - cithare 9 (F#4) : **3.179** à l'aveugle (demandé 3.180, écart -1 ms) ; 3.181 près de l'instant demandé [repère interne] — crête locale -6.6 dBFS
  - cithare 10 (D4) : **3.848** à l'aveugle (demandé 3.850, écart -2 ms) ; 3.851 près de l'instant demandé [repère interne] — crête locale -7.4 dBFS

## DL_Attente_Libellule.wav
- durée 2.60 s ; crête -2.6 dBFS ; RMS -22.0 dBFS (150 premières ms -37.7) ; sonie -20.8 (400 premières ms -27.9) ; richesse 14 ; centre 1509 Hz ; < 200 Hz 0 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WF_Attente_Croc / RQ_Attente_Lame (sonie -20,5 / -20,7), un poil dessous : c'est minuscule
- Ailes minuscules (battement 39-46 par seconde + froissement fin) qui s'approchent, une goutte quand elle se pose, deux frémissements, elle repart.
  - la libellule arrive (s'approche) : demandé 0.00 -> 0.70 s ; mesuré (bande 1300-5600 Hz) : début 0.32, max 0.66, fin 0.70 s
  - elle se pose (goutte) : **0.699** à l'aveugle (demandé 0.700, écart -1 ms) ; 0.701 près de l'instant demandé — crête locale -2.6 dBFS
  - frémissement d'ailes 1 : **1.201** à l'aveugle (demandé 1.200, écart +1 ms) ; 1.204 près de l'instant demandé — crête locale -5.2 dBFS
  - frémissement d'ailes 2 : **1.451** à l'aveugle (demandé 1.450, écart +1 ms) ; 1.454 près de l'instant demandé — crête locale -4.0 dBFS
  - elle repart : **1.902** à l'aveugle (demandé 1.900, écart +2 ms) ; 1.904 près de l'instant demandé — crête locale -10.3 dBFS
  - elle s'éloigne : demandé 1.90 -> 2.50 s ; mesuré (bande 1300-5600 Hz) : début 1.90, max 1.94, fin 2.30 s

## DL_Attente_Rosee.wav
- durée 1.80 s ; crête -2.8 dBFS ; RMS -20.2 dBFS (150 premières ms -53.7) ; sonie -20.2 (400 premières ms -24.4) ; richesse 13 ; centre 598 Hz ; < 200 Hz 0 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : entre WF_Attente_Fume et WF_Attente_Croc (sonie -19,5 / -20,5)
- La goutte roule deux fois (glissé liquide qui tremble), tombe (« ploc » résonant + bol, onde), les pétales frémissent.
  - la goutte roule 1 : **0.348** à l'aveugle (demandé 0.350, écart -2 ms) ; 0.350 près de l'instant demandé — crête locale -9.4 dBFS
  - la goutte roule 2 : **0.848** à l'aveugle (demandé 0.850, écart -2 ms) ; 0.851 près de l'instant demandé — crête locale -9.0 dBFS
  - elle tombe : PLOC résonant : **1.198** à l'aveugle (demandé 1.200, écart -2 ms) ; 1.201 près de l'instant demandé — crête locale -3.5 dBFS
  - les pétales frémissent : demandé 1.30 -> 1.60 s ; mesuré (bande 1500-6000 Hz) : début 1.30, max 1.33, fin 1.44 s

## DL_Kill_1.wav
- durée 0.80 s ; crête -2.5 dBFS ; RMS -16.2 dBFS (150 premières ms -10.6) ; sonie -16.4 (400 premières ms -13.6) ; richesse 12 ; centre 440 Hz ; < 200 Hz 31 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : série : WF -11,2 / RQ -11,7 / HQ -13,5 (sonie des 400 premières ms)
- Kill 1 : une goutte profonde (ré3) + une corde (ré4).
  - le kill : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -2.7 dBFS

## DL_Kill_2.wav
- durée 0.90 s ; crête -1.9 dBFS ; RMS -14.4 dBFS (150 premières ms -10.0) ; sonie -14.5 (400 premières ms -11.4) ; richesse 14 ; centre 525 Hz ; < 200 Hz 21 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : série : WF -10,1 / RQ -10,1 / HQ -11,3
- Kill 2 : deux notes (ré4, la4 à 0,110) + goutte double.
  - le kill : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -2.7 dBFS
  - corde 2 (A4) : **0.108** à l'aveugle (demandé 0.110, écart -2 ms) ; 0.110 près de l'instant demandé [repère interne] — crête locale -1.9 dBFS

## DL_Kill_3.wav
- durée 1.10 s ; crête -1.0 dBFS ; RMS -14.2 dBFS (150 premières ms -9.5) ; sonie -13.9 (400 premières ms -10.0) ; richesse 15 ; centre 755 Hz ; < 200 Hz 19 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : série : WF -9,4 / RQ -9,4 / HQ -9,1
- Kill 3 : trois notes (ré4, fa#4, la4 à 0,180, doublée à l'octave) + éclaboussure.
  - le kill : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -1.0 dBFS
  - corde 2 (F#4) : **0.088** à l'aveugle (demandé 0.090, écart -2 ms) ; 0.090 près de l'instant demandé [repère interne] — crête locale -1.4 dBFS
  - corde 3 (A4) : **0.178** à l'aveugle (demandé 0.180, écart -2 ms) ; 0.180 près de l'instant demandé [repère interne] — crête locale -1.4 dBFS
  - éclaboussure : **0.178** à l'aveugle (demandé 0.180, écart -2 ms) ; 0.189 près de l'instant demandé [repère interne] — crête locale -2.2 dBFS

## DL_Kill_4.wav
- durée 1.30 s ; crête -1.5 dBFS ; RMS -11.7 dBFS (150 premières ms -9.9) ; sonie -11.0 (400 premières ms -8.7) ; richesse 15 ; centre 1020 Hz ; < 200 Hz 7 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : série : WF -8,7 / RQ -8,6 / HQ -7,4
- Kill 4 : montée rapide de cinq notes (ré mi fa# la si) + flûte qui s'élance jusqu'au la5 + remous et gerbe.
  - le kill : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -1.6 dBFS
  - corde 2 (E4) : **0.065** à l'aveugle (demandé 0.065, écart -0 ms) ; 0.065 près de l'instant demandé [repère interne] — crête locale -1.8 dBFS
  - corde 3 (F#4) : **0.128** à l'aveugle (demandé 0.130, écart -2 ms) ; 0.132 près de l'instant demandé [repère interne] — crête locale -1.5 dBFS
  - corde 4 (A4) : **0.194** à l'aveugle (demandé 0.195, écart -1 ms) ; 0.195 près de l'instant demandé [repère interne] — crête locale -1.5 dBFS
  - corde 5 (B4) : **0.259** à l'aveugle (demandé 0.260, écart -1 ms) ; 0.260 près de l'instant demandé [repère interne] — crête locale -1.5 dBFS
  - éclaboussure : **0.259** à l'aveugle (demandé 0.262, écart -3 ms) ; 0.262 près de l'instant demandé [repère interne] — crête locale -1.5 dBFS

## DL_Kill_5.wav
- durée 2.20 s ; crête -1.0 dBFS ; RMS -11.8 dBFS (150 premières ms -8.9) ; sonie -11.2 (400 premières ms -7.8) ; richesse 15 ; centre 992 Hz ; < 200 Hz 21 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : série : WF -7,6 / RQ -7,5 / HQ -6,4 (un poil sous le Hollyquill)
- Kill 5, ÉCLOSION (le plus fort ; 6+ = le même un peu plus aigu) : whoomp bref (effacé à 0,12), grand arpège ré3 -> la5 dont chaque corde se détache (0 à 0,485), puis la flûte (ré5 -> ré6 dès 0,535), les bols (ré3 + ré2) et tous les pétales prennent la place, pluie de gouttes.
  - le kill : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -1.2 dBFS
  - corde 2 (A3) : **0.089** à l'aveugle (demandé 0.090, écart -1 ms) ; 0.091 près de l'instant demandé [repère interne] — crête locale -1.1 dBFS
  - corde 3 (D4) : **0.160** à l'aveugle (demandé 0.160, écart +0 ms) ; 0.164 près de l'instant demandé [repère interne] — crête locale -1.2 dBFS
  - corde 4 (F#4) : **0.224** à l'aveugle (demandé 0.225, écart -1 ms) ; 0.226 près de l'instant demandé [repère interne] — crête locale -1.3 dBFS
  - corde 5 (A4) : **0.290** à l'aveugle (demandé 0.290, écart -0 ms) ; 0.298 près de l'instant demandé [repère interne] — crête locale -1.0 dBFS
  - corde 6 (D5) : **0.355** à l'aveugle (demandé 0.355, écart -0 ms) ; 0.356 près de l'instant demandé [repère interne] — crête locale -1.1 dBFS
  - corde 7 (F#5) : **0.422** à l'aveugle (demandé 0.420, écart +2 ms) ; 0.422 près de l'instant demandé [repère interne] — crête locale -1.2 dBFS
  - corde 8 (A5) : **0.484** à l'aveugle (demandé 0.485, écart -1 ms) ; 0.486 près de l'instant demandé [repère interne] — crête locale -1.0 dBFS

## DL_Finisher.wav
- durée 2.80 s ; crête -2.5 dBFS ; RMS -17.7 dBFS (150 premières ms -14.9) ; sonie -17.5 (400 premières ms -17.9) ; richesse 15 ; centre 737 Hz ; < 200 Hz 34 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / WG / RQ_Finisher (sonie -17,7 / -17,4 / -17,0), HQ -17,0
- MIRROR POND : ploc grave + souffle, trois ondes, grands pétales qui montent et se referment (« toum »), suspens (flûte la4 -> ré5, un battement), ÉCLOSION (whoomp + accord de ré + bol + pétales), quatre gouttes (fa#5 la5 si5 ré6), l'eau se retire.
  - ploc grave + souffle : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -7.3 dBFS
  - onde 1 : **0.098** à l'aveugle (demandé 0.100, écart -2 ms) ; 0.090 près de l'instant demandé — crête locale -6.2 dBFS
  - onde 2 : **0.246** à l'aveugle (demandé 0.250, écart -4 ms) ; 0.250 près de l'instant demandé — crête locale -11.4 dBFS
  - onde 3 : **0.400** à l'aveugle (demandé 0.400, écart -0 ms) ; 0.404 près de l'instant demandé — crête locale -10.7 dBFS
  - les grands pétales montent et se referment : demandé 0.35 -> 0.85 s ; mesuré (bande 1500-6000 Hz) : début 0.38, max 0.56, fin 0.85 s
  - le bouton est clos (« toum » mat) : **0.848** à l'aveugle (demandé 0.850, écart -2 ms) ; 0.854 près de l'instant demandé — crête locale -6.2 dBFS
  - battement : **1.047** à l'aveugle (demandé 1.050, écart -3 ms) ; 1.050 près de l'instant demandé — crête locale -7.9 dBFS
  - note tenue qui monte : demandé 0.85 -> 1.30 s ; mesuré (bande 380-700 Hz) : début 0.85, max 1.25, fin 1.30 s
  - ÉCLOSION : **1.298** à l'aveugle (demandé 1.300, écart -2 ms) ; 1.300 près de l'instant demandé — crête locale -2.8 dBFS
  - petite goutte 1 (F#5) : **1.398** à l'aveugle (demandé 1.400, écart -2 ms) ; 1.389 près de l'instant demandé — crête locale -3.5 dBFS
  - petite goutte 2 (A5) : **1.498** à l'aveugle (demandé 1.500, écart -2 ms) ; 1.507 près de l'instant demandé — crête locale -2.9 dBFS
  - petite goutte 3 (B5) : **1.597** à l'aveugle (demandé 1.600, écart -3 ms) ; 1.608 près de l'instant demandé — crête locale -5.8 dBFS
  - petite goutte 4 (D6) : **1.697** à l'aveugle (demandé 1.700, écart -3 ms) ; 1.701 près de l'instant demandé — crête locale -5.6 dBFS
  - l'eau se retire : demandé 2.30 -> 2.80 s ; mesuré (bande 150-2500 Hz) : début 2.30, max 2.45, fin 2.68 s

## DL_Finisher_Special.wav
- durée 3.90 s ; crête -2.8 dBFS ; RMS -17.0 dBFS (150 premières ms -14.8) ; sonie -16.5 (400 premières ms -18.8) ; richesse 15 ; centre 940 Hz ; < 200 Hz 24 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : WF / RQ_Finisher_Special (sonie -16,5 / -15,8), HQ -16,2
- KOI ASCENSION : ploc très grave, deux remous qui tournent de plus en plus vite, bouton clos, BOND (double gerbe + flûte ré5 -> ré6 d'un trait), elles replongent, ÉCLOSION D'OR (accord large, bol grave, whoomp, arpège), pluie de pétales et de gouttes, l'eau se retire.
  - ploc très grave + souffle : **0.000** à l'aveugle (demandé 0.000, écart +0 ms) ; 0.000 près de l'instant demandé — crête locale -8.3 dBFS
  - deux remous qui tournent : demandé 0.10 -> 0.95 s ; mesuré (bande 250-2500 Hz) : début 0.10, max 0.84, fin 0.95 s
  - le bouton est clos : **0.947** à l'aveugle (demandé 0.950, écart -3 ms) ; 0.953 près de l'instant demandé — crête locale -8.3 dBFS
  - BOND (1re gerbe) : **1.049** à l'aveugle (demandé 1.050, écart -1 ms) ; 1.050 près de l'instant demandé — crête locale -5.5 dBFS
  - BOND (2e gerbe) : **1.076** à l'aveugle (demandé 1.090, écart -14 ms) ; 1.081 près de l'instant demandé [repère interne] — crête locale -3.4 dBFS
  - la flûte arrive au ré6 (hauteur suivie) : **1.440** (demandé 1.450, écart -10 ms)
  - la 1re replonge : **1.848** à l'aveugle (demandé 1.850, écart -2 ms) ; 1.850 près de l'instant demandé — crête locale -11.2 dBFS
  - la 2e replonge : **1.919** à l'aveugle (demandé 1.920, écart -1 ms) ; 1.920 près de l'instant demandé — crête locale -9.6 dBFS
  - ÉCLOSION D'OR : **1.999** à l'aveugle (demandé 2.000, écart -1 ms) ; 1.999 près de l'instant demandé — crête locale -3.5 dBFS
  - pluie de pétales et de gouttes : demandé 2.15 -> 3.30 s ; mesuré (bande 1300-6000 Hz) : début 2.15, max 2.15, fin 3.18 s
  - l'eau se retire : demandé 3.30 -> 3.90 s ; mesuré (bande 150-2500 Hz) : début 3.30, max 3.30, fin 3.79 s
