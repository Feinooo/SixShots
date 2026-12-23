# Journal « CURSED TREASURE » (sons), pour reprendre si coupé

**État : TERMINÉ (23/12).** 14 .wav + 14 .png + SONS.md + COMPTE_RENDU.md. Reste à faire : une écoute humaine, puis le branchement en jeu (pas mon travail).

- Lu : contrat, direction artistique, contrat du Mosquito, cahier des charges du user (annexe §5, section M), scripts moustique / reckoning / dawnlotus / watergun.
- Relancer (python de Blender 5.3) : `python -I pirate_sons.py [PI_Kill_5 ...]` ; `--sans-md`, `--md` (SONS.md seul), `--couches` (énergie par couche),
  `--verif` (bords, aigus, notes, couleur contre les autres skins). Le tout ≈ 11 s en 5 processus. Deux générations = .wav identiques.
- Moments : tables en MAJUSCULES du script (TIR, VIDE, SORTIE_T, RECH, INSP, APIECE, NAV, KILL, FIN...) : à changer si les animations bougent.
- Choix de départ :
  - doublon = disque d'or modal, doublets qui battent, contact mou, éteint en 0,15-0,45 s, se pose en 2-3 contacts : ni « ding » de caisse, ni sons de pièces du jeu.
  - les 6 doublons du barillet ont chacun LEUR note (la si do ré mi fa) : les mêmes à la recharge et à l'inspection.
  - la quinte ré - la du 5e kill et du couvercle naît par sympathie des coups eux-mêmes : ni cloche, ni orgue, ni chœur.
  - turquoise = bandes de souffle étroites, jamais une onde pure (la v1 glissait comme un sonar : trop Kraken).
- v1 : trop de grave sur les kills (52-69 % sous 200 Hz), 4-9 kHz faible, finisher boueux, douilles noyées dans la poussière.
- Tour 1 : turquoise en souffle, doublon moins grave, sonies des pièces égalisées, souffles d'inspection baissés, couche de présence.
- Tour 2 : grincement régulier (bois et non bruit), paillettes d'or qui montent en ré dorien, bordée plus forte.
- Tour 3 : passe-haut causal (l'ancien filtre laissait du grave AVANT le couvercle : le silence est maintenant vrai), pièces faibles étouffées par le tas.
- Tour 4 : bordée densifiée ; la cascade du kill 5 s'effondrait (52 % sous 200 Hz) : repris au tour 5.
- Tour 5 : pièces accordées (doublets centrés sur la note), canon avec plus de corps (200-1500 Hz) et moins de cave.
- Tour 6 : kill 4 (il était sous le kill 3 en RMS et sonie), queue et cascade du kill 5 remontées ; kill 4 remis juste sous le Reckoning.
- Tour 7 : finisher, éclatement baissé et couvercle monté (l'éclatement était aussi fort que lui).
- Limites des mesures : « le coffre s'ouvre » (0,700) et le 9e cran de l'aiguille (0,697) sont confondus à l'aveugle. Le 2e cran de l'aiguille (repère interne)
  n'est trouvé que dans sa bande. « Pas masqués » = bande 100-500 Hz au-dessus de -24 dBFS, seuil choisi ici ; à -30 dBFS, Attente_Navire tient 1,15 s et Kill_4 1,07 s.
- Pistes si le user n'aime pas : pièces trop claires -> `clair` / `tic` de `doublon` et `cascade` ; grincements -> `grincement` ; canons -> `canon` ; niveaux -> `NIVEAUX`.
