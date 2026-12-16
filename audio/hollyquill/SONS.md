# Sons du bundle « HOLLYQUILL » (Sheriff + couteau) — synthèse : audio/hollyquill/hollyquill_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du
fichier (= début de l'action en jeu), MESURÉS dans le .wav : attaque = passage à 30 % de la montée de
l'enveloppe dans la bande indiquée (bs.attaque) ; souffles = maximum de l'enveloppe lissée (20 ms) ; zones =
début / maximum / fin de l'énergie (seuil 25 %) dans la bande. « Repère interne » = pas un moment du contrat.
Sonie = pondération K simplifiée sans porte (pour comparer des timbres différents à RMS égal) ; richesse =
nombre de tiers d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort.

## Pour caler et équilibrer
- **Tir** : lancer la détonation licenciée, HQ_Tir_Couche et HQ_Tir_Meca au même instant (attaques à 0,000).
  HQ_Tir_Couche est déjà 8 dB sous une détonation normalisée (crête -8 dBFS) : le jouer au MÊME Volume que la
  détonation. HQ_Tir_Meca est au niveau de Basique_Tir_Meca (même Volume que lui, ≈ 0,45 x la détonation).
- **Série de kills HQ_Kill_1..5** : fort crescendo dans les fichiers (sonie des 400 premières ms -13.5 -> -11.3 -> -9.1 -> -7.4 -> -6.4 ;
  richesse 4 -> 7 -> 9 -> 11 -> 15) renforcé par VOL_KILL progressif dans AnimsHollyquill (1,15 -> 1,72).
  6e et plus : rejouer le 5 un peu plus aigu (PlaybackSpeed 1,03 / 1,06 / 1,09…).
- **Swishs du couteau** : sommet à 0,040 s ; les lancer 40 ms AVANT l'instant où la lame passe (ou au milieu
  du geste, comme aujourd'hui) ; crête -3 dBFS, à régler à l'oreille contre les swishs actuels.
- Si une animation est accélérée, régler PlaybackSpeed dans le même rapport.

## HQ_Tir_Couche.wav
- durée 0.80 s ; crête -8.0 dBFS ; RMS -25.3 dBFS (RMS des 150 premières ms -18.9 dBFS) ; sonie -23.1 ; richesse 16 ; centre 2776 Hz ; > 8 kHz 0.03 % ; > 10 kHz 0.001 %
- référence de niveau : 8 dB sous une détonation normalisée (proxy WG_Tir : crête -1, RMS150 -10,9) -> crête -8, RMS150 -18,9
- Couche d'hiver du tir, SOUS la détonation licenciée : craquement de glace sec (fractures en 25 ms + « piou » de glace), bouffée de neige poudreuse avec sa masse grave, grelots qui retombent (4 secousses de plus en plus faibles), éclats dorés.
  - craquement de glace (poser la détonation ici) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -8.0 dBFS
  - grelots (1re secousse) : **0.016** (demandé 0.014, écart +2 ms) [repère interne] — crête locale -9.4 dBFS
  - souffle de neige + grelots qui retombent : demandé 0.00 -> 0.60 s ; mesuré (bande 2000- Hz) : début 0.00, max 0.02, fin 0.34 s

## HQ_Tir_Meca.wav
- durée 0.16 s ; crête -1.0 dBFS ; RMS -17.4 dBFS (RMS des 150 premières ms -17.1 dBFS) ; sonie -16.1 ; richesse 16 ; centre 1698 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 %
- référence de niveau : Basique_Tir_Meca (crête -1, RMS150 -17,1 ; fichier plus court : 0,16 s contre 0,35 s, on compare les 150 premières ms)
- Le chien s'abat (clac sec + carcasse laquée qui sonne + masse ; la garniture d'or tinte à peine) et le barillet indexe à 0,075 (« tk » + éclat cristallin minuscule). Aucune détonation.
  - le chien s'abat : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.0 dBFS
  - le barillet indexe : **0.075** (demandé 0.075, écart -0 ms) [repère interne] — crête locale -4.0 dBFS

## HQ_Vide.wav
- durée 0.30 s ; crête -1.5 dBFS ; RMS -22.7 dBFS (RMS des 150 premières ms -19.7 dBFS) ; sonie -20.8 ; richesse 15 ; centre 2398 Hz ; > 8 kHz 0.05 % ; > 10 kHz 0.004 %
- référence de niveau : Basique_Vide (crête -1, RMS150 -20,2, RMS -23,3)
- Tir à vide : clic sec et creux + un grelot minuscule (une bille, deux rebonds) + petit index.
  - clic sec : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.5 dBFS
  - minuscule tintement (grelot) : **0.000** (demandé 0.008, écart -8 ms) [repère interne] — crête locale -1.5 dBFS
  - index : **0.075** (demandé 0.075, écart -0 ms) [repère interne] — crête locale -6.1 dBFS

