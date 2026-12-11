# Sons du Sheriff « WYRMFIRE » (revolver dragon) — synthèse : audio/wyrmfire/wyrmfire_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du
fichier (= début de l'action en jeu), MESURÉS dans le .wav : attaque = passage à 30 % de la montée de
l'enveloppe dans la bande indiquée (bs.attaque) ; souffles / rugissements = maximum de l'enveloppe lissée
(20 ms) ; zones = début / maximum / fin de l'énergie (seuil 25 %) dans la bande. « Repère interne » = pas un
moment du contrat. Sonie = pondération K simplifiée sans porte (nos sons sont bien plus graves que les
références : on compare à sonie égale) ; richesse = nombre de tiers d'octave 200 Hz-9 kHz à moins de 24 dB
du plus fort ; « < 200 Hz » = part d'énergie sous 200 Hz.

## Pour caler et équilibrer
- **Tir** : lancer la détonation licenciée, WF_Tir_Couche et WF_Tir_Meca au même instant (attaques à 0,000).
  WF_Tir_Couche est déjà ≈ 8 dB sous une détonation normalisée (crête -8 dBFS) : la jouer au MÊME Volume que
  la détonation. WF_Tir_Meca est au niveau de Basique_Tir_Meca / HQ_Tir_Meca (même Volume qu'eux, ≈ 0,45 x
  la détonation) ; sa mâchoire claque à 0,110 (l'animation de la gueule se referme à ce moment-là).
- **Série de kills WF_Kill_1..5** : la montée est DANS les fichiers (sonie des 400 premières ms -11.2 -> -10.1 -> -9.4 -> -8.7 -> -7.6 ; sonie du fichier entier -13.0 -> -12.6 -> -12.5 -> -11.0 -> -10.9 ; RMS -14.8 -> -13.9 -> -13.7 -> -11.6 -> -11.1 ; richesse 13 -> 14 -> 16 -> 16 -> 16) :
  même Volume pour les 5 (comme HQ_Kill_1..5 et Basique_Kill_1..5). 6e et plus : rejouer le 5 un peu plus
  aigu (PlaybackSpeed 1,06 / 1,12…).
- **Finishers** : même Volume que les finishers Hollyquill / Water Gun ; le Spécial est déjà 1,2 dB au-dessus.
- **Gestes** (sortie, recharge, inspection, attentes) : même Volume que les sons équivalents des skins de base.
- Si une animation est accélérée, régler PlaybackSpeed dans le même rapport.

## WF_Tir_Couche.wav
- durée 0.90 s ; crête -11.3 dBFS ; RMS -25.2 dBFS (RMS des 150 premières ms -18.9 dBFS) ; sonie -25.4 (400 premières ms -22.2) ; richesse 16 ; centre 477 Hz ; < 200 Hz 54 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : 8 dB sous une détonation normalisée (proxy WG_Tir : crête -1, RMS150 -10,9), comme HQ_Tir_Couche -> crête -8, RMS150 -18,9
- Couche de feu du tir, SOUS la détonation licenciée : FWOOMP d'embrasement (coup de pression grave + souffle dont la bande s'ouvre 300 Hz -> 2,6 kHz puis se referme, flammes qui roulent), braises qui crépitent et retombent, grésillement, petite queue de grognement (0,20 -> 0,82).
  - FWOOMP d'embrasement (poser la détonation ici) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -11.4 dBFS
  - crépitement de braises qui retombe : demandé 0.00 -> 0.60 s ; mesuré (bande 2500- Hz) : début 0.00, max 0.11, fin 0.39 s
  - petite queue de grognement : demandé 0.20 -> 0.82 s ; mesuré (bande 40-200 Hz) : début 0.15, max 0.15, fin 0.62 s

## WF_Tir_Meca.wav
- durée 0.20 s ; crête -3.3 dBFS ; RMS -18.3 dBFS (RMS des 150 premières ms -17.1 dBFS) ; sonie -17.8 (400 premières ms -17.8) ; richesse 16 ; centre 879 Hz ; < 200 Hz 51 % ; > 8 kHz 0.02 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Tir_Meca et HQ_Tir_Meca (crête -1, RMS150 -17,1)
- Le chien d'acier bleui s'abat et le barillet indexe (mécanique lourde et sèche, carcasse d'obsidienne courte + bronze), puis la mâchoire se referme à 0,110 (dents d'ivoire + os + bronze).
  - le chien s'abat + le barillet indexe : **0.000** (demandé 0.000, écart +0 ms) — crête locale -3.3 dBFS
  - la mâchoire se referme (claquement os / métal) : **0.110** (demandé 0.110, écart -0 ms) — crête locale -4.5 dBFS

## WF_Vide.wav
- durée 0.35 s ; crête -3.4 dBFS ; RMS -23.3 dBFS (RMS des 150 premières ms -20.2 dBFS) ; sonie -22.5 (400 premières ms -22.5) ; richesse 15 ; centre 1215 Hz ; < 200 Hz 11 % ; > 8 kHz 0.06 % ; > 10 kHz 0.002 %
- référence de niveau : Basique_Vide (crête -1, RMS150 -20,2 ; HQ_Vide -19,7)
- Tir à vide : clic sec et creux, puis la gueule crachote (« pff-pf-pf » étouffé) et 3 braises pètent.
  - tir à vide (clic sec) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -3.4 dBFS
  - la gueule crachote (pff étouffé) : demandé 0.03 -> 0.30 s ; mesuré (bande 100-900 Hz) : début 0.03, max 0.04, fin 0.26 s
  - braise qui pète 1 : **0.085** (demandé 0.085, écart -0 ms) [repère interne] — crête locale -12.8 dBFS
  - braise qui pète 2 : **0.165** (demandé 0.165, écart -0 ms) [repère interne] — crête locale -11.6 dBFS
  - braise qui pète 3 : **0.235** (demandé 0.235, écart -0 ms) [repère interne] — crête locale -14.8 dBFS

## WF_Sortie.wav
- durée 0.85 s ; crête -1.6 dBFS ; RMS -20.0 dBFS (RMS des 150 premières ms -28.9 dBFS) ; sonie -19.9 (400 premières ms -18.5) ; richesse 16 ; centre 665 Hz ; < 200 Hz 46 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Sortie (RMS -21,0, sonie -20,1) et HQ_Sortie (RMS -20,9, sonie -19,6)
- Sortie : le dragon se réveille (inspiration grave qui monte + raclement d'écailles), il FRAPPE (fwoomp + rugissement court, sommet 0,30), il se cale (CLAC de mâchoire + claque de la crosse), chien armé, la lave chauffe (crépitement qui gonfle puis petit sifflement).
  - le dragon se réveille : inspiration grave qui monte : demandé 0.00 -> 0.26 s ; mesuré (bande 150-1500 Hz) : début 0.09, max 0.22, fin 0.26 s
  - raclement d'écailles : demandé 0.00 -> 0.26 s ; mesuré (bande 2500- Hz) : début 0.05, max 0.21, fin 0.26 s
  - il FRAPPE : fwoomp de flammes : **0.280** (demandé 0.280, écart +0 ms) — crête locale -9.7 dBFS
  - sommet du rugissement court : **0.305** (demandé 0.300, écart +5 ms)
  - calé : CLAC de mâchoire + claque de la crosse : **0.400** (demandé 0.400, écart -0 ms) — crête locale -2.7 dBFS
  - chien armé (clic) : **0.480** (demandé 0.480, écart +0 ms) — crête locale -5.2 dBFS
  - la lave chauffe (crépitement qui gonfle) : demandé 0.50 -> 0.80 s ; mesuré (bande 2500- Hz) : début 0.50, max 0.57, fin 0.78 s

## WF_Recharge.wav
- durée 2.00 s ; crête -4.6 dBFS ; RMS -24.0 dBFS (RMS des 150 premières ms -29.0 dBFS) ; sonie -22.8 (400 premières ms -23.9) ; richesse 16 ; centre 1598 Hz ; < 200 Hz 22 % ; > 8 kHz 0.03 % ; > 10 kHz 0.000 %
- référence de niveau : Basique_Recharge (RMS -24,6, sonie -23,0) et HQ_Recharge (RMS -24,0, sonie -22,5)
- Recharge : loquet + barillet qui bascule, la tige pousse les douilles (cliquetis) + vapeur, 6 douilles qui tintent et grésillent, 6 cartouches (clic net + tic de braise ré mi♭ fa sol la si♭), CLAC, la gueule s'ouvre (grincement), le dragon expire la chaleur (grand jet de vapeur + grognement), clac doux, chien armé, « prêt » (grondement + crépitement).
  - loquet (clic) : **0.100** (demandé 0.100, écart +0 ms) — crête locale -8.7 dBFS
  - le barillet bascule (glissé métallique) : demandé 0.10 -> 0.21 s ; mesuré (bande 2000-7000 Hz) : début 0.10, max 0.11, fin 0.21 s
  - la tige pousse les douilles (cliquetis) : **0.360** (demandé 0.360, écart -0 ms) — crête locale -7.3 dBFS
  - sifflement de vapeur (douilles brûlantes) : **0.360** (demandé 0.364, écart -4 ms) [repère interne] — crête locale -7.3 dBFS
  - les 6 douilles tombent (tintements + grésillement) : demandé 0.40 -> 0.75 s ; mesuré (bande 2800-6000 Hz) : début 0.40, max 0.40, fin 0.72 s
  - douille 1 : **0.417** (demandé 0.415, écart +2 ms) [repère interne] — crête locale -13.6 dBFS
  - douille 2 : **0.471** (demandé 0.470, écart +1 ms) [repère interne] — crête locale -16.2 dBFS
  - douille 3 : **0.525** (demandé 0.525, écart +0 ms) [repère interne] — crête locale -15.9 dBFS
  - douille 4 : **0.585** (demandé 0.585, écart +0 ms) [repère interne] — crête locale -16.4 dBFS
  - douille 5 : **0.645** (demandé 0.645, écart +0 ms) [repère interne] — crête locale -17.9 dBFS
  - douille 6 : **0.705** (demandé 0.705, écart +0 ms) [repère interne] — crête locale -19.8 dBFS
  - cartouche 1 : clic net : **0.800** (demandé 0.800, écart +0 ms) — crête locale -7.0 dBFS
  - cartouche 1 : tic de braise (D6) : **0.800** (demandé 0.803, écart -3 ms) [repère interne] — crête locale -7.0 dBFS
  - cartouche 2 : clic net : **0.900** (demandé 0.900, écart +0 ms) — crête locale -7.0 dBFS
  - cartouche 2 : tic de braise (E♭6) : **0.902** (demandé 0.903, écart -1 ms) [repère interne] — crête locale -7.0 dBFS
  - cartouche 3 : clic net : **1.000** (demandé 1.000, écart +0 ms) — crête locale -7.7 dBFS
  - cartouche 3 : tic de braise (F6) : **1.000** (demandé 1.003, écart -3 ms) [repère interne] — crête locale -7.7 dBFS
  - cartouche 4 : clic net : **1.100** (demandé 1.100, écart -0 ms) — crête locale -7.1 dBFS
  - cartouche 4 : tic de braise (G6) : **1.100** (demandé 1.103, écart -3 ms) [repère interne] — crête locale -7.1 dBFS
  - cartouche 5 : clic net : **1.200** (demandé 1.200, écart +0 ms) — crête locale -7.4 dBFS
  - cartouche 5 : tic de braise (A6) : **1.200** (demandé 1.203, écart -3 ms) [repère interne] — crête locale -7.4 dBFS
  - cartouche 6 : clic net : **1.300** (demandé 1.300, écart -0 ms) — crête locale -6.7 dBFS
  - cartouche 6 : tic de braise (B♭6) : **1.305** (demandé 1.303, écart +2 ms) [repère interne] — crête locale -8.3 dBFS
  - le barillet se referme (CLAC) : **1.360** (demandé 1.360, écart +0 ms) — crête locale -4.6 dBFS
  - la gueule s'ouvre (grincement de mâchoire) : **1.460** (demandé 1.460, écart +0 ms) — crête locale -10.8 dBFS
  - le dragon EXPIRE : jet de vapeur : **1.481** (demandé 1.480, écart +1 ms) — crête locale -6.8 dBFS
  - jet de vapeur (part fort et retombe) : demandé 1.48 -> 1.72 s ; mesuré (bande 3000-8500 Hz) : début 1.47, max 1.49, fin 1.67 s
  - grognement grave : demandé 1.48 -> 1.72 s ; mesuré (bande 40-200 Hz) : début 1.50, max 1.60, fin 1.72 s
  - la gueule se referme (clac doux) : **1.740** (demandé 1.740, écart -0 ms) — crête locale -9.8 dBFS
  - chien armé (clic) : **1.800** (demandé 1.800, écart +0 ms) — crête locale -7.9 dBFS
  - « prêt » : grondement grave : **1.863** (demandé 1.860, écart +3 ms) — crête locale -22.1 dBFS

## WF_Inspect.wav
- durée 3.40 s ; crête -2.0 dBFS ; RMS -19.0 dBFS (RMS des 150 premières ms -22.9 dBFS) ; sonie -18.9 (400 premières ms -21.6) ; richesse 16 ; centre 716 Hz ; < 200 Hz 44 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : WG_Inspect (RMS -19,8, sonie -19,0) et HQ_Inspect (RMS -20,5, sonie -18,7)
- Inspection : souffle + écailles, les yeux s'allument (2 « fff » + grognement), la gueule s'ouvre lentement (grincement), le dragon expire (souffle chaud + flammes), CLAC, le flanc, 2 battements de cœur (la lave pulse), coup de poignet + gerbe d'étincelles, retour en main + braises.
  - on lève l'arme, la tête tourne (souffle + écailles) : demandé 0.00 -> 0.30 s ; mesuré (bande 150-4000 Hz) : début 0.08, max 0.15, fin 0.26 s
  - œil 1 : « fff » d'embrasement : **0.404** (demandé 0.400, écart +4 ms) — crête locale -6.5 dBFS
  - œil 2 : « fff » : **0.438** (demandé 0.440, écart -2 ms) [repère interne] — crête locale -5.7 dBFS
  - début de grognement : demandé 0.40 -> 0.78 s ; mesuré (bande 40-200 Hz) : début 0.39, max 0.79, fin 0.83 s
  - la gueule s'ouvre lentement (grincement) : **0.551** (demandé 0.550, écart +1 ms) — crête locale -5.9 dBFS
  - grincement de mâchoire : demandé 0.55 -> 0.80 s ; mesuré (bande 400-1400 Hz) : début 0.50, max 0.56, fin 0.85 s
  - le dragon EXPIRE (souffle chaud qui gronde) : demandé 0.70 -> 1.30 s ; mesuré (bande 100-1500 Hz) : début 0.72, max 0.89, fin 1.21 s
  - la gueule claque (CLAC) : **1.400** (demandé 1.400, écart -0 ms) — crête locale -2.4 dBFS
  - on tourne l'arme : souffle (max) : **1.720** (demandé 1.720, écart +0 ms) [repère interne]
  - on montre le flanc (souffle) : demandé 1.60 -> 1.85 s ; mesuré (bande 150-4000 Hz) : début 1.66, max 1.72, fin 1.78 s
  - battement de cœur 1 (THUMP) : **2.000** (demandé 2.000, écart -0 ms) — crête locale -2.0 dBFS
  - battement de cœur 2 (thump) : **2.350** (demandé 2.350, écart -0 ms) — crête locale -2.4 dBFS
  - coup de poignet (souffle) : demandé 2.70 -> 2.85 s ; mesuré (bande 150-4000 Hz) : début 2.75, max 2.79, fin 2.84 s
  - gerbe d'étincelles : **2.800** (demandé 2.800, écart -0 ms) — crête locale -5.5 dBFS
  - retour en main (clac) : **3.050** (demandé 3.050, écart +0 ms) — crête locale -2.0 dBFS
  - traîne de braises : demandé 3.08 -> 3.40 s ; mesuré (bande 2500- Hz) : début 3.08, max 3.19, fin 3.34 s

## WF_Attente_Fume.wav
- durée 1.60 s ; crête -2.9 dBFS ; RMS -19.6 dBFS (RMS des 150 premières ms -37.2 dBFS) ; sonie -19.5 (400 premières ms -22.2) ; richesse 14 ; centre 598 Hz ; < 200 Hz 20 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : HQ_Attente_Ebroue (RMS -21,5, sonie -19,0), -0,5 dB
- Attente « le dragon fume » : inspiration grave qui monte, fumée par les naseaux (expiration douce, 3 braises qui pètent), petit grognement de fin.
  - inspiration grave qui monte : demandé 0.10 -> 0.60 s ; mesuré (bande 100-1500 Hz) : début 0.22, max 0.48, fin 0.59 s
  - fumée par les naseaux (expiration douce) : demandé 0.70 -> 1.30 s ; mesuré (bande 100-1500 Hz) : début 0.73, max 0.89, fin 1.23 s
  - braise qui pète 1 : **0.832** (demandé 0.840, écart -8 ms) [repère interne] — crête locale -10.3 dBFS
  - braise qui pète 2 : **1.000** (demandé 1.000, écart -0 ms) [repère interne] — crête locale -6.1 dBFS
  - braise qui pète 3 : **1.170** (demandé 1.170, écart -0 ms) [repère interne] — crête locale -9.3 dBFS
  - petit grognement de fin : **1.400** (demandé 1.400, écart -0 ms) — crête locale -8.2 dBFS

## WF_Attente_Croc.wav
- durée 1.20 s ; crête -2.0 dBFS ; RMS -20.5 dBFS (RMS des 150 premières ms -84.3 dBFS) ; sonie -20.5 (400 premières ms -22.8) ; richesse 16 ; centre 597 Hz ; < 200 Hz 42 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : entre HQ_Attente_Ebroue (sonie -19,0) et HQ_Attente_Barillet (sonie -21,8)
- Attente « le dragon claque des mâchoires » : CLAC + étincelles, CLAC plus fort + étincelles, grognement court qui retombe.
  - CLAC n°1 + étincelles : **0.250** (demandé 0.250, écart +0 ms) — crête locale -2.1 dBFS
  - CLAC n°2 (plus fort) + étincelles : **0.550** (demandé 0.550, écart +0 ms) — crête locale -2.0 dBFS
  - grognement court qui retombe : demandé 0.60 -> 1.00 s ; mesuré (bande 40-400 Hz) : début 0.60, max 0.65, fin 0.95 s

## WF_Kill_1.wav
- durée 0.70 s ; crête -1.0 dBFS ; RMS -14.8 dBFS (RMS des 150 premières ms -10.7 dBFS) ; sonie -13.0 (400 premières ms -11.2) ; richesse 13 ; centre 1875 Hz ; < 200 Hz 0 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : HQ_Kill_1 (sonie 400 ms -10,7) - 0,5 dB (Basique_Kill_1 -10,7)
- Kill 1 : un coup d'enclume brillant (ré) + gerbe de braises.
  - le kill (enclume + gerbe de braises) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.0 dBFS

## WF_Kill_2.wav
- durée 0.80 s ; crête -1.8 dBFS ; RMS -13.9 dBFS (RMS des 150 premières ms -10.9 dBFS) ; sonie -12.6 (400 premières ms -10.1) ; richesse 14 ; centre 1538 Hz ; < 200 Hz 29 % ; > 8 kHz 0.01 % ; > 10 kHz 0.000 %
- référence de niveau : HQ_Kill_2 (sonie 400 ms -9,6) - 0,5 dB (Basique_Kill_2 -9,4)
- Kill 2 : enclume (fa) + un tambour de guerre grave à 0,150.
  - le kill (enclume + gerbe de braises) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -2.4 dBFS
  - coup 2 (tambour de guerre) : **0.152** (demandé 0.150, écart +2 ms) [repère interne] — crête locale -1.8 dBFS

## WF_Kill_3.wav
- durée 1.00 s ; crête -1.0 dBFS ; RMS -13.7 dBFS (RMS des 150 premières ms -9.9 dBFS) ; sonie -12.5 (400 premières ms -9.4) ; richesse 16 ; centre 1464 Hz ; < 200 Hz 34 % ; > 8 kHz 0.01 % ; > 10 kHz 0.001 %
- référence de niveau : HQ_Kill_3 (sonie 400 ms -8,7) - 0,7 dB (Basique_Kill_3 -8,7)
- Kill 3 : enclume (sol) + 2 tambours (0,140 / 0,280) + souffle de feu (0,300).
  - le kill (enclume + gerbe de braises) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.0 dBFS
  - coup 2 (tambour de guerre) : **0.141** (demandé 0.140, écart +1 ms) [repère interne] — crête locale -2.3 dBFS
  - coup 3 (tambour de guerre) : **0.280** (demandé 0.280, écart -0 ms) [repère interne] — crête locale -1.6 dBFS
  - souffle de feu : **0.305** (demandé 0.300, écart +5 ms) [repère interne] — crête locale -3.1 dBFS

## WF_Kill_4.wav
- durée 1.20 s ; crête -1.0 dBFS ; RMS -11.6 dBFS (RMS des 150 premières ms -11.3 dBFS) ; sonie -11.0 (400 premières ms -8.7) ; richesse 16 ; centre 1046 Hz ; < 200 Hz 39 % ; > 8 kHz 0.02 % ; > 10 kHz 0.001 %
- référence de niveau : HQ_Kill_4 (sonie 400 ms -7,9) - 0,8 dB (Basique_Kill_4 -7,8)
- Kill 4 : enclume (la) + 3 tambours qui accélèrent (0,160 / 0,280 / 0,365) + grognement + rugissement de flammes.
  - le kill (enclume + gerbe de braises) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.2 dBFS
  - coup 2 (tambour de guerre) : **0.160** (demandé 0.160, écart +0 ms) [repère interne] — crête locale -1.4 dBFS
  - coup 3 (tambour de guerre) : **0.280** (demandé 0.280, écart +0 ms) [repère interne] — crête locale -1.5 dBFS
  - coup 4 (tambour de guerre) : **0.365** (demandé 0.365, écart +0 ms) [repère interne] — crête locale -1.4 dBFS

## WF_Kill_5.wav
- durée 1.80 s ; crête -1.0 dBFS ; RMS -11.1 dBFS (RMS des 150 premières ms -7.7 dBFS) ; sonie -10.9 (400 premières ms -7.6) ; richesse 16 ; centre 778 Hz ; < 200 Hz 21 % ; > 8 kHz 0.02 % ; > 10 kHz 0.001 %
- référence de niveau : HQ_Kill_5 (sonie 400 ms -6,4) : visé -0,5 dB, obtenu -1,2 dB (limiteur plafonné à 6,5 dB pour garder le coup d'impact) ; +1,1 dB au-dessus du Kill_4 : le plus fort
- Kill 5 « WYRM » (le plus fort ; 6+ = le même un peu plus aigu) : gros tambour (la grave) + gong de guerre en ré + grande explosion de feu + rugissement du dragon (0,04 -> 1,34) + gerbe de braises.
  - le kill (tambour + gong + explosion de feu) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -1.0 dBFS
  - rugissement du dragon (sommet) : **0.322** (demandé 0.320, écart +2 ms) [repère interne]

## WF_Finisher.wav
- durée 2.60 s ; crête -1.8 dBFS ; RMS -18.0 dBFS (RMS des 150 premières ms -14.9 dBFS) ; sonie -17.7 (400 premières ms -16.8) ; richesse 16 ; centre 778 Hz ; < 200 Hz 37 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : HQ_Finisher (RMS -18,7, sonie -17,0) - 0,7 dB de sonie (WG_Finisher : sonie -17,4)
- INCINÉRATION : embrasement (fwoomp + grésillement), le feu court sur le corps (rugissement de flammes qui monte jusqu'à 0,80 puis s'étouffe), statue de charbon (craquement sec à 0,85), fentes de lave qui crépitent + 4 tics de métal qui refroidit + grondement, IL S'EFFONDRE (craquement friable + coup sourd + nuage de cendres), braises qui s'envolent dans un vent léger.
  - embrasement (fwoomp + grésillement) : **0.000** (demandé 0.000, écart +0 ms) — crête locale -7.3 dBFS
  - le feu court sur tout le corps (rugissement qui monte) : demandé 0.05 -> 0.80 s ; mesuré (bande 100-2000 Hz) : début 0.05, max 0.78, fin 0.80 s
  - le corps se fige en charbon (craquement sec) : **0.850** (demandé 0.850, écart -0 ms) — crête locale -2.6 dBFS
  - fentes de lave qui crépitent : demandé 0.88 -> 1.45 s ; mesuré (bande 2500- Hz) : début 0.88, max 1.39, fin 1.45 s
  - grondement grave : demandé 0.85 -> 1.45 s ; mesuré (bande 30-200 Hz) : début 0.85, max 0.88, fin 1.45 s
  - tic de métal qui refroidit 1 : **0.980** (demandé 0.980, écart +0 ms) [repère interne] — crête locale -9.8 dBFS
  - tic de métal qui refroidit 2 : **1.120** (demandé 1.120, écart +0 ms) [repère interne] — crête locale -9.4 dBFS
  - tic de métal qui refroidit 3 : **1.260** (demandé 1.260, écart -0 ms) [repère interne] — crête locale -8.0 dBFS
  - tic de métal qui refroidit 4 : **1.380** (demandé 1.380, écart +0 ms) [repère interne] — crête locale -9.1 dBFS
  - il S'EFFONDRE (craquement friable) : **1.500** (demandé 1.500, écart +0 ms) — crête locale -3.3 dBFS
  - il S'EFFONDRE (coup sourd, 30-200 Hz) : **1.505** (demandé 1.500, écart +5 ms) [repère interne] — crête locale -3.3 dBFS
  - les braises s'envolent (crépitement + vent) : demandé 1.65 -> 2.60 s ; mesuré (bande 2500- Hz) : début 1.65, max 1.65, fin 2.23 s

## WF_Finisher_Special.wav
- durée 3.60 s ; crête -1.0 dBFS ; RMS -16.0 dBFS (RMS des 150 premières ms -12.9 dBFS) ; sonie -16.5 (400 premières ms -15.2) ; richesse 15 ; centre 354 Hz ; < 200 Hz 62 % ; > 8 kHz 0.00 % ; > 10 kHz 0.000 %
- référence de niveau : HQ_Finisher_Special (RMS -17,3, sonie -16,2) - 0,3 dB ; +1,2 dB au-dessus de WF_Finisher
- WYRM'S MAW : le sol se fend (BOUM + roche), la lave bouillonne (grondement + bulles), la tête de feu jaillit (fwoomp + flammes qui montent + débris), 3 tambours de guerre, RUGISSEMENT (1,80), CHOMP (2,25 : claquement géant + boum), colonne de feu (2,40), le feu retombe (crépitement + vent qui s'éteignent).
  - le sol se fend (BOUM grave) : **0.001** (demandé 0.000, écart +1 ms) — crête locale -5.4 dBFS
  - le sol se fend (roche qui craque) : **0.000** (demandé 0.000, écart +0 ms) [repère interne] — crête locale -5.4 dBFS
  - la lave bouillonne (grondement + bulles) : demandé 0.00 -> 0.50 s ; mesuré (bande 40-400 Hz) : début 0.00, max 0.02, fin 0.55 s
  - la tête de feu jaillit (rugissement de flammes qui monte) : demandé 0.50 -> 1.10 s ; mesuré (bande 100-2000 Hz) : début 0.50, max 0.56, fin 1.10 s
  - tambour de guerre 1 : **1.200** (demandé 1.200, écart -0 ms) — crête locale -6.4 dBFS
  - tambour de guerre 2 : **1.401** (demandé 1.400, écart +1 ms) — crête locale -7.0 dBFS
  - tambour de guerre 3 : **1.602** (demandé 1.600, écart +2 ms) — crête locale -5.8 dBFS
  - RUGISSEMENT du dragon : **1.800** (demandé 1.800, écart -0 ms) — crête locale -6.5 dBFS
  - rugissement (maximum) : **2.033** (demandé 2.040, écart -7 ms) [repère interne]
  - CHOMP : les mâchoires se referment : **2.250** (demandé 2.250, écart -0 ms) — crête locale -2.4 dBFS
  - CHOMP (boum) : **2.250** (demandé 2.250, écart +0 ms) [repère interne] — crête locale -2.4 dBFS
  - la tête éclate en colonne de feu : **2.400** (demandé 2.400, écart +0 ms) — crête locale -10.1 dBFS
  - le feu retombe, pluie de cendres : demandé 2.55 -> 3.60 s ; mesuré (bande 2500- Hz) : début 2.55, max 2.61, fin 3.20 s
