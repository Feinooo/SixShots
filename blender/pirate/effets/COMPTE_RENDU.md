# Objets d'effets CURSED TREASURE : compte rendu
1. Livré : `Pirate_Effets.fbx` et `Pirate_Effets_neutres.fbx` (16 objets + 7 repères chacun, 9 766 triangles, tous les budgets tenus), `fiche.json`, `verification.json`, `rendus/`, scripts ; 8 textures `../textures/PI_*.png`.
2. Contrôlé sur les deux FBX réimportés : noms, budgets, coques fermées, tailles, repères, couleurs et normales (1 020 coins par fichier, écart 0), neutres sans aucune couleur, or invisible coffre fermé, couvercle libre jusqu'à 105°. **0 erreur.**
3. **Pose prête à recopier** : `fiche.json` > `pose_conseillee` (échelles, mains par moment, formules Roblox vérifiées par le calcul). Coffre et Capitaine tournés ensemble de **32°** autour de la victime, sinon la statue les cache.
4. Mains : avancées au-dessus de la victime, paumes vers le bas. Levées paumes en avant, le Capitaine a l'air de se rendre.
5. Repère en plus : `Marqueur_Cou`, pour pencher `Capitaine_Tete` et `Lueur_Orbites` ensemble. Sommet du tricorne à 8,45 studs du sol dans cette pose.
6. FBX neutre : `Color` multiplie le gris, donc le résultat est plus sombre que la teinte choisie ; prendre des teintes claires. L'os et l'or y reçoivent la même teinte.
7. `Rose_Vents` (anneaux) et `Fissures_Corps` : rubans minces à deux faces ; laisser `DoubleSided` à faux. `Fissures_Corps` va autour du torse seul (échelle dans la pose), pas du corps entier.
8. Pas vérifié : le rendu dans Roblox (translucidité, néon, import, ordre des images de `PI_Piece`). Les vues sont faites dans Blender, Capitaine à 44-50 % de transparence.
9. Plus faible : dos du Capitaine et intérieur du couvercle sobres ; à 20 pixels, le crâne de la pièce se devine plus qu'il ne se lit (net à 32).