## HQ_Sortie.wav
- durée 0.80 s ; crête -1.0 dBFS ; RMS -20.9 dBFS (RMS des 150 premières ms -28.4 dBFS) ; sonie -19.6 ; richesse 16 ; centre 1543 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Sortie (crête -1, RMS -21,0)
- Sortie : froissement de piquants + souffle du tour (sommet 0,22), calé dans la main (clac + grelots), chien armé, les piquants se hérissent pendant que les 6 ampoules s'allument (glockenspiel do ré mi sol la do).
  - départ : froissement de piquants + souffle : demandé 0.00 -> 0.24 s ; mesuré (bande 1500- Hz) : début 0.00, max 0.05, fin 0.27 s
  - sommet du tour (whoosh) : **0.220** (demandé 0.220, écart +0 ms)
  - calé : clac franc : **0.340** (demandé 0.340, écart +0 ms) — crête locale -2.6 dBFS
  - grelots : **0.349** (demandé 0.342, écart +7 ms) [repère interne] — crête locale -6.2 dBFS
  - chien armé (clic) : **0.400** (demandé 0.400, écart +0 ms) — crête locale -1.0 dBFS
  - ampoule 1 (C6) : **0.440** (demandé 0.440, écart +0 ms) — crête locale -11.2 dBFS
  - ampoule 2 (D6) : **0.483** (demandé 0.480, écart +3 ms) — crête locale -13.1 dBFS
  - ampoule 3 (E6) : **0.524** (demandé 0.520, écart +4 ms) — crête locale -12.5 dBFS
  - ampoule 4 (G6) : **0.569** (demandé 0.560, écart +9 ms) — crête locale -10.9 dBFS
  - ampoule 5 (A6) : **0.602** (demandé 0.600, écart +2 ms) — crête locale -9.4 dBFS
  - ampoule 6 (C7) : **0.646** (demandé 0.640, écart +6 ms) — crête locale -12.4 dBFS
  - les piquants se hérissent : demandé 0.42 -> 0.62 s ; mesuré (bande 4500- Hz) : début 0.37, max 0.41, fin 0.61 s

## HQ_Recharge.wav
- durée 2.00 s ; crête -1.0 dBFS ; RMS -24.0 dBFS (RMS des 150 premières ms -29.0 dBFS) ; sonie -22.5 ; richesse 16 ; centre 1815 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Recharge (crête -1, RMS -24,6)
- Recharge : loquet + glissé du barillet, éjection (cliquetis de laiton) + froissement, douilles qui tintent puis tombent mat dans la neige, 6 cartouches (clic net + boîte à musique do ré mi sol la do), CLAC + grelots, secousse des piquants (neige qui tombe), chien armé, scintillement « prêt ».
  - loquet (clic) : **0.100** (demandé 0.100, écart -0 ms) — crête locale -10.3 dBFS
  - le barillet bascule (glissé) : demandé 0.10 -> 0.21 s ; mesuré (bande 2000-7000 Hz) : début 0.05, max 0.11, fin 0.20 s
  - la tige pousse les douilles (cliquetis) : **0.360** (demandé 0.360, écart +0 ms) — crête locale -11.7 dBFS
  - les douilles tombent (tintements légers) : demandé 0.40 -> 0.60 s ; mesuré (bande 2800-5000 Hz) : début 0.36, max 0.42, fin 0.60 s
  - douille dans la neige 1 (mat) : **0.622** (demandé 0.620, écart +2 ms) — crête locale -11.6 dBFS
  - douille dans la neige 2 (mat) : **0.702** (demandé 0.700, écart +2 ms) — crête locale -12.9 dBFS
  - cartouche 1 : clic net : **0.800** (demandé 0.800, écart +0 ms) — crête locale -7.8 dBFS
  - cartouche 1 : note de boîte à musique (C6) : **0.802** (demandé 0.802, écart +0 ms) [repère interne] — crête locale -10.4 dBFS
  - cartouche 2 : clic net : **0.900** (demandé 0.900, écart +0 ms) — crête locale -7.9 dBFS
  - cartouche 2 : note de boîte à musique (D6) : **0.905** (demandé 0.902, écart +3 ms) [repère interne] — crête locale -12.3 dBFS
  - cartouche 3 : clic net : **1.000** (demandé 1.000, écart -0 ms) — crête locale -7.4 dBFS
  - cartouche 3 : note de boîte à musique (E6) : **1.001** (demandé 1.002, écart -1 ms) [repère interne] — crête locale -7.4 dBFS
  - cartouche 4 : clic net : **1.100** (demandé 1.100, écart +0 ms) — crête locale -7.8 dBFS
  - cartouche 4 : note de boîte à musique (G6) : **1.100** (demandé 1.102, écart -2 ms) [repère interne] — crête locale -7.8 dBFS
  - cartouche 5 : clic net : **1.200** (demandé 1.200, écart -0 ms) — crête locale -7.5 dBFS
  - cartouche 5 : note de boîte à musique (A6) : **1.200** (demandé 1.202, écart -2 ms) [repère interne] — crête locale -7.5 dBFS
  - cartouche 6 : clic net : **1.300** (demandé 1.300, écart +0 ms) — crête locale -7.8 dBFS
  - cartouche 6 : note de boîte à musique (C7) : **1.304** (demandé 1.302, écart +2 ms) [repère interne] — crête locale -7.8 dBFS
  - FERMETURE (CLAC, le plus fort) : **1.360** (demandé 1.360, écart +0 ms) — crête locale -1.0 dBFS
  - grelots : **1.366** (demandé 1.363, écart +3 ms) [repère interne] — crête locale -1.0 dBFS
  - secousse des piquants + neige qui tombe : demandé 1.50 -> 1.70 s ; mesuré (bande 4500- Hz) : début 1.45, max 1.73, fin 1.75 s
  - chien armé (clic) : **1.720** (demandé 1.720, écart -0 ms) — crête locale -8.9 dBFS
  - scintillement « prêt » : **1.800** (demandé 1.800, écart +0 ms) — crête locale -22.0 dBFS

