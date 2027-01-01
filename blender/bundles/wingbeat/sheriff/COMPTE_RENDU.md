# Sheriff WINGBEAT (`Wingbeat`, LEGENDARY) : compte rendu du modèle et de la peinture

- **Livré** : `Sheriff_Wingbeat.fbx`, 5 cartes 2048 (`Wingbeat_Couleur`, `_Metal`, `_Rugosite`, `_Normale`, `_Emissif` = masque gris, teinte par pièce), `Wingbeat_Sheriff.blend`, `fiche.json`, `triangles.txt`, `rendus/`, `Wingbeat_Icone.png`, `JOURNAL.md`.
- **Chiffres** : 19 870 triangles, 23 pièces (la plus lourde : `Corps_Carcasse`, 5 432) ; 0 erreur au contrôle du modèle ET à la contre-vérification du FBX réimporté seul ; ailes 0 à 165° tous les 5° : 0 contact ; rien au-dessus de Z 87,3 dans l'axe ; 22,4 mm de jour entre les antennes ; 10,3 mm au bras.
- **Lecture** : ailes ouvertes devant, le même papillon ailes fermées au dos ; barillet de jade à l'anneau d'or ; canon en feuille gravée ; chien en spirale ; antennes en hausse.
- **Écarts assumés avec la DA** : ailes de 54 mm de large au lieu de 40 (à 40, l'aile gauche ne faisait que 19 px à l'écran) ; cambrées de 32° et un peu tournées vers le joueur ;
  ligne de visée à Z 90,0 au lieu de 94,2 (tolérance du contrat ; repère `Visee`) ; laque du corps (34, 32, 38), plus claire que celle du couteau, à la demande du pilote après l'essai en jeu ; guidon à pointe d'ambre.
- **À l'assemblage** : le FBX de 23 h 06 et les cartes de 23 h 17 vont ENSEMBLE (dépliage refait) : ne pas les mélanger avec ceux de 22 h 50. Le jade des ailes et de la crosse n'éclaire pas (une seule teinte par pièce) ; le barillet, si.
  Ailes : l'aile 2 passe sous l'aile 1. Elle peut traîner de 12° à l'ouverture ; à la fermeture, jamais plus de 1° d'avance (`retard_max_deg` dans `fiche.json`). `Barillet_Point_*` : or uni (235, 184, 78), sans texture.
- **À savoir** : à 26°, l'aile DROITE est presque de chant pour la caméra du jeu ; elle se montre à partir d'environ 36 à 40° (`rendus/vue_jeu_repos38.png`). Si on veut deux ailes dès le repos, c'est l'angle de repos qu'il faut monter, pas le modèle.
- **Moins réussi** : le flanc de la carcasse est une grande plage de laque unie, moins riche que le couteau ; le guidon reste étroit vu de derrière.
- **Couleurs** : `../couleurs/` (Morpho, LunaMoth, Glasswing, Peacock), `palettes.json`, 4 icônes, `planche_couleurs.png` ; `couleurs_wingbeat.py` et `planche_wingbeat.py` (Python seul). Glasswing : l'aile gauche pâlit en plein soleil à 26°.
- **Relancer** : `tout_wingbeat.py -- modele verif ech=48` (tout dans un seul Blender), ou `peindre_wingbeat.py [couleur] [dossier]` en Python seul (75 s). Tous les rendus : `tout_wingbeat.py -- ech=40`.
- **Dans le Blender du user** : `build_wingbeat.monter_en_direct()` (scène à part, n'efface rien) ; essai à blanc réussi sans fenêtre (23 pièces), pas encore lancé dans son Blender.
