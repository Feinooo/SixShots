# Sons du LOBBY — synthèse : audio/lobby_sons.py

Mono 44,1 kHz 16 bits, faits maison (numpy), aucun enregistrement. Instants en secondes depuis le début du
fichier, MESURÉS dans le .wav : attaque = passage à 30 % de la montée de l'enveloppe dans la bande indiquée
(bs.attaque) ; souffles = maximum de l'enveloppe lissée (20 ms) ; zones = début / maximum / fin de l'énergie
(seuil 25 %). M400 = sonie momentanée maximale (pondération K, 400 ms glissantes, sans porte) : c'est la
cible de niveau de chaque son ; sonie = même pondération sur tout le fichier ; richesse = nombre de tiers
d'octave 200 Hz-9 kHz à moins de 24 dB du plus fort ; < 150 Hz = part d'énergie que les petits haut-parleurs
ne rendent pas.

## Pour caler et équilibrer
- **Tous les LB_ se jouent au MÊME Volume** (point de départ 0,6) : la hiérarchie est dans les fichiers
  (M400 de -27 pour le tic seul à -7.4 pour Limited). Repères du jeu en M400 : Basique_Kill_1 -10,7 ;
  HQ_Kill_1..5 -11,5 -> -6,3 ; finishers -9,8 à -11,9 ; WG_Tir -13,4 ; Basique_Sortie -18,2.
- **Révélations** (M400 / sonie du fichier) : Standard -15.0 / -19.7 ; Uncommon -13.5 / -19.0 ; Rare -12.0 / -17.8 ; Epic -10.5 / -15.8 ; Legendary -9.0 / -14.0 ; Mythic -8.2 / -13.7 ; Limited -7.4 / -10.9.
  Standard à Epic : la 1re note tombe à 0,000 = l'instant où l'objet apparaît. Legendary : l'objet peut
  apparaître à 0,000 (1er « ta ») ou sur le « TAAA » (0,22). Mythic et Limited ont une montée AVANT l'accord :
  lancer le son 0,60 s (Mythic) / 0,80 s (Limited) AVANT l'apparition, ou faire briller la caisse pendant la
  montée et faire jaillir l'objet sur l'accord.
