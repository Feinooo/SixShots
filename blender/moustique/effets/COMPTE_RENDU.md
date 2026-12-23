# Objets d'effets MOSQUITO : compte rendu
1. Livré : `Mosquito_Effets.fbx` (25 objets + 14 repères, 7 254 triangles, tous les budgets tenus, couleurs de sommet, aucune texture), `fiche.json`, `verification.json`, `rendus/`, scripts ; textures `../textures/MQ_*.png` (7 + la planche en 1024).
2. Contrôlé sur le FBX réimporté : noms, budgets, coques fermées, tailles, repères, miroirs, couleurs et normales (1 248 coins, écart 0), ailes de -30 à +80° et trompe de -20 à +45° sans toucher le corps. **0 erreur.**
3. **Pose de la Reine prête à recopier** : `fiche.json` > `pose_conseillee` (K = 8,125, formules Roblox comprises). Tout tourner de **28° autour de la victime** : de face pile, la trompe passe devant le ventre.
4. Hauteur à prévoir : 12,9 studs, ailes levées ; pattes à 6,7 studs de la victime au plus. Sous un plafond plus bas, réduire K et les points des pattes ensemble.
5. `Nervures_Corps` et `Perle` : blanc vers gris, le jeu donne la teinte. `Perle` : tête vers -Y, comme le moustique. Patte et aiguille : échelle uniforme = longueur.
6. Deux repères en plus : `Marqueur_Trompe_Pointe` (départ de l'aiguille), `Marqueur_Pose_Contact` (surface sous le moustique posé, z = -0,262).
7. `MQ_Silhouette.png` = planche de 512 px (4 cases de 256) ; `MQ_Silhouette_1024.png` = la même en cases de 512 (le contrat pouvait se lire des deux façons).
8. Pas vérifié : le rendu dans Roblox (translucidité, néon, import) ; les vues sont faites dans Blender avec 48 % de transparence pour les ailes.
9. Plus faible : ailes minces quand on les voit par la tranche (d'où l'incidence de 34° dans la pose), ventre plat de près car en néon uni, facettes visibles sur le petit moustique en gros plan.
