# Caisses du lobby (agent B1) - compte rendu

- Script unique relançable : `caisses.py` (Blender headless, procédural). `-- Starter Outlaw` = seulement ces caisses ; `--rapide` = rendus d'essai sans FBX ni fiche.
- Par caisse (`<Id>/`) : `Caisse_<Id>.fbx`, atlas 1024 `<Id>_Couleur/_Normale/_Rugosite/_Metal.png` (normale OpenGL Y+), `fiche.json`, `rendus/vitrine.png`, `rendus/ouverte.png`, `icone_<Id>.png` (512, transparent, contour sombre).
- Pièces : `Corps` (fixe), `Couvercle`, `Serrure` (saute), `Neon_*` (sans texture, couleur au choix du jeu, champ `suit` = Corps ou Couvercle dans la fiche), marqueurs `Marqueur_Charniere_A/_B`, `_Centre`, `_Dessous`, `_Avant`.
- Charnière : axe A (+X) -> B (-X) à l'arrière ; ouverture = rotation POSITIVE autour de A->B (formule Roblox dans la fiche). Ouverture libre jusqu'à 180° pour les 5 (contrôle BVH par pas de 5°).
- Intérieur : parois texturées + `Neon_Interieur` (dalle de fond) + `Neon_Fente` (liseré sous le couvercle) = la lumière de la rareté qui jaillit.
- Starter : caisse en bois et fer, cadenas, liseré vert. 3990 tri, 4,50 x 3,32 x 3,73 studs (l x h x p).
- Outlaw : caisse d'armes peinte bleu, cornières acier, loquets + voyants. 4742 tri, 4,73 x 3,23 x 3,62.
- Bounty : coffre au trésor violet à dôme, ferrures or, gemme sur le dôme, intérieur velours. 5720 tri, 4,44 x 3,42 x 3,49.
- Vault : petit coffre-fort blindé, cadran doré (la Serrure tourne puis saute), plaques orange, bandes néon. 4360 tri, 4,56 x 3,44 x 3,75.
- Noel : paquet cadeau rouge à étoiles d'or, rubans, gros nœud doré + houx, grelot (Serrure). 2778 tri, 4,61 x 4,16 x 3,80 (nœud compris).
- 1 unité Blender = 1 stud, Roblox (x, y, z) = Blender (x, z, -y) ; FBX triangulé dans Blender, échelle vérifiée en réimport.
- A trancher : profondeur hors tout 3,5-3,8 (charnières + serrure dépassent du gabarit 3,2) ; densité 57-76 px/stud ; Neon_* à mettre en Neon + couleur rareté côté Roblox.