## HQ_Inspect.wav
- durée 3.60 s ; crête -2.0 dBFS ; RMS -20.5 dBFS (RMS des 150 premières ms -21.6 dBFS) ; sonie -18.7 ; richesse 16 ; centre 2068 Hz ; > 8 kHz 0.02 % ; > 10 kHz 0.000 %
- référence de niveau : WG_Inspect (même durée 3,6 s ; crête -2, RMS -19,8)
- Inspection : souffle, crêtes qui se hérissent en vague + arpège cristallin (8 cloches de sol à do aigu), 12 cliquets de bois de la pomme de pin qui ralentissent, bascule, secousse (neige + grelots), retour en main, calé (clac + tintement), piquants qui se recouchent.
  - on lève l'arme (souffle, max) : **0.120** (demandé 0.120, écart +0 ms)
  - les crêtes se hérissent en vague : demandé 0.45 -> 0.95 s ; mesuré (bande 4500- Hz) : début 0.50, max 0.92, fin 1.00 s
  - arpège 1 (G5) : **0.460** (demandé 0.460, écart -0 ms) — crête locale -11.7 dBFS
  - arpège 2 (C6) : **0.524** (demandé 0.524, écart -0 ms) — crête locale -9.1 dBFS
  - arpège 3 (E6) : **0.590** (demandé 0.588, écart +2 ms) — crête locale -8.6 dBFS
  - arpège 4 (G6) : **0.652** (demandé 0.652, écart +0 ms) — crête locale -7.1 dBFS
  - arpège 5 (C7) : **0.716** (demandé 0.716, écart +0 ms) — crête locale -6.2 dBFS
  - arpège 6 (E7) : **0.785** (demandé 0.780, écart +5 ms) — crête locale -6.2 dBFS
  - arpège 7 (G7) : **0.847** (demandé 0.844, écart +3 ms) — crête locale -5.4 dBFS
  - arpège 8 (C8) : **0.908** (demandé 0.908, écart +0 ms) — crête locale -6.6 dBFS
  - cliquet de bois 1 : **1.050** (demandé 1.050, écart +0 ms) — crête locale -4.2 dBFS
  - cliquet de bois 2 : **1.079** (demandé 1.079, écart -0 ms) — crête locale -2.4 dBFS
  - cliquet de bois 3 : **1.112** (demandé 1.112, écart +0 ms) — crête locale -3.2 dBFS
  - cliquet de bois 4 : **1.148** (demandé 1.148, écart +0 ms) — crête locale -3.3 dBFS
  - cliquet de bois 5 : **1.189** (demandé 1.189, écart -0 ms) — crête locale -3.2 dBFS
  - cliquet de bois 6 : **1.234** (demandé 1.234, écart -0 ms) — crête locale -4.4 dBFS
  - cliquet de bois 7 : **1.286** (demandé 1.286, écart +0 ms) — crête locale -3.1 dBFS
  - cliquet de bois 8 : **1.343** (demandé 1.343, écart +0 ms) — crête locale -4.1 dBFS
  - cliquet de bois 9 : **1.407** (demandé 1.407, écart -0 ms) — crête locale -5.1 dBFS
  - cliquet de bois 10 : **1.479** (demandé 1.479, écart +0 ms) — crête locale -5.3 dBFS
  - cliquet de bois 11 : **1.560** (demandé 1.560, écart -0 ms) — crête locale -6.2 dBFS
  - cliquet de bois 12 : **1.650** (demandé 1.650, écart +0 ms) — crête locale -5.7 dBFS
  - bascule sur l'autre flanc (souffle, max) : **1.970** (demandé 1.970, écart +0 ms)
  - secousse : bouffée de neige + grelots : **2.351** (demandé 2.350, écart +1 ms) — crête locale -4.3 dBFS
  - tour pour revenir en main (souffle, max) : **3.080** (demandé 3.080, écart +0 ms)
  - calé (clac + tintement) : **3.280** (demandé 3.280, écart -0 ms) — crête locale -2.0 dBFS
  - les piquants se recouchent : demandé 3.30 -> 3.45 s ; mesuré (bande 4500- Hz) : début 3.27, max 3.29, fin 3.43 s

