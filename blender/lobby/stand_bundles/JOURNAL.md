# JOURNAL : STAND DES BUNDLES (id : Stand_Bundles)
- 2027-01-02, début. Lu : CONTRAT_BUNDLES.md (paragraphe 2), stand_amis (script, fiche, journal), DA v5, captures des socles des caisses.
- Idée retenue : estrade basse dont l'avant est un arc ; trois socles ronds de la famille des socles de caisses (blanc, couronne champagne, anneau de LED coloré
  au-dessus et au pied) ; derrière, un portique ivoire au sommet légèrement cintré qui encadre une grande baie graphite éclairée (trois travées, un halo peint
  derrière chaque arme) ; lattes de chêne en bas ; cartouche BUNDLES sur le linteau ; une plaque penchée de 32 degrés devant chaque socle.
- Le fond est LISSE derrière les armes (pas de lattes, pas de LED) : elles se lisent de loin, même les sombres.
- outils3d.py = copie exacte de celui du stand des amis (rien de changé dedans).
- Repère de travail : avant = -Y, comme le stand des amis ; un demi-tour est fait à l'export (le contrat veut la face avant vers -Z de Roblox).
- Passes d'essai : socles abaissés (1,70 et 2,02), linteau remonté (baie de 5,96 de haut), halos éclaircis, champagne éclairci, barillet à six chambres en relief au
  dos (on le voit depuis les classements), fente de 0,01 stud entre l'anneau de LED et la couronne bouchée, plans d'écriture sans chants (il reste un trait très pâle à leur bord dans les rendus de biais : l'ombre de 0,006 stud entre deux plans).
- **LIVRÉ** (2027-01-02). Stand_Bundles.fbx, Stand_Bundles.blend, Stand_Bundles_Couleur/Metal/Normale/Rugosite.png (1024), fiche.json, rendus/.
  8 585 triangles ; 12,4 x 5,0 studs au sol, 7,5 de haut.
- Contrôles (dans fiche.json) : 22 469 rayons tirés de 96 directions, aucune face à l'envers (un rayon isolé sur une arête n'est compté que si ses voisins confirment) ; étirement UV : 1,20 au plus sur 95 % de la surface, 1,7 au pire ;
  FBX et .blend rouverts : toutes les pièces et tous les repères sont aux positions de la fiche.
- Les armes, les textes, les prix et les couleurs de rareté des rendus sont des essais : ils ne sont ni dans le FBX ni dans les textures. BLACKTHORN n'avait pas encore
  de FBX livré : le Sheriff LAST TRAIN et le couteau SWITCHBACK tiennent sa place à droite.

## Pour installer
1. Un seul FBX. SurfaceAppearance (les 4 textures) sur Stand_Bundles, Panneau_Titre et Plaque_1..3 ; Neon_Led en Neon (255, 214, 170) ; Neon_Socle_1..3 en Neon, couleur de la
   rareté ; Marqueur_* invisibles.
2. L'AVANT regarde -Z : CFrame.lookAt(place, centre), SANS le demi-tour du stand des amis. La gauche du joueur est le côté +X.
3. Tout en CanCollide = false + les 13 boîtes de fiche.collisions (CanQuery = false sur ces boîtes, pour que le clic touche le modèle).
4. Titre : SurfaceGui sur Panneau_Titre, Face = Front. Plaques : elles sont penchées, la boîte de leur MeshPart est plus grosse qu'elles ; poser une Part invisible avec le
   cframe_local et la taille de fiche.ecrans, et y mettre la SurfaceGui (Face = Front).
5. Armes : Sheriff de 3,5 studs centré 0,38 au-dessus de Marqueur_Arme_i, couteau de 2,8 centré 1,12 au-dessous (c'est ce que montrent les rendus). Au-delà de 3,9 studs, les
   armes voisines se touchent quand elles tournent.
Refaire : bash blender/bundles/lancer_blender.sh <chemin>/stand_bundles.py (essais : -- --rapide --essais=<dossier> --rendus=face,detail)
