# JOURNAL : Sheriff ANDROMEDA v3 (MYTHIC ; « Andromeda »), le revolver du karambit

Commande : `docs/skins_v3/DIRECTION_ARTISTIQUE.md` §0, §1, §4. Règles : `docs/skins_v2/CONSIGNES_AGENTS.md`. Contrats : `docs/bundles/CONTRAT_SHERIFFS.md`, `docs/skins_basiques/CONTRAT_MODELE.md`.
Images avec la photo de référence : dossier privé `SixShots_fichiers_prives/skins_v3/andromeda_sheriff/` (jamais ici).

## OÙ J'EN SUIS

- [x] **VOLUMES PRÊTS** (2027-01-02, 9 h 00) : `Sheriff_Andromeda.fbx`, `fiche.json`, `triangles.txt`. Réexporté vers 9 h 40 (anneau et pontet lissés) : 15 568 triangles, 15 pièces, 0 erreur de maillage, 0 collision, ligne de mire dégagée. Les pivots sont DÉFINITIFS ; seul l'`AxeAnneau` a bougé depuis 9 h 00 (crosse à 5° au lieu de 7°) : (0 ; 0,048358 ; -0,092916).
- [x] peinture de la base, paire, autocritique (8 tours) ; FBX relu et rendu par Blender avec les cartes : tout tombe en face
- [x] icône (1024, transparente, canon à gauche)
- [x] les 4 couleurs (`couleurs/`, `palettes.json` lu dans celui du karambit, planches)

## POUR L'AGENT DES GESTES (tout est dans `fiche.json`)

Repère Blender en mètres : +X = flanc gauche, -Y = avant, +Z = haut ; angles main droite.
- `Griffe` : point (0 ; -0,082 ; 0,019), axe +X, de 0° (repliée sous le canon, tranchant vers le haut) à **+100°** (pointe vers le bas, tranchant vers l'avant). `Marqueur_AxeGriffe`. Libre sur toute la course, barillet fermé ou sorti.
- Anneau de crosse : `Marqueur_AxeAnneau` = `fiche.json` > `anneau.centre`. L'arme entière tourne autour de cet axe (X), comme le karambit autour du sien. Pièce `Corps_Anneau` séparée, pour l'allumer seule à l'élimination 4.
- `Chien` -24° = armé (modelé abattu) ; `Detente` +26° = tirée ; barillet 60° par cran autour de `Centre` ; grue +80° autour de `AxeGrue`.
- Le gyroscope, les planètes, les galaxies tournantes et le croissant de la v2 n'existent plus.

## Décisions

1. **Le karambit retourné est un revolver.** Sa photo en miroir donne la crosse (creux des doigts devant, dos cranté derrière, anneau en bas). Sa lame, tournée de 180°, donne la griffe sous le canon : tranchant creux vers le haut, face au canon, comme un couteau de poche fermé. En s'ouvrant elle redevient le karambit.
2. Les contours ne sont pas recopiés : `formes_andromeda.py` lit `../couteau/formes_andromeda.py` (lame par rangs, languette, vis, anneau).
3. La lame traverse l'arme : canon et bande du barillet sont un seul volume laqué, coupé en biseau au-dessus d'un vrai tube d'acier.
4. La garde noire = la garde du couteau : deux joues, le bec entre les deux lames, le panneau triangulaire strié, la languette ronde au point rouge, qui est l'axe de la griffe.
5. La crosse suit le contour exact du manche, à 0,112 mm par pixel de photo, redressée de 5° (à 11°, l'anneau entrait de 4 mm dans le bras ; à 7°, de 1 mm).

## Outils (sans Blender, `sans_blender/`)

`essai.py atlas` (maillages), `chocs.py fiche` (collisions, mire), `bras.py` (garde), `cuire_np.py` (cuisson), `voir.py <vues>` (rendus), `paires.py`, `icone_np.py`, `tout.sh` (toute la chaîne).
Avant d'exporter : copier `sans_blender/cache/geometrie.pkl` dans `_cache/`, sinon les UV de Blender ne sont pas ceux des cartes.

## Tours d'autocritique

1. Volumes : le chien en griffe retombante faisait une queue ; redessiné en éperon. La bouche était un tube posé au bout : la lame est maintenant coupée en biseau au-dessus du tube.
2. Volumes : jointure carcasse / crosse ondulée ; le dos couvre maintenant la crosse d'un bord net. L'anneau ne touchait pas le manche ; il y entre.
3. Collision du chien abattu avec sa fente, et canon visible dans le berceau de la hausse : éperon plus étroit à cet endroit, dos du canon abaissé de 1,2 mm.

4. Peinture : étoiles étirées en traits sur le flanc droit du canon (les deux flancs se décalaient trop vite l'un de l'autre) : décalage étalé sur toute la hauteur. Rectangle bleu au fond de la fente du chien : peint en sombre. Quadrillé étiré sur le chant du dos : suivi dans le sens du contour, et chant lisse au milieu comme sur le couteau.
5. Peinture : la griffe et l'anneau passent maintenant par les FONCTIONS du couteau (`peindre_andromeda.p_lame`, `p_anneau`), au même point : plus de copie qui peut s'écarter. Étoiles du canon : même densité que la lame. Le fil du canon n'est plus 100 % métal, il reste clair à l'ombre.
6. Ombre fine entre la laque et le biseau d'acier du canon, comme au tranchant du couteau. Paire recadrée, couteau entier.
7. Vu en grand : une rainure rayait l'anneau près de l'ergot (une facette enjambait l'épaule : les grands côtés du contour sont maintenant coupés court) ; le biseau d'acier manquait au flanc droit du canon (décalage d'un rang dans la liste des matières). Corrigés, réexportés, repeints.
8. Griffe ouverte : l'ombre des joues restait peinte en noir sur son talon ; l'ombre cuite de la griffe est maintenant bornée. Le talon reste sombre parce que le ciel du couteau y est presque noir (même point, même couleur).

## Pièges

- La griffe et l'anneau appellent les fonctions de peinture du couteau : si elles changent de nom ou d'arguments, `peindre_andromeda_sheriff.py` casse.
- Peinture pleine : 3 à 5 minutes, en tâche de fond ; `--demi` pour juger en 40 s. `tout.sh` sans argument : 30 minutes.

- `python3` n'existe pas : python de Blender, `-I -B`. Un seul rendu à la fois (mémoire).
- Le dos du canon ne doit jamais dépasser la droite œil (Y 336,7 ; Z 90) - fond du berceau (Y 12,7 ; Z 82,6).
