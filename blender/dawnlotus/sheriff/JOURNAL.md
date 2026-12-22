# Journal : Sheriff DAWNLOTUS

## État (à jour au fil de l'eau)
- [x] Lecture des contrats, de Wyrmfire (méthode) et des outils communs.
- [x] build_dawnlotus.py : géométrie (19 840 triangles)
- [x] auto-critique : 4 passages d'images (voir plus bas)
- [x] montage en direct dans le Blender du user (scène `Dawnlotus_Sheriff`, verrou rendu, .blend du user non sauvegardé)
- [x] UV, cuisson 2048, rendus, export, fiche, triangles, compte rendu
- [x] relecture indépendante de fiche.json : poses fermé / ouvert rejouées depuis le FBX, 66 objets, repères à 0,000 mm

## Décisions
1. **Lotus orienté vers l'arrière-gauche-haut** (normale ≈ 0,78 / 0,50 / 0,375) et porté par une courte tige : la caméra FPS
   regarde l'arme depuis (0,44 ; 0,78 ; 0,45) ; à plat sur le flanc (+X) il serait vu à 64° de sa normale, donc écrasé de moitié.
2. **Carcasse = 2 brins de laque** qui partent de la bague du canon, passent au-dessus du barillet (amande ouverte entre
   les deux : on voit le barillet d'en haut), encadrent le chien et plongent dans la crosse ; un 3e brin remonte en S sous
   le canon (goutte ajourée où vit la tige d'éjection). Fondus par remaillage voxel + lissage, puis allégés ; le relief fin
   vient d'une version dense cuite dans la carte normale.
3. **Une seule tige maîtresse** au-dessus du canon (elle finit en guidon-bourgeon) + une vrille qui s'enroule autour du
   canon : pas de spaghetti. Les 4 fleurs poussent sur la tige maîtresse.
4. Pétales mobiles : axe = (axe du lotus) x (direction radiale), donc **angle positif = s'ouvre** pour tous, G et D.
5. Ligne de mire à z = 90,0 mm (tolérance 94,2 ± 6) : carcasse plus basse, silhouette plus fine.
6. **Angles « ouvert » limités par la mesure** : `limiter_ouverture()` ouvre chaque pétale jusqu'à 2 deg avant de toucher la
   laque ou une tige ; mêmes angles à gauche et à droite. Le pétale Ext_6 (côté carcasse) s'ouvre donc moins que les autres.
7. Hausse = feuille de nénuphar d'or dressée : sa fente est le cran de mire.

## Tours d'autocritique
- **Tour 1** : silhouette organique bonne ; pétales trop sombres et uniformes, hausse et chien lourds, 21 422 triangles.
  -> dégradé crème vers magenta repris, tiges et bagues allégées.
- **Tour 2** : pétales intérieurs fermés en « boule », rinceau de crosse en gribouillis (feuilles d'or enfoncées dans la laque :
  normales nulles), volute du talon pliée et qui touche le bras, contacts à l'état ouvert.
  -> rang intérieur ouvert et pointu, rinceau en S avec 2 vraies feuilles, volute refaite, côtés gravés sur le barillet.
- **Tour 3** : rose qui vire au violet sous le ciel du jeu, bouche qui touche le canon, lotus ouvert à 52 mm.
  -> magenta réchauffé, sépales de bouche reculés, ouverture limitée par mesure, 49,7 mm.
- **Tour 4** : pointe du chien trop fine, volute encore pincée -> raccourcie ; garde au bras du talon 5,8 mm.
- **Après cuisson** : fond noir de l'atlas (63 %) comblé par `combler_fond()` pour les mipmaps de Roblox ; intérieur des îlots
  inchangé (contrôlé), rendu de jeu identique avant / après.

## Reprendre
- Lancer (arrière-plan) : `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <build_dawnlotus.py>`
  avec `DL_ETAPES=geo | apercu | tout` (aperçus dans `DL_APERCU_DIR`, plans dans `DL_PLANS`).
