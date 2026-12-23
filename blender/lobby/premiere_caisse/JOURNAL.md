# JOURNAL : FIRST SHOT CRATE (id : Premiere)
- 2026-12-23, début. Lu : contrats caisses v3/v4, COMMUN, Outlaw v4 (script + fiche), code qui pose les caisses (OuvertureOutils.lua, Monde.lua).
- Idée retenue : caisse de cérémonie blanc nacré ; 4 colonnes d'angle = canons en acier brossé (salve d'honneur) ; GROS barillet en façade (5 chambres vides, 1 cartouche de laiton) ;
  un CHIEN (percuteur) armé au-dessus, tenu par la Serrure sur le couvercle. Ouverture : 2e secousse = le barillet tourne d'un cran (-60°) et la cartouche arrive à midi ;
  3e secousse = le chien tombe sur l'amorce (« premier tir ») ; saut = la Serrure et le chien s'envolent, le couvercle s'ouvre, le barillet reste sur le Corps.
- Fichiers : outils3d.py (outils : géométrie, cuisson, peinture, rendus, export), caisse_Premiere.py (la caisse).
- AJOUT demandé en cours de route pour l'OBJET 2 (stand, blender\lobby\stand_amis\) : 3 icônes 512 transparentes tirées des symboles 3D, même angle et même lumière que blender\lobby\icones_v2 :
  icone_amis.png, icone_pouce.png, icone_etoile.png (lisibles à 48 px, couleurs franches, petit contour sombre). Stand posé vers (x 24, z 32), tourné vers le centre ;
  ne PAS modéliser le rond lumineux (7 studs) : seulement Marqueur_Rond (au sol, centre du rond, ~6 studs devant le stand).
- 5 passes d'essai faites (aciers trop gris -> fûts nacrés + lunette d'or + barillet bronze sombre ; chien redessiné : bras noir, crête dorée). Reste : grand rendu final (caisse_Premiere.py sans option), relire, puis LIVRÉ.
- **LIVRÉ** (2026-12-23). Caisse_Premiere.fbx, Premiere_Couleur/Metal/Normale/Rugosite.png (1024), fiche.json, icone_Premiere.png (512), rendus/ (vitrine, vitrine_sombre, ouverte,
  gros_plan, lobby, dos, sequence_ouverture, controle_viewport). 8 794 triangles, 4,32 x 3,13 (haut) x 3,82 studs. Aucun contact : barillet 0-60°, chien 0-32°, couvercle libre jusqu'à 180°.

## Pour installer
1. SurfaceAppearance (les 4 textures) sur Corps, Couvercle, Serrure, Anim_Barillet, Anim_Percuteur, Anim_Mire_C ; les 6 Neon_* en Neon sans texture ; Marqueur_* invisibles, sans collision.
2. **Neon_Cartouche doit être ENFANT de Anim_Barillet** (sinon l'anneau de lumière reste à 10 h quand le barillet tourne).
3. Attributs : Animations = fiche.animations sans les « note », DANS L'ORDRE (barillet avant chien : 2e puis 3e secousse) ; Effets = fiche.effets (7 éclats).
4. En option : un coup de feu + un éclair à Marqueur_Percussion quand le chien tombe (3e secousse).
Refaire : blender -b --factory-startup -P caisse_Premiere.py  (essais : -- --rapide --essais=<dossier> --rendus=vitrine,icone)
