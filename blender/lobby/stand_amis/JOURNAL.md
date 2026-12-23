# JOURNAL : STAND « SOUTENIR LE JEU » (id : Stand_Amis)
- 2026-12-23, début. Lu : podium v5, boutique v5, monde v5, icones_v2 (shader toon de icones/icones.py), DA v5.
- Idée retenue (symétrique) : socle bas à coins ronds ; monolithe ivoire (lattes de bois en bas, niche noire éclairée avec les 5 cartouches, Panneau_Texte 5 x 2 vertical au-dessus) ;
  Symbole_Amis flotte au sommet, Symbole_Pouce et Symbole_Etoile sur deux colonnes rondes ; Marqueur_Socle_Caisse sur un socle rond devant, au centre.
- Panneau VERTICAL exprès : la boîte englobante du MeshPart est alors alignée, une SurfaceGui (Face = Back, soit +Z) tombe pile dessus.
- Fichiers : outils3d.py (copie de celui de la caisse Premiere), stand_amis.py (tout le stand), icones_stand.py (3 icônes, même shader que icones_v2).
- 4 passes d'essai faites (colonnes en tulipe, doigts en coussins, arches bleu glace derrière les cartouches, « + » agrandi). Reste : grand rendu final (stand_amis.py puis icones_stand.py sans option), relire, LIVRÉ.
- **LIVRÉ** (2026-12-23). Stand_Amis.fbx, Stand_Amis_Couleur/Metal/Normale/Rugosite.png (1024), fiche.json, icone_amis/pouce/etoile.png (512), rendus/.
  8 974 triangles, 8,9 x 4,5 studs au sol, 8,38 de haut. Les 3 symboles peuvent faire un tour complet sans rien toucher (vérifié tous les 10°).
- Les textes et la caisse des rendus sont des essais : ils ne sont ni dans le FBX ni dans les textures.

## Pour installer
1. SurfaceAppearance (les 4 textures) sur Stand_Amis, Panneau_Texte, Symbole_*, Cartouche_* ; Neon_* en Neon sans texture (couleurs dans la fiche) ; Marqueur_* invisibles.
2. Tout en CanCollide = false + les 4 boîtes de fiche.collisions.
3. SurfaceGui sur Panneau_Texte, Face = Back (+Z).
4. Place conseillée (21.2, 33.9) plutôt que (24, 32) : voir fiche.pose_conseillee.
Refaire : blender -b --factory-startup -P stand_amis.py puis -P icones_stand.py (essais : -- --rapide --essais=<dossier> --rendus=face,detail)
