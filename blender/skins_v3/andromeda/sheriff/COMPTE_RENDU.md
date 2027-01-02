# COMPTE RENDU : Sheriff ANDROMEDA v3 (MYTHIC), le revolver du karambit

- **Livré** : `Sheriff_Andromeda.fbx` (15 pièces, 15 568 triangles), 6 cartes 2048, `Andromeda_Icone.png`, `fiche.json` (repères, pivots, tranchant de la griffe, anneau), `triangles.txt`, `Andromeda_Sheriff.blend`, `rendus/` ;
  `couleurs/` : Red Giant, Pulsar, Stardust, Wormhole (Couleur, Emissif, Emissif_Gris, Icone), planches, `palettes.json` lu dans celui du karambit. Métal, rugosité et relief : ceux de la base pour toutes les couleurs.
- **L'idée** : la crosse est le manche du karambit (mêmes creux de doigts, même platine à deux vis, même dos cranté, même anneau à ergot), la griffe sous le canon est sa lame repliée, le canon est cette lame vue en grand.
- **La même matière, pas une copie** : contours lus dans `../couteau/formes_andromeda.py` ; griffe et anneau peints par les fonctions du couteau (`peindre_andromeda.p_lame`, `p_anneau`), au même point ; ciel du canon et du barillet : sa fonction `ciel`. Si le couteau change de ciel, relancer `peindre_andromeda_sheriff.py`.
- **Pièce mobile** : `Griffe`, axe +X au point `AxeGriffe`, 0° repliée, +100° ouverte. L'arme tourne autour d'`AxeAnneau` (0 ; 0,048358 ; -0,092916).
- **Contrôles** (Blender, sur le modèle exporté) : maillages 0 erreur ; 0 collision (barillet, grue, chien, détente, griffe tous les 5°, aussi barillet sorti) ; ligne de mire dégagée, jour de 12,6 mm ; garde au bras 22,7 mm au moins pour les pièces mobiles ; `monter_en_direct` essayé.
- **Émissif** : masque gris = maximum de R, V, B, comme le couteau ; Roblox le multiplie par la carte de couleur. Forces par pièce dans `fiche.json` (carcasse 0,6, crosse 0,4, le reste 1).
- **FBX et cartes vont ensemble** (même atlas) : ne pas mélanger avec ceux de la v2.
- **Série de kills** : noyau de la griffe et du canon (1), bras (2, 3), `Corps_Anneau` pièce séparée (4), toute la galaxie (5).
- **Moins réussi** : vu du joueur, l'anneau et la platine de la crosse sont cachés par le bras (ils se voient à l'inspection et en boutique) ; le noyau de la griffe est petit, en raccourci. L'anneau frôle le bras (0,3 mm).
- **Pas vérifié** : Roblox (rendu des cartes, lueur, éclairage des maps), les gestes, le finisher. Les images viennent d'un moteur maison, sauf `rendus/blender_*.png` : le FBX livré, relu et rendu par Blender avec les cartes (elles tombent en face).