## HQ_Attente_Ebroue.wav
- durée 1.60 s ; crête -3.0 dBFS ; RMS -21.5 dBFS (RMS des 150 premières ms -34.3 dBFS) ; sonie -19.0 ; richesse 16 ; centre 3103 Hz ; > 8 kHz 0.04 % ; > 10 kHz 0.001 %
- référence de niveau : pas de rôle existant : gestes d'arme comme WG_Inspect (crête -2, RMS -19,8), -1,5 dB
- Attente « le hérisson s'ébroue » : piquants qui tremblent (15 Hz), grelots secoués au même rythme, bouffée de neige douce, petit clic de fin.
  - tremblement (froissement vibrant) : demandé 0.10 -> 0.60 s ; mesuré (bande 4500- Hz) : début 0.17, max 0.38, fin 0.59 s
  - grelots : **0.351** (demandé 0.350, écart +1 ms) — crête locale -8.1 dBFS
  - bouffée de neige douce : **0.707** (demandé 0.700, écart +7 ms) — crête locale -6.1 dBFS
  - petit clic de fin : **1.200** (demandé 1.200, écart -0 ms) — crête locale -5.8 dBFS

## HQ_Attente_Barillet.wav
- durée 1.40 s ; crête -2.0 dBFS ; RMS -23.0 dBFS (RMS des 150 premières ms -23.4 dBFS) ; sonie -21.8 ; richesse 14 ; centre 1388 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : pas de rôle existant : gestes d'arme, entre Basique_Inspect et WG_Inspect
- Attente : le barillet pomme de pin tourne (10 cliquets de bois qui ralentissent), s'arrête (clic + petite cloche en sol).
  - cliquet de bois 1 : **0.121** (demandé 0.120, écart +1 ms) — crête locale -4.0 dBFS
  - cliquet de bois 2 : **0.177** (demandé 0.176, écart +1 ms) — crête locale -4.4 dBFS
  - cliquet de bois 3 : **0.240** (demandé 0.239, écart +1 ms) — crête locale -4.4 dBFS
  - cliquet de bois 4 : **0.311** (demandé 0.310, écart +1 ms) — crête locale -4.8 dBFS
  - cliquet de bois 5 : **0.390** (demandé 0.389, écart +1 ms) — crête locale -4.9 dBFS
  - cliquet de bois 6 : **0.478** (demandé 0.477, écart +1 ms) — crête locale -5.2 dBFS
  - cliquet de bois 7 : **0.577** (demandé 0.576, écart +1 ms) — crête locale -5.3 dBFS
  - cliquet de bois 8 : **0.688** (demandé 0.687, écart +1 ms) — crête locale -5.7 dBFS
  - cliquet de bois 9 : **0.812** (demandé 0.811, écart +1 ms) — crête locale -5.9 dBFS
  - cliquet de bois 10 : **0.951** (demandé 0.950, écart +1 ms) — crête locale -6.4 dBFS
  - arrêt (clic + petite cloche) : **1.050** (demandé 1.050, écart +0 ms) — crête locale -2.0 dBFS

## HQ_Kill_1.wav
- durée 0.65 s ; crête -2.5 dBFS ; RMS -16.5 dBFS (RMS des 150 premières ms -10.6 dBFS) ; sonie -15.6 ; richesse 4 ; centre 1120 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : crescendo Hollyquill 1/5 (crête -2,5, sonie 400 ms -13,5 — discret, 1 note C6)
- Kill 1 (le plus discret et grave) : léger « tchk » de piquants + givre fin + UNE cloche cristalline chaude (do C6) doublée boîte à musique.
  - le kill (piquants hérissés + tic de givre + cloche) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -2.5 dBFS

## HQ_Kill_2.wav
- durée 0.90 s ; crête -1.8 dBFS ; RMS -16.1 dBFS (RMS des 150 premières ms -12.6 dBFS) ; sonie -14.5 ; richesse 7 ; centre 1645 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : crescendo Hollyquill 2/5 (crête -1,8, sonie 400 ms -11,3 : +2,2 dB, 2 notes E6->G6 + grelot)
- Kill 2 (plus haut et plus fort) : DEUX cloches détachées en crescendo (mi E6 -> sol G6, 0,13 s) + première secousse de grelots sur le sol.
  - le kill (piquants hérissés + tic de givre + cloche) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -2.8 dBFS
  - note 2 (G6) : **0.130** (demandé 0.130, écart +0 ms) [repère interne] — crête locale -1.8 dBFS

