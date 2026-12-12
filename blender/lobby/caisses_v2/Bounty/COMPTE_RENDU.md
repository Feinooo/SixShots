# Bounty v2 : compte rendu

- **Forme** : coffre de prime bombé, en violet laqué (planches bombées, reflet de vernis peint) et or chaud peint (metal ≤ 0,2). Ceintures, cornières, sangles, arches et rivets bombés. Pieds dorés en boule. Gros biseaux cartoon.
- **Bijoux** : une grosse gemme facettée sertie au sommet (`Neon_Gemme_C`, coupelle évasée + bague + 4 griffes) et une petite gemme sur chaque flanc (`Neon_Gemmes_C`). Ce sont des néons : le jeu choisit leur couleur.
- **Serrure** : une étoile de shérif à 5 boules, avec un vrai trou de serrure en géométrie (rien de peint). L'intérieur est en velours capitonné violet à boutons d'or. Le liseré `Neon_Fente` court sous le couvercle.
- **Triangles** : 7 368 sur 8 000. Taille : 4,50 x 3,39 x 3,55 studs. Atlas 1024 à 50 px/stud. Le couvercle peut s'ouvrir librement jusqu'à 180°.
- **FBX réimporté** : 12 pièces aux bons noms, charnières à 2,46 studs l'une de l'autre (l'échelle est bonne). Pas d'`Anim_*` : `animations` vaut `[]` dans fiche.json.
- **Rendus** : même fond peint et même ombre teintée que le Starter et le Vault, pour que la famille aille ensemble. Plus de 4 tours d'auto-critique (or plus saturé, gemme moins délavée, étoile écartée de la gemme, coupelle évasée, cadrage du gros plan, lueur de l'ouverte adoucie).
- **Dans le Blender du user** : la caisse finie et texturée est chargée dans la scène `CV2_Bounty` (depuis `Bounty_final.blend`). La scène affichée n'a pas été touchée.

## À vérifier en jeu
1. Couleur des néons au repos : la gemme est rendue à 60 % de la force des autres néons. Si elle paraît trop blanche ou délavée dans le ViewportFrame, baisser sa Brightness.
2. L'or est peint, pas métallique : vérifier qu'il reste chaud et vif sous la lumière du lobby et dans le ViewportFrame.
3. `Neon_Gemme_C` et `Neon_Gemmes_C` doivent suivre le couvercle. Ils finissent par `_C`.
4. La Serrure (étoile) doit sauter avant l'ouverture : elle dépasse sur le couvercle et sur le corps.
5. En 64 px, l'étoile se fond un peu dans la ceinture dorée ; la gemme et le violet suffisent à reconnaître la caisse.
