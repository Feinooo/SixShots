# OUTLAW CRATE v3 - compte rendu

**Fait** : même base que la v2 (même silhouette, mêmes pièces Corps/Couvercle/Serrure/Anim_Barillet, même charnière). Taille 4,47 x 3,215 x 3,38 studs (v2 : 4,42 de large, +1 %). 8 828 triangles. Ajouts : 6 culots de cartouches en laiton dans le barillet ; 4 cabochons néon sur les coins du couvercle (`Neon_Cabochons_C`) ; 4 barrettes néon sur les montants (`Neon_Sangles`) ; emblème « 2 cartouches croisées » en laiton sur la façade ; les 2 leviers des loquets deviennent des pièces (`Anim_Loquet_G`, `Anim_Loquet_D`) ; une plaque d'identité suspendue à la poignée gauche (`Anim_Medaillon`) ; intérieur en velours bleu capitonné ; chrome plus brillant, vernis bleu avec bandes de reflet nettes, liseré chromé autour de la trappe du dessus, emblème chromé sous le couvercle.

**Fichiers** : `Caisse_Outlaw.fbx`, `Outlaw_Couleur/_Normale/_Rugosite/_Metal.png` (1 024, normale OpenGL), `fiche.json`, `icone_Outlaw.png`, `rendus/` (vitrine, vitrine_sombre, ouverte, gros_plan, lobby, comparaison_v2_v3), `caisse_Outlaw_v3.py` (relançable : `blender.exe -b --factory-startup -P caisse_Outlaw_v3.py`).

**À brancher par le pilote** :
1. Remplacer le modèle Outlaw par le FBX ; mettre la SurfaceAppearance (4 textures) sur les 7 pièces texturées : Corps, Couvercle, Serrure, Anim_Barillet, Anim_Loquet_G, Anim_Loquet_D, Anim_Medaillon. Les 5 `Neon_*` sans texture (Material Neon, couleur de rareté). `Neon_Cabochons_C` suit le couvercle (suffixe `_C`), `Neon_Sangles` reste sur le corps.
2. Attribut Animations depuis `fiche.json` (5 entrées). Le barillet a 2 entrées (attente puis secousses) : garder les deux. Le code actuel ne connaît que `rotation` : il faut ajouter le type `oscillation` (plaque : ±7°, va-et-vient, 2,8 s) et lire `duree` (loquets : 80° en 0,14 s, le gauche saute à la 2e secousse, le droit à la 3e).
3. Effets (code à écrire) : 6 marqueurs `Eclat_*` (scintillements, ceux en `_C` suivent le couvercle), `Marqueur_Lueur`, `Marqueur_Jaillissement` ; couleurs dans `fiche.json` > `effets`.

**Aucun nouveau texte affiché.**

**À vérifier en jeu** : la ViewportFrame de la boutique n'est pas noire ; la plaque ne rentre pas dans le mur à plus de 9° (libre 12° côté mur, 30° côté dehors) ; l'anneau de la plaque touche la poignée au repos (voulu) ; le pied des leviers recouvre leur embase sans clignoter ; les loquets sautent bien vers l'avant (axe Roblox +X, +80°).