## HQ_Kill_3.wav
- durée 1.18 s ; crête -1.2 dBFS ; RMS -14.1 dBFS (RMS des 150 premières ms -12.6 dBFS) ; sonie -12.2 ; richesse 9 ; centre 2044 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 %
- référence de niveau : crescendo Hollyquill 3/5 (crête -1,2, sonie 400 ms -9,1 : +2,2 dB, 3 notes G6->A6->C7 + corps + glock)
- Kill 3 (plus large et rythmé) : TROIS cloches montantes (sol G6 -> la A6 -> do C7, 0,11 s) + do chaud C6 dessous + glockenspiel sur le C7 + 4 secousses de grelots + 7 paillettes.
  - le kill (piquants hérissés + tic de givre + cloche) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -2.7 dBFS
  - note 2 (A6) : **0.110** (demandé 0.110, écart +0 ms) [repère interne] — crête locale -3.9 dBFS
  - note 3 (C7) : **0.220** (demandé 0.220, écart +0 ms) [repère interne] — crête locale -1.2 dBFS

## HQ_Kill_4.wav
- durée 1.48 s ; crête -1.0 dBFS ; RMS -12.5 dBFS (RMS des 150 premières ms -10.5 dBFS) ; sonie -10.3 ; richesse 11 ; centre 2566 Hz ; > 8 kHz 0.03 % ; > 10 kHz 0.001 %
- référence de niveau : crescendo Hollyquill 4/5 (crête -1,0, sonie 400 ms -7,4 : +1,7 dB vs Kill 3, 1,0 dB sous Kill 5)
- Kill 4 (grand crescendo pré-Ace) : boum grave + grosse caisse feutrée + accord chaud C5-G5-C6 + QUATRE cloches fanfare montantes (do C7 -> ré D7 -> mi E7 -> sol G7, 0,095 s) doublées glockenspiel + couronne G6 + 6 secousses de grelots + pluie de 22 paillettes.
  - le kill (piquants hérissés + tic de givre + cloche) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.6 dBFS
  - note 2 (D7) : **0.104** (demandé 0.095, écart +9 ms) [repère interne] — crête locale -2.5 dBFS
  - note 3 (E7) : **0.190** (demandé 0.190, écart -0 ms) [repère interne] — crête locale -2.9 dBFS
  - note 4 (G7) : **0.290** (demandé 0.290, écart +0 ms) [repère interne] — crête locale -1.1 dBFS

## HQ_Kill_5.wav
- durée 1.70 s ; crête -1.0 dBFS ; RMS -12.0 dBFS (RMS des 150 premières ms -7.7 dBFS) ; sonie -10.1 ; richesse 15 ; centre 2223 Hz ; > 8 kHz 0.04 % ; > 10 kHz 0.003 %
- référence de niveau : Basique_Kill_5 (crête -1, RMS150 -7,0, RMS -13,6, sonie 400 ms -7,5) : sonie +1,2 dB, le plus fort de la série
- Kill 5 (le plus fort ; 6+ = le même un peu plus aigu) : coup grave + grosse caisse feutrée + accord de fête de 8 cloches (do grave à sol aigu, égrené en 60 ms) qui repart à 0,23 (la-do-mi-sol), 10 grelots secoués 8 fois en rythme, pluie de paillettes jusqu'à 1,5 s.
  - le kill (piquants hérissés + tic de givre + cloche) : **0.001** (demandé 0.000, écart +1 ms) — crête locale -1.3 dBFS
  - reprise des cloches (la-do-mi-sol, mesurée sur le do) : **0.250** (demandé 0.240, écart +10 ms) [repère interne] — crête locale -1.2 dBFS