- **Caisse** : Secousse calée sur les tremblements à 0,00 / 0,45 / 0,85 (la tension monte jusqu'à 1,20) ;
  enchaîner Ouverture à la fin (CLAC à 0,000 = le couvercle saute) ; la révélation peut partir vers 0,15-0,30
  dans l'Ouverture (quand la lumière jaillit), par-dessus sa queue.
- **Roulette_Tic** : 0,06 s, attaque à 0,000 ; -32 dB à 20 ms, -46 dB à 30 ms : à 20 tics/s (un toutes les
  50 ms) ils ne se chevauchent pas. Rafale mesurée : M400 -21 à 10/s, -19 à 15/s, -18 à 20/s (le niveau de
  Basique_Sortie : un fond de suspense, pas une mitraillette). PlaybackSpeed au hasard 0,96-1,04 par tic (ou
  qui baisse doucement quand la roue ralentit) évite l'effet « copier-coller ».
- **Ouvrir / Fermer** : M400 -24 / -25, crête vers -10 dBFS ; ils ne couvrent jamais un autre son du lobby.
- **Classe_Trouve** est le plus « perçant » de l'interface (notes nettes à 0,000 et 0,150, médium fort) :
  fait pour s'entendre par-dessus un match ; IMPACT à 0,330.

## LB_Caisse_Secousse.wav
- durée 1.20 s ; crête -1.0 dBFS ; RMS -17.0 dBFS (150 premières ms -15.4) ; **M400 -14.0** (cible -14.0) ; sonie -16.2 ; richesse 16 ; centre 1121 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 1.3 %
- La caisse tremble 3 fois (bois + ferrures + loquet qui cliquette + l'objet qui cogne dedans), de plus en plus fort ; dessous, la tension monte : souffle qui monte et roulement de cloches (la ré) qui se resserre ; un peu de lumière s'échappe à chaque secousse.
  - secousse 1 : **0.001** (prévu 0.000, écart +1 ms) — crête locale -1.9 dBFS
  - secousse 2 : **0.450** (prévu 0.450, écart -0 ms) — crête locale -1.0 dBFS
  - secousse 3 : **0.850** (prévu 0.850, écart +0 ms) — crête locale -1.0 dBFS
  - tension (souffle + roulement de cloches qui serre) : prévu 0.00 -> 1.20 s ; mesuré (bande 2500- Hz) : début 0.00, max 0.91, fin 1.12 s

## LB_Caisse_Ouverture.wav
- durée 1.00 s ; crête -1.0 dBFS ; RMS -16.0 dBFS (150 premières ms -11.5) ; **M400 -10.5** (cible -10.5) ; sonie -14.1 ; richesse 16 ; centre 2272 Hz ; > 8 kHz 0.05 % ; > 10 kHz 0.001 % ; < 150 Hz 0.7 %
- Le loquet saute (CLAC), le couvercle part et retombe ouvert ; whoosh lumineux qui monte (+ glissando ré fa# la ré fa# la), lumière qui jaillit, souffle, paillettes.
  - CLAC du loquet (le couvercle saute) : **0.001** (prévu 0.000, écart +1 ms) — crête locale -1.0 dBFS
  - sommet du whoosh lumineux (la lumière à son maximum) : **0.203** (prévu 0.160)
  - le couvercle retombe ouvert : **0.303** (prévu 0.300, écart +3 ms) — crête locale -4.5 dBFS
  - souffle : prévu 0.00 -> 1.00 s ; mesuré (bande 250-2500 Hz) : début 0.00, max 0.01, fin 0.66 s

## LB_Revele_Standard.wav
- durée 1.20 s ; crête -5.9 dBFS ; RMS -20.7 dBFS (150 premières ms -12.7) ; **M400 -15.0** (cible -15.0) ; sonie -19.7 ; richesse 4 ; centre 1194 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- 1 note : « ding » sobre (ré), petit éclat de lumière.
  - note 1 (D6) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -5.9 dBFS

## LB_Revele_Uncommon.wav
- durée 1.50 s ; crête -3.2 dBFS ; RMS -19.9 dBFS (150 premières ms -11.9) ; **M400 -13.5** (cible -13.5) ; sonie -19.0 ; richesse 9 ; centre 1095 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- 2 notes : « ti-ding » (la -> ré), quelques paillettes.
  - note 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -6.8 dBFS
  - note 2 (D6) : **0.080** (prévu 0.080, écart +0 ms) — crête locale -3.2 dBFS

## LB_Revele_Rare.wav
- durée 1.80 s ; crête -2.2 dBFS ; RMS -19.3 dBFS (150 premières ms -13.9) ; **M400 -12.0** (cible -12.0) ; sonie -17.8 ; richesse 12 ; centre 1562 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- Arpège ré fa# la puis ACCORD brillant (ré fa# la ré) + grave chaud.
  - note 1 (D6) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -7.6 dBFS
  - note 2 (F#6) : **0.050** (prévu 0.045, écart +5 ms) — crête locale -5.9 dBFS
  - note 3 (A6) : **0.098** (prévu 0.090, écart +8 ms) — crête locale -6.4 dBFS
  - ACCORD : **0.148** (prévu 0.140, écart +8 ms) — crête locale -2.6 dBFS

## LB_Revele_Epic.wav
- durée 2.10 s ; crête -1.0 dBFS ; RMS -17.2 dBFS (150 premières ms -14.0) ; **M400 -10.5** (cible -10.5) ; sonie -15.8 ; richesse 15 ; centre 1591 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 % ; < 150 Hz 1.3 %
- Arpège la ré fa# la, ACCORD plus large (jusqu'au fa# aigu) + graves chauds + petit poids, puis scintillement (trémolo de cloches aiguës) et paillettes.
  - note 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -8.4 dBFS
  - note 2 (D6) : **0.040** (prévu 0.040, écart -0 ms) — crête locale -6.2 dBFS
  - note 3 (F#6) : **0.082** (prévu 0.080, écart +2 ms) — crête locale -5.7 dBFS
  - note 4 (A6) : **0.126** (prévu 0.120, écart +6 ms) — crête locale -5.4 dBFS
  - ACCORD : **0.174** (prévu 0.165, écart +9 ms) — crête locale -1.1 dBFS

## LB_Revele_Legendary.wav
- durée 2.50 s ; crête -1.0 dBFS ; RMS -15.5 dBFS (150 premières ms -15.2) ; **M400 -9.0** (cible -9.0) ; sonie -14.0 ; richesse 14 ; centre 1718 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 2.0 %
- Fanfare « ta-ta-TAAA » (cuivres) avec l'accord de cloches sur le TAAA, timbale douce, puis les cloches sonnent (ré la fa# ré la ré), étincelles.
  - fanfare « ta » : **0.000** (prévu 0.000, écart +0 ms) — crête locale -7.0 dBFS
  - fanfare « ta » : **0.120** (prévu 0.110, écart +10 ms) — crête locale -6.1 dBFS
  - ACCORD « TAAA » + cloches : **0.230** (prévu 0.220, écart +10 ms) — crête locale -1.1 dBFS
  - cloche 1 : **0.511** (prévu 0.500, écart +11 ms) — crête locale -3.0 dBFS
  - cloche 2 : **0.584** (prévu 0.585, écart -1 ms) — crête locale -3.9 dBFS
  - cloche 3 : **0.672** (prévu 0.670, écart +2 ms) — crête locale -3.0 dBFS
  - cloche 4 : **0.755** (prévu 0.755, écart +0 ms) — crête locale -3.4 dBFS
  - cloche 5 : **0.838** (prévu 0.840, écart -2 ms) — crête locale -3.9 dBFS
  - cloche 6 : **0.934** (prévu 0.925, écart +9 ms) — crête locale -4.0 dBFS

## LB_Revele_Mythic.wav
- durée 3.00 s ; crête -1.0 dBFS ; RMS -15.3 dBFS (150 premières ms -26.0) ; **M400 -8.2** (cible -8.2) ; sonie -13.7 ; richesse 15 ; centre 1825 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 % ; < 150 Hz 12.3 %
- Grande montée (souffle + roulement de cloches qui grimpe + grondement) puis EXPLOSION DE CLOCHES sur 3 octaves + cuivres graves + basse chaude + timbale, trémolo aigu et pluie d'étincelles.
  - grande montée : prévu 0.00 -> 0.60 s ; mesuré (bande 2000- Hz) : début 0.36, max 0.65, fin 0.65 s
  - EXPLOSION DE CLOCHES + basse : **0.610** (prévu 0.600, écart +10 ms) — crête locale -2.2 dBFS

## LB_Revele_Limited.wav
- durée 4.00 s ; crête -1.0 dBFS ; RMS -12.1 dBFS (150 premières ms -23.9) ; **M400 -7.4** (cible -7.4) ; sonie -10.9 ; richesse 15 ; centre 1420 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 % ; < 150 Hz 5.1 %
- HOLLYQUILL : grelots en crescendo + carillon qui monte + chœur qui s'éveille, ACCORD (cloches, chœur « a », basse, grelots secoués), carillon de Noël (motif maison en ré), GROSSE CLOCHE finale (tierce majeure) + chœur qui s'ouvre + pluie d'étincelles.
  - grelots + carillon qui monte + chœur qui s'éveille : prévu 0.00 -> 0.80 s ; mesuré (bande 2000- Hz) : début 0.27, max 0.82, fin 0.85 s
  - ACCORD (cloches, chœur, basse) : **0.806** (prévu 0.800, écart +6 ms) — crête locale -1.0 dBFS
  - carillon 1 (A6) : **1.094** (prévu 1.100, écart -6 ms) — crête locale -1.2 dBFS
  - carillon 2 (B6) : **1.249** (prévu 1.240, écart +9 ms) — crête locale -2.0 dBFS
  - carillon 3 (A6) : **1.388** (prévu 1.380, écart +8 ms) — crête locale -2.2 dBFS
  - carillon 4 (F#6) : **1.522** (prévu 1.520, écart +2 ms) — crête locale -2.4 dBFS
  - carillon 5 (D7) : **1.700** (prévu 1.700, écart +0 ms) — crête locale -2.8 dBFS
  - carillon 6 (E7) : **1.881** (prévu 1.880, écart +1 ms) — crête locale -3.2 dBFS
  - carillon 7 (F#7) : **2.061** (prévu 2.060, écart +1 ms) — crête locale -3.2 dBFS
  - GROSSE CLOCHE finale : **2.453** (prévu 2.450, écart +3 ms) — crête locale -1.3 dBFS

## LB_Doublon.wav
- durée 0.90 s ; crête -4.1 dBFS ; RMS -17.2 dBFS (150 premières ms -14.6) ; **M400 -13.0** (cible -13.0) ; sonie -14.9 ; richesse 7 ; centre 2492 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- Petit « pouf » doré + « bling » (la -> ré), puis cascade de 14 pièces (« tchink », chacune frappe le tas et rebondit).
  - « pouf » + bling : **0.000** (prévu 0.000, écart +0 ms) — crête locale -8.5 dBFS
  - cascade de pièces (14) : prévu 0.06 -> 0.66 s ; mesuré (bande 1500- Hz) : début 0.01, max 0.16, fin 0.71 s

## LB_Achat.wav
- durée 0.70 s ; crête -3.6 dBFS ; RMS -16.2 dBFS (150 premières ms -12.3) ; **M400 -12.0** (cible -12.0) ; sonie -14.2 ; richesse 10 ; centre 2121 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 % ; < 150 Hz 0.2 %
- « Ka » (levier + tiroir) puis « tching » (clochette la + ré + fa#), 4 pièces, paillettes.
  - « ka » (tiroir) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -5.0 dBFS
  - « tching » (clochette) : **0.076** (prévu 0.070, écart +6 ms) — crête locale -3.7 dBFS

## LB_Refus.wav
- durée 0.35 s ; crête -1.0 dBFS ; RMS -16.2 dBFS (150 premières ms -12.6) ; **M400 -17.0** (cible -17.0) ; sonie -16.4 ; richesse 7 ; centre 442 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- Petit « bonk » doux (tambour de bois creux, maillet feutré) + petit rebond plus grave.
  - bonk : **0.002** (prévu 0.000, écart +2 ms) — crête locale -1.0 dBFS
  - petit rebond : **0.090** (prévu 0.085, écart +5 ms) — crête locale -9.9 dBFS

## LB_Reclamer.wav
- durée 0.80 s ; crête -4.2 dBFS ; RMS -16.9 dBFS (150 premières ms -14.9) ; **M400 -13.0** (cible -13.0) ; sonie -14.7 ; richesse 14 ; centre 2460 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 % ; < 150 Hz 0.0 %
- « Pop » de bouchon puis paillettes qui montent (ré -> si aigu) et petit « ting » (ré + la).
  - pop : **0.000** (prévu 0.000, écart +0 ms) — crête locale -4.2 dBFS
  - paillettes qui montent : prévu 0.04 -> 0.42 s ; mesuré (bande 2000- Hz) : début 0.21, max 0.43, fin 0.47 s
  - « ting » final : **0.464** (prévu 0.460, écart +4 ms) — crête locale -4.3 dBFS

## LB_Palier.wav
- durée 1.40 s ; crête -2.0 dBFS ; RMS -16.7 dBFS (150 premières ms -24.5) ; **M400 -11.0** (cible -11.0) ; sonie -15.4 ; richesse 13 ; centre 1429 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 2.1 %
- Montée rapide (souffle + 7 notes ré -> ré, 2 octaves) puis ACCORD MAJEUR (cloches + cuivres + grave chaud), lumière, paillettes.
  - montée rapide : prévu 0.00 -> 0.28 s ; mesuré (bande 1000- Hz) : début 0.17, max 0.33, fin 0.33 s
  - ACCORD MAJEUR : **0.326** (prévu 0.320, écart +6 ms) — crête locale -2.0 dBFS

## LB_Jour.wav
- durée 1.20 s ; crête -6.7 dBFS ; RMS -17.4 dBFS (150 premières ms -17.0) ; **M400 -13.0** (cible -13.0) ; sonie -16.2 ; richesse 8 ; centre 1298 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- Carillon d'accueil : la ré fa# la (boîte à musique + cloches chaudes), nappe chaude dessous.
  - carillon 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -10.9 dBFS
  - carillon 2 (D6) : **0.121** (prévu 0.120, écart +1 ms) — crête locale -9.7 dBFS
  - carillon 3 (F#6) : **0.242** (prévu 0.240, écart +2 ms) — crête locale -7.4 dBFS
  - carillon 4 (A6) : **0.356** (prévu 0.360, écart -4 ms) — crête locale -7.3 dBFS

## LB_Jour10.wav
- durée 2.50 s ; crête -3.5 dBFS ; RMS -15.3 dBFS (150 premières ms -13.4) ; **M400 -10.0** (cible -10.0) ; sonie -13.9 ; richesse 13 ; centre 1615 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.3 %
- Le même carillon (doublé à l'octave), ACCORD plein (cloches, cuivres doux, nappe, timbale douce), écho du motif une octave plus haut, petit accord final, étincelles.
  - carillon 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -7.3 dBFS
  - carillon 2 (D6) : **0.128** (prévu 0.120, écart +8 ms) — crête locale -6.1 dBFS
  - carillon 3 (F#6) : **0.241** (prévu 0.240, écart +1 ms) — crête locale -3.9 dBFS
  - carillon 4 (A6) : **0.356** (prévu 0.360, écart -4 ms) — crête locale -5.6 dBFS
  - ACCORD plein : **0.510** (prévu 0.500, écart +10 ms) — crête locale -3.8 dBFS
  - écho 1 (A6) : **0.862** (prévu 0.860, écart +2 ms) — crête locale -7.1 dBFS
  - écho 2 (D7) : **0.969** (prévu 0.960, écart +9 ms) — crête locale -6.5 dBFS
  - écho 3 (F#7) : **1.063** (prévu 1.060, écart +3 ms) — crête locale -6.1 dBFS
  - écho 4 (A7) : **1.168** (prévu 1.160, écart +8 ms) — crête locale -5.1 dBFS

## LB_Classe_Trouve.wav
- durée 1.20 s ; crête -2.4 dBFS ; RMS -13.9 dBFS (150 premières ms -8.6) ; **M400 -9.0** (cible -9.0) ; sonie -13.3 ; richesse 12 ; centre 962 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 11.6 %
- 2 notes d'alerte nettes et rondes (la -> mi : quinte), aspiration, IMPACT (timbale, cuivres en quinte la-mi, cloches, « shing » doux).
  - note d'alerte 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -3.3 dBFS
  - note d'alerte 2 (E6) : **0.154** (prévu 0.150, écart +4 ms) — crête locale -2.4 dBFS
  - IMPACT : **0.331** (prévu 0.330, écart +1 ms) — crête locale -3.3 dBFS

## LB_Classe_Monte.wav
- durée 2.20 s ; crête -1.0 dBFS ; RMS -14.2 dBFS (150 premières ms -14.1) ; **M400 -9.5** (cible -9.5) ; sonie -12.9 ; richesse 14 ; centre 1460 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 4.2 %
- Fanfare héroïque ré - la - RÉ (cuivres, timbale, cloches), envol final (glissando de cloches), étincelles.
  - fanfare « ta » (D5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -7.5 dBFS
  - fanfare « ta » (A5) : **0.127** (prévu 0.120, écart +7 ms) — crête locale -3.4 dBFS
  - fanfare « ta » (D6) : **0.246** (prévu 0.240, écart +6 ms) — crête locale -1.0 dBFS
  - envol (glissando de cloches) : prévu 0.62 -> 0.95 s ; mesuré (bande 3000- Hz) : début 0.57, max 0.91, fin 1.00 s

## LB_Classe_Descend.wav
- durée 1.50 s ; crête -6.1 dBFS ; RMS -17.1 dBFS (150 premières ms -13.6) ; **M400 -14.0** (cible -14.0) ; sonie -16.9 ; richesse 12 ; centre 701 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.0 %
- Marimba doux qui descend la - fa# - ré - si, nappe feutrée de si mineur : un peu triste, pas moqueur.
  - note 1 (A5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -7.4 dBFS
  - note 2 (F#5) : **0.166** (prévu 0.160, écart +6 ms) — crête locale -7.4 dBFS
  - note 3 (D5) : **0.321** (prévu 0.320, écart +1 ms) — crête locale -6.1 dBFS
  - note 4 (B4) : **0.488** (prévu 0.480, écart +8 ms) — crête locale -7.0 dBFS

## LB_Classe_Victoire.wav
- durée 2.00 s ; crête -1.0 dBFS ; RMS -14.1 dBFS (150 premières ms -12.6) ; **M400 -8.5** (cible -8.5) ; sonie -12.8 ; richesse 13 ; centre 1590 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.000 % ; < 150 Hz 5.7 %
- Fanfare I-IV-I « TA - ta - TAAA » (cuivres), accord de cloches, timbale, éclat de lumière, étincelles qui retombent.
  - « TA » : **0.000** (prévu 0.000, écart +0 ms) — crête locale -2.8 dBFS
  - « ta » : **0.161** (prévu 0.150, écart +11 ms) — crête locale -4.8 dBFS
  - « TAAA » + cloches : **0.310** (prévu 0.300, écart +10 ms) — crête locale -1.0 dBFS

## LB_Classe_Defaite.wav
- durée 1.60 s ; crête -5.9 dBFS ; RMS -17.9 dBFS (150 premières ms -13.4) ; **M400 -14.0** (cible -14.0) ; sonie -18.0 ; richesse 9 ; centre 518 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 3.3 %
- Deux notes de marimba (ré -> la grave), nappe feutrée de ré mineur : sobre.
  - note 1 (D5) : **0.000** (prévu 0.000, écart +0 ms) — crête locale -8.3 dBFS
  - note 2 (A4) : **0.245** (prévu 0.240, écart +5 ms) — crête locale -5.9 dBFS

## LB_Manche.wav
- durée 0.60 s ; crête -1.0 dBFS ; RMS -14.7 dBFS (150 premières ms -9.2) ; **M400 -13.3** (cible -13.0) ; sonie -15.0 ; richesse 9 ; centre 425 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.1 %
- Petit gong frappé au maillet feutré, court et sec, neutre.
  - gong : **0.001** (prévu 0.000, écart +1 ms) — crête locale -1.0 dBFS

## LB_Portail.wav
- durée 1.00 s ; crête -4.1 dBFS ; RMS -18.4 dBFS (150 premières ms -31.2) ; **M400 -13.0** (cible -13.0) ; sonie -16.6 ; richesse 16 ; centre 2313 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 % ; < 150 Hz 7.7 %
- Aspiration (souffle présent dès 0,000 qui grossit et monte en tourbillonnant + « vwoum » grave), « fwoump » d'entrée à 0,45, 3 notes qui scintillent (ré la ré).
  - aspiration : prévu 0.00 -> 0.45 s ; mesuré (bande 300-6000 Hz) : début 0.24, max 0.49, fin 0.50 s
  - entrée (« fwoump ») : **0.455** (prévu 0.450, écart +5 ms) — crête locale -5.3 dBFS
  - scintillement 1 (D7) : **0.460** (prévu 0.460, écart -0 ms) — crête locale -5.5 dBFS
  - scintillement 2 (A7) : **0.495** (prévu 0.495, écart -0 ms) — crête locale -5.7 dBFS
  - scintillement 3 (D8) : **0.538** (prévu 0.530, écart +8 ms) — crête locale -6.3 dBFS

## LB_Ouvrir.wav
- durée 0.25 s ; crête -9.9 dBFS ; RMS -24.1 dBFS (150 premières ms -25.5) ; **M400 -24.0** (cible -24.0) ; sonie -22.0 ; richesse 16 ; centre 2339 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.001 % ; < 150 Hz 0.2 %
- Souffle très court qui monte + petite bulle qui monte : très discret.
  - sommet du souffle : **0.161** (prévu 0.158)

## LB_Fermer.wav
- durée 0.25 s ; crête -10.2 dBFS ; RMS -24.6 dBFS (150 premières ms -22.5) ; **M400 -25.0** (cible -25.0) ; sonie -23.0 ; richesse 15 ; centre 1783 Hz ; > 8 kHz 0.00 % ; > 10 kHz 0.000 % ; < 150 Hz 0.2 %
- Souffle très court qui descend + petite bulle qui descend : très discret.
  - sommet du souffle : **0.058** (prévu 0.066)

## LB_Roulette_Tic.wav
- durée 0.06 s ; crête -1.5 dBFS ; RMS -20.9 dBFS (150 premières ms -20.9) ; **M400 -27.0** (cible -27.0) ; sonie -18.8 ; richesse 12 ; centre 2232 Hz ; > 8 kHz 0.01 % ; > 10 kHz 0.002 % ; < 150 Hz 0.2 %
- Un tic de languette de roue (« tk » net, 1-5 kHz, éteint en ~20 ms) : utilisable 20 fois/s.
  - tic : **0.000** (prévu 0.000, écart +0 ms) — crête locale -1.5 dBFS
