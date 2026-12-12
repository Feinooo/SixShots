# Caisse Outlaw v2 : compte rendu
- **Forme** : caisse d'armes blindée bleue (RARE). Socle marine à pans coupés, gros coins argent sculptés, ceinture argent rivetée, sangles marine aux angles, 2 loquets, poignées sur les côtés. Le couvercle porte une trappe marine à 2 chevrons néon. La serrure est un **barillet de revolver à 6 chambres** sur une plaque hexagonale.
- **Triangles** : 7 876 au total (Corps 3 892, Couvercle 2 888, Serrure 436, Anim_Barillet 528, néons 132), sous le plafond de 8 000.
- **Taille** : 4,42 x 3,22 x 3,38 studs. Le FBX a été réimporté pour vérifier les tailles et les triangles.
- **Matières** : un atlas 1024 (Couleur, Normale OpenGL, Rugosité, Métal), environ 57 px par stud ; la serrure a 1,7 fois plus de pixels. Métal à 0,2 au plus : l'effet vient de la couleur peinte.
- **Ouverture** : le couvercle s'ouvre sans collision jusqu'à 180°, autour de l'axe Marqueur_Charniere_A vers B.
- **Auto-critique** (4 tours) : surexposition, marine qui virait au violet, contour mal placé, ombre dure, intérieur rose, dessous du couvercle nu, éclats clairs aux jonctions, barillet granuleux en gros plan. Tout est corrigé ; fond et cadrage alignés sur les autres caisses ; icône vérifiée à 64 px.
- **Scène Blender** : `CV2_Outlaw` est reconstruite en direct avec le script final (mêmes 7 876 triangles).

## À vérifier en jeu
1. `Neon_Chevrons_C` doit suivre le couvercle. Il n'est pas dans la table `SUIT_COUVERCLE` d'Ouverture.lua : utiliser la règle du suffixe `_C`. `Neon_Fente` et `Neon_Interieur` restent avec le Corps.
2. `Anim_Barillet` suit la Serrure (il s'envole avec elle). Il peut tourner de 720° autour de Marqueur_Pivot_Barillet, axe Roblox (0,0,1), pendant les secousses (voir fiche.json, « animations »).
3. Au repos, la charnière du couvercle touche l'ailette côté corps (c'est voulu) : vérifier qu'aucun scintillement n'apparaît.
4. Dans le ViewportFrame de la boutique (métal 0,2, rugosité 0,28 à 0,45), vérifier qu'aucune pièce ne rend noir.