## HQ_Finisher.wav
- durée 2.60 s ; crête -1.0 dBFS ; RMS -18.7 dBFS (RMS des 150 premières ms -18.0 dBFS) ; sonie -17.0 ; richesse 15 ; centre 1805 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WG_Finisher (crête -1, RMS -18,7)
- Finisher : craquement de glace + coup cristallin (le corps gèle), crissement de gel + froissement qui monte (il se roule en boule), la boule tourne (piquants en rotation + motif de boîte à musique mi sol do ré do sol), POP (craquement + boum + accord de 6 cloches + bouffée de neige + grelots), paillettes et neige qui retombent.
  - le corps gèle (craquement + coup cristallin) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -2.8 dBFS
  - il se roule en boule (crissement + froissement qui monte) : demandé 0.10 -> 0.80 s ; mesuré (bande 900- Hz) : début 0.05, max 0.85, fin 0.85 s
  - motif 1 (E6) : **0.840** (demandé 0.840, écart -0 ms) — crête locale -15.3 dBFS
  - motif 2 (G6) : **0.950** (demandé 0.950, écart -0 ms) — crête locale -12.0 dBFS
  - motif 3 (C7) : **1.060** (demandé 1.060, écart +0 ms) — crête locale -10.5 dBFS
  - motif 4 (D7) : **1.177** (demandé 1.170, écart +7 ms) — crête locale -8.7 dBFS
  - motif 5 (C7) : **1.275** (demandé 1.280, écart -5 ms) — crête locale -10.6 dBFS
  - motif 6 (G6) : **1.390** (demandé 1.390, écart -0 ms) — crête locale -9.4 dBFS
  - POP : la boule éclate (craquement, > 1,5 kHz) : **1.500** (demandé 1.500, écart +0 ms) — crête locale -1.0 dBFS
  - POP : la boule éclate (boum, 30-180 Hz) : **1.503** (demandé 1.500, écart +3 ms) [repère interne] — crête locale -1.0 dBFS
  - neige et paillettes qui retombent : demandé 1.50 -> 2.60 s ; mesuré (bande 3000- Hz) : début 1.50, max 1.52, fin 2.16 s

## HQ_Finisher_Special.wav
- durée 3.60 s ; crête -1.0 dBFS ; RMS -17.3 dBFS (RMS des 150 premières ms -18.0 dBFS) ; sonie -16.2 ; richesse 15 ; centre 1491 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WG_Finisher_Special + 1,5 dB (réf. : crête -1, RMS -19,1)
- YULE STORM : éclair de givre (craquement + éclat cristallin + coup grave doux), sapin en spirale (whoosh qui monte en tournoyant + piquants + grelots en crescendo), guirlande (8 notes montantes do ré mi sol la do ré mi), l'étoile (accord de 8 cloches + scintillement), le sapin éclate (boum + glace brisée + grappe de 14 cloches + grelots), tourbillon de vent et de neige.
  - éclair de givre : **0.000** (demandé 0.000, écart +0 ms) — crête locale -6.2 dBFS
  - le sapin jaillit (whoosh qui monte + grelots en crescendo) : demandé 0.15 -> 1.20 s ; mesuré (bande 2300-3700 Hz) : début 0.10, max 1.17, fin 1.25 s
  - guirlande 1 (C6) : **1.220** (demandé 1.220, écart -0 ms) — crête locale -13.8 dBFS
  - guirlande 2 (D6) : **1.342** (demandé 1.335, écart +7 ms) — crête locale -12.4 dBFS
  - guirlande 3 (E6) : **1.455** (demandé 1.450, écart +5 ms) — crête locale -10.2 dBFS
  - guirlande 4 (G6) : **1.574** (demandé 1.565, écart +9 ms) — crête locale -11.0 dBFS
  - guirlande 5 (A6) : **1.685** (demandé 1.680, écart +5 ms) — crête locale -8.8 dBFS
  - guirlande 6 (C7) : **1.796** (demandé 1.795, écart +1 ms) — crête locale -10.1 dBFS
  - guirlande 7 (D7) : **1.915** (demandé 1.910, écart +5 ms) — crête locale -9.8 dBFS
  - guirlande 8 (E7) : **2.034** (demandé 2.025, écart +9 ms) — crête locale -9.7 dBFS
  - l'étoile s'allume (accord ; mesuré sur do5-sol5, absents avant) : **2.099** (demandé 2.100, écart -1 ms) — crête locale -8.1 dBFS
  - le sapin éclate (mesuré sur le boum, 30-180 Hz) : **2.451** (demandé 2.450, écart +1 ms) — crête locale -4.2 dBFS
  - le sapin éclate (glace qui se brise, > 1,5 kHz) : **2.457** (demandé 2.450, écart +7 ms) [repère interne] — crête locale -3.0 dBFS
  - tourbillon de neige : demandé 2.45 -> 3.60 s ; mesuré (bande 300- Hz) : début 2.40, max 2.55, fin 3.29 s

