# Emprise du Noël v5 (agent NOËL) — conforme à `docs/lobby_v5/lobby3d/PLAN.md` v2 (le PLAN fait foi)

Repère du lobby (x = est, y = nord, z = haut, 1 unité = 1 stud). Détail exact : `blender/lobby/v5_noel/noel_donnees.json`.

- **Sapin** : centre (-37.74, 23.58). Au sol : socle rond r 4,4 (haut 0,3) + cadeaux dessus (dans r 4,4). Étages : r
  <= 5,97 (lumières comprises), tous au-dessus de z 3,0. Pointe 19,45, étoile jusqu'à ~21,85 (dôme >= 24 : OK).
  Collisions : cylindre r 4,5 de z 0 à 3, cylindre r 5,6 de z 3 à 21,85 (dessus >= 16 : PLAN §4).
- **Habillage du socle de la CHRISTMAS CRATE** (-29.68, 18.55) : 4 cadeaux (<= 1,3 de haut) + 6 plaques de neige,
  dans l'anneau r 3,8 .. 6,0, sur les CÔTÉS seulement (avant vers `Rond_Caisses` dégagé, arrière vers le sapin
  dégagé). Collisions : une boîte par cadeau (dessus <= 1,3).
- **Murs** (aucune collision, w <= 0,8) : festons sous la gorge (crochets z 18,55, ampoule la plus basse ~17,55, w 0,45),
  à 1,15 des coins (pilastres), SAUF u_milieu +-8 de Classe / Passe / Boutique / Inventaire / Caisses_O, Caisses_N u
  -2..11, les 5 pans T_*, Jouer u -16..21, et au-dessus de la FONTAINE (u -8,6..10,3) et du PODIUM (u -10,3..8,6) ;
  rideaux lumineux (w 0,2-0,3) : Jouer u -25..-13,4 (z ~7..16,3), coin derrière le sapin Caisses_O u 7,6..9,4 et
  Caisses_N u -9,4..-7,2 (z ~10,5..18,35) ; 7 couronnes (w <= 0,7) : Jouer u -19,2 (z 12,4), Classe u -8,3 et 10,8,
  Passe u -10,9 et 10,9, Inventaire u -7,3 et 14,6 (z 15).
- Quand la phase 2 publie les rectangles exacts des enseignes / écrans : recaler `TROUS_*` dans noel.py et réexporter.
