# LEGEND VAULT v2 : compte rendu

- **Ce que j'ai fait.** Un coffre-fort cartoon orange et or, épais et brillant, avec de gros biseaux. Il repose sur un socle doré, avec des colonnes d'angle orange brûlé et une ceinture dorée. Le couvercle porte un plateau à rayons de soleil, un médaillon et une gemme néon. La porte ronde est cerclée d'or et munie de 8 boulons, d'un néon, d'un cadran gradué et d'un volant à 3 branches. Il y a aussi 2 moraillons dorés, des poignées sur les côtés et un intérieur en velours violet capitonné.
- **Triangles.** 7 632 sur 8 000 au total : Corps 4 102, Couvercle 1 500, Anim_Cadran 680, Serrure 584, néons 766. La caisse mesure 4,54 x 3,35 x 3,54 studs. L'atlas fait 1 024 px (53 px par stud). Metal reste à 0,25 au plus, l'or est peint.
- **Pièces.** Corps, Couvercle, Serrure (les 2 moraillons ne forment qu'une pièce), Anim_Cadran, et les néons Neon_Interieur, Neon_Cadran, Neon_Coeur, Neon_Fente, Neon_Plateau_C et Neon_Gemme_C (les `_C` suivent le couvercle). La fiche donne 6 marqueurs, dont Marqueur_Pivot_Cadran.
- **Charnière.** Le couvercle s'ouvre sans collision jusqu'à 180°. L'axe va de A vers B (rotation positive).
- **Animation.** Anim_Cadran tourne de 720° autour de la normale de la face avant pendant les secousses. Il peut aussi tourner lentement sur la vitrine. Tout est décrit dans fiche.json.
- **Rendus.** Il y a eu 5 tours d'auto-critique. J'ai corrigé une image trop claire, une caisse qui faisait glacière, un orange délavé, des graduations crénelées et une ombre en encoche sur le socle. Le fond est maintenant aligné sur celui des autres caisses. L'icône reste lisible à 64 px.
- **Fichiers.** Les livrables du contrat sont tous là : caisse_Vault.py, Caisse_Vault.fbx (vérifié par réimport), les 4 textures, fiche.json, icone_Vault.png et le dossier rendus/. J'ai ajouté Vault_apercu.blend, qui sert à afficher les maillages texturés dans la scène CV2_Vault.
- **À vérifier en jeu.**
  1. Anim_Cadran n'est pas encore codé dans Ouverture.lua : sans code, il reste fixe avec le Corps.
  2. La Serrure (2 moraillons) doit bien s'envoler en un seul bloc.
  3. Neon_Plateau_C et Neon_Gemme_C doivent suivre le couvercle grâce au suffixe `_C`.
  4. Il faut regarder la lisibilité dans le ViewportFrame et le rendu de l'atlas une fois importé (SurfaceAppearance).