## HQK_Sortie.wav
- durée 0.65 s ; crête -4.8 dBFS ; RMS -21.0 dBFS (RMS des 150 premières ms -22.2 dBFS) ; sonie -19.2 ; richesse 16 ; centre 2225 Hz ; > 8 kHz 0.06 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Sortie (RMS -21,0 ; le « shing » sonne longtemps : on baisse le tout jusqu'au RMS, la crête descend)
- Couteau, sortie : souffle givré, « shing » glacé (raclement qui fait sonner la lame + éclats), tour (sommet 0,26), rattrapé (clac + grelot du pommeau), petit tic.
  - souffle givré : demandé 0.00 -> 0.14 s ; mesuré (bande 300-2000 Hz) : début 0.04, max 0.07, fin 0.19 s
  - « shing » glacé : **0.120** (demandé 0.120, écart +0 ms) — crête locale -7.4 dBFS
  - tour dans la main (whoosh, sommet) : **0.260** (demandé 0.260, écart -0 ms)
  - rattrapé (clac + grelot) : **0.380** (demandé 0.380, écart +0 ms) — crête locale -4.8 dBFS
  - petit tic : **0.500** (demandé 0.500, écart -0 ms) — crête locale -7.4 dBFS

## HQK_Inspect.wav
- durée 1.80 s ; crête -2.4 dBFS ; RMS -21.5 dBFS (RMS des 150 premières ms -22.9 dBFS) ; sonie -20.0 ; richesse 15 ; centre 1750 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : gestes d'arme comme HQ_Inspect / WG_Inspect (crête -2, RMS -19,8), -1,7 dB
- Couteau, inspection : 3 swishs doux, glissando cristallin le long de la lame (15 notes de do à do aigu + frottis de givre), rattrapé (clic + grelot).
  - swish 1 (sommet) : **0.023** (demandé 0.020, écart +3 ms)
  - éclat de givre : 1re note (glissando) : **0.300** (demandé 0.300, écart -0 ms) — crête locale -22.4 dBFS
  - glissando cristallin : demandé 0.30 -> 0.75 s ; mesuré (bande 1000- Hz) : début 0.35, max 0.60, fin 0.80 s
  - swish 2 (sommet) : **0.846** (demandé 0.850, écart -4 ms)
  - swish 3 (sommet) : **1.302** (demandé 1.300, écart +2 ms)
  - rattrapé (clic + grelot) : **1.600** (demandé 1.600, écart +0 ms) — crête locale -2.4 dBFS

## HQK_Attente.wav
- durée 1.20 s ; crête -7.7 dBFS ; RMS -23.0 dBFS (RMS des 150 premières ms -180.0 dBFS) ; sonie -21.0 ; richesse 15 ; centre 2572 Hz ; > 8 kHz 0.09 % ; > 10 kHz 0.002 %
- référence de niveau : comme HQ_Attente_Barillet
- Couteau, attente : roulé dans les doigts (souffle doux), le grelot du pommeau tinte.
  - roulé dans les doigts (souffle, max) : **0.500** (demandé 0.500, écart +0 ms) [repère interne]
  - roulé dans les doigts : demandé 0.20 -> 0.80 s ; mesuré (bande 150-4000 Hz) : début 0.26, max 0.50, fin 0.85 s
  - le grelot tinte : **0.850** (demandé 0.850, écart +0 ms) — crête locale -8.5 dBFS

## HQK_Swish_1.wav
- durée 0.45 s ; crête -3.0 dBFS ; RMS -21.3 dBFS (RMS des 150 premières ms -16.7 dBFS) ; sonie -20.4 ; richesse 15 ; centre 1119 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : crête -3 dBFS, timbre doux (centre < 1,5 kHz), comme les swishs « Paddle Soft » du jeu
- Coup de couteau 1 : souffle doux (bande 0,5-2 kHz), sommet à 0,04, fine traînée de givre.
  - sommet du whoosh : **0.040** (demandé 0.040, écart +0 ms)

## HQK_Swish_2.wav
- durée 0.45 s ; crête -3.0 dBFS ; RMS -18.8 dBFS (RMS des 150 premières ms -14.3 dBFS) ; sonie -18.1 ; richesse 14 ; centre 1000 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : crête -3 dBFS, timbre doux (centre < 1,5 kHz), comme les swishs « Paddle Soft » du jeu
- Coup de couteau 2 : la même famille, un peu plus grave et plus long.
  - sommet du whoosh : **0.040** (demandé 0.040, écart -0 ms)

## HQK_Kill.wav
- durée 1.00 s ; crête -1.0 dBFS ; RMS -17.9 dBFS (RMS des 150 premières ms -10.1 dBFS) ; sonie -17.5 ; richesse 14 ; centre 1113 Hz ; > 8 kHz 0.05 % ; > 10 kHz 0.000 %
- référence de niveau : kill_couteau (crête -1, RMS150 -10,2, RMS -16,8)
- Kill au couteau : la lame tranche + craquement de glace + coup sourd, signature de grelots qui claque à 0,045, mi givré de la lame, quelques paillettes.
  - le kill (lame + craquement de glace) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.0 dBFS
  - signature de grelots qui claque : **0.051** (demandé 0.045, écart +6 ms) [repère interne] — crête locale -2.0 dBFS

## HQK_Finisher.wav
- durée 3.50 s ; crête -2.5 dBFS ; RMS -18.7 dBFS (RMS des 150 premières ms -25.9 dBFS) ; sonie -17.2 ; richesse 16 ; centre 1770 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : comme HQ_Finisher / WG_Finisher (crête -1, RMS -18,7)
- Finisher du couteau « la boîte à surprise » : craquement de glace (il gèle), swish + souffle de satin (la lame laisse un ruban doré) qui s'enroule en battant, 4 parois de carton laqué qui claquent, le couvercle qui tombe (coup sourd + grelots du nœud), la boîte qui tremble (cognements de plus en plus serrés + manivelle de boîte à musique qui s'emballe sur 12 notes de do à sol + piquants qui percent), POP (bouchon + ressort doré qui ondule + accord de cloches + grelots + paillettes), 2 « tink » du clin d'oeil, froissement qui monte (il se roule en boule), ÉCLAT comme le finisher du Sheriff.
  - il gèle (craquement de glace) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -9.0 dBFS
  - la lame laisse le ruban (souffle de satin) : demandé 0.44 -> 0.54 s ; mesuré (bande 700-6000 Hz) : début 0.47, max 0.50, fin 0.59 s
  - le ruban s'enroule : demandé 0.54 -> 0.98 s ; mesuré (bande 700-6000 Hz) : début 0.49, max 0.50, fin 1.03 s
  - paroi 1 qui claque : **0.906** (demandé 0.905, écart +1 ms) — crête locale -10.2 dBFS
  - paroi 2 qui claque : **0.962** (demandé 0.960, écart +2 ms) — crête locale -9.4 dBFS
  - paroi 3 qui claque : **1.016** (demandé 1.015, écart +1 ms) — crête locale -10.3 dBFS
  - paroi 4 qui claque : **1.071** (demandé 1.070, écart +1 ms) — crête locale -9.4 dBFS
  - le couvercle tombe (coup sourd, 30-180 Hz) : **1.240** (demandé 1.240, écart -0 ms) — crête locale -5.0 dBFS
  - la boîte tremble (manivelle + piquants) : demandé 1.28 -> 1.86 s ; mesuré (bande 150- Hz) : début 1.23, max 1.91, fin 1.91 s
  - POP (bouchon) : **1.900** (demandé 1.900, écart -0 ms) — crête locale -3.8 dBFS
  - clin d'oeil (tink) : **2.302** (demandé 2.300, écart +2 ms) — crête locale -10.3 dBFS
  - ÉCLAT (coup grave, 30-180 Hz) : **2.762** (demandé 2.760, écart +2 ms) — crête locale -2.9 dBFS
  - neige et paillettes qui retombent : demandé 2.76 -> 3.50 s ; mesuré (bande 3000- Hz) : début 2.74, max 2.78, fin 3.34 s

