# Objets d'effets RECKONING : compte rendu
1. Livré : `Reckoning_Effets.fbx` (27 objets + 9 repères, 9 950 triangles, tous les budgets tenus), `fiche.json`, `verification.json`, `rendus\`, scripts, `JOURNAL.md`.
2. **À CHANGER dans FinisherReckoning.lua, lignes 34-35 : signes des paupières inversés.** Mettre `H = 52, B = -52` (balance et Juge), sinon les yeux restent fermés.
3. Écart voulu avec le contrat : plateau haut de 0,53 au lieu de 0,42 (à K = 13, 0,42 met le crochet dans la tête d'un personnage de 6 studs). Le code lit la hauteur réelle.
4. Conseillé, ligne 145 : `0.72` -> `0.92` (fléau penché, son bout monte à 0,92 x K : sinon il traverse les plafonds de moins de 12 studs).
5. À savoir : à l'impact la tête du maillet du Juge s'enfonce d'environ 1 stud dans le sol ; l'avant-bras traverse le bord du capuchon pendant 36 ms.
6. Contrôlé sur le FBX réimporté : noms, budgets, boîtes, coques fermées, repères, couleurs et normales ; traversées image par image avec les formules du code. 0 erreur.
7. Pas vérifié : le rendu dans Roblox (lumière, néon, import), les personnages plus larges ou plus hauts que 6 studs, les accessoires de tête.
8. Plus faible : dos du Juge (simple), facettes visibles de très près, veines grises du marbre blanc discrètes.