## HQK_Finisher_Special.wav
- durée 3.50 s ; crête -1.0 dBFS ; RMS -17.6 dBFS (RMS des 150 premières ms -26.0 dBFS) ; sonie -16.3 ; richesse 16 ; centre 1676 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : comme HQ_Finisher_Special (crête -1, RMS -17,6)
- Le même à 5 kills et plus (boîte dorée) : scintillement d'étoile quand le couvercle tombe, accord de l'étoile au POP, éclat plus gros (grappe de 14 cloches, glace brisée, vent).
  - il gèle (craquement de glace) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -9.9 dBFS
  - la lame laisse le ruban (souffle de satin) : demandé 0.44 -> 0.54 s ; mesuré (bande 700-6000 Hz) : début 0.47, max 0.50, fin 0.59 s
  - le ruban s'enroule : demandé 0.54 -> 0.98 s ; mesuré (bande 700-6000 Hz) : début 0.49, max 0.50, fin 1.03 s
  - paroi 1 qui claque : **0.905** (demandé 0.905, écart +0 ms) — crête locale -9.3 dBFS
  - paroi 2 qui claque : **0.963** (demandé 0.960, écart +3 ms) — crête locale -9.5 dBFS
  - paroi 3 qui claque : **1.017** (demandé 1.015, écart +2 ms) — crête locale -9.8 dBFS
  - paroi 4 qui claque : **1.070** (demandé 1.070, écart +0 ms) — crête locale -8.6 dBFS
  - le couvercle tombe (coup sourd, 30-180 Hz) : **1.240** (demandé 1.240, écart +0 ms) — crête locale -4.5 dBFS
  - la boîte tremble (manivelle + piquants) : demandé 1.28 -> 1.86 s ; mesuré (bande 150- Hz) : début 1.23, max 1.85, fin 1.91 s
  - POP (bouchon) : **1.900** (demandé 1.900, écart -0 ms) — crête locale -4.2 dBFS
  - clin d'oeil (tink) : **2.307** (demandé 2.300, écart +7 ms) — crête locale -10.9 dBFS
  - ÉCLAT (coup grave, 30-180 Hz) : **2.763** (demandé 2.760, écart +3 ms) — crête locale -2.5 dBFS
  - neige et paillettes qui retombent : demandé 2.76 -> 3.50 s ; mesuré (bande 3000- Hz) : début 2.75, max 2.85, fin 3.36 s
